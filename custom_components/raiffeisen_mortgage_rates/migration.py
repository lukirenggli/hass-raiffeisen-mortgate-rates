"""Pure options migration for the switch to hourly polling."""
from collections.abc import Mapping
from typing import Any
from .const import CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL

LEGACY_DEFAULT_UPDATE_INTERVAL = 720

def migrate_polling_options(options: Mapping[str, Any]) -> dict[str, Any]:
    """Migrate the old default, preserving other options and custom intervals.

    Invoked once for pre-1.1 config entries, not on every integration reload.
    """
    migrated = dict(options)
    if (CONF_UPDATE_INTERVAL not in migrated
        or migrated[CONF_UPDATE_INTERVAL] == LEGACY_DEFAULT_UPDATE_INTERVAL):
        migrated[CONF_UPDATE_INTERVAL] = DEFAULT_UPDATE_INTERVAL
    return migrated
