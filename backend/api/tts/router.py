"""
FastAPI Router for Text-to-Speech Endpoints

Provides API endpoints for converting text to speech using pyttsx3
"""
from fastapi import APIRouter
from .service import text_to_speech
from .schemas import TTSRequest, TTSResponse


# Create router for TTS endpoints
router = APIRouter(
    prefix="/tts",
    tags=["Text-to-Speech"]
)


@router.post("/speak", response_model=TTSResponse)
async def text_to_speech_endpoint(request: TTSRequest):
    """
    Convert text to speech using pyttsx3
    
    **Input**: JSON with text and language code
    
    **Output**: Base64-encoded WAV audio
    
    **Supported Languages**:
    Depends on system voices installed. Common languages:
    - English (en)
    - Hindi (hi) - if Hindi voice pack installed
    - Spanish (es)
    - French (fr)
    - German (de)
    - And more based on OS voice packages
    
    **Example Request**:
    ```json
    {
        "text": "Hello, how are you?",
        "language": "en"
    }
    ```
    
    **Example Response**:
    ```json
    {
        "success": true,
        "audio_base64": "UklGRiQAAABXQVZF...",
        "format": "wav",
        "language": "en",
        "error": null
    }
    ```
    """
    # Validate text length
    if len(request.text) > 5000:
        return TTSResponse(
            success=False,
            audio_base64="",
            format="wav",
            language=request.language,
            error="Text too long. Maximum 5000 characters."
        )
    
    # Validate text is not empty
    if not request.text.strip():
        return TTSResponse(
            success=False,
            audio_base64="",
            format="wav",
            language=request.language,
            error="Text cannot be empty."
        )
    
    try:
        # Perform text-to-speech conversion
        result = await text_to_speech(request.text, request.language)
        
        return TTSResponse(**result)
    
    except Exception as e:
        return TTSResponse(
            success=False,
            audio_base64="",
            format="wav",
            language=request.language,
            error=f"TTS conversion failed: {str(e)}"
        )
