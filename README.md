

# AI-LLM Based Medical Imaging Classification and Segmentation

A final-year project for analyzing adult glioma MRI data and providing an AI-assisted brain tumour classification and segmentation workflow.

> **Disclaimer:** This repository is a research prototype and is not a medical device. It must not be used for clinical diagnosis or real patient treatment.

## Overview

This project combines:

- **BraTS 2023 Adult Glioma dataset analysis**
- **Brain MRI classification**
- **Tumour segmentation**
- **AI-assisted medical reporting**
- **Role-based web application access**

The system supports Admin, Doctor, Radiologist, and Patient workflows.

## Key Features

- Brain MRI upload and processing
- Glioma, Meningioma, Pituitary Tumour, and No Tumour classification
- Tumour segmentation mask generation
- Dice and IoU score calculation when ground-truth masks are available
- AI-generated report drafts
- Doctor approval and editing workflow
- Role-based dashboard access
- Patient, doctor, radiologist, and admin management
- Activity logging and secure authentication
- FastAPI backend with SQLite storage
- React/Vite frontend integration files

## Repository Structure

```text
Project/
├── Adult_GLI/
│   ├── Research_Papers/
│   ├── Results/
│   ├── Scripts/
│   └── README.md
├── backend/
│   ├── app/
│   ├── frontend-integration/
│   ├── storage/
│   ├── tests/
│   ├── Dockerfile
│   └── README.md
├── 2201.01266v1.pdf
├── 2404.09556v1.pdf
├── 2503.07766v1.pdf
├── Abstract.pdf
└── README.md
```

## Dataset Analysis

The `Adult_GLI` module analyzes the BraTS 2023 Adult Glioma dataset:

- 1,251 training scans
- 219 validation scans
- T1C, T1N, T2F, and T2W MRI modalities
- Segmentation masks for training scans
- Dataset and identifier verification
- Segmentation label analysis
- MRI modality analysis
- Intensity outlier detection
- Suspicious scan investigation
- NIfTI intensity scaling checks

The original medical imaging dataset is not included due to its size.

## Backend Setup

```bash
cd backend
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload --port 8000
```

Linux/macOS environment file:

```bash
cp .env.example .env
```

API documentation:

```text
http://localhost:8000/docs
```

## Dataset Scripts

Set the dataset location:

```cmd
set BRATS_ADULT_ROOT=E:\BraTs2023\Adult
```

Run an analysis script from the repository root:

```bash
python Adult_GLI/Scripts/01_dataset_verification.py
```

Available scripts cover dataset verification, scan distribution, segmentation labels, modality intensity, outlier detection, suspicious scans, and intensity scaling.

Install analysis dependencies:

```bash
pip install numpy pandas nibabel
```

## Demo Accounts

Development-only demo accounts are documented in [`backend/README.md`](backend/README.md). Demo passwords should not be used in a production environment.

## Backend Testing

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

## Current Status

- BraTS dataset verification is complete
- Exploratory dataset quality analysis is complete
- CSV reports and analysis scripts are available
- FastAPI backend is implemented
- Role-based workflows are implemented
- Frontend integration files are available
- Real MRI classification and segmentation models are not yet integrated
- The project is not ready for clinical use

## Security and Privacy

- Use HTTPS for deployed environments
- De-identify or anonymize medical data
- Do not commit real patient images or model weights
- Replace demo accounts and default secrets
- Use an appropriate database and migration system for production
- Obtain required ethical, regulatory, and institutional approvals before using real medical data

## License

Add the project license or institutional usage terms before publishing this repository.
