"""
LLM Model Service using llama-cpp-python

This module handles:
- Loading the Gemma model at startup
- Text generation from prompts
- Offline inference
"""
from llama_cpp import Llama
from typing import Dict, Any, Optional
import os


# Global model instance (loaded once at startup)
_llm_model = None


def initialize_llm(model_path: str, n_ctx: int = 2048, n_threads: int = 4) -> None:
    """
    Initialize the LLM model at startup
    
    Args:
        model_path: Path to the GGUF model file
        n_ctx: Context window size (default: 2048)
        n_threads: Number of CPU threads to use (default: 4)
    """
    global _llm_model
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    print(f"Loading LLM model from: {model_path}...")
    try:
        _llm_model = Llama(
            model_path=model_path,
            n_ctx=n_ctx,
            n_threads=n_threads,
            n_gpu_layers=0,  # CPU only, change to >0 if you have GPU support
            verbose=False
        )
        print(f"✓ LLM model loaded successfully")
    except Exception as e:
        print(f"ERROR loading LLM model: {e}")
        raise


def get_llm_model():
    """Get the loaded LLM model instance"""
    if _llm_model is None:
        raise RuntimeError("LLM model not initialized. Call initialize_llm() first.")
    return _llm_model


def generate_response(
    prompt: str,
    max_tokens: int = 512,
    temperature: float = 0.7,
    top_p: float = 0.9,
    stop: Optional[list] = None
) -> Dict[str, Any]:
    """
    Generate a response from the LLM model
    
    Args:
        prompt: Input text prompt
        max_tokens: Maximum number of tokens to generate
        temperature: Sampling temperature (0.0 to 1.0)
        top_p: Nucleus sampling parameter
        stop: List of stop sequences
        
    Returns:
        Dictionary containing:
            - text: Generated response text
            - tokens_generated: Number of tokens generated
            - finish_reason: Reason for completion ('stop' or 'length')
    """
    model = get_llm_model()
    
    try:
        # Generate response
        output = model(
            prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            stop=stop or ["</s>", "User:", "Human:"],
            echo=False
        )
        
        # Extract response text
        response_text = output['choices'][0]['text'].strip()
        finish_reason = output['choices'][0]['finish_reason']
        
        return {
            "success": True,
            "text": response_text,
            "tokens_generated": len(output['choices'][0]['text'].split()),
            "finish_reason": finish_reason,
            "error": None
        }
        
    except Exception as e:
        print(f"Error generating response: {e}")
        return {
            "success": False,
            "text": None,
            "tokens_generated": 0,
            "finish_reason": None,
            "error": str(e)
        }


def create_chat_prompt(user_message: str, system_prompt: Optional[str] = None) -> str:
    """
    Create a formatted chat prompt for the Gemma model
    
    Args:
        user_message: The user's input message
        system_prompt: Optional system instructions
        
    Returns:
        Formatted prompt string
    """
    if system_prompt:
        prompt = f"""<start_of_turn>system
{system_prompt}<end_of_turn>
<start_of_turn>user
{user_message}<end_of_turn>
<start_of_turn>model
"""
    else:
        prompt = f"""<start_of_turn>user
{user_message}<end_of_turn>
<start_of_turn>model
"""
    
    return prompt
