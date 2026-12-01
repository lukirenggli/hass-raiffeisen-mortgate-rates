"""Three service devices, not additional Group helpers."""
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from .const import DOMAIN, GROUP_NAMES

def group_device(bankcode: str, group: str) -> DeviceInfo:
    return DeviceInfo(identifiers={(DOMAIN, f"{bankcode}_{group.lower()}")},
        name=f"Raiffeisen {GROUP_NAMES[group]} ({bankcode})",
        manufacturer="Raiffeisen", model=GROUP_NAMES[group],
        entry_type=DeviceEntryType.SERVICE, configuration_url="https://www.raiffeisen.ch/")
