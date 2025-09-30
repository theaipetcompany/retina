#!/usr/bin/env python3
"""
Retina Computer Vision API Server Runner

Simple script to run the Retina API server from the project root.
"""

import sys
import os

# Add the current directory to Python path so we can import retina modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engines.yolo_engine import YOLOVisionEngine
from server.retina_server import RetinaServer

def main():
    """Run the Retina API server with default configuration."""
    print("Starting Retina Computer Vision API Server...")

    # Default configuration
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

if __name__ == "__main__":
    main()
