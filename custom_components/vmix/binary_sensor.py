from homeassistant.components.binary_sensor import BinarySensorEntity, BinarySensorDeviceClass
from .entity import VmixEntity

async def async_setup_entry(hass, entry, async_add_entities):
    _, coordinator = hass.data["vmix"][entry.entry_id]
    async_add_entities([VmixBinary(coordinator,entry,k,n) for k,n in [("connection","Connection"),("recording","Recording"),("streaming","Streaming"),("external","External output")]])

class VmixBinary(VmixEntity, BinarySensorEntity):
    @property
    def device_class(self):
        return BinarySensorDeviceClass.CONNECTIVITY if self.field == "connection" else None
    @property
    def available(self):
        return True if self.field == "connection" else super().available
    @property
    def is_on(self):
        if self.field == "connection":
            return self.coordinator.last_update_success
        value = self.coordinator.data.get(self.field)
        return None if value is None else value.lower() == "true"
