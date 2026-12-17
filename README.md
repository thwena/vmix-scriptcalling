# vMix for Home Assistant

**In development — not yet validated against a live Home Assistant and vMix installation.**

## Installation

Enable the vMix Web Controller (default TCP 8088). Restrict access to trusted clients, including Home Assistant. This integration uses local HTTP without authentication.

In HACS, add `https://github.com/thwena/vmix-scriptcalling` as a custom repository of type Integration, download, and restart Home Assistant. Then go to Settings → Devices & services → Add integration → vMix. Enter a name, host and port.

## Automation actions

- `vmix.start_script`: select the named vMix device and enter the exact script name.
- `vmix.stop_script`: same fields.
- `vmix.execute_function`: native function with optional input and parameters.
- `vmix.list_inputs`: returns the input list as action response data.

```yaml
action: vmix.start_script
data:
  device_id: YOUR_DEVICE_ID
  script_name: SabbathStartup
```

Script names are entered manually; there is no script discovery or registration. State is polled every five seconds. Multiple instances are supported. Test with a harmless script before production use. HTTP success does not prove the script completed.

Existing YAML actions using `config_entry_id` remain supported. New actions use the device selector, which displays the device name assigned in Home Assistant.
