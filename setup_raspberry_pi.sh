#!/bin/bash
# AI Pet Setup Script for Raspberry Pi 5
# This script sets up the complete AI Pet system with OLED display

set -e  # Exit on error

echo "============================================"
echo "   AI Pet Setup for Raspberry Pi 5"
echo "============================================"
echo ""

# Check if running on Raspberry Pi
if [ ! -f /proc/device-tree/model ]; then
    echo "Warning: This doesn't appear to be a Raspberry Pi"
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "Step 1: Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

echo ""
echo "Step 2: Installing system dependencies..."
# Install Python 3 and pip
sudo apt-get install -y python3 python3-pip python3-venv

# Install OpenCV dependencies
sudo apt-get install -y \
    libopencv-dev \
    python3-opencv \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    libxvidcore-dev \
    libx264-dev

# Install I2C tools for OLED display
sudo apt-get install -y i2c-tools python3-smbus

echo ""
echo "Step 3: Enabling I2C interface for OLED display..."
# Enable I2C
if ! grep -q "^dtparam=i2c_arm=on" /boot/firmware/config.txt; then
    echo "dtparam=i2c_arm=on" | sudo tee -a /boot/firmware/config.txt
    echo "I2C enabled in config.txt"
else
    echo "I2C already enabled"
fi

# Load I2C module
if ! lsmod | grep -q "i2c_dev"; then
    sudo modprobe i2c-dev
    echo "i2c-dev" | sudo tee -a /etc/modules
    echo "I2C module loaded"
fi

echo ""
echo "Step 4: Setting up Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
else
    echo "Virtual environment already exists"
fi

# Activate virtual environment
source venv/bin/activate

echo ""
echo "Step 5: Upgrading pip..."
pip install --upgrade pip

echo ""
echo "Step 6: Installing Python dependencies..."
pip install -r requirements.txt

echo ""
echo "Step 7: Verifying I2C connection..."
echo "Scanning for I2C devices..."
sudo i2cdetect -y 1 || echo "Warning: No I2C devices found. Please check OLED connection."

echo ""
echo "Step 8: Testing OLED display..."
read -p "Would you like to test the OLED display? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Running OLED test..."
    python3 engines/EmotionSystem/main.py &
    OLED_PID=$!
    sleep 5
    kill $OLED_PID 2>/dev/null || true
    echo "OLED test complete"
fi

echo ""
echo "============================================"
echo "   Setup Complete!"
echo "============================================"
echo ""
echo "Next steps:"
echo "1. Connect your camera to the Raspberry Pi"
echo "2. Connect the OLED display to I2C (SDA to GPIO2, SCL to GPIO3)"
echo "3. Activate virtual environment: source venv/bin/activate"
echo "4. Run the AI Pet: python3 core/main.py"
echo ""
echo "OLED Display Pinout:"
echo "  - VCC -> 3.3V (Pin 1)"
echo "  - GND -> Ground (Pin 6)"
echo "  - SDA -> GPIO2 (Pin 3)"
echo "  - SCL -> GPIO3 (Pin 5)"
echo ""
echo "Note: You may need to reboot for I2C changes to take effect"
read -p "Reboot now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    sudo reboot
fi

