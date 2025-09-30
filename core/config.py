"""
Generic configuration module for Retina computer vision system.
Handles command-line arguments and configuration settings.
"""

import os
import sys
import argparse


def parse_arguments():
    """Parse command-line arguments for the computer vision application."""
    parser = argparse.ArgumentParser()
    parser.add_argument('--engine', help='Detection engine to use (e.g., "yolo")',
                        default='yolo')
    parser.add_argument('--model', help='Path to model file (required for YOLO and similar engines)')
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


def parse_resolution(resolution_str: str):
    """Parse the resolution string into width and height."""
    if resolution_str:
        try:
            width, height = map(int, resolution_str.split('x'))
            return width, height
        except ValueError:
            print(f"Invalid resolution format: {resolution_str}. Expected format: WIDTHxHEIGHT (e.g., 640x480)")
            sys.exit(0)
    return None, None


def validate_recording_settings(record: bool, source_type: str, resolution: str) -> bool:
    """Validate recording settings."""
    if record:
        if source_type not in ['video', 'usb']:
            print('Recording only works for video and camera sources. Please try again.')
            sys.exit(0)
        if not resolution:
            print('Please specify resolution to record video at.')
            sys.exit(0)
    return True


class Config:
    """Generic configuration class to store all settings."""

    # File extension lists
    IMG_EXTENSIONS = ['.jpg', '.JPG', '.jpeg', '.JPEG', '.png', '.PNG', '.bmp', '.BMP']
    VID_EXTENSIONS = ['.avi', '.mov', '.mp4', '.mkv', '.wmv']

    # Recording settings
    RECORD_FILENAME = 'demo1.avi'
    RECORD_FPS = 30

    # FPS calculation settings
    FPS_BUFFER_LENGTH = 200

    # Visualization settings
    BBOX_COLORS = [
        (164, 120, 87), (68, 148, 228), (93, 97, 209), (178, 182, 133), (88, 159, 106),
        (96, 202, 231), (159, 124, 168), (169, 162, 241), (98, 118, 150), (172, 176, 184)
    ]
