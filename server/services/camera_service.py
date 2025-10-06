import base64
import logging
from datetime import datetime
from typing import Dict, Any

import cv2
import numpy as np
from fastapi import HTTPException


class CameraService:
    def __init__(self, logger: logging.Logger):
        self.logger = logger
    
    def capture_image(self, camera_id: int = 0) -> Dict[str, Any]:
        try:
            # Initialize camera
            cap = cv2.VideoCapture(camera_id)
            if not cap.isOpened():
                self.logger.error(f"Cannot access camera {camera_id}")
                raise HTTPException(
                    status_code=500, 
                    detail=f"Cannot access camera {camera_id}"
                )
            
            # Capture frame
            ret, frame = cap.read()
            cap.release()
            
            if not ret or frame is None:
                self.logger.error("Failed to capture image from camera")
                raise HTTPException(
                    status_code=500, 
                    detail="Failed to capture image"
                )
            
            # Get frame dimensions
            height, width = frame.shape[:2]
            
            # Encode image to base64
            _, buffer = cv2.imencode('.jpg', frame)
            image_base64 = base64.b64encode(buffer.tobytes()).decode('utf-8')
            
            # Get current timestamp
            timestamp = datetime.now().isoformat()
            
            self.logger.info(f"Successfully captured image: {width}x{height}")
            
            return {
                "image_base64": image_base64,
                "timestamp": timestamp,
                "width": width,
                "height": height
            }
            
        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error during capture: {e}")
            raise HTTPException(
                status_code=500, 
                detail=f"Capture error: {str(e)}"
            )