"""
Emotion Engine for AI Pet

This engine determines which emotion to display based on:
- Objects detected (YOLO)
- Faces recognized or unknown
- Gestures detected
- Idle behavior
"""

import time
import threading
from typing import Dict, Any, List, Optional
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from engines.EmotionSystem.emotion_loader import EmotionLoader
from engines.EmotionSystem.oled_display import OLEDDisplay
from engines import FRMode

# Try to import LLM decider (optional)
try:
    from engines.EmotionSystem.llm_emotion_decider import create_llm_emotion_decider
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False
    print("[INFO] LLM emotion decider not available (missing dependencies or API key)")


class EmotionEngine:
    """
    Emotion Engine that decides and displays emotions based on AI Pet's perception.
    """
    
    # Emotion priority levels (higher = more priority)
    EMOTION_PRIORITY = {
        'sleep': 1,
        'neutral': 2,
        'blink': 3,
        'blink2': 3,
        'happy': 4,
        'happy2': 4,
        'happy3': 4,
        'excited': 5,
        'sad': 4,
        'angry': 4,
        'dizzy': 5
    }
    
    # Objects that trigger specific emotions
    EXCITING_OBJECTS = ['dog', 'cat', 'bird', 'teddy bear', 'frisbee', 'sports ball', 'kite']
    FOOD_OBJECTS = ['apple', 'banana', 'sandwich', 'orange', 'pizza', 'cake', 'donut']
    
    def __init__(self, emotions_dir: Optional[str] = None, use_display: bool = True, 
                 use_llm: bool = False, llm_api_key: Optional[str] = None, llm_model: str = "gpt-4o-mini"):
        """
        Initialize the Emotion Engine.
        
        Args:
            emotions_dir: Path to emotions directory (default: engines/EmotionSystem/emotions)
            use_display: Whether to use OLED display (False for testing without hardware)
            use_llm: Whether to use LLM for emotion decisions (requires OpenAI API key)
            llm_api_key: OpenAI API key (if None, reads from OPENAI_API_KEY env var)
            llm_model: OpenAI model to use (default: gpt-4o-mini)
        """
        if emotions_dir is None:
            emotions_dir = str(Path(__file__).parent / "emotions")
        
        self.emotion_loader = EmotionLoader(emotions_dir)
        self.use_display = use_display
        self.display = None
        
        if use_display:
            try:
                self.display = OLEDDisplay()
                print("[INFO] OLED Display initialized")
            except Exception as e:
                print(f"[WARNING] Could not initialize OLED display: {e}")
                print("[INFO] Running in simulation mode without display")
                self.use_display = False
        
        # Initialize LLM emotion decider if requested
        self.use_llm = use_llm and LLM_AVAILABLE
        self.llm_decider = None
        
        if use_llm:
            if not LLM_AVAILABLE:
                print("[WARNING] LLM requested but not available. Using rule-based emotions.")
                self.use_llm = False
            else:
                try:
                    self.llm_decider = create_llm_emotion_decider(api_key=llm_api_key, model=llm_model)
                    print(f"[INFO] 🤖 LLM Emotion Decider enabled (model: {llm_model})")
                except Exception as e:
                    print(f"[ERROR] Failed to initialize LLM decider: {e}")
                    print("[INFO] Falling back to rule-based emotions")
                    self.use_llm = False
        
        # State tracking
        self.current_emotion = 'neutral'
        self.last_emotion_change = time.time()
        self.last_activity = time.time()
        self.idle_threshold = 5.0  # seconds before showing idle behavior
        self.sleep_threshold = 15.0  # seconds before sleeping
        
        # Threading for non-blocking emotion display
        self.emotion_thread: Optional[threading.Thread] = None
        self.stop_emotion = threading.Event()
        self.emotion_lock = threading.Lock()
        
        # Blink behavior
        self.last_blink = time.time()
        self.blink_interval = 3.0  # seconds between blinks
        
        print(f"[INFO] Emotion Engine initialized with {len(self.emotion_loader.emotions)} emotions")
    
    def decide_emotion(self, context: Dict[str, Any]) -> str:
        """
        Decide which emotion to display based on current context.
        
        Args:
            context: Dictionary containing:
                - detections: List of detected objects
                - fr_status: Face recognition status dict
                - fr_mode: Current FR mode
        
        Returns:
            emotion_name: Name of emotion to display
        """
        current_time = time.time()
        
        # Extract context
        detections = context.get('detections', [])
        fr_status = context.get('fr_status', {})
        fr_mode = context.get('fr_mode', FRMode.DISABLED)
        
        # Check for activity
        has_activity = len(detections) > 0 or fr_status.get('faces_detected', 0) > 0
        
        if has_activity:
            self.last_activity = current_time
        
        # Add time_idle to context for LLM
        time_idle = current_time - self.last_activity
        context['time_idle'] = time_idle
        
        # Use LLM for emotion decision if enabled
        if self.use_llm and self.llm_decider:
            try:
                result = self.llm_decider.decide_emotion(context)
                return result['emotion']
            except Exception as e:
                print(f"[ERROR] LLM decision failed, using rule-based: {e}")
                # Fall through to rule-based logic
        
        # Rule-based emotion logic (fallback or default)
        
        # Priority 1: Gesture reactions (highest priority)
        if fr_status.get('gesture') == 'thumbs_up':
            return 'happy3'  # Very happy for thumbs up
        
        # Priority 2: Face recognition reactions
        if fr_mode == FRMode.RECOGNITION:
            recognized_names = fr_status.get('recognized_names', [])
            unknown_count = fr_status.get('unknown_faces', 0)
            
            if recognized_names:
                # Happy to see known faces
                return 'happy'
            elif unknown_count > 0:
                # Curious/neutral for unknown faces
                return 'neutral'
        
        # Priority 3: Training/Capture mode reactions
        if fr_mode == FRMode.TRAINING:
            return 'excited'  # Excited during training
        elif fr_mode == FRMode.CAPTURE:
            return 'happy2'  # Happy during capture
        
        # Priority 4: Object detection reactions
        if detections:
            detected_objects = [d['class_name'] for d in detections]
            
            # Check for exciting objects
            if any(obj in self.EXCITING_OBJECTS for obj in detected_objects):
                return 'excited'
            
            # Check for food objects
            if any(obj in self.FOOD_OBJECTS for obj in detected_objects):
                return 'happy2'
            
            # Check for person
            if 'person' in detected_objects:
                return 'neutral'  # Attentive when person detected
        
        # Priority 5: Idle behavior
        time_idle = current_time - self.last_activity
        
        if time_idle > self.sleep_threshold:
            return 'sleep'
        elif time_idle > self.idle_threshold:
            # Occasional blink when idle
            if current_time - self.last_blink > self.blink_interval:
                self.last_blink = current_time
                return 'blink'
        
        # Priority 6: Regular blinking
        if current_time - self.last_blink > self.blink_interval:
            self.last_blink = current_time
            return 'blink2'
        
        # Default: neutral
        return 'neutral'
    
    def display_emotion(self, emotion_name: str, duration: Optional[float] = None):
        """
        Display an emotion on the OLED screen (non-blocking).
        
        Args:
            emotion_name: Name of the emotion to display
            duration: How long to display (None = one loop)
        """
        if not self.emotion_loader.has_emotion(emotion_name):
            print(f"[WARNING] Emotion '{emotion_name}' not found")
            return
        
        # Stop current emotion display if running
        if self.emotion_thread and self.emotion_thread.is_alive():
            self.stop_emotion.set()
            self.emotion_thread.join(timeout=0.5)
        
        # Start new emotion display thread
        self.stop_emotion.clear()
        self.emotion_thread = threading.Thread(
            target=self._display_emotion_thread,
            args=(emotion_name, duration),
            daemon=True
        )
        self.emotion_thread.start()
        
        with self.emotion_lock:
            self.current_emotion = emotion_name
            self.last_emotion_change = time.time()
    
    def _display_emotion_thread(self, emotion_name: str, duration: Optional[float] = None):
        """Thread function to display emotion animation."""
        frames = self.emotion_loader.get_emotion(emotion_name)
        
        if not frames:
            return
        
        # Determine FPS based on number of frames
        fps = 30 if len(frames) > 50 else 20
        frame_delay = 1.0 / fps
        
        start_time = time.time()
        
        if self.use_display and self.display:
            # Display on actual OLED - loop continuously until stopped
            while not self.stop_emotion.is_set():
                for frame in frames:
                    if self.stop_emotion.is_set():
                        break
                    
                    self.display.display_image(frame)
                    time.sleep(frame_delay)
                
                # Check if we should stop (duration-based only)
                # If no duration specified, keep looping until stop_emotion is set
                if duration and (time.time() - start_time) >= duration:
                    break
        else:
            # Simulation mode (no display) - loop continuously until stopped
            while not self.stop_emotion.is_set():
                total_duration = len(frames) * frame_delay
                time.sleep(total_duration)
                
                # Check if we should stop (duration-based only)
                if duration and (time.time() - start_time) >= duration:
                    break
    
    def update(self, context: Dict[str, Any]) -> str:
        """
        Update and display emotion based on current context.
        
        Args:
            context: Current perception context
            
        Returns:
            current_emotion: Name of current emotion
        """
        # Decide emotion
        new_emotion = self.decide_emotion(context)
        
        # Change emotion if different and not currently animating
        if new_emotion != self.current_emotion:
            # Check priority - only change if new emotion has higher or equal priority
            current_priority = self.EMOTION_PRIORITY.get(self.current_emotion, 0)
            new_priority = self.EMOTION_PRIORITY.get(new_emotion, 0)
            
            if new_priority >= current_priority:
                self.display_emotion(new_emotion)
        
        return self.current_emotion
    
    def get_current_emotion(self) -> str:
        """Get the current emotion being displayed."""
        with self.emotion_lock:
            return self.current_emotion
    
    def shutdown(self):
        """Clean shutdown of emotion engine."""
        if self.emotion_thread and self.emotion_thread.is_alive():
            self.stop_emotion.set()
            self.emotion_thread.join(timeout=1.0)
        
        if self.use_display and self.display:
            self.display.clear()
        
        print("[INFO] Emotion Engine shutdown complete")


def create_emotion_engine(use_display: bool = True, use_llm: bool = False, 
                          llm_api_key: Optional[str] = None, llm_model: str = "gpt-4o-mini") -> EmotionEngine:
    """
    Factory function to create an Emotion Engine.
    
    Args:
        use_display: Whether to use actual OLED display
        use_llm: Whether to use LLM for emotion decisions
        llm_api_key: OpenAI API key (optional, reads from env)
        llm_model: OpenAI model to use (default: gpt-4o-mini)
        
    Returns:
        Initialized EmotionEngine instance
    """
    return EmotionEngine(use_display=use_display, use_llm=use_llm, 
                        llm_api_key=llm_api_key, llm_model=llm_model)


if __name__ == "__main__":
    # Test the emotion engine
    engine = create_emotion_engine(use_display=False)
    
    # Test different contexts
    print("\nTest 1: Neutral state")
    context = {'detections': [], 'fr_status': {}, 'fr_mode': FRMode.DISABLED}
    emotion = engine.update(context)
    print(f"Emotion: {emotion}")
    
    print("\nTest 2: Person detected")
    context = {'detections': [{'class_name': 'person'}], 'fr_status': {}, 'fr_mode': FRMode.DISABLED}
    emotion = engine.update(context)
    print(f"Emotion: {emotion}")
    
    print("\nTest 3: Dog detected (exciting!)")
    context = {'detections': [{'class_name': 'dog'}], 'fr_status': {}, 'fr_mode': FRMode.DISABLED}
    emotion = engine.update(context)
    print(f"Emotion: {emotion}")
    
    print("\nTest 4: Known face recognized")
    context = {'detections': [], 'fr_status': {'recognized_names': ['John']}, 'fr_mode': FRMode.RECOGNITION}
    emotion = engine.update(context)
    print(f"Emotion: {emotion}")
    
    print("\nTest 5: Thumbs up gesture")
    context = {'detections': [], 'fr_status': {'gesture': 'thumbs_up'}, 'fr_mode': FRMode.RECOGNITION}
    emotion = engine.update(context)
    print(f"Emotion: {emotion}")
    
    time.sleep(2)
    engine.shutdown()

