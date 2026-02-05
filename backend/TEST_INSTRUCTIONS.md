# Testing the Crop Recommendation API

## Server Status
The FastAPI server is currently **RUNNING** on `http://127.0.0.1:8000`

Both models are loaded and ready:
- ✓ Plant Disease Classification Model (38 classes)
- ✓ Crop Recommendation Model (LightGBM)

## Available Endpoints

### 1. Health Check
```bash
GET http://127.0.0.1:8000/health
```

### 2. Plant Disease Classification  
```bash
POST http://127.0.0.1:8000/predict
Content-Type: multipart/form-data
Body: image file
```

### 3. **Crop Recommendation (NEW)**
```bash
POST http://127.0.0.1:8000/recommend-crop
Content-Type: application/json
Body: {
  "N": 90,
  "P": 42,
  "K": 43,
  "temperature": 20.87,
  "humidity": 82.0,
  "ph": 6.5,
  "rainfall": 202.93
}
```

### 4. Get Disease Classes
```bash
GET http://127.0.0.1:8000/classes
```

## Quick Test with PowerShell

Open a **NEW** PowerShell terminal and run:

```powershell
# Test 1: Health Check
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" -Method Get

# Test 2: Crop Recommendation
$body = @{
    N = 90
    P = 42
    K = 43
    temperature = 20.87
    humidity = 82.0
    ph = 6.5
    rainfall = 202.93
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8000/recommend-crop" -Method Post -Body $body -ContentType "application/json"
```

## Test with Python

Open a **NEW** terminal and run:

```bash
cd C:\Users\Vivek\OneDrive\Desktop\agri\Agri-Tech-hackathon\backend
..\..\.venv\Scripts\python.exe test_crop_api.py
```

## Test with Browser

Open your browser and go to:
- **Interactive API Docs**: http://127.0.0.1:8000/docs
- **Alternative Docs**: http://127.0.0.1:8000/redoc

Click on `/recommend-crop` endpoint, then "Try it out" and test with sample data.

## Sample Test Cases

### Test Case 1: High Nitrogen, Moderate Conditions
```json
{
  "N": 90,
  "P": 42,
  "K": 43,
  "temperature": 20.87,
  "humidity": 82.0,
  "ph": 6.5,
  "rainfall": 202.93
}
```

### Test Case 2: Low Nutrients, Hot Climate
```json
{
  "N": 50,
  "P": 20,
  "K": 25,
  "temperature": 30.0,
  "humidity": 65.0,
  "ph": 7.5,
  "rainfall": 100.0
}
```

### Test Case 3: High Nutrients, Cool & Humid
```json
{
  "N": 100,
  "P": 60,
  "K": 45,
  "temperature": 18.0,
  "humidity": 90.0,
  "ph": 5.8,
  "rainfall": 250.0
}
```

## Expected Response Format

```json
{
  "success": true,
  "recommended_crop": "rice",
  "confidence": 0.95,
  "all_crop_probabilities": {
    "rice": 0.95,
    "wheat": 0.03,
    "maize": 0.01,
    ...
  }
}
```

## Troubleshooting

If the server is not responding:
1. Check if it's running: `Get-Process python`
2. If not, start it:
   ```powershell
   cd C:\Users\Vivek\OneDrive\Desktop\agri\Agri-Tech-hackathon\backend
   $env:PYTHONPATH="C:\Users\Vivek\OneDrive\Desktop\agri\Agri-Tech-hackathon\backend"
   & "C:\Users\Vivek\OneDrive\Desktop\agri\.venv\Scripts\python.exe" -m uvicorn api.main:app --host 127.0.0.1 --port 8000
   ```
