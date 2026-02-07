"""
FastAPI Router for LLM Endpoints

Provides API endpoints for text generation using the Gemma model
Supports both direct text input and voice input (via STT)
"""
from fastapi import APIRouter, File, UploadFile, Form
from typing import Optional
import json

from .service import generate_response, create_chat_prompt
from .schemas import LLMTextRequest, LLMResponse
from ..stt.service import transcribe_audio


# Create router for LLM endpoints
router = APIRouter(
    prefix="/llm",
    tags=["Language Model"]
)


@router.post("/generate", response_model=LLMResponse)
async def generate_text_endpoint(
    text: Optional[str] = Form(None, description="Text input for the model"),
    audio: Optional[UploadFile] = File(None, description="Audio file to transcribe and process"),
    max_tokens: Optional[int] = Form(512, description="Maximum tokens to generate", ge=1, le=2048),
    temperature: Optional[float] = Form(0.7, description="Sampling temperature", ge=0.0, le=1.0),
    system_prompt: Optional[str] = Form(None, description="Optional system instructions"),
    session_id: Optional[str] = Form(None, description="Session ID for conversation context (512 token window)")
) -> LLMResponse:
    """
    Generate text response from LLM model
    
    **Accepts either**:
    - `text`: Direct text input (form field)
    - `audio`: Audio file for transcription (file upload)
    
    **Note**: Provide either text OR audio, not both
    
    **Returns**: JSON with generated text response
    
    **Example Response**:
    ```json
    {
        "success": true,
        "text": "Generated response from the model",
        "tokens_generated": 45,
        "finish_reason": "stop",
        "input_type": "text",
        "transcribed_text": null,
        "error": null
    }
    ```
    """
    
    # Handle audio validation - check if it's actually a file
    has_audio = audio is not None and hasattr(audio, 'filename') and audio.filename
    has_text = text is not None and text.strip()
    
    # Validate that exactly one input is provided
    if has_text and has_audio:
        return LLMResponse(
            success=False,
            text=None,
            tokens_generated=0,
            finish_reason=None,
            input_type="text",
            transcribed_text=None,
            error="Please provide either 'text' or 'audio', not both"
        )
    
    if not has_text and not has_audio:
        return LLMResponse(
            success=False,
            text=None,
            tokens_generated=0,
            finish_reason=None,
            input_type="text",
            transcribed_text=None,
            error="Please provide either 'text' or 'audio' input"
        )
    
    input_type = "text"
    transcribed_text = None
    user_input = None
    
    try:
        # Process audio input if provided
        if has_audio:
            input_type = "voice"
            
            # Validate audio file type
            allowed_extensions = {'.mp3', '.wav', '.m4a', '.flac', '.ogg', '.webm'}
            file_ext = audio.filename.lower().split('.')[-1] if '.' in audio.filename else ''
            
            if f'.{file_ext}' not in allowed_extensions:
                return LLMResponse(
                    success=False,
                    text=None,
                    tokens_generated=0,
                    finish_reason=None,
                    input_type="voice",
                    transcribed_text=None,
                    error=f"Unsupported audio format: .{file_ext}. Allowed: {', '.join(allowed_extensions)}"
                )
            
            # Read audio content
            audio_content = await audio.read()
            
            # Transcribe audio to text
            transcription_result = await transcribe_audio(audio_content, audio.filename)
            
            if not transcription_result["success"]:
                return LLMResponse(
                    success=False,
                    text=None,
                    tokens_generated=0,
                    finish_reason=None,
                    input_type=input_type,
                    transcribed_text=None,
                    error=f"Transcription failed: {transcription_result.get('error', 'Unknown error')}"
                )
            
            transcribed_text = transcription_result["transcript"]
            user_input = transcribed_text
        else:
            # Use direct text input
            user_input = text
        
        # Generate response from LLM (with conversation context if session_id provided)
        result = generate_response(
            prompt=user_input,  # Pass raw user input, context handled in service
            max_tokens=max_tokens,
            temperature=temperature,
            session_id=session_id,  # Enable conversation context
            system_prompt=system_prompt  # Pass system instructions
        )
        
        if not result["success"]:
            return LLMResponse(
                success=False,
                text=None,
                tokens_generated=0,
                finish_reason=None,
                input_type=input_type,
                transcribed_text=transcribed_text,
                error=result.get("error", "Generation failed")
            )
        
        # Return successful response
        return LLMResponse(
            success=True,
            text=result["text"],
            tokens_generated=result["tokens_generated"],
            finish_reason=result["finish_reason"],
            input_type=input_type,
            transcribed_text=transcribed_text,
            error=None
        )
        
    except Exception as e:
        return LLMResponse(
            success=False,
            text=None,
            tokens_generated=0,
            finish_reason=None,
            input_type=input_type,
            transcribed_text=transcribed_text,
            error=f"Unexpected error: {str(e)}"
        )


@router.post("/generate-text", response_model=LLMResponse)
async def generate_from_text_only(request: LLMTextRequest):
    """
    Generate text response from LLM model (text-only input)
    
    **Accepts**: JSON body with text input
    
    **Returns**: JSON with generated text response
    
    **Example Request**:
    ```json
    {
        "text": "What is photosynthesis?",
        "max_tokens": 256,
        "temperature": 0.7,
        "system_prompt": "You are a helpful agricultural assistant."
    }
    ```
    """
    try:
        # Generate response from LLM (with conversation context if session_id provided)
        result = generate_response(
            prompt=request.text,  # Pass raw user input, context handled in service
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            session_id=request.session_id,  # Enable conversation context
            system_prompt=request.system_prompt  # Pass system instructions
        )
        
        if not result["success"]:
            return LLMResponse(
                success=False,
                text=None,
                tokens_generated=0,
                finish_reason=None,
                input_type="text",
                transcribed_text=None,
                error=result.get("error", "Generation failed")
            )
        
        # Return successful response
        return LLMResponse(
            success=True,
            text=result["text"],
            tokens_generated=result["tokens_generated"],
            finish_reason=result["finish_reason"],
            input_type="text",
            transcribed_text=None,
            error=None
        )
        
    except Exception as e:
        return LLMResponse(
            success=False,
            text=None,
            tokens_generated=0,
            finish_reason=None,
            input_type="text",
            transcribed_text=None,
            error=f"Unexpected error: {str(e)}"
        )
