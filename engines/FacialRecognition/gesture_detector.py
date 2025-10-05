import cv2
import numpy as np
from typing import Dict, Optional, Tuple, Any
import mediapipe as mp


class GestureDetector:
    def __init__(self, enabled: bool = True):

        self.is_enabled = enabled
        self.last_detection: Optional[Dict[str, Any]] = None
        
        # Initialize MediaPipe Hands
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Create hands detector
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
    
    def enable(self) -> None:
        """Enable gesture detection."""
        self.is_enabled = True
    
    def disable(self) -> None:
        self.is_enabled = False
    
    def detect_gesture(self, frame) -> Dict:
        result = {
            'thumbs_up_detected': False,
            'hand_detected': False,
            'confidence': 0.0,
            'landmarks': None
        }
        
        if not self.is_enabled:
            return result
        
        # Convert BGR to RGB for MediaPipe
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process frame with MediaPipe
        results = self.hands.process(frame_rgb)
        
        if results.multi_hand_landmarks:
            result['hand_detected'] = True
            
            # Get first hand landmarks
            hand_landmarks = results.multi_hand_landmarks[0]
            result['landmarks'] = hand_landmarks
            
            # Check if it's a thumbs-up gesture
            is_thumbs_up, confidence = self._is_thumbs_up(hand_landmarks)
            result['thumbs_up_detected'] = is_thumbs_up
            result['confidence'] = confidence
            
            self.last_detection = result
        
        return result
    
    def _is_thumbs_up(self, landmarks) -> Tuple[bool, float]:
        """
        Check if hand landmarks represent a thumbs-up gesture.
        
        Improved algorithm that checks:
        1. Thumb pointing upward (not sideways)
        2. Fingers closed
        3. Proper hand orientation (wrist below thumb)
        4. Sufficient vertical extension
        
        Args:
            landmarks: MediaPipe hand landmarks
            
        Returns:
            Tuple of (is_thumbs_up, confidence_score)
        """
        # Get landmark positions
        wrist = landmarks.landmark[0]  # WRIST
        thumb_tip = landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP]
        thumb_ip = landmarks.landmark[self.mp_hands.HandLandmark.THUMB_IP]
        thumb_mcp = landmarks.landmark[self.mp_hands.HandLandmark.THUMB_MCP]
        
        index_tip = landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]
        index_mcp = landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_MCP]
        
        middle_tip = landmarks.landmark[self.mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
        middle_mcp = landmarks.landmark[self.mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
        
        ring_tip = landmarks.landmark[self.mp_hands.HandLandmark.RING_FINGER_TIP]
        ring_mcp = landmarks.landmark[self.mp_hands.HandLandmark.RING_FINGER_MCP]
        
        pinky_tip = landmarks.landmark[self.mp_hands.HandLandmark.PINKY_TIP]
        pinky_mcp = landmarks.landmark[self.mp_hands.HandLandmark.PINKY_MCP]
        
        # Thumbs-up criteria:
        # 1. Thumb extended vertically: thumb_tip.y < thumb_ip.y < thumb_mcp.y
        thumb_extended = thumb_tip.y < thumb_ip.y < thumb_mcp.y
        
        # 2. Wrist significantly below thumb (proper orientation)
        # For upright thumbs-up, wrist should be much lower (higher y value) than thumb
        wrist_below_thumb = wrist.y > thumb_tip.y + 0.1  # At least 10% difference
        
        # 3. Thumb pointing upward (not sideways)
        # Check vertical distance is greater than horizontal distance
        thumb_vertical_dist = abs(wrist.y - thumb_tip.y)
        thumb_horizontal_dist = abs(wrist.x - thumb_tip.x)
        thumb_upward = thumb_vertical_dist > thumb_horizontal_dist * 1.5  # Vertical should dominate
        
        # 4. Other fingers closed/bent: tip.y > mcp.y for each finger
        index_closed = index_tip.y > index_mcp.y
        middle_closed = middle_tip.y > middle_mcp.y
        ring_closed = ring_tip.y > ring_mcp.y
        pinky_closed = pinky_tip.y > pinky_mcp.y
        
        # Count closed fingers
        closed_fingers = sum([index_closed, middle_closed, ring_closed, pinky_closed])
        
        # Thumbs-up detected if ALL criteria met:
        # - Thumb extended
        # - Wrist below thumb
        # - Thumb pointing upward (not sideways)
        # - At least 3 fingers closed
        is_thumbs_up = (thumb_extended and 
                        wrist_below_thumb and 
                        thumb_upward and 
                        closed_fingers >= 3)
        
        # Calculate confidence based on all criteria
        confidence = 0.0
        if thumb_extended:
            confidence += 0.25
        if wrist_below_thumb:
            confidence += 0.25
        if thumb_upward:
            confidence += 0.25
        confidence += (closed_fingers / 4.0) * 0.25
        
        return is_thumbs_up, confidence
    
    def draw_hand_landmarks(self, frame, landmarks) -> np.ndarray:
        """
        Draw hand landmarks on frame.
        
        Args:
            frame: Input frame
            landmarks: Hand landmarks to draw
            
        Returns:
            Frame with landmarks drawn
        """
        if landmarks is None:
            return frame
        
        # Draw landmarks and connections
        self.mp_drawing.draw_landmarks(
            frame,
            landmarks,
            self.mp_hands.HAND_CONNECTIONS,
            self.mp_drawing_styles.get_default_hand_landmarks_style(),
            self.mp_drawing_styles.get_default_hand_connections_style()
        )
        
        return frame
    
    def draw_gesture_status(self, frame, gesture_result: Dict) -> np.ndarray:
        """
        Draw gesture detection status on frame.
        
        Args:
            frame: Input frame
            gesture_result: Result from detect_gesture()
            
        Returns:
            Frame with status drawn
        """
        if gesture_result['thumbs_up_detected']:
            # Draw "THUMBS UP!" text
            text = "THUMBS UP! Starting capture..."
            color = (0, 255, 0)  # Green
            cv2.putText(
                frame,
                text,
                (50, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                1.2,
                color,
                3
            )
            
            # Draw confidence
            conf_text = f"Confidence: {gesture_result['confidence']:.2f}"
            cv2.putText(
                frame,
                conf_text,
                (50, 140),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2
            )
        elif gesture_result['hand_detected']:
            # Draw "Hand detected" hint
            text = "Show THUMBS UP to start"
            color = (0, 165, 255)  # Orange
            cv2.putText(
                frame,
                text,
                (50, 100),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )
        
        return frame
    
    def get_state(self) -> Dict:
        """
        Get current gesture detector state.
        
        Returns:
            Dictionary with state information
        """
        return {
            'is_enabled': self.is_enabled,
            'last_detection': self.last_detection
        }
    
    def __del__(self):
        """Cleanup MediaPipe resources."""
        if hasattr(self, 'hands'):
            self.hands.close()
