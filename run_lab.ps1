Write-Host "Checking System Requirements..." -ForegroundColor Cyan

if (-not (Test-Path "venv")) {
    Write-Host "Creating Virtual Environment (venv)..." -ForegroundColor Yellow
    python -m venv venv
}

Write-Host "Activating Virtual Environment..." -ForegroundColor Green
.\venv\Scripts\Activate.ps1

Write-Host "Installing High-Performance Libraries (CoolProp, Plotly)..." -ForegroundColor Yellow
pip install -r requirements.txt

Write-Host "Launching Visual Flex Simulator..." -ForegroundColor Cyan
streamlit run app.py