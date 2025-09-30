"""
Raspberry Pi 5 specific configuration module for Retina computer vision system.
Optimized settings for ARM64 architecture and Raspberry Pi 5 hardware constraints.
"""

import os
import sys
import argparse
from typing import Optional, Tuple


def parse_arguments_rpi():
    """Parse command-line arguments optimized for Raspberry Pi 5."""
    parser = argparse.ArgumentParser(description="Retina Computer Vision API - Raspberry Pi 5 Optimized")
    parser.add_argument('--engine', help='Detection engine to use (e.g., "yolo")',
                        default='yolo')
    parser.add_argument('--model', help='Path to model file (optimized for RPi)',
                        default='yolo11n.pt')  # Use nano model for RPi
    parser.add_argument('--source', help='Image source (image file, video, or camera index)',
                        required=True)
    parser.add_argument('--thresh', help='Confidence threshold (lower for RPi performance)',
                        default=0.3, type=float)  # Lower threshold for RPi
    parser.add_argument('--resolution', help='Processing resolution (lower for RPi performance)',
                        default='320x240')  # Lower resolution for RPi
    parser.add_argument('--record', help='Record results (disabled for RPi by default)',
                        action='store_true')
    parser.add_argument('--rpi-optimize', help='Enable Raspberry Pi specific optimizations',
                        action='store_true', default=True)

    return parser.parse_args()


def parse_resolution(resolution_str: str) -> Optional[Tuple[int, int]]:
    """Parse the resolution string into width and height."""
    if resolution_str:
        try:
            width, height = map(int, resolution_str.split('x'))
            return width, height
        except ValueError:
            print(f"Invalid resolution format: {resolution_str}. Expected format: WIDTHxHEIGHT (e.g., 320x240)")
            sys.exit(0)
    return None


def validate_recording_settings(record: bool, source_type: str, resolution: str) -> bool:
    """Validate recording settings for Raspberry Pi."""
    if record:
        if source_type not in ['video', 'usb']:
            print('Recording only works for video and camera sources on Raspberry Pi. Please try again.')
            sys.exit(0)
        if not resolution:
            print('Please specify resolution to record video at.')
            sys.exit(0)
    return True


class RaspberryPiConfig:
    """Raspberry Pi 5 optimized configuration class."""

    # File extension lists (same as main config)
    IMG_EXTENSIONS = ['.jpg', '.JPG', '.jpeg', '.JPEG', '.png', '.PNG', '.bmp', '.BMP']
    VID_EXTENSIONS = ['.avi', '.mov', '.mp4', '.mkv', '.wmv']

    # Raspberry Pi 5 optimized settings
    RECORD_FILENAME = 'demo1.avi'
    RECORD_FPS = 15  # Lower FPS for RPi

    # Performance optimized settings for RPi 5
    FPS_BUFFER_LENGTH = 100  # Smaller buffer for memory

    # Raspberry Pi 5 hardware optimizations
    RPI_MODEL_SIZE = 'nano'  # Use smallest YOLO model
    RPI_CONFIDENCE_THRESHOLD = 0.3  # Lower threshold for better detection
    RPI_PROCESSING_RESOLUTION = (320, 240)  # Lower resolution for performance

    # Memory and threading optimizations for ARM64
    MAX_WORKERS = 2  # Limited workers for RPi memory
    OMP_NUM_THREADS = 2  # OpenMP threads for ARM64
    MEMORY_LIMIT_MB = 2048  # Conservative memory limit for RPi 5 (2GB)

    # Camera optimizations for Raspberry Pi Camera Module
    CAMERA_WARMUP_TIME = 2.0  # Camera warmup in seconds
    CAMERA_SETTINGS = {
        'width': 640,
        'height': 480,
        'fps': 15,
        'format': 'MJPG'  # Hardware-accelerated format
    }

    # Model optimization settings
    MODEL_CACHE_DIR = '/tmp/retina_models'  # Use RAM for model caching
    ENABLE_MODEL_QUANTIZATION = True  # Enable model quantization for ARM64

    @classmethod
    def get_optimized_settings(cls) -> dict:
        """Get Raspberry Pi 5 optimized settings."""
        return {
            'model_size': cls.RPI_MODEL_SIZE,
            'confidence_threshold': cls.RPI_CONFIDENCE_THRESHOLD,
            'processing_resolution': cls.RPI_PROCESSING_RESOLUTION,
            'max_workers': cls.MAX_WORKERS,
            'omp_threads': cls.OMP_NUM_THREADS,
            'memory_limit': cls.MEMORY_LIMIT_MB,
            'fps_target': cls.RECORD_FPS,
            'camera_warmup': cls.CAMERA_WARMUP_TIME,
            'camera_settings': cls.CAMERA_SETTINGS,
            'model_cache_dir': cls.MODEL_CACHE_DIR,
            'enable_quantization': cls.ENABLE_MODEL_QUANTIZATION
        }

    @classmethod
    def print_optimization_info(cls):
        """Print Raspberry Pi optimization information."""
        print("=== Raspberry Pi 5 Optimizations Enabled ===")
        print(f"Model Size: {cls.RPI_MODEL_SIZE}")
        print(f"Confidence Threshold: {cls.RPI_CONFIDENCE_THRESHOLD}")
        print(f"Processing Resolution: {cls.RPI_PROCESSING_RESOLUTION}")
        print(f"Max Workers: {cls.MAX_WORKERS}")
        print(f"Memory Limit: {cls.MEMORY_LIMIT_MB}MB")
        print(f"FPS Target: {cls.RECORD_FPS}")
        print("Camera optimizations: Enabled")
        print("Model quantization: Enabled")
        print("=" * 50)
