"""
Speech-to-Text (STT) Module using OpenAI Whisper

This module provides audio transcription capabilities using OpenAI's Whisper model.
"""

from .service import initialize_whisper, get_whisper_model
from .schemas import TranscriptionResponse

__all__ = ["initialize_whisper", "get_whisper_model", "TranscriptionResponse"]
