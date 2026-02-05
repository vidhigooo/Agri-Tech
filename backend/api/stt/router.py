"""
FastAPI Router for Speech-to-Text Endpoints

Provides API endpoints for audio transcription using Whisper
"""
from fastapi import APIRouter, File, UploadFile
from .service import transcribe_audio
from .schemas import TranscriptionResponse


# Create router for STT endpoints
router = APIRouter(
    prefix="/stt",
    tags=["Speech-to-Text"]
)


@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio_endpoint(
    audio: UploadFile = File(..., description="Audio file to transcribe (mp3, wav, m4a, etc.)")
):
    """
    Transcribe audio file to text using OpenAI Whisper
    
    **Accepts**: Audio files in common formats (mp3, wav, m4a, flac, etc.)
    
    **Returns**: JSON with transcription, detected language, and success status
    
    **Example Response**:
    ```json
    {
        "success": true,
        "transcript": "This is the transcribed text from the audio",
        "language": "en",
        "error": null
    }
    ```
    """
    # Validate file type (optional - Whisper supports many formats)
    allowed_extensions = {'.mp3', '.wav', '.m4a', '.flac', '.ogg', '.webm'}
    file_ext = audio.filename.lower().split('.')[-1] if '.' in audio.filename else ''
    
    if f'.{file_ext}' not in allowed_extensions:
        return TranscriptionResponse(
            success=False,
            transcript="",
            language=None,
            error=f"Unsupported file format: .{file_ext}. Allowed: {', '.join(allowed_extensions)}"
        )
    
    try:
        # Read audio file content
        audio_data = await audio.read()
        
        # Check file size (limit to 25MB for practical purposes)
        max_size_mb = 25
        if len(audio_data) > max_size_mb * 1024 * 1024:
            return TranscriptionResponse(
                success=False,
                transcript="",
                language=None,
                error=f"File too large. Maximum size: {max_size_mb}MB"
            )
        
        # Perform transcription
        result = await transcribe_audio(audio_data, audio.filename)
        
        return TranscriptionResponse(**result)
    
    except Exception as e:
        return TranscriptionResponse(
            success=False,
            transcript="",
            language=None,
            error=f"Transcription failed: {str(e)}"
        )
