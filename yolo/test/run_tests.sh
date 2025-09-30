#!/bin/bash
echo "Running YOLO Demo Test Suite..."
echo

# Activate virtual environment
source ../venv/bin/activate

# Run tests with verbose output
pytest -v test_emotion_system.py

# Run tests with coverage report
echo
echo "Generating coverage report..."
pytest --cov=../src/emotion_system test_emotion_system.py

echo
echo "Test execution complete."
