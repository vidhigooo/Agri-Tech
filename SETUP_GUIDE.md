# FastAPI Backend Setup - Step by Step Guide

## Prerequisites Checklist

- [ ] Python 3.8+ installed
- [ ] Trained model file (`plant_disease_model.keras`) exists
- [ ] Virtual environment (recommended)

## Step 1: Create class_names.json

The API needs a `class_names.json` file to interpret model predictions. Choose one method:

### Method A: Extract from Dataset (Recommended)
If you have the training dataset:

```bash
cd agri
python create_class_names.py
```

### Method B: Use Sample Template
If you don't have the dataset:

```bash
cd agri
python sample_class_names.py
```

**Important:** If using Method B, verify the class names match your model's training data!

### Method C: Copy from Training Output
If you trained in Google Colab and saved `class_names.json`:

1. Download the file from Google Drive
2. Place it in: `Agri-Tech-hackathon/backend/ML/Models/class_names.json`

## Step 2: Install Dependencies

```bash
cd Agri-Tech-hackathon/backend
pip install -r requirements.txt
```

**Tip:** Use a virtual environment:
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
```

## Step 3: Verify File Structure

Ensure this structure exists:

```
Agri-Tech-hackathon/backend/
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── inference.py
│   └── schemas.py
├── ML/
│   └── Models/
│       ├── plant_disease_model.keras  ✓ (must exist)
│       └── class_names.json           ✓ (must exist)
├── test_api.py
└── requirements.txt
```

## Step 4: Start the Server

From the `backend` directory:

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

You should see:
```
================================================================================
FASTAPI SERVER STARTUP
================================================================================
Loading model from: ...\ML\Models\plant_disease_model.keras
✓ Model loaded successfully
Loading class names from: ...\ML\Models\class_names.json
✓ Loaded 38 class names
✓ Classifier initialized and ready for inference
================================================================================
Server is ready to accept requests
================================================================================

INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

## Step 5: Test the API

### Option 1: Browser
Open: http://localhost:8000/docs

Click "Try it out" on the `/predict` endpoint.

### Option 2: Test Script
In a new terminal:

```bash
cd Agri-Tech-hackathon/backend
python test_api.py path/to/test_image.jpg
```

### Option 3: cURL
```bash
curl -X POST "http://localhost:8000/predict" -F "file=@test_image.jpg"
```

## Expected Output

Successful prediction:
```json
{
  "success": true,
  "predicted_class": "Tomato___Late_blight",
  "confidence": 0.9823,
  "all_class_probabilities": {
    "Tomato___Late_blight": 0.9823,
    "Tomato___Early_blight": 0.0123,
    ...
  },
  "error": null
}
```

## Troubleshooting

### Problem: "Model file not found"
**Solution:** Ensure `plant_disease_model.keras` is in `backend/ML/Models/`

### Problem: "Class names file not found"
**Solution:** Run `python create_class_names.py` or `python sample_class_names.py`

### Problem: "Address already in use"
**Solution:** Change the port:
```bash
uvicorn api.main:app --port 8001
```

### Problem: Import errors
**Solution:** Make sure you're in the `backend` directory and dependencies are installed:
```bash
cd backend
pip install -r requirements.txt
```

### Problem: TensorFlow warnings
**Solution:** These are usually informational. To suppress:
```python
import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Add to api/main.py at the top
```

## Next Steps

1. **Test with React Native frontend**
   - Find your server's IP: `ipconfig` (Windows) or `ifconfig` (Linux/Mac)
   - Update frontend to use: `http://YOUR_IP:8000/predict`

2. **Deploy to production**
   - See backend/README.md for deployment options
   - Use Gunicorn + Nginx for production
   - Enable HTTPS

3. **Add features**
   - Authentication
   - Rate limiting
   - Logging
   - Monitoring

## Quick Commands Reference

```bash
# Start server
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Test API
python test_api.py path/to/image.jpg

# View logs
# Check terminal where uvicorn is running

# Stop server
# Press Ctrl+C in the terminal
```

## Support

- API Documentation: http://localhost:8000/docs
- README: backend/README.md
- Test Script: backend/test_api.py

---

✅ You're all set! The backend is ready to serve plant disease predictions.
