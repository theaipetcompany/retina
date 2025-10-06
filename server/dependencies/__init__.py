"""Dependency injection layer."""

from .services import get_health_service, get_camera_service, get_face_recognition_training_service

__all__ = [
    "get_health_service",
    "get_camera_service",
    "get_face_recognition_training_service",
]
