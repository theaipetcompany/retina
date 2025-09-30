"""
Retina Computer Vision API Server

This module implements the FastAPI server for the Retina Computer Vision API,
providing endpoints for person identification, real-time observation, and image capture.
"""

import base64
import json
import asyncio
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, HTTPException, WebSocketDisconnect
from fastapi.responses import JSONResponse
import uvicorn
import numpy as np
import cv2

# Import vision engine components
from vision_engines import VisionEngine
from vision_engines.yolo_engine import YOLOVisionEngine


class RetinaServer:
    """
    Retina Computer Vision API Server

    This server provides a REST API and WebSocket interface for computer vision operations
    using pluggable vision engines.
    """

    def __init__(self, vision_engine: Optional[VisionEngine] = None, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Retina server.

        Args:
            vision_engine: Vision engine instance (defaults to YOLOVisionEngine)
            config: Server configuration
        """
        self.config = config or {}
        self.vision_engine = vision_engine or YOLOVisionEngine()
        self.realtime_connections: Dict[str, Dict[str, Any]] = {}

        # Initialize vision engine
        engine_config = self.config.get('vision_engine', {})
        if not self.vision_engine.initialize(engine_config):
            raise RuntimeError("Failed to initialize vision engine")

        self.app = self._create_app()

    def _create_app(self) -> FastAPI:
        """Create and configure the FastAPI application."""
        app = FastAPI(
            title="Retina Computer Vision API",
            description="A Python-based computer vision API server for face recognition and real-time observation",
            version="1.0.0"
        )

        @app.post("/identify")
        async def identify_person(request: dict):
            """
            Identify a person from an image buffer.

            Request body should contain:
            - name: string (optional)
            - image: base64-encoded-image-data
            """
            try:
                name = request.get("name")  # optional
                image_data = request.get("image")

                if not image_data:
                    raise HTTPException(status_code=400, detail="Image data is required")

                # Decode base64 image
                try:
                    image_bytes = base64.b64decode(image_data)
                    nparr = np.frombuffer(image_bytes, np.uint8)
                    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                except Exception as e:
                    raise HTTPException(status_code=400, detail=f"Invalid image data: {str(e)}")

                if image is None:
                    raise HTTPException(status_code=400, detail="Could not decode image")

                # Use vision engine for identification
                result = self.vision_engine.identify_person(image, name)
                return JSONResponse(content=result)

            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @app.websocket("/observe")
        async def observe_websocket(websocket: WebSocket, id: str = "camera1"):
            """
            Real-time observation WebSocket endpoint.

            Establishes a real-time observation connection for continuous person detection.
            """
            await websocket.accept()

            try:
                # Start real-time observation
                observation_generator = self.vision_engine.start_realtime_observation(id)

                # Store connection info
                self.realtime_connections[id] = {
                    'websocket': websocket,
                    'generator': observation_generator,
                    'active': True
                }

                # Send observations until connection closes
                async for observation in observation_generator:
                    if not self.realtime_connections.get(id, {}).get('active', False):
                        break

                    try:
                        await websocket.send_text(json.dumps(observation))
                    except WebSocketDisconnect:
                        break
                    except Exception as e:
                        print(f"[ERROR] Failed to send observation: {e}")
                        break

            except Exception as e:
                print(f"[ERROR] WebSocket error for camera {id}: {e}")
            finally:
                # Clean up connection
                if id in self.realtime_connections:
                    self.realtime_connections[id]['active'] = False
                    self.vision_engine.stop_realtime_observation()
                    del self.realtime_connections[id]

                try:
                    await websocket.close()
                except:
                    pass

        @app.post("/capture")
        async def capture_image(request: dict):
            """
            Capture a snapshot from the specified camera.

            Request body should contain:
            - camera_id: string (optional, defaults to "camera1")
            """
            try:
                camera_id = request.get("camera_id", "camera1")

                # Use vision engine to capture frame
                result = self.vision_engine.capture_frame(camera_id)
                return JSONResponse(content=result)

            except Exception as e:
                raise HTTPException(status_code=500, detail=str(e))

        @app.get("/")
        async def root():
            """Root endpoint with API information."""
            return {
                "name": "Retina Computer Vision API",
                "version": "1.0.0",
                "endpoints": {
                    "identify": "POST /identify - Identify persons from images",
                    "observe": "WebSocket /observe - Real-time observation",
                    "capture": "POST /capture - Capture camera snapshots"
                },
                "vision_engine": self.vision_engine.get_engine_info()
            }

        @app.get("/health")
        async def health_check():
            """Health check endpoint."""
            return {
                "status": "healthy",
                "vision_engine_initialized": self.vision_engine.is_initialized if hasattr(self.vision_engine, 'is_initialized') else True,
                "active_connections": len(self.realtime_connections)
            }

        @app.post("/mode/{mode}")
        async def set_mode(mode: str):
            """
            Set the vision engine mode.

            Available modes: FOCUS, CHILL
            """
            if hasattr(self.vision_engine, 'set_mode'):
                success = self.vision_engine.set_mode(mode)
                if success:
                    return {"message": f"Mode set to {mode}"}
                else:
                    raise HTTPException(status_code=400, detail=f"Invalid mode: {mode}")
            else:
                raise HTTPException(status_code=400, detail="Vision engine does not support mode setting")

        @app.post("/mode/toggle")
        async def toggle_mode():
            """Toggle between FOCUS and CHILL modes."""
            if hasattr(self.vision_engine, 'toggle_mode'):
                success = self.vision_engine.toggle_mode()
                if success:
                    current_mode = self.vision_engine.emotion_system.current_mode.value if hasattr(self.vision_engine, 'emotion_system') else "unknown"
                    return {"message": f"Mode toggled to {current_mode}"}
                else:
                    raise HTTPException(status_code=500, detail="Failed to toggle mode")
            else:
                raise HTTPException(status_code=400, detail="Vision engine does not support mode toggling")

        return app

    def run(self, host: str = "0.0.0.0", port: int = 6000, **kwargs):
        """
        Run the server.

        Args:
            host: Host to bind to
            port: Port to bind to
            **kwargs: Additional arguments passed to uvicorn.run
        """
        uvicorn.run(self.app, host=host, port=port, **kwargs)

    def get_app(self) -> FastAPI:
        """Get the FastAPI application instance."""
        return self.app


def create_app(vision_engine: Optional[VisionEngine] = None, config: Optional[Dict[str, Any]] = None) -> FastAPI:
    """
    Create a Retina API server application.

    Args:
        vision_engine: Vision engine instance (defaults to YOLOVisionEngine)
        config: Server configuration

    Returns:
        FastAPI application instance
    """
    server = RetinaServer(vision_engine, config)
    return server.get_app()


# Example usage and server creation function
if __name__ == "__main__":
    # Example configuration
    config = {
        'vision_engine': {
            'model_path': 'yolo11n.pt',
            'confidence_threshold': 0.5,
            'initial_mode': 'FOCUS'
        }
    }

    # Create and run server
    server = RetinaServer(config=config)
    server.run()
