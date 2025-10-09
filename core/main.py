#!/usr/bin/env python3
"""
YOLO Object Detection Demo

This script demonstrates object detection using YOLO models with various input sources
including images, videos, and camera feeds.
"""

import cv2
import sys
from pathlib import Path

# Add parent directory to path to enable imports from project root
sys.path.insert(0, str(Path(__file__).parent.parent))

# Import our custom modules from core/
from core.config import Config, parse_arguments, validate_model_path, parse_resolution, validate_recording_settings
from core.utils import determine_source_type, FPSCounter
from core.source import create_source
from core.visualization import Visualizer, Recorder

# Import engines from engines/
from engines.ObjectDetection import YOLOEngine
from engines.FacialRecognition import create_facial_recognition_engine
from engines.EmotionSystem.emotion_engine import create_emotion_engine
from engines import FRMode

def main():
    args = parse_arguments()
    
    # Extract arguments
    model_path = args.model
    source_path = args.source
    conf_threshold = float(args.thresh)
    resolution_str = args.resolution
    record_enabled = args.record
    
    # Validate model path
    validate_model_path(model_path)
    
    # Parse resolution if specified
    width, height = parse_resolution(resolution_str)
    resize_enabled = width is not None and height is not None
    
    # Determine source type
    source_type, additional_info = determine_source_type(source_path)
    
    # Validate recording settings
    if record_enabled:
        validate_recording_settings(record_enabled, source_type, resolution_str)
    
    # Initialize YOLO engine
    detector = YOLOEngine()
    engine_config = {
        'model_path': model_path,
        'task': 'detect'
    }
    if not detector.initialize(engine_config):
        print(f"[ERROR] Failed to initialize YOLO engine with model: {model_path}")
        return
    
    # Initialize source
    source = create_source(source_type, source_path, additional_info, width, height)
    
    # Initialize visualizer
    visualizer = Visualizer()
    
    # Initialize recorder if enabled
    recorder = None
    if record_enabled:
        recorder = Recorder(Config.RECORD_FILENAME, Config.RECORD_FPS, width, height)
    
    # Initialize FPS counter
    fps_counter = FPSCounter()
    
    # Initialize Facial Recognition Engine with gesture detection
    # Note: names_database is automatically loaded from id_mapping.txt
    fr_engine = create_facial_recognition_engine()
    print("\n [INFO] Facial Recognition Engine initialized")
    print(" [INFO] 👍 Show THUMBS UP gesture to start automated face capture & training")
    print(" [INFO] Press 'r' to toggle recognition, 'd' to disable FR, 'q' to quit")
    
    # Initialize Emotion Engine for AI Pet reactions
    # Set use_display=True for Raspberry Pi with OLED, False for testing
    # Set use_llm=True to enable LLM-based emotion decisions (requires OPENAI_API_KEY in .env)
    use_llm_emotions = False  # Change to True to enable LLM emotion decisions
    emotion_engine = create_emotion_engine(use_display=True, use_llm=use_llm_emotions)
    print(" [INFO] 🎭 Emotion Engine initialized - AI Pet is alive!")
    if use_llm_emotions:
        print(" [INFO] 🤖 Using LLM for intelligent emotion decisions")
    else:
        print(" [INFO] 📋 Using rule-based emotion decisions")
    print(" [INFO] AI Pet will react to what it sees with emotions on OLED display")
    
    # Main processing loop
    while True:
        fps_counter.start()
        
        # Read frame from source
        success, frame = source.read()
        if not success:
            break
        
        # Resize frame if needed
        if resize_enabled:
            frame = cv2.resize(frame, (width, height))
        
        # Run detection using YOLO engine
        detections, object_count = detector.detect_objects(frame, conf_threshold)
        
        # Draw detections on frame
        frame = visualizer.draw_detections(frame, detections)
        
        # Always process frame through FR engine (includes gesture detection)
        frame, fr_status = fr_engine.process_frame(frame)
        
        # Draw FR status if mode is active
        if fr_engine.mode != FRMode.DISABLED or fr_status.get('message'):
            frame = visualizer.draw_face_recognition_status(frame, fr_engine.mode, fr_status)
        
        # Update AI Pet emotion based on what it sees
        emotion_context = {
            'detections': detections,
            'fr_status': fr_status,
            'fr_mode': fr_engine.mode
        }
        current_emotion = emotion_engine.update(emotion_context)
        
        # Draw emotion status on frame
        cv2.putText(frame, f"Emotion: {current_emotion}", (10, frame.shape[0] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
        
        # Draw info (FPS, object count) on frame
        frame = visualizer.draw_info(
            frame, 
            fps_counter.get_fps(), 
            object_count
        )
        
        # Display the frame
        cv2.imshow('YOLO Detection Results', frame)
        
        # Record if enabled
        if recorder:
            recorder.write(frame)
        
        # Stop timing for FPS calculation
        fps_counter.stop()
        
        # Handle keyboard input
        if source_type in ['image', 'folder']:
            key = cv2.waitKey(0)  # Wait indefinitely for key press
        else:
            key = cv2.waitKey(5)  # Wait 5ms for key press
        
        # Process keyboard input
        if key == ord('q') or key == ord('Q'):  # Quit
            break
        elif key == ord('s') or key == ord('S'):  # Pause
            cv2.waitKey(0)
        elif key == ord('r') or key == ord('R'):  # Toggle recognition (manual)
            result = fr_engine.set_mode(FRMode.RECOGNITION)
            print(f" [INFO] {result['message']}")
        elif key == ord('d') or key == ord('D'):  # Disable FR and reset workflow
            result = fr_engine.reset_workflow()
            print(f" [INFO] {result['message']}")
    
    # Clean up
    print(f'Average pipeline FPS: {fps_counter.get_fps():.2f}')
    emotion_engine.shutdown()
    source.release()
    if recorder:
        recorder.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()