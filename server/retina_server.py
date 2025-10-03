#!/usr/bin/env python3
"""
Retina Computer Vision API Server

FastAPI server that wraps the core YOLO detection functionality and provides
REST endpoints for computer vision operations.
"""

import base64
import logging
import sys
from pathlib import Path
from typing import Dict, Any, Optional, List
import cv2
import uvicorn
from fastapi import FastAPI, HTTPException, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Add parent directory to path to enable imports from project root
sys.path.insert(0, str(Path(__file__).parent.parent))


# Pydantic models for API requests/responses
class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str
    version: str
    active_connections: int
    model_loaded: bool


class RetinaServer:
    """FastAPI server for Retina Computer Vision API."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the Retina server with configuration."""
        self.config = config or {}
        self.app = FastAPI(
            title="Retina Computer Vision API",
            description="Real-time object detection and facial recognition API",
            version="1.0.0"
        )
        
        # Add CORS middleware
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Setup routes
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup FastAPI routes."""
        
        @self.app.get("/health", response_model=HealthResponse)
        async def health_check():
            """Health check endpoint."""
            return HealthResponse(
                status="healthy",
                version="1.0.0",
                active_connections=len(self.active_connections),
                model_loaded=self.detector is not None
            )
        
        @self.app.post("/capture")
        async def capture_image():
            """Capture an image from the default camera."""
            try:
                # Initialize camera
                cap = cv2.VideoCapture(0)
                if not cap.isOpened():
                    raise HTTPException(status_code=500, detail="Cannot access camera")
                
                # Capture frame
                ret, frame = cap.read()
                cap.release()
                
                if not ret:
                    raise HTTPException(status_code=500, detail="Failed to capture image")
                
                # Encode image to base64
                _, buffer = cv2.imencode('.jpg', frame)
                image_base64 = base64.b64encode(buffer).decode('utf-8')
                
                return {"image_base64": image_base64}
                
            except Exception as e:
                self.logger.error(f"Capture error: {e}")
                raise HTTPException(status_code=500, detail=str(e))
    
    def run(self, host: str = "0.0.0.0", port: int = 8000, debug: bool = False):
        """Run the FastAPI server."""
        self.logger.info(f"Starting Retina API Server on {host}:{port}")
        uvicorn.run(
            self.app,
            host=host,
            port=port,
            log_level="info" if not debug else "debug"
        )


def create_app(config: Optional[Dict[str, Any]] = None) -> FastAPI:
    """Factory function to create FastAPI app instance."""
    server = RetinaServer(config)
    return server.app


if __name__ == "__main__":
    server = RetinaServer()
    server.run(debug=True)