"""
Visualization module for YOLO object detection.
"""

import cv2 # pylint: disable=import-error
from config import Config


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
    
    def draw_info(self, frame, fps=None, object_count=0, mode=None, emotion=None, emotion_explanation=""):
        """
        Draw information like FPS, object count, mode, and emotion on the frame.
        
        Args:
            frame: Input image frame
            fps: Current FPS value
            object_count: Number of detected objects
            mode: Current system mode
            emotion: Current emotion
            emotion_explanation: Explanation for the current emotion
            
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
        
        # Draw mode and emotion information
        if mode is not None:
            # Define colors for mode and emotion
            mode_colors = {
                'FOCUS': (255, 0, 255),  # Magenta
                'CHILL': (0, 255, 255)   # Cyan
            }
            emotion_colors = {
                'ANGRY': (0, 0, 255),    # Red
                'HAPPY': (0, 255, 0),    # Green
                'NORMAL': (255, 255, 0)  # Yellow
            }
            
            mode_color = mode_colors.get(mode, (255, 255, 255))
            emotion_color = emotion_colors.get(emotion, (255, 255, 255)) if emotion else (255, 255, 255)
            
            # Draw mode
            cv2.putText(
                frame,
                f'MODE: {mode}',
                (10, 80),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                mode_color,
                2
            )
            
            # Draw emotion
            if emotion is not None:
                cv2.putText(
                    frame,
                    f'EMOTION: {emotion}',
                    (10, 110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    emotion_color,
                    2
                )
                
                # Draw emotion explanation if provided
                if emotion_explanation:
                    # Split long explanations into multiple lines
                    max_chars = 50
                    if len(emotion_explanation) > max_chars:
                        words = emotion_explanation.split()
                        lines = []
                        current_line = ""
                        for word in words:
                            if len(current_line + word) < max_chars:
                                current_line += word + " "
                            else:
                                lines.append(current_line.strip())
                                current_line = word + " "
                        if current_line:
                            lines.append(current_line.strip())
                    else:
                        lines = [emotion_explanation]
                    
                    # Draw explanation lines
                    for i, line in enumerate(lines[:2]):  # Max 2 lines
                        cv2.putText(
                            frame,
                            line,
                            (10, 140 + i * 25),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.5,
                            (200, 200, 200),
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
