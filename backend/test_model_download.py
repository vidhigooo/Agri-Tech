"""
Test script to verify model download functionality

This script tests the automatic download of the Gemma model from Hugging Face.
"""
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from api.llm.service import download_model_from_hf

def test_download():
    """Test the model download functionality"""
    print("=" * 80)
    print("TESTING MODEL DOWNLOAD FROM HUGGING FACE")
    print("=" * 80)
    print()
    
    # Set up model directory
    model_dir = os.path.join("ML", "Models")
    
    print(f"Target directory: {model_dir}")
    print()
    
    try:
        # Attempt to download model
        model_path = download_model_from_hf(model_dir)
        print()
        print("=" * 80)
        print("✓ SUCCESS!")
        print("=" * 80)
        print(f"Model available at: {model_path}")
        print(f"File size: {os.path.getsize(model_path) / (1024*1024):.2f} MB")
        return True
    except Exception as e:
        print()
        print("=" * 80)
        print("✗ FAILED!")
        print("=" * 80)
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = test_download()
    sys.exit(0 if success else 1)
