"""
YOLO engine implementation for Retina computer vision system.
"""

from .detector import YOLODetector
from .config import YOLOConfig, parse_yolo_arguments, validate_yolo_model_path, parse_yolo_resolution, validate_yolo_recording_settings
from .engine import YOLOVisionEngine

# Register the YOLO engine
from core.engine import EngineFactory
EngineFactory.register_engine('yolo', YOLODetector)

__all__ = [
    'YOLODetector',
    'YOLOConfig',
    'YOLOVisionEngine',
    'parse_yolo_arguments',
    'validate_yolo_model_path',
    'parse_yolo_resolution',
    'validate_yolo_recording_settings'
]
