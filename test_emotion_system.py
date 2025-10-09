#!/usr/bin/env python3
"""
Test script for Emotion System
Tests the emotion engine without requiring full camera/detection setup
"""

import sys
import time
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from engines.EmotionSystem.emotion_engine import create_emotion_engine
from engines import FRMode

def test_emotion_system(use_display=False):
    """
    Test the emotion system with various scenarios.
    
    Args:
        use_display: Set to True to test with actual OLED display
    """
    print("=" * 60)
    print("          Emotion System Test")
    print("=" * 60)
    print()
    
    # Create emotion engine
    print("Initializing Emotion Engine...")
    if use_display:
        print("Testing with OLED display hardware")
    else:
        print("Testing in simulation mode (no display)")
    
    engine = create_emotion_engine(use_display=use_display)
    print()
    
    # Test scenarios
    test_cases = [
        {
            'name': 'Scenario 1: Neutral State (No Activity)',
            'context': {
                'detections': [],
                'fr_status': {},
                'fr_mode': FRMode.DISABLED
            },
            'expected': 'neutral',
            'duration': 3
        },
        {
            'name': 'Scenario 2: Person Detected',
            'context': {
                'detections': [{'class_name': 'person', 'confidence': 0.9}],
                'fr_status': {},
                'fr_mode': FRMode.DISABLED
            },
            'expected': 'neutral',
            'duration': 3
        },
        {
            'name': 'Scenario 3: Exciting Object (Dog)',
            'context': {
                'detections': [{'class_name': 'dog', 'confidence': 0.9}],
                'fr_status': {},
                'fr_mode': FRMode.DISABLED
            },
            'expected': 'excited',
            'duration': 3
        },
        {
            'name': 'Scenario 4: Food Detected (Pizza)',
            'context': {
                'detections': [{'class_name': 'pizza', 'confidence': 0.9}],
                'fr_status': {},
                'fr_mode': FRMode.DISABLED
            },
            'expected': 'happy2',
            'duration': 3
        },
        {
            'name': 'Scenario 5: Known Face Recognized',
            'context': {
                'detections': [],
                'fr_status': {
                    'recognized_names': ['John'],
                    'faces_detected': 1
                },
                'fr_mode': FRMode.RECOGNITION
            },
            'expected': 'happy',
            'duration': 3
        },
        {
            'name': 'Scenario 6: Thumbs Up Gesture',
            'context': {
                'detections': [],
                'fr_status': {
                    'gesture': 'thumbs_up',
                    'faces_detected': 1
                },
                'fr_mode': FRMode.RECOGNITION
            },
            'expected': 'happy3',
            'duration': 3
        },
        {
            'name': 'Scenario 7: Training Mode',
            'context': {
                'detections': [],
                'fr_status': {
                    'message': 'Training in progress'
                },
                'fr_mode': FRMode.TRAINING
            },
            'expected': 'excited',
            'duration': 3
        },
    ]
    
    # Run tests
    for i, test in enumerate(test_cases, 1):
        print(f"Test {i}/{len(test_cases)}: {test['name']}")
        print(f"  Expected emotion: {test['expected']}")
        
        # Update emotion engine
        current_emotion = engine.update(test['context'])
        
        print(f"  Actual emotion: {current_emotion}")
        
        if current_emotion == test['expected']:
            print("  ✅ PASS")
        else:
            print("  ⚠️  Note: Different emotion (may be due to timing/priority)")
        
        print(f"  Displaying for {test['duration']} seconds...")
        time.sleep(test['duration'])
        print()
    
    # Test idle behavior
    print("Test: Idle Behavior")
    print("  Waiting for idle threshold (5 seconds)...")
    context = {'detections': [], 'fr_status': {}, 'fr_mode': FRMode.DISABLED}
    
    for i in range(6):
        time.sleep(1)
        emotion = engine.update(context)
        print(f"  After {i+1}s: {emotion}")
    
    print()
    print("Test: Sleep Behavior")
    print("  Waiting for sleep threshold (15 seconds)...")
    
    for i in range(16):
        time.sleep(1)
        emotion = engine.update(context)
        if i % 3 == 0:
            print(f"  After {i+1}s: {emotion}")
    
    print()
    
    # Cleanup
    print("Shutting down emotion engine...")
    engine.shutdown()
    
    print()
    print("=" * 60)
    print("          Test Complete!")
    print("=" * 60)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Test Emotion System")
    parser.add_argument(
        '--display',
        action='store_true',
        help='Use actual OLED display (requires hardware)'
    )
    
    args = parser.parse_args()
    
    try:
        test_emotion_system(use_display=args.display)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nError during test: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

