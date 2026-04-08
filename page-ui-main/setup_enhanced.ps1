# Quick Setup & Test Script for Prompt2Flutter Enhanced

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "🚀 Prompt2Flutter Enhanced - Quick Setup" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

# Step 1: Check Python
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python 3.8+" -ForegroundColor Red
    exit 1
}

# Step 2: Check Flutter
Write-Host "`n[2/5] Checking Flutter installation..." -ForegroundColor Yellow
try {
    $flutterVersion = flutter --version 2>&1 | Select-Object -First 1
    Write-Host "✓ Flutter found: $flutterVersion" -ForegroundColor Green
} catch {
    Write-Host "⚠ Flutter not found. APK building will fail." -ForegroundColor Yellow
    Write-Host "  Install from: https://docs.flutter.dev/get-started/install" -ForegroundColor Yellow
}

# Step 3: Install dependencies
Write-Host "`n[3/5] Installing Python dependencies..." -ForegroundColor Yellow
pip install -r prompt2flutter_requirements.txt --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Dependencies installed successfully" -ForegroundColor Green
} else {
    Write-Host "❌ Failed to install dependencies" -ForegroundColor Red
    exit 1
}

# Step 4: Check API Keys
Write-Host "`n[4/5] Checking API Keys..." -ForegroundColor Yellow

$geminiKey = $env:GEMINI_API_KEY
$groqKey = $env:GROQ_API_KEY

if (-not $geminiKey) {
    Write-Host "⚠ GEMINI_API_KEY not set" -ForegroundColor Yellow
    Write-Host "  Get your key from: https://makersuite.google.com/app/apikey" -ForegroundColor Yellow
    $geminiKey = Read-Host "  Enter your Gemini API Key (or press Enter to skip)"
    if ($geminiKey) {
        $env:GEMINI_API_KEY = $geminiKey
        Write-Host "  ✓ GEMINI_API_KEY set for this session" -ForegroundColor Green
    }
} else {
    Write-Host "✓ GEMINI_API_KEY is set" -ForegroundColor Green
}

if (-not $groqKey) {
    Write-Host "⚠ GROQ_API_KEY not set" -ForegroundColor Yellow
    Write-Host "  Get your key from: https://console.groq.com" -ForegroundColor Yellow
    $groqKey = Read-Host "  Enter your Groq API Key (or press Enter to skip)"
    if ($groqKey) {
        $env:GROQ_API_KEY = $groqKey
        Write-Host "  ✓ GROQ_API_KEY set for this session" -ForegroundColor Green
    }
} else {
    Write-Host "✓ GROQ_API_KEY is set" -ForegroundColor Green
}

# Step 5: Summary
Write-Host "`n[5/5] Setup Summary" -ForegroundColor Yellow
Write-Host "============================================================" -ForegroundColor Cyan

$canRunEnhanced = $geminiKey -and $groqKey
$canRunClassic = $groqKey

if ($canRunEnhanced) {
    Write-Host "✅ Enhanced Version: READY" -ForegroundColor Green
    Write-Host "   - Gemini AI feature analysis" -ForegroundColor Gray
    Write-Host "   - Grok AI code generation" -ForegroundColor Gray
} else {
    Write-Host "⚠ Enhanced Version: NOT READY (missing API keys)" -ForegroundColor Yellow
}

if ($canRunClassic) {
    Write-Host "✅ Classic Version: READY" -ForegroundColor Green
    Write-Host "   - Direct Grok AI generation" -ForegroundColor Gray
} else {
    Write-Host "❌ Classic Version: NOT READY (missing GROQ_API_KEY)" -ForegroundColor Red
}

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "📚 Next Steps:" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

if ($canRunEnhanced -or $canRunClassic) {
    Write-Host "1. Start the server:" -ForegroundColor White
    Write-Host "   python prompt2flutter_app.py`n" -ForegroundColor Green
    
    Write-Host "2. Open in browser:" -ForegroundColor White
    if ($canRunEnhanced) {
        Write-Host "   http://localhost:5002 (Enhanced)" -ForegroundColor Green
    }
    if ($canRunClassic) {
        Write-Host "   http://localhost:5002/classic (Classic)" -ForegroundColor Green
    }
    
    Write-Host "`n3. Read the documentation:" -ForegroundColor White
    Write-Host "   ENHANCED_SETUP_GUIDE.md`n" -ForegroundColor Green
    
    $startNow = Read-Host "`nStart the server now? (Y/n)"
    if ($startNow -ne 'n' -and $startNow -ne 'N') {
        Write-Host "`nStarting server...`n" -ForegroundColor Green
        python prompt2flutter_app.py
    }
} else {
    Write-Host "❌ Cannot start server without API keys" -ForegroundColor Red
    Write-Host "`nPlease set your API keys:" -ForegroundColor Yellow
    Write-Host "`$env:GEMINI_API_KEY = `"your-key`"" -ForegroundColor Gray
    Write-Host "`$env:GROQ_API_KEY = `"your-key`"`n" -ForegroundColor Gray
}
