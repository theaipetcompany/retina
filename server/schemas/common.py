"""Common schema models used across the API."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    
    status: str
    version: str
    message: str = "Server is running"


class CaptureResponse(BaseModel):
    """Response model for camera capture endpoint."""
    
    image_base64: str
    timestamp: str
    width: int
    height: int
