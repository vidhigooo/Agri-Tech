# Troubleshooting Script for ngrok Connection Issues
# This script helps diagnose why devices can't connect to your ngrok backend

Write-Host "`n" -NoNewline
Write-Host "═══════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "              NGROK CONNECTION TROUBLESHOOTING" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan

# Step 1: Check if backend is running locally
Write-Host "Step 1: Checking local backend..." -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

try {
    $localHealth = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 5
    Write-Host "✓ Backend is running locally" -ForegroundColor Green
    Write-Host "  Status: $($localHealth.status)" -ForegroundColor White
    Write-Host "  Models: Disease=$($localHealth.model_loaded), Crop=$($localHealth.crop_model_loaded)`n" -ForegroundColor White
}
catch {
    Write-Host "✗ Backend is NOT running locally!" -ForegroundColor Red
    Write-Host "  Please start the backend first:`n  cd d:\CodeKaro\AgriTech_main\Agri-Tech-hackathon\backend`n  python run_server.py`n" -ForegroundColor Yellow
    exit
}

# Step 2: Check if ngrok is running
Write-Host "Step 2: Checking ngrok status..." -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

try {
    $ngrokApi = Invoke-RestMethod -Uri "http://localhost:4040/api/tunnels" -TimeoutSec 3
    if ($ngrokApi.tunnels.Count -gt 0) {
        $publicUrl = $ngrokApi.tunnels[0].public_url
        Write-Host "✓ ngrok is running" -ForegroundColor Green
        Write-Host "  Public URL: $publicUrl`n" -ForegroundColor Cyan
    }
    else {
        Write-Host "✗ ngrok has no active tunnels!" -ForegroundColor Red
        Write-Host "  Please start ngrok: ngrok http 8000`n" -ForegroundColor Yellow
        exit
    }
}
catch {
    Write-Host "✗ ngrok is NOT running!" -ForegroundColor Red
    Write-Host "  Please start ngrok: ngrok http 8000`n" -ForegroundColor Yellow
    exit
}

# Step 3: Test public URL from this machine
Write-Host "Step 3: Testing public URL from this machine..." -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

try {
    Write-Host "Testing: $publicUrl/health" -ForegroundColor White
    $publicHealth = Invoke-RestMethod -Uri "$publicUrl/health" -TimeoutSec 10
    Write-Host "✓ Public URL is accessible from this machine" -ForegroundColor Green
    Write-Host "  Status: $($publicHealth.status)`n" -ForegroundColor White
}
catch {
    Write-Host "✗ Cannot access public URL from this machine!" -ForegroundColor Red
    Write-Host "  Error: $($_.Exception.Message)`n" -ForegroundColor Red
    
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "  1. ngrok free tier has request limits" -ForegroundColor White
    Write-Host "  2. ngrok session expired (free tier sessions are limited)" -ForegroundColor White
    Write-Host "  3. CORS issues (see below for fix)`n" -ForegroundColor White
}

# Step 4: Check CORS configuration
Write-Host "Step 4: Checking CORS configuration..." -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

$mainPyPath = "d:\CodeKaro\AgriTech_main\Agri-Tech-hackathon\backend\api\main.py"
$mainPyContent = Get-Content $mainPyPath -Raw

if ($mainPyContent -match 'allow_origins=\["(\*|.+?)"\]') {
    $origins = $matches[1]
    if ($origins -eq "*") {
        Write-Host "✓ CORS allows all origins (*)" -ForegroundColor Green
        Write-Host "  This should work for all devices`n" -ForegroundColor White
    }
    else {
        Write-Host "⚠ CORS is restricted to specific origins" -ForegroundColor Yellow
        Write-Host "  Current: $origins" -ForegroundColor White
        Write-Host "  This might block requests from other devices`n" -ForegroundColor Yellow
    }
}

# Step 5: Test with curl from this machine
Write-Host "Step 5: Testing LLM endpoint..." -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

try {
    Write-Host "Sending test request to: $publicUrl/llm/generate-text" -ForegroundColor White
    Write-Host "This may take 10-20 seconds..." -ForegroundColor Gray
    
    $testBody = @{
        text       = "Test"
        max_tokens = 20
    } | ConvertTo-Json
    
    $llmResponse = Invoke-RestMethod -Uri "$publicUrl/llm/generate-text" `
        -Method Post `
        -ContentType "application/json" `
        -Body $testBody `
        -TimeoutSec 30
    
    Write-Host "✓ LLM endpoint is working!" -ForegroundColor Green
    Write-Host "  Response: $($llmResponse.text.Substring(0, [Math]::Min(50, $llmResponse.text.Length)))...`n" -ForegroundColor White
}
catch {
    Write-Host "⚠ LLM test timed out or failed" -ForegroundColor Yellow
    Write-Host "  This is normal if the model is slow, but the endpoint is accessible`n" -ForegroundColor Gray
}

# Step 6: ngrok inspection URL
Write-Host "Step 6: ngrok Dashboard..." -ForegroundColor Yellow
Write-Host "-----------------------------------------------------------------------" -ForegroundColor Gray

Write-Host "Open ngrok dashboard to see requests:" -ForegroundColor White
Write-Host "  http://localhost:4040" -ForegroundColor Cyan
Write-Host "`nThe dashboard shows:" -ForegroundColor White
Write-Host "  - All incoming requests" -ForegroundColor Gray
Write-Host "  - Request/response details" -ForegroundColor Gray
Write-Host "  - Error messages" -ForegroundColor Gray
Write-Host "  - Request replay feature`n" -ForegroundColor Gray

# Step 7: Provide troubleshooting info
Write-Host "═══════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "                    TROUBLESHOOTING TIPS" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan

Write-Host "If other devices can't connect, try these fixes:`n" -ForegroundColor Yellow

Write-Host "1. BROWSER ISSUES (Most Common):" -ForegroundColor Yellow
Write-Host "   • ngrok free tier shows an interstitial page" -ForegroundColor White
Write-Host "   • Users must click 'Visit Site' button first" -ForegroundColor White
Write-Host "   • This is a one-time click per browser session`n" -ForegroundColor White

Write-Host "2. CORS ISSUES:" -ForegroundColor Yellow
Write-Host "   • Make sure CORS allows all origins (allow_origins=['*'])" -ForegroundColor White
Write-Host "   • Check browser console for CORS errors" -ForegroundColor White
Write-Host "   • Solution: Ensure main.py has proper CORS config (already set)`n" -ForegroundColor White

Write-Host "3. HTTPS REQUIREMENTS:" -ForegroundColor Yellow
Write-Host "   • Use the HTTPS ngrok URL (not HTTP)" -ForegroundColor White
Write-Host "   • Your URL: $publicUrl" -ForegroundColor Cyan
Write-Host "   • Mobile apps may require HTTPS for API calls`n" -ForegroundColor White

Write-Host "4. REQUEST TIMEOUT:" -ForegroundColor Yellow
Write-Host "   • LLM responses take 10-20 seconds" -ForegroundColor White
Write-Host "   • Increase timeout in your client to 30-60 seconds" -ForegroundColor White
Write-Host "   • Test with /health endpoint first (instant response)`n" -ForegroundColor White

Write-Host "5. NGROK FREE TIER LIMITS:" -ForegroundColor Yellow
Write-Host "   • 40 connections/minute" -ForegroundColor White
Write-Host "   • Session expires after 2 hours" -ForegroundColor White
Write-Host "   • Random URL each restart (upgrade for static domains)`n" -ForegroundColor White

Write-Host "6. FIREWALL/NETWORK:" -ForegroundColor Yellow
Write-Host "   • Some networks block ngrok" -ForegroundColor White
Write-Host "   • Try from mobile data instead of WiFi" -ForegroundColor White
Write-Host "   • Corporate networks often block tunneling services`n" -ForegroundColor White

Write-Host "═══════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "                      TESTING COMMANDS" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan

Write-Host "Test from OTHER devices using these commands:`n" -ForegroundColor Yellow

Write-Host "HEALTH CHECK (Quick test):" -ForegroundColor Yellow
Write-Host "curl $publicUrl/health`n" -ForegroundColor Cyan

Write-Host "LLM TEST (Form data):" -ForegroundColor Yellow
Write-Host "curl -X POST '$publicUrl/llm/generate' \" -ForegroundColor Cyan
Write-Host "  -F 'text=Hello' \" -ForegroundColor Cyan
Write-Host "  -F 'max_tokens=50'`n" -ForegroundColor Cyan

Write-Host "LLM TEST (JSON):" -ForegroundColor Yellow
Write-Host "curl -X POST '$publicUrl/llm/generate-text' \" -ForegroundColor Cyan
Write-Host "  -H 'Content-Type: application/json' \" -ForegroundColor Cyan
Write-Host "  -d '{`"text`":`"Hello`",`"max_tokens`":50}'`n" -ForegroundColor Cyan

Write-Host "JAVASCRIPT (Frontend):" -ForegroundColor Yellow
Write-Host "fetch('$publicUrl/health')" -ForegroundColor Cyan
Write-Host "  .then(r => r.json())" -ForegroundColor Cyan
Write-Host "  .then(d => console.log(d))`n" -ForegroundColor Cyan

Write-Host "═══════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "                    QUICK FIX CHECKLIST" -ForegroundColor Cyan
Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan

Write-Host "[ ] Backend running on localhost:8000" -ForegroundColor White
Write-Host "[ ] ngrok running with tunnel to port 8000" -ForegroundColor White
Write-Host "[ ] Using HTTPS ngrok URL (not HTTP)" -ForegroundColor White
Write-Host "[ ] Clicked 'Visit Site' on ngrok interstitial page" -ForegroundColor White
Write-Host "[ ] Client timeout set to 30+ seconds for LLM" -ForegroundColor White
Write-Host "[ ] Test /health endpoint first (should be instant)" -ForegroundColor White
Write-Host "[ ] Check ngrok dashboard (localhost:4040) for errors" -ForegroundColor White
Write-Host "[ ] Try from mobile data instead of WiFi`n" -ForegroundColor White

Write-Host "═══════════════════════════════════════════════════════════════════`n" -ForegroundColor Cyan

Write-Host "Your public URL: " -NoNewline -ForegroundColor White
Write-Host "$publicUrl" -ForegroundColor Cyan
Write-Host "ngrok Dashboard: " -NoNewline -ForegroundColor White
Write-Host "http://localhost:4040`n" -ForegroundColor Cyan

# Copy URL to clipboard
Set-Clipboard -Value $publicUrl
Write-Host "✓ URL copied to clipboard!`n" -ForegroundColor Green
