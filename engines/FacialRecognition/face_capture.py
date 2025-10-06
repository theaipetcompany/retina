import cv2
import os
from typing import Tuple, Dict


class FaceCapture:
    def __init__(self, dataset_dir: str = 'engines/FacialRecognition/dataset', max_samples: int = 30):
        self.dataset_dir = dataset_dir
        self.max_samples = max_samples
        self.count = 0
        self.face_id = None
        self.is_active = False
        
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_detector = cv2.CascadeClassifier(cascade_path)
        
        if not os.path.exists(self.dataset_dir):
            os.makedirs(self.dataset_dir)
    
    def start_capture(self, face_id: int) -> None:
        self.face_id = face_id
        self.is_active = True
        self.count = 0
    
    def stop_capture(self) -> None:
        self.is_active = False
    
    def process_frame(self, frame) -> Tuple[object, bool, bool]:
        if not self.is_active:
            return frame, False, False
        
        convert_to_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_detector.detectMultiScale(convert_to_gray, 1.3, 5)
        
        face_detected = len(faces) > 0
        
        # Process detected faces
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (255, 0, 0), 2)
            
            self.count += 1
            
            filename = f"User.{self.face_id}.{self.count}.jpg"
            filepath = os.path.join(self.dataset_dir, filename)
            cv2.imwrite(filepath, convert_to_gray[y:y+h, x:x+w])
            
            if self.count >= self.max_samples:
                break
        
        is_complete = self.count >= self.max_samples
        
        return frame, is_complete, face_detected
    
    def get_status(self) -> Dict:
        return {
            'count': self.count,
            'max': self.max_samples,
            'face_id': self.face_id,
            'is_complete': self.count >= self.max_samples,
            'is_active': self.is_active
        }
    
    def get_next_available_id(self) -> int:
        if not os.path.exists(self.dataset_dir):
            return 1
        
        existing_ids = set()
        
        for filename in os.listdir(self.dataset_dir):
            if filename.startswith('User.') and filename.endswith('.jpg'):
                try:
                    parts = filename.split('.')
                    if len(parts) >= 3:
                        face_id = int(parts[1])
                        existing_ids.add(face_id)
                except (ValueError, IndexError):
                    continue
        
        if existing_ids:
            return max(existing_ids) + 1
        return 1
    
    def start_capture_auto_id(self) -> int:
        auto_id = self.get_next_available_id()
        self.start_capture(auto_id)
        return auto_id
    
    def verify_captured_files(self, face_id: int, expected_count: int) -> bool:
        if not os.path.exists(self.dataset_dir):
            return False
        
        for count in range(1, expected_count + 1):
            filename = f"User.{face_id}.{count}.jpg"
            filepath = os.path.join(self.dataset_dir, filename)
            
            if not os.path.exists(filepath):
                return False
            
            if os.path.getsize(filepath) == 0:
                return False
        
        return True