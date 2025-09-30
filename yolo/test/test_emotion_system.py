#!/usr/bin/env python3
"""
Test script for the updated EmotionSystem with SmolLM integration.
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from emotion_system import EmotionSystem, Mode, Emotion

def test_emotion_system():
    """Test the EmotionSystem functionality."""
    print("Testing EmotionSystem with SmolLM integration...")
    
    # Test initialization
    print("\n1. Testing initialization...")
    emotion_system = EmotionSystem(enable_smollm=True)
    print(f"Initial mode: {emotion_system.current_mode}")
    print(f"Initial emotion: {emotion_system.current_emotion}")
    print(f"SmolLM enabled: {emotion_system.enable_smollm}")
    
    # Test mode switching
    print("\n2. Testing mode switching...")
    emotion_system.toggle_mode()
    print(f"After toggle: {emotion_system.current_mode}")
    
    # Test emotion analysis with sample detections
    print("\n3. Testing emotion analysis...")
    
    # Test Focus mode with distracting objects
    emotion_system.set_mode(Mode.FOCUS)
    sample_detections = [
        {'class_name': 'cell phone', 'confidence': 0.85},
        {'class_name': 'person', 'confidence': 0.92}
    ]
    
    emotion, explanation = emotion_system.analyze_detections(sample_detections)
    print(f"Focus mode with phone detected:")
    print(f"  Emotion: {emotion}")
    print(f"  Explanation: {explanation}")
    
    # Test Chill mode with positive objects
    emotion_system.set_mode(Mode.CHILL)
    sample_detections = [
        {'class_name': 'dog', 'confidence': 0.88},
        {'class_name': 'cup', 'confidence': 0.76}
    ]
    
    emotion, explanation = emotion_system.analyze_detections(sample_detections)
    print(f"\nChill mode with positive objects:")
    print(f"  Emotion: {emotion}")
    print(f"  Explanation: {explanation}")
    
    # Test state retrieval
    print("\n4. Testing state retrieval...")
    state = emotion_system.get_current_state()
    print(f"Current state: {state}")
    
    # Test colors
    print("\n5. Testing color functions...")
    emotion_color = emotion_system.get_emotion_color()
    mode_color = emotion_system.get_mode_color()
    print(f"Emotion color (BGR): {emotion_color}")
    print(f"Mode color (BGR): {mode_color}")
    
    print("\n✅ EmotionSystem test completed successfully!")

if __name__ == "__main__":
    test_emotion_system()
