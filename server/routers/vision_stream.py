"""
Vision Stream WebSocket Router

WebSocket endpoint for real-time vision streaming to AI Pet emotion microservices.
Streams object detection and facial recognition results in real-time.
"""

import asyncio
import logging
import json
from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
import cv2
import numpy as np

from server.schemas.vision_stream import (
    VisionStreamConfig,
    VisionStreamStatus,
    VisionStreamCommand,
    VisionStreamError,
)
from server.services import VisionStreamService
from server.dependencies import get_vision_stream_service, get_yolo_engine, get_fr_engine


router = APIRouter(prefix="/vision-stream", tags=["vision-stream"])

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for vision streaming."""
    
    def __init__(self):
        self.active_connections: list[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New vision stream client connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"Vision stream client disconnected. Remaining: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """Send a message to a specific client."""
        await websocket.send_text(message)
    
    async def broadcast(self, message: str):
        """Broadcast a message to all connected clients."""
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Failed to send to client: {e}")


# Create a global connection manager
manager = ConnectionManager()


@router.websocket("/ws")
async def vision_stream_websocket(
    websocket: WebSocket,
    camera_id: int = Query(default=0, description="Camera device ID"),
    resolution_width: int = Query(default=640, description="Frame width"),
    resolution_height: int = Query(default=480, description="Frame height"),
    detection_confidence: float = Query(default=0.5, ge=0.0, le=1.0),
    debug_mode: bool = Query(default=False, description="Enable debug mode (fps, bbox, metadata)"),
    include_frame: bool = Query(default=False, description="Include base64 frame (debug mode only)"),
    target_fps: int = Query(default=15, ge=1, le=60),
    enable_object_detection: bool = Query(default=True),
    enable_face_recognition: bool = Query(default=True),
):
    """
    WebSocket endpoint for real-time vision streaming.
    
    This endpoint:
    1. Connects to the camera
    2. Processes frames through YOLO and Facial Recognition
    3. Streams results to connected clients in real-time
    4. Accepts commands from clients to control the stream
    
    Usage:
        ws://localhost:8000/vision-stream/ws?camera_id=0&resolution_width=640
    
    Message Format:
        - Outgoing: JSON-serialized VisionStreamFrame objects
        - Incoming: JSON-serialized VisionStreamCommand objects
    """
    await manager.connect(websocket)
    
    # Create stream configuration from query parameters
    config = VisionStreamConfig(
        camera_id=camera_id,
        resolution_width=resolution_width,
        resolution_height=resolution_height,
        detection_confidence=detection_confidence,
        debug_mode=debug_mode,
        include_frame=include_frame,
        target_fps=target_fps,
        enable_object_detection=enable_object_detection,
        enable_face_recognition=enable_face_recognition,
    )
    
    # Send initial status
    status = VisionStreamStatus(
        status="started",
        message=f"Vision stream started on camera {camera_id}",
        timestamp=asyncio.get_event_loop().time().__str__(),
        config=config
    )
    await websocket.send_text(status.model_dump_json())
    
    # Initialize camera
    cap = None
    try:
        cap = cv2.VideoCapture(camera_id)
        
        if not cap.isOpened():
            error = VisionStreamError(
                error_type="camera_error",
                error_message=f"Cannot open camera {camera_id}",
                timestamp=asyncio.get_event_loop().time().__str__(),
                recoverable=False
            )
            await websocket.send_text(error.model_dump_json())
            await websocket.close()
            return
        
        # Set camera resolution
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, resolution_width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, resolution_height)
        
        # Get engines from dependency injection (singletons)
        yolo_engine = get_yolo_engine()
        fr_engine = get_fr_engine()
        
        # Activate face recognition if enabled in config
        if enable_face_recognition:
            from engines import FRMode
            result = fr_engine.set_mode(FRMode.RECOGNITION)
            logger.info(f"Face recognition activated: {result.get('message', 'Active')}")
        
        # Create vision stream service with injected engines
        vision_service = VisionStreamService(
            yolo_engine=yolo_engine,
            fr_engine=fr_engine,
            logger=logger
        )
        vision_service.start_streaming()
        
        # Calculate frame delay for target FPS
        frame_delay = 1.0 / target_fps
        
        logger.info(f"Vision streaming started: {resolution_width}x{resolution_height} @ {target_fps} FPS")
        
        # Main streaming loop
        while True:
            loop_start = asyncio.get_event_loop().time()
            
            # Check for incoming commands (non-blocking)
            try:
                # Try to receive command with timeout
                command_data = await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=0.001
                )
                
                # Process command
                command = VisionStreamCommand.model_validate_json(command_data)
                logger.info(f"Received command: {command.command}")
                
                if command.command == "stop":
                    break
                elif command.command == "configure":
                    # Update configuration
                    if "detection_confidence" in command.parameters:
                        config.detection_confidence = command.parameters["detection_confidence"]
                    if "include_frame" in command.parameters:
                        config.include_frame = command.parameters["include_frame"]
                    logger.info(f"Configuration updated: {command.parameters}")
                elif command.command == "toggle_recognition":
                    # Toggle face recognition mode on server
                    from engines import FRMode
                    if fr_engine.mode == FRMode.RECOGNITION:
                        result = fr_engine.set_mode(FRMode.DISABLED)
                        logger.info(f"Face recognition disabled: {result.get('message', 'Disabled')}")
                    else:
                        result = fr_engine.set_mode(FRMode.RECOGNITION)
                        logger.info(f"Face recognition enabled: {result.get('message', 'Enabled')}")
                elif command.command == "disable_recognition":
                    # Disable face recognition mode on server
                    from engines import FRMode
                    result = fr_engine.reset_workflow()
                    logger.info(f"Face recognition disabled: {result.get('message', 'Disabled')}")
                    
            except asyncio.TimeoutError:
                # No command received, continue streaming
                pass
            except json.JSONDecodeError:
                logger.warning("Received invalid JSON command")
            
            # Capture frame
            ret, frame = cap.read()
            
            if not ret or frame is None:
                error = VisionStreamError(
                    error_type="capture_error",
                    error_message="Failed to capture frame from camera",
                    timestamp=asyncio.get_event_loop().time().__str__(),
                    recoverable=True
                )
                await websocket.send_text(error.model_dump_json())
                await asyncio.sleep(0.1)
                continue
            
            # Process frame through vision service
            vision_frame = vision_service.process_frame(frame, config)
            
            # Send vision data to client
            await websocket.send_text(vision_frame.model_dump_json())
            
            # Throttle to target FPS
            loop_duration = asyncio.get_event_loop().time() - loop_start
            sleep_time = max(0, frame_delay - loop_duration)
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
        
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected normally")
    except Exception as e:
        logger.error(f"Vision stream error: {e}")
        try:
            error = VisionStreamError(
                error_type="stream_error",
                error_message=str(e),
                timestamp=asyncio.get_event_loop().time().__str__(),
                recoverable=False
            )
            await websocket.send_text(error.model_dump_json())
        except:
            pass
    finally:
        # Cleanup
        if cap:
            cap.release()
        manager.disconnect(websocket)
        logger.info("Vision stream ended")


@router.get("/status")
async def get_stream_status():
    """
    Get current vision stream status.
    
    Returns:
        Information about active connections and streaming status
    """
    return {
        "active_connections": len(manager.active_connections),
        "status": "operational" if len(manager.active_connections) > 0 else "idle"
    }