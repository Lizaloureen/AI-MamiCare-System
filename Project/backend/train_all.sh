#!/bin/bash
# Complete training pipeline: Download datasets, process them, and train models

set -e

echo "=== MamiCare Model Training Pipeline ==="
echo ""

# Step 1: Download datasets
echo "Step 1: Downloading datasets..."
python -m backend.app.data.download_data

# Step 2: Process datasets
echo ""
echo "Step 2: Processing datasets for training..."
python -m backend.app.data.process_datasets

# Step 3: Train models
echo ""
echo "Step 3: Training ML models..."
python -m backend.app.ml.train_models

echo ""
echo "=== Training Complete ==="
echo "Models saved to: backend/app/models/trained/"
echo "Metrics available via: GET /api/metrics"

