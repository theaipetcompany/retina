"""
Vision Stream Schemas

Data models for real-time vision streaming via WebSocket.
Designed for AI Pet integration where other microservices consume vision data.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class DetectedObject(BaseModel):
    """Single detected object from YOLO."""
    class_name: str = Field(..., description="Object class name (e.g., 'person', 'dog', 'cat')")
    class_idx: int = Field(..., description="Class index in YOLO model")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence score")
    bbox: Optional[List[int]] = Field(None, description="Bounding box [xmin, ymin, xmax, ymax] (debug mode only)")


class RecognizedFace(BaseModel):
    """Single recognized face from facial recognition engine."""
    name: str = Field(..., description="Person's name or 'Unknown'")
    person_id: int = Field(..., description="Person ID from training")
    confidence: float = Field(..., description="Recognition confidence")
    bbox: Optional[List[int]] = Field(None, description="Face bounding box [xmin, ymin, xmax, ymax] (debug mode only)")


class VisionStreamFrame(BaseModel):
    """
    Complete vision data for a single frame.
    
    This is the primary data structure streamed via WebSocket to consuming services.
    Designed to provide comprehensive context for AI decision-making.
    
    Lite mode (default): timestamp, frame_number, detected_objects, object_count, recognized_faces, face_count
    Debug mode: All fields including fps, frame_width, frame_height, frame_base64, metadata, and bbox coordinates
    """
    timestamp: str = Field(..., description="ISO format timestamp of frame capture")
    frame_number: int = Field(..., description="Sequential frame number in stream")
    
    # Object detection results
    detected_objects: List[DetectedObject] = Field(
        default_factory=list,
        description="List of objects detected in frame"
    )
    object_count: int = Field(default=0, description="Total number of detected objects")
    
    # Facial recognition results
    recognized_faces: List[RecognizedFace] = Field(
        default_factory=list,
        description="List of recognized faces in frame"
    )
    face_count: int = Field(default=0, description="Total number of recognized faces")
    
    # Debug mode only fields
    fps: Optional[float] = Field(None, description="Current processing FPS (debug mode)")
    frame_width: Optional[int] = Field(None, description="Frame width in pixels (debug mode)")
    frame_height: Optional[int] = Field(None, description="Frame height in pixels (debug mode)")
    frame_base64: Optional[str] = Field(None, description="Base64 encoded JPEG frame (debug mode)")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata (debug mode)")


class VisionStreamConfig(BaseModel):
    """Configuration for vision stream."""
    camera_id: int = Field(default=0, description="Camera device ID")
    resolution_width: int = Field(default=640, description="Frame width")
    resolution_height: int = Field(default=480, description="Frame height")
    detection_confidence: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="YOLO detection confidence threshold"
    )
    debug_mode: bool = Field(
        default=False,
        description="Enable debug mode (includes fps, bbox, frame dimensions, metadata)"
    )
    include_frame: bool = Field(
        default=False,
        description="Include base64 encoded frame in stream (debug mode only, increases bandwidth)"
    )
    target_fps: int = Field(
        default=15,
        ge=1,
        le=60,
        description="Target FPS for streaming (throttling)"
    )
    enable_object_detection: bool = Field(default=True, description="Enable YOLO object detection")
    enable_face_recognition: bool = Field(default=True, description="Enable facial recognition")


class VisionStreamStatus(BaseModel):
    """Status message for vision stream."""
    status: str = Field(..., description="Status: 'started', 'stopped', 'error'")
    message: str = Field(..., description="Human-readable status message")
    timestamp: str = Field(..., description="ISO format timestamp")
    config: Optional[VisionStreamConfig] = Field(None, description="Stream configuration")


class VisionStreamCommand(BaseModel):
    """
    Command sent from client to control vision stream.
    
    Allows emotion service to control the vision system (e.g., adjust settings).
    """
    command: str = Field(
        ...,
        description="Command type: 'configure', 'pause', 'resume', 'snapshot'"
    )
    parameters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Command-specific parameters"
    )


class VisionStreamError(BaseModel):
    """Error message in vision stream."""
    error_type: str = Field(..., description="Error type/category")
    error_message: str = Field(..., description="Detailed error message")
    timestamp: str = Field(..., description="ISO format timestamp")
    recoverable: bool = Field(default=True, description="Whether error is recoverable")