from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.device_registry import DeviceInfo

class VmixEntity(CoordinatorEntity):
    _attr_has_entity_name = True
    def __init__(self, coordinator, entry, field, name):
        super().__init__(coordinator)
        self.field = field
        self._attr_name = name
        self._attr_unique_id = f"{entry.entry_id}_{field}"
        self._attr_device_info = DeviceInfo(identifiers={("vmix",entry.entry_id)},name=entry.title,manufacturer="vMix",model="Production software")
