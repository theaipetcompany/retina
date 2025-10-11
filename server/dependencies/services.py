"""Dependency injection for services."""

import logging
from functools import lru_cache

from server.services import CameraService, HealthService, FaceRecognitionTrainingService, VisionStreamService
from server.constants import Paths, Detection, Server
from engines.ObjectDetection import YOLOEngine
from engines.FacialRecognition import create_facial_recognition_engine


# Logger setup
logger = logging.getLogger(__name__)


@lru_cache()
def get_health_service() -> HealthService:
    return HealthService(logger=logger, version=Server.VERSION)


@lru_cache()
def get_camera_service() -> CameraService:
    return CameraService(logger=logger)


@lru_cache()
def get_face_recognition_training_service() -> FaceRecognitionTrainingService:
    return FaceRecognitionTrainingService(logger=logger)


@lru_cache()
def get_yolo_engine() -> YOLOEngine:
    """
    Get or create YOLO engine (singleton).
    
    This is cached to ensure the engine is only initialized once.
    """
    yolo_engine = YOLOEngine()
    yolo_engine.initialize({
        'model_path': Paths.YOLO_MODEL,
        'task': Detection.YOLO_TASK
    })
    logger.info(f"YOLO engine initialized with model: {Paths.YOLO_MODEL}")
    return yolo_engine


@lru_cache()
def get_fr_engine():
    """
    Get or create Facial Recognition engine (singleton).
    
    This is cached to ensure the engine is only initialized once.
    """
    fr_engine = create_facial_recognition_engine()
    logger.info("Facial Recognition engine initialized")
    return fr_engine


@lru_cache()
def get_vision_stream_service() -> VisionStreamService:
    """
    Get or create vision stream service with initialized engines.
    
    This is cached to ensure the service is only initialized once.
    Uses the cached engines from get_yolo_engine() and get_fr_engine().
    """
    return VisionStreamService(
        yolo_engine=get_yolo_engine(),
        fr_engine=get_fr_engine(),
        logger=logger
    )