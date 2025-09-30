"""
YOLO-specific configuration for Retina computer vision system.
"""

import os
import sys
import argparse
from typing import Tuple


def parse_yolo_arguments():
    """Parse command-line arguments specific to YOLO detection."""
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', help='Path to YOLO model file (example: "runs/detect/train/weights/best.pt")',
                        required=True)
    parser.add_argument('--source', help='Image source, can be image file ("test.jpg"), \
                        image folder ("test_dir"), video file ("testvid.mp4"), index of USB camera ("usb0"), or index of Picamera ("picamera0")',
                        required=True)
    parser.add_argument('--thresh', help='Minimum confidence threshold for displaying detected objects (example: "0.4")',
                        default=0.5)
    parser.add_argument('--resolution', help='Resolution in WxH to display inference results at (example: "640x480"), \
                        otherwise, match source resolution',
                        default=None)
    parser.add_argument('--record', help='Record results from video or webcam and save it as "demo1.avi". Must specify --resolution argument to record.',
                        action='store_true')

    return parser.parse_args()


def validate_yolo_model_path(model_path: str) -> bool:
    """Validate that the YOLO model file exists."""
    if not os.path.exists(model_path):
        print('ERROR: Model path is invalid or model was not found. Make sure the model filename was entered correctly.')
        sys.exit(0)
    return True


def parse_yolo_resolution(resolution_str: str) -> Tuple[int, int]:
    """Parse the resolution string into width and height for YOLO."""
    if resolution_str:
        try:
            width, height = map(int, resolution_str.split('x'))
            return width, height
        except ValueError:
            print(f"Invalid resolution format: {resolution_str}. Expected format: WIDTHxHEIGHT (e.g., 640x480)")
            sys.exit(0)
    return None, None


def validate_yolo_recording_settings(record: bool, source_type: str, resolution: str) -> bool:
    """Validate recording settings for YOLO."""
    if record:
        if source_type not in ['video', 'usb']:
            print('Recording only works for video and camera sources. Please try again.')
            sys.exit(0)
        if not resolution:
            print('Please specify resolution to record video at.')
            sys.exit(0)
    return True


class YOLOConfig:
    """YOLO-specific configuration constants."""

    # Recording settings
    RECORD_FILENAME = 'demo1.avi'
    RECORD_FPS = 30
