"""
Whisper Model Service for Speech-to-Text

This module handles:
- Loading the Whisper model at startup
- Audio file transcription
- Language detection
"""
import whisper
import tempfile
import os
from typing import Dict, Any


# Global model instance (loaded once at startup)
_whisper_model = None


def initialize_whisper(model_name: str = "base") -> None:
    """
    Initialize the Whisper model at startup
    
    Args:
        model_name: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
                   Default is 'base' for balance between speed and accuracy
    
    Available models:
        - tiny: Fastest, least accurate (~1GB RAM)
        - base: Good balance (~1GB RAM) - DEFAULT
        - small: Better accuracy (~2GB RAM)
        - medium: High accuracy (~5GB RAM)
        - large: Best accuracy (~10GB RAM)
    """
    global _whisper_model
    
    print(f"Loading Whisper model: {model_name}...")
    try:
        _whisper_model = whisper.load_model(model_name)
        print(f"✓ Whisper model '{model_name}' loaded successfully")
    except Exception as e:
        print(f"ERROR loading Whisper model: {e}")
        raise


def get_whisper_model():
    """Get the loaded Whisper model instance"""
    if _whisper_model is None:
        raise RuntimeError("Whisper model not initialized. Call initialize_whisper() first.")
    return _whisper_model


async def transcribe_audio(audio_data: bytes, filename: str) -> Dict[str, Any]:
    """
    Transcribe audio file using Whisper
    
    Args:
        audio_data: Audio file content as bytes
        filename: Original filename (for extension checking)
    
    Returns:
        Dictionary with transcription results:
        {
            "success": bool,
            "transcript": str,
            "language": str,
            "error": str or None
        }
    """
    try:
        model = get_whisper_model()
        
        # Create temporary file to store audio
        # Whisper expects a file path, not bytes directly
        file_extension = os.path.splitext(filename)[1] or '.mp3'
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_audio:
            temp_audio.write(audio_data)
            temp_audio_path = temp_audio.name
        
        try:
            # Transcribe using Whisper
            # fp16=False for CPU compatibility (set to True if using GPU)
            result = model.transcribe(temp_audio_path, fp16=False)
            
            return {
                "success": True,
                "transcript": result["text"].strip(),
                "language": result.get("language", "unknown"),
                "error": None
            }
        
        finally:
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
    
    except Exception as e:
        return {
            "success": False,
            "transcript": None,
            "language": None,
            "error": str(e)
        }
