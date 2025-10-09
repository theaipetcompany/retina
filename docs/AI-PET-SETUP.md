# AI Pet Setup Guide for Raspberry Pi 5

This guide will help you set up your AI Pet system on Raspberry Pi 5 with OLED display for emotional reactions.

## 🎯 Overview

The AI Pet system integrates:
- **Object Detection** (YOLO) - See the world
- **Facial Recognition** - Recognize people
- **Emotion System** - React with emotions on OLED display

## 🛠️ Hardware Requirements

### Required Components
1. **Raspberry Pi 5** (recommended) or Raspberry Pi 4
2. **SSD1306 OLED Display** (128x64, I2C interface)
3. **Camera Module** or USB webcam
4. **Power Supply** (5V 3A for Pi 5)
5. **MicroSD Card** (32GB+ recommended)

### OLED Display Wiring

Connect the OLED display to Raspberry Pi I2C pins:

```
OLED Display    →    Raspberry Pi 5
─────────────────────────────────────
VCC             →    3.3V (Pin 1)
GND             →    Ground (Pin 6)
SDA             →    GPIO2 (Pin 3)
SCL             →    GPIO3 (Pin 5)
```

## 📦 Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd retina
```

### 2. Run Setup Script

```bash
chmod +x setup_raspberry_pi.sh
./setup_raspberry_pi.sh
```

This script will:
- Update system packages
- Install dependencies (OpenCV, I2C tools, etc.)
- Enable I2C interface
- Create Python virtual environment
- Install Python packages
- Test OLED display

### 3. Verify I2C Connection

After setup, verify the OLED is detected:

```bash
sudo i2cdetect -y 1
```

You should see `3c` or `3d` in the output (default I2C address for SSD1306).

## 🚀 Running the AI Pet

### Quick Start

```bash
# Make run script executable
chmod +x run_ai_pet.sh

# Run with default settings (camera 0)
./run_ai_pet.sh
```

### Advanced Usage

```bash
# Custom camera source
./run_ai_pet.sh -s 0

# Specific resolution
./run_ai_pet.sh -r 640x480

# Process a video file
./run_ai_pet.sh -s video.mp4

# Custom model and threshold
./run_ai_pet.sh -m yolo11n.pt -t 0.6
```

### Manual Activation (Alternative)

```bash
# Activate virtual environment
source venv/bin/activate

# Run main script
python3 core/main.py --source 0 --model yolo11n.pt
```

## 🎭 Emotion System

### Available Emotions

The AI Pet has the following emotions:

| Emotion | Trigger |
|---------|---------|
| **happy** | Recognizes known face |
| **happy2** | Detects food objects |
| **happy3** | Thumbs up gesture |
| **excited** | Sees exciting objects (dog, cat, bird, toys) |
| **neutral** | Default state, person detected |
| **blink** | Idle behavior |
| **blink2** | Regular blinking |
| **sleep** | Inactive for 15+ seconds |
| **sad** | (Reserved for future use) |
| **angry** | (Reserved for future use) |
| **dizzy** | (Reserved for future use) |

### Emotion Triggers

1. **Face Recognition**
   - Known face → Happy
   - Unknown face → Neutral
   - Training mode → Excited

2. **Object Detection**
   - Dog, cat, bird, toys → Excited
   - Food items → Happy2
   - Person → Neutral/Attentive

3. **Gestures**
   - Thumbs up 👍 → Happy3 + Start face training

4. **Idle Behavior**
   - 5-15 seconds idle → Occasional blink
   - 15+ seconds idle → Sleep

## 🎮 Controls

### Keyboard Controls

| Key | Action |
|-----|--------|
| `q` | Quit the application |
| `r` | Toggle face recognition mode |
| `d` | Disable face recognition and reset |
| `s` | Pause (video/camera only) |

### Gesture Controls

- **👍 Thumbs Up** - Automatically captures face and trains recognition model

## 🔧 Configuration

### Testing Without OLED Display

To test on a system without OLED hardware:

Edit `core/main.py` line 85:
```python
# Change use_display=True to use_display=False
emotion_engine = create_emotion_engine(use_display=False)
```

### Customizing Emotions

1. Add new emotion frames to `engines/EmotionSystem/emotions/your_emotion/`
2. Frames should be PNG files (128x64 pixels recommended)
3. Name files sequentially: `frame0.png`, `frame1.png`, etc.

### Adjusting Emotion Behavior

Edit `engines/EmotionSystem/emotion_engine.py` to customize:

```python
# Idle thresholds
self.idle_threshold = 5.0      # seconds before idle behavior
self.sleep_threshold = 15.0    # seconds before sleep

# Blink frequency
self.blink_interval = 3.0      # seconds between blinks

# Emotion priorities
EMOTION_PRIORITY = {
    'sleep': 1,
    'neutral': 2,
    'happy': 4,
    'excited': 5,
    # ... customize priorities
}

# Object triggers
EXCITING_OBJECTS = ['dog', 'cat', 'bird', 'teddy bear', 'frisbee']
FOOD_OBJECTS = ['apple', 'banana', 'sandwich', 'pizza']
```

## 📊 System Architecture

```
┌─────────────────────────────────────────┐
│           AI Pet Main Loop              │
│         (core/main.py)                  │
└────┬──────────────────────────┬─────────┘
     │                          │
     ▼                          ▼
┌─────────────┐          ┌──────────────┐
│ YOLO Object │          │   Facial     │
│  Detection  │          │ Recognition  │
└─────────────┘          └──────────────┘
     │                          │
     └──────────┬───────────────┘
                ▼
        ┌──────────────┐
        │   Emotion    │
        │   Engine     │
        └──────┬───────┘
               │
               ▼
        ┌──────────────┐
        │ OLED Display │
        │  (128x64)    │
        └──────────────┘
```

## 🐛 Troubleshooting

### OLED Display Not Working

1. **Check I2C is enabled:**
   ```bash
   sudo raspi-config
   # Interface Options → I2C → Enable
   ```

2. **Verify I2C address:**
   ```bash
   sudo i2cdetect -y 1
   ```

3. **Check wiring** - Ensure correct pin connections

4. **Test display independently:**
   ```bash
   source venv/bin/activate
   python3 engines/EmotionSystem/main.py
   ```

### Camera Not Detected

```bash
# List video devices
v4l2-ctl --list-devices

# Test camera
python3 -c "import cv2; print(cv2.VideoCapture(0).read())"
```

### Permission Errors

```bash
# Add user to i2c group
sudo usermod -a -G i2c $USER

# Add user to video group (for camera)
sudo usermod -a -G video $USER

# Reboot for changes to take effect
sudo reboot
```

### Import Errors

```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## 🔄 Auto-Start on Boot (Optional)

To run AI Pet automatically on boot:

1. Create systemd service:

```bash
sudo nano /etc/systemd/system/ai-pet.service
```

2. Add the following:

```ini
[Unit]
Description=AI Pet System
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/retina
ExecStart=/home/pi/retina/run_ai_pet.sh
Restart=always

[Install]
WantedBy=multi-user.target
```

3. Enable and start:

```bash
sudo systemctl enable ai-pet.service
sudo systemctl start ai-pet.service
```

## 📝 Notes

- **Performance**: Raspberry Pi 5 recommended for smooth operation
- **Power**: Ensure adequate power supply (3A minimum for Pi 5)
- **Cooling**: Consider adding a heatsink or fan for continuous operation
- **Storage**: Trained face models are saved in `engines/FacialRecognition/trainer/`

## 🎉 Next Steps

1. **Train Face Recognition**
   - Show thumbs up gesture to camera
   - Let system capture 15 frames
   - Wait for automatic training
   - AI Pet will recognize you!

2. **Customize Emotions**
   - Create your own emotion animations
   - Add them to emotions folder
   - Update emotion triggers in engine

3. **Extend Functionality**
   - Add voice commands
   - Integrate with smart home
   - Create custom reactions

## 📚 Additional Resources

- [YOLO Documentation](https://docs.ultralytics.com/)
- [OpenCV Documentation](https://docs.opencv.org/)
- [Adafruit SSD1306 Guide](https://learn.adafruit.com/monochrome-oled-breakouts)
- [Raspberry Pi Documentation](https://www.raspberrypi.com/documentation/)

---

**Happy Building! 🤖🎉**

For issues or questions, please open an issue on GitHub.

