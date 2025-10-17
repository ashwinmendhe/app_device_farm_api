from pydantic import BaseModel, Field, model_validator
from typing import List, Optional, Dict

class CameraConfig(BaseModel):
    id: str
    lookupType: str = "unique_id"
    dimensions: Dict[str, int] = Field(default_factory=lambda: {"width": 2160, "height": 4096})
    inputStreamFormat: str = "YUY2"
    inputStreamFrameRate: str = "20/1"
    inputStreamType: str = "video/x-raw"
    videoBitrate: str = "2000"

class MicConfig(BaseModel):
    id: Optional[str] = "10"
    lookupType: str = "unique_id"
    

class DeviceParametersWebcamConfig(BaseModel):
    controllerId: str


class WebcamModel(BaseModel):
    uuid: Optional[str] = None
    version: str = "new-arch-1.0"
    deviceId: str
    platform: str = "WEBCAM"
    camera : CameraConfig
    mic : MicConfig
    deviceParameters : DeviceParametersWebcamConfig   

    @model_validator(mode="after")
    def set_defaults(self):
        # if not self.mic.id:
        #     self.mic.id = self.camera.id

        if self.deviceId and not self.uuid:
            self.uuid = self.deviceId
        return self