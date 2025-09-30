"""
Abstract base classes for detection engines in Retina computer vision system.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Tuple, Any, Optional


class DetectionResult:
    """Represents a single detection result."""

    def __init__(self, bbox: Tuple[int, int, int, int], class_name: str,
                 confidence: float, class_idx: Optional[int] = None):
        """
        Initialize a detection result.

        Args:
            bbox: Bounding box coordinates (xmin, ymin, xmax, ymax)
            class_name: Name of the detected class
            confidence: Confidence score for the detection
            class_idx: Optional class index for the detection
        """
        self.bbox = bbox
        self.class_name = class_name
        self.confidence = confidence
        self.class_idx = class_idx


class DetectionEngine(ABC):
    """
    Abstract base class for all detection engines.

    This interface defines the contract that all detection engines must follow,
    allowing the core system to work with different detection backends.
    """

    @abstractmethod
    def detect(self, frame: Any, conf_threshold: float = 0.5, **kwargs) -> Tuple[List[DetectionResult], int]:
        """
        Run detection on a frame.

        Args:
            frame: Input image frame
            conf_threshold: Confidence threshold for detections
            **kwargs: Additional engine-specific parameters

        Returns:
            Tuple of (detections, object_count) where:
            - detections: List of DetectionResult objects
            - object_count: Number of detected objects above threshold
        """
        pass

    @abstractmethod
    def get_available_labels(self) -> Dict[int, str]:
        """
        Get the class labels that this engine can detect.

        Returns:
            Dictionary mapping class indices to class names
        """
        pass

    def warmup(self) -> None:
        """
        Warm up the engine if needed (e.g., load models into memory).
        Default implementation does nothing.
        """
        pass

    def cleanup(self) -> None:
        """
        Clean up resources when the engine is no longer needed.
        Default implementation does nothing.
        """
        pass


class EngineFactory:
    """Factory for creating detection engines."""

    _engines = {}

    @classmethod
    def register_engine(cls, name: str, engine_class: type):
        """Register a detection engine class."""
        cls._engines[name] = engine_class

    @classmethod
    def create_engine(cls, name: str, **kwargs) -> DetectionEngine:
        """
        Create a detection engine instance.

        Args:
            name: Name of the engine to create
            **kwargs: Arguments to pass to the engine constructor

        Returns:
            DetectionEngine instance

        Raises:
            ValueError: If the engine name is not registered
        """
        if name not in cls._engines:
            available = ', '.join(cls._engines.keys())
            raise ValueError(f"Unknown engine '{name}'. Available engines: {available}")

        engine_class = cls._engines[name]
        return engine_class(**kwargs)

    @classmethod
    def get_available_engines(cls) -> List[str]:
        """Get list of available engine names."""
        return list(cls._engines.keys())
