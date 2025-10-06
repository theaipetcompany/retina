"""Health check router."""

from fastapi import APIRouter, Depends

from server.schemas import HealthResponse
from server.services import HealthService
from server.dependencies import get_health_service

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthResponse)
async def health_check(
    health_service: HealthService = Depends(get_health_service)
) -> HealthResponse:
    status_data = health_service.get_health_status()
    return HealthResponse(**status_data)
