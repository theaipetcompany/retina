# YOLO Demo - Smart Object Detection with Emotion System

This repository contains an intelligent YOLO (You Only Look Once) object detection system with emotion-based responses. The demo uses the Ultralytics YOLO implementation, NCNN for optimized inference, and integrates with LLaMA.cpp for enhanced AI responses.

## Project Overview

This project serves as a simulation for an AI Pet's eyes that will be integrated into a Raspberry Pi 5 environment soon. The object detection capabilities demonstrated here will form the foundation for the AI Pet's vision system, allowing it to recognize and interact with objects in its environment.

### New Features: Smart Emotion System

The system now includes an intelligent emotion detection system with two modes:

- **Focus Mode**: Designed for deep work scenarios. Detects distractions (like cell phones, laptops) and responds with "ANGRY" emotion
- **Chill Mode**: Relaxed mode that responds positively to pleasant objects and maintains a calm demeanor

The system integrates with LLaMA.cpp server for enhanced, contextual responses that explain why certain emotions are triggered.

## Requirements

- Python 3.8 or higher
- Webcam
- CUDA-compatible GPU (optional, for faster inference)
- LLaMA.cpp server running on port 8080 (optional, for enhanced AI responses)

## Setup Instructions

### Windows

1. **Create a virtual environment**
   ```cmd
   python -m venv venv
   ```

2. **Activate the virtual environment**
   ```cmd
   venv\Scripts\activate
   ```

3. **Install required libraries**
   ```cmd
   python -m pip install -r requirements.txt
   ```
   
   Note: If you encounter any issues with pip, try:
   ```cmd
   python -m pip install ultralytics ncnn
   ```

4. **Download and run YOLO detection**
   ```cmd
   yolo detect predict model=yolo11n.pt
   ```

5. **Export the YOLO model to NCNN format**
   ```cmd
   yolo export model=yolo11n.pt format=ncnn
   ```

6. **Run the webcam detection demo**
   ```cmd
   python .\src\main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720
   ```

### macOS

1. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   ```

2. **Activate the virtual environment**
   ```bash
   source venv/bin/activate
   ```

3. **Install required libraries**
   ```bash
   pip install -r requirements.txt
   ```
   
   Note: If you encounter any issues with pip, try:
   ```bash
   pip install ultralytics ncnn
   ```

4. **Download and run YOLO detection**
   ```bash
   yolo detect predict model=yolo11n.pt
   ```

5. **Export the YOLO model to NCNN format**
   ```bash
   yolo export model=yolo11n.pt format=ncnn
   ```

6. **Run the webcam detection demo**
   ```bash
   python src/main.py --model=yolo11n_ncnn_model --source=usb0 --resolution=1280x720
   ```

## Usage Options

The `main.py` script supports the following command-line arguments:

- `--model`: Path to the YOLO model file (required)
- `--source`: Input source, can be:
  - `usb0`, `usb1`, etc. for webcams
  - Image file path (e.g., `test.jpg`)
  - Video file path (e.g., `video.mp4`)
  - Directory path for batch processing
- `--thresh`: Detection confidence threshold (default: 0.5)
- `--resolution`: Output resolution in WxH format (e.g., `1280x720`)
- `--record`: Flag to record video output

## Controls During Detection

While the detection is running, you can use the following keyboard controls:

- `q` or `Q`: Quit the application
- `s` or `S`: Pause detection (press any key to resume)
- `p` or `P`: Save the current frame as an image file
- `m` or `M`: Toggle between Focus and Chill modes
- `f` or `F`: Set Focus mode explicitly
- `c` or `C`: Set Chill mode explicitly

## Emotion System Details

### Modes and Emotions

**Focus Mode:**
- **Purpose**: Optimized for deep work and concentration
- **Triggers ANGRY emotion when detecting**: cell phones, laptops, TVs, tablets, books, magazines
- **Maintains NORMAL emotion for**: person detection, no distractions
- **Use case**: Perfect for monitoring work environments and productivity

**Chill Mode:**
- **Purpose**: Relaxed, positive environment monitoring
- **Triggers HAPPY emotion when detecting**: people, pets (dogs, cats, birds), plants, food, beverages
- **Maintains NORMAL emotion for**: general objects
- **Use case**: Ideal for leisure spaces, social areas, or relaxation monitoring

**macOS/Linux:**
```bash
# Open Terminal
llama-server -hf ggml-org/SmolVLM-500M-Instruct-GGUF
```

**Alternative with local model file:**
```bash
# If you have a local GGUF model file
llama-server -m path/to/your-model.gguf --port 8080
```

The server will start and listen on `http://localhost:8080` by default. The YOLO emotion system will automatically detect and connect to this server when available.

### Visual Indicators

- **Mode Display**: Shows current mode (FOCUS/CHILL) in colored text
- **Emotion Display**: Shows current emotion (ANGRY/HAPPY/NORMAL) in colored text
- **Explanation Text**: Displays reason for emotion change
- **Color Coding**:
  - Focus Mode: Magenta
  - Chill Mode: Cyan
  - Angry Emotion: Red
  - Happy Emotion: Green
  - Normal Emotion: Yellow

## Troubleshooting

### General Issues
- If you encounter issues with webcam access, try different `--source` values (usb0, usb1, etc.)
- For performance issues, try reducing the `--resolution` parameter
- Make sure your webcam is properly connected and not being used by another application
- Note that while this simulation currently runs on standard desktop/laptop environments, the project will soon be adapted for Raspberry Pi 5 hardware

### LLaMA.cpp Server Issues
- **Server Connection Errors**: Verify the LLaMA.cpp server is running on `localhost:8080`
- **Model Download Issues**: Ensure you have internet connection for automatic model downloads
- **Performance Issues**: Try using a smaller model like `SmolVLM-500M-Instruct-GGUF` for faster responses
- **Port Conflicts**: If port 8080 is in use, start the server with `--port 8081` and update the emotion system accordingly
- **Permission Issues**: On Windows, run Command Prompt as administrator when starting the server

### Emotion System Issues
- **No Emotion Changes**: Check if objects are being detected properly (look at the object count display)
- **Incorrect Emotions**: Verify the detected object names match the expected triggers (see emotion system details above)
- **Mode Not Switching**: Use keyboard controls (M, F, C) to change modes during runtime

## License

This project uses the Ultralytics YOLO implementation, which is licensed under the AGPL-3.0 license.