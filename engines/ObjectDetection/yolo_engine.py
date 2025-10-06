"""
YOLO Object Detection Engine

This module provides a YOLO-based object detection engine that implements the
VisionEngine interface. It wraps the Ultralytics YOLO model with a standardized
API suitable for integration with FastAPI and other applications.
"""

import sys
from pathlib import Path
from typing import Dict, Any, List, Tuple
import numpy as np

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from engines import VisionEngine
from ultralytics import YOLO


class YOLOEngine(VisionEngine):
    """
    YOLO Object Detection Engine implementing the VisionEngine interface.
    
    This engine wraps the Ultralytics YOLO model and provides a standardized
    interface for object detection that can be easily integrated with FastAPI
    or other applications.
    """
    
    def __init__(self):
        """Initialize the YOLO engine."""
        self.model = None
        self.labels = None
        self._initialized = False
        self._model_path = None
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """
        Initialize the YOLO engine with configuration parameters.
        
        Args:
            config: Configuration dictionary with keys:
                - model_path: Path to the YOLO model file (required)
                - task: YOLO task type (default: 'detect')
                
        Returns:
            bool: True if initialization successful, False otherwise
        """
        try:
            # Get model path from config
            model_path = config.get('model_path')
            if not model_path:
                raise ValueError("model_path is required in config")
            
            # Get task type (default to 'detect')
            task = config.get('task', 'detect')
            
            # Initialize YOLO model
            self.model = YOLO(model_path, task=task)
            self.labels = self.model.names
            self._model_path = model_path
            self._initialized = True
            
            print(f"[INFO] YOLO Engine initialized with model: {model_path}")
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to initialize YOLO Engine: {e}")
            self._initialized = False
            return False
    
    def detect_objects(self, image: np.ndarray, confidence_threshold: float = 0.5) -> Tuple[List[Dict[str, Any]], int]:
        """
        Detect objects in an image using YOLO.
        
        Args:
            image: Input image as numpy array
            confidence_threshold: Minimum confidence threshold for detections
            
        Returns:
            Tuple containing:
            - List of detection dictionaries with keys: bbox, class_idx, class_name, confidence
            - Total count of detected objects
        """
        if not self.is_initialized():
            raise RuntimeError("YOLO Engine not initialized. Call initialize() first.")
        
        try:
            # Run inference on image
            results = self.model(image, verbose=False)
            
            # Extract detection results
            detections = results[0].boxes
            
            # Process detections
            processed_detections = []
            object_count = 0
            
            if detections is not None and len(detections) > 0:
                for i in range(len(detections)):
                    # Get bounding box coordinates
                    xyxy_tensor = detections[i].xyxy.cpu()
                    xyxy = xyxy_tensor.numpy().squeeze()
                    xmin, ymin, xmax, ymax = xyxy.astype(int)
                    
                    # Get class information
                    class_idx = int(detections[i].cls.item())
                    class_name = self.labels[class_idx]
                    
                    # Get confidence score
                    confidence = detections[i].conf.item()
                    
                    # Only include detections above threshold
                    if confidence > confidence_threshold:
                        detection_info = {
                            'bbox': (xmin, ymin, xmax, ymax),
                            'class_idx': class_idx,
                            'class_name': class_name,
                            'confidence': confidence
                        }
                        processed_detections.append(detection_info)
                        object_count += 1
            
            return processed_detections, object_count
            
        except Exception as e:
            print(f"[ERROR] Detection failed: {e}")
            return [], 0
    
    def get_engine_info(self) -> Dict[str, Any]:
        """
        Get information about the YOLO engine.
        
        Returns:
            Dict containing engine information
        """
        info = {
            'name': 'YOLO Object Detection Engine',
            'version': '1.0.0',
            'description': 'YOLO-based object detection using Ultralytics',
            'capabilities': ['object_detection', 'real_time_processing', 'ncnn_support'],
            'initialized': self._initialized,
            'model_path': self._model_path if self._initialized else None,
            'supported_formats': ['images', 'video', 'camera_feed'],
            'output_format': 'bounding_boxes_with_confidence'
        }
        
        if self._initialized and self.labels:
            info['available_classes'] = list(self.labels.values())
            info['num_classes'] = len(self.labels)
        
        return info
    
    def get_class_names(self) -> List[str]:
        """
        Get list of available class names.
        
        Returns:
            List of class names that can be detected
        """
        if not self.is_initialized():
            return []
        return list(self.labels.values()) if self.labels else []
    
    def get_class_name(self, class_idx: int) -> str:
        """
        Get class name for a given class index.
        
        Args:
            class_idx: Class index
            
        Returns:
            Class name string
        """
        if not self.is_initialized() or not self.labels:
            return "unknown"
        return self.labels.get(class_idx, "unknown")


def create_yolo_engine(model_path: str, task: str = 'detect') -> YOLOEngine:
    """
    Factory function to create and initialize a YOLO engine.
    
    Args:
        model_path: Path to the YOLO model file
        task: YOLO task type (default: 'detect')
        
    Returns:
        Initialized YOLOEngine instance
        
    Raises:
        RuntimeError: If initialization fails
    """
    engine = YOLOEngine()
    config = {
        'model_path': model_path,
        'task': task
    }
    
    if not engine.initialize(config):
        raise RuntimeError(f"Failed to initialize YOLO engine with model: {model_path}")
    
    return engine


# Example usage for testing
if __name__ == "__main__":
    
    # Example usage
    try:
        # Create and initialize engine
        engine = create_yolo_engine('yolo11n_ncnn_model')
        
        # Get engine info
        info = engine.get_engine_info()
        print("Engine Info:", info)
        
        # Example detection (would need actual image)
        # detections, count = engine.detect_objects(image, confidence_threshold=0.5)
        # print(f"Detected {count} objects")
        
    except Exception as e:
        print(f"Example failed: {e}")
