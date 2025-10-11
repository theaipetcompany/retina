"""
Centralized Constants for Retina API

This module contains all hardcoded values, paths, and configuration constants
to avoid magic numbers and improve maintainability.
"""

import os


class Paths:
    """File and directory paths."""
    
    # Model paths
    YOLO_MODEL = os.getenv('YOLO_MODEL_PATH', 'yolo11n_ncnn_model')
    
    # Facial Recognition paths
    FR_DATASET = 'engines/FacialRecognition/dataset'
    FR_TRAINER = 'engines/FacialRecognition/trainer'
    FR_MODEL = 'engines/FacialRecognition/trainer/trainer.yml'
    ID_MAPPING = 'engines/FacialRecognition/trainer/id_mapping.txt'
    HAARCASCADE = 'engines/FacialRecognition/haarcascade_frontalface_default.xml'
    
    # Static files
    STATIC_TRAINERS = 'server/static/trainers'
    
    # Emotion system (for future integration)
    EMOTION_SYSTEM = 'engines/EmotionSystem'
    EMOTION_ANIMATIONS = 'engines/EmotionSystem/emotions'


class Detection:
    """Detection and recognition settings."""
    
    # YOLO settings
    YOLO_TASK = 'detect'
    YOLO_CONFIDENCE_THRESHOLD = 0.5
    
    # Face recognition settings
    FR_CONFIDENCE_THRESHOLD = 50
    FACE_SCALE_FACTOR = 1.2
    FACE_MIN_NEIGHBORS = 5
    FACE_MIN_SIZE_RATIO = 0.1  # 10% of frame dimensions
    
    # Training settings
    MAX_FACE_SAMPLES = 30


class Camera:
    """Camera configuration."""
    
    DEFAULT_ID = 0
    DEFAULT_WIDTH = 640
    DEFAULT_HEIGHT = 480
    DEFAULT_FPS = 15
    
    # Video recording
    RECORD_FILENAME = 'demo1.avi'
    RECORD_FPS = 30


class Streaming:
    """WebSocket streaming configuration."""
    
    # Performance settings
    DEFAULT_TARGET_FPS = 15
    COMMAND_TIMEOUT_SEC = 0.001
    ERROR_RETRY_DELAY_SEC = 0.1
    
    # Logging intervals
    LOG_INTERVAL_FRAMES = 30  # Log every 30 frames
    
    # Data optimization
    DEFAULT_DEBUG_MODE = False
    DEFAULT_INCLUDE_FRAME = False


class Server:
    """Server configuration."""
    
    # Server info
    TITLE = "Retina Computer Vision API"
    DESCRIPTION = "Real-time object detection and facial recognition API"
    VERSION = "1.0.0"
    
    # Network settings
    DEFAULT_HOST = "0.0.0.0"
    DEFAULT_PORT = 8000
    
    # CORS settings
    ALLOW_ORIGINS = ["*"]  # TODO: Restrict in production
    
    # Static files
    STATIC_MOUNT_PATH = "/static"
    STATIC_DIR = "server/static"


class RaspberryPi:
    """Raspberry Pi 5 optimized settings."""
    
    # Model settings
    MODEL_SIZE = 'nano'
    CONFIDENCE_THRESHOLD = 0.3
    
    # Performance settings
    PROCESSING_WIDTH = 320
    PROCESSING_HEIGHT = 240
    FPS_TARGET = 10
    
    # Hardware limits
    MAX_WORKERS = 2
    OMP_NUM_THREADS = 2
    MEMORY_LIMIT_MB = 2048
    
    # Camera settings
    CAMERA_WARMUP_SEC = 2.0
    CAMERA_FORMAT = 'MJPG'


# Export commonly used constants
YOLO_MODEL_PATH = Paths.YOLO_MODEL
FR_MODEL_PATH = Paths.FR_MODEL
DEFAULT_CONFIDENCE = Detection.YOLO_CONFIDENCE_THRESHOLD
DEFAULT_CAMERA_ID = Camera.DEFAULT_ID

