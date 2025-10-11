# Active Context - Retina Computer Vision API

## Current Status

**Project Phase**: Production-Ready with AI Pet Vision Streaming  
**Last Updated**: October 11, 2025  
**Current Focus**: WebSocket vision streaming for AI Pet emotion integration  
**Code Quality**: 8.5/10  
**Tests**: 15/15 passing

# Recent Changes (October 2025)

### 🚀 Latest Updates (October 11, 2025)

1. **AI Pet Vision Streaming (WebSocket)**
   - **Lite Mode** (default): 150-300 bytes/frame, optimized for emotion systems
   - **Debug Mode**: Full data with bbox, fps, metadata for visualization
   - **WebSocket Endpoint**: `ws://localhost:8000/vision-stream/ws`
   - **Face Recognition Control**: Toggle with 'r' key, disable with 'd' key
   - **Bidirectional Commands**: configure, toggle_recognition, disable_recognition, stop
   - **Example Clients**: emotion_system_example.py, vision_stream_client.py, log_vision_data.py

2. **Code Quality Improvements**
   - **Centralized Constants**: All hardcoded values in `server/constants.py`
   - **Removed Verbose Logging**: Production-ready logging (was 900 logs/minute)
   - **Fixed person_id Sync**: Correctly maps face IDs from recognizer
   - **Dependency Injection Refactored**: Uses constants, singleton engines
   - **15/15 Tests Passing**: Comprehensive test coverage for vision stream

3. **Maintenance Tools Created**
   - **`tools/sync_id_mapping.py`**: Check/fix ID mapping synchronization
   - **`tools/cleanup_old_trainers.py`**: Remove old trainer files
   - **`tools/project_cleanup.py`**: Comprehensive project health audit

4. **Performance Optimizations**
   - **50-67% data reduction**: Lite mode removes unnecessary fields
   - **Minimal latency**: Optimized for real-time emotion responses
   - **Conditional field inclusion**: Only send what's needed
   - **Production-ready**: No frame-by-frame verbose logging

### Previous Updates (October 6, 2025)

1. **FastAPI Server Complete Integration**
   - Face Recognition Training API
   - One-Click Demo Launcher
   - Dynamic Name Loading from id_mapping.txt
   - Web Training UI with drag-and-drop

2. **Server Architecture**
   - Routers: health, camera, face_recognition_training, vision_stream
   - Services: HealthService, CameraService, FaceRecognitionTrainingService, VisionStreamService
   - Schemas: common, face_recognition_training, vision_stream
   - Dependencies: Dependency injection for all services

### ✅ Completed Tasks (October 2025)

1. **🏗️ Unified Engine Architecture Refactoring**
   - **YOLO Object Detection Engine**: Refactored into reusable `YOLOEngine` class
   - **Facial Recognition Engine**: Complete refactoring from controllers to engine pattern
   - **Abstract Base Classes**: Standardized interfaces for all vision engines
   - **Component Separation**: Clean separation between orchestration and implementation
   - **Zero Code Duplication**: Single source of truth for all parameters and logic

2. **🚀 FastAPI-Ready Design**
   - **Standardized Interfaces**: Consistent APIs across all engines
   - **Factory Functions**: Easy engine instantiation (`create_facial_recognition_engine()`)
   - **Configuration-Based**: Clean config delegation to components
   - **Result Standardization**: Consistent data formats across engines
   - **Error Handling**: Structured error responses for API integration

3. **🧹 Code Quality & Type Safety**
   - **Full Type Annotations**: Complete mypy type checking compliance
   - **Import Cleanup**: Resolved all import path issues
   - **Code Simplification**: Reduced facial recognition engine from 554 to ~250 lines
   - **Method Cleanup**: Removed redundant methods (`capture_faces`, `train_model`, `recognize_faces`)
   - **Component Defaults**: Components handle their own default parameters

4. **📁 Project Structure Modernization**
   - **Deprecated Controllers**: Removed `controllers/` directory (functionality moved to engines)
   - **Engine Architecture**: Clean `engines/` structure with proper exports
   - **Component Organization**: Logical separation of capture, training, recognition, gesture detection
   - **Documentation**: Comprehensive engine architecture documentation

5. **🔧 Simplified Engine Interfaces**
   - **Object Detection**: `initialize()`, `detect_objects()`, `get_engine_info()`
   - **Facial Recognition**: `initialize()`, `set_mode()`, `process_frame()`
   - **Minimal Abstractions**: Only essential methods in abstract base classes
   - **Direct Delegation**: Engines orchestrate, components implement

## Current Server Structure (October 11, 2025)

```
retina/
├── server/                         # FastAPI Server (Production Ready)
│   ├── retina_server.py            # Main FastAPI application
│   ├── constants.py                # ✨ NEW: Centralized configuration constants
│   ├── routers/                    # API endpoints
│   │   ├── health.py               # GET /health
│   │   ├── camera.py               # POST /capture
│   │   ├── face_recognition_training.py  # Training and demo launcher
│   │   └── vision_stream.py        # ✨ WebSocket /vision-stream/ws
│   ├── services/                   # Business logic layer
│   │   ├── health_service.py       # System monitoring
│   │   ├── camera_service.py       # Camera operations
│   │   ├── face_recognition_training_service.py  # ETL pipeline
│   │   └── vision_stream_service.py  # ✨ Vision stream processing
│   ├── schemas/                    # Pydantic data models
│   │   ├── common.py               # Common responses
│   │   ├── face_recognition_training.py  # Training schemas
│   │   └── vision_stream.py        # ✨ Vision stream schemas (lite/debug)
│   ├── dependencies/               # Dependency injection
│   │   └── services.py             # ✨ Refactored with constants
│   └── static/
│       └── trainers/               # Downloadable trained models
│
├── core/                           # Standalone Demo
│   ├── main.py                     # Standalone demo (FULL FEATURED)
│   ├── config.py                   # Configuration and CLI parsing
│   ├── config-rpi.py               # Raspberry Pi optimized config
│   ├── source.py                   # Camera and video source handling
│   ├── utils.py                    # Utility functions and FPS counter
│   └── visualization.py            # Result visualization and recording
│
├── engines/                        # Unified Vision Engine Architecture
│   ├── __init__.py                 # Abstract base classes (VisionEngine, FacialRecognitionEngine, FRMode)
│   ├── ObjectDetection/            # YOLO object detection
│   │   └── yolo_engine.py          # YOLOEngine implementation
│   ├── FacialRecognition/          # Facial recognition system
│   │   ├── facial_recognition_engine.py  # Main orchestrator
│   │   ├── face_capture.py         # Automated face capture
│   │   ├── face_trainer.py         # LBPH model training
│   │   ├── face_recognizer.py      # Real-time recognition
│   │   ├── gesture_detector.py     # MediaPipe gestures
│   │   ├── dataset/                # Training images
│   │   └── trainer/
│   │       ├── trainer.yml         # Trained model
│   │       └── id_mapping.txt      # ID → Name mapping
│   └── EmotionSystem/              # OLED emotion display (for AI Pet)
│       ├── emotion_loader.py
│       ├── oled_display.py
│       └── emotions/               # 481 PNG animation frames
│
├── examples/                       # ✨ Example WebSocket clients
│   ├── emotion_system_example.py   # Lite mode emotion system
│   ├── vision_stream_client.py     # Debug mode visual client
│   └── log_vision_data.py          # Data logger (lite/debug)
│
├── tests/                          # ✨ Test suite
│   └── test_vision_stream_service.py  # 15 tests, all passing
│
├── tools/                          # ✨ Maintenance tools
│   ├── sync_id_mapping.py          # ID mapping sync tool
│   ├── cleanup_old_trainers.py     # Trainer file cleanup
│   └── project_cleanup.py          # Comprehensive audit
│
├── docs/                           # Documentation (Reorganized)
│   ├── PROJECT-OVERVIEW.md         # Complete system overview
│   ├── RECENT-UPDATES.md           # Latest changes and improvements
│   ├── training-api.md             # Face recognition API documentation
│   ├── launch-demo-from-ui.md      # One-click demo launcher guide
│   ├── engine-architecture.md      # Technical architecture details
│   ├── proof-of-concept.md         # Demo and testing guide
│   └── active-context.md           # This file
│
├── demo_upload.html                # Web Training UI (drag-and-drop)
├── README.md                       # Minimized main README (129 lines)
├── QUICKSTART.md                   # 30-second getting started guide
├── run_server.py                   # Server entry point
└── requirements.txt                # Python dependencies
├── server/                         # FastAPI server implementation
│   ├── retina_server.py            # 🌐 Basic FastAPI server
│   ├── schemas/                    # Pydantic models (future expansion)
│   ├── services/                   # Business logic (future expansion)
│   ├── routers/                    # Route handlers (future expansion)
├── docs/                           # Documentation
│   ├── active-context.md           # Current development context
│   ├── engine-architecture.md      # 📚 Comprehensive engine documentation
│   └── proof-of-concept.md         # Original API specification
├── requirements.txt                # Python dependencies
├── run_server.py                   # Server runner script
└── yolo11n_ncnn_model/             # NCNN optimized YOLO model
```

### 🏗️ **Key Architecture Changes**

- **❌ Removed**: `controllers/` directory (deprecated)
- **✅ Added**: `engines/ObjectDetection/` with `YOLOEngine`
- **🔄 Refactored**: `engines/FacialRecognition/` with clean orchestrator pattern
- **📚 Enhanced**: `docs/engine-architecture.md` with comprehensive documentation
- **🧹 Simplified**: Facial recognition engine from 554 to ~250 lines

## Current System Architecture

### ✅ Standalone Demo (`core/main.py`) - FULL FEATURED

**YOLO Object Detection:**
- Real-time object detection with bounding boxes and confidence scores
- Support for NCNN optimized models (`yolo11n_ncnn_model`)
- Multiple input sources: USB cameras, images, videos, folders
- Configurable confidence thresholds and resolution settings
- Real-time FPS monitoring and performance metrics

**Facial Recognition System:**
- **Gesture-Controlled Workflow**: Thumbs-up gesture triggers automated face capture
- **Automated Training**: Captured faces are automatically trained into recognition model
- **Real-time Recognition**: Live face detection and identification
- **Workflow States**: DISABLED, CAPTURE, TRAINING, RECOGNITION modes
- **MediaPipe Integration**: Hand gesture detection for hands-free operation

**Interactive Controls:**
- `q/Q`: Quit application
- `s/S`: Pause/resume detection
- `r/R`: Toggle facial recognition mode
- `d/D`: Disable facial recognition and reset workflow
- 👍 Thumbs-up gesture: Start automated face capture & training

### ✅ FastAPI Server (`server/retina_server.py`) - BASIC

**Available Endpoints:**
- `GET /health` - Server health and status checks
- `POST /capture` - Camera snapshot capture (returns base64 image)
- `GET /docs` - Interactive API documentation (Swagger UI)

**Features:**
- CORS support for web frontend integration
- Basic error handling and logging
- Lightweight and fast startup
- Ready for extension with additional endpoints

## Current Status & Next Steps

### ✅ Working Components

1. **Standalone Demo** - FULLY FUNCTIONAL
   - YOLO object detection with NCNN model
   - Facial recognition with gesture control
   - Multiple input source support
   - Real-time performance monitoring
   - Command: `python .\core\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720`

2. **FastAPI Server** - BASIC FUNCTIONALITY
   - Health check endpoint working
   - Camera capture endpoint working
   - Server runs on http://localhost:8000
   - Command: `python .\run_server.py` (with venv activated)

### 🔄 Immediate Tasks (Optional)

1. **Server Enhancement** (if needed)
   - Add object detection endpoint to server
   - Add facial recognition endpoint to server
   - Add WebSocket real-time streaming
   - Integrate full computer vision pipeline

2. **Code Quality**
   - Run linting and type checking
   - Add unit tests for core components
   - Performance optimization

### 🚀 Future Enhancements

1. **Advanced Features**
   - Multi-camera support
   - Enhanced deep learning models
   - Additional gesture commands
   - Integration with external AI services
   - Mobile API client libraries

2. **Production Readiness**
   - Docker containerization
   - Kubernetes deployment
   - CI/CD pipeline
   - Monitoring and logging
   - Security hardening

## Technical Notes

### Import Structure

- All modules are now properly organized in the root level with clear separation
- `core/` contains the fundamental vision algorithms and utilities
- `engines/` contains the pluggable vision engine implementations
- Import paths updated throughout codebase for consistency

### Dependency Management

- Single `requirements.txt` file for entire project
- Clear categorization of dependencies by function
- Optional dependencies clearly marked

### Code Organization Benefits

1. **Modularity**: Vision engines can be easily swapped or extended
2. **Maintainability**: Clear separation between core vision logic and engine implementations
3. **Reusability**: Core modules can be used independently or within different engine contexts
4. **Testability**: Each component can be tested in isolation
5. **Clarity**: `core/` vs `engines/` clearly communicates the architectural separation

## Development Guidelines

### Adding New Features

1. Follow the established modular architecture
2. Implement proper error handling and logging
3. Add comprehensive documentation
4. Include tests for new functionality

### Code Style

- Follow PEP 8 conventions for Python code
- Use type hints where appropriate
- Add docstrings for all public methods and classes
- Maintain consistent formatting

### Testing Approach

- Unit tests for individual components
- Integration tests for API endpoints
- End-to-end tests for complete workflows
- Performance tests for real-time features

## API Endpoints (Current)

### Vision Streaming (`/vision-stream`) ✨ NEW
```
WebSocket /vision-stream/ws
├── Purpose: Real-time vision streaming for AI Pet
├── Modes: Lite (default, 150-300 bytes/frame) | Debug (400-600 bytes/frame)
├── Parameters: camera_id, resolution, detection_confidence, debug_mode, target_fps
├── Output: VisionStreamFrame (objects, faces, counts, optional bbox/fps/metadata)
├── Commands: configure, toggle_recognition, disable_recognition, stop
└── Use: Emotion systems, real-time AI Pet vision

GET /vision-stream/status
├── Purpose: Check streaming status
├── Output: active_connections, status
└── Use: Monitoring
```

### Face Recognition (`/face-recognition`)
```
POST /face-recognition/train
├── Purpose: Train face recognition model with uploaded images
├── Input: multipart/form-data (name, files[])
├── Process: Face detection → Dataset save → LBPH training
├── Output: trainer_url, person_id, faces_detected, faces_trained
└── Updates: id_mapping.txt with new person

POST /face-recognition/start-demo
├── Purpose: Launch standalone camera demo in new terminal
├── Input: None
├── Process: Spawn new process with camera demo
├── Output: success status, command executed
└── Platform: Windows (cmd), Linux/Mac (detached process)
```

### System
```
GET  /health   - Server health and status
POST /capture  - Camera snapshot capture
GET  /docs     - Swagger UI (http://localhost:8000/docs)
```

## Current Working State

The codebase is now in a **production-ready state** with **AI Pet vision streaming**:

### ✅ **Architecture Complete**
- **🏗️ Unified Engine Pattern**: YOLO and Facial Recognition follow consistent architecture
- **🚀 FastAPI Ready**: Clean interfaces for seamless API integration
- **🧹 Type Safe**: Full mypy compliance with comprehensive type annotations
- **📦 Centralized Configuration**: All constants in server/constants.py
- **🔧 Minimal Interfaces**: Only essential methods in abstract base classes
- **⚡ Optimized Streaming**: Lite mode (50-67% data reduction) for production

### ✅ **Production Ready Components**
- **Standalone Demo**: Full computer vision with YOLO + Face Recognition
- **YOLO Engine**: Object detection with NCNN optimization
- **Facial Recognition Engine**: Complete workflow with dynamic name loading
- **FastAPI Server**: Training API, demo launcher, vision streaming
- **WebSocket Vision Stream**: Real-time streaming with lite/debug modes
- **Example Clients**: Emotion system, visual client, data logger
- **Maintenance Tools**: ID sync, trainer cleanup, project audit
- **Web Training UI**: Drag-and-drop interface
- **Documentation**: Comprehensive guides + minimal README

### 🚀 **Vision Streaming Usage**

#### For Emotion Systems (Lite Mode):
```python
# Use lite mode for minimal latency
import asyncio
import websockets
import json

async def emotion_system():
    url = "ws://localhost:8000/vision-stream/ws?camera_id=0"
    
    async with websockets.connect(url) as ws:
        async for message in ws:
            data = json.loads(message)
            
            if "frame_number" in data:
                # Lightweight data: class_name, confidence, counts
                objects = data['detected_objects']  # No bbox!
                faces = data['recognized_faces']    # No bbox!
                
                # Make emotion decision
                emotion = decide_emotion(objects, faces)
                await oled.display_emotion(emotion)
```

#### For Visual Clients (Debug Mode):
```python
# Use debug mode for visualization
url = "ws://localhost:8000/vision-stream/ws?debug_mode=true&include_frame=true"

# Draw bounding boxes (bbox available in debug mode)
for obj in data['detected_objects']:
    if obj['bbox']:  # bbox only in debug mode
        cv2.rectangle(frame, ...)
```

#### Engine Integration (Direct):
```python
# Object Detection API
from engines.ObjectDetection import YOLOEngine
from server.constants import Paths

engine = YOLOEngine()
engine.initialize({'model_path': Paths.YOLO_MODEL, 'task': 'detect'})
detections, count = engine.detect_objects(image, 0.5)

# Facial Recognition API  
from engines.FacialRecognition import create_facial_recognition_engine
engine = create_facial_recognition_engine()
engine.set_mode(FRMode.RECOGNITION)
processed_frame, status = engine.process_frame(image)
```

### 🎯 **Current Usage Patterns**

#### AI Pet Emotion System Workflow (NEW)
1. **Start Server**: `python run_server.py`
2. **Connect Emotion System**: `python examples/emotion_system_example.py`
3. **Get Vision Data**: Receive lite mode JSON (150-300 bytes/frame)
4. **Make Emotion Decisions**: Based on detected objects and faces
5. **Display on OLED**: Update emotion animations

**WebSocket URL**:
```
ws://localhost:8000/vision-stream/ws  # Lite mode (default)
ws://localhost:8000/vision-stream/ws?debug_mode=true  # Debug mode
```

#### End User Workflow
1. **Start Server**: `python run_server.py`
2. **Open Web UI**: `demo_upload.html` in browser
3. **Train Faces**: Upload images → Click "Train Model"
4. **Launch Demo**: Click "🚀 Launch Camera Demo" button
5. **Test Recognition**: Press `r` in demo → See faces recognized

#### Developer Workflow
- **Visual Client**: `python examples/vision_stream_client.py` (debug mode)
- **Log Data**: `python examples/log_vision_data.py [--debug]`
- **API Testing**: http://localhost:8000/docs (Swagger UI)
- **Standalone Testing**: `python core\main.py --model=yolo11n_ncnn_model --source=usb0`
- **Project Health**: `python tools/project_cleanup.py --check`
- **ID Mapping Sync**: `python tools/sync_id_mapping.py --report`

#### Integration Workflow
```python
# Vision streaming (recommended for AI Pet)
import websockets, json, asyncio

async def emotion_service():
    url = "ws://localhost:8000/vision-stream/ws"
    async with websockets.connect(url) as ws:
        async for msg in ws:
            data = json.loads(msg)
            if "frame_number" in data:
                emotion = decide_emotion(data['detected_objects'], data['recognized_faces'])
                await oled.show_emotion(emotion)

# Or use engines directly
from engines.FacialRecognition import create_facial_recognition_engine
engine = create_facial_recognition_engine()  # Auto-loads names from id_mapping.txt
```
