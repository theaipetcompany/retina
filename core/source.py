"""
Module for handling different input sources for YOLO object detection.
"""

import cv2 # pylint: disable=import-error
from core.utils import get_image_files_from_folder


class ImageSource:
    """Base class for image sources."""
    
    def __init__(self):
        self.frame = None
    
    def read(self):
        """Read a frame from the source."""
        raise NotImplementedError("Subclasses must implement read()")
    
    def release(self):
        """Release resources."""
        pass
    
    def set_resolution(self, width, height):
        """Set resolution for the source."""
        pass


class ImageFileSource(ImageSource):
    """Source for single image files."""
    
    def __init__(self, image_path):
        super().__init__()
        self.image_path = image_path
        self.read_complete = False
    
    def read(self):
        if self.read_complete:
            return False, None
        
        self.frame = cv2.imread(self.image_path)
        self.read_complete = True
        return True, self.frame


class ImageFolderSource(ImageSource):
    """Source for a folder of image files."""
    
    def __init__(self, folder_path, image_files):
        super().__init__()
        self.image_files = image_files
        self.current_index = 0
    
    def read(self):
        if self.current_index >= len(self.image_files):
            print('All images have been processed.')
            return False, None
        
        image_path = self.image_files[self.current_index]
        self.frame = cv2.imread(image_path)
        self.current_index += 1
        return True, self.frame


class VideoSource(ImageSource):
    """Source for video files."""
    
    def __init__(self, video_path):
        super().__init__()
        self.cap = cv2.VideoCapture(video_path)
        if not self.cap.isOpened():
            raise ValueError(f"Could not open video file: {video_path}")
    
    def read(self):
        ret, self.frame = self.cap.read()
        if not ret:
            print('Reached end of the video file.')
        return ret, self.frame
    
    def release(self):
        if self.cap:
            self.cap.release()
    
    def set_resolution(self, width, height):
        self.cap.set(3, width)
        self.cap.set(4, height)


class USBCameraSource(ImageSource):
    """Source for USB cameras."""
    
    def __init__(self, camera_index):
        super().__init__()
        self.cap = cv2.VideoCapture(camera_index)
        if not self.cap.isOpened():
            raise ValueError(f"Could not open USB camera at index: {camera_index}")
    
    def read(self):
        ret, self.frame = self.cap.read()
        if not ret or self.frame is None:
            print('Unable to read frames from the camera. This indicates the camera is disconnected or not working.')
        return ret, self.frame
    
    def release(self):
        if self.cap:
            self.cap.release()
    
    def set_resolution(self, width, height):
        self.cap.set(3, width)
        self.cap.set(4, height)


class PiCameraSource(ImageSource):
    """Source for Raspberry Pi camera."""
    
    def __init__(self, camera_index=0):
        super().__init__()
        try:
            from picamera2 import Picamera2
            self.cap = Picamera2()
            self.picamera_available = True
        except ImportError:
            print("Warning: picamera2 module not available. PiCamera will not work.")
            self.picamera_available = False
    
    def configure(self, width, height):
        if not self.picamera_available:
            return
        
        self.cap.configure(self.cap.create_video_configuration(
            main={"format": 'RGB888', "size": (width, height)}
        ))
        self.cap.start()
    
    def read(self):
        if not self.picamera_available:
            return False, None
        
        try:
            self.frame = self.cap.capture_array()
            if self.frame is None:
                print('Unable to read frames from the Picamera.')
                return False, None
            return True, self.frame
        except Exception as e:
            print(f"Error reading from PiCamera: {e}")
            return False, None
    
    def release(self):
        if self.picamera_available and self.cap:
            self.cap.stop()


def create_source(source_type, source_path, additional_info=None, width=None, height=None):
    """
    Factory function to create the appropriate source based on type.
    
    Args:
        source_type: Type of source ('image', 'folder', 'video', 'usb', 'picamera')
        source_path: Path to the source
        additional_info: Additional information like camera index
        width: Width for resolution setting (optional)
        height: Height for resolution setting (optional)
        
    Returns:
        An initialized source object
    """
    if source_type == 'image':
        return ImageFileSource(source_path)
    
    elif source_type == 'folder':
        image_files = get_image_files_from_folder(source_path)
        return ImageFolderSource(source_path, image_files)
    
    elif source_type == 'video':
        source = VideoSource(source_path)
        if width and height:
            source.set_resolution(width, height)
        return source
    
    elif source_type == 'usb':
        camera_index = additional_info if additional_info is not None else 0
        source = USBCameraSource(camera_index)
        if width and height:
            source.set_resolution(width, height)
        return source
    
    elif source_type == 'picamera':
        camera_index = additional_info if additional_info is not None else 0
        source = PiCameraSource(camera_index)
        if width and height:
            source.configure(width, height)
        return source
    
    else:
        raise ValueError(f"Unknown source type: {source_type}")
