"""
Object Detection Engine Package

This package contains object detection engines for the Retina computer vision system.
Currently includes YOLO-based object detection with NCNN optimization support.
"""

from .yolo_engine import YOLOEngine, create_yolo_engine

__all__ = ['YOLOEngine', 'create_yolo_engine']
