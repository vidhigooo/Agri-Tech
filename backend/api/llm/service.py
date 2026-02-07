"""
LLM Model Service using llama-cpp-python

This module handles:
- Downloading the Gemma model from Hugging Face if not present
- Loading the Gemma model at startup
- Text generation from prompts
- Maintaining conversation context (last 512 tokens)
- Offline inference
"""
from llama_cpp import Llama
from typing import Dict, Any, Optional, List
import os
from huggingface_hub import hf_hub_download
from collections import defaultdict


# Global model instance (loaded once at startup)
_llm_model = None

# Conversation history storage: session_id -> list of messages
_conversation_history: Dict[str, List[Dict[str, str]]] = defaultdict(list)

# Context window limit (in tokens, approximate)
CONTEXT_WINDOW_TOKENS = 512

# Hugging Face model configuration
HF_REPO_ID = "Jiten1024/gemma-3-agritech-gguf"
HF_MODEL_FILENAME = "gemma-3-270m-it.Q4_K_M.gguf"

# Default system prompt with famous city-crop associations
DEFAULT_SYSTEM_PROMPT = """You are a helpful agricultural assistant for Indian farmers. Answer questions about farming, crops, diseases, and best practices. Respond in the same language as the question.

IMPORTANT: When discussing cities, always mention their famous agricultural products:

Maharashtra:
- Nashik: Famous for grapes, onions, and pomegranates
- Nagpur: Orange city of India
- Pune: Sugarcane and vegetables
- Kolhapur: Sugarcane and turmeric
- Solapur: Pomegranates and pulses

Gujarat:
- Anand: Milk capital (dairy products)
- Surat: Diamonds and textiles, but also vegetables
- Vadodara: Cotton and tobacco
- Junagadh: Peanuts and mangoes

Karnataka:
- Bengaluru: Silk and floriculture
- Mysuru: Sandalwood and silk
- Mangalore: Cashews and coconuts
- Hubli-Dharwad: Cotton and chili

Tamil Nadu:
- Coimbatore: Cotton and vegetables
- Ooty: Tea, potatoes, and carrots
- Salem: Mangoes and tamarind
- Madurai: Jasmine flowers

Kerala:
- Wayanad: Coffee, pepper, and cardamom
- Munnar: Tea plantations
- Alappuzha: Rice and coconuts
- Kozhikode: Spices and coconuts

Punjab & Haryana:
- Ludhiana: Wheat and rice
- Amritsar: Wheat and basmati rice
- Karnal: Rice and wheat (basmati)
- Panipat: Wheat and mustard

Uttar Pradesh:
- Lucknow: Mangoes (Dussehri)
- Varanasi: Betel leaves and vegetables
- Meerut: Sugarcane and wheat
- Agra: Potatoes and vegetables

Rajasthan:
- Jaipur: Pearl millet and mustard
- Jodhpur: Guar and bajra
- Kota: Soybean and coriander
- Udaipur: Maize and wheat

West Bengal:
- Darjeeling: Tea
- Malda: Mangoes (Fazli)
- Krishnanagar: Rice and jute
- Hooghly: Potatoes and rice

Andhra Pradesh & Telangana:
- Hyderabad: Rice and millets
- Guntur: Chili peppers (red chilies)
- Vijayawada: Mangoes and rice
- Warangal: Cotton and turmeric

Other States:
- Alphonso Mango Belt: Ratnagiri, Devgad (Maharashtra), Goa
- Shimla: Apples
- Kashmir: Apples, saffron, and walnuts
- Imphal (Manipur): Black rice and organic vegetables
- Sikkim: Organic farming state - cardamom, ginger
- Meghalaya: Lakadong turmeric (highest curcumin)
- Assam: Tea and rice

When farmers ask about crops for their region, reference these famous associations and explain why these crops thrive there."""


def download_model_from_hf(model_dir: str) -> str:
    """
    Download the Gemma model from Hugging Face if not present locally
    
    Args:
        model_dir: Directory where the model should be stored
        
    Returns:
        Path to the downloaded model file
    """
    model_path = os.path.join(model_dir, HF_MODEL_FILENAME)
    
    # Check if model already exists
    if os.path.exists(model_path):
        print(f"✓ Model already exists at: {model_path}")
        return model_path
    
    # Create model directory if it doesn't exist
    os.makedirs(model_dir, exist_ok=True)
    
    print(f"Downloading Gemma model from Hugging Face...")
    print(f"Repository: {HF_REPO_ID}")
    print(f"File: {HF_MODEL_FILENAME}")
    print("This may take a few minutes depending on your internet connection...")
    
    try:
        # Download from Hugging Face Hub
        downloaded_path = hf_hub_download(
            repo_id=HF_REPO_ID,
            filename=HF_MODEL_FILENAME,
            local_dir=model_dir,
            local_dir_use_symlinks=False
        )
        print(f"✓ Model downloaded successfully to: {downloaded_path}")
        return downloaded_path
    except Exception as e:
        print(f"ERROR downloading model from Hugging Face: {e}")
        print(f"Please ensure you have internet connection and the repository is accessible.")
        raise


def initialize_llm(model_path: str, n_ctx: int = 2048, n_threads: int = 4) -> None:
    """
    Initialize the LLM model at startup
    
    Downloads the model from Hugging Face if not present, then loads it.
    
    Args:
        model_path: Path to the GGUF model file
        n_ctx: Context window size (default: 2048)
        n_threads: Number of CPU threads to use (default: 4)
    """
    global _llm_model
    
    # Download model if not present
    if not os.path.exists(model_path):
        print(f"Model not found at: {model_path}")
        model_dir = os.path.dirname(model_path)
        try:
            model_path = download_model_from_hf(model_dir)
        except Exception as e:
            print(f"Failed to download model: {e}")
            raise
    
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


def estimate_tokens(text: str) -> int:
    """
    Estimate the number of tokens in a text
    
    Simple approximation: ~4 characters per token for English,
    ~2 characters per token for Hindi and other languages
    
    Args:
        text: Input text
        
    Returns:
        Estimated token count
    """
    # Check if text contains non-ASCII characters (likely Hindi or other languages)
    if any(ord(char) > 127 for char in text):
        return len(text) // 2  # ~2 chars per token for non-English
    return len(text) // 4  # ~4 chars per token for English


def trim_conversation_history(
    messages: List[Dict[str, str]], 
    max_tokens: int = CONTEXT_WINDOW_TOKENS
) -> List[Dict[str, str]]:
    """
    Trim conversation history to fit within token limit
    
    Keeps the most recent messages that fit within the token budget.
    Always keeps at least the last user message.
    
    Args:
        messages: List of message dicts with 'role' and 'content'
        max_tokens: Maximum tokens to keep
        
    Returns:
        Trimmed list of messages
    """
    if not messages:
        return []
    
    # Calculate tokens for each message
    message_tokens = [estimate_tokens(msg['content']) for msg in messages]
    
    # Always keep at least the last message
    if len(messages) == 1:
        return messages
    
    # Build trimmed history from most recent messages
    trimmed = []
    total_tokens = 0
    
    for msg, tokens in zip(reversed(messages), reversed(message_tokens)):
        if total_tokens + tokens <= max_tokens:
            trimmed.insert(0, msg)
            total_tokens += tokens
        else:
            break
    
    return trimmed if trimmed else [messages[-1]]  # At least keep last message


def add_to_conversation(session_id: str, role: str, content: str) -> None:
    """
    Add a message to the conversation history
    
    Args:
        session_id: Unique session identifier (can be user ID, IP, or custom ID)
        role: Message role ('user' or 'assistant')
        content: Message content
    """
    global _conversation_history
    
    _conversation_history[session_id].append({
        'role': role,
        'content': content
    })


def get_conversation_context(session_id: str) -> List[Dict[str, str]]:
    """
    Get the trimmed conversation history for a session
    
    Args:
        session_id: Unique session identifier
        
    Returns:
        List of messages within token limit
    """
    global _conversation_history
    
    history = _conversation_history.get(session_id, [])
    return trim_conversation_history(history, CONTEXT_WINDOW_TOKENS)


def clear_conversation(session_id: str) -> None:
    """
    Clear conversation history for a session
    
    Args:
        session_id: Unique session identifier
    """
    global _conversation_history
    
    if session_id in _conversation_history:
        del _conversation_history[session_id]


def generate_response(
    prompt: str,
    max_tokens: int = 512,
    temperature: float = 0.7,
    top_p: float = 0.9,
    stop: Optional[list] = None,
    session_id: Optional[str] = None,
    system_prompt: Optional[str] = None
) -> Dict[str, Any]:
    """
    Generate a response from the LLM model with conversation context
    
    Args:
        prompt: Input text prompt (current user message)
        max_tokens: Maximum tokens to generate
        temperature: Sampling temperature (0.0 to 1.0)
        top_p: Nucleus sampling parameter
        stop: List of stop sequences
        session_id: Optional session ID for maintaining conversation context
        system_prompt: Optional system instructions (uses DEFAULT_SYSTEM_PROMPT if None)
        
    Returns:
        Dictionary containing:
            - text: Generated response text
            - tokens_generated: Number of tokens generated
            - finish_reason: Reason for completion ('stop' or 'length')
            - context_used: Whether conversation context was used
    """
    model = get_llm_model()
    
    # Use default system prompt if none provided
    if system_prompt is None:
        system_prompt = DEFAULT_SYSTEM_PROMPT
    
    try:
        # If session_id is provided, use conversation context
        context_used = False
        if session_id:
            # Add current user message
            add_to_conversation(session_id, 'user', prompt)
            
            # Get conversation history
            history = get_conversation_context(session_id)
            
            # Build prompt with conversation context
            if len(history) > 1:  # Has previous context
                context_used = True
                # Add system prompt at the beginning if this is a new conversation
                conversation_prompt = f"<start_of_turn>system\n{system_prompt}<end_of_turn>\n"
                for msg in history:
                    if msg['role'] == 'user':
                        conversation_prompt += f"<start_of_turn>user\n{msg['content']}<end_of_turn>\n"
                    else:
                        conversation_prompt += f"<start_of_turn>model\n{msg['content']}<end_of_turn>\n"
                conversation_prompt += "<start_of_turn>model\n"
                full_prompt = conversation_prompt
            else:
                # First message in conversation
                full_prompt = f"<start_of_turn>system\n{system_prompt}<end_of_turn>\n<start_of_turn>user\n{prompt}<end_of_turn>\n<start_of_turn>model\n"
        else:
            # No session ID, use stateless prompt with system instructions
            full_prompt = f"<start_of_turn>system\n{system_prompt}<end_of_turn>\n<start_of_turn>user\n{prompt}<end_of_turn>\n<start_of_turn>model\n"
        
        # Generate response
        output = model(
            full_prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=top_p,
            stop=stop or ["</s>", "<end_of_turn>", "User:", "Human:"],
            echo=False
        )
        
        # Extract response text
        response_text = output['choices'][0]['text'].strip()
        finish_reason = output['choices'][0]['finish_reason']
        
        # Add assistant response to history
        if session_id:
            add_to_conversation(session_id, 'assistant', response_text)
        
        return {
            "success": True,
            "text": response_text,
            "tokens_generated": len(output['choices'][0]['text'].split()),
            "finish_reason": finish_reason,
            "context_used": context_used,
            "error": None
        }
        
    except Exception as e:
        print(f"Error generating response: {e}")
        return {
            "success": False,
            "text": None,
            "tokens_generated": 0,
            "finish_reason": None,
            "context_used": False,
            "error": str(e)
        }


def create_chat_prompt(
    user_message: str, 
    system_prompt: Optional[str] = None,
    session_id: Optional[str] = None
) -> str:
    """
    Create a formatted chat prompt for the Gemma model
    
    This function is kept for backward compatibility but now supports
    conversation context through session_id.
    
    Args:
        user_message: The user's input message
        system_prompt: Optional system instructions (uses DEFAULT_SYSTEM_PROMPT if None)
        session_id: Optional session ID for conversation context
        
    Returns:
        Formatted prompt string
    """
    # If session_id provided, context will be handled in generate_response
    # This creates a basic prompt for compatibility
    
    # Use default system prompt if none provided
    if system_prompt is None:
        system_prompt = DEFAULT_SYSTEM_PROMPT
    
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
