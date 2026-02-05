"""
Text-to-Speech (TTS) Module using pyttsx3

This module provides text-to-speech capabilities for multiple languages.
"""

from .service import initialize_tts, get_tts_engine
from .schemas import TTSRequest, TTSResponse

__all__ = ["initialize_tts", "get_tts_engine", "TTSRequest", "TTSResponse"]
