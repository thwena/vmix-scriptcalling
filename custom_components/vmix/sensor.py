from homeassistant.components.sensor import SensorEntity
from .entity import VmixEntity

async def async_setup_entry(hass, entry, async_add_entities):
    _, coordinator = hass.data["vmix"][entry.entry_id]
    async_add_entities([VmixSensor(coordinator,entry,k,n) for k,n in [("active","Active input"),("preview","Preview input"),("inputs","Input count"),("version","Version")]])

class VmixSensor(VmixEntity, SensorEntity):
    @property
    def native_value(self):
        data = self.coordinator.data
        value = data.get(self.field)
        if self.field == "inputs":
            return len(value)
        if self.field in ("active","preview"):
            return next((i.get("title",value) for i in data["inputs"] if i.get("number") == value),value)
        return value
