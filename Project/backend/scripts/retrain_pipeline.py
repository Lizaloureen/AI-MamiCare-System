#!/usr/bin/env python3
"""
Convenience orchestrator that refreshes datasets, retrains all ML models,
and rebuilds the RAG index in one command.

Usage:
    python backend/scripts/retrain_pipeline.py [--skip-rag]
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import List, Sequence, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_step(label: str, command: Sequence[str]) -> None:
    print(f"\n=== {label} ===")
    print(" ".join(command))
    process = subprocess.run(command, cwd=PROJECT_ROOT.parent, check=False)
    if process.returncode != 0:
        raise SystemExit(f"Step '{label}' failed with exit code {process.returncode}.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-rag",
        action="store_true",
        help="Skip rebuilding the RAG FAISS index (useful when only ML datasets changed).",
    )
    args = parser.parse_args()

    steps: List[Tuple[str, List[str]]] = [
        ("Processing datasets", [sys.executable, "-m", "backend.app.data.process_datasets"]),
        ("Retraining ML models", [sys.executable, "-m", "backend.app.ml.train_models"]),
    ]

    if not args.skip_rag:
        steps.append(("Rebuilding RAG index", [sys.executable, "-m", "backend.app.rag.build_index"]))

    for label, command in steps:
        run_step(label, command)

    print("\nPipeline complete. Restart FastAPI to load the fresh artifacts.")


if __name__ == "__main__":
    main()
