"""Schema models for the Retina API."""

from .common import HealthResponse, CaptureResponse
from .face_recognition_training import FaceRecognitionTrainingResponse, StandaloneDemoResponse
from .vision_stream import (
    DetectedObject,
    RecognizedFace,
    VisionStreamFrame,
    VisionStreamConfig,
    VisionStreamStatus,
    VisionStreamCommand,
    VisionStreamError,
)

__all__ = [
    "HealthResponse",
    "CaptureResponse",
    "FaceRecognitionTrainingResponse",
    "StandaloneDemoResponse",
    "DetectedObject",
    "RecognizedFace",
    "VisionStreamFrame",
    "VisionStreamConfig",
    "VisionStreamStatus",
    "VisionStreamCommand",
    "VisionStreamError",
]
