# Windows PowerShell Setup Script for Lead Engine Backend
# Run this with: .\setup_windows.ps1

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Lead Engine Backend - Windows Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "[1/7] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ ERROR: Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.11+ from https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}
Write-Host ""

# Check pip
Write-Host "[2/7] Checking pip..." -ForegroundColor Yellow
try {
    $pipVersion = python -m pip --version 2>&1
    Write-Host "✓ $pipVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ ERROR: pip is not installed" -ForegroundColor Red
    exit 1
}
Write-Host ""

# Create virtual environment
Write-Host "[3/7] Creating virtual environment..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "✓ Virtual environment created!" -ForegroundColor Green
} else {
    Write-Host "ℹ Virtual environment already exists" -ForegroundColor Cyan
}
Write-Host ""

# Activate virtual environment
Write-Host "[4/7] Activating virtual environment..." -ForegroundColor Yellow
try {
    & .\venv\Scripts\Activate.ps1
    Write-Host "✓ Virtual environment activated" -ForegroundColor Green
} catch {
    Write-Host "⚠ Could not activate virtual environment" -ForegroundColor Yellow
    Write-Host "You may need to run: Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" -ForegroundColor Yellow
}
Write-Host ""

# Upgrade pip
Write-Host "[5/7] Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip | Out-Null
Write-Host "✓ pip upgraded" -ForegroundColor Green
Write-Host ""

# Install dependencies
Write-Host "[6/7] Installing Python packages (this may take 5-10 minutes)..." -ForegroundColor Yellow
Write-Host "Please wait..." -ForegroundColor Cyan
$installResult = pip install -r requirements.txt 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ All packages installed successfully!" -ForegroundColor Green
} else {
    Write-Host "✗ Some packages failed to install" -ForegroundColor Red
    Write-Host "Try running manually: pip install -r requirements.txt" -ForegroundColor Yellow
}
Write-Host ""

# Install Playwright browsers
Write-Host "[7/7] Installing Playwright browsers..." -ForegroundColor Yellow
$playwrightResult = playwright install chromium 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Playwright browsers installed!" -ForegroundColor Green
} else {
    Write-Host "⚠ Playwright installation had issues" -ForegroundColor Yellow
    Write-Host "Try running: python -m playwright install chromium" -ForegroundColor Yellow
}
Write-Host ""

# Create .env file
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠ IMPORTANT: Edit .env file with your API credentials!" -ForegroundColor Yellow
} else {
    Write-Host "ℹ .env file already exists" -ForegroundColor Cyan
}
Write-Host ""

# Create logs directory
if (-not (Test-Path "logs")) {
    New-Item -ItemType Directory -Path "logs" | Out-Null
    Write-Host "✓ Logs directory created" -ForegroundColor Green
}

# Summary
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Edit .env file with your API credentials" -ForegroundColor White
Write-Host "2. Set up Supabase database (see WINDOWS_INSTALLATION.md)" -ForegroundColor White
Write-Host "3. Run: uvicorn app.main:app --reload" -ForegroundColor White
Write-Host ""
Write-Host "For detailed instructions, read WINDOWS_INSTALLATION.md" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")