"""
Facial Recognition Engine

Simple wrapper engine that orchestrates existing facial recognition components.
Provides a clean interface for FastAPI integration without duplicating functionality.
"""

import sys
import os
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import numpy as np

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from engines import FacialRecognitionEngine, FRMode
from engines.FacialRecognition.face_capture import FaceCapture
from engines.FacialRecognition.face_trainer import FaceTrainer
from engines.FacialRecognition.face_recognizer import FaceRecognizer
from engines.FacialRecognition.gesture_detector import GestureDetector


def load_id_mapping(mapping_file: str = 'engines/FacialRecognition/trainer/id_mapping.txt') -> Dict[int, str]:
    """
    Load person ID to name mapping from file.
    
    Args:
        mapping_file: Path to the id_mapping.txt file
        
    Returns:
        Dictionary mapping person IDs to names, with 0 always mapped to 'Unknown'
    """
    names_database = {0: 'Unknown'}
    
    if not os.path.exists(mapping_file):
        print(f"[WARNING] ID mapping file not found: {mapping_file}")
        print("[INFO] Using default names database: {0: 'Unknown'}")
        return names_database
    
    try:
        with open(mapping_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line:
                    parts = line.split(',')
                    if len(parts) == 2:
                        person_id = int(parts[0])
                        name = parts[1].strip()
                        names_database[person_id] = name
        
        print(f"[INFO] Loaded {len(names_database) - 1} person(s) from ID mapping:")
        for pid, name in sorted(names_database.items()):
            if pid != 0:
                print(f"  ID {pid}: {name}")
        
    except Exception as e:
        print(f"[ERROR] Failed to load ID mapping: {e}")
        print("[INFO] Using default names database: {0: 'Unknown'}")
    
    return names_database


class ComprehensiveFacialRecognitionEngine(FacialRecognitionEngine):
    """
    Simple wrapper for facial recognition components.
    
    This engine orchestrates existing components without duplicating their functionality.
    """
    
    def __init__(self):
        """Initialize the facial recognition engine."""
        self.mode = FRMode.DISABLED
        self._initialized = False
        
        # State management
        self.current_face_id = None
        self.auto_workflow_enabled = True
        self.gesture_cooldown = 0
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the facial recognition engine with configuration."""
        try:
            # Initialize components with their own defaults
            self.face_capture = FaceCapture()
            self.face_trainer = FaceTrainer()
            self.face_recognizer = FaceRecognizer()
            self.gesture_detector = GestureDetector()
            
            # Update names in recognizer if provided
            if 'names_database' in config:
                self.face_recognizer.update_names(config['names_database'])
            
            self.auto_workflow_enabled = config.get('enable_gesture', True)
            self._initialized = True
            print("[INFO] Facial Recognition Engine initialized successfully")
            return True
            
        except Exception as e:
            print(f"[ERROR] Failed to initialize Facial Recognition Engine: {e}")
            self._initialized = False
            return False
    
    def is_initialized(self) -> bool:
        """Check if the engine is properly initialized."""
        return self._initialized
    
    def set_mode(self, mode: FRMode) -> Dict[str, Any]:
        """Set the facial recognition mode."""
        if not self.is_initialized():
            return {'success': False, 'message': 'Engine not initialized'}
        
        try:
            if mode == FRMode.DISABLED:
                if self.mode == FRMode.CAPTURE and self.face_capture.is_active:
                    self.face_capture.stop_capture()
                self.mode = FRMode.DISABLED
                return {'success': True, 'message': 'Facial recognition disabled', 'mode': self.mode}
            
            elif mode == FRMode.CAPTURE:
                if self.mode == FRMode.CAPTURE:
                    self.face_capture.stop_capture()
                    self.mode = FRMode.DISABLED
                    return {'success': True, 'message': 'Capture mode deactivated', 'mode': self.mode}
                else:
                    return {'success': False, 'message': 'Face ID required for capture mode', 'needs_input': True}
            
            elif mode == FRMode.TRAINING:
                self.mode = FRMode.TRAINING
                training_result = self.face_trainer.train()
                if training_result['success']:
                    self.face_recognizer.load_model()
                self.mode = FRMode.DISABLED
                return {
                    'success': training_result['success'],
                    'message': training_result['message'],
                    'training_result': training_result,
                    'mode': self.mode
                }
            
            elif mode == FRMode.RECOGNITION:
                if self.mode == FRMode.RECOGNITION:
                    self.mode = FRMode.DISABLED
                    return {'success': True, 'message': 'Recognition mode deactivated', 'mode': self.mode}
                else:
                    if not self.face_recognizer.is_loaded:
                        loaded = self.face_recognizer.load_model()
                        if not loaded:
                            return {'success': False, 'message': 'Failed to load model. Train faces first.', 'mode': self.mode}
                    
                    self.mode = FRMode.RECOGNITION
                    return {'success': True, 'message': 'Recognition mode activated', 'mode': self.mode}
            
        except Exception as e:
            return {'success': False, 'message': f'Error setting mode: {e}'}
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """Process frame based on current mode."""
        if not self.is_initialized():
            return frame, {'error': 'Engine not initialized'}
        
        status_info = {'mode': self.mode, 'message': '', 'data': {}}
        
        try:
            # Handle gesture detection (if enabled and in DISABLED mode)
            if self.auto_workflow_enabled and self.mode == FRMode.DISABLED:
                gesture_result = self.gesture_detector.detect_gesture(frame)
                
                if gesture_result['thumbs_up_detected'] or gesture_result['hand_detected']:
                    frame = self.gesture_detector.draw_gesture_status(frame, gesture_result)
                    if gesture_result['landmarks']:
                        frame = self.gesture_detector.draw_hand_landmarks(frame, gesture_result['landmarks'])
                
                if gesture_result['thumbs_up_detected']:
                    gesture_action = self._handle_gesture_detection(gesture_result)
                    if gesture_action.get('capture_started'):
                        status_info['message'] = f"👍 Starting capture for ID {gesture_action['face_id']}"
            
            # Delegate to appropriate component based on mode
            if self.mode == FRMode.CAPTURE:
                processed_frame, is_complete, _ = self.face_capture.process_frame(frame)
                status = self.face_capture.get_status()
                status_info['data'] = status
                status_info['message'] = f"Capturing ID {status['face_id']}: {status['count']}/{status['max']}"
                
                if is_complete:
                    captured_id = status['face_id']
                    captured_count = status['count']
                    self.face_capture.stop_capture()
                    status_info['message'] = f"Capture complete! {captured_count} images saved."
                    
                    if self.auto_workflow_enabled:
                        self._on_capture_complete(captured_id, captured_count)
                    else:
                        self.mode = FRMode.DISABLED
                
                return processed_frame, status_info
            
            elif self.mode == FRMode.TRAINING:
                status_info['message'] = "Training in progress..."
                return frame, status_info
            
            elif self.mode == FRMode.RECOGNITION:
                processed_frame, recognized_faces = self.face_recognizer.process_frame(frame)
                status_info['data'] = {'recognized_faces': recognized_faces}
                if recognized_faces:
                    names = [f['name'] for f in recognized_faces]
                    status_info['message'] = f"Recognized: {', '.join(names)}"
                else:
                    status_info['message'] = "Recognition active (no faces detected)"
                return processed_frame, status_info
            
            return frame, status_info
            
        except Exception as e:
            status_info['error'] = str(e)
            return frame, status_info
    
    
    def update_names_database(self, face_id: int, name: str) -> Dict[str, Any]:
        """Update the names database."""
        try:
            if self.face_recognizer:
                # Get current names from recognizer and update
                current_names = getattr(self.face_recognizer, 'names', {})
                current_names[face_id] = name
                self.face_recognizer.update_names(current_names)
            
            return {
                'success': True,
                'message': f'Updated name for ID {face_id}: {name}',
                'face_id': face_id,
                'name': name
            }
        except Exception as e:
            return {'success': False, 'message': f'Failed to update name: {e}'}
    
    def _handle_gesture_detection(self, gesture_result: Dict) -> Dict:
        """Handle gesture detection for automated workflow."""
        result = {'capture_started': False}
        
        if self.gesture_cooldown > 0:
            self.gesture_cooldown -= 1
            return result
        
        if gesture_result['thumbs_up_detected'] and self.mode == FRMode.DISABLED:
            auto_id = self.face_capture.start_capture_auto_id()
            self.current_face_id = auto_id
            self.mode = FRMode.CAPTURE
            
            result['capture_started'] = True
            result['face_id'] = auto_id
            self.gesture_cooldown = 30
            
            print(f"\n[INFO] 👍 Thumbs-up detected! Starting capture for ID: {auto_id}")
        
        return result
    
    def _on_capture_complete(self, face_id: int, captured_count: int):
        """Handle capture completion - delegate to existing workflow."""
        verified = self.face_capture.verify_captured_files(face_id, captured_count)
        
        if verified and self.auto_workflow_enabled:
            print("[INFO] Starting automated training...")
            self.mode = FRMode.TRAINING
            training_result = self.face_trainer.train()
            
            if training_result['success']:
                self.face_recognizer.load_model()
                print("[INFO] Training complete! Activating recognition mode...")
                self.mode = FRMode.RECOGNITION
            else:
                self.mode = FRMode.DISABLED
        else:
            self.mode = FRMode.DISABLED
    
    def reset_workflow(self) -> Dict[str, Any]:
        """Reset the workflow to initial state."""
        try:
            self.mode = FRMode.DISABLED
            self.current_face_id = None
            self.gesture_cooldown = 0
            
            if self.face_capture and self.face_capture.is_active:
                self.face_capture.stop_capture()
            
            return {'success': True, 'message': 'Workflow reset to DISABLED mode', 'mode': self.mode}
        except Exception as e:
            return {'success': False, 'message': f'Reset failed: {e}'}


def create_facial_recognition_engine(config: Optional[Dict[str, Any]] = None) -> ComprehensiveFacialRecognitionEngine:
    """
    Create and initialize a facial recognition engine.
    
    Automatically loads person names from id_mapping.txt if no config is provided.
    
    Args:
        config: Optional configuration dictionary. If None, uses defaults with
                dynamically loaded names from id_mapping.txt
                
    Returns:
        Initialized ComprehensiveFacialRecognitionEngine instance
    """
    engine = ComprehensiveFacialRecognitionEngine()
    
    # Use default config if none provided
    if config is None:
        # Load names from id_mapping.txt dynamically
        names_database = load_id_mapping('engines/FacialRecognition/trainer/id_mapping.txt')
        
        config = {
            'dataset_dir': 'engines/FacialRecognition/dataset',
            'trainer_dir': 'engines/FacialRecognition/trainer',
            'model_path': 'engines/FacialRecognition/trainer/trainer.yml',
            'enable_gesture': True,
            'names_database': names_database,
            'confidence_threshold': 50
        }
    
    if not engine.initialize(config):
        raise RuntimeError("Failed to initialize Facial Recognition engine")
    
    return engine


# Example usage for testing
if __name__ == "__main__":
    try:
        # Create and initialize engine
        engine = create_facial_recognition_engine()
        
        # Example mode switching
        result = engine.set_mode(FRMode.RECOGNITION)
        print("Mode switch result:", result)
        
    except Exception as e:
        print(f"Example failed: {e}")