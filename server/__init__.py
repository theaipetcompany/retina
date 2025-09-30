"""
Retina API Server Package

This package contains the FastAPI server implementation for the Retina Computer Vision API.
The server provides endpoints for person identification, real-time observation, and image capture.
"""

from .retina_server import RetinaServer, create_app

__all__ = ['RetinaServer', 'create_app']
