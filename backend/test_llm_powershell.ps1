# PowerShell script to test LLM endpoint
# Run this after starting the server

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "LLM ENDPOINT TEST (PowerShell)" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

# Test if server is running
try {
    Write-Host "Testing server connection..." -ForegroundColor Yellow
    $healthCheck = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -ErrorAction Stop
    Write-Host "✓ Server is running!`n" -ForegroundColor Green
}
catch {
    Write-Host "✗ Server not running!" -ForegroundColor Red
    Write-Host "Start the server first with: python run_server.py`n" -ForegroundColor Yellow
    exit
}

# Test 1: Text input using multipart form data
Write-Host "TEST 1: Text Input to LLM" -ForegroundColor Cyan
Write-Host "------------------------------------------------------------" -ForegroundColor Gray

try {
    # Create multipart form data
    $boundary = [System.Guid]::NewGuid().ToString()
    $LF = "`r`n"
    
    $bodyLines = (
        "--$boundary",
        "Content-Disposition: form-data; name=`"text`"",
        "",
        "Hello, how are you?",
        "--$boundary",
        "Content-Disposition: form-data; name=`"max_tokens`"",
        "",
        "100",
        "--$boundary--"
    ) -join $LF
    
    Write-Host "Sending request..." -ForegroundColor Yellow
    $response = Invoke-RestMethod -Uri "http://localhost:8000/llm/generate" `
        -Method Post `
        -ContentType "multipart/form-data; boundary=$boundary" `
        -Body $bodyLines `
        -TimeoutSec 60
    
    Write-Host "`n✓ SUCCESS!" -ForegroundColor Green
    Write-Host "Generated Text: $($response.text)" -ForegroundColor White
    Write-Host "Tokens Generated: $($response.tokens_generated)" -ForegroundColor White
    Write-Host "Input Type: $($response.input_type)" -ForegroundColor White
    Write-Host "Success: $($response.success)`n" -ForegroundColor White
    
}
catch {
    Write-Host "`n✗ FAILED!" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)`n" -ForegroundColor Red
}

# Test 2: JSON endpoint
Write-Host "TEST 2: JSON Text-Only Endpoint" -ForegroundColor Cyan
Write-Host "------------------------------------------------------------" -ForegroundColor Gray

try {
    $jsonBody = @{
        text        = "What is photosynthesis?"
        max_tokens  = 150
        temperature = 0.7
    } | ConvertTo-Json
    
    Write-Host "Sending JSON request..." -ForegroundColor Yellow
    $response = Invoke-RestMethod -Uri "http://localhost:8000/llm/generate-text" `
        -Method Post `
        -ContentType "application/json" `
        -Body $jsonBody `
        -TimeoutSec 60
    
    Write-Host "`n✓ SUCCESS!" -ForegroundColor Green
    Write-Host "Generated Text: $($response.text)" -ForegroundColor White
    Write-Host "Tokens Generated: $($response.tokens_generated)" -ForegroundColor White
    Write-Host "Success: $($response.success)`n" -ForegroundColor White
    
}
catch {
    Write-Host "`n✗ FAILED!" -ForegroundColor Red
    Write-Host "Error: $($_.Exception.Message)`n" -ForegroundColor Red
}

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Tests completed!" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan
