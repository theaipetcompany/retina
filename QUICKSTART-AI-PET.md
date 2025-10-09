# AI Pet Quick Start Guide

## 🚀 What You Need to Do

### 1. Activate Virtual Environment (IMPORTANT!)
```bash
# Windows
.\venv\Scripts\activate

# Linux/Mac/Raspberry Pi
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run on Your Computer (Testing)
```bash
# Test emotion system without OLED display
python test_emotion_system.py

# Run AI Pet with camera (simulation mode - no OLED)
python core/main.py --source 0 --model yolo11n.pt
```

### 4. Run on Raspberry Pi 5 (With OLED Display)

#### First-time Setup
```bash
# Make scripts executable
chmod +x setup_raspberry_pi.sh run_ai_pet.sh

# Run setup (installs dependencies, enables I2C)
./setup_raspberry_pi.sh
```

#### Start AI Pet
```bash
# Activate venv
source venv/bin/activate

# Run AI Pet
./run_ai_pet.sh
```

## 🔌 Hardware Wiring (Raspberry Pi Only)

### OLED Display (SSD1306) - I2C Connection
```
OLED Pin    →    Raspberry Pi 5
─────────────────────────────────
VCC         →    3.3V (Pin 1)
GND         →    GND (Pin 6)
SDA         →    GPIO2 (Pin 3)
SCL         →    GPIO3 (Pin 5)
```

### Verify I2C Connection
```bash
# Check I2C is enabled
sudo i2cdetect -y 1
# Should show "3c" or "3d"
```

## 🎭 How Emotions Work

### Two Intelligence Modes

**Rule-Based (Default):** Fast, free, predictable reactions  
**LLM-Based (Optional):** Intelligent, context-aware, natural emotions using AI

🤖 **Want smarter emotions?** See [docs/LLM-EMOTIONS.md](docs/LLM-EMOTIONS.md) to enable LLM mode!

### Emotion Reactions

Your AI Pet reacts to what it sees:

| What AI Pet Sees | Emotion | Display |
|------------------|---------|---------|
| Known face | happy | 😊 |
| Thumbs up gesture | happy3 | 🥳 |
| Dog, cat, bird | excited | 🤩 |
| Pizza, food | happy2 | 😋 |
| Unknown person | neutral | 😐 |
| Nothing (idle 5s) | blink | 😑 |
| Nothing (idle 15s) | sleep | 😴 |

## 🎮 Controls

### Keyboard
- `q` - Quit
- `r` - Toggle face recognition
- `d` - Disable face recognition
- `s` - Pause (video only)

### Gestures
- 👍 **Thumbs Up** - Start face training (AI Pet shows happy3)

## 🧪 Testing Workflow

### On Your Computer (No Raspberry Pi)
1. Activate venv: `.\venv\Scripts\activate`
2. Test emotions: `python test_emotion_system.py`
3. Run with camera: `python core/main.py --source 0`
4. See emotion displayed on screen (bottom left corner)

### On Raspberry Pi 5
1. Setup hardware (connect OLED and camera)
2. Run setup: `./setup_raspberry_pi.sh`
3. Run AI Pet: `./run_ai_pet.sh`
4. See emotions on OLED display!

## 📁 Key Files

| File | Purpose |
|------|---------|
| `core/main.py` | Main AI Pet application |
| `engines/EmotionSystem/emotion_engine.py` | Emotion decision logic |
| `engines/EmotionSystem/emotions/` | Emotion animations (PNG frames) |
| `setup_raspberry_pi.sh` | Raspberry Pi setup script |
| `run_ai_pet.sh` | Quick run script |
| `test_emotion_system.py` | Test emotions without hardware |

## 🔧 Customization

### Add New Emotion
1. Create folder: `engines/EmotionSystem/emotions/your_emotion/`
2. Add frames: `frame0.png`, `frame1.png`, etc. (128x64 pixels)
3. Update triggers in `emotion_engine.py`

### Change Emotion Triggers
Edit `engines/EmotionSystem/emotion_engine.py`:
```python
# Line 46-47: Add objects that trigger emotions
EXCITING_OBJECTS = ['dog', 'cat', 'bird', 'teddy bear', 'your_object']
FOOD_OBJECTS = ['apple', 'banana', 'pizza', 'your_food']

# Line 77-78: Adjust timing
self.idle_threshold = 5.0      # Seconds before idle
self.sleep_threshold = 15.0    # Seconds before sleep
```

## ❓ Troubleshooting

### "No module named 'engines'"
- Make sure you're in project root: `cd retina`
- Activate venv: `source venv/bin/activate`

### OLED Not Working
- Check I2C enabled: `sudo raspi-config` → Interface → I2C
- Verify wiring (especially SDA/SCL pins)
- Test: `sudo i2cdetect -y 1`

### Camera Not Found
- Try different source: `--source 1` or `--source 2`
- Check permissions: `sudo usermod -a -G video $USER`

### Emotions Not Changing
- Check console output for current emotion
- Verify emotion files exist in `engines/EmotionSystem/emotions/`
- Test standalone: `python test_emotion_system.py`

## 📚 More Help

- Full documentation: [docs/AI-PET-SETUP.md](docs/AI-PET-SETUP.md)
- Architecture: [docs/engine-architecture.md](docs/engine-architecture.md)
- Issues: Open a GitHub issue

---

**Remember**: Always activate the virtual environment before running any commands!

```bash
# Windows
.\venv\Scripts\activate

# Linux/Mac/Raspberry Pi
source venv/bin/activate
```

