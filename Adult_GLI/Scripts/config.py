import os
from pathlib import Path

_root = os.environ.get("BRATS_ADULT_ROOT")

if not _root:
    raise RuntimeError(
        "Please set BRATS_ADULT_ROOT to your Adult GLI dataset folder."
    )

ADULT_DIR = Path(_root)

# Dataset input folders
TRAIN_DIR = (
    ADULT_DIR / "Raw" / "TrainingData"
    / "ASNR-MICCAI-BraTS2023-GLI-Challenge-TrainingData"
)

VALIDATION_DIR = (
    ADULT_DIR / "Raw" / "ValidationData"
    / "ASNR-MICCAI-BraTS2023-GLI-Challenge-ValidationData"
)

# Project folder inside the GitHub repository
PROJECT_DIR = Path(__file__).resolve().parents[1]
RESULTS_DIR = PROJECT_DIR / "Results"

# Common names used by the analysis scripts
BASE_PATH = ADULT_DIR
BASE_DIR = TRAIN_DIR
TRAIN_PATH = TRAIN_DIR
VAL_PATH = VALIDATION_DIR
OUTPUT_PATH = RESULTS_DIR
RESULT_DIR = RESULTS_DIR