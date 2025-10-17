from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from models.test_devices import DeviceAutomationModel
from models.webcam_device import WebcamModel


class Capability(BaseModel):
    name : str
    args : Optional[Dict[str, Any]] = None
    def dict(self, *args, **kwargs):
        """Override dict() to drop null args"""
        data = super().dict(*args, **kwargs)
        if data.get("args") is None:
            data.pop("args")
        return data

class SessionDevice(BaseModel):
    platform : str
    capabilities : List[Capability]

class SessionConfig(BaseModel):
    devices : Dict[str, SessionDevice]

class SessionDefinitionModel(BaseModel):
    uuid : str
    type : str = "session-definition"
    deviceParameters : Dict[str, Any]
    brand : str
    sessionTypeId : str
    name : str
    statusDeviceId : str
    sessionConfig : SessionConfig
    controllerId : str

    @classmethod
    def from_device(cls, device: DeviceAutomationModel, test_type: str) -> "SessionDefinitionModel":
        """
        Factory method: build SessionDefinitionModel from DeviceAutomationModel
        depending on test_type.
        """
        if test_type == "mobile-interact":
            if device.platform == "ios":
                cap_name = "IOS"
            elif device.platform == "android":
                cap_name = "ANDROID"
            else:
                cap_name = "NA"
            

            # Base capabilities
            capabilities = [
                Capability(name=f"{cap_name}_DEVICE_LOGGER_CAPABILITY"),
                Capability(name=f"{cap_name}_INTERACTIONS_CAPABILITY"),
                Capability(name=f"{cap_name}_APP_MANAGEMENT_CAPABILITY"),
                Capability(name=f"{cap_name}_APP_PROFILING_CAPABILITY"),
                Capability(name=f"{cap_name}_NETWORK_LOGGER_CAPABILITY"),
                Capability(name=f"{cap_name}_REMOTE_APPIUM_CAPABILITY"),
            ]

            # Add STREAM and RECORD capabilities only for iOS with args
            if device.platform == "ios":
                capabilities.insert(2, Capability(name=f"{cap_name}_STREAM_CAPABILITY", args={"shouldUseBroadcast": False}))
                capabilities.insert(4, Capability(name=f"{cap_name}_RECORD_CAPABILITY", args={"shouldUseBroadcast": False}))
            else:  # Android or others
                capabilities.insert(2, Capability(name=f"{cap_name}_STREAM_CAPABILITY"))
                capabilities.insert(4, Capability(name=f"{cap_name}_RECORD_CAPABILITY"))

            # if getattr(device, "webcam", False):
            #     capabilities.append(Capability(
            #         name="WEBCAM_STREAM_CAPABILITY",
            #         args={"channel_name": f"{device.serial}_media"}
            #     ))
            return cls(
                uuid=f"{device.platform}_{device.serial}-all",
                deviceParameters={"testType": test_type},
                brand = device.brand,
                sessionTypeId = device.serial,
                name = device.modelName,
                statusDeviceId = device.serial,
                sessionConfig = SessionConfig(
                    devices = {
                        device.serial: SessionDevice(
                            platform=cap_name,
                            capabilities=capabilities,
                        )
                    }
                ),
                controllerId=device.deviceParameters.controllerId,
            )
        else:
            raise ValueError(f"Unsupported test_type: {test_type}")
                
       