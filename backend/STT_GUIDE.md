# Speech-to-Text (STT) Setup and Testing Guide

## Overview
The STT module uses OpenAI Whisper for local audio transcription. No API keys required.

## Installation

### 1. Install Python Dependencies
```bash
cd C:\Users\Vivek\OneDrive\Desktop\agri\Agri-Tech-hackathon\backend
..\..\.venv\Scripts\pip install openai-whisper ffmpeg-python
```

### 2. Install FFmpeg (Required by Whisper)

**On Windows:**
1. Download FFmpeg from: https://www.gyan.dev/ffmpeg/builds/
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to System PATH
4. Restart terminal and verify: `ffmpeg -version`

**OR use Chocolatey:**
```powershell
choco install ffmpeg
```

## API Endpoint

### POST /stt/transcribe
Transcribe audio files to text.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: `audio` file (mp3, wav, m4a, flac, ogg, webm)
- Max file size: 25MB

**Response:**
```json
{
  "success": true,
  "transcript": "transcribed text here",
  "language": "en",
  "error": null
}
```

## Testing

### Option 1: Using Test Script
```powershell
cd C:\Users\Vivek\OneDrive\Desktop\agri\Agri-Tech-hackathon\backend
..\..\.venv\Scripts\python test_stt.py path\to\audio.mp3
```

### Option 2: Using Browser (Interactive Docs)
1. Start server: `uvicorn api.main:app --host 127.0.0.1 --port 8000`
2. Open: http://127.0.0.1:8000/docs
3. Find `/stt/transcribe` endpoint
4. Click "Try it out"
5. Upload audio file
6. Click "Execute"

### Option 3: Using PowerShell
```powershell
# Test with curl
$audioFile = "C:\path\to\audio.mp3"
curl -X POST "http://127.0.0.1:8000/stt/transcribe" `
  -H "accept: application/json" `
  -H "Content-Type: multipart/form-data" `
  -F "audio=@$audioFile"
```

### Option 4: Using Python requests
```python
import requests

url = "http://127.0.0.1:8000/stt/transcribe"
files = {"audio": open("audio.mp3", "rb")}
response = requests.post(url, files=files)
print(response.json())
```

## Whisper Model Sizes

The service uses `base` model by default. To change:

Edit `backend/api/main.py`:
```python
initialize_whisper(model_name="small")  # Options: tiny, base, small, medium, large
```

| Model  | Size  | Speed | Accuracy | RAM Usage |
|--------|-------|-------|----------|-----------|
| tiny   | 39M   | Fast  | Low      | ~1GB      |
| base   | 74M   | Good  | Good     | ~1GB      |
| small  | 244M  | Slow  | Better   | ~2GB      |
| medium | 769M  | Slower| High     | ~5GB      |
| large  | 1550M | Slowest| Best    | ~10GB     |

## Supported Audio Formats
- MP3
- WAV
- M4A
- FLAC
- OGG
- WEBM

## Integration with Frontend

Frontend should send POST request to `/stt/transcribe` with FormData:

```javascript
const formData = new FormData();
formData.append('audio', audioFile);

const response = await fetch('http://localhost:8000/stt/transcribe', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(result.transcript);
```

## Troubleshooting

**Error: "ffmpeg not found"**
- Install FFmpeg and add to PATH
- Restart terminal after installation

**Error: "Model not initialized"**
- Ensure Whisper loaded successfully at startup
- Check server logs for errors

**Slow transcription:**
- Use smaller model (tiny or base)
- Reduce audio file length
- Use GPU if available (set fp16=True in service.py)

## Files Created
- `backend/api/stt/__init__.py` - Module exports
- `backend/api/stt/schemas.py` - Pydantic response models
- `backend/api/stt/service.py` - Whisper model & transcription logic
- `backend/api/stt/router.py` - FastAPI endpoint
- `backend/test_stt.py` - Test client script
