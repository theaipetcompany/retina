# Engine Architecture Documentation

## Overview

The Retina Computer Vision system has been refactored into a clean, unified engine architecture that separates concerns and enables easy FastAPI integration. This document provides detailed information about the engine design, implementation patterns, and usage examples.

## Architecture Principles

### 1. **Unified Engine Pattern**
All vision engines follow the same architectural pattern:
- **Abstract Base Classes**: Define consistent interfaces
- **Concrete Implementations**: Handle specific vision tasks
- **Factory Functions**: Provide easy instantiation
- **Standardized Results**: Consistent data formats across engines

### 2. **Separation of Concerns**
- **Engines**: Pure orchestration and workflow management
- **Components**: Actual implementation of vision algorithms
- **Demo**: User interface and interaction handling
- **Server**: API endpoints and web service integration

### 3. **Single Source of Truth**
- **No Code Duplication**: Components handle their own logic and defaults
- **Configuration Delegation**: Engines pass config to components without reimplementation
- **Component Ownership**: Each component manages its own parameters and state

## Engine Architecture

```
engines/
├── __init__.py                     # Abstract base classes
├── ObjectDetection/
│   ├── __init__.py                 # Exports: YOLOEngine
│   └── yolo_engine.py             # YOLO engine implementation
└── FacialRecognition/
    ├── __init__.py                 # Exports: create_facial_recognition_engine
    ├── facial_recognition_engine.py # Main engine orchestrator
    ├── face_capture.py            # Face capture component
    ├── face_trainer.py            # Model training component
    ├── face_recognizer.py         # Recognition component
    └── gesture_detector.py        # Gesture detection component
```

## Abstract Base Classes

### VisionEngine (Object Detection)

```python
class VisionEngine(ABC):
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the engine with configuration."""
        pass
    
    @abstractmethod
    def detect_objects(self, image: np.ndarray, confidence_threshold: float = 0.5) -> Tuple[List[Dict[str, Any]], int]:
        """Detect objects in an image."""
        pass
    
    @abstractmethod
    def get_engine_info(self) -> Dict[str, Any]:
        """Get engine information."""
        pass
```

### FacialRecognitionEngine

```python
class FacialRecognitionEngine(ABC):
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the facial recognition engine."""
        pass
    
    @abstractmethod
    def set_mode(self, mode: FRMode) -> Dict[str, Any]:
        """Set the facial recognition mode."""
        pass
    
    @abstractmethod
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Process frame based on current mode."""
        pass
```

## Engine Implementations

### YOLO Object Detection Engine

**File**: `engines/ObjectDetection/yolo_engine.py`

**Key Features**:
- NCNN model optimization support
- Configurable confidence thresholds
- Standardized detection result format
- Easy FastAPI integration

**Usage Example**:
```python
from engines.ObjectDetection import YOLOEngine

# Initialize
engine = YOLOEngine()
success = engine.initialize({
    'model_path': 'yolo11n_ncnn_model',
    'confidence_threshold': 0.5
})

# Detect objects
detections, count = engine.detect_objects(image, confidence=0.5)

# Results format
for detection in detections:
    print(f"Object: {detection['class_name']}")
    print(f"Confidence: {detection['confidence']}")
    print(f"Bbox: {detection['bbox']}")
```

### Facial Recognition Engine

**File**: `engines/FacialRecognition/facial_recognition_engine.py`

**Key Features**:
- Complete workflow orchestration (capture → training → recognition)
- Gesture-controlled automation
- Mode-based processing
- Component delegation (no code duplication)

**Usage Example**:
```python
from engines.FacialRecognition import create_facial_recognition_engine
from engines import FRMode

# Initialize
engine = create_facial_recognition_engine({
    'names_database': {0: 'Unknown', 1: 'Alice', 2: 'Bob'},
    'confidence_threshold': 50,
    'enable_gesture': True
})

# Set mode
result = engine.set_mode(FRMode.RECOGNITION)
print(f"Mode switch: {result['message']}")

# Process frames
while True:
    processed_frame, status = engine.process_frame(frame)
    
    if status.get('data', {}).get('recognized_faces'):
        faces = status['data']['recognized_faces']
        print(f"Recognized: {[f['name'] for f in faces]}")
    
    cv2.imshow('FR Demo', processed_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
```

## Component Architecture

### Face Capture Component

**File**: `engines/FacialRecognition/face_capture.py`

**Responsibilities**:
- Face detection using Haar cascades
- Image capture and storage
- Sample counting and completion detection
- File verification

**Key Methods**:
- `start_capture(face_id: int)` - Begin capture for specific ID
- `process_frame(frame)` - Process frame and capture faces
- `get_status()` - Get current capture status
- `verify_captured_files()` - Verify captured samples

### Face Training Component

**File**: `engines/FacialRecognition/face_trainer.py`

**Responsibilities**:
- Dataset loading and preprocessing
- LBPH model training
- Model persistence
- Training result reporting

**Key Methods**:
- `train()` - Train model from dataset
- `load_dataset()` - Load training data
- `save_model()` - Persist trained model

### Face Recognition Component

**File**: `engines/FacialRecognition/face_recognizer.py`

**Responsibilities**:
- Model loading and inference
- Face detection and recognition
- Confidence threshold management
- Name database management

**Key Methods**:
- `load_model()` - Load trained model
- `process_frame(frame)` - Detect and recognize faces
- `update_names(names_db)` - Update name mappings

### Gesture Detection Component

**File**: `engines/FacialRecognition/gesture_detector.py`

**Responsibilities**:
- MediaPipe hand detection
- Thumbs-up gesture recognition
- Hand landmark visualization
- Gesture state management

**Key Methods**:
- `detect_gesture(frame)` - Detect hand gestures
- `draw_hand_landmarks(frame, landmarks)` - Visualize landmarks
- `draw_gesture_status(frame, result)` - Show gesture status

## FastAPI Integration Patterns

### Object Detection Endpoint

```python
from fastapi import FastAPI, UploadFile, File
from engines.ObjectDetection import YOLOEngine
import cv2
import numpy as np

app = FastAPI()

# Initialize engine once
yolo_engine = YOLOEngine()
yolo_engine.initialize({'model_path': 'yolo11n_ncnn_model'})

@app.post("/detect")
async def detect_objects(file: UploadFile = File(...), confidence: float = 0.5):
    # Read and decode image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Run detection
    detections, count = yolo_engine.detect_objects(image, confidence)
    
    return {
        "detections": detections,
        "object_count": count,
        "image_size": image.shape[:2]
    }
```

### Facial Recognition Endpoint

```python
from engines.FacialRecognition import create_facial_recognition_engine
from engines import FRMode

# Initialize engine once
fr_engine = create_facial_recognition_engine({
    'names_database': {0: 'Unknown', 1: 'Alice', 2: 'Bob'},
    'confidence_threshold': 50,
    'enable_gesture': False  # Disable for API usage
})

@app.post("/recognize")
async def recognize_faces(file: UploadFile = File(...)):
    # Read and decode image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # Set recognition mode
    fr_engine.set_mode(FRMode.RECOGNITION)
    
    # Process frame
    processed_frame, status = fr_engine.process_frame(image)
    
    # Extract recognition results
    recognized_faces = status.get('data', {}).get('recognized_faces', [])
    
    return {
        "faces_detected": len(recognized_faces),
        "faces": [
            {
                "name": face['name'],
                "confidence": face['confidence'],
                "bbox": face['bbox']
            }
            for face in recognized_faces
        ],
        "status": status.get('message', '')
    }

@app.post("/train")
async def train_model():
    """Train facial recognition model."""
    fr_engine.set_mode(FRMode.TRAINING)
    # Training happens automatically in set_mode
    return {"message": "Training completed"}

@app.post("/capture/{face_id}")
async def start_capture(face_id: int, num_samples: int = 30):
    """Start face capture for training."""
    # This would require WebSocket or polling for real implementation
    return {"message": f"Capture started for ID {face_id}"}
```

## Configuration Management

### Engine Configuration

Engines accept configuration dictionaries and delegate to components:

```python
# YOLO Engine Configuration
yolo_config = {
    'model_path': 'yolo11n_ncnn_model',
    'confidence_threshold': 0.5,
    'device': 'cpu'  # or 'cuda'
}

# Facial Recognition Engine Configuration
fr_config = {
    'dataset_dir': 'engines/FacialRecognition/dataset',
    'trainer_dir': 'engines/FacialRecognition/trainer',
    'model_path': 'engines/FacialRecognition/trainer/trainer.yml',
    'names_database': {0: 'Unknown', 1: 'Alice', 2: 'Bob'},
    'confidence_threshold': 50,
    'enable_gesture': True
}
```

### Component Default Values

Components define their own defaults to eliminate duplication:

```python
# In face_capture.py
class FaceCapture:
    def __init__(self, dataset_dir: str = 'engines/FacialRecognition/dataset', 
                 max_samples: int = 30):
        # Component handles its own defaults

# In face_recognizer.py
class FaceRecognizer:
    def __init__(self, model_path: str = 'engines/FacialRecognition/trainer/trainer.yml',
                 confidence_threshold: int = 50):
        # Component handles its own defaults
```

## Error Handling and Logging

### Engine Error Handling

Engines return structured error information:

```python
# Initialization errors
if not engine.initialize(config):
    print("Engine initialization failed")

# Operation errors
try:
    detections, count = engine.detect_objects(image)
except Exception as e:
    print(f"Detection failed: {e}")

# Mode setting errors
result = fr_engine.set_mode(FRMode.RECOGNITION)
if not result['success']:
    print(f"Mode switch failed: {result['message']}")
```

### Component Logging

Components use consistent logging patterns:

```python
import logging

logger = logging.getLogger(__name__)

class FaceCapture:
    def process_frame(self, frame):
        try:
            # Processing logic
            logger.info(f"Captured face {self.count}/{self.max_samples}")
        except Exception as e:
            logger.error(f"Frame processing failed: {e}")
            raise
```

## Testing Patterns

### Engine Testing

```python
import unittest
from engines.ObjectDetection import YOLOEngine

class TestYOLOEngine(unittest.TestCase):
    def setUp(self):
        self.engine = YOLOEngine()
        self.config = {'model_path': 'yolo11n_ncnn_model'}
    
    def test_initialization(self):
        success = self.engine.initialize(self.config)
        self.assertTrue(success)
    
    def test_detection(self):
        # Create test image
        test_image = np.zeros((640, 640, 3), dtype=np.uint8)
        
        detections, count = self.engine.detect_objects(test_image)
        self.assertIsInstance(detections, list)
        self.assertIsInstance(count, int)
```

### Component Testing

```python
class TestFaceCapture(unittest.TestCase):
    def setUp(self):
        self.face_capture = FaceCapture(dataset_dir='test_dataset')
    
    def test_capture_workflow(self):
        # Test capture start
        self.face_capture.start_capture(1)
        self.assertTrue(self.face_capture.is_active)
        
        # Test frame processing
        test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        processed_frame, is_complete, face_detected = self.face_capture.process_frame(test_frame)
        
        self.assertIsInstance(processed_frame, np.ndarray)
        self.assertIsInstance(is_complete, bool)
        self.assertIsInstance(face_detected, bool)
```

## Performance Considerations

### Engine Optimization

1. **Model Loading**: Initialize engines once, reuse for multiple operations
2. **Memory Management**: Engines maintain minimal state, delegate heavy lifting to components
3. **Threading**: Components can be made thread-safe for concurrent processing
4. **Caching**: Model and configuration caching at component level

### Component Optimization

1. **Face Detection**: Haar cascades provide good performance/accuracy balance
2. **YOLO Models**: NCNN optimization for better inference speed
3. **Image Processing**: Efficient OpenCV operations
4. **Memory Usage**: Proper cleanup and resource management

## Migration Guide

### From Controllers to Engines

**Old Pattern** (Controllers):
```python
from controllers.facial_recognition_controller import FacialRecognitionController

controller = FacialRecognitionController()
controller.initialize()
frame = controller.process_frame(frame)
```

**New Pattern** (Engines):
```python
from engines.FacialRecognition import create_facial_recognition_engine

engine = create_facial_recognition_engine()
processed_frame, status = engine.process_frame(frame)
```

### Configuration Migration

**Old**: Hardcoded values in multiple places
**New**: Single source of truth in components

**Old**: Complex controller initialization
**New**: Simple factory function with optional config

## Best Practices

### Engine Development

1. **Follow Abstract Interface**: Implement all required methods
2. **Delegate to Components**: Don't reimplement component logic
3. **Handle Errors Gracefully**: Return structured error information
4. **Document Configuration**: Clear parameter documentation
5. **Test Thoroughly**: Unit tests for all public methods

### Component Development

1. **Single Responsibility**: Each component handles one concern
2. **Default Values**: Provide sensible defaults for all parameters
3. **Type Hints**: Full type annotation for better IDE support
4. **Error Handling**: Proper exception handling and logging
5. **Resource Cleanup**: Proper cleanup of OpenCV and other resources

### FastAPI Integration

1. **Initialize Once**: Create engine instances at startup
2. **Async Patterns**: Use async/await for I/O operations
3. **Error Responses**: Convert engine errors to HTTP responses
4. **Input Validation**: Validate image data and parameters
5. **Documentation**: Use Pydantic models for API documentation

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure proper `__init__.py` exports
2. **Model Loading**: Check model paths and permissions
3. **Camera Access**: Verify camera permissions and availability
4. **Memory Issues**: Monitor memory usage with large images
5. **Type Errors**: Run mypy for type checking

### Debug Tools

1. **Engine Info**: Use `get_engine_info()` for debugging
2. **Component Status**: Check component state methods
3. **Logging**: Enable debug logging for detailed information
4. **Frame Visualization**: Use OpenCV windows for visual debugging

This architecture provides a solid foundation for computer vision applications with clean separation of concerns, easy testing, and straightforward FastAPI integration.
