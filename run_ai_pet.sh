#!/bin/bash
# AI Pet Run Script
# Activates virtual environment and runs the AI Pet system

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found!"
    echo "Please run setup_raspberry_pi.sh first"
    exit 1
fi

# Default parameters
MODEL="yolo11n.pt"
SOURCE="0"  # Default to camera 0
THRESH="0.5"
RESOLUTION=""

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -m|--model)
            MODEL="$2"
            shift 2
            ;;
        -s|--source)
            SOURCE="$2"
            shift 2
            ;;
        -t|--thresh)
            THRESH="$2"
            shift 2
            ;;
        -r|--resolution)
            RESOLUTION="--resolution $2"
            shift 2
            ;;
        -h|--help)
            echo "AI Pet Run Script"
            echo ""
            echo "Usage: ./run_ai_pet.sh [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  -m, --model MODEL        YOLO model path (default: yolo11n.pt)"
            echo "  -s, --source SOURCE      Video source (default: 0 for camera)"
            echo "  -t, --thresh THRESHOLD   Confidence threshold (default: 0.5)"
            echo "  -r, --resolution WxH     Resolution (e.g., 640x480)"
            echo "  -h, --help               Show this help message"
            echo ""
            echo "Examples:"
            echo "  ./run_ai_pet.sh                          # Use defaults"
            echo "  ./run_ai_pet.sh -s 0 -r 640x480         # Camera with specific resolution"
            echo "  ./run_ai_pet.sh -s video.mp4            # Process a video file"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use -h or --help for usage information"
            exit 1
            ;;
    esac
done

echo "============================================"
echo "   🤖 Starting AI Pet System"
echo "============================================"
echo ""
echo "Configuration:"
echo "  Model: $MODEL"
echo "  Source: $SOURCE"
echo "  Threshold: $THRESH"
if [ -n "$RESOLUTION" ]; then
    echo "  Resolution: ${RESOLUTION#--resolution }"
fi
echo ""
echo "Controls:"
echo "  👍 Thumbs Up - Start face capture & training"
echo "  r - Toggle face recognition"
echo "  d - Disable face recognition"
echo "  q - Quit"
echo ""
echo "Starting in 3 seconds..."
sleep 3

# Run the AI Pet
python3 core/main.py --model "$MODEL" --source "$SOURCE" --thresh "$THRESH" $RESOLUTION

echo ""
echo "AI Pet system stopped."

