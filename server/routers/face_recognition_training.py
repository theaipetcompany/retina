"""Facial recognition training router."""

import subprocess
import sys
from pathlib import Path
from typing import List

from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException

from server.schemas import FaceRecognitionTrainingResponse, StandaloneDemoResponse
from server.services import FaceRecognitionTrainingService
from server.dependencies import get_face_recognition_training_service

router = APIRouter(prefix="/face-recognition", tags=["face-recognition"])


@router.post("/train", response_model=FaceRecognitionTrainingResponse)
async def train_face_recognition(
    name: str = Form(...),
    files: List[UploadFile] = File(...),
    training_service: FaceRecognitionTrainingService = Depends(get_face_recognition_training_service)
) -> FaceRecognitionTrainingResponse:
    """
    Train facial recognition model with uploaded images.
    
    Upload multiple image files containing the person's face.
    The system will:
    1. Detect faces in each image
    2. Crop and save faces to dataset
    3. Train LBPH model
    4. Return downloadable trainer.yml URL
    """
    try:
        # Validate files
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        # Check file types
        for file in files:
            if not file.content_type or not file.content_type.startswith('image/'):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type: {file.filename}. Only image files are allowed."
                )
        
        result = await training_service.train_person(
            name=name,
            files=files
        )
        return FaceRecognitionTrainingResponse(**result)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/start-demo", response_model=StandaloneDemoResponse)
async def start_standalone_demo() -> StandaloneDemoResponse:
    """
    Launch the standalone face recognition demo.
    
    This starts the demo in a new terminal window with camera feed.
    The demo includes:
    - Real-time face recognition
    - YOLO object detection
    - Gesture-based face capture
    """
    try:
        # Get project root directory
        project_root = Path(__file__).parent.parent.parent
        
        # Activate venv and run demo command
        # Different paths for Windows vs Linux/Mac
        if sys.platform == "win32":
            venv_python = project_root / "venv" / "Scripts" / "python.exe"
        else:
            venv_python = project_root / "venv" / "bin" / "python"
        
        main_script = project_root / "core" / "main.py"
        
        # Command to run
        command = [
            str(venv_python),
            str(main_script),
            "--model=yolo11n_ncnn_model",
            "--source=usb0",
            "--resolution=1280x720"
        ]
        
        # Start in a new terminal window (Windows)
        if sys.platform == "win32":
            # Create a new console window
            subprocess.Popen(
                ["start", "cmd", "/k"] + command,
                shell=True,
                cwd=str(project_root)
            )
        else:
            # For Linux/Mac - detach process
            subprocess.Popen(
                command,
                cwd=str(project_root),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )
        
        return StandaloneDemoResponse(
            success=True,
            message="Standalone demo launched successfully in new window",
            command=" ".join([str(c) for c in command])
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to launch standalone demo: {str(e)}"
        )
