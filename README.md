# Retina Computer Vision API

A Python-based computer vision API server for face recognition and real-time observation. The Retina API provides endpoints for person identification, real-time monitoring via WebSocket, and image capture functionality.

## Overview

The Retina API server exposes the following core functionalities:

- **Person Identification** (`/identify`): Identify individuals from images with confidence scoring
- **Real-time Observation** (`/observe`): WebSocket-based continuous monitoring and detection
- **Image Capture** (`/capture`): Snapshot capture from camera feeds
- **Health Monitoring** (`/health`): Server health and status checks
- **Mode Management** (`/mode`): Switch between FOCUS and CHILL modes for emotion-based responses

## Project Structure

```
retina/
├── core/                  # Core computer vision modules
│   ├── config.py          # Configuration and argument parsing
│   ├── model.py           # YOLO model wrapper and detection logic
│   ├── emotion_system.py  # Emotion analysis and mode management
│   ├── source.py          # Camera and video source handling
│   ├── utils.py           # Utility functions and FPS counter
│   ├── visualization.py   # Result visualization and recording
│   └── main.py            # Standalone demo application
├── engines/               # Vision engine implementations
│   ├── __init__.py        # Abstract base classes and data structures
│   ├── opencv/            # OpenCV-based vision engine
│   └── yolo/              # YOLO-based vision engine
├── server/                # API server implementation
│   └── retina_server.py   # FastAPI server with all endpoints
├── docs/                  # Documentation
│   ├── proof-of-concept.md # Original API specification
│   └── active-context.md   # Current development context
├── requirements.txt        # Consolidated dependencies
└── run_server.py          # Simple server runner script
```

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

## Quick Start

### Start the API Server

```bash
# Simple server startup
python run_server.py

# Or run directly with custom configuration
python -c "
from retina.vision_engines.yolo_engine import YOLOVisionEngine
from server.retina_server import RetinaServer

config = {
    'vision_engine': {
        'model_path': 'yolo11n.pt',
        'confidence_threshold': 0.5,
        'initial_mode': 'FOCUS'
    }
}

server = RetinaServer(config=config)
server.run()
"
```

The server will start on `http://localhost:6000` with the following endpoints:

- `GET /` - API information and available endpoints
- `GET /health` - Health check and server status
- `POST /identify` - Identify persons from images
- `WebSocket /observe` - Real-time observation
- `POST /capture` - Capture camera snapshots
- `POST /mode/{mode}` - Set vision engine mode
- `POST /mode/toggle` - Toggle between FOCUS and CHILL modes

## API Endpoints

### POST /identify

Identifies a person from an image buffer.

**Request Body:**

```json
{
  "name": "string (optional)",
  "image": "base64-encoded-image-data"
}
```

**Response:**

```json
{
  "id": "camera1",
  "name": "Anna",
  "similarity": 0.92,
  "confidence": "high",
  "metadata": {
    "relationshipType": "friend",
    "lastSeen": "2025-01-20T14:30:00Z",
    "interactionCount": 1,
    "emotion": "normal",
    "emotionExplanation": "Person detected with neutral expression"
  }
}
```

**cURL Example:**

```bash
curl -X POST http://localhost:6000/identify \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John",
    "image": "base64-encoded-image-data"
  }'
```

### WebSocket /observe?id=camera1

Establishes a real-time observation connection for continuous person detection.

**Connection:**

```javascript
const socket = new WebSocket('ws://localhost:6000/observe?id=camera1');
socket.onmessage = (event) => {
  console.log(JSON.parse(event.data));
};
```

**Message Format:**

```json
{
  "id": "camera1",
  "name": "Anna",
  "similarity": 0.9,
  "confidence": "high",
  "metadata": {
    "relationshipType": "friend",
    "lastSeen": "2025-01-20T14:30:00Z",
    "interactionCount": 1,
    "emotion": "happy",
    "emotionExplanation": "Person detected with positive objects nearby",
    "objectCount": 5
  }
}
```

### POST /capture

Captures a snapshot from the specified camera.

**Request Body:**

```json
{
  "camera_id": "camera1"
}
```

**Response:**

```json
{
  "message": "Image captured successfully",
  "image": "base64-encoded-image-data",
  "timestamp": "2025-01-20T14:35:22Z"
}
```

**cURL Example:**

```bash
curl -X POST http://localhost:6000/capture \
  -H "Content-Type: application/json" \
  -d '{"camera_id": "camera1"}'
```

### GET /health

Returns server health and status information.

**Response:**

```json
{
  "status": "healthy",
  "vision_engine_initialized": true,
  "active_connections": 2,
  "current_mode": "FOCUS"
}
```

### POST /mode/{mode}

Set the vision engine mode (FOCUS or CHILL).

**Parameters:**

- `mode`: Either "FOCUS" or "CHILL"

**Response:**

```json
{
  "message": "Mode set to FOCUS"
}
```

### POST /mode/toggle

Toggle between FOCUS and CHILL modes.

**Response:**

```json
{
  "message": "Mode toggled to CHILL"
}
```

## Modes and Emotion System

### FOCUS Mode

- **Purpose**: Optimized for deep work and concentration
- **Triggers ANGRY emotion when detecting**: cell phones, laptops, TVs, tablets, books, magazines
- **Maintains NORMAL emotion for**: person detection, no distractions
- **Use case**: Perfect for monitoring work environments and productivity

### CHILL Mode

- **Purpose**: Relaxed, positive environment monitoring
- **Triggers HAPPY emotion when detecting**: people, pets (dogs, cats, birds), plants, food, beverages
- **Maintains NORMAL emotion for**: general objects
- **Use case**: Ideal for leisure spaces, social areas, or relaxation monitoring

## Usage Examples

### Using with Python requests

```python
import requests
import base64

# Read image file
with open("person.jpg", "rb") as f:
    image_data = base64.b64encode(f.read()).decode()

# Identify person
response = requests.post("http://localhost:6000/identify", json={
    "name": "John",
    "image": image_data
})

if response.status_code == 200:
    result = response.json()
    print(f"Identified: {result['name']} (confidence: {result['confidence']})")
    print(f"Emotion: {result['metadata']['emotion']}")
else:
    print(f"Error: {response.text}")
```

### Using with JavaScript/TypeScript

```javascript
// Identify person
async function identifyPerson(imageBuffer, name = null) {
  const response = await fetch('http://localhost:6000/identify', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      name: name,
      image: imageBuffer.toString('base64'),
    }),
  });

  return await response.json();
}

// Real-time observation
function startObservation(cameraId = 'camera1') {
  const socket = new WebSocket(`ws://localhost:6000/observe?id=${cameraId}`);

  socket.onmessage = (event) => {
    const observation = JSON.parse(event.data);
    console.log('Detected:', observation);

    if (observation.name === 'unknown') {
      console.log('Unknown person detected');
    }

    // Handle emotion-based responses
    if (observation.metadata?.emotion === 'angry') {
      console.log(
        'Distraction detected:',
        observation.metadata.emotionExplanation
      );
    }
  };

  return socket;
}

// Capture image
async function captureImage(cameraId = 'camera1') {
  const response = await fetch('http://localhost:6000/capture', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      camera_id: cameraId,
    }),
  });

  return await response.json();
}

// Mode management
async function setMode(mode) {
  const response = await fetch(`http://localhost:6000/mode/${mode}`, {
    method: 'POST',
  });

  return await response.json();
}
```

## Standalone Demo

You can also run the standalone YOLO demo for testing and development:

```bash
python core/main.py --model yolo11n.pt --source usb0 --resolution 1280x720
```

**Controls:**

- `q` or `Q`: Quit the application
- `s` or `S`: Pause detection (press any key to resume)
- `p` or `P`: Save the current frame as an image file
- `m` or `M`: Toggle between Focus and Chill modes
- `f` or `F`: Set Focus mode explicitly
- `c` or `C`: Set Chill mode explicitly

## Development

### Project Structure Benefits

1. **Modular Design**: Vision engines can be easily swapped or extended
2. **Clean Separation**: API server, vision logic, and demo code are properly separated
3. **Reusable Components**: YOLO modules can be used independently or within the API server
4. **Easy Testing**: Each component can be tested in isolation

### Adding New Vision Engines

1. Implement the `VisionEngine` abstract base class in `retina/vision_engines/`
2. Override all required methods (`initialize`, `detect_objects`, `identify_person`, etc.)
3. Update server imports to include your new engine

### Configuration

The server accepts configuration through the `RetinaServer` constructor:

```python
config = {
    'vision_engine': {
        'model_path': 'path/to/your/model.pt',
        'confidence_threshold': 0.5,
        'initial_mode': 'FOCUS'  # or 'CHILL'
    }
}

server = RetinaServer(config=config)
```

## Troubleshooting

### Common Issues

- **Model Download**: First run may take time as YOLO models are downloaded automatically
- **Camera Access**: Ensure camera permissions and that no other application is using the camera
- **WebSocket Connections**: Check browser console for connection errors and ensure server is running
- **Import Errors**: Make sure you're running from the project root directory

### Performance Tips

- Use smaller YOLO models (`yolo11n.pt`) for faster inference
- Reduce resolution for real-time applications
- Adjust confidence thresholds based on your use case
- Consider using GPU acceleration if available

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

## Roadmap

- [ ] Enhanced facial recognition with deep learning models
- [ ] Multi-camera support with camera management
- [ ] Integration with external AI services (LLaMA.cpp, etc.)
- [ ] Mobile API client libraries
- [ ] Docker containerization for easy deployment
- [ ] Kubernetes deployment manifests
