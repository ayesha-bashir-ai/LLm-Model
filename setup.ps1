Write-Host "⚔️ Setting up Courage Is Calling Chatbot..."

# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Create directories
New-Item -ItemType Directory -Force data\raw, models\fine_tuned, logs, static | Out-Null

# Check book file
if (!(Test-Path "data\raw\courage_is_calling.txt")) {
    Write-Host "⚠️ WARNING: Book file missing in data\raw"
    Write-Host "Please add: courage_is_calling.txt"
}

Write-Host ""
Write-Host "✅ Setup complete!"
Write-Host ""
Write-Host "NEXT STEPS:"
Write-Host "1. Add book file"
Write-Host "2. Train model: python src\training\fine_tune.py"
Write-Host "3. Run UI: python src\chat\app.py"
Write-Host "4. Run API: python src\api\server.py"
Write-Host ""
Write-Host "Open: http://localhost:7860"
