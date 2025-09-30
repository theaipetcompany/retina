"""
YOLO Vision Engine Implementation

This module contains the YOLO-based vision engine that implements
the VisionEngine interface for the Retina API server.
"""

import base64
import cv2
import numpy as np
from typing import Dict, List, Optional, Any, Generator
from datetime import datetime
import time

# Import the existing YOLO demo components
from yolo.src.model import YOLODetector
from yolo.src.emotion_system import EmotionSystem, Mode, Emotion
from yolo.src.source import create_source, determine_source_type
from yolo.src.config import Config, validate_model_path
from vision_engines import VisionEngine, DetectionResult, IdentificationResult, CaptureResult


class YOLOVisionEngine(VisionEngine):
    """
    YOLO-based vision engine implementation.

    This engine uses the existing YOLO demo code but wraps it in the
    standardized VisionEngine interface for easy integration with the server.
    """

    def __init__(self):
        self.detector = None
        self.emotion_system = None
        self.current_source = None
        self.is_initialized = False
        self.realtime_active = False
        self.last_frame_time = 0
        self.frame_interval = 1.0 / 30  # 30 FPS for real-time

    def initialize(self, config: Dict[str, Any]) -> bool:
        """
        Initialize the YOLO vision engine.

        Args:
            config: Configuration containing model_path, confidence_threshold, etc.

        Returns:
            bool: True if initialization successful
        """
        try:
            model_path = config.get('model_path', 'yolo11n.pt')
            confidence_threshold = config.get('confidence_threshold', 0.5)

            # Validate model path
            validate_model_path(model_path)

            # Initialize YOLO detector
            self.detector = YOLODetector(model_path)

            # Initialize emotion system
            self.emotion_system = EmotionSystem()

            # Set initial mode if specified
            initial_mode = config.get('initial_mode', 'FOCUS')
            if initial_mode.upper() == 'CHILL':
                self.emotion_system.set_mode(Mode.CHILL)
            else:
                self.emotion_system.set_mode(Mode.FOCUS)

            self.confidence_threshold = confidence_threshold
            self.is_initialized = True

            print(f"[INFO] YOLO Vision Engine initialized successfully")
            print(f"[INFO] Model: {model_path}")
            print(f"[INFO] Confidence threshold: {confidence_threshold}")
            print(f"[INFO] Initial mode: {self.emotion_system.current_mode.value}")

            return True

        except Exception as e:
            print(f"[ERROR] Failed to initialize YOLO Vision Engine: {e}")
            return False

    def detect_objects(self, image: np.ndarray, confidence_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """
        Detect objects in an image using YOLO.

        Args:
            image: Input image as numpy array (BGR format)
            confidence_threshold: Minimum confidence for detections

        Returns:
            List of detection dictionaries
        """
        if not self.is_initialized or self.detector is None:
            raise RuntimeError("Vision engine not initialized")

        try:
            detections, object_count = self.detector.detect(image, confidence_threshold)
            return detections
        except Exception as e:
            print(f"[ERROR] Object detection failed: {e}")
            return []

    def identify_person(self, image: np.ndarray, name: Optional[str] = None) -> Dict[str, Any]:
        """
        Identify a person from an image.

        This is a simplified implementation that focuses on person detection
        rather than sophisticated facial recognition.
        """
        if not self.is_initialized:
            raise RuntimeError("Vision engine not initialized")

        try:
            # Detect objects in the image
            detections = self.detect_objects(image, self.confidence_threshold)

            # Look for person detections
            person_detections = [d for d in detections if d['class_name'].lower() == 'person']

            if person_detections:
                # Get the highest confidence person detection
                best_detection = max(person_detections, key=lambda x: x['confidence'])

                similarity = best_detection['confidence']
                confidence_level = "high" if similarity > 0.8 else "medium" if similarity > 0.5 else "low"

                # Analyze emotion based on current mode
                current_emotion, emotion_explanation = self.emotion_system.analyze_detections(detections)

                result = IdentificationResult(
                    camera_id="camera1",
                    name=name if name else "person",
                    similarity=similarity,
                    confidence=confidence_level,
                    metadata={
                        "relationshipType": "detected_person",
                        "lastSeen": datetime.utcnow().isoformat() + "Z",
                        "interactionCount": 1,
                        "emotion": current_emotion.value,
                        "emotionExplanation": emotion_explanation
                    }
                )

                return result.to_dict()
            else:
                # No person detected
                return IdentificationResult(
                    camera_id="camera1",
                    name="unknown",
                    similarity=0.0,
                    confidence="low",
                    metadata={
                        "relationshipType": "unknown",
                        "lastSeen": datetime.utcnow().isoformat() + "Z",
                        "interactionCount": 0
                    }
                ).to_dict()

        except Exception as e:
            print(f"[ERROR] Person identification failed: {e}")
            return IdentificationResult(
                camera_id="camera1",
                name="error",
                similarity=0.0,
                confidence="low",
                metadata={"error": str(e)}
            ).to_dict()

    def capture_frame(self, camera_id: str = "camera1") -> Dict[str, Any]:
        """
        Capture a frame from the specified camera.

        For now, this uses a placeholder implementation.
        In a real implementation, this would interface with actual camera hardware.
        """
        try:
            # Create a placeholder image (in a real implementation, this would capture from camera)
            placeholder_image = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(placeholder_image, f"Camera: {camera_id}",
                       (50, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

            # Convert to base64
            _, buffer = cv2.imencode('.jpg', placeholder_image)
            image_base64 = base64.b64encode(buffer).decode()

            result = CaptureResult(camera_id, image_base64)
            return result.to_dict()

        except Exception as e:
            print(f"[ERROR] Frame capture failed: {e}")
            return {"error": str(e)}

    def start_realtime_observation(self, camera_id: str = "camera1") -> Generator[Dict[str, Any], None, None]:
        """
        Start real-time observation from camera.

        This method returns a generator that yields observation results.
        """
        if not self.is_initialized:
            raise RuntimeError("Vision engine not initialized")

        self.realtime_active = True
        print(f"[INFO] Starting real-time observation for camera: {camera_id}")

        try:
            # In a real implementation, this would continuously read from camera
            # For now, we'll simulate with a loop that yields periodic observations
            while self.realtime_active:
                current_time = time.time()

                # Control frame rate
                if current_time - self.last_frame_time < self.frame_interval:
                    time.sleep(0.01)  # Small delay to prevent busy waiting
                    continue

                self.last_frame_time = current_time

                # Simulate a frame capture and detection
                # In a real implementation, this would read from actual camera
                frame = self._get_sample_frame()

                # Detect objects
                detections = self.detect_objects(frame, self.confidence_threshold)

                # Analyze emotion
                current_emotion, emotion_explanation = self.emotion_system.analyze_detections(detections)

                # Create observation result
                observation = {
                    "id": camera_id,
                    "name": "person" if any(d['class_name'].lower() == 'person' for d in detections) else "unknown",
                    "similarity": max([d['confidence'] for d in detections if d['class_name'].lower() == 'person'], default=0.0),
                    "confidence": current_emotion.value.lower(),
                    "metadata": {
                        "relationshipType": "realtime_detection",
                        "lastSeen": datetime.utcnow().isoformat() + "Z",
                        "interactionCount": 1,
                        "emotionExplanation": emotion_explanation,
                        "objectCount": len(detections)
                    }
                }

                yield observation

        except Exception as e:
            print(f"[ERROR] Real-time observation failed: {e}")
        finally:
            self.realtime_active = False

    def stop_realtime_observation(self) -> bool:
        """
        Stop real-time observation.
        """
        self.realtime_active = False
        print("[INFO] Real-time observation stopped")
        return True

    def get_engine_info(self) -> Dict[str, Any]:
        """
        Get information about the YOLO vision engine.
        """
        return {
            "name": "YOLO Vision Engine",
            "version": "1.0.0",
            "backend": "YOLOv11 (Ultralytics)",
            "capabilities": [
                "object_detection",
                "person_identification",
                "emotion_analysis",
                "realtime_observation"
            ],
            "supported_modes": ["FOCUS", "CHILL"],
            "current_mode": self.emotion_system.current_mode.value if self.emotion_system else "UNKNOWN",
            "confidence_threshold": self.confidence_threshold if hasattr(self, 'confidence_threshold') else 0.5,
            "initialized": self.is_initialized
        }

    def _get_sample_frame(self) -> np.ndarray:
        """
        Get a sample frame for demonstration purposes.

        In a real implementation, this would read from an actual camera.
        """
        # Create a sample frame with some objects for demonstration
        frame = np.zeros((480, 640, 3), dtype=np.uint8)

        # Add some sample objects
        cv2.rectangle(frame, (100, 100, 200, 200), (0, 255, 0), 2)
        cv2.putText(frame, "Sample Person", (100, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)

        cv2.rectangle(frame, (300, 150, 400, 250), (255, 0, 0), 2)
        cv2.putText(frame, "Sample Object", (300, 140), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)

        return frame

    def set_mode(self, mode: str) -> bool:
        """
        Set the emotion system mode.

        Args:
            mode: "FOCUS" or "CHILL"

        Returns:
            bool: True if mode was set successfully
        """
        if not self.emotion_system:
            return False

        if mode.upper() == "FOCUS":
            self.emotion_system.set_mode(Mode.FOCUS)
        elif mode.upper() == "CHILL":
            self.emotion_system.set_mode(Mode.CHILL)
        else:
            print(f"[WARNING] Unknown mode: {mode}")
            return False

        return True

    def toggle_mode(self) -> bool:
        """
        Toggle between FOCUS and CHILL modes.

        Returns:
            bool: True if mode was toggled successfully
        """
        if not self.emotion_system:
            return False

        self.emotion_system.toggle_mode()
        return True
