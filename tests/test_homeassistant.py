"""Actual HA-class smoke tests; skipped when HA is not installed."""
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import MagicMock,AsyncMock
HAS_HA=importlib.util.find_spec("homeassistant") is not None

@unittest.skipUnless(HAS_HA,"Home Assistant absent; run the GitHub HA smoke job")
class HomeAssistantSmokeTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        from custom_components.raiffeisen_mortgage_rates.models import parse_products
        from custom_components.raiffeisen_mortgage_rates.sensor import RaiffeisenRateSensor
        self.sensor_class=RaiffeisenRateSensor
        self.coordinator=MagicMock(bankcode="1196",last_success=None,last_update_success=True)
        self.coordinator.data=parse_products(json.loads((Path(__file__).parent/"fixtures/products.json").read_text()))
    def test_platform_and_flow_imports(self):
        from custom_components.raiffeisen_mortgage_rates import button,config_flow,coordinator,diagnostics
        self.assertEqual(config_flow.RaiffeisenConfigFlow.VERSION,1)
        config_flow.interval_schema(720)({"update_interval":60})
    def test_three_devices_twelve_sensors(self):
        sensors=[self.sensor_class(self.coordinator,r) for r in self.coordinator.data.values()]
        self.assertEqual(len({s.unique_id for s in sensors}),12)
        self.assertEqual(len({next(iter(s.device_info["identifiers"])) for s in sensors}),3)
        self.assertTrue(all(s.available for s in sensors))
        self.assertEqual(sensors[0].native_unit_of_measurement,"%")
    def test_removed_variant_unavailable(self):
        sensor=self.sensor_class(self.coordinator,self.coordinator.data["fixed_24"])
        del self.coordinator.data["fixed_24"]
        self.assertFalse(sensor.available);self.assertIsNone(sensor.native_value)
    def test_failed_update_unavailable(self):
        sensor=self.sensor_class(self.coordinator,self.coordinator.data["fixed_24"])
        self.coordinator.last_update_success=False
        self.assertFalse(sensor.available)
    async def test_refresh_recovers_all_groups(self):
        from custom_components.raiffeisen_mortgage_rates.button import RaiffeisenRefreshButton
        self.coordinator.last_update_success=False
        self.coordinator.async_request_refresh=AsyncMock()
        button=RaiffeisenRefreshButton(self.coordinator,"SARON")
        self.assertTrue(button.available)
        await button.async_press()
        self.coordinator.async_request_refresh.assert_awaited_once()
    async def test_dynamic_addition_without_duplicates(self):
        from custom_components.raiffeisen_mortgage_rates.sensor import async_setup_entry
        from custom_components.raiffeisen_mortgage_rates.models import MortgageRate
        entry=MagicMock(runtime_data=self.coordinator);add=MagicMock()
        await async_setup_entry(MagicMock(),entry,add)
        self.assertEqual(len(add.call_args.args[0]),12)
        listener=self.coordinator.async_add_listener.call_args.args[0]
        listener();self.assertEqual(add.call_count,1)
        self.coordinator.data["fixed_132"]=MortgageRate("fixed_132","FIXED","FIXED",132,2.1,{})
        listener();self.assertEqual(len(add.call_args.args[0]),1)
