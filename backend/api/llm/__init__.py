"""
LLM (Large Language Model) Module

This module provides offline language model inference using llama-cpp-python
"""
from .service import initialize_llm, get_llm_model

__all__ = ["initialize_llm", "get_llm_model"]
