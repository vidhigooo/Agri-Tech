"""
TTS Service using pyttsx3 for Text-to-Speech

This module handles:
- Loading the TTS engine at startup
- Converting text to speech
- Supporting multiple languages
"""
import pyttsx3
import tempfile
import os
import base64
from typing import Dict, Any
import io


# Global TTS engine instance (loaded once at startup)
_tts_engine = None


def initialize_tts() -> None:
    """
    Initialize the pyttsx3 TTS engine at startup
    
    pyttsx3 is a cross-platform TTS library that works offline
    and supports multiple languages through system voices.
    
    Features:
    - Offline (no internet required)
    - Lightweight
    - Cross-platform (Windows, Mac, Linux)
    - Adjustable speech rate and volume
    """
    global _tts_engine
    
    print("Initializing TTS engine (pyttsx3)...")
    
    try:
        # Initialize pyttsx3 engine
        _tts_engine = pyttsx3.init()
        
        # Configure default properties
        _tts_engine.setProperty('rate', 150)  # Speed of speech (words per minute)
        _tts_engine.setProperty('volume', 0.9)  # Volume (0.0 to 1.0)
        
        # Get available voices
        voices = _tts_engine.getProperty('voices')
        print(f"✓ TTS engine initialized successfully")
        print(f"✓ Available voices: {len(voices)}")
        
        # Print some voice info for debugging
        for idx, voice in enumerate(voices[:3]):  # Show first 3 voices
            print(f"  Voice {idx}: {voice.name} ({voice.languages})")
        
    except Exception as e:
        print(f"ERROR initializing TTS engine: {e}")
        raise


def get_tts_engine():
    """Get the loaded TTS engine instance"""
    if _tts_engine is None:
        raise RuntimeError("TTS engine not initialized. Call initialize_tts() first.")
    return _tts_engine


def select_voice_for_language(engine, language: str):
    """
    Select appropriate voice based on language code
    
    Args:
        engine: pyttsx3 engine instance
        language: Language code (en, hi, mr, etc.)
    """
    voices = engine.getProperty('voices')
    
    # Language to voice mapping (common patterns)
    language_patterns = {
        'en': ['english', 'en_', 'en-'],
        'hi': ['hindi', 'hi_', 'hi-'],
        'mr': ['marathi', 'mr_', 'mr-'],
        'es': ['spanish', 'es_', 'es-'],
        'fr': ['french', 'fr_', 'fr-'],
        'de': ['german', 'de_', 'de-'],
        'it': ['italian', 'it_', 'it-'],
        'pt': ['portuguese', 'pt_', 'pt-'],
    }
    
    patterns = language_patterns.get(language.lower(), [])
    
    # Try to find matching voice
    for voice in voices:
        voice_name_lower = voice.name.lower()
        voice_langs = str(voice.languages).lower() if voice.languages else ""
        
        for pattern in patterns:
            if pattern in voice_name_lower or pattern in voice_langs:
                engine.setProperty('voice', voice.id)
                return voice.name
    
    # If no match found, use first voice (usually default)
    if voices:
        engine.setProperty('voice', voices[0].id)
        return voices[0].name
    
    return "default"


async def text_to_speech(text: str, language: str = "en") -> Dict[str, Any]:
    """
    Convert text to speech using pyttsx3
    
    Args:
        text: Text to convert to speech
        language: Language code (en, hi, mr, es, fr, etc.)
    
    Returns:
        Dictionary with TTS results:
        {
            "success": bool,
            "audio_base64": str (base64 encoded WAV),
            "format": str,
            "language": str,
            "error": str or None
        }
    """
    try:
        engine = get_tts_engine()
        
        # Select appropriate voice for language
        selected_voice = select_voice_for_language(engine, language)
        print(f"Using voice: {selected_voice} for language: {language}")
        
        # Create temporary file for audio output
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
            temp_audio_path = temp_audio.name
        
        try:
            # Generate speech and save to file
            engine.save_to_file(text, temp_audio_path)
            engine.runAndWait()
            
            # Read generated audio file
            with open(temp_audio_path, 'rb') as audio_file:
                audio_data = audio_file.read()
            
            # Encode to base64
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            return {
                "success": True,
                "audio_base64": audio_base64,
                "format": "wav",
                "language": language,
                "error": None
            }
        
        finally:
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                try:
                    os.unlink(temp_audio_path)
                except:
                    pass  # Ignore cleanup errors
    
    except Exception as e:
        return {
            "success": False,
            "audio_base64": None,
            "format": None,
            "language": None,
            "error": str(e)
        }
