# Automatic Model Download Workflow

## Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                      User Starts Server                          │
│                   python run_server.py                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             v
┌─────────────────────────────────────────────────────────────────┐
│                   FastAPI Lifespan Event                         │
│               (api/main.py - startup)                            │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             v
┌─────────────────────────────────────────────────────────────────┐
│              Call initialize_llm(model_path)                     │
│               (api/llm/service.py)                               │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             v
                ┌────────────┴────────────┐
                │  Model file exists?     │
                │  (check local path)     │
                └────────────┬────────────┘
                             │
                ┌────────────┴────────────┐
                │                         │
             YES│                         │NO
                │                         │
                v                         v
    ┌───────────────────┐   ┌───────────────────────────┐
    │  Skip download    │   │ download_model_from_hf()  │
    │  Use local file   │   │                           │
    └────────┬──────────┘   └─────────┬─────────────────┘
             │                         │
             │                         v
             │              ┌─────────────────────────┐
             │              │  Create ML/Models dir   │
             │              │  (if doesn't exist)     │
             │              └─────────┬───────────────┘
             │                        │
             │                        v
             │              ┌─────────────────────────┐
             │              │  hf_hub_download()      │
             │              │  - Repo: Jiten1024/...  │
             │              │  - File: gemma-3-...    │
             │              │  - Progress: visible    │
             │              └─────────┬───────────────┘
             │                        │
             │                        v
             │              ┌─────────────────────────┐
             │              │  Save to ML/Models/     │
             │              │  (~241 MB download)     │
             │              └─────────┬───────────────┘
             │                        │
             └────────────────────────┘
                             │
                             v
             ┌───────────────────────────┐
             │    Load model with        │
             │    llama-cpp-python       │
             │    - n_ctx: 2048          │
             │    - n_threads: 4         │
             │    - n_gpu_layers: 0      │
             └────────────┬──────────────┘
                          │
                          v
             ┌───────────────────────────┐
             │   Model loaded in memory  │
             │   ✓ Ready for inference   │
             └────────────┬──────────────┘
                          │
                          v
             ┌───────────────────────────┐
             │    Server Ready           │
             │    API endpoints active:  │
             │    - /llm/generate        │
             │    - /llm/chat            │
             │    - /llm/health          │
             └───────────────────────────┘
```

## Code Flow

### 1. Server Startup (run_server.py)

```python
subprocess.run(["python", "-m", "uvicorn", "api.main:app", ...])
```

### 2. FastAPI Lifespan (api/main.py)

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load all models including LLM
    initialize_llm(model_path=LLM_MODEL_PATH, ...)
    yield
```

### 3. LLM Initialization (api/llm/service.py)

```python
def initialize_llm(model_path: str, ...):
    # Check if model exists
    if not os.path.exists(model_path):
        # Download from Hugging Face
        model_path = download_model_from_hf(model_dir)

    # Load with llama-cpp
    _llm_model = Llama(model_path=model_path, ...)
```

### 4. Download Function (api/llm/service.py)

```python
def download_model_from_hf(model_dir: str) -> str:
    # Check if already exists
    if os.path.exists(model_path):
        return model_path

    # Download from HF Hub
    downloaded_path = hf_hub_download(
        repo_id="Jiten1024/gemma-3-agritech-gguf",
        filename="gemma-3-270m-it.Q4_K_M.gguf",
        local_dir=model_dir,
        local_dir_use_symlinks=False
    )
    return downloaded_path
```

## Timeline

### First Run (with download)

```
00:00 - User runs: python run_server.py
00:01 - Server initializes FastAPI
00:02 - Checks for plant disease model (exists)
00:03 - Checks for LLM model (NOT found)
00:04 - Starts downloading from Hugging Face
       Progress: [=====>           ] 35%
00:45 - Download complete (241 MB)
00:46 - Loading model into memory
00:50 - Model loaded successfully
00:51 - Server ready at localhost:8000
```

**Total: ~1 minute**

### Subsequent Runs (no download)

```
00:00 - User runs: python run_server.py
00:01 - Server initializes FastAPI
00:02 - Checks for plant disease model (exists)
00:03 - Checks for LLM model (exists - skip download)
00:04 - Loading model into memory
00:08 - Model loaded successfully
00:09 - Server ready at localhost:8000
```

**Total: ~9 seconds**

## Error Handling

### Network Error

```
Model not found at: ML\Models\gemma-3-270m-it.Q4_K_M.gguf
Downloading Gemma model from Hugging Face...
ERROR downloading model: HTTPSConnectionPool(host='huggingface.co')
WARNING: Could not load LLM model
LLM generation endpoint will not be available.
Server continues with other features...
```

### Disk Space Error

```
Downloading Gemma model from Hugging Face...
ERROR downloading model: [Errno 28] No space left on device
WARNING: Could not load LLM model
```

### Corrupted File

```
✓ Model already exists at: ML\Models\gemma-3-270m-it.Q4_K_M.gguf
Loading LLM model from: ML\Models\gemma-3-270m-it.Q4_K_M.gguf...
ERROR loading LLM model: Unable to load model
Solution: Delete the file and restart (will re-download)
```

## Dependencies

### Required Libraries

```python
from llama_cpp import Llama              # Load GGUF models
from huggingface_hub import hf_hub_download  # Download from HF
import os                                # File operations
```

### Installation

```bash
pip install llama-cpp-python huggingface-hub
```

## Configuration

### Environment Variables (optional)

```bash
# Custom Hugging Face cache directory
export HF_HOME=/custom/path/to/cache

# Hugging Face API token (for private repos)
export HF_TOKEN=hf_xxxxxxxxxxxxx

# Download timeout (seconds)
export HF_HUB_DOWNLOAD_TIMEOUT=300
```

### Model Settings

```python
# In api/llm/service.py
HF_REPO_ID = "Jiten1024/gemma-3-agritech-gguf"
HF_MODEL_FILENAME = "gemma-3-270m-it.Q4_K_M.gguf"

# In api/main.py
LLM_MODEL_PATH = os.path.join(MODEL_DIR, "gemma-3-270m-it.Q4_K_M.gguf")
```

## Testing

### Test Download Only

```bash
cd backend
python test_model_download.py
```

### Test Full Integration

```bash
cd backend
python run_server.py
# Wait for server to start
curl http://localhost:8000/llm/health
```

### Verify Model Exists

```bash
ls -lh backend/ML/Models/gemma-3-270m-it.Q4_K_M.gguf
# Should show ~241 MB file
```
