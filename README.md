# 🔍 Retina - Computer Vision API

Real-time object detection (YOLO) and facial recognition with FastAPI server.

## ✨ Features

- 🎯 **YOLO Object Detection** - Real-time detection with NCNN optimization
- 👤 **Facial Recognition** - Training and recognition via web UI
- 🎨 **Gesture Control** - Hands-free operation with MediaPipe
- 🌐 **FastAPI Server** - RESTful API endpoints
- 🖥️ **Standalone Demo** - Full-featured camera application
- 🤖 **Vision Streaming** - WebSocket API for AI Pet integration (NEW!)

## 📁 Project Structure

```
retina/
├── core/              # Standalone demo
├── engines/           # Vision engines (YOLO, Face Recognition)
├── server/            # FastAPI server
│   ├── routers/       # API endpoints
│   ├── services/      # Business logic
│   └── schemas/       # Data models
├── docs/              # Documentation
└── demo_upload.html   # Training UI
```

## ⚡ Quick Start

### 1. Clone Repository
```bash
git clone <repository-url>
cd retina
```

### 2. Create Virtual Environment (First Time Only)
```bash
python -m venv venv
```

### 3. Activate Virtual Environment
```bash
# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Start FastAPI Server
```bash
python .\run_server.py
```

### 6. Access Web Interface
- **Swagger UI**: http://localhost:8000/docs
- **Training UI**: Open `demo_upload.html` in your browser

### 7. Start Using
- ✅ **Train faces**: Upload images via `demo_upload.html`
- ✅ **Launch demo**: Click "Launch Camera Demo" button
- ✅ **Test API**: Try endpoints at http://localhost:8000/docs

### Or Run Standalone Demo Directly
```bash
python .\core\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720
```

## 🌐 API Endpoints

### Vision Streaming (AI Pet) 🤖
- `WebSocket /vision-stream/ws` - Real-time vision for emotion systems
  - Lite mode (default): 150-300 bytes/frame, optimized
  - Debug mode: Full data for visualization
- Examples: `emotion_system_example.py`, `vision_stream_client.py`

### Face Recognition
- `POST /face-recognition/train` - Train faces via web upload
- `POST /face-recognition/start-demo` - Launch camera demo

### System
- `GET /health`, `POST /capture`, `GET /docs` - Basic operations

**Docs**: [Vision Stream Guide](docs/VISION-STREAM-QUICKSTART.md) | [Training API](docs/training-api.md)

## 🎮 Standalone Demo

### Interactive Controls
- `r` - Toggle recognition mode
- `q` - Quit
- 👍 Thumbs up gesture - Start training

### Automated Workflow
1. Show thumbs up → Auto capture faces
2. Auto train model
3. Switch to recognition mode
4. Real-time face recognition!

## 🛠️ Development

### Engine Architecture
```python
# YOLO Detection
from engines.ObjectDetection import YOLOEngine
engine = YOLOEngine()
detections, count = engine.detect_objects(image)

# Face Recognition
from engines.FacialRecognition import create_facial_recognition_engine
engine = create_facial_recognition_engine()
frame, status = engine.process_frame(frame)
```

**See architecture docs**: [docs/engine-architecture.md](docs/engine-architecture.md)

## 🔧 Troubleshooting

- **Camera not found**: Try different source (usb0, usb1)
- **Import errors**: Run from project root
- **Model loading slow**: First run downloads models

**For detailed help**: Check [docs/](docs/) folder

## 📦 Deployment (Fix later!)

### Docker
```bash
make setup && make start
```

### Raspberry Pi 5
```bash
docker-compose -f docker-compose.rpi.yml up -d
```

**See deployment docs**: [docker/README.md](docker/README.md)

## 🛠️ Maintenance Tools

```bash
# Check project health
python tools/project_cleanup.py --check

# Sync ID mapping
python tools/sync_id_mapping.py --report

# Clean old trainers
python tools/cleanup_old_trainers.py --keep 3
```

## 📚 Documentation

- [Vision Stream Quickstart](docs/VISION-STREAM-QUICKSTART.md) - 5-min guide to AI Pet integration
- [AI Pet Architecture](docs/AI-PET-VISION-ARCHITECTURE.md) - Complete system design
- [Engine Architecture](docs/engine-architecture.md) - Core engine design
- [Training API](docs/training-api.md) - Face recognition API
- [Active Context](docs/active-context.md) - Current project state

## 📝 License

AGPL-3.0 (based on Ultralytics YOLO)

---
