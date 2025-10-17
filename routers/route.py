from fastapi import APIRouter,  HTTPException
from models.test_devices import DeviceAutomationModel, DeviceAutomationResponse
from models.session_devices import SessionDefinitionModel
from config.database import collection
from schema.schemas import list_serial
from bson import ObjectId
from typing import List, Optional, Literal
from fastapi import Query
from fastapi import Body
from fastapi.responses import JSONResponse
from models.test_devices import TestSessionPeripheralConfig
from models.test_devices import TestSessionEnvVariables
from models.webcam_device import WebcamModel, CameraConfig, MicConfig, DeviceParametersWebcamConfig

router = APIRouter()


## Get all devices or filter by query parameters
@router.get("/")
async def get_deviceAutomation(
    id: str | None = Query(None),
    serial: str | None = Query(None),
    uuid: str | None = Query(None),
    modelName: str | None = Query(None),
    brand: str | None = Query(None),
    platform: str | None = Query(None)):
    query = {}
    if id:
        try:
            query["_id"] = ObjectId(id)
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid id format")
    if serial:
        query["serial"] = serial
    if uuid:
        query["uuid"] = uuid
    if modelName:
        query["modelName"] = modelName
    if brand:
        query["brand"] = brand
    if platform:
        query["platform"] = platform
    devices = list_serial(collection.find(query))
    return {"status": "success", "data": devices}


# # -------- POST -------- #
# @router.post("/", response_model=DeviceAutomationResponse)
# async def create_deviceAutomation(device: DeviceAutomationModel):
#     response_data = {
#         "device": None,
#         "device_status": None,
#         "session_status": None,
#         "message": None,
#     }

#     # Ensure webcam-based fields handled by model validator
#     device = device.set_defaults()

#      # === Device Handling ===
#     existing_device = collection.find_one({"serial": device.serial})
#     if not existing_device:
#         device_dict = device.dict()
#         # Remove None values to avoid storing them in MongoDB
#         if device_dict.get("test_session_peripheral_config") is None:
#             device_dict.pop("test_session_peripheral_config")
#         if device_dict.get("testSessionEnvVariables") is None:
#             device_dict.pop("testSessionEnvVariables")
#         result = collection.insert_one(device_dict)
#         new_device = collection.find_one({"_id": result.inserted_id})
#         response_data["device_status"] = "created"
#         response_data["message"] = f"Device with serial {device.serial} created successfully."
#     else:
#         new_device = existing_device
#         response_data["device_status"] = "existing"
#         response_data["message"] = f"Device with serial {device.serial} already exists."

#     response_data["device"] = list_serial([new_device])[0]

#     # === Session Handling ===
#     test_type = (
#         device.deviceParameters.testType
#         if device.deviceParameters and device.deviceParameters.testType
#         else "mobile-interact"
#     )

#     try:
#         session_obj = SessionDefinitionModel.from_device(device, test_type)
#         clean_dict = session_obj.model_dump(exclude_none=True)

#         existing_session = collection.find_one({"sessionTypeId": session_obj.sessionTypeId})
#         if not existing_session:
#             collection.insert_one(clean_dict)
#             response_data["session_status"] = "created"
#             response_data["message"] += " Session created successfully."
#         else:
#             response_data["session_status"] = "existing"
#             response_data["message"] += " Session already exists."
#     except Exception as e:
#         print(f"Error creating session definition: {e}")
#         response_data["session_status"] = "error"
#         response_data["message"] += " Error while creating session."

#     # === Webcam object handling ===
#     return response_data


# --------POST-------- #
@router.post("/", response_model=DeviceAutomationResponse)
async def create_deviceAutomation(device: DeviceAutomationModel):
    response_data = {
        "device": None,
        "device_status": None,
        "session_status": None,
        "webcam_status": None,
        "message": None,
    }

    # === Device Handling ===
    existing_device = collection.find_one({"serial": device.serial})
    if not existing_device:
        device_dict = device.dict(exclude_none=False)
        result = collection.insert_one(device_dict)
        new_device = collection.find_one({"_id": result.inserted_id})
        response_data["device_status"] = "created"
        response_data["message"] = f"Device with serial {device.serial} created successfully."
    else:
        new_device = existing_device
        response_data["device_status"] = "existing"
        response_data["message"] = f"Device with serial {device.serial} already exists."

    response_data["device"] = list_serial([new_device])[0]

    # === Session Handling ===
    test_type = (
        device.deviceParameters.testType
        if device.deviceParameters and device.deviceParameters.testType
        else "mobile-interact"
    )

    try:
        session_obj = SessionDefinitionModel.from_device(device, test_type)
        clean_dict = session_obj.model_dump(exclude_none=False)

        existing_session = collection.find_one({"sessionTypeId": session_obj.sessionTypeId})
        if not existing_session:
            collection.insert_one(clean_dict)
            response_data["session_status"] = "created"
            response_data["message"] += " Session created successfully."
        else:
            response_data["session_status"] = "existing"
            response_data["message"] += " Session already exists."
    except Exception as e:
        print(f"Error creating session definition: {e}")
        response_data["session_status"] = "error"
        response_data["message"] += " Error while creating session."

    # === Webcam Handling ===
    try:
        if getattr(device.deviceParameters, "webcam", False):
            # webcam_serial_id expected in deviceParameters
            webcam_serial_id = getattr(device.deviceParameters, "webcam_serial_id", None)
            if not webcam_serial_id:
                raise HTTPException(
                    status_code=400,
                    detail="Missing 'webcam_serial_id' in deviceParameters when webcam=true."
                )
            camera_unique_id = getattr(device.deviceParameters, "camera_unique_id", None)
            if not camera_unique_id:
                raise HTTPException(
                    status_code=400,
                    detail="Missing 'camera_unique_id' in deviceParameters when webcam=true."
                )
            # Build WebcamModel using payload data
            webcam_obj = WebcamModel(
                deviceId=webcam_serial_id,
                camera=CameraConfig(id=camera_unique_id),
                mic=MicConfig(id=mic_unique_id) if (mic_unique_id := getattr(device.deviceParameters, "mic_unique_id", None)) else MicConfig(id=camera_unique_id),
                deviceParameters=DeviceParametersWebcamConfig(
                    controllerId=device.deviceParameters.controllerId
                ),
            )

            # Insert webcam model in DB
            webcam_clean = webcam_obj.model_dump(exclude_none=True)
            existing_webcam = collection.find_one({"deviceId": webcam_serial_id, "platform": "WEBCAM"})
            if not existing_webcam:
                print("188", webcam_clean)
                collection.insert_one(webcam_clean)
                response_data["webcam_status"] = "created"
                response_data["message"] += f" Webcam device {webcam_serial_id} created successfully."
            else:
                response_data["webcam_status"] = "existing"
                response_data["message"] += f" Webcam device {webcam_serial_id} already exists."
        else:
            response_data["webcam_status"] = "skipped"

    except Exception as e:
        print(f"Error creating webcam model: {e}")
        response_data["webcam_status"] = "error"
        response_data["message"] += " Error while creating webcam model."

    return response_data


# -------- PUT -------- #
@router.put("/")
async def update_deviceAutomation(
    id: str | None = Query(None),
    serial: str | None = Query(None),
    uuid: str | None = Query(None),
    brand: str | None = Query(None),
    modelName: str | None = Query(None),
    platform: str | None = Query(None),
    updated_fields: dict = Body(...)
):
    query = {}
    if id:
        try:
            query["_id"] = ObjectId(id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid ID format")
    if serial:
        query["serial"] = serial
    if uuid:
        query["uuid"] = uuid
    if brand:
        query["brand"] = brand
    if modelName:
        query["modelName"] = modelName
    if platform:
        query["platform"] = platform

    if not query:
        raise HTTPException(status_code=400, detail="At least one query parameter must be provided")
    if not updated_fields:
        raise HTTPException(status_code=400, detail="No fields to update provided")

    # Prepare $set and $unset
    set_doc = {}
    unset_doc = {}

    # Helper: convert nested dict into dot-notated sets
    def flatten_to_dot(parent_key: str, data: dict):
        """
        Example: parent_key="deviceParameters", data={"webcam": False, "controllerId": "abc"}
        Returns dict: {"deviceParameters.webcam": False, "deviceParameters.controllerId": "abc"}
        """
        out = {}
        for k, v in data.items():
            key = f"{parent_key}.{k}"
            if isinstance(v, dict):
                # Nested dict -> flatten one level deeper
                for subk, subv in flatten_to_dot(key, v).items():
                    out[subk] = subv
            else:
                out[key] = v
        return out

    # Build set_doc with dot-notation for nested fields (so we don't replace whole nested objects)
    for key, value in updated_fields.items():
        if isinstance(value, dict):
            # flatten nested dict updates to dot notation
            flat = flatten_to_dot(key, value)
            set_doc.update(flat)
        else:
            set_doc[key] = value

    # Special webcam handling:
    # If client provided deviceParameters.webcam explicitly, inspect it
    webcam_flag = None
    if "deviceParameters" in updated_fields and isinstance(updated_fields["deviceParameters"], dict):
        webcam_flag = updated_fields["deviceParameters"].get("webcam")

    if webcam_flag is True:
        # ensure both objects exist: set them to default dicts (server-built)
        set_doc["test_session_peripheral_config"] = TestSessionPeripheralConfig().dict()
        set_doc["testSessionEnvVariables"] = TestSessionEnvVariables().dict()
        # Also make sure deviceParameters.webcam is set (already included via flatten)
    elif webcam_flag is False:
        # remove these two fields completely
        unset_doc["test_session_peripheral_config"] = ""
        unset_doc["testSessionEnvVariables"] = ""

    update_ops = {}
    if set_doc:
        update_ops["$set"] = set_doc
    if unset_doc:
        update_ops["$unset"] = unset_doc

    if not update_ops:
        raise HTTPException(status_code=400, detail="No valid update operations produced")

    result = collection.update_many(query, update_ops)
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="No matching devices found to update")

    updated_devices = list_serial(collection.find(query))
    return {"status": "success", "updated": result.matched_count, "data": updated_devices}


# -------- DELETE -------- #
@router.delete("/")
async def delete_deviceAutomation(
    id: str | None = Query(None),
    serial: str | None = Query(None),
    uuid: str | None = Query(None),
    brand: str | None = Query(None),
    modelName: str | None = Query(None),
    platform: str | None = Query(None)
):
    query = {}
    if id:
        try:
            query["_id"] = ObjectId(id)
        except Exception:
            raise HTTPException(status_code=400, detail="Invalid ID format")

    if serial:
        query["serial"] = serial
    if uuid:
        query["uuid"] = uuid
    if brand:
        query["brand"] = brand
    if modelName:
        query["modelName"] = modelName
    if platform:
        query["platform"] = platform

    if not query:
        raise HTTPException(status_code=400, detail="At least one filter parameter is required")

    result = collection.delete_many(query)

    session_deleted = 0
    if serial:
        session_result = collection.delete_many({"statusDeviceId": serial})
        session_deleted = session_result.deleted_count
    if result.deleted_count == 0 and session_deleted == 0:
        raise HTTPException(status_code=404, detail=f"No matching device(s) or session for {serial} found")

    return {"status": "success", "deleted": result.deleted_count, "sessions_deleted": session_deleted}