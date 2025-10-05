"""
Vision Engine Architecture

This module provides abstract base classes for vision engines that can be used
across different computer vision tasks. The architecture is designed to support
easy integration with FastAPI and other applications.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Tuple
import numpy as np
from enum import Enum


class DetectionResult:
    """
    Standardized detection result format for all vision engines.
    """
    
    def __init__(self, bbox: Tuple[int, int, int, int], class_idx: int, 
                 class_name: str, confidence: float):
        """
        Initialize a detection result.
        
        Args:
            bbox: Bounding box coordinates (xmin, ymin, xmax, ymax)
            class_idx: Class index/ID
            class_name: Human-readable class name
            confidence: Detection confidence score (0.0 to 1.0)
        """
        self.bbox = bbox
        self.class_idx = class_idx
        self.class_name = class_name
        self.confidence = confidence
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert detection result to dictionary format."""
        return {
            'bbox': self.bbox,
            'class_idx': self.class_idx,
            'class_name': self.class_name,
            'confidence': self.confidence
        }


class VisionEngine(ABC):
    """
    Abstract base class for all vision engines.
    
    This class defines the standard interface that all vision engines must implement.
    It ensures consistency across different computer vision tasks and makes it easy
    to integrate engines with FastAPI or other applications.
    """
    
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """
        Initialize the vision engine with configuration parameters.
        
        Args:
            config: Configuration dictionary containing engine-specific parameters
            
        Returns:
            bool: True if initialization successful, False otherwise
        """
        pass
    
    @abstractmethod
    def detect_objects(self, image: np.ndarray, confidence_threshold: float = 0.5) -> Tuple[List[Dict[str, Any]], int]:
        """
        Detect objects in an image.
        
        Args:
            image: Input image as numpy array
            confidence_threshold: Minimum confidence threshold for detections
            
        Returns:
            Tuple containing:
            - List of detection dictionaries
            - Total count of detected objects
        """
        pass
    
    @abstractmethod
    def get_engine_info(self) -> Dict[str, Any]:
        """
        Get information about the engine.
        
        Returns:
            Dict containing engine information (name, version, capabilities, etc.)
        """
        pass
    
    def is_initialized(self) -> bool:
        """
        Check if the engine is properly initialized.
        
        Returns:
            bool: True if initialized, False otherwise
        """
        return hasattr(self, '_initialized') and self._initialized


class FRMode(Enum):
    """Facial Recognition operating modes."""
    DISABLED = 0
    CAPTURE = 1
    TRAINING = 2
    RECOGNITION = 3


class FacialRecognitionResult:
    """
    Standardized facial recognition result format.
    """
    
    def __init__(self, face_id: int, name: str, confidence: float, 
                 bbox: Tuple[int, int, int, int]):
        """
        Initialize a facial recognition result.
        
        Args:
            face_id: Recognized face ID
            name: Person's name
            confidence: Recognition confidence score
            bbox: Face bounding box coordinates (x, y, w, h)
        """
        self.face_id = face_id
        self.name = name
        self.confidence = confidence
        self.bbox = bbox
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert facial recognition result to dictionary format."""
        return {
            'face_id': self.face_id,
            'name': self.name,
            'confidence': self.confidence,
            'bbox': self.bbox
        }


class FacialRecognitionEngine(ABC):
    """
    Abstract base class for facial recognition engines.
    
    Simple orchestrator interface for facial recognition workflow.
    """
    
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the facial recognition engine."""
        pass
    
    @abstractmethod
    def set_mode(self, mode: FRMode) -> Dict[str, Any]:
        """Set the facial recognition mode."""
        pass
    
    @abstractmethod
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Process frame based on current mode."""
        pass


__all__ = ['VisionEngine', 'DetectionResult', 'FacialRecognitionEngine', 
           'FacialRecognitionResult', 'FRMode']