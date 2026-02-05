# Quick Start Guide for LLM Integration

## Prerequisites

- Python 3.8 or higher
- pip package manager
- ~2GB available RAM
- Gemma model file: `gemma-3-270m-it.Q4_K_M.gguf`

## Setup Instructions

### 1. Install Dependencies

Navigate to the backend directory:

```bash
cd backend
```

Install required packages:

```bash
pip install -r requirements.txt
```

**Note**: Installing `llama-cpp-python` may take a few minutes as it compiles C++ code.

### 2. Verify Model File

Ensure the Gemma model file exists:

```
backend/ML/Models/gemma-3-270m-it.Q4_K_M.gguf
```

If not present, download it from Hugging Face or the model provider.

### 3. Start the Server

From the backend directory:

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

The server will:

1. Load the plant disease model
2. Load the crop recommendation model
3. Load the Whisper STT model
4. Load the TTS model
5. **Load the Gemma LLM model** (new)

Expected startup output:

```
================================================================================
FASTAPI SERVER STARTUP
================================================================================
✓ Plant disease model loaded successfully!
✓ Crop recommendation model loaded successfully!
✓ Whisper STT model loaded successfully!
✓ Coqui TTS model loaded successfully!
Loading LLM model from: backend/ML/Models/gemma-3-270m-it.Q4_K_M.gguf...
✓ LLM model (Gemma) loaded successfully!
================================================================================
Server is ready to accept requests
================================================================================
```

### 4. Test the Endpoints

#### Option A: Use the Test Script

```bash
python test_llm_api.py
```

#### Option B: Manual Testing with curl

**Test with text input:**

```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=What is photosynthesis?" \
  -F "max_tokens=256"
```

**Test with JSON:**

```bash
curl -X POST "http://localhost:8000/llm/generate-text" \
  -H "Content-Type: application/json" \
  -d '{"text":"Explain crop rotation","max_tokens":200}'
```

#### Option C: Use the Interactive API Docs

1. Open browser: http://localhost:8000/docs
2. Navigate to "Language Model" section
3. Try out the endpoints interactively

## API Endpoints Summary

### POST /llm/generate

Unified endpoint accepting both text and voice inputs

**Text Input Example:**

```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=Your question here" \
  -F "max_tokens=300" \
  -F "temperature=0.7"
```

**Voice Input Example:**

```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "audio=@recording.wav" \
  -F "max_tokens=300"
```

### POST /llm/generate-text

Text-only endpoint with JSON input

**Example:**

```bash
curl -X POST "http://localhost:8000/llm/generate-text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "What is sustainable farming?",
    "max_tokens": 256,
    "temperature": 0.7,
    "system_prompt": "You are an agricultural expert."
  }'
```

## Response Format

All endpoints return JSON in this format:

```json
{
  "success": true,
  "text": "Generated response from the model...",
  "tokens_generated": 45,
  "finish_reason": "stop",
  "input_type": "text",
  "transcribed_text": null,
  "error": null
}
```

For voice inputs, `transcribed_text` will contain the STT output.

## Testing Voice Input

To test voice input:

1. **Record an audio file** with a question (e.g., "What is organic farming?")
2. Save as `test_audio.wav` in the backend directory
3. Run the test:
   ```bash
   python test_llm_api.py
   ```
4. Or use curl:
   ```bash
   curl -X POST "http://localhost:8000/llm/generate" \
     -F "audio=@test_audio.wav"
   ```

## Troubleshooting

### Server won't start

- **Check Python version**: `python --version` (should be 3.8+)
- **Install dependencies**: `pip install -r requirements.txt`
- **Check port availability**: Port 8000 must be free

### Model not loading

- **Verify model file exists**: Check `backend/ML/Models/gemma-3-270m-it.Q4_K_M.gguf`
- **Check RAM**: At least 2GB free RAM required
- **Check permissions**: Ensure read access to model file

### llama-cpp-python installation fails

- **Install build tools**: On Windows, install Visual Studio Build Tools
- **Update pip**: `pip install --upgrade pip`
- **Try pre-built wheels**: `pip install llama-cpp-python --prefer-binary`

### Generation is slow

- **Reduce max_tokens**: Lower the token limit (e.g., 256 instead of 512)
- **Increase threads**: Modify `n_threads` in `api/main.py`
- **Use GPU**: Install llama-cpp-python with CUDA support

### Audio transcription fails

- **Check Whisper model**: Ensure it loaded successfully
- **Verify audio format**: Use WAV, MP3, or M4A
- **Check file size**: Very large files may timeout

## Next Steps

1. ✅ **Server is running** - Test with the provided examples
2. ✅ **Test text input** - Verify basic LLM functionality
3. ✅ **Test voice input** - Verify STT + LLM pipeline
4. 🔄 **Integrate with frontend** - Connect your React Native app
5. 🔄 **Customize prompts** - Adjust system prompts for your use case
6. 🔄 **Fine-tune parameters** - Optimize temperature, max_tokens, etc.

## Quick Test Commands

```bash
# Test 1: Simple text query
curl -X POST "http://localhost:8000/llm/generate" -F "text=Hello, how are you?"

# Test 2: Agricultural question
curl -X POST "http://localhost:8000/llm/generate" -F "text=What crops grow best in tropical climates?"

# Test 3: With system prompt
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=How do I increase crop yield?" \
  -F "system_prompt=You are an expert agricultural advisor."

# Test 4: JSON endpoint
curl -X POST "http://localhost:8000/llm/generate-text" \
  -H "Content-Type: application/json" \
  -d '{"text":"Explain photosynthesis in simple terms"}'
```

## Documentation

- **Full Guide**: See `LLM_GUIDE.md` for comprehensive documentation
- **API Docs**: http://localhost:8000/docs (when server is running)
- **Test Script**: `test_llm_api.py` for automated testing

## Support

If you encounter issues:

1. Check the server console for error messages
2. Review the logs for detailed information
3. Ensure all dependencies are installed
4. Verify the model file is present and accessible
5. Check the troubleshooting section above

---

**Ready to use!** Start the server and test the endpoints. 🚀
