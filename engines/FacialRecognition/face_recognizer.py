import cv2
import numpy as np
import os
from typing import Tuple, List, Dict, Optional


class FaceRecognizer:
    def __init__(self, 
                 model_path: str = 'engines/FacialRecognition/trainer/trainer.yml',
                 names_dict: Optional[Dict[int, str]] = None,
                 confidence_threshold: int = 50):

        self.model_path = model_path
        self.names = names_dict or {0: 'Unknown', 1: 'binh', 2: 'lien'}
        self.confidence_threshold = confidence_threshold
        self.is_loaded = False
        
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()

        self.font = cv2.FONT_HERSHEY_SIMPLEX

        # Min window size (will be calculated based on frame if needed)
        self.min_window_size = (64, 64)
    
    def load_model(self) -> bool:
        try:
            if not os.path.exists(self.model_path):
                print(f"\n [ERROR] Model file not found: {self.model_path}")
                return False
            
            self.recognizer.read(self.model_path)
            self.is_loaded = True
            print(f"\n [INFO] Model loaded successfully from {self.model_path}")
            return True
            
        except Exception as e:
            print(f"\n [ERROR] Failed to load model: {e}")
            self.is_loaded = False
            return False
    
    def update_names(self, names_dict: Dict[int, str]) -> None:
        """
        Update the names dictionary.
        
        Args:
            names_dict: New dictionary mapping face IDs to names
        """
        self.names = names_dict
    
    def process_frame(self, frame) -> Tuple[object, List[Dict]]:
        if not self.is_loaded:
            return frame, []
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Calculate minimum window size based on frame dimensions
        height, width = frame.shape[:2]
        min_w = int(0.1 * width)
        min_h = int(0.1 * height)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.2,
            minNeighbors=5,
            minSize=(min_w, min_h)
        )
        
        recognized_faces = []
        
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            try:
                face_id, confidence = self.recognizer.predict(gray[y:y+h, x:x+w])
                
                if confidence < self.confidence_threshold:
                    name = self.names.get(face_id, f'ID_{face_id}')
                else:
                    name = "Unknown"
                
                confidence_percent = round(confidence, 1)
                
                recognized_faces.append({
                    'name': name,
                    'confidence': confidence_percent,
                    'bbox': (x, y, w, h),
                    'id': face_id
                })
                
                cv2.putText(
                    frame, 
                    str(name), 
                    (x + 5, y - 5), 
                    self.font, 
                    1, 
                    (255, 255, 255), 
                    2
                )
                cv2.putText(
                    frame,
                    f"{confidence_percent}%",
                    (x + 5, y + h - 5),
                    self.font,
                    0.7,
                    (255, 255, 0),
                    1
                )
                
            except Exception as e:
                # Handle prediction errors gracefully
                print(f"\n [WARNING] Recognition error: {e}")
                continue
        
        return frame, recognized_faces