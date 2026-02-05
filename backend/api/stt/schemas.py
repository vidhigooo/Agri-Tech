"""
Pydantic schemas for Speech-to-Text API responses
"""
from pydantic import BaseModel
from typing import Optional


class TranscriptionResponse(BaseModel):
    """Response schema for audio transcription"""
    success: bool
    transcript: Optional[str] = None
    language: Optional[str] = None
    error: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "transcript": "This is a sample transcription of the audio.",
                "language": "en",
                "error": None
            }
        }
