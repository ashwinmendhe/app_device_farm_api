from typing import Any, Dict, List

def individual_serial(device: Dict[str, Any]) -> dict:
    """
    Convert a MongoDB device document into a clean dict schema for API response.
    """
    result = {
        "id": str(device.get("_id", "")),
        "serial": device.get("serial"),
        "uuid": device.get("uuid"),
        "brand": device.get("brand"),
        "modelName": device.get("modelName"),
        "platform": device.get("platform"),
        "osVersion": device.get("osVersion"),
        "modelNumber": device.get("modelNumber"),
        "sdkVersions": device.get("sdkVersions", []),
        "deviceParameters": device.get("deviceParameters", {}),
        "logParameters": device.get("logParameters", {}),
        "kvsConfig": device.get("kvsConfig", {}),
        "version": device.get("version", "1.0"),
    }

    # Only include these if they exist
    if "test_session_peripheral_config" in device and device["test_session_peripheral_config"] is not None:
        result["test_session_peripheral_config"] = device["test_session_peripheral_config"]
    if "testSessionEnvVariables" in device and device["testSessionEnvVariables"] is not None:
        result["testSessionEnvVariables"] = device["testSessionEnvVariables"]

     # Optional: other optional configs
    # if "logParameters" in device:
    #     result["logParameters"] = device["logParameters"]
    # if "kvsConfig" in device:
    #     result["kvsConfig"] = device["kvsConfig"]

    return result

def list_serial(devices: List[Dict[str, Any]]) -> list:
    """
    Convert a list of MongoDB device documents into list of dicts.
    """
    return [individual_serial(device) for device in devices]

