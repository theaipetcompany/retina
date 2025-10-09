# 🔍 Retina - Computer Vision API

Real-time object detection (YOLO) and facial recognition with FastAPI server.

## ✨ Features

- 🎯 **YOLO Object Detection** - Real-time detection with NCNN optimization
- 👤 **Facial Recognition** - Training and recognition via web UI
- 🎨 **Gesture Control** - Hands-free operation with MediaPipe
- 🌐 **FastAPI Server** - RESTful API endpoints
- 🖥️ **Standalone Demo** - Full-featured camera application
- 🤖 **AI Pet Mode** - Raspberry Pi 5 with OLED emotion display

## 📁 Project Structure

```
retina/
├── core/              # Standalone demo
├── engines/           # Vision engines
│   ├── ObjectDetection/      # YOLO engine
│   ├── FacialRecognition/    # Face recognition engine
│   └── EmotionSystem/        # AI Pet emotions (OLED display)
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

### Face Recognition
- `POST /face-recognition/train` - Train face recognition model with uploaded images
- `POST /face-recognition/start-demo` - Launch camera demo

### System
- `GET /health` - Server health check
- `POST /capture` - Capture camera snapshot
- `GET /docs` - Swagger UI

**See full API docs**: [docs/training-api.md](docs/training-api.md)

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

## 🤖 AI Pet Mode (Raspberry Pi 5)

Transform your Raspberry Pi into an AI Pet with emotional reactions!

### Hardware Setup
- Raspberry Pi 5 (or Pi 4)
- SSD1306 OLED Display (128x64, I2C)
- Camera module or USB webcam

### Quick Setup
```bash
# Run setup script
chmod +x setup_raspberry_pi.sh
./setup_raspberry_pi.sh

# Run AI Pet
chmod +x run_ai_pet.sh
./run_ai_pet.sh
```

### Emotions
The AI Pet reacts with different emotions based on what it sees:
- **Happy** 😊 - Recognizes known face
- **Excited** 🤩 - Sees pets (dog, cat, bird) or toys
- **Neutral** 😐 - Sees person or objects
- **Sleep** 😴 - Idle for 15+ seconds
- **Blink** 😑 - Regular idle behavior

**🤖 NEW: LLM-Based Emotions!** Use AI to make intelligent emotion decisions - [Setup Guide](docs/LLM-EMOTIONS.md)

**Full setup guide**: [docs/AI-PET-SETUP.md](docs/AI-PET-SETUP.md)

## 🔧 Troubleshooting

- **Camera not found**: Try different source (usb0, usb1)
- **Import errors**: Run from project root
- **Model loading slow**: First run downloads models

**For detailed help**: Check [docs/](docs/) folder

## 📦 Deployment

### Docker
```bash
make setup && make start
```

### Raspberry Pi 5
```bash
docker-compose -f docker-compose.rpi.yml up -d
```

**See deployment docs**: [docker/README.md](docker/README.md)

## 📚 Documentation

- [AI Pet Setup](docs/AI-PET-SETUP.md) - Raspberry Pi 5 with OLED emotions
- [LLM Emotions](docs/LLM-EMOTIONS.md) - 🤖 Intelligent AI-powered emotion decisions
- [Training API](docs/training-api.md) - Face recognition training
- [Engine Architecture](docs/engine-architecture.md) - System design
- [Launch Demo from UI](docs/launch-demo-from-ui.md) - One-click demo
- [Proof of Concept](docs/proof-of-concept.md) - Demo and testing

## 📝 License

AGPL-3.0 (based on Ultralytics YOLO)

---
