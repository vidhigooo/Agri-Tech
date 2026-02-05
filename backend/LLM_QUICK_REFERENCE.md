# 🚀 LLM Quick Reference Card

## Start Server

```bash
cd backend
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

## Endpoints

### POST /llm/generate (Unified)

```bash
# Text input
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=Your question here" \
  -F "max_tokens=256" \
  -F "temperature=0.7"

# Voice input
curl -X POST "http://localhost:8000/llm/generate" \
  -F "audio=@recording.wav" \
  -F "max_tokens=300"
```

### POST /llm/generate-text (JSON)

```bash
curl -X POST "http://localhost:8000/llm/generate-text" \
  -H "Content-Type: application/json" \
  -d '{"text":"Your question","max_tokens":256}'
```

## Python Client

```python
import requests

# Text
r = requests.post("http://localhost:8000/llm/generate",
                  data={"text": "Question?"})
print(r.json()['text'])

# Voice
with open("audio.wav", "rb") as f:
    r = requests.post("http://localhost:8000/llm/generate",
                      files={"audio": f})
print(r.json()['text'])
```

## Response Format

```json
{
  "success": true,
  "text": "Generated response...",
  "tokens_generated": 45,
  "finish_reason": "stop",
  "input_type": "text" | "voice",
  "transcribed_text": "..." | null,
  "error": null
}
```

## Parameters

- `text`: Text input (string)
- `audio`: Audio file (wav, mp3, m4a, flac, ogg)
- `max_tokens`: 1-2048 (default: 512)
- `temperature`: 0.0-1.0 (default: 0.7)
- `system_prompt`: Optional instructions (string)

## Testing

```bash
# Verify installation
python verify_llm_integration.py

# Run tests
python test_llm_api.py

# View API docs
http://localhost:8000/docs
```

## Files Created

```
backend/
├── api/llm/              # New LLM module
│   ├── __init__.py
│   ├── service.py
│   ├── router.py
│   └── schemas.py
├── test_llm_api.py       # Test suite
├── verify_llm_integration.py
├── LLM_GUIDE.md
├── LLM_QUICK_START.md
└── LLM_IMPLEMENTATION_SUMMARY.md
```

## Troubleshooting

- **Model not found**: Check `backend/ML/Models/gemma-3-270m-it.Q4_K_M.gguf`
- **Import errors**: Run `pip install -r requirements.txt`
- **Port in use**: Change port or kill process on 8000
- **Slow generation**: Reduce `max_tokens` or increase `n_threads`

## Quick Test

```bash
curl -X POST "http://localhost:8000/llm/generate" \
  -F "text=Hello, how are you?"
```

Expected: JSON response with generated text

## Documentation

- Interactive: http://localhost:8000/docs
- Full Guide: `LLM_GUIDE.md`
- Quick Start: `LLM_QUICK_START.md`
- Summary: `LLM_IMPLEMENTATION_SUMMARY.md`

---

Status: ✅ Complete | Verified: ✓ | Ready: Yes
