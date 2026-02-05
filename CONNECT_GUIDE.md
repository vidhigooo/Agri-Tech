# Frontend-Backend Connection Quick Guide

Get your React Native app talking to your FastAPI backend in 5 minutes! 🚀

## TL;DR - Just 4 Commands

```bash
# 1. Install ngrok (one time only)
# Download from: https://ngrok.com/download
# Then authenticate with your token

# 2. Start backend with ngrok (in backend folder)
cd backend
python start_with_ngrok.py

# 3. Copy the HTTPS URL shown (looks like https://abc123.ngrok.io)

# 4. Update frontend/config/api.config.ts with that URL
# Then restart your React Native app
```

## Detailed Steps

### 1️⃣ First Time Setup (Do once)

**Install ngrok:**
- Visit: https://ngrok.com/download
- Download for your OS
- Sign up for free account
- Get your authtoken from: https://dashboard.ngrok.com/get-started/your-authtoken

**Authenticate ngrok:**
```bash
ngrok config add-authtoken YOUR_AUTHTOKEN_HERE
```

### 2️⃣ Start Backend with ngrok

```bash
cd backend
python start_with_ngrok.py
```

You'll see output like:
```
================================================================================
✅ BACKEND SUCCESSFULLY STARTED WITH NGROK!
================================================================================

🌐 Your backend is now accessible at:

   https://abc123def456.ngrok.io

================================================================================
```

**Copy that URL!** ☝️

### 3️⃣ Update Frontend Config

Open: `frontend/config/api.config.ts`

Change this line:
```typescript
export const API_BASE_URL = 'http://localhost:8000';
```

To (use YOUR ngrok URL):
```typescript
export const API_BASE_URL = 'https://abc123def456.ngrok.io';
```

Save the file.

### 4️⃣ Restart Your App

```bash
# If app is running, stop it (Ctrl+C)
cd frontend
npx expo start -c
```

### 5️⃣ Test It! 🎉

1. Open your app on your phone
2. Go to Plant Disease Detection
3. Take or upload a photo
4. Watch it work! 🌱

## What We Created

### Files Created:
1. ✅ `frontend/config/api.config.ts` - API configuration
2. ✅ `frontend/services/api.service.ts` - API service layer
3. ✅ `backend/start_with_ngrok.py` - Easy startup script
4. ✅ `NGROK_SETUP.md` - Detailed documentation

### Files Updated:
1. ✅ `frontend/app/plantdiseases.tsx` - Now uses real API
2. ✅ `.gitignore` - Added ngrok files

## How It Works

```
┌─────────────────┐
│  React Native   │
│     App         │
│  (Your Phone)   │
└────────┬────────┘
         │
         │ HTTPS (Secure!)
         │
         ▼
┌─────────────────┐
│     ngrok       │
│   (Cloud)       │
└────────┬────────┘
         │
         │ HTTP
         │
         ▼
┌─────────────────┐
│   FastAPI       │
│   Backend       │
│ (Your Computer) │
└─────────────────┘
```

## Common Issues & Fixes

### ❌ "Network request failed"
```bash
# Make sure ngrok is running and URL is correct
# Check: frontend/config/api.config.ts
```

### ❌ "ngrok: command not found"
```bash
# Install ngrok from https://ngrok.com/download
# Add to PATH and restart terminal
```

### ❌ "Port 8000 already in use"
```bash
# Stop any other backend instances
# On Windows: netstat -ano | findstr :8000
# Then: taskkill /PID <PID> /F
```

### ❌ Frontend still using old URL
```bash
# Clear cache and restart
cd frontend
npx expo start -c
```

## ⚠️ Important to Remember

1. **ngrok URL changes every restart** - Update frontend config each time
2. **Free tier expires after 2 hours** - Restart when needed
3. **Keep terminal open** - Don't close the ngrok terminal
4. **Internet required** - ngrok needs internet to work

## Next Steps

Once everything works:
1. ✅ Test all features (camera, upload, diagnosis)
2. ✅ Test crop recommendation feature
3. ✅ Consider ngrok Pro for persistent URL ($8/month)
4. ✅ For production, deploy backend to cloud (AWS, Heroku, etc.)

## Need More Help?

- **Full Documentation**: See `NGROK_SETUP.md`
- **ngrok Docs**: https://ngrok.com/docs
- **FastAPI Docs**: https://fastapi.tiangolo.com/

## Files Overview

### Configuration Files
```
frontend/
  ├── config/
  │   └── api.config.ts       ← API URLs configured here
  └── services/
      └── api.service.ts      ← API calls implemented here

backend/
  └── start_with_ngrok.py     ← Easy startup script
```

### Usage Example

```typescript
// In your React Native component:
import { predictDisease } from '../services/api.service';

const result = await predictDisease(imageUri);
console.log(result.predicted_class);
console.log(result.confidence);
```

## That's It! 🎊

You're now ready to develop with a fully connected frontend and backend!

Happy coding! 🌱💻
