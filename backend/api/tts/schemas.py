"""
Pydantic schemas for Text-to-Speech API
"""
from pydantic import BaseModel, Field
from typing import Optional


class TTSRequest(BaseModel):
    """Request schema for text-to-speech conversion"""
    text: str = Field(..., description="Text to convert to speech", min_length=1)
    language: str = Field(default="en", description="Language code (en, hi, mr, etc.)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "Hello, this is a sample text to convert to speech.",
                "language": "en"
            }
        }


class TTSResponse(BaseModel):
    """Response schema for text-to-speech conversion"""
    success: bool
    audio_base64: Optional[str] = None
    format: Optional[str] = None
    language: Optional[str] = None
    error: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "audio_base64": "UklGRiQAAABXQVZFZm10...",
                "format": "wav",
                "language": "en",
                "error": None
            }
        }
