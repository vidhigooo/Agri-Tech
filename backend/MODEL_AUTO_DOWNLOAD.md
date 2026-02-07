# Automatic Model Download from Hugging Face

## Overview

The Gemma LLM model (`gemma-3-270m-it.Q4_K_M.gguf`) is automatically downloaded from Hugging Face when the server starts if it's not present locally. This ensures users don't need to manually download large model files.

## How It Works

### 1. **Automatic Download on Server Startup**

When you start the FastAPI server with `python run_server.py`, the system:

1. Checks if the model exists at `backend/ML/Models/gemma-3-270m-it.Q4_K_M.gguf`
2. If not found, automatically downloads it from Hugging Face
3. Saves it to the `ML/Models/` directory
4. Loads the model for inference

### 2. **Hugging Face Repository**

- **Repository**: `Jiten1024/gemma-3-agritech-gguf`
- **Model File**: `gemma-3-270m-it.Q4_K_M.gguf`
- **Size**: ~241 MB
- **Link**: https://huggingface.co/Jiten1024/gemma-3-agritech-gguf

### 3. **First-Time Setup**

On first run, you'll see:

```
Model not found at: ML\Models\gemma-3-270m-it.Q4_K_M.gguf
Downloading Gemma model from Hugging Face...
Repository: Jiten1024/gemma-3-agritech-gguf
File: gemma-3-270m-it.Q4_K_M.gguf
This may take a few minutes depending on your internet connection...
✓ Model downloaded successfully to: ML\Models\gemma-3-270m-it.Q4_K_M.gguf
Loading LLM model from: ML\Models\gemma-3-270m-it.Q4_K_M.gguf...
✓ LLM model loaded successfully
```

## Requirements

The automatic download requires the `huggingface-hub` package, which is included in `requirements.txt`:

```bash
pip install huggingface-hub
```

## Testing the Download

You can test the download functionality independently:

```bash
cd backend
python test_model_download.py
```

This will:

- Download the model if not present
- Verify the download was successful
- Display the model file size

## Git Ignore

The model files are excluded from Git to avoid committing large binary files:

- `*.gguf` files are in `.gitignore`
- The entire `ML/Models/` directory is ignored
- Only the download code is tracked in version control

## Troubleshooting

### Download Fails

If the download fails:

1. **Check Internet Connection**: Ensure you have a stable internet connection
2. **Check Hugging Face Access**: Verify the repository is accessible at https://huggingface.co/Jiten1024/gemma-3-agritech-gguf
3. **Manual Download**: You can manually download the model and place it in `backend/ML/Models/`

### Manual Download Steps

If automatic download doesn't work:

1. Visit https://huggingface.co/Jiten1024/gemma-3-agritech-gguf/tree/main
2. Download `gemma-3-270m-it.Q4_K_M.gguf`
3. Place it in `backend/ML/Models/` directory
4. Restart the server

### Disk Space

The model requires approximately 250 MB of disk space. Ensure you have sufficient space in the `backend/ML/Models/` directory.

## Benefits

✅ **No Manual Steps**: Users don't need to manually download models  
✅ **Git-Friendly**: Large models don't bloat the repository  
✅ **Always Up-to-Date**: Easy to update by changing the Hugging Face repository  
✅ **Automatic Retry**: On subsequent runs, checks if model exists before downloading  
✅ **Clear Feedback**: Provides progress updates during download

## Implementation Details

The download logic is in `backend/api/llm/service.py`:

```python
def download_model_from_hf(model_dir: str) -> str:
    """Download the Gemma model from Hugging Face if not present locally"""
    # Check if model already exists
    # Download using huggingface_hub
    # Return path to downloaded model
```

This function is called automatically by `initialize_llm()` when the server starts.

## Environment Variables (Optional)

You can customize the download behavior with environment variables:

```bash
# Set custom cache directory for Hugging Face downloads
export HF_HOME=/path/to/custom/cache

# Use a Hugging Face token for private repositories (if needed)
export HF_TOKEN=your_token_here
```

## Development Notes

- The model is downloaded to the local directory (not Hugging Face cache) for easier access
- Uses `local_dir_use_symlinks=False` to avoid symlink issues on Windows
- The download is only performed once; subsequent startups use the cached model
- Download progress is shown in the terminal

## Support

If you encounter issues with model download:

1. Check the console output for specific error messages
2. Verify network connectivity to huggingface.co
3. Ensure you have write permissions to the `ML/Models/` directory
4. Try the manual download as a fallback
