"""
Visualization module for YOLO object detection.
"""

import cv2 # pylint: disable=import-error
from core.config import Config


class Visualizer:
    """Class for visualizing detection results."""
    
    def __init__(self, bbox_colors=None):
        """
        Initialize the visualizer.
        
        Args:
            bbox_colors: List of colors for bounding boxes
        """
        self.bbox_colors = bbox_colors or Config.BBOX_COLORS
    
    def draw_detections(self, frame, detections):
        """
        Draw detection bounding boxes and labels on the frame.
        
        Args:
            frame: Input image frame
            detections: List of detection results from YOLODetector
            
        Returns:
            frame: Frame with detections drawn
        """
        for detection in detections:
            xmin, ymin, xmax, ymax = detection['bbox']
            class_idx = detection['class_idx']
            class_name = detection['class_name']
            conf = detection['confidence']
            
            # Get color for this class
            color = self.bbox_colors[class_idx % len(self.bbox_colors)]
            
            # Draw bounding box
            cv2.rectangle(frame, (xmin, ymin), (xmax, ymax), color, 2)
            
            # Draw label
            label = f'{class_name}: {int(conf*100)}%'
            self._draw_label(frame, label, xmin, ymin, color)
        
        return frame
    
    def _draw_label(self, frame, label, x, y, color):
        """Draw a label with background."""
        label_size, base_line = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        y_min = max(y, label_size[1] + 10)  # Make sure not to draw label too close to top of window
        
        # Draw background rectangle for text
        cv2.rectangle(
            frame, 
            (x, y_min - label_size[1] - 10), 
            (x + label_size[0], y_min + base_line - 10), 
            color, 
            cv2.FILLED 
        )
        
        # Draw text
        cv2.putText(
            frame,
            label,
            (x, y_min - 7),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 0),
            1
        )
    
    def draw_info(self, frame, fps=None, object_count=0):
        """
        Draw information like FPS, object count on the frame.
        
        Args:
            frame: Input image frame
            fps: Current FPS value
            object_count: Number of detected objects
            
        Returns:
            frame: Frame with information drawn
        """
        # Draw FPS if available
        if fps is not None:
            cv2.putText(
                frame,
                f'FPS: {fps:.2f}',
                (10, 20),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )
        
        # Draw object count
        cv2.putText(
            frame,
            f'Objects: {object_count}',
            (10, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2
        )
        
        return frame
    
    def draw_face_recognition_status(self, frame, mode, status_info):
        """
        Draw facial recognition mode and status information.
        
        Args:
            frame: Input image frame
            mode: Current FR mode (FRMode enum)
            status_info: Status information dictionary
            
        Returns:
            frame: Frame with FR status drawn
        """
        # Import FRMode here to avoid circular imports
        from controllers.facial_recognition_controller import FRMode
        
        # Define colors for different modes
        mode_colors = {
            FRMode.DISABLED: (128, 128, 128),  # Gray
            FRMode.CAPTURE: (0, 165, 255),     # Orange
            FRMode.TRAINING: (0, 255, 255),    # Yellow
            FRMode.RECOGNITION: (0, 255, 0)    # Green
        }
        
        color = mode_colors.get(mode, (255, 255, 255))
        
        # Draw mode indicator in top-right corner
        mode_text = f"FR Mode: {mode.name}"
        text_size = cv2.getTextSize(mode_text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        x_pos = frame.shape[1] - text_size[0] - 10
        
        cv2.putText(
            frame,
            mode_text,
            (x_pos, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )
        
        # Draw status message if available
        if status_info.get('message'):
            cv2.putText(
                frame,
                status_info['message'],
                (x_pos, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                color,
                1
            )
        
        return frame


class Recorder:
    """Class for recording video output."""
    
    def __init__(self, filename, fps, width, height):
        """
        Initialize the video recorder.
        
        Args:
            filename: Output filename
            fps: Frames per second
            width: Frame width
            height: Frame height
        """
        self.recorder = cv2.VideoWriter(
            filename,
            cv2.VideoWriter_fourcc(*'MJPG'),
            fps,
            (width, height)
        )
    
    def write(self, frame):
        """Write a frame to the video."""
        self.recorder.write(frame)
    
    def release(self):
        """Release the video writer."""
        self.recorder.release()
