"""
Facial Recognition Engine Package

This package contains facial recognition engines and components for the Retina computer vision system.
Includes face capture, training, recognition, and gesture detection functionality.
"""

from .facial_recognition_engine import ComprehensiveFacialRecognitionEngine, create_facial_recognition_engine
from .face_capture import FaceCapture
from .face_trainer import FaceTrainer
from .face_recognizer import FaceRecognizer
from .gesture_detector import GestureDetector

__all__ = [
    'ComprehensiveFacialRecognitionEngine', 
    'create_facial_recognition_engine',
    'FaceCapture',
    'FaceTrainer', 
    'FaceRecognizer',
    'GestureDetector'
]