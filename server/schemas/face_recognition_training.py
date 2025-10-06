"""Schema models for facial recognition training."""

from pydantic import BaseModel


class FaceRecognitionTrainingResponse(BaseModel):
    """Response model for facial recognition training."""
    
    success: bool
    trainer_url: str | None = None
    person_id: int | None = None
    faces_detected: int = 0
    faces_trained: int = 0
    message: str


class StandaloneDemoResponse(BaseModel):
    """Response model for standalone demo launch."""
    
    success: bool
    message: str
    command: str