from datetime import timedelta
import logging
import voluptuous as vol
from homeassistant.core import SupportsResponse
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.helpers import config_validation as cv, device_registry as dr
from .api import VmixAPI

DOMAIN = "vmix"
PLATFORMS = ["sensor", "binary_sensor"]
_LOGGER = logging.getLogger(__name__)

async def async_setup(hass, config):
    hass.data.setdefault(DOMAIN, {})
    async def handle(call):
        entry_id = call.data.get("config_entry_id")
        if "device_id" in call.data:
            device = dr.async_get(hass).async_get(call.data["device_id"])
            if device is None:
                raise HomeAssistantError("vMix device not found")
            matches = {identifier for domain, identifier in device.identifiers
                       if domain == DOMAIN and identifier in device.config_entries
                       and identifier in hass.data[DOMAIN]}
            if len(matches) != 1:
                raise HomeAssistantError("Select a loaded vMix device")
            entry_id = matches.pop()
        entry = hass.data[DOMAIN].get(entry_id)
        if entry is None:
            raise HomeAssistantError("Select a loaded vMix instance")
        api, coordinator = entry
        try:
            if call.service == "list_inputs":
                return {"inputs": (await api.state())["inputs"]}
            if call.service in ("start_script","stop_script"):
                await api.command("ScriptStart" if call.service == "start_script" else "ScriptStop", Value=call.data["script_name"])
            else:
                params = {k: call.data[k] for k in ("Value","Duration","SelectedName","SelectedIndex") if k in call.data}
                if "input" in call.data:
                    inputs = (await api.state())["inputs"]
                    field = {"name":"title","number":"number","key":"key"}[call.data["input_mode"]]
                    matches = [i for i in inputs if i.get(field) == call.data["input"]]
                    if len(matches) != 1:
                        raise HomeAssistantError("Input not found or ambiguous")
                    params["Input"] = matches[0]["key"]
                await api.command(call.data["function"], **params)
        except Exception as exc:
            raise HomeAssistantError(f"vMix request failed: {exc}") from exc
    base = {vol.Exclusive("device_id", "instance"): cv.string, vol.Exclusive("config_entry_id", "instance"): cv.string}
    for service in ("start_script","stop_script"):
        hass.services.async_register(DOMAIN, service, handle, schema=vol.Schema({**base,vol.Required("script_name"):cv.string}))
    hass.services.async_register(DOMAIN,"list_inputs",handle,schema=vol.Schema(base),supports_response=SupportsResponse.ONLY)
    hass.services.async_register(DOMAIN,"execute_function",handle,schema=vol.Schema({**base,vol.Required("function"):cv.string,vol.Optional("input"):cv.string,vol.Optional("input_mode",default="name"):vol.In(["name","number","key"]),**{vol.Optional(k):cv.string for k in ("Value","Duration","SelectedName","SelectedIndex")}}))
    return True

async def async_setup_entry(hass, entry):
    api = VmixAPI(async_get_clientsession(hass), entry.data["host"], entry.data["port"])
    async def update():
        try:
            return await api.state()
        except Exception as exc:
            raise UpdateFailed(str(exc)) from exc
    coordinator = DataUpdateCoordinator(hass,_LOGGER,name=entry.title,update_method=update,update_interval=timedelta(seconds=5),config_entry=entry)
    await coordinator.async_config_entry_first_refresh()
    hass.data[DOMAIN][entry.entry_id] = (api, coordinator)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True

async def async_unload_entry(hass, entry):
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        hass.data[DOMAIN].pop(entry.entry_id)
        return True
    return False
