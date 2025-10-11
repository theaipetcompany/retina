"""
Vision Stream Service

Service for processing frames and streaming vision data to AI Pet emotion systems
via WebSocket. Integrates YOLO object detection and facial recognition.
"""

import base64
import logging
import time
from datetime import datetime
from typing import Optional, Dict, Any
import numpy as np
import cv2

from server.schemas.vision_stream import (
    VisionStreamFrame,
    VisionStreamConfig,
    DetectedObject,
    RecognizedFace,
)


class VisionStreamService:
    """
    Service for processing camera frames and generating vision stream data.
    
    This service integrates:
    - YOLO object detection
    - Facial recognition
    - Frame encoding
    - FPS calculation
    
    Designed for real-time streaming to AI Pet emotion microservices.
    """
    
    def __init__(
        self,
        yolo_engine,
        fr_engine,
        logger: Optional[logging.Logger] = None
    ):
        """
        Initialize the vision stream service.
        
        Args:
            yolo_engine: YOLO object detection engine instance
            fr_engine: Facial recognition engine instance
            logger: Optional logger instance
        """
        self.yolo_engine = yolo_engine
        self.fr_engine = fr_engine
        self.logger = logger or logging.getLogger(__name__)
        
        # State management
        self.frame_number = 0
        self.is_streaming = False
        self.last_frame_time = time.time()
        self.fps = 0.0
        
        self.logger.info("VisionStreamService initialized")
    
    def process_frame(
        self,
        frame: np.ndarray,
        config: VisionStreamConfig
    ) -> VisionStreamFrame:
        """
        Process a single frame and generate vision stream data.
        
        Args:
            frame: Input frame as numpy array (BGR format from OpenCV)
            config: Stream configuration
            
        Returns:
            VisionStreamFrame with all detection and recognition results
        """
        # Increment frame number
        self.frame_number += 1
        
        # Calculate FPS
        current_time = time.time()
        time_diff = current_time - self.last_frame_time
        if time_diff > 0:
            self.fps = 1.0 / time_diff
        self.last_frame_time = current_time
        
        # Get frame dimensions
        height, width = frame.shape[:2]
        
        # Initialize result containers
        detected_objects = []
        object_count = 0
        recognized_faces = []
        face_count = 0
        
        # Run object detection if enabled
        if config.enable_object_detection and self.yolo_engine:
            try:
                detections, count = self.yolo_engine.detect_objects(
                    frame,
                    confidence_threshold=config.detection_confidence
                )
                object_count = count
                
                # Convert to schema objects
                for det in detections:
                    detected_objects.append(
                        DetectedObject(
                            class_name=det['class_name'],
                            class_idx=det['class_idx'],
                            confidence=det['confidence'],
                            bbox=list(det['bbox']) if config.debug_mode else None
                        )
                    )
                
                self.logger.debug(f"Detected {object_count} objects in frame {self.frame_number}")
                
            except Exception as e:
                self.logger.error(f"Object detection failed: {e}")
                # Continue processing even if detection fails
        
        # Run facial recognition if enabled
        if config.enable_face_recognition and self.fr_engine:
            try:
                processed_frame, fr_status = self.fr_engine.process_frame(frame)
                
                # Extract recognized faces from status
                fr_data = fr_status.get('data', {})
                faces_list = fr_data.get('recognized_faces', [])
                
                if faces_list:
                    face_count = len(faces_list)
                    
                    # Convert to schema objects
                    for face in faces_list:
                        recognized_faces.append(
                            RecognizedFace(
                                name=face['name'],
                                person_id=face.get('id', face.get('person_id', 0)),  # Try 'id' first, then 'person_id', default to 0
                                confidence=face['confidence'],
                                bbox=face['bbox'] if config.debug_mode else None
                            )
                        )
                    
                    self.logger.debug(f"Recognized {face_count} faces in frame {self.frame_number}")
                
            except Exception as e:
                self.logger.error(f"Facial recognition failed: {e}")
                # Continue processing even if recognition fails
        
        # Encode frame to base64 if requested (debug mode only)
        frame_base64 = None
        if config.debug_mode and config.include_frame:
            try:
                # Encode frame as JPEG
                _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                frame_base64 = base64.b64encode(buffer).decode('utf-8')
            except Exception as e:
                self.logger.error(f"Frame encoding failed: {e}")
        
        # Build metadata (debug mode only)
        metadata = None
        if config.debug_mode:
            metadata = {
                'camera_id': config.camera_id,
                'source_type': 'camera',
                'model': 'yolo11n'
            }
        
        # Create vision stream frame (conditionally include debug fields)
        vision_frame = VisionStreamFrame(
            timestamp=datetime.now().isoformat(),
            frame_number=self.frame_number,
            detected_objects=detected_objects,
            object_count=object_count,
            recognized_faces=recognized_faces,
            face_count=face_count,
            # Debug mode fields
            fps=round(self.fps, 2) if config.debug_mode else None,
            frame_width=width if config.debug_mode else None,
            frame_height=height if config.debug_mode else None,
            frame_base64=frame_base64,
            metadata=metadata
        )
        
        return vision_frame
    
    def reset(self):
        """Reset the service state (e.g., frame counter)."""
        self.frame_number = 0
        self.last_frame_time = time.time()
        self.fps = 0.0
        self.logger.info("VisionStreamService reset")
    
    def start_streaming(self):
        """Mark streaming as active."""
        self.is_streaming = True
        self.reset()
        self.logger.info("Vision streaming started")
    
    def stop_streaming(self):
        """Mark streaming as inactive."""
        self.is_streaming = False
        self.logger.info("Vision streaming stopped")
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get current service status.
        
        Returns:
            Dict with service status information
        """
        return {
            'is_streaming': self.is_streaming,
            'frame_number': self.frame_number,
            'fps': round(self.fps, 2),
            'yolo_initialized': self.yolo_engine.is_initialized() if self.yolo_engine else False,
            'fr_initialized': self.fr_engine.is_initialized() if self.fr_engine else False
        }