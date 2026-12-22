# ProBuild Supply E-Commerce Assistant Startup Script

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "  PROBUILD SUPPLY - E-COMMERCE ASSISTANT                " -ForegroundColor Yellow
Write-Host "==========================================================" -ForegroundColor Cyan

# Check if Ollama process is running
$ollamaProc = Get-Process ollama* -ErrorAction SilentlyContinue
if (-not $ollamaProc) {
    Write-Host "[!] Note: Ollama background service does not appear to be active." -ForegroundColor Yellow
    Write-Host "    To enable real-time local LLM responses, run 'ollama serve' in another terminal." -ForegroundColor DarkGray
    Write-Host "    (The assistant uses local direct search mode until Ollama connects)" -ForegroundColor DarkGray
} else {
    Write-Host "[+] Ollama service is active!" -ForegroundColor Green
}

# Run Streamlit
Write-Host "`n[*] Starting Streamlit application..." -ForegroundColor Cyan
& ".\.venv\Scripts\streamlit.exe" run app.py
