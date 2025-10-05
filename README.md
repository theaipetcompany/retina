# Retina Computer Vision API

A modern Python-based computer vision system featuring **dual-mode architecture** with unified engine design. Provides real-time object detection using YOLO and comprehensive facial recognition with automated workflow support.

## 🏗️ Architecture Overview

Retina uses a **clean engine architecture** that separates concerns and enables easy FastAPI integration:

### **Dual-Mode System**
1. **Full-Featured Standalone Demo** (`core/main.py`) - Complete computer vision experience
2. **FastAPI Server** (`server/retina_server.py`) - API-ready endpoints for web integration

### **Unified Engine Architecture**
- **Object Detection Engine**: YOLO-based detection with NCNN optimization
- **Facial Recognition Engine**: Complete workflow with gesture control
- **Standardized Interfaces**: Consistent APIs across all vision engines
- **FastAPI Ready**: Clean separation for easy web service integration

## 📁 Project Structure

```
retina/
├── core/                           # Core computer vision modules
│   ├── config.py                   # Configuration and argument parsing  
│   ├── main.py                     # 🎯 Standalone demo (FULL FEATURED)
│   ├── source.py                   # Camera and video source handling
│   ├── utils.py                    # Utility functions and FPS counter
│   └── visualization.py            # Result visualization and recording
├── engines/                        # 🚀 Unified Vision Engine Architecture
│   ├── __init__.py                 # Abstract base classes (VisionEngine, FacialRecognitionEngine)
│   ├── ObjectDetection/            # YOLO object detection engine
│   │   ├── __init__.py             # Engine exports
│   │   └── yolo_engine.py          # YOLO engine implementation
│   └── FacialRecognition/          # Comprehensive facial recognition engine
│       ├── __init__.py             # Engine exports  
│       ├── facial_recognition_engine.py # 🎯 Main engine orchestrator
│       ├── face_capture.py         # Face capture component
│       ├── face_trainer.py         # Model training component
│       ├── face_recognizer.py      # Recognition component
│       └── gesture_detector.py     # MediaPipe gesture detection
├── server/                         # FastAPI server implementation
│   ├── retina_server.py            # 🌐 Basic FastAPI server
│   ├── schemas/                    # Pydantic models (future expansion)
│   ├── services/                   # Business logic (future expansion)
│   ├── routers/                    # Route handlers (future expansion)
│   └── dependencies/               # Dependency injection (future expansion)
├── docs/                           # Documentation
├── requirements.txt                # Python dependencies
├── run_server.py                   # Server runner script
└── yolo11n_ncnn_model/             # NCNN optimized YOLO model
```

### 🏗️ **Engine Architecture Benefits**

- **🔄 Unified Pattern**: Both YOLO and Facial Recognition follow the same architecture
- **🚀 API-Ready**: Clean interfaces designed for FastAPI integration
- **🧩 Modular**: Components can be used independently or together
- **📦 Reusable**: Engines work in demo, API, or batch processing contexts
- **🔧 Extensible**: Easy to add new vision engines following the same pattern

## Installation

### Prerequisites

- Python 3.8 or higher
- Webcam or camera device (for real-time features)

### Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd retina
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Download YOLO model** (first run)

   ```bash
   # The server will automatically download yolo11n.pt on first startup
   # Or manually download with:
   yolo detect predict model=yolo11n.pt
   ```

## Docker Deployment (Recommended)

For production deployments and easy development setup, use Docker:

### Quick Docker Setup

#### Development

```bash
# Set up and start development environment
make setup && make start

# Or use the development script
./docker/dev-setup.sh start
```

#### Production

```bash
# Deploy to production
make deploy-prod
```

### Docker Features

- **Multi-stage builds** for optimal security and size
- **Development mode** with hot reload
- **Production mode** with multiple workers
- **Health checks** and monitoring
- **Persistent volumes** for models and data
- **Environment-based configuration**
- **Camera device support** (optional)

### Docker Commands

```bash
# View logs
make logs

# Run tests
make test

# Health check
make health

# Stop environment
make stop

# Clean up
make cleanup
```

For detailed Docker documentation, see [docker/README.md](docker/README.md).

## 🚀 Quick Start

### **Option 1: Full-Featured Standalone Demo (Recommended)**

Experience the complete computer vision system with both YOLO detection and facial recognition:

```bash
# Activate virtual environment
.\venv\scripts\activate

# Run with USB camera and 720p resolution  
python .\core\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720

# Alternative sources
python .\core\main.py --model=yolo11n_ncnn_model --source=image.jpg
python .\core\main.py --model=yolo11n_ncnn_model --source=video.mp4
python .\core\main.py --model=yolo11n_ncnn_model --source=./images/
```

#### **🎮 Interactive Controls**
- **`q` or `Q`**: Quit the application
- **`s` or `S`**: Pause detection (press any key to resume)
- **`r` or `R`**: Toggle facial recognition mode
- **`d` or `D`**: Disable facial recognition and reset workflow
- **👍 Thumbs-up gesture**: Start automated face capture & training

#### **🤖 Automated Workflow**
1. **Show thumbs-up** to camera → Automatic face capture starts
2. **Capture completes** → Model training begins automatically  
3. **Training finishes** → Recognition mode activates automatically
4. **Real-time recognition** → See your face detected and identified!

### **Option 2: FastAPI Server (API Integration)**

Start the lightweight server for web integration:

```bash
# Activate virtual environment
.\venv\scripts\activate

# Start the server  
python .\run_server.py
```

**Server URL**: `http://localhost:8000`

#### **🌐 Available Endpoints**
- **`GET /health`** - Server health and status
- **`POST /capture`** - Camera snapshot capture  
- **`GET /docs`** - Interactive API documentation (Swagger UI)

#### **🔮 Future API Endpoints** (Ready for Implementation)
- **`POST /detect`** - Object detection from images
- **`POST /recognize`** - Facial recognition from images
- **`POST /train`** - Train facial recognition models
- **`WS /stream`** - Real-time video streaming

## API Endpoints

### GET /health

Returns server health and status information.

**Response:**

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "active_connections": 0,
  "model_loaded": false
}
```

**cURL Example:**

```bash
curl http://localhost:8000/health
```

### POST /capture

Captures a snapshot from the default camera (camera index 0).

**Request Body:** None required

**Response:**

```json
{
  "image_base64": "base64-encoded-image-data"
}
```

**cURL Example:**

```bash
curl -X POST http://localhost:8000/capture
```

### GET /docs

Interactive API documentation (Swagger UI) for testing endpoints.

**Access:** `http://localhost:8000/docs`


## Usage Examples

### Using the FastAPI Server with Python requests

```python
import requests
import base64
from PIL import Image
import io

# Check server health
response = requests.get("http://localhost:8000/health")
print(f"Server status: {response.json()}")

# Capture image from camera
response = requests.post("http://localhost:8000/capture")
if response.status_code == 200:
    result = response.json()
    image_data = base64.b64decode(result['image_base64'])
    
    # Save captured image
    with open("captured_image.jpg", "wb") as f:
        f.write(image_data)
    print("Image captured and saved!")
else:
    print(f"Error: {response.text}")
```

### Using with JavaScript/TypeScript

```javascript
// Check server health
async function checkHealth() {
  const response = await fetch('http://localhost:8000/health');
  const health = await response.json();
  console.log('Server health:', health);
  return health;
}

// Capture image from camera
async function captureImage() {
  const response = await fetch('http://localhost:8000/capture', {
    method: 'POST',
  });

  if (response.ok) {
    const result = await response.json();
    // Display captured image
    const img = document.createElement('img');
    img.src = `data:image/jpeg;base64,${result.image_base64}`;
    document.body.appendChild(img);
    return result;
  } else {
    console.error('Failed to capture image');
  }
}

// Example usage
checkHealth().then(() => {
  console.log('Server is ready!');
  captureImage();
});
```

## Standalone Demo Features

The standalone demo (`core/main.py`) provides the complete computer vision experience:

### YOLO Object Detection
- **Real-time Detection**: Live object detection with bounding boxes and confidence scores
- **Multiple Models**: Support for various YOLO models including NCNN optimized versions
- **Configurable Thresholds**: Adjustable confidence levels for detection
- **FPS Monitoring**: Real-time performance metrics

### Facial Recognition System
- **Gesture-Controlled Workflow**: Thumbs-up gesture triggers automated face capture
- **Automated Training**: Captured faces are automatically trained into recognition model
- **Real-time Recognition**: Live face detection and identification
- **Workflow States**: DISABLED, CAPTURE, TRAINING, RECOGNITION modes
- **MediaPipe Integration**: Hand gesture detection for hands-free operation

### Input Source Support
- **USB Cameras**: `--source=usb0`, `--source=usb1`, etc.
- **Image Files**: `--source=image.jpg`
- **Video Files**: `--source=video.mp4`
- **Image Folders**: `--source=./images/`

### Example Commands

```bash
# USB camera with 720p resolution
python .\core\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720

# Process a video file
python .\core\main.py --model=yolo11n_ncnn_model --source=video.mp4

# Process images in a folder
python .\core\main.py --model=yolo11n_ncnn_model --source=./test_images/

# Record output (requires --resolution)
python .\core\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720 --record
```

## 🛠️ Engine Architecture & Development

### **🏗️ Vision Engine Design**

The refactored architecture provides clean, reusable engines that follow consistent patterns:

#### **Object Detection Engine**
```python
from engines.ObjectDetection import YOLOEngine

# Initialize engine
engine = YOLOEngine()
engine.initialize({'model_path': 'yolo11n_ncnn_model'})

# Run detection
detections, count = engine.detect_objects(image, confidence=0.5)
```

#### **Facial Recognition Engine**  
```python
from engines.FacialRecognition import create_facial_recognition_engine
from engines import FRMode

# Initialize engine
engine = create_facial_recognition_engine({
    'names_database': {0: 'Unknown', 1: 'Alice', 2: 'Bob'},
    'confidence_threshold': 50
})

# Set mode and process frames
engine.set_mode(FRMode.RECOGNITION)
processed_frame, status = engine.process_frame(frame)
```

### **🚀 FastAPI Integration Ready**

Both engines are designed for seamless FastAPI integration:

```python
from fastapi import FastAPI
from engines.ObjectDetection import YOLOEngine
from engines.FacialRecognition import create_facial_recognition_engine

app = FastAPI()

# Initialize engines once
yolo_engine = YOLOEngine()
yolo_engine.initialize({'model_path': 'yolo11n_ncnn_model'})

fr_engine = create_facial_recognition_engine()

@app.post("/detect")
async def detect_objects(image_data: bytes):
    detections, count = yolo_engine.detect_objects(image, 0.5)
    return {"detections": detections, "count": count}

@app.post("/recognize")  
async def recognize_faces(image_data: bytes):
    processed_frame, status = fr_engine.process_frame(image)
    return {"status": status}
```

### **🔧 Adding New Vision Engines**

1. **Create engine class** implementing the appropriate abstract base class
2. **Follow the pattern**: `initialize()`, `process_frame()`, etc.
3. **Add to engines directory** with proper `__init__.py` exports
4. **Use in demo or API** - consistent interface across all engines

### Configuration

The server accepts basic configuration through the `RetinaServer` constructor:

```python
from server.retina_server import RetinaServer

config = {
    'vision_engine': {
        'model_path': 'yolo11n_ncnn_model',
        'confidence_threshold': 0.5
    }
}

server = RetinaServer(config=config)
server.run(host="0.0.0.0", port=8000)
```

### Standalone Demo Configuration

The demo application supports various command-line options:

```bash
# Available options
python .\core\main.py --help

# Common configurations
--model=yolo11n_ncnn_model    # NCNN optimized model (recommended)
--model=yolo11n.pt            # Standard PyTorch model
--source=usb0                 # USB camera
--resolution=1280x720         # Output resolution
--thresh=0.5                  # Confidence threshold
--record                      # Record output video
```

## Troubleshooting

### Common Issues

- **Virtual Environment**: Always activate the virtual environment before running: `.\venv\scripts\activate`
- **Model Loading**: First run may take time as YOLO models are downloaded/initialized
- **Camera Access**: Ensure camera permissions and that no other application is using the camera
- **Import Errors**: Make sure you're running from the project root directory
- **Missing Dependencies**: Install requirements with `pip install -r requirements.txt`

### Performance Tips

- **Use NCNN Models**: `yolo11n_ncnn_model` provides better performance than standard PyTorch models
- **Reduce Resolution**: Lower resolutions (640x480) improve real-time performance
- **Adjust Confidence**: Lower thresholds (0.3-0.4) for better detection, higher (0.6-0.8) for precision
- **Monitor FPS**: Use the built-in FPS counter to optimize settings

### Development Tips

- **Test Standalone First**: Always test with `core/main.py` before using the server
- **Check Logs**: Server logs provide detailed error information
- **Use Interactive Docs**: Visit `http://localhost:8000/docs` for API testing
- **Camera Index**: Try different camera indices (0, 1, 2) if default doesn't work

## Raspberry Pi 5 Deployment

The Retina API is fully compatible with Raspberry Pi 5 and includes optimizations for ARM64 architecture.

### Prerequisites for Raspberry Pi 5

- **Raspberry Pi 5** (8GB RAM recommended for better performance)
- **Raspberry Pi OS** (64-bit) or any ARM64 Linux distribution
- **Docker** and **Docker Compose** installed
- **Camera Module** (optional, for camera features)

### Quick Start with Docker Compose

1. **Clone and navigate to the project:**
   ```bash
   git clone <repository-url>
   cd retina
   ```

2. **Run with Raspberry Pi optimizations:**
   ```bash
   docker-compose -f docker-compose.rpi.yml up -d
   ```

3. **Verify deployment:**
   ```bash
   curl http://localhost:6000/health
   ```

### Raspberry Pi Specific Optimizations

The included configuration provides several Raspberry Pi 5 optimizations:

- **Memory Management**: Optimized memory usage for 2-8GB RAM systems
- **Model Selection**: Uses `yolo11n.pt` (nano model) for faster inference
- **Threading**: Optimized OpenMP and MKL threading for ARM64
- **Resolution**: Lower default resolution for better performance
- **Confidence Thresholds**: Adjusted for ARM64 performance characteristics

### Manual Installation (Alternative)

For development or custom deployments:

1. **Install system dependencies:**
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv libopencv-dev
   ```

2. **Install Python dependencies:**
   ```bash
   pip3 install -r requirements-rpi.txt
   ```

3. **Run the server:**
   ```bash
   python3 run_server.py
   ```

### Performance Tuning for Raspberry Pi 5

- **Use nano models** (`yolo11n.pt`) for best performance
- **Lower resolution** (320x240) for real-time applications
- **Reduce confidence thresholds** (0.3) for better detection rates
- **Enable model quantization** for faster inference
- **Use RAM-based model caching** (`/tmp/retina_models`)

### Troubleshooting Raspberry Pi Issues

- **Memory Issues**: Monitor with `htop` and consider reducing workers in `docker-compose.rpi.yml`
- **Camera Access**: Ensure camera is enabled in `raspi-config` and permissions are set
- **Overheating**: Monitor temperature with `vcgencmd measure_temp`
- **Storage**: Use external storage for model files if running low on space

### Advanced Configuration

For advanced users, you can customize:

- **Custom models**: Place models in `./models/` directory
- **Camera settings**: Modify `core/config-rpi.py` for camera-specific tuning
- **Performance**: Adjust threading and memory settings in `docker-compose.rpi.yml`

## License

This project builds upon Ultralytics YOLO implementation and follows the same AGPL-3.0 license terms.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 🗺️ Roadmap

### ✅ **Completed (October 2025)**
- [x] **Unified Engine Architecture** - Clean, reusable vision engines
- [x] **YOLO Object Detection Engine** - NCNN optimized with standardized interface
- [x] **Comprehensive Facial Recognition Engine** - Complete workflow with gesture control
- [x] **Dual-Mode System** - Standalone demo + FastAPI server
- [x] **Type Safety** - Full mypy type checking compliance
- [x] **Automated Workflow** - Thumbs-up gesture → capture → training → recognition

### 🚧 **Next Steps**
- [ ] **Complete FastAPI Integration** - Add detection and recognition endpoints
- [ ] **WebSocket Streaming** - Real-time video processing via WebSocket
- [ ] **Multi-camera Support** - Camera management and switching
- [ ] **Enhanced Models** - Integration with more advanced recognition models
- [ ] **Mobile API Clients** - React Native / Flutter integration libraries
- [ ] **Kubernetes Deployment** - Production-ready container orchestration

### 🔮 **Future Vision**
- [ ] **Edge AI Integration** - LLaMA.cpp and other edge AI services
- [ ] **Cloud Deployment** - AWS/GCP/Azure deployment templates  
- [ ] **Real-time Analytics** - Performance monitoring and analytics dashboard
- [ ] **Plugin Architecture** - Third-party engine integration system
