"""
Emotion detection system for YOLO object detection.
Provides intelligent emotion responses based on detected objects and current mode.
"""

from enum import Enum
from typing import List, Dict, Tuple
import time


class Mode(Enum):
    """Available system modes."""
    FOCUS = "FOCUS"
    CHILL = "CHILL"


class Emotion(Enum):
    """Available emotions."""
    ANGRY = "ANGRY"
    HAPPY = "HAPPY"
    NORMAL = "NORMAL"


class EmotionSystem:
    """
    Intelligent emotion detection system that analyzes detected objects
    and determines appropriate emotional responses based on the current mode.
    """
    
    def __init__(self):
        self.current_mode = Mode.FOCUS
        self.current_emotion = Emotion.NORMAL
        self.last_emotion_change = time.time()
        self.emotion_cooldown = 0.1  # Very fast response for real-time performance
        
        self.distraction_objects = {
            'cell phone', 'mobile phone', 'phone', 'smartphone',
            'tv', 'television', 'remote', 'laptop', 'computer',
            'book', 'magazine', 'newspaper', 'tablet'
        }
        
        self.positive_objects = {
            'person', 'dog', 'cat', 'bird', 'plant', 'flower',
            'cup', 'coffee', 'tea', 'food', 'cake', 'pizza'
        }
        
        print("[INFO] EmotionSystem initialized with fast basic emotion logic")
    
    
    def set_mode(self, mode: Mode):
        """Set the current system mode."""
        if self.current_mode != mode:
            self.current_mode = mode
            print(f"[MODE] Mode changed to: {mode.value}")
            # Reset emotion when mode changes
            self.current_emotion = Emotion.NORMAL
    

    def toggle_mode(self):
        """Toggle between Focus and Chill modes."""
        new_mode = Mode.CHILL if self.current_mode == Mode.FOCUS else Mode.FOCUS
        self.set_mode(new_mode)
    

    def analyze_detections(self, detections: List[Dict]) -> Tuple[Emotion, str]:
        """
        Analyze detected objects and determine appropriate emotion.
        
        Args:
            detections: List of detection results from YOLO
            
        Returns:
            Tuple of (emotion, explanation)
        """
        if not detections:
            return Emotion.NORMAL, "No objects detected"
        
        # Extract detected object names
        detected_objects = [detection['class_name'].lower() for detection in detections]
        
        # Determine what emotion should be based on mode and detected objects
        if self.current_mode == Mode.FOCUS:
            new_emotion, explanation = self._analyze_focus_mode(detected_objects)
        else:  # CHILL mode
            new_emotion, explanation = self._analyze_chill_mode(detected_objects)
        
        # Check cooldown only if emotion would change
        current_time = time.time()
        if new_emotion != self.current_emotion:
            time_since_last_change = current_time - self.last_emotion_change
            if time_since_last_change < self.emotion_cooldown:
                return self.current_emotion, f"Emotion cooldown active (last change {time_since_last_change:.1f}s ago)"
            
            # Update emotion and timestamp
            self.current_emotion = new_emotion
            self.last_emotion_change = current_time
            
            # Using fast basic emotion logic only for maximum performance
        
        return self.current_emotion, explanation
    

    def _analyze_focus_mode(self, detected_objects: List[str]) -> Tuple[Emotion, str]:
        """Analyze detections for Focus mode."""
        # Check for distracting objects
        distractions = [obj for obj in detected_objects if any(dist in obj for dist in self.distraction_objects)]
        
        if distractions:
            return Emotion.ANGRY, f"Distractions detected in Focus mode: {', '.join(set(distractions))}"
        
        # Check for person (good for focus)
        if 'person' in detected_objects:
            return Emotion.NORMAL, "Person detected - maintaining focus"
        
        return Emotion.NORMAL, "Focus mode active - no distractions"
    

    def _analyze_chill_mode(self, detected_objects: List[str]) -> Tuple[Emotion, str]:
        """Analyze detections for Chill mode."""
        # Check for positive/relaxing objects
        positive_items = [obj for obj in detected_objects if any(pos in obj for pos in self.positive_objects)]
        
        if positive_items:
            return Emotion.HAPPY, f"Relaxing items detected: {', '.join(set(positive_items))}"
        
        # In chill mode, even distractions are okay
        if detected_objects:
            return Emotion.NORMAL, f"Chill mode - enjoying the presence of: {', '.join(set(detected_objects))}"
        
        return Emotion.NORMAL, "Chill mode active - all is well"
    

    def get_current_state(self) -> Dict[str, str]:
        """Get current mode and emotion state."""
        return {
            'mode': self.current_mode.value,
            'emotion': self.current_emotion.value
        }
    

    def get_emotion_color(self) -> Tuple[int, int, int]:
        """Get BGR color for current emotion."""
        emotion_colors = {
            Emotion.ANGRY: (0, 0, 255),    # Red
            Emotion.HAPPY: (0, 255, 0),    # Green
            Emotion.NORMAL: (255, 255, 0)  # Yellow
        }
        return emotion_colors.get(self.current_emotion, (255, 255, 255))
    
    
    def get_mode_color(self) -> Tuple[int, int, int]:
        """Get BGR color for current mode."""
        mode_colors = {
            Mode.FOCUS: (255, 0, 255),  # Magenta
            Mode.CHILL: (255, 255, 0)   # Cyan
        }
        return mode_colors.get(self.current_mode, (255, 255, 255))