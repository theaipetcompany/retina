# Retina Project Overview

## System Architecture

### Dual-Mode System
1. **Standalone Demo** (`core/main.py`) - Full-featured camera application
2. **FastAPI Server** (`server/`) - RESTful API for web integration

### Vision Engines

#### YOLO Object Detection Engine
- **Location**: `engines/ObjectDetection/`
- **Model**: YOLO11n with NCNN optimization
- **Features**: Real-time detection, multiple input sources, configurable thresholds
- **Performance**: FPS monitoring, optimized for edge devices

#### Facial Recognition Engine
- **Location**: `engines/FacialRecognition/`
- **Components**:
  - `face_capture.py` - Automated face capture
  - `face_trainer.py` - LBPH model training
  - `face_recognizer.py` - Real-time recognition
  - `gesture_detector.py` - MediaPipe hand gestures
- **Workflow**: Capture → Train → Recognize (automated)
- **Features**: Gesture control, dynamic name loading, multi-person support

### FastAPI Server Components

#### Routers
- `health.py` - System health endpoints
- `camera.py` - Camera capture endpoints
- `face_recognition_training.py` - Training and demo launch endpoints

#### Services
- `HealthService` - System monitoring
- `CameraService` - Camera operations
- `FaceRecognitionTrainingService` - Complete ETL training pipeline

#### Schemas
- `common.py` - Shared response models
- `face_recognition_training.py` - Training-specific models

## Key Features

### Web UI (`demo_upload.html`)
- **Face Training**: Drag-and-drop image upload
- **One-Click Demo Launch**: Start camera demo from browser
- **Real-time Feedback**: Training progress and results
- **Responsive Design**: Modern gradient UI

### Dynamic Name Loading
- Names automatically loaded from `id_mapping.txt`
- No hardcoded configurations
- Synchronized between API and standalone demo

### Automated Workflow
1. User shows thumbs-up gesture
2. System captures face images automatically
3. Model trains in background
4. Recognition mode activates
5. Real-time face identification

## Input Sources

- **USB Cameras**: `--source=usb0`, `usb1`, etc.
- **Image Files**: `--source=image.jpg`
- **Video Files**: `--source=video.mp4`
- **Image Folders**: `--source=./images/`

## Configuration

### Standalone Demo
```bash
python .\core\main.py \
  --model=yolo11n_ncnn_model \
  --source=usb0 \
  --resolution=1280x720 \
  --thresh=0.5 \
  --record
```

### Server Configuration
```python
# Automatic initialization with defaults
python .\run_server.py

# Server URL: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Performance Optimization

### NCNN Models
- Faster inference than PyTorch models
- Optimized for edge devices
- Lower memory footprint

### Resolution Guidelines
- **720p (1280x720)**: Balanced performance
- **480p (640x480)**: Better FPS
- **1080p (1920x1080)**: Higher accuracy, lower FPS

### Confidence Thresholds
- **0.3-0.4**: Better detection rate
- **0.5**: Balanced (default)
- **0.6-0.8**: Higher precision

## Deployment Options

### Local Development
```bash
.\venv\scripts\activate
python .\run_server.py
```

### Docker (Production)
```bash
make setup && make start
```

### Raspberry Pi 5
```bash
docker-compose -f docker-compose.rpi.yml up -d
```

## API Endpoints

### Face Recognition
- **POST /face-recognition/train**
  - Train model with uploaded images
  - Returns trainer.yml download URL
  - Updates id_mapping.txt automatically

- **POST /face-recognition/start-demo**
  - Launch standalone demo in new terminal
  - Platform-specific process management

### System
- **GET /health** - Server status
- **POST /capture** - Camera snapshot
- **GET /docs** - Swagger UI

## Development Workflow

### Adding New Person
1. Open `demo_upload.html`
2. Upload 9+ face images
3. Click "Train Model"
4. Launch demo or use API

### Standalone Testing
1. Train via web UI
2. Click "Launch Camera Demo"
3. Press `r` for recognition
4. Verify face is recognized correctly

### API Integration
```python
import requests

# Train
files = [('files', open(f'image{i}.jpg', 'rb')) for i in range(9)]
response = requests.post(
    'http://localhost:8000/face-recognition/train',
    files=files,
    data={'name': 'alex'}
)

# Use trained model in standalone demo
# Names load automatically from id_mapping.txt
```

## File Structure Details

```
retina/
├── core/
│   ├── config.py           # CLI argument parsing
│   ├── main.py             # Standalone demo entry point
│   ├── source.py           # Video source handling
│   ├── utils.py            # FPS counter, utilities
│   └── visualization.py    # Drawing, recording
│
├── engines/
│   ├── __init__.py         # Abstract base classes
│   ├── ObjectDetection/
│   │   ├── yolo_engine.py  # YOLO implementation
│   │   └── __init__.py
│   └── FacialRecognition/
│       ├── facial_recognition_engine.py  # Main orchestrator
│       ├── face_capture.py              # Capture component
│       ├── face_trainer.py              # Training component
│       ├── face_recognizer.py           # Recognition component
│       ├── gesture_detector.py          # Gesture detection
│       ├── dataset/                     # Captured face images
│       └── trainer/
│           ├── trainer.yml              # Trained model
│           └── id_mapping.txt           # Person ID to name mapping
│
├── server/
│   ├── retina_server.py    # FastAPI application
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── health.py
│   │   ├── camera.py
│   │   └── face_recognition_training.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── health_service.py
│   │   ├── camera_service.py
│   │   └── face_recognition_training_service.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── common.py
│   │   └── face_recognition_training.py
│   ├── dependencies/
│   │   ├── __init__.py
│   │   └── services.py
│   └── static/
│       └── trainers/        # Downloadable trainer.yml files
│
├── docs/
│   ├── PROJECT-OVERVIEW.md  # This file
│   ├── training-api.md      # API documentation
│   ├── engine-architecture.md
│   ├── launch-demo-from-ui.md
│   ├── proof-of-concept.md
│   └── active-context.md
│
├── demo_upload.html         # Web training UI
├── run_server.py            # Server entry point
├── requirements.txt         # Python dependencies
└── yolo11n_ncnn_model/      # YOLO model files
```

## Technology Stack

### Core Libraries
- **OpenCV** - Image processing, camera capture
- **Ultralytics** - YOLO models
- **MediaPipe** - Gesture detection
- **FastAPI** - REST API server
- **Pydantic** - Data validation

### Facial Recognition
- **Haar Cascade** - Face detection
- **LBPH** - Face recognition (Local Binary Patterns Histograms)
- **NumPy** - Numerical operations

### YOLO Detection
- **NCNN** - Optimized inference engine
- **ONNX** - Model interchange format

## Security Considerations

### Production Deployment
- Add authentication to training endpoints
- Implement rate limiting
- Validate file uploads
- Sanitize user inputs
- Use HTTPS
- Restrict CORS origins

### Local Development
- Default CORS allows all origins
- No authentication required
- File upload size limits apply

## Performance Metrics

### Standalone Demo
- **FPS**: 15-30 on standard laptop
- **Detection Latency**: 30-50ms per frame
- **Memory Usage**: ~500MB with models loaded

### API Server
- **Training Time**: 2-5 seconds for 15 faces
- **Recognition Latency**: 30-80ms per request
- **Concurrent Requests**: Supports multiple clients

## Troubleshooting

### Camera Issues
- **Permission denied**: Check camera permissions
- **Already in use**: Close other applications
- **Not found**: Try different USB ports or indices

### Model Issues
- **Loading slow**: First run downloads models
- **Out of memory**: Use smaller resolution
- **Low accuracy**: Increase confidence threshold

### Import Errors
- **Module not found**: Run from project root
- **Version conflicts**: Reinstall requirements
- **Path issues**: Check PYTHONPATH

## Future Enhancements

### Planned Features
- Real-time video streaming via WebSocket
- Multi-camera support
- Cloud deployment templates
- Mobile API clients
- Enhanced model options

### Optimization Opportunities
- Model quantization
- GPU acceleration
- Batch processing
- Caching strategies

## Testing

### Manual Testing
1. **Standalone Demo**: Test with camera
2. **API Training**: Upload images via web UI
3. **Recognition**: Verify correct names
4. **Demo Launch**: Test one-click launcher

### Automated Testing
- Unit tests for services
- Integration tests for API endpoints
- Performance benchmarks
- Load testing

## Maintenance

### Regular Tasks
- Update YOLO models
- Clear old trainer files
- Monitor disk usage
- Review error logs

### Monitoring
- FPS performance
- API response times
- Memory usage
- Disk space

## Contributing

### Code Style
- PEP 8 compliance
- Type hints required
- Docstrings for public APIs
- Comments for complex logic

### Git Workflow
1. Fork repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

## License

AGPL-3.0 - Same as Ultralytics YOLO

---

**Last Updated**: October 2025
