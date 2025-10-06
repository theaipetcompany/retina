"""API routers for endpoint definitions."""

from .health import router as health_router
from .camera import router as camera_router
from .face_recognition_training import router as face_recognition_training_router

__all__ = [
    "health_router",
    "camera_router",
    "face_recognition_training_router",
]
