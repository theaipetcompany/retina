# 🚀 Quick Start Guide

## 1. Setup (One Time)

```bash
# Install dependencies
pip install -r requirements.txt
```

## 2. Start Server

```bash
.\venv\scripts\activate
python .\run_server.py
```

Server runs at: **http://localhost:8000**

## 3. Train Face Recognition

Open `demo_upload.html` in your browser:

1. **Enter person's name** (e.g., "alex")
2. **Upload 9+ face images** (drag & drop)
3. **Click "Train Model"**
4. **Wait 5 seconds** for training
5. ✅ Done! Person saved to system

## 4. Test Recognition

Two options:

### Option A: One-Click Launcher (Recommended)
1. In `demo_upload.html`, scroll down
2. Click **"🚀 Launch Camera Demo"**
3. New terminal opens with camera
4. Press `r` to enable recognition
5. See your face labeled correctly!

### Option B: Manual Command
```bash
python .\core\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720
```

## 🎮 Demo Controls

- `r` - Toggle recognition mode
- `q` - Quit
- 👍 **Thumbs up** - Start auto training

## 📋 Complete Workflow Example

```bash
# 1. Start server
.\venv\scripts\activate
python .\run_server.py

# 2. Open browser
# Go to: demo_upload.html

# 3. Train someone
# - Name: "alex"
# - Upload: 9 photos
# - Click: "Train Model"

# 4. Launch demo
# - Click: "Launch Camera Demo"
# - Press: 'r' for recognition
# - Result: Face shows "alex" ✅
```

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| Camera not found | Try `--source=usb1` or `usb2` |
| Server won't start | Check if port 8000 is free |
| Training fails | Ensure faces are clearly visible in photos |
| Recognition shows "Unknown" | Train more images (15+ recommended) |

## 🌐 API Usage

```python
import requests

# Train face recognition
files = [
    ('files', open('photo1.jpg', 'rb')),
    ('files', open('photo2.jpg', 'rb')),
]
response = requests.post(
    'http://localhost:8000/face-recognition/train',
    files=files,
    data={'name': 'alex'}
)
print(response.json())

# Launch demo programmatically
response = requests.post('http://localhost:8000/face-recognition/start-demo')
print(response.json())
```

## 📚 Next Steps

- **Full API Docs**: Visit http://localhost:8000/docs
- **Architecture**: See [docs/PROJECT-OVERVIEW.md](docs/PROJECT-OVERVIEW.md)
- **Training API**: See [docs/training-api.md](docs/training-api.md)

---

**That's it! Train → Launch → Recognize in under 30 seconds** 🎉
