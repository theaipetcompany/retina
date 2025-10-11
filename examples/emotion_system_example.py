#!/usr/bin/env python3
"""
Emotion System Example - Lite Mode

This demonstrates how to build an AI Pet emotion system using the
optimized lite mode data stream (no bbox, no fps, minimal bandwidth).

Usage:
    python examples/emotion_system_example.py
"""

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import websockets
except ImportError:
    print("Error: websockets library not installed")
    print("Install with: pip install websockets")
    sys.exit(1)


class EmotionSystem:
    """
    Example AI Pet Emotion System.
    
    Consumes lite mode vision data and makes emotion decisions.
    Optimized for low latency and minimal bandwidth.
    """
    
    def __init__(self):
        self.current_emotion = "neutral"
        self.frame_count = 0
    
    async def start(self):
        """Start the emotion system."""
        # Connect in LITE MODE (default - no bbox, no fps, minimal data)
        url = "ws://localhost:8000/vision-stream/ws?camera_id=0"
        
        print("🤖 AI Pet Emotion System")
        print("=" * 50)
        print("Mode: LITE (Optimized for production)")
        print("Data: timestamp, frame_number, objects, faces, counts")
        print("=" * 50)
        print(f"\n🔌 Connecting to: {url}\n")
        
        try:
            async with websockets.connect(url) as websocket:
                print("✅ Connected to vision stream!")
                print("👁️ AI Pet is now seeing the world...\n")
                
                async for message in websocket:
                    data = json.loads(message)
                    
                    if "status" in data:
                        print(f"📊 {data['message']}\n")
                    
                    elif "frame_number" in data:
                        await self.process_vision_frame(data)
                    
                    elif "error_type" in data:
                        print(f"❌ Error: {data['error_message']}")
                        break
        
        except KeyboardInterrupt:
            print("\n\n🛑 Stopping emotion system...")
        except Exception as e:
            print(f"❌ Connection error: {e}")
    
    async def process_vision_frame(self, data: dict):
        """
        Process vision frame and decide emotion.
        
        This is where your emotion logic goes!
        """
        self.frame_count += 1
        
        # Extract lightweight data (no bbox needed for emotion decisions)
        detected_objects = data['detected_objects']
        recognized_faces = data['recognized_faces']
        timestamp = data['timestamp']
        
        # Make emotion decision
        new_emotion = self.decide_emotion(detected_objects, recognized_faces)
        
        # Update emotion if changed
        if new_emotion != self.current_emotion:
            self.current_emotion = new_emotion
            print(f"😊 [{timestamp}] Emotion: {new_emotion.upper()}")
            
            # This is where you would update OLED display
            await self.display_emotion_on_oled(new_emotion)
        
        # Log every 30 frames to show we're receiving data
        if self.frame_count % 30 == 0:
            print(f"   📹 Frame {data['frame_number']}: "
                  f"{data['object_count']} objects, "
                  f"{data['face_count']} faces")
    
    def decide_emotion(self, objects: list, faces: list) -> str:
        """
        AI Pet emotion decision logic.
        
        Based only on object/face classes and confidence (no bbox needed).
        This is the core emotion intelligence of your AI Pet!
        
        Args:
            objects: List with class_name, class_idx, confidence
            faces: List with name, person_id, confidence
            
        Returns:
            Emotion string
        """
        # Priority 1: Recognize owner/known person
        for face in faces:
            if face['name'] != 'Unknown':
                return f"happy_sees_{face['name'].lower()}"
        
        # Priority 2: Detect interesting animals
        for obj in objects:
            class_name = obj['class_name']
            
            if class_name in ['dog', 'cat']:
                return f"excited_sees_{class_name}"
            elif class_name == 'bird':
                return "curious_sees_bird"
            elif class_name in ['ball', 'frisbee', 'sports ball']:
                return "playful_wants_to_play"
            elif class_name in ['bowl', 'cup']:
                return "interested_sees_food"
        
        # Priority 3: Detect people (unknown)
        for obj in objects:
            if obj['class_name'] == 'person':
                # Check confidence for interaction level
                if obj['confidence'] > 0.8:
                    return "interested_sees_person"
                else:
                    return "curious_something_there"
        
        # Priority 4: Nothing detected
        if not objects and not faces:
            return "lonely_no_activity"
        
        # Default
        return "neutral"
    
    async def display_emotion_on_oled(self, emotion: str):
        """
        Display emotion on OLED screen.
        
        This is where you integrate with your EmotionSystem.
        """
        # Example: Load and display emotion animation
        print(f"   🎨 OLED Display: {emotion}")
        
        # TODO: Integrate with your OLED system
        # from engines.EmotionSystem import emotion_loader
        # emotions = emotion_loader.load_emotions()
        # 
        # # Map emotion to animation
        # if 'happy' in emotion:
        #     emotions['happy'].play()
        # elif 'excited' in emotion:
        #     emotions['excited'].play()
        # elif 'curious' in emotion:
        #     emotions['happy2'].play()  # or custom curious animation
        # elif 'lonely' in emotion:
        #     emotions['sad'].play()
        # elif 'playful' in emotion:
        #     emotions['happy3'].play()
        # else:
        #     emotions['neutral'].play()
        
        # Simulate OLED display time
        await asyncio.sleep(0.01)


if __name__ == "__main__":
    """Run the emotion system example."""
    
    emotion_system = EmotionSystem()
    
    try:
        asyncio.run(emotion_system.start())
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
