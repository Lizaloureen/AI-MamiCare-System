# Complete training pipeline: Download datasets, process them, and train models

Write-Host "=== MamiCare Model Training Pipeline ===" -ForegroundColor Cyan
Write-Host ""

# Step 1: Download datasets
Write-Host "Step 1: Downloading datasets..." -ForegroundColor Yellow
python -m backend.app.data.download_data

# Step 2: Process datasets
Write-Host ""
Write-Host "Step 2: Processing datasets for training..." -ForegroundColor Yellow
python -m backend.app.data.process_datasets

# Step 3: Train models
Write-Host ""
Write-Host "Step 3: Training ML models..." -ForegroundColor Yellow
python -m backend.app.ml.train_models

Write-Host ""
Write-Host "=== Training Complete ===" -ForegroundColor Green
Write-Host "Models saved to: backend/app/models/trained/"
Write-Host "Metrics available via: GET /api/metrics"

