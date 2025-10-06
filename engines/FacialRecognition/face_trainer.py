import cv2
import numpy as np
from PIL import Image
import os
from typing import Tuple, Dict, List


class FaceTrainer:    
    def __init__(self, dataset_dir: str = 'engines/FacialRecognition/dataset',
                 trainer_dir: str = 'engines/FacialRecognition/trainer'):
        self.dataset_dir = dataset_dir
        self.trainer_dir = trainer_dir
        
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.detector = cv2.CascadeClassifier(cascade_path)
        
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
    
    def _extract_id_from_filename(self, filename: str) -> int:
        parts = filename.split('.')
        if len(parts) >= 3:
            return int(parts[1])
        raise ValueError(f"Invalid filename format: {filename}")
    
    def get_images_and_labels(self) -> Tuple[List, List]:
        if not os.path.exists(self.dataset_dir):
            return [], []
        
        image_paths = [
            os.path.join(self.dataset_dir, f)
            for f in os.listdir(self.dataset_dir)
            if f.endswith(('.jpg', '.jpeg', '.png'))
        ]
        
        face_samples = []
        ids = []
        
        for image_path in image_paths:
            try:
                pil_img = Image.open(image_path).convert('L')
                img_numpy = np.array(pil_img, 'uint8')
                
                filename = os.path.basename(image_path)
                face_id = self._extract_id_from_filename(filename)
                
                faces = self.detector.detectMultiScale(img_numpy)
                
                for (x, y, w, h) in faces:
                    face_samples.append(img_numpy[y:y+h, x:x+w])
                    ids.append(face_id)
                    
            except (ValueError, IOError, OSError) as e:
                print(f"Skipping {image_path}: {e}")
                continue
        
        return face_samples, ids
    
    def train(self) -> Dict:
        try:
            faces, ids = self.get_images_and_labels()
            
            if len(faces) == 0 or len(ids) == 0:
                return {
                    'success': False,
                    'faces_trained': 0,
                    'message': 'No face images found in dataset',
                    'error': 'Empty dataset'
                }
            
            print(f"\n [INFO] Training on {len(faces)} face samples...")
            self.recognizer.train(faces, np.array(ids))
            
            if not os.path.exists(self.trainer_dir):
                os.makedirs(self.trainer_dir)
                print(f"\n [INFO] Created trainer directory: {self.trainer_dir}")
            
            model_path = os.path.join(self.trainer_dir, 'trainer.yml')
            self.recognizer.write(model_path)
            
            unique_faces = len(np.unique(ids))
            
            message = f"{unique_faces} unique face(s) trained successfully"
            print(f"\n [INFO] {message}")
            
            return {
                'success': True,
                'faces_trained': unique_faces,
                'message': message
            }
            
        except Exception as e:
            error_msg = f"Training failed: {str(e)}"
            print(f"\n [ERROR] {error_msg}")
            return {
                'success': False,
                'faces_trained': 0,
                'message': error_msg,
                'error': str(e)
            }