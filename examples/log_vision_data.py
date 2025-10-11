#!/usr/bin/env python3
"""
Vision Data Logger

Logs the exact JSON data received from the vision stream.
Use this to see what data will be sent to your emotion system.

Usage:
    python examples/log_vision_data.py
    python examples/log_vision_data.py --debug or -d (Debug mode)
"""

import asyncio
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import websockets
except ImportError:
    print("Error: websockets library not installed")
    print("Install with: pip install websockets")
    sys.exit(1)


async def log_vision_stream(debug_mode: bool = False):
    """Connect to vision stream and log the JSON data."""
    
    # Connect to vision stream in lite or debug mode
    url = f"ws://localhost:8000/vision-stream/ws?camera_id=0&debug_mode={str(debug_mode).lower()}"
    
    mode_name = "DEBUG MODE" if debug_mode else "LITE MODE (Default)"
    print(f"🔌 Connecting to vision stream in {mode_name}...")
    print(f"URL: {url}\n")
    
    try:
        async with websockets.connect(url) as websocket:
            print("✅ Connected! Logging vision data...\n")
            print("=" * 80)
            
            frame_count = 0
            
            async for message in websocket:
                try:
                    data = json.loads(message)
                    
                    # Skip status messages, focus on vision frames
                    if "frame_number" in data:
                        frame_count += 1
                        
                        # Log every frame (or every 10th frame to reduce spam)
                        if frame_count % 10 == 1:  # Log frame 1, 11, 21, etc.
                            fps = data.get('fps')
                            fps_text = f"@ {fps:.1f} FPS" if fps else "(FPS: N/A in lite mode)"
                            print(f"\n📹 FRAME #{data['frame_number']} {fps_text}")
                            print(f"Timestamp: {data['timestamp']}")
                            print("-" * 80)
                            
                            # Log detected objects
                            if data['detected_objects']:
                                print(f"\n🎯 DETECTED OBJECTS ({data['object_count']}):")
                                for obj in data['detected_objects']:
                                    print(f"  📦 {json.dumps(obj, indent=4)}")
                            
                            # Log recognized faces
                            if data['recognized_faces']:
                                print(f"\n👤 RECOGNIZED FACES ({data['face_count']}):")
                                for face in data['recognized_faces']:
                                    print(f"  🧑 {json.dumps(face, indent=4)}")
                            
                            # Log complete frame data structure
                            print(f"\n📋 COMPLETE FRAME DATA:")
                            print(json.dumps(data, indent=2))
                            print("=" * 80)
                    
                    elif "status" in data:
                        print(f"📊 Status: {data['message']}")
                    
                    # Stop after 50 frames
                    if frame_count >= 50:
                        print("\n✅ Logged 50 frames. Stopping...")
                        break
                
                except json.JSONDecodeError as e:
                    print(f"⚠️ JSON decode error: {e}")
                except KeyboardInterrupt:
                    print("\n🛑 Stopped by user")
                    break
    
    except Exception as e:
        print(f"❌ Error: {e}")


async def main():
    """Run the vision data logger."""
    print("📝 Vision Stream Data Logger")
    print("=" * 80)
    print("This logs the exact JSON data sent from the vision stream.")
    print("Use this data structure for your emotion system integration.\n")
    
    # Check if debug mode requested
    debug_mode = '--debug' in sys.argv or '-d' in sys.argv
    
    if debug_mode:
        print("🐛 DEBUG MODE: Will show fps, bbox, metadata, frame dimensions")
    else:
        print("🚀 LITE MODE: Minimal data (optimal for emotion systems)")
        print("   (Use --debug or -d flag for full data)\n")
    
    await log_vision_stream(debug_mode=debug_mode)
    
    print("\n👋 Logger ended")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")