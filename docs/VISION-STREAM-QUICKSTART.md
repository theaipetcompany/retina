# Vision Stream Quick Start Guide

Get the AI Pet vision streaming up and running in 5 minutes!

**Version**: 1.1.0 (Optimized with Lite/Debug modes)  
**Status**: Production-ready  
**Tests**: 15/15 passing

## 🚀 Quick Start

### 1. Activate Virtual Environment

```bash
# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies (if not already done)

```bash
pip install -r requirements.txt
```

### 3. Start the Retina Server

```bash
python run_server.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 4. Test the Vision Stream

**Option A: Emotion System (Lite Mode - Optimized)**

```bash
python examples/emotion_system_example.py
```
Gets lightweight data (~150-300 bytes/frame) perfect for emotion decisions!

**Option B: Visual Client (Debug Mode - Full Display)**

```bash
python examples/vision_stream_client.py
```
Shows live camera feed with bounding boxes and all debug info.

**Option C: Log JSON Data**

```bash
# Lite mode (see optimized data)
python examples/log_vision_data.py

# Debug mode (see full data)
python examples/log_vision_data.py --debug
```

**Option D: Web Browser API Docs**

Open `http://localhost:8000/docs` and test via Swagger UI.

## 📊 What You'll See

### Console Output
```
🤖 AI Pet Vision Stream Client
==================================================
🔌 Connecting to vision stream...
✅ Connected to vision stream!
📊 Status: started - Vision stream started on camera 0

📹 Frame #30 | FPS: 15.2
   Objects detected: 2
   Faces recognized: 1
   😊 Emotion Decision: happy (sees Alice!)
```

### Data Structure (JSON)

#### Lite Mode (Default - Optimized for Emotion Systems)
```json
{
  "timestamp": "2025-10-10T17:30:45.123",
  "frame_number": 165,
  "detected_objects": [
    {
      "class_name": "person",
      "class_idx": 0,
      "confidence": 0.91
    }
  ],
  "object_count": 1,
  "recognized_faces": [
    {
      "name": "binhnguyen",
      "person_id": 1,
      "confidence": 37.0
    }
  ],
  "face_count": 1
}
```
**Size**: ~150-300 bytes/frame (50-67% smaller!)

#### Debug Mode (Full Data for Visualization)
Add `?debug_mode=true` to get bbox, fps, metadata, frame dimensions

## 🔧 Configuration

### WebSocket URL
```
ws://localhost:8000/vision-stream/ws?camera_id=0&resolution_width=640&resolution_height=480
```

### Common Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `camera_id` | 0 | Camera device ID |
| `resolution_width` | 640 | Frame width |
| `resolution_height` | 480 | Frame height |
| `detection_confidence` | 0.5 | YOLO threshold |
| **`debug_mode`** | **false** | **Enable full data (bbox, fps, metadata)** |
| `include_frame` | false | Include base64 frames |
| `target_fps` | 15 | Streaming FPS |

### Examples

**Lite mode for emotion system (default):**
```
ws://localhost:8000/vision-stream/ws?camera_id=0
```
~150-300 bytes/frame, perfect for production!

**Debug mode for development:**
```
ws://localhost:8000/vision-stream/ws?debug_mode=true
```
Includes bbox, fps, metadata for debugging.

**Debug mode with visual display:**
```
ws://localhost:8000/vision-stream/ws?debug_mode=true&include_frame=true
```
Full data + base64 frames for visualization.

**High quality, low FPS:**
```
ws://localhost:8000/vision-stream/ws?resolution_width=1280&resolution_height=720&target_fps=10
```

**Low quality, high FPS:**
```
ws://localhost:8000/vision-stream/ws?resolution_width=320&resolution_height=240&target_fps=30
```

## 🐍 Python Client Code

### Minimal Example

```python
import asyncio
import websockets
import json

async def connect():
    url = "ws://localhost:8000/vision-stream/ws?camera_id=0"
    
    async with websockets.connect(url) as ws:
        async for message in ws:
            data = json.loads(message)
            
            if "frame_number" in data:
                print(f"Frame {data['frame_number']}: "
                      f"{data['object_count']} objects, "
                      f"{data['face_count']} faces")

asyncio.run(connect())
```

### With Emotion Logic

```python
def decide_emotion(objects, faces):
    """AI Pet emotion based on vision."""
    
    # Owner detected → happy
    if any(f['name'] == 'Owner' for f in faces):
        return 'happy'
    
    # Dog/cat detected → excited
    if any(o['class_name'] in ['dog', 'cat'] for o in objects):
        return 'excited'
    
    # Alone → lonely
    if not objects:
        return 'lonely'
    
    return 'neutral'

async def emotion_service():
    url = "ws://localhost:8000/vision-stream/ws?camera_id=0"
    
    async with websockets.connect(url) as ws:
        async for message in ws:
            data = json.loads(message)
            
            if "frame_number" in data:
                emotion = decide_emotion(
                    data['detected_objects'],
                    data['recognized_faces']
                )
                
                # Update your OLED display here
                print(f"Emotion: {emotion}")
                # await oled.show_emotion(emotion)
```

## 🧪 Testing Without Camera

If you don't have a camera, you can test with a video file:

**1. Modify the WebSocket router** (temporary for testing):

```python
# In server/routers/vision_stream.py
# Change this line:
cap = cv2.VideoCapture(camera_id)

# To use video file:
cap = cv2.VideoCapture("path/to/video.mp4")
```

**2. Or use test mode** (coming soon):
```bash
python run_server.py --test-mode --video-file=test.mp4
```

## 🐛 Troubleshooting

### Camera Not Found

```bash
# Check available cameras (Windows)
python -c "import cv2; print([i for i in range(10) if cv2.VideoCapture(i).isOpened()])"

# Check available cameras (Linux)
ls /dev/video*
```

Try different camera IDs:
```
ws://localhost:8000/vision-stream/ws?camera_id=1
```

### Connection Refused

Check if server is running:
```bash
curl http://localhost:8000/health
```

### Low FPS

Reduce resolution or disable features:
```
ws://localhost:8000/vision-stream/ws?resolution_width=320&resolution_height=240&enable_object_detection=false
```

### WebSocket Library Missing

```bash
pip install websockets
```

## 📚 Next Steps

1. **Integrate with Emotion System**: Use vision data to control OLED emotions
2. **Add State Machine**: Track emotion history and transitions
3. **Implement Learning**: Save vision-emotion patterns
4. **Add Voice**: Combine with speech recognition
5. **Deploy to Pi**: Run on Raspberry Pi 5

## 📖 Documentation

- [AI Pet Vision Architecture](AI-PET-VISION-ARCHITECTURE.md) - Full architecture details
- [Vision Stream Examples](../examples/README.md) - Example client code
- [Engine Architecture](engine-architecture.md) - Core engine design

## 🆘 Support

- Check server logs: Look for errors in terminal running `run_server.py`
- Test endpoints: Visit `http://localhost:8000/docs`
- Review examples: See `examples/` directory
- Read architecture: See `docs/AI-PET-VISION-ARCHITECTURE.md`

---

**Happy coding! 🤖👁️**


