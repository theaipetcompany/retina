"""
Utility functions for YOLO object detection.
"""

import os
import sys
import glob
import time
import numpy as np # pylint: disable=import-error
from core.config import Config


def determine_source_type(source_path):
    """
    Determine the type of input source (image, folder, video, usb camera, picamera).
    
    Args:
        source_path: Path or identifier for the input source
        
    Returns:
        tuple: (source_type, additional_info)
            source_type: 'image', 'folder', 'video', 'usb', or 'picamera'
            additional_info: Additional information like camera index if applicable
    """
    if os.path.isdir(source_path):
        return 'folder', None
    elif os.path.isfile(source_path):
        _, ext = os.path.splitext(source_path)
        if ext in Config.IMG_EXTENSIONS:
            return 'image', None
        elif ext in Config.VID_EXTENSIONS:
            return 'video', None
        else:
            print(f'File extension {ext} is not supported.')
            sys.exit(0)
    elif 'usb' in source_path:
        try:
            usb_idx = int(source_path[3:])
            return 'usb', usb_idx
        except ValueError:
            print(f'Invalid USB camera format: {source_path}. Expected format: usb0, usb1, etc.')
            sys.exit(0)
    elif 'picamera' in source_path:
        try:
            picam_idx = int(source_path[8:])
            return 'picamera', picam_idx
        except ValueError:
            print(f'Invalid Picamera format: {source_path}. Expected format: picamera0, picamera1, etc.')
            sys.exit(0)
    else:
        print(f'Input {source_path} is invalid. Please try again.')
        sys.exit(0)


def get_image_files_from_folder(folder_path):
    """Get a list of image files from a folder."""
    image_files = []
    file_list = glob.glob(folder_path + '/*')
    for file in file_list:
        _, file_ext = os.path.splitext(file)
        if file_ext in Config.IMG_EXTENSIONS:
            image_files.append(file)
    return image_files


class FPSCounter:
    """Class to calculate and track FPS."""
    
    def __init__(self, buffer_length=Config.FPS_BUFFER_LENGTH):
        self.buffer_length = buffer_length
        self.frame_rate_buffer = []
        self.avg_frame_rate = 0
        self.start_time = None
    
    def start(self):
        """Start timing a new frame."""
        self.start_time = time.perf_counter()
    
    def stop(self):
        """Stop timing the current frame and update FPS calculation."""
        if self.start_time is None:
            return
        
        stop_time = time.perf_counter()
        frame_rate = float(1 / (stop_time - self.start_time))
        
        # Update buffer
        if len(self.frame_rate_buffer) >= self.buffer_length:
            self.frame_rate_buffer.pop(0)
        self.frame_rate_buffer.append(frame_rate)
        
        # Calculate average FPS
        self.avg_frame_rate = np.mean(self.frame_rate_buffer)
        
        return frame_rate
    
    def get_fps(self):
        """Get the current average FPS."""
        return self.avg_frame_rate
