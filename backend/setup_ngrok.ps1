# ngrok Setup and Test Script
# This script helps you set up and test ngrok with your backend

Write-Host "`n" -NoNewline
Write-Host "═══════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "              NGROK BACKEND SETUP - INSTRUCTIONS" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan

Write-Host "STEP 1: Check if ngrok is installed" -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

try {
    $ngrokVersion = ngrok version
    Write-Host "✓ ngrok is installed: $ngrokVersion`n" -ForegroundColor Green
}
catch {
    Write-Host "✗ ngrok is NOT installed`n" -ForegroundColor Red
    Write-Host "Please install ngrok:" -ForegroundColor Yellow
    Write-Host "  1. Download from: https://ngrok.com/download" -ForegroundColor White
    Write-Host "  2. Or use Chocolatey: choco install ngrok" -ForegroundColor White
    Write-Host "  3. Or use Scoop: scoop install ngrok`n" -ForegroundColor White
    exit
}

Write-Host "STEP 2: Check ngrok authentication" -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

$configPath = "$env:USERPROFILE\.ngrok2\ngrok.yml"
if (Test-Path $configPath) {
    Write-Host "✓ ngrok is configured`n" -ForegroundColor Green
}
else {
    Write-Host "⚠ ngrok authentication not found`n" -ForegroundColor Yellow
    Write-Host "Please authenticate ngrok:" -ForegroundColor Yellow
    Write-Host "  1. Sign up at: https://dashboard.ngrok.com/signup" -ForegroundColor White
    Write-Host "  2. Get your auth token from: https://dashboard.ngrok.com/get-started/your-authtoken" -ForegroundColor White
    Write-Host "  3. Run: ngrok config add-authtoken YOUR_TOKEN_HERE`n" -ForegroundColor White
    
    $choice = Read-Host "Do you want to add your auth token now? (y/n)"
    if ($choice -eq 'y') {
        $token = Read-Host "Enter your ngrok auth token"
        ngrok config add-authtoken $token
        Write-Host "✓ Auth token configured`n" -ForegroundColor Green
    }
    else {
        Write-Host "Please configure authentication before continuing.`n" -ForegroundColor Yellow
        exit
    }
}

Write-Host "STEP 3: Check if backend is running" -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 3
    Write-Host "✓ Backend is running on port 8000" -ForegroundColor Green
    Write-Host "  Status: $($response.status)" -ForegroundColor White
    Write-Host "  Models loaded: Plant Disease=$($response.model_loaded), Crop=$($response.crop_model_loaded)`n" -ForegroundColor White
}
catch {
    Write-Host "✗ Backend is NOT running on port 8000`n" -ForegroundColor Red
    Write-Host "Please start the backend first:" -ForegroundColor Yellow
    Write-Host "  cd d:\CodeKaro\AgriTech_main\Agri-Tech-hackathon\backend" -ForegroundColor White
    Write-Host "  python run_server.py`n" -ForegroundColor White
    
    $choice = Read-Host "Do you want to start the backend now? (y/n)"
    if ($choice -eq 'y') {
        Write-Host "`nStarting backend in a new window...`n" -ForegroundColor Green
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'd:\CodeKaro\AgriTech_main\Agri-Tech-hackathon\backend'; Write-Host 'Starting backend server...' -ForegroundColor Cyan; python run_server.py"
        
        Write-Host "Waiting for backend to start (30 seconds)..." -ForegroundColor Yellow
        Start-Sleep -Seconds 30
        
        try {
            $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 3
            Write-Host "✓ Backend is now running!`n" -ForegroundColor Green
        }
        catch {
            Write-Host "✗ Backend failed to start. Please start it manually.`n" -ForegroundColor Red
            exit
        }
    }
    else {
        exit
    }
}

Write-Host "STEP 4: Start ngrok tunnel" -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

Write-Host "`nStarting ngrok in a new window..." -ForegroundColor Green
Write-Host "This will expose your backend at a public URL.`n" -ForegroundColor White

# Start ngrok in a new window
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Write-Host 'Starting ngrok tunnel...' -ForegroundColor Cyan; Write-Host 'Keep this window open while using ngrok' -ForegroundColor Yellow; Write-Host ''; ngrok http 8000"

Write-Host "✓ ngrok started in a new window`n" -ForegroundColor Green

Write-Host "STEP 5: Get your public URL" -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

Write-Host "`nWaiting for ngrok to initialize (5 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

try {
    $ngrokApi = Invoke-RestMethod -Uri "http://localhost:4040/api/tunnels"
    $publicUrl = $ngrokApi.tunnels[0].public_url
    
    Write-Host "`n✓ Your public ngrok URL is:" -ForegroundColor Green
    Write-Host "  $publicUrl`n" -ForegroundColor Cyan
    
    Write-Host "═══════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host "                      TESTING YOUR ENDPOINTS" -ForegroundColor Cyan
    Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan
    
    # Test health endpoint
    Write-Host "Test 1: Health Check" -ForegroundColor Yellow
    try {
        $health = Invoke-RestMethod -Uri "$publicUrl/health"
        Write-Host "✓ Health endpoint working!" -ForegroundColor Green
        Write-Host "  Status: $($health.status)`n" -ForegroundColor White
    }
    catch {
        Write-Host "✗ Health check failed`n" -ForegroundColor Red
    }
    
    # Test LLM endpoint
    Write-Host "Test 2: LLM Endpoint (this may take 10-15 seconds)" -ForegroundColor Yellow
    try {
        $llmBody = @{
            text       = "Hello"
            max_tokens = 50
        } | ConvertTo-Json
        
        $llmResponse = Invoke-RestMethod -Uri "$publicUrl/llm/generate-text" -Method Post -ContentType "application/json" -Body $llmBody -TimeoutSec 30
        Write-Host "✓ LLM endpoint working!" -ForegroundColor Green
        Write-Host "  Response: $($llmResponse.text.Substring(0, [Math]::Min(100, $llmResponse.text.Length)))...`n" -ForegroundColor White
    }
    catch {
        Write-Host "✗ LLM test failed (this is normal if it takes too long)`n" -ForegroundColor Red
    }
    
    Write-Host "═══════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
    Write-Host "                         QUICK REFERENCE" -ForegroundColor Cyan
    Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan
    
    Write-Host "Your Backend URLs:" -ForegroundColor Yellow
    Write-Host "  Local:  http://localhost:8000" -ForegroundColor White
    Write-Host "  Public: $publicUrl`n" -ForegroundColor Cyan
    
    Write-Host "API Documentation:" -ForegroundColor Yellow
    Write-Host "  Swagger: $publicUrl/docs" -ForegroundColor White
    Write-Host "  ReDoc:   $publicUrl/redoc`n" -ForegroundColor White
    
    Write-Host "Example Endpoints:" -ForegroundColor Yellow
    Write-Host "  Health:     GET  $publicUrl/health" -ForegroundColor White
    Write-Host "  LLM:        POST $publicUrl/llm/generate" -ForegroundColor White
    Write-Host "  LLM (JSON): POST $publicUrl/llm/generate-text" -ForegroundColor White
    Write-Host "  STT:        POST $publicUrl/stt/transcribe" -ForegroundColor White
    Write-Host "  TTS:        POST $publicUrl/tts/speak" -ForegroundColor White
    Write-Host "  Disease:    POST $publicUrl/predict" -ForegroundColor White
    Write-Host "  Crop:       POST $publicUrl/recommend-crop`n" -ForegroundColor White
    
    Write-Host "Test with curl:" -ForegroundColor Yellow
    Write-Host "  curl.exe -X POST '$publicUrl/llm/generate-text' ``" -ForegroundColor White
    Write-Host "    -H 'Content-Type: application/json' ``" -ForegroundColor White
    Write-Host "    -d '{`"text`":`"Hello`",`"max_tokens`":100}'`n" -ForegroundColor White
    
    Write-Host "ngrok Dashboard:" -ForegroundColor Yellow
    Write-Host "  http://localhost:4040`n" -ForegroundColor White
    
    Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan
    
    # Copy URL to clipboard
    Set-Clipboard -Value $publicUrl
    Write-Host "✓ Public URL copied to clipboard!" -ForegroundColor Green
    Write-Host "  You can now share this URL with your frontend or test tools.`n" -ForegroundColor White
    
}
catch {
    Write-Host "`n⚠ Could not get ngrok URL from API" -ForegroundColor Yellow
    Write-Host "Please check the ngrok window for your public URL`n" -ForegroundColor Yellow
    Write-Host "Or visit: http://localhost:4040 to see the ngrok dashboard`n" -ForegroundColor White
}

Write-Host "═══════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "                           ALL SET!" -ForegroundColor Green
Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan

Write-Host "Your backend is now accessible worldwide via ngrok!" -ForegroundColor Green
Write-Host "Keep both windows (backend & ngrok) open while using the service.`n" -ForegroundColor Yellow
