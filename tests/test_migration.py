"""Offline unit tests for default/option migration and the HA migration callback.

The callback body is tested with HA mocks, not a running HA instance.
"""
import ast
import importlib
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import MagicMock
from tests import loader

migration = importlib.import_module(loader.NAME + ".migration")
const = importlib.import_module(loader.NAME + ".const")

class OptionsMigrationTests(unittest.TestCase):
    def test_hourly_default(self):
        self.assertEqual(const.DEFAULT_UPDATE_INTERVAL, 60)
    def test_missing_interval(self):
        self.assertEqual(migration.migrate_polling_options({}), {"update_interval": 60})
    def test_old_default(self):
        self.assertEqual(migration.migrate_polling_options({"update_interval": 720}), {"update_interval": 60})
    def test_hourly_unchanged(self):
        self.assertEqual(migration.migrate_polling_options({"update_interval": 60}), {"update_interval": 60})
    def test_custom_intervals_preserved(self):
        for value in (120, 1440, 10080):
            with self.subTest(value=value):
                self.assertEqual(migration.migrate_polling_options({"update_interval": value})["update_interval"], value)
    def test_other_options_preserved(self):
        self.assertEqual(migration.migrate_polling_options({"update_interval": 720, "extra": "keep"}), {"update_interval": 60, "extra": "keep"})
    def test_input_not_mutated(self):
        original = {"update_interval": 720}
        migration.migrate_polling_options(original)
        self.assertEqual(original, {"update_interval": 720})
    def test_flow_minor_version(self):
        path = Path(__file__).resolve().parents[1] / "custom_components/raiffeisen_mortgage_rates/config_flow.py"
        tree = ast.parse(path.read_text())
        flow = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RaiffeisenConfigFlow")
        values = {n.targets[0].id: ast.literal_eval(n.value) for n in flow.body if isinstance(n, ast.Assign)}
        self.assertEqual((values["VERSION"], values["MINOR_VERSION"]), (1, 1))

class EntryMigrationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        path = Path(__file__).resolve().parents[1] / "custom_components/raiffeisen_mortgage_rates/__init__.py"
        tree = ast.parse(path.read_text())
        function = next(n for n in tree.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "async_migrate_entry")
        namespace = {"HomeAssistant": object, "ConfigEntry": object, "migrate_polling_options": migration.migrate_polling_options}
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), namespace)
        self.callback = namespace["async_migrate_entry"]
        self.hass = MagicMock()
    async def test_legacy_entry_migrated(self):
        entry = SimpleNamespace(version=1, minor_version=0, options={"update_interval": 720})
        self.assertTrue(await self.callback(self.hass, entry))
        self.hass.config_entries.async_update_entry.assert_called_once_with(entry, options={"update_interval": 60}, minor_version=1)
    async def test_custom_interval_preserved(self):
        entry = SimpleNamespace(version=1, minor_version=0, options={"update_interval": 120})
        await self.callback(self.hass, entry)
        self.hass.config_entries.async_update_entry.assert_called_once_with(entry, options={"update_interval": 120}, minor_version=1)
    async def test_migration_only_once(self):
        entry = SimpleNamespace(version=1, minor_version=1, options={"update_interval": 720})
        self.assertTrue(await self.callback(self.hass, entry))
        self.hass.config_entries.async_update_entry.assert_not_called()
    async def test_future_major_version_rejected(self):
        entry = SimpleNamespace(version=2, minor_version=0, options={})
        self.assertFalse(await self.callback(self.hass, entry))
        self.hass.config_entries.async_update_entry.assert_not_called()
    async def test_identity_data_preserved(self):
        entry = SimpleNamespace(version=1, minor_version=0, options={}, data={"bankcode": "1196"}, unique_id="1196")
        await self.callback(self.hass, entry)
        self.assertEqual(entry.data, {"bankcode": "1196"})
        self.assertEqual(entry.unique_id, "1196")
