# Development setup script for demand-ts-generators
# Usage: Run from repository root: .\scripts\dev_setup.ps1

$ErrorActionPreference = "Stop"
$VenvDir = ".venv"

Write-Host "=== Development Environment Setup ===" -ForegroundColor Cyan

# Step 1: Remove existing venv if present
if (Test-Path $VenvDir) {
    Write-Host "Removing existing virtual environment..." -ForegroundColor Yellow
    try {
        Get-ChildItem -Path $VenvDir -Recurse -File | ForEach-Object { $_.Attributes = 'Normal' }
        Remove-Item -Path $VenvDir -Recurse -Force -ErrorAction Stop
    }
    catch {
        Write-Host "Warning: Could not fully remove existing venv (files may be in use)." -ForegroundColor Yellow
        Write-Host "Please close any Python processes and VS Code terminals, then try again." -ForegroundColor Yellow
        Write-Host "Or manually delete: $VenvDir" -ForegroundColor Yellow
        exit 1
    }
}

# Step 2: Create virtual environment using uv (has its own Python with SSL)
Write-Host "Creating virtual environment with uv..." -ForegroundColor Green
uv venv

if (-not (Test-Path "$VenvDir\Scripts\python.exe")) {
    Write-Host "Error: Virtual environment creation failed!" -ForegroundColor Red
    exit 1
}

# Step 3: Install project dependencies using uv
Write-Host "Installing project with notebook dependencies..." -ForegroundColor Green
uv pip install -e ".[notebooks]"

# Step 4: Install ipykernel and register Jupyter kernel
Write-Host "Registering Jupyter kernel for VS Code..." -ForegroundColor Green
uv pip install ipykernel
& "$VenvDir\Scripts\python.exe" -m ipykernel install --user --name "demand-ts-generators" --display-name "Python (demand-ts-generators)"

# Step 6: Verify installation
Write-Host "`n=== Verification ===" -ForegroundColor Cyan
& "$VenvDir\Scripts\python.exe" --version
Write-Host "Installed packages:" -ForegroundColor Green
& "$VenvDir\Scripts\python.exe" -m pip list | Select-String -Pattern "demand-ts-generators|ipykernel|jupyter|notebook"

Write-Host "`n=== Setup Complete ===" -ForegroundColor Green
Write-Host "To activate the environment in PowerShell, run:" -ForegroundColor Yellow
Write-Host "    .venv\Scripts\Activate.ps1"
Write-Host "`nTo use in VS Code:" -ForegroundColor Yellow
Write-Host "1. Press Ctrl+Shift+P"
Write-Host "2. Type 'Python: Select Interpreter'"
Write-Host "3. Select the interpreter at: .venv\Scripts\python.exe"
Write-Host "`nTo start Jupyter:" -ForegroundColor Yellow
Write-Host "    jupyter notebook"
Write-Host "or"
Write-Host "    jupyter lab"
