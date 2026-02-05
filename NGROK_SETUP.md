# Connecting Frontend and Backend with ngrok (HTTPS)

This guide explains how to connect your React Native frontend with your FastAPI backend using ngrok for secure HTTPS communication.

## Why ngrok?

- ✅ **Works on mobile devices**: No need to enable cleartext traffic on Android
- ✅ **Secure HTTPS**: Production-ready secure connection
- ✅ **Easy to use**: Simple setup and automatic SSL certificates
- ✅ **Works anywhere**: Access your local backend from anywhere

## Prerequisites

1. **ngrok account** (free): https://ngrok.com/signup
2. **ngrok installed** on your system
3. **Backend running** on port 8000
4. **Frontend project** ready

## Step-by-Step Setup

### 1. Install ngrok

#### Windows
```powershell
# Download from https://ngrok.com/download
# Or use chocolatey:
choco install ngrok

# Or use scoop:
scoop install ngrok
```

#### macOS
```bash
# Using Homebrew:
brew install ngrok/ngrok/ngrok
```

#### Linux
```bash
# Download and install:
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | \
  sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null && \
  echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | \
  sudo tee /etc/apt/sources.list.d/ngrok.list && \
  sudo apt update && sudo apt install ngrok
```

### 2. Authenticate ngrok

1. Sign up at https://dashboard.ngrok.com/signup
2. Get your authtoken from https://dashboard.ngrok.com/get-started/your-authtoken
3. Run:

```bash
ngrok config add-authtoken YOUR_AUTHTOKEN_HERE
```

### 3. Start Backend with ngrok (Easy Method)

We've created a script that automatically starts both the backend and ngrok:

```bash
# Navigate to backend directory
cd backend

# Run the setup script
python start_with_ngrok.py
```

The script will:
- ✅ Check if ngrok is installed
- ✅ Start your FastAPI backend
- ✅ Start ngrok tunnel
- ✅ Display your HTTPS URL
- ✅ Show setup instructions

**Example output:**
```
================================================================================
✅ BACKEND SUCCESSFULLY STARTED WITH NGROK!
================================================================================

🌐 Your backend is now accessible at:

   https://abc123def456.ngrok.io

================================================================================
📱 FRONTEND SETUP INSTRUCTIONS
================================================================================

1. Open: frontend/config/api.config.ts

2. Update the API_BASE_URL:

   export const API_BASE_URL = 'https://abc123def456.ngrok.io';

3. Save the file

4. Restart your React Native app (if running)
```

### 4. Update Frontend Configuration

Open `frontend/config/api.config.ts` and update the `API_BASE_URL`:

```typescript
// Before:
export const API_BASE_URL = 'http://localhost:8000';

// After (use YOUR ngrok URL):
export const API_BASE_URL = 'https://abc123def456.ngrok.io';
```

### 5. Restart Your React Native App

If your app is already running:

```bash
# Stop the app (Ctrl+C in terminal)

# Clear cache and restart
cd frontend
npx expo start -c
```

### 6. Test the Connection

Your app should now be able to connect to the backend!

Try these steps:
1. Open the Plant Disease Detection screen
2. Take or upload a photo
3. The app should successfully send it to the backend
4. You should receive the diagnosis results

## Alternative: Manual Setup (Without Script)

If you prefer to do it manually:

### Terminal 1 - Start Backend
```bash
cd backend
uvicorn api.main:app --host 0.0.0.0 --port 8000
```

### Terminal 2 - Start ngrok
```bash
ngrok http 8000
```

Then follow steps 4-6 above.

## Important Notes

### ⚠️ ngrok URL Changes
- The ngrok URL changes **every time** you restart ngrok
- Free ngrok URLs expire after **2 hours**
- You'll need to update the frontend config each time

### 💡 Solutions:
1. **Use the script**: `python start_with_ngrok.py` makes this easier
2. **Keep terminal open**: Don't close the terminal running ngrok
3. **ngrok Pro** ($8/month): Get a permanent custom domain

## Useful Links

While ngrok is running, you can access:

- **API Documentation**: `https://YOUR_URL.ngrok.io/docs`
- **Alternative Docs**: `https://YOUR_URL.ngrok.io/redoc`
- **Health Check**: `https://YOUR_URL.ngrok.io/health`
- **ngrok Dashboard**: `http://127.0.0.1:4040` (inspect requests)

## Troubleshooting

### "Network request failed"
✅ Check that ngrok is running
✅ Verify the URL in `api.config.ts` matches your ngrok URL
✅ Ensure backend is running
✅ Check internet connection

### "ngrok: command not found"
✅ Install ngrok following the instructions above
✅ Restart your terminal after installation

### "Port 8000 already in use"
✅ Stop any other instances of the backend
✅ Check for other apps using port 8000
✅ Use a different port: `ngrok http 8001` (update backend too)

### "Could not connect to ngrok API"
✅ Check if ngrok is authenticated: `ngrok config check`
✅ Re-add your authtoken if needed

### Frontend still can't connect
✅ Clear expo cache: `npx expo start -c`
✅ Restart your phone app completely
✅ Check the URL format (must include https://)
✅ Make sure there's no trailing slash in the URL

## Testing the Setup

You can test individual endpoints using curl or browser:

```bash
# Health check
curl https://YOUR_URL.ngrok.io/health

# Test crop recommendation
curl -X POST "https://YOUR_URL.ngrok.io/recommend-crop" \
  -H "Content-Type: application/json" \
  -d '{"N":90,"P":42,"K":43,"temperature":20.87,"humidity":82.0,"ph":6.5,"rainfall":202.93}'
```

## Production Deployment

For production, you should:
1. Deploy your backend to a cloud service (AWS, Azure, Google Cloud, Heroku)
2. Get a proper domain name
3. Use environment variables for the API URL
4. Don't use ngrok for production (it's for development/testing only)

## Need Help?

- **ngrok Documentation**: https://ngrok.com/docs
- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **Expo Documentation**: https://docs.expo.dev/

## Summary

```bash
# 1. Install and authenticate ngrok
ngrok config add-authtoken YOUR_TOKEN

# 2. Start everything (in backend directory)
python start_with_ngrok.py

# 3. Copy the HTTPS URL

# 4. Update frontend/config/api.config.ts with the URL

# 5. Restart your React Native app

# 6. Test! 🎉
```
