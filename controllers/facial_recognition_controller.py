"""
Facial Recognition Controller for coordinating face capture, training, and recognition.
Integrates with YOLO detection system.
"""

import sys
import os
from enum import Enum
from typing import Dict, Tuple, Optional

# Add parent directory to path to import FacialRecognition modules
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from engines.FacialRecognition.face_capture import FaceCapture
from engines.FacialRecognition.face_trainer import FaceTrainer
from engines.FacialRecognition.face_recognizer import FaceRecognizer
from engines.FacialRecognition.gesture_detector import GestureDetector


class FRMode(Enum):
    """Facial Recognition operating modes."""
    DISABLED = 0
    CAPTURE = 1
    TRAINING = 2
    RECOGNITION = 3


class FacialRecognitionController:
    """
    Central controller for managing facial recognition operations.
    
    Coordinates between capture, training, and recognition modes
    and integrates with YOLO object detection system.
    Supports automated workflow triggered by thumbs-up gesture.
    """
    
    def __init__(self,
                 dataset_dir: str = 'engines/FacialRecognition/dataset',
                 trainer_dir: str = 'engines/FacialRecognition/trainer',
                 model_path: str = 'engines/FacialRecognition/trainer/trainer.yml',
                 enable_gesture: bool = True):
        """
        Initialize the Facial Recognition Controller.
        
        Args:
            dataset_dir: Directory for captured face images
            trainer_dir: Directory for trained models
            model_path: Path to trained model file
            enable_gesture: Whether to enable gesture detection for automated workflow
        """
        self.mode = FRMode.DISABLED
        
        # Initialize components
        self.face_capture = FaceCapture(dataset_dir=dataset_dir)
        self.face_trainer = FaceTrainer(dataset_dir=dataset_dir, trainer_dir=trainer_dir)
        self.face_recognizer = FaceRecognizer(model_path=model_path)
        self.gesture_detector = GestureDetector(enabled=enable_gesture)
        
        # Names database (ID -> Name mapping) => Set to be a dynamic database later!
        self.names_database = {0: 'Unknown', 1: 'binh', 2: 'sang'}
        self.face_recognizer.update_names(self.names_database)
        
        # Capture state
        self.current_face_id = None
        self.pending_user_input = False
        
        # Automated workflow state
        self.auto_workflow_enabled = enable_gesture
        self.gesture_cooldown = 0  # Prevent multiple triggers
    
    def activate_capture_mode(self, face_id: Optional[int] = None) -> Dict:
        """
        Activate face capture mode (triggered by 'p' key).
        
        Args:
            face_id: Face ID to capture (None to prompt user)
            
        Returns:
            Status dictionary
        """
        if self.mode == FRMode.CAPTURE:
            # Already in capture mode, deactivate
            self.face_capture.stop_capture()
            self.mode = FRMode.DISABLED
            return {
                'success': True,
                'message': 'Capture mode deactivated',
                'mode': self.mode
            }
        
        if face_id is None:
            # Need to get face ID from user
            self.pending_user_input = True
            return {
                'success': False,
                'message': 'Please enter face ID',
                'needs_input': True,
                'mode': self.mode
            }
        
        # Start capture with provided ID
        self.face_capture.start_capture(face_id)
        self.current_face_id = face_id
        self.mode = FRMode.CAPTURE
        self.pending_user_input = False
        
        return {
            'success': True,
            'message': f'Capture mode activated for ID: {face_id}',
            'mode': self.mode
        }
    
    def activate_training_mode(self) -> Dict:
        """
        Activate training mode (triggered by 't' key).
        
        Returns:
            Status dictionary with training results
        """
        print("\n [INFO] Starting training mode...")
        self.mode = FRMode.TRAINING
        
        # Train the model
        result = self.face_trainer.train()
        
        # Return to disabled mode after training
        self.mode = FRMode.DISABLED
        
        if result['success']:
            # Reload the recognizer with new model
            self.face_recognizer.load_model()
        
        return {
            'success': result['success'],
            'message': result['message'],
            'faces_trained': result.get('faces_trained', 0),
            'mode': self.mode
        }
    
    def activate_recognition_mode(self) -> Dict:
        """
        Activate recognition mode (triggered by 'r' key).
        
        Returns:
            Status dictionary
        """
        if self.mode == FRMode.RECOGNITION:
            # Already in recognition mode, deactivate
            self.mode = FRMode.DISABLED
            return {
                'success': True,
                'message': 'Recognition mode deactivated',
                'mode': self.mode
            }
        
        # Try to load the model
        if not self.face_recognizer.is_loaded:
            loaded = self.face_recognizer.load_model()
            if not loaded:
                return {
                    'success': False,
                    'message': 'Failed to load model. Train faces first (press t)',
                    'mode': self.mode
                }
        
        self.mode = FRMode.RECOGNITION
        return {
            'success': True,
            'message': 'Recognition mode activated',
            'mode': self.mode
        }
    
    def deactivate_mode(self) -> Dict:
        """
        Return to YOLO-only mode (triggered by 'd' key).
        
        Returns:
            Status dictionary
        """
        if self.mode == FRMode.CAPTURE:
            self.face_capture.stop_capture()
        
        self.mode = FRMode.DISABLED
        return {
            'success': True,
            'message': 'Facial recognition deactivated',
            'mode': self.mode
        }
    
    def process_frame(self, frame) -> Tuple[object, Dict]:
        """
        Process frame based on current mode.
        
        Args:
            frame: Input frame from camera/video
            
        Returns:
            Tuple containing:
                - processed_frame: Frame with FR visualizations
                - status_info: Status information dictionary
        """
        status_info = {
            'mode': self.mode,
            'message': '',
            'data': {}
        }
        
        # Check for gesture detection (if enabled and in DISABLED mode)
        if self.auto_workflow_enabled and self.mode == FRMode.DISABLED:
            gesture_result = self.gesture_detector.detect_gesture(frame)
            
            if gesture_result['thumbs_up_detected'] or gesture_result['hand_detected']:
                # Draw gesture status on frame
                frame = self.gesture_detector.draw_gesture_status(frame, gesture_result)
                
                # Draw hand landmarks if detected
                if gesture_result['landmarks']:
                    frame = self.gesture_detector.draw_hand_landmarks(frame, gesture_result['landmarks'])
            
            # Handle thumbs-up gesture
            if gesture_result['thumbs_up_detected']:
                gesture_action = self.handle_gesture_detection(frame, gesture_result)
                if gesture_action.get('capture_started'):
                    status_info['message'] = f"👍 Starting capture for ID {gesture_action['face_id']}"
        
        if self.mode == FRMode.DISABLED:
            return frame, status_info
        
        elif self.mode == FRMode.CAPTURE:
            # Process frame for face capture
            processed_frame, is_complete, _ = self.face_capture.process_frame(frame)
            
            status = self.face_capture.get_status()
            status_info['data'] = status
            status_info['message'] = f"Capturing ID {status['face_id']}: {status['count']}/{status['max']}"
            
            # Check if capture is complete
            if is_complete:
                captured_id = status['face_id']
                captured_count = status['count']
                
                self.face_capture.stop_capture()
                status_info['message'] = f"Capture complete! {captured_count} images saved."
                print(f"\n [INFO] {status_info['message']}")
                
                # Trigger automated workflow
                if self.auto_workflow_enabled:
                    self.on_capture_complete(captured_id, captured_count)
                else:
                    self.mode = FRMode.DISABLED
            
            return processed_frame, status_info
        
        elif self.mode == FRMode.TRAINING:
            # Training happens synchronously, so this shouldn't be reached
            status_info['message'] = "Training in progress..."
            return frame, status_info
        
        elif self.mode == FRMode.RECOGNITION:
            # Process frame for face recognition
            processed_frame, recognized_faces = self.face_recognizer.process_frame(frame)
            
            status_info['data'] = {'recognized_faces': recognized_faces}
            if recognized_faces:
                names = [f['name'] for f in recognized_faces]
                status_info['message'] = f"Recognized: {', '.join(names)}"
            else:
                status_info['message'] = "Recognition active (no faces detected)"
            
            return processed_frame, status_info
        
        return frame, status_info
    
    def get_mode_info(self) -> Dict:
        """
        Get current mode and status information.
        
        Returns:
            Dictionary with mode and status information
        """
        return {
            'mode': self.mode,
            'mode_name': self.mode.name,
            'is_active': self.mode != FRMode.DISABLED,
            'pending_input': self.pending_user_input
        }
    
    def update_names_database(self, face_id: int, name: str) -> None:
        """
        Update the names database with a new or updated entry.
        
        Args:
            face_id: Face ID number
            name: Name to associate with the ID
        """
        self.names_database[face_id] = name
        self.face_recognizer.update_names(self.names_database)
    
    def handle_gesture_detection(self, frame, gesture_result: Dict) -> Dict:
        """
        Handle gesture detection for automated workflow.
        
        Args:
            frame: Current video frame
            gesture_result: Result from gesture detector
            
        Returns:
            Dictionary with action results
        """
        result = {'capture_started': False}
        
        # Check cooldown to prevent multiple triggers
        if self.gesture_cooldown > 0:
            self.gesture_cooldown -= 1
            return result
        
        # Check if thumbs-up detected and not already capturing
        if gesture_result['thumbs_up_detected'] and self.mode == FRMode.DISABLED:
            # Start capture with auto-generated ID
            auto_id = self.face_capture.start_capture_auto_id()
            self.current_face_id = auto_id
            self.mode = FRMode.CAPTURE
            
            result['capture_started'] = True
            result['face_id'] = auto_id
            
            # Set cooldown to prevent re-triggering (30 frames = ~1 second)
            self.gesture_cooldown = 30
            
            print(f"\n [INFO] 👍 Thumbs-up detected! Starting capture for ID: {auto_id}")
        
        return result
    
    def on_capture_complete(self, face_id: int, captured_count: int) -> Dict:
        """
        Handle capture completion event.
        
        Verifies captured files and triggers automated training.
        
        Args:
            face_id: Face ID that was captured
            captured_count: Number of images captured
            
        Returns:
            Dictionary with verification and training results
        """
        result = {'verified': False, 'training_started': False}
        
        # Verify all files were captured
        print(f"\n [INFO] Verifying {captured_count} captured images for ID {face_id}...")
        verified = self.face_capture.verify_captured_files(face_id, captured_count)
        result['verified'] = verified
        
        if verified:
            print(f" [INFO] ✓ All {captured_count} images verified successfully!")
            
            # Automatically start training
            if self.auto_workflow_enabled:
                print(" [INFO] Starting automated training...")
                self.mode = FRMode.TRAINING
                
                training_result = self.face_trainer.train()
                result['training_result'] = training_result
                result['training_started'] = True
                
                # Trigger post-training actions
                self.on_training_complete(training_result['success'])
        else:
            print(f" [ERROR] ✗ File verification failed! Missing images for ID {face_id}")
            self.mode = FRMode.DISABLED
        
        return result
    
    def on_training_complete(self, success: bool) -> Dict:
        """
        Handle training completion event.
        
        Automatically activates recognition mode if training succeeded.
        
        Args:
            success: Whether training was successful
            
        Returns:
            Dictionary with recognition activation result
        """
        result = {'recognition_activated': False}
        
        if success and self.auto_workflow_enabled:
            print(" [INFO] Training complete! Activating recognition mode...")
            
            # Load the newly trained model
            self.face_recognizer.load_model()
            
            # Activate recognition mode
            self.mode = FRMode.RECOGNITION
            result['recognition_activated'] = True
            
            print(" [INFO] ✓ Recognition mode activated. System ready!")
        else:
            print(" [INFO] Training completed but not activating recognition")
            self.mode = FRMode.DISABLED
        
        return result
    
    def reset_workflow(self) -> Dict:
        """
        Reset the automated workflow to initial state.
        
        Returns:
            Dictionary with reset result
        """
        self.mode = FRMode.DISABLED
        self.current_face_id = None
        self.gesture_cooldown = 0
        
        if self.face_capture.is_active:
            self.face_capture.stop_capture()
        
        print(" [INFO] Workflow reset to DISABLED mode")
        
        return {'success': True, 'mode': self.mode}
