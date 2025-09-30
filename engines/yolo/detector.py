"""
YOLO object detection engine for Retina computer vision system.
"""

from ultralytics import YOLO # pylint: disable=import-error
from typing import List, Dict, Any
from core.engine import DetectionEngine, DetectionResult


class YOLODetector(DetectionEngine):
    """
    YOLO-based object detection engine.

    This class handles YOLO model loading and inference for object detection tasks.
    Implements the DetectionEngine interface for engine-agnostic usage.
    """

    def __init__(self, model_path: str):
        """
        Initialize the YOLO detector.

        Args:
            model_path: Path to the YOLO model file
        """
        self.model = YOLO(model_path, task='detect')
        self.labels = self.model.names

    def detect(self, frame: Any, conf_threshold: float = 0.5, **kwargs) -> tuple[List[DetectionResult], int]:
        """
        Run object detection on a frame.

        Args:
            frame: Input image frame
            conf_threshold: Confidence threshold for detections
            **kwargs: Additional engine-specific parameters (verbose, etc.)

        Returns:
            Tuple of (detections, object_count) where:
            - detections: List of DetectionResult objects
            - object_count: Number of detected objects above threshold
        """
        verbose = kwargs.get('verbose', False)

        # Run inference on frame
        results = self.model(frame, verbose=verbose)

        # Extract results
        detections = results[0].boxes

        # Process detections
        processed_detections = []
        object_count = 0

        for i in range(len(detections)):
            # Get bounding box coordinates
            xyxy_tensor = detections[i].xyxy.cpu()
            xyxy = xyxy_tensor.numpy().squeeze()
            xmin, ymin, xmax, ymax = xyxy.astype(int)

            # Get bounding box class ID and name
            class_idx = int(detections[i].cls.item())
            class_name = self.labels[class_idx]

            # Get bounding box confidence
            conf = detections[i].conf.item()

            # Only include detections above threshold
            if conf > conf_threshold:
                detection_result = DetectionResult(
                    bbox=(xmin, ymin, xmax, ymax),
                    class_name=class_name,
                    confidence=conf,
                    class_idx=class_idx
                )
                processed_detections.append(detection_result)
                object_count += 1

        return processed_detections, object_count

    def get_available_labels(self) -> Dict[int, str]:
        """
        Get the class labels that this engine can detect.

        Returns:
            Dictionary mapping class indices to class names
        """
        return self.labels.copy()
