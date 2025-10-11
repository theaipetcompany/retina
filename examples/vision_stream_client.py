#!/usr/bin/env python3
"""
Vision Stream WebSocket Client Example

This is an example client for the AI Pet emotion microservice.
It demonstrates how to connect to the vision stream and consume vision data
for emotion decision-making.

Usage:
    python examples/vision_stream_client.py
"""

import asyncio
import json
import sys
import base64
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import websockets
except ImportError:
    print("Error: websockets library not installed")
    print("Install with: pip install websockets")
    sys.exit(1)

try:
    import cv2
    import numpy as np
except ImportError:
    print("Error: opencv-python library not installed")
    print("Install with: pip install opencv-python")
    sys.exit(1)


class VisionStreamClient:
    """
    Example WebSocket client for consuming vision stream data.
    
    This simulates an AI Pet emotion microservice that:
    1. Connects to the vision stream
    2. Receives object detection and face recognition data
    3. Makes emotion decisions based on what the pet sees
    4. Can send commands back to control the vision system
    """
    
    def __init__(self, server_url: str = "ws://localhost:8000/vision-stream/ws"):
        """
        Initialize the vision stream client.
        
        Args:
            server_url: WebSocket URL for vision stream
        """
        self.server_url = server_url
        self.frame_count = 0
        self.running = False
        self.current_emotion = "neutral"
        self.window_name = "🤖 AI Pet Vision - What the Pet Sees"
        self.fr_mode = "DISABLED"  # Track face recognition mode
        self.websocket: any = None  # Store websocket for sending commands
    
    async def connect(
        self,
        camera_id: int = 0,
        resolution_width: int = 640,
        resolution_height: int = 480,
        detection_confidence: float = 0.5,
        debug_mode: bool = True,
        include_frame: bool = True,
        target_fps: int = 15,
        enable_object_detection: bool = True,
        enable_face_recognition: bool = True
    ):
        """
        Connect to vision stream and start receiving data.
        
        Args:
            camera_id: Camera device ID
            resolution_width: Frame width
            resolution_height: Frame height
            detection_confidence: YOLO detection threshold
            debug_mode: Enable debug mode (fps, bbox, metadata)
            include_frame: Include base64 encoded frames
            target_fps: Target FPS for stream
            enable_object_detection: Enable YOLO detection
            enable_face_recognition: Enable face recognition
        """
        # Build URL with query parameters
        url = (
            f"{self.server_url}?"
            f"camera_id={camera_id}&"
            f"resolution_width={resolution_width}&"
            f"resolution_height={resolution_height}&"
            f"detection_confidence={detection_confidence}&"
            f"debug_mode={str(debug_mode).lower()}&"
            f"include_frame={str(include_frame).lower()}&"
            f"target_fps={target_fps}&"
            f"enable_object_detection={str(enable_object_detection).lower()}&"
            f"enable_face_recognition={str(enable_face_recognition).lower()}"
        )
        
        print(f"🔌 Connecting to vision stream: {url}")
        
        try:
            async with websockets.connect(url) as websocket:
                self.websocket = websocket  # Store for command sending
                self.running = True
                print("✅ Connected to vision stream!")
                print("\n🎮 Controls:")
                print("  'r' - Toggle face recognition mode")
                print("  'd' - Disable face recognition")
                print("  'q' - Quit\n")
                
                # Receive and process messages
                async for message in websocket:
                    # Check if we should stop
                    if not self.running:
                        print("\n🛑 Stopping vision stream...")
                        await self._send_stop_command(websocket)
                        break
                    
                    try:
                        data = json.loads(message)
                        
                        # Check message type
                        if "status" in data:
                            # Status message
                            self._handle_status(data)
                        elif "error_type" in data:
                            # Error message
                            self._handle_error(data)
                        elif "frame_number" in data:
                            # Vision frame
                            self._handle_vision_frame(data)
                        else:
                            print(f"⚠️ Unknown message type: {data}")
                    
                    except json.JSONDecodeError:
                        print("⚠️ Failed to decode message")
                    except KeyboardInterrupt:
                        print("\n🛑 Keyboard interrupt - stopping stream...")
                        self.running = False
                        await self._send_stop_command(websocket)
                        break
        
        except websockets.exceptions.ConnectionClosed:
            print("🔌 Connection closed")
        except Exception as e:
            print(f"❌ Error: {e}")
        finally:
            self.running = False
    
    def _handle_status(self, data: dict):
        """Handle status messages."""
        print(f"📊 Status: {data['status']} - {data['message']}")
    
    def _handle_error(self, data: dict):
        """Handle error messages."""
        print(f"❌ Error: {data['error_type']} - {data['error_message']}")
        if not data.get('recoverable', True):
            print("💥 Fatal error, connection will close")
    
    def _handle_vision_frame(self, data: dict):
        """
        Handle vision frame data.
        
        This is where the AI Pet emotion logic would go.
        Based on what the pet sees, it can decide emotions to display on OLED.
        """
        self.frame_count += 1
        
        frame_num = data['frame_number']
        fps = data['fps']
        objects = data['detected_objects']
        faces = data['recognized_faces']
        
        # Update FR mode from server if available
        # If faces are being recognized, FR is active
        if faces:
            self.fr_mode = "RECOGNITION"
        
        # Decode and display frame if available
        if data.get('frame_base64'):
            self._display_frame(data)
        else:
            # Print frame info if no visual display
            if self.frame_count % 30 == 0:
                print(f"\n📹 Frame #{frame_num} | FPS: {fps:.1f}")
                print(f"   Objects detected: {data['object_count']}")
                print(f"   Faces recognized: {data['face_count']}")
        
        # Demonstrate emotion decision logic based on vision data
        emotion = self._decide_emotion(objects, faces)
        if emotion != self.current_emotion:
            self.current_emotion = emotion
            print(f"\n😊 Emotion Changed: {emotion}")
    
    def _display_frame(self, data: dict):
        """
        Decode and display the frame with detections and emotion overlay.
        
        Args:
            data: Vision frame data with base64 encoded image
        """
        try:
            # Decode base64 frame
            frame_base64 = data['frame_base64']
            frame_bytes = base64.b64decode(frame_base64)
            nparr = np.frombuffer(frame_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if frame is None:
                print("⚠️ Failed to decode frame")
                return
            
            # Draw detected objects
            for obj in data['detected_objects']:
                bbox = obj.get('bbox')
                class_name = obj['class_name']
                confidence = obj['confidence']
                
                # Only draw if bbox is available (debug mode)
                if bbox:
                    # Draw bounding box
                    cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 255, 0), 2)
                    
                    # Draw label
                    label = f"{class_name} {confidence:.2f}"
                    label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                    cv2.rectangle(frame, (bbox[0], bbox[1] - 20), (bbox[0] + label_size[0], bbox[1]), (0, 255, 0), -1)
                    cv2.putText(frame, label, (bbox[0], bbox[1] - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
            
            # Draw info panel at top
            fps = data.get('fps', 0.0)  # May be None in lite mode
            frame_num = data['frame_number']
            obj_count = data['object_count']
            face_count = data['face_count']
            
            # Draw info text
            fps_text = f"FPS: {fps:.1f}" if fps else "FPS: N/A"
            cv2.putText(frame, f"Frame: {frame_num} | {fps_text}", (10, 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            cv2.putText(frame, f"Objects: {obj_count} | Faces: {face_count}", (10, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            # Draw current emotion (large text)
            emotion_text = f"Emotion: {self.current_emotion.upper()}"
            emotion_color = self._get_emotion_color(self.current_emotion)
            cv2.putText(frame, emotion_text, (10, 75), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, emotion_color, 2)
            
            # Draw FR mode status at bottom left
            fr_mode_text = f"FR Mode: {self.fr_mode}"
            fr_mode_color = (0, 255, 0) if self.fr_mode == "RECOGNITION" else (128, 128, 128)
            cv2.putText(frame, fr_mode_text, (10, frame.shape[0] - 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, fr_mode_color, 1)
            
            # Draw help text at bottom
            help_text = "Controls: 'r' - Toggle FR | 'd' - Disable FR | 'q' - Quit"
            cv2.putText(frame, help_text, (10, frame.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Display frame
            cv2.imshow(self.window_name, frame)
            
            # Handle key press (non-blocking)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\n🛑 User pressed 'q' - stopping stream...")
                self.running = False
                cv2.destroyAllWindows()
            elif key == ord('r') or key == ord('R'):
                # Toggle face recognition mode
                asyncio.create_task(self._toggle_face_recognition())
            elif key == ord('d') or key == ord('D'):
                # Disable face recognition
                asyncio.create_task(self._disable_face_recognition())
        
        except Exception as e:
            print(f"⚠️ Error displaying frame: {e}")
    
    def _get_emotion_color(self, emotion: str) -> tuple:
        """Get color for emotion display."""
        emotion_lower = emotion.lower()
        
        if 'happy' in emotion_lower:
            return (0, 255, 0)  # Green
        elif 'excited' in emotion_lower:
            return (0, 165, 255)  # Orange
        elif 'curious' in emotion_lower:
            return (255, 255, 0)  # Cyan
        elif 'lonely' in emotion_lower:
            return (255, 0, 0)  # Blue
        elif 'sad' in emotion_lower:
            return (128, 0, 128)  # Purple
        else:
            return (255, 255, 255)  # White
    
    def _decide_emotion(self, objects: list, faces: list) -> str:
        """
        Example emotion decision logic.
        
        This is a simplified example of how an AI Pet might decide emotions
        based on what it sees.
        
        Args:
            objects: List of detected objects
            faces: List of recognized faces
            
        Returns:
            Emotion string (e.g., 'happy', 'excited', 'sad', 'neutral')
        """
        # Check for recognized faces (owner detected)
        if faces:
            for face in faces:
                if face['name'] != 'Unknown':
                    return f"happy (sees {face['name']}!)"
        
        # Check for interesting objects
        object_emotions = {
            'dog': 'excited',
            'cat': 'excited',
            'bird': 'curious',
            'ball': 'playful',
            'frisbee': 'playful',
            'food': 'excited',
            'person': 'interested',
        }
        
        for obj in objects:
            class_name = obj['class_name']
            if class_name in object_emotions:
                return f"{object_emotions[class_name]} (sees {class_name})"
        
        # Check if alone (no people detected)
        has_people = any(obj['class_name'] == 'person' for obj in objects)
        if not has_people and objects:
            return "lonely"
        
        return "neutral"
    
    async def _send_stop_command(self, websocket):
        """Send stop command to server."""
        command = {
            "command": "stop",
            "parameters": {}
        }
        await websocket.send(json.dumps(command))
    
    async def _send_configure_command(self, websocket, **params):
        """Send configuration update command."""
        command = {
            "command": "configure",
            "parameters": params
        }
        await websocket.send(json.dumps(command))
    
    async def _toggle_face_recognition(self):
        """Toggle face recognition mode on server."""
        if self.websocket:
            try:
                command = {
                    "command": "toggle_recognition",
                    "parameters": {}
                }
                await self.websocket.send(json.dumps(command))
                
                # Toggle local state
                if self.fr_mode == "RECOGNITION":
                    self.fr_mode = "DISABLED"
                    print("\n🔴 Face Recognition: DISABLED")
                else:
                    self.fr_mode = "RECOGNITION"
                    print("\n🟢 Face Recognition: ENABLED")
            except Exception as e:
                print(f"⚠️ Failed to toggle face recognition: {e}")
    
    async def _disable_face_recognition(self):
        """Disable face recognition mode on server."""
        if self.websocket:
            try:
                command = {
                    "command": "disable_recognition",
                    "parameters": {}
                }
                await self.websocket.send(json.dumps(command))
                self.fr_mode = "DISABLED"
                print("\n🔴 Face Recognition: DISABLED (reset)")
            except Exception as e:
                print(f"⚠️ Failed to disable face recognition: {e}")


async def main():
    """Run the vision stream client."""
    print("🤖 AI Pet Vision Stream Client")
    print("=" * 50)
    print("This shows what the AI Pet sees through its camera.")
    print("Emotion decisions are made based on detected objects and faces.\n")
    print("🎮 Controls:")
    print("  - Press 'r' in the video window to toggle face recognition")
    print("  - Press 'd' in the video window to disable face recognition")
    print("  - Press 'q' in the video window to quit")
    print("  - Ctrl+C in terminal to force quit\n")
    
    client = VisionStreamClient()
    
    try:
        # Connect with configuration (debug mode for visual display)
        await client.connect(
            camera_id=0,
            resolution_width=640,
            resolution_height=480,
            detection_confidence=0.5,
            debug_mode=True,  # Enable debug mode for bbox data
            include_frame=True,  # Enable frame display
            target_fps=15,
            enable_object_detection=True,
            enable_face_recognition=True
        )
    except KeyboardInterrupt:
        print("\n\n🛑 Interrupted by user")
    finally:
        cv2.destroyAllWindows()
    
    print("\n👋 Vision stream client ended")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")