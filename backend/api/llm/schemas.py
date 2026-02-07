"""
Pydantic models for LLM API request/response validation
"""
from pydantic import BaseModel, Field
from typing import Optional


class LLMTextRequest(BaseModel):
    """
    Request schema for text-only input to LLM
    
    Fields:
        text: The input text/prompt
        max_tokens: Maximum tokens to generate (optional)
        temperature: Sampling temperature 0.0-1.0 (optional)
        system_prompt: Optional system instructions
        session_id: Optional session ID for conversation context (512 token window)
    """
    text: str = Field(..., description="Input text or prompt")
    max_tokens: Optional[int] = Field(512, description="Maximum tokens to generate", ge=1, le=2048)
    temperature: Optional[float] = Field(0.7, description="Sampling temperature", ge=0.0, le=1.0)
    system_prompt: Optional[str] = Field(None, description="Optional system instructions")
    session_id: Optional[str] = Field(None, description="Session ID for maintaining conversation context")


class LLMResponse(BaseModel):
    """
    Standard JSON response schema for LLM generation
    
    Fields:
        success: Whether the generation was successful
        text: Generated response text
        tokens_generated: Number of tokens generated
        finish_reason: Completion reason ('stop' or 'length')
        input_type: Type of input ('text' or 'voice')
        transcribed_text: Original transcribed text if input was voice
        error: Error message if generation failed
    """
    success: bool
    text: Optional[str] = None
    tokens_generated: Optional[int] = None
    finish_reason: Optional[str] = None
    input_type: str
    transcribed_text: Optional[str] = None
    error: Optional[str] = None
