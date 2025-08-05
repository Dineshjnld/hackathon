# Visual Understanding Chat Assistant - Development Startup Script (PowerShell)
# This script starts both backend and frontend in development mode

param(
    [switch]$SkipChecks = $false
)

Write-Host "🚀 Starting Visual Understanding Chat Assistant" -ForegroundColor Cyan
Write-Host "=============================================" -ForegroundColor Cyan

# Function to check if command exists
function Test-Command {
    param($Command)
    $null = Get-Command $Command -ErrorAction SilentlyContinue
    return $?
}

# Function to check if port is available
function Test-Port {
    param($Port)
    try {
        $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Any, $Port)
        $listener.Start()
        $listener.Stop()
        return $true
    }
    catch {
        return $false
    }
}

if (-not $SkipChecks) {
    # Check prerequisites
    Write-Host "Checking prerequisites..." -ForegroundColor Blue

    if (-not (Test-Command python)) {
        Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
        exit 1
    }

    if (-not (Test-Command node)) {
        Write-Host "Error: Node.js is not installed or not in PATH" -ForegroundColor Red
        exit 1
    }

    if (-not (Test-Command npm)) {
        Write-Host "Error: npm is not installed or not in PATH" -ForegroundColor Red
        exit 1
    }

    # Check if .env file exists
    if (-not (Test-Path ".env")) {
        Write-Host "Warning: .env file not found" -ForegroundColor Yellow
        Write-Host "Creating .env file from template..." -ForegroundColor Yellow
        
        @"
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Application Configuration
APP_ENV=development
DEBUG=true

# Database Configuration
DATABASE_URL=sqlite:///./conversations.db

# Video Processing Configuration
MAX_VIDEO_DURATION=120
MAX_FILE_SIZE=104857600
UPLOAD_DIRECTORY=uploads
PROCESSED_DIRECTORY=processed

# AI Configuration
AI_MODEL=gpt-4-vision-preview
AI_MAX_TOKENS=1000
AI_TEMPERATURE=0.7
CONTEXT_WINDOW=10

# Server Configuration
HOST=0.0.0.0
PORT=8000
RELOAD=true
"@ | Out-File -FilePath ".env" -Encoding UTF8
        
        Write-Host "Please edit .env file with your OpenAI API key" -ForegroundColor Yellow
        Write-Host "Press any key to continue after editing .env..." -ForegroundColor Yellow
        $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    }

    # Check if OpenAI API key is set
    $envContent = Get-Content ".env" -Raw
    if ($envContent -match "OPENAI_API_KEY=your_openai_api_key_here") {
        Write-Host "Error: Please set your OpenAI API key in .env file" -ForegroundColor Red
        exit 1
    }

    # Check if ports are available
    if (-not (Test-Port 8000)) {
        Write-Host "Error: Port 8000 is already in use" -ForegroundColor Red
        exit 1
    }

    if (-not (Test-Port 3000)) {
        Write-Host "Error: Port 3000 is already in use" -ForegroundColor Red
        exit 1
    }
}

# Create necessary directories
Write-Host "Creating directories..." -ForegroundColor Blue
New-Item -ItemType Directory -Force -Path "uploads", "processed", "logs" | Out-Null

# Setup Python virtual environment
Write-Host "Setting up Python environment..." -ForegroundColor Blue
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Gray
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Gray
& ".\venv\Scripts\Activate.ps1"

# Install Python dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Gray
python -m pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
Write-Host "Initializing database..." -ForegroundColor Blue
python -c @"
import asyncio
from backend.conversation_manager import ConversationManager
asyncio.run(ConversationManager().initialize_database())
print('Database initialized successfully')
"@

# Setup frontend
Write-Host "Setting up frontend..." -ForegroundColor Blue
Push-Location frontend

if (-not (Test-Path "node_modules")) {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Gray
    npm install
}

Pop-Location

# Start backend in background
Write-Host "Starting backend server..." -ForegroundColor Green
$backendJob = Start-Job -ScriptBlock {
    Set-Location $using:PWD
    & ".\venv\Scripts\Activate.ps1"
    python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
}

# Wait for backend to start
Start-Sleep -Seconds 5

# Start frontend in background
Write-Host "Starting frontend server..." -ForegroundColor Green
$frontendJob = Start-Job -ScriptBlock {
    Set-Location "$using:PWD\frontend"
    npm start
}

# Wait for services to be ready
Write-Host "Waiting for services to be ready..." -ForegroundColor Blue
Start-Sleep -Seconds 10

# Check if backend is running
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health" -UseBasicParsing -TimeoutSec 5
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ Backend is running at http://localhost:8000" -ForegroundColor Green
        Write-Host "📖 API Documentation: http://localhost:8000/docs" -ForegroundColor Green
    }
}
catch {
    Write-Host "❌ Backend failed to start" -ForegroundColor Red
}

Write-Host "✅ Frontend should be starting at http://localhost:3000" -ForegroundColor Green

Write-Host ""
Write-Host "🎉 Visual Understanding Chat Assistant is starting!" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
Write-Host "Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "Frontend UI: http://localhost:3000" -ForegroundColor White
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
Write-Host "Press Ctrl+C to stop all services" -ForegroundColor Yellow

# Function to cleanup on exit
function Stop-Services {
    Write-Host ""
    Write-Host "Stopping services..." -ForegroundColor Yellow
    
    if ($backendJob) {
        Stop-Job $backendJob -ErrorAction SilentlyContinue
        Remove-Job $backendJob -ErrorAction SilentlyContinue
    }
    
    if ($frontendJob) {
        Stop-Job $frontendJob -ErrorAction SilentlyContinue
        Remove-Job $frontendJob -ErrorAction SilentlyContinue
    }
    
    # Kill any remaining processes
    Get-Process | Where-Object { $_.ProcessName -like "*uvicorn*" -or $_.ProcessName -like "*node*" } | 
        Where-Object { $_.MainWindowTitle -like "*backend*" -or $_.CommandLine -like "*npm start*" } |
        Stop-Process -Force -ErrorAction SilentlyContinue
    
    Write-Host "Services stopped" -ForegroundColor Green
}

# Handle Ctrl+C
try {
    # Keep script running and monitor jobs
    while ($true) {
        Start-Sleep -Seconds 5
        
        # Check if jobs are still running
        if ($backendJob.State -eq "Failed") {
            Write-Host "Backend job failed" -ForegroundColor Red
            break
        }
        
        if ($frontendJob.State -eq "Failed") {
            Write-Host "Frontend job failed" -ForegroundColor Red
            break
        }
    }
}
finally {
    Stop-Services
} 