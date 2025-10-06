"""Dependency injection for services."""

import logging
from functools import lru_cache

from server.services import CameraService, HealthService, FaceRecognitionTrainingService


# Logger setup
logger = logging.getLogger(__name__)


@lru_cache()
def get_health_service() -> HealthService:
    return HealthService(logger=logger, version="1.0.0")


@lru_cache()
def get_camera_service() -> CameraService:
    return CameraService(logger=logger)


@lru_cache()
def get_face_recognition_training_service() -> FaceRecognitionTrainingService:
    return FaceRecognitionTrainingService(logger=logger)