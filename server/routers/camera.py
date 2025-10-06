"""Camera operations router."""

from fastapi import APIRouter, Depends

from server.schemas import CaptureResponse
from server.services import CameraService
from server.dependencies import get_camera_service

router = APIRouter(prefix="/camera", tags=["camera"])


@router.post("/capture", response_model=CaptureResponse)
async def capture_image(
    camera_service: CameraService = Depends(get_camera_service)
) -> CaptureResponse:
    capture_data = camera_service.capture_image()
    return CaptureResponse(**capture_data)
