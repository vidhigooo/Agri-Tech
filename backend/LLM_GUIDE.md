# LLM Integration Guide

## Overview

This document describes the LLM (Large Language Model) integration using the Gemma-3-270m model with llama-cpp-python for offline inference.

## Features

- **Offline LLM inference** using Gemma-3-270m-it model (GGUF format)
- **Unified endpoint** accepting both text and voice inputs
- **Speech-to-Text integration** for voice inputs using Whisper
- **RESTful API** with FastAPI
- **Flexible parameters** for controlling generation (temperature, max_tokens, etc.)

## Architecture

### Flow Diagram

```
User Input (Text or Voice)
         ↓
   POST /llm/generate
         ↓
    ┌────┴────┐
    │         │
 [Text]    [Voice]
    │         │
    │         ↓
    │    Whisper STT
    │         │
    └────┬────┘
         ↓
    Text Input
         ↓
  Gemma-3-270m LLM
         ↓
   Text Response
         ↓
    JSON Response
```

## API Endpoints

### 1. Unified Input Endpoint (POST /llm/generate)

**Purpose**: Accept both text and voice inputs, process through LLM

**Request Type**: `multipart/form-data`

**Parameters**:

- `text` (optional): Direct text input
- `audio` (optional): Audio file for transcription
- `max_tokens` (optional): Maximum tokens to generate (default: 512)
- `temperature` (optional): Sampling temperature 0.0-1.0 (default: 0.7)
- `system_prompt` (optional): System instructions for the model

**Example - Text Input**:

```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=What is photosynthesis?" \
  -F "max_tokens=256" \
  -F "temperature=0.7"
```

**Example - Voice Input**:

```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "audio=@recording.wav" \
  -F "max_tokens=300" \
  -F "temperature=0.8"
```

**Response**:

```json
{
  "success": true,
  "text": "Photosynthesis is the process by which plants...",
  "tokens_generated": 45,
  "finish_reason": "stop",
  "input_type": "text",
  "transcribed_text": null,
  "error": null
}
```

### 2. Text-Only Endpoint (POST /llm/generate-text)

**Purpose**: JSON-based text input endpoint

**Request Type**: `application/json`

**Body**:

```json
{
  "text": "What are the benefits of organic farming?",
  "max_tokens": 200,
  "temperature": 0.7,
  "system_prompt": "You are an agricultural expert."
}
```

**Response**: Same as unified endpoint

## File Structure

```
backend/
├── api/
│   ├── llm/
│   │   ├── __init__.py          # Module initialization
│   │   ├── service.py           # LLM service with llama-cpp-python
│   │   ├── router.py            # FastAPI routes
│   │   └── schemas.py           # Pydantic models
│   ├── stt/                     # Speech-to-Text module
│   ├── main.py                  # Main FastAPI app (updated)
│   └── ...
├── ML/
│   └── Models/
│       └── gemma-3-270m-it.Q4_K_M.gguf  # LLM model file
├── test_llm_api.py              # Test script
└── requirements.txt             # Dependencies
```

## Model Details

**Model**: Gemma-3-270m-it (Instruction-tuned)
**Format**: GGUF (Q4_K_M quantization)
**Size**: ~150MB
**Provider**: Google (via llama-cpp-python)

### Prompt Format

The Gemma model uses a specific chat format:

```
<start_of_turn>user
{user_message}<end_of_turn>
<start_of_turn>model
{model_response}
```

## Configuration

### Model Parameters (in service.py)

```python
initialize_llm(
    model_path=LLM_MODEL_PATH,
    n_ctx=2048,        # Context window size
    n_threads=4,       # CPU threads
    n_gpu_layers=0     # GPU layers (0 = CPU only)
)
```

### Generation Parameters

- `max_tokens`: 1-2048 (default: 512)
- `temperature`: 0.0-1.0 (default: 0.7)
- `top_p`: 0.0-1.0 (default: 0.9)
- `stop`: Stop sequences (default: ["</s>", "User:", "Human:"])

## Testing

### 1. Start the Server

```bash
cd backend
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. Run Test Suite

```bash
python test_llm_api.py
```

### 3. Manual Testing

**Test Text Input**:

```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=Explain crop rotation"
```

**Test with Python**:

```python
import requests

# Text input
response = requests.post(
    "http://localhost:8000/llm/generate",
    data={"text": "What is sustainable farming?"}
)
print(response.json())

# Audio input
with open("question.wav", "rb") as f:
    response = requests.post(
        "http://localhost:8000/llm/generate",
        files={"audio": f}
    )
print(response.json())
```

## Error Handling

### Common Errors

1. **Model Not Found**

   ```
   ERROR: LLM model not found at path
   ```

   Solution: Ensure `gemma-3-270m-it.Q4_K_M.gguf` exists in `backend/ML/Models/`

2. **No Input Provided**

   ```json
   { "detail": "Please provide either 'text' or 'audio' input" }
   ```

   Solution: Include either `text` or `audio` parameter

3. **Both Inputs Provided**

   ```json
   { "detail": "Please provide either 'text' or 'audio', not both" }
   ```

   Solution: Use only one input type at a time

4. **Transcription Failed**
   ```json
   {
     "success": false,
     "error": "Transcription failed: ..."
   }
   ```
   Solution: Check audio file format and quality

## Performance Considerations

### CPU vs GPU

- Current setup uses CPU inference (`n_gpu_layers=0`)
- For GPU acceleration, install `llama-cpp-python` with CUDA support
- Adjust `n_gpu_layers` to use GPU layers

### Response Time

- **Text input**: ~2-5 seconds (256 tokens)
- **Voice input**: ~5-10 seconds (includes STT + LLM)
- Depends on: CPU speed, model size, token count

### Memory Usage

- Model loading: ~400MB RAM
- Inference: +200-500MB per request
- Recommended: 2GB+ available RAM

## Integration Examples

### React Native Frontend

```javascript
// Text input
const response = await fetch("http://localhost:8000/llm/generate", {
  method: "POST",
  body: JSON.stringify({
    text: userQuestion,
    max_tokens: 300,
  }),
  headers: { "Content-Type": "application/json" },
});

// Voice input
const formData = new FormData();
formData.append("audio", {
  uri: audioUri,
  type: "audio/wav",
  name: "recording.wav",
});

const response = await fetch("http://localhost:8000/llm/generate", {
  method: "POST",
  body: formData,
});
```

### Python Client

```python
import requests

class LLMClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url

    def ask(self, text, max_tokens=512, temperature=0.7):
        response = requests.post(
            f"{self.base_url}/llm/generate",
            data={
                "text": text,
                "max_tokens": max_tokens,
                "temperature": temperature
            }
        )
        return response.json()

    def ask_voice(self, audio_path, max_tokens=512):
        with open(audio_path, "rb") as f:
            response = requests.post(
                f"{self.base_url}/llm/generate",
                files={"audio": f},
                data={"max_tokens": max_tokens}
            )
        return response.json()

# Usage
client = LLMClient()
result = client.ask("What is organic farming?")
print(result['text'])
```

## Troubleshooting

### Model Loading Issues

1. Check model file exists: `ls backend/ML/Models/gemma-3-270m-it.Q4_K_M.gguf`
2. Verify file permissions
3. Check available RAM
4. Review server logs for detailed errors

### Generation Issues

1. Reduce `max_tokens` if timeouts occur
2. Adjust `temperature` for different response styles
3. Use `system_prompt` to guide model behavior
4. Check context length doesn't exceed `n_ctx`

### Audio Processing Issues

1. Verify Whisper model is loaded
2. Check audio format (supported: wav, mp3, m4a, flac, ogg)
3. Ensure audio file is not corrupted
4. Check audio duration (very long files may timeout)

## API Documentation

Interactive API documentation available at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Security Considerations

1. **Input Validation**: All inputs are validated for type and size
2. **Error Handling**: Errors don't expose internal paths
3. **CORS**: Configure appropriately for production
4. **Rate Limiting**: Consider adding for production use
5. **Authentication**: Add if exposing publicly

## Future Enhancements

1. **Streaming responses** for real-time generation
2. **Conversation history** for multi-turn dialogues
3. **Model selection** endpoint for choosing different models
4. **Batch processing** for multiple requests
5. **GPU optimization** for faster inference
6. **Caching** for common queries
7. **Analytics** for usage tracking

## Support

For issues or questions:

1. Check server logs for detailed error messages
2. Review this documentation
3. Test with provided test script
4. Check model file integrity
