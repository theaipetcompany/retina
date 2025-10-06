import logging
import os
import shutil
from datetime import datetime
from typing import Dict, Any, List

import cv2
import numpy as np
from fastapi import HTTPException, UploadFile

from engines.FacialRecognition.face_trainer import FaceTrainer


class FaceRecognitionTrainingService:
    def __init__(
        self,
        logger: logging.Logger,
        dataset_dir: str = 'engines/FacialRecognition/dataset',
        trainer_dir: str = 'engines/FacialRecognition/trainer',
        static_dir: str = 'server/static/trainers'
    ):
        self.logger = logger
        self.dataset_dir = dataset_dir
        self.trainer_dir = trainer_dir
        self.static_dir = static_dir
        
        # Initialize face detector for cropping
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_detector = cv2.CascadeClassifier(cascade_path)
        
        # Ensure directories exist
        os.makedirs(self.dataset_dir, exist_ok=True)
        os.makedirs(self.trainer_dir, exist_ok=True)
        os.makedirs(self.static_dir, exist_ok=True)
        
        # Initialize ID mapping file
        self.id_mapping_file = os.path.join(self.trainer_dir, 'id_mapping.txt')
    
    def _get_next_person_id(self) -> int:
        """Get the next available person ID."""
        if not os.path.exists(self.id_mapping_file):
            return 1
        
        with open(self.id_mapping_file, 'r') as f:
            lines = f.readlines()
            if lines:
                # Get the highest ID and increment
                max_id = max(int(line.split(',')[0]) for line in lines if line.strip())
                return max_id + 1
        return 1
    
    def _save_id_mapping(self, person_id: int, name: str) -> None:
        """Save person ID to name mapping."""
        with open(self.id_mapping_file, 'a') as f:
            f.write(f"{person_id},{name}\n")
        self.logger.info(f"Saved ID mapping: {person_id} -> {name}")
    
    async def _read_upload_file(self, upload_file: UploadFile) -> np.ndarray:
        """Read UploadFile and convert to OpenCV image."""
        try:
            # Read file contents
            contents = await upload_file.read()
            
            # Convert to numpy array
            img_array = np.frombuffer(contents, dtype=np.uint8)
            
            # Decode image
            img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
            
            if img is None:
                raise ValueError(f"Failed to decode image: {upload_file.filename}")
            
            return img
        except Exception as e:
            self.logger.error(f"Failed to read upload file {upload_file.filename}: {e}")
            raise HTTPException(
                status_code=400,
                detail=f"Invalid image file {upload_file.filename}: {str(e)}"
            )
    
    def _detect_and_crop_faces(self, image: np.ndarray) -> List[np.ndarray]:
        """Detect and crop faces from an image."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_detector.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        cropped_faces = []
        for (x, y, w, h) in faces:
            face = gray[y:y+h, x:x+w]
            cropped_faces.append(face)
        
        return cropped_faces
    
    def _save_face_to_dataset(self, face: np.ndarray, person_id: int, index: int) -> str:
        """Save a cropped face to the dataset directory."""
        filename = f"User.{person_id}.{index}.jpg"
        filepath = os.path.join(self.dataset_dir, filename)
        cv2.imwrite(filepath, face)
        return filepath
    
    def _copy_trainer_to_static(self) -> str:
        """Copy trainer.yml to static directory and return URL."""
        source = os.path.join(self.trainer_dir, 'trainer.yml')
        
        if not os.path.exists(source):
            raise FileNotFoundError("trainer.yml not found after training")
        
        # Create timestamped filename to avoid conflicts
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        destination_filename = f"trainer_{timestamp}.yml"
        destination = os.path.join(self.static_dir, destination_filename)
        
        shutil.copy2(source, destination)
        self.logger.info(f"Copied trainer.yml to {destination}")
        
        # Return URL path (relative to server root)
        return f"/static/trainers/{destination_filename}"
    
    async def train_person(self, name: str, files: List[UploadFile]) -> Dict[str, Any]:
        """
        Complete ETL pipeline for training facial recognition.
        
        Args:
            name: Person's name
            files: List of uploaded image files
            
        Returns:
            Dictionary with training results and trainer URL
        """
        try:
            self.logger.info(f"Starting training pipeline for: {name}")
            self.logger.info(f"Received {len(files)} image files")
            
            # Step 1: Get next person ID
            person_id = self._get_next_person_id()
            self.logger.info(f"Assigned person ID: {person_id}")
            
            # Step 2: Process images - detect and crop faces
            total_faces = 0
            face_count = 0
            
            for img_idx, upload_file in enumerate(files):
                try:
                    # Read and decode uploaded file
                    img = await self._read_upload_file(upload_file)
                    
                    # Detect and crop faces
                    cropped_faces = self._detect_and_crop_faces(img)
                    
                    if not cropped_faces:
                        self.logger.warning(
                            f"No faces detected in {upload_file.filename}"
                        )
                        continue
                    
                    # Save each detected face
                    for face in cropped_faces:
                        self._save_face_to_dataset(face, person_id, face_count)
                        face_count += 1
                        total_faces += 1
                    
                    self.logger.info(
                        f"{upload_file.filename}: Detected and saved {len(cropped_faces)} face(s)"
                    )
                    
                except Exception as e:
                    self.logger.error(f"Error processing {upload_file.filename}: {e}")
                    continue
            
            if total_faces == 0:
                return {
                    'success': False,
                    'trainer_url': None,
                    'person_id': None,
                    'faces_detected': 0,
                    'faces_trained': 0,
                    'message': 'No faces detected in any of the provided images'
                }
            
            self.logger.info(f"Total faces detected and saved: {total_faces}")
            
            # Step 3: Save ID mapping
            self._save_id_mapping(person_id, name)
            
            # Step 4: Train the model
            self.logger.info("Starting model training...")
            trainer = FaceTrainer(
                dataset_dir=self.dataset_dir,
                trainer_dir=self.trainer_dir
            )
            training_result = trainer.train()
            
            if not training_result.get('success', False):
                return {
                    'success': False,
                    'trainer_url': None,
                    'person_id': person_id,
                    'faces_detected': total_faces,
                    'faces_trained': 0,
                    'message': f"Training failed: {training_result.get('message', 'Unknown error')}"
                }
            
            # Step 5: Copy trainer.yml to static directory
            trainer_url = self._copy_trainer_to_static()
            
            self.logger.info(f"Training completed successfully. Trainer URL: {trainer_url}")
            
            return {
                'success': True,
                'trainer_url': trainer_url,
                'person_id': person_id,
                'faces_detected': total_faces,
                'faces_trained': training_result.get('faces_trained', 0),
                'message': f"Successfully trained {name} with {total_faces} face samples"
            }
            
        except Exception as e:
            self.logger.error(f"Training pipeline failed: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Training pipeline failed: {str(e)}"
            )
