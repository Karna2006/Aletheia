<<<<<<< HEAD
# setup.ps1 - PowerShell Helper script to initialize the project on Windows

Write-Host "Setting up Aletheia environment..." -ForegroundColor Cyan

# 1. Create Virtual Environment
if (-Not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "Created virtual environment 'venv'." -ForegroundColor Green
}

# 2. Activate and Install Dependencies
Write-Host "Activating virtual environment and installing dependencies..." -ForegroundColor Cyan
# Execute the activation script then install inside the same powershell session
& .\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Running instructions
Write-Host "--------------------------------------------------------" -ForegroundColor Yellow
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "To run the backend (FastAPI):"
Write-Host "  .\venv\Scripts\Activate.ps1; uvicorn api.main:app --reload"
Write-Host ""
Write-Host "To run the frontend (Streamlit):"
Write-Host "  .\venv\Scripts\Activate.ps1; streamlit run ui/app.py"
Write-Host ""
Write-Host "Do not forget to set up your Supabase database schema matching"
Write-Host "the specs before running the system!"
Write-Host "--------------------------------------------------------" -ForegroundColor Yellow
=======
Write-Host "Creating Python virtual environment..."
python -m venv venv

Write-Host "Activating virtual environment..."
.\venv\Scripts\activate

Write-Host "Installing requirements..."
python -m pip install --upgrade pip
pip install -r requirements.txt

if (!(Test-Path .env)) {
    Write-Host "Copying .env.example to .env..."
    Copy-Item .env.example .env
    Write-Host "IMPORTANT: Please open .env and add your GROQ_API_KEY before running searches." -ForegroundColor Yellow
} else {
    Write-Host ".env file already exists."
}

Write-Host "Running Streamlit Application..."
streamlit run ui\app.py
>>>>>>> 0fb448ea (Research Agent)
