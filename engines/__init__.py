"""
Vision Engines Package

This package contains different computer vision engine implementations
that can be easily swapped in and out of the Retina API server.

Located in retina/vision_engines/ for better project organization.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
from datetime import datetime


class VisionEngine(ABC):
    """
    Abstract base class for vision engines.

    All vision engines must implement these methods to be compatible
    with the Retina API server.
    """

    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """
        Initialize the vision engine with configuration.

        Args:
            config: Configuration dictionary containing model paths,
                   thresholds, and other engine-specific settings

        Returns:
            bool: True if initialization successful, False otherwise
        """
        pass

    @abstractmethod
    def detect_objects(self, image: np.ndarray, confidence_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """
        Detect objects in an image.

        Args:
            image: Input image as numpy array (BGR format)
            confidence_threshold: Minimum confidence for detections

        Returns:
            List of detection dictionaries with keys:
            - class_name: Name of detected object class
            - confidence: Confidence score (0-1)
            - bbox: Bounding box coordinates (xmin, ymin, xmax, ymax)
            - class_idx: Class index in model
        """
        pass

    @abstractmethod
    def identify_person(self, image: np.ndarray, name: Optional[str] = None) -> Dict[str, Any]:
        """
        Identify a person from an image.

        Args:
            image: Input image as numpy array
            name: Optional name hint for identification

        Returns:
            Dictionary containing:
            - id: Camera/source identifier
            - name: Identified name or "unknown"
            - similarity: Similarity score (0-1)
            - confidence: Confidence level ("high", "medium", "low")
            - metadata: Additional metadata (relationshipType, lastSeen, etc.)
        """
        pass

    @abstractmethod
    def capture_frame(self, camera_id: str = "camera1") -> Dict[str, Any]:
        """
        Capture a frame from the specified camera.

        Args:
            camera_id: Identifier for the camera source

        Returns:
            Dictionary containing:
            - message: Success message
            - image: Base64 encoded image data
            - timestamp: ISO format timestamp
        """
        pass

    @abstractmethod
    def start_realtime_observation(self, camera_id: str = "camera1") -> Any:
        """
        Start real-time observation from camera.

        Args:
            camera_id: Identifier for the camera source

        Returns:
            Generator or iterator yielding observation results
        """
        pass

    @abstractmethod
    def stop_realtime_observation(self) -> bool:
        """
        Stop real-time observation.

        Returns:
            bool: True if stopped successfully
        """
        pass

    @abstractmethod
    def get_engine_info(self) -> Dict[str, Any]:
        """
        Get information about the vision engine.

        Returns:
            Dictionary containing engine metadata (name, version, capabilities, etc.)
        """
        pass


class DetectionResult:
    """Standardized detection result format."""

    def __init__(self, class_name: str, confidence: float, bbox: Tuple[int, int, int, int],
                 class_idx: int = -1):
        self.class_name = class_name
        self.confidence = confidence
        self.bbox = bbox  # (xmin, ymin, xmax, ymax)
        self.class_idx = class_idx

    def to_dict(self) -> Dict[str, Any]:
        return {
            'class_name': self.class_name,
            'confidence': self.confidence,
            'bbox': self.bbox,
            'class_idx': self.class_idx
        }


class IdentificationResult:
    """Standardized person identification result format."""

    def __init__(self, camera_id: str, name: str, similarity: float, confidence: str,
                 metadata: Optional[Dict[str, Any]] = None):
        self.camera_id = camera_id
        self.name = name
        self.similarity = similarity
        self.confidence = confidence  # "high", "medium", "low"
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.camera_id,
            'name': self.name,
            'similarity': self.similarity,
            'confidence': self.confidence,
            'metadata': self.metadata
        }


class CaptureResult:
    """Standardized capture result format."""

    def __init__(self, camera_id: str, image_data: str, timestamp: Optional[str] = None):
        self.camera_id = camera_id
        self.image_data = image_data  # Base64 encoded
        self.timestamp = timestamp or datetime.utcnow().isoformat() + "Z"

    def to_dict(self) -> Dict[str, Any]:
        return {
            'message': f'Image captured successfully from {self.camera_id}',
            'image': self.image_data,
            'timestamp': self.timestamp
        }
