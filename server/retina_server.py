#!/usr/bin/env python3
"""
Retina Computer Vision API Server

FastAPI server that wraps the core YOLO detection functionality and provides
REST endpoints for computer vision operations.
"""

import logging
import sys
from pathlib import Path
from typing import Dict, Any, Optional

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Add parent directory to path to enable imports from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

from server.routers import health_router, camera_router, face_recognition_training_router, vision_stream_router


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
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)
        
        # Setup static files
        self._setup_static_files()
        
        # Include routers
        self._setup_routes()
    
    def _setup_static_files(self):
        """Setup static file serving for trainer files."""
        static_dir = Path("server/static/trainers")
        static_dir.mkdir(parents=True, exist_ok=True)
        
        self.app.mount(
            "/static",
            StaticFiles(directory="server/static"),
            name="static"
        )
        self.logger.info("Static files configured")
    
    def _setup_routes(self):
        self.app.include_router(health_router)
        self.app.include_router(camera_router)
        self.app.include_router(face_recognition_training_router)
        self.app.include_router(vision_stream_router)
        
        self.logger.info("Routes configured successfully")
    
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