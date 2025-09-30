#!/usr/bin/env python3
"""
Retina Computer Vision Demo

This script demonstrates object detection using various detection engines with multiple input sources
including images, videos, and camera feeds.
"""

import cv2 # pylint: disable=import-error

# Import our custom modules
from core.config import Config, parse_arguments, parse_resolution, validate_recording_settings
from core.utils import determine_source_type, FPSCounter
from core.engine import EngineFactory
from core.source import create_source
from core.visualization import Visualizer, Recorder
from core.emotion_system import EmotionSystem


def main():
    """Main function for Retina computer vision system."""
    # Parse command-line arguments
    args = parse_arguments()

    # Extract arguments
    engine_name = args.engine
    source_path = args.source
    conf_threshold = float(args.thresh)
    resolution_str = args.resolution
    record_enabled = args.record

    # Parse resolution if specified
    width, height = parse_resolution(resolution_str)
    resize_enabled = width is not None and height is not None

    # Determine source type
    source_type, additional_info = determine_source_type(source_path)

    # Validate recording settings
    if record_enabled:
        validate_recording_settings(record_enabled, source_type, resolution_str)

    # Initialize detection engine based on engine name
    if engine_name == 'yolo':
        # For YOLO, we need the model path from additional arguments or environment
        model_path = getattr(args, 'model', None)
        if not model_path:
            print("ERROR: Model path is required for YOLO engine. Please provide --model argument.")
            return
        detector = EngineFactory.create_engine('yolo', model_path=model_path)
    else:
        # For other engines, use the engine name directly
        detector = EngineFactory.create_engine(engine_name)
    
    # Initialize source
    source = create_source(source_type, source_path, additional_info, width, height)
    
    # Initialize visualizer
    visualizer = Visualizer()
    
    # Initialize emotion system
    emotion_system = EmotionSystem()
    
    # Initialize recorder if enabled
    recorder = None
    if record_enabled:
        recorder = Recorder(Config.RECORD_FILENAME, Config.RECORD_FPS, width, height)
    
    # Initialize FPS counter
    fps_counter = FPSCounter()
    
    # Main processing loop
    while True:
        # Start timing for FPS calculation
        fps_counter.start()
        
        # Read frame from source
        success, frame = source.read()
        if not success:
            break
        
        # Resize frame if needed
        if resize_enabled:
            frame = cv2.resize(frame, (width, height))
        
        # Run detection
        detections, object_count = detector.detect(frame, conf_threshold)

        # Convert DetectionResult objects to dictionaries for emotion system compatibility
        detection_dicts = []
        for detection in detections:
            detection_dicts.append({
                'bbox': detection.bbox,
                'class_idx': detection.class_idx,
                'class_name': detection.class_name,
                'confidence': detection.confidence
            })

        # Analyze emotions based on detections
        current_emotion, emotion_explanation = emotion_system.analyze_detections(detection_dicts)
        current_state = emotion_system.get_current_state()
        
        # Draw detections on frame
        frame = visualizer.draw_detections(frame, detections)
        
        # Draw info (FPS, object count, mode, emotion) on frame
        frame = visualizer.draw_info(
            frame, 
            fps_counter.get_fps(), 
            object_count,
            current_state['mode'],
            current_state['emotion'],
            emotion_explanation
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
        elif key == ord('p') or key == ord('P'):  # Save screenshot
            cv2.imwrite('capture.png', frame)
        elif key == ord('m') or key == ord('M'):  # Toggle mode
            emotion_system.toggle_mode()
        elif key == ord('f') or key == ord('F'):  # Set Focus mode
            from emotion_system import Mode
            emotion_system.set_mode(Mode.FOCUS)
        elif key == ord('c') or key == ord('C'):  # Set Chill mode
            from emotion_system import Mode
            emotion_system.set_mode(Mode.CHILL)
    
    # Clean up
    print(f'Average pipeline FPS: {fps_counter.get_fps():.2f}')
    source.release()
    if recorder:
        recorder.release()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()