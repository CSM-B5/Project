
"""
BraTS 2023 Adult GLI - Training Dataset Verification

Checks required files, image geometry, orientation,
and segmentation labels.

Run from the repository root:
    python Adult_GLI/Scripts/01_dataset_verification.py
"""

import csv
from pathlib import Path

import nibabel as nib
import numpy as np

from config import TRAIN_DIR, RESULTS_DIR

REPORT_PATH = RESULTS_DIR / "training_dataset_verification.csv"

REQUIRED_SUFFIXES = ["seg", "t1c", "t1n", "t2f", "t2w"]
EXPECTED_LABELS = {0, 1, 2, 3}


def check_scan(scan_dir):
    """Verify one scan folder and return a dictionary for the CSV report."""
    scan_id = scan_dir.name

    result = {
        "scan_id": scan_id,
        "status": "PASS",
        "missing_files": "",
        "shape": "",
        "spacing": "",
        "orientation": "",
        "segmentation_labels": "",
        "issues": "",
    }

    issues = []

    expected_files = {
        suffix: scan_dir / f"{scan_id}-{suffix}.nii.gz"
        for suffix in REQUIRED_SUFFIXES
    }

    missing = [
        suffix
        for suffix, path in expected_files.items()
        if not path.is_file()
    ]

    result["missing_files"] = ";".join(missing)

    if missing:
        issues.append("Missing required file(s)")
        result["status"] = "FAIL"
        result["issues"] = "; ".join(issues)
        return result

    reference_shape = None
    reference_spacing = None
    reference_orientation = None

    for suffix, file_path in expected_files.items():
        try:
            image = nib.load(str(file_path))

            shape = tuple(int(x) for x in image.shape[:3])
            spacing = tuple(
                round(float(x), 5)
                for x in image.header.get_zooms()[:3]
            )
            orientation = "".join(nib.aff2axcodes(image.affine))

            if len(image.shape) != 3:
                issues.append(
                    f"{suffix}: expected 3D image, got shape {image.shape}"
                )

            if reference_shape is None:
                reference_shape = shape
                reference_spacing = spacing
                reference_orientation = orientation
            else:
                if shape != reference_shape:
                    issues.append(f"{suffix}: shape differs from other files")

                if spacing != reference_spacing:
                    issues.append(f"{suffix}: spacing differs from other files")

                if orientation != reference_orientation:
                    issues.append(
                        f"{suffix}: orientation differs from other files"
                    )

            if suffix == "seg":
                labels = set(
                    int(value)
                    for value in np.unique(
                        np.asanyarray(image.dataobj)
                    )
                )

                result["segmentation_labels"] = ";".join(
                    str(value) for value in sorted(labels)
                )

                unexpected = labels - EXPECTED_LABELS

                if unexpected:
                    issues.append(
                        "Unexpected segmentation label(s): "
                        + ", ".join(
                            str(x) for x in sorted(unexpected)
                        )
                    )

        except Exception as exc:
            issues.append(
                f"{suffix}: read error: {type(exc).__name__}: {exc}"
            )

    if reference_shape is not None:
        result["shape"] = "x".join(map(str, reference_shape))
        result["spacing"] = "x".join(map(str, reference_spacing))
        result["orientation"] = reference_orientation

    if issues:
        result["status"] = "FAIL"
        result["issues"] = "; ".join(issues)

    return result


def main():
    if not TRAIN_DIR.is_dir():
        raise FileNotFoundError(
            f"Training folder not found:\n{TRAIN_DIR}"
        )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    scan_folders = sorted(
        path for path in TRAIN_DIR.iterdir()
        if path.is_dir()
    )

    if not scan_folders:
        raise RuntimeError(
            f"No scan folders found in:\n{TRAIN_DIR}"
        )

    print(f"Training directory: {TRAIN_DIR}")
    print(f"Scan folders found: {len(scan_folders)}")
    print("Starting verification. Please wait...\n")

    rows = []

    for index, scan_dir in enumerate(scan_folders, start=1):
        row = check_scan(scan_dir)
        rows.append(row)

        if index == 1 or index % 50 == 0 or index == len(scan_folders):
            print(
                f"Processed {index}/{len(scan_folders)} "
                f"| Current scan: {scan_dir.name} "
                f"| Status: {row['status']}"
            )

    fieldnames = [
        "scan_id",
        "status",
        "missing_files",
        "shape",
        "spacing",
        "orientation",
        "segmentation_labels",
        "issues",
    ]

    with REPORT_PATH.open(
        "w", newline="", encoding="utf-8-sig"
    ) as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    passed = sum(row["status"] == "PASS" for row in rows)
    failed = len(rows) - passed

    print("\n========== VERIFICATION SUMMARY ==========")
    print(f"Total scan folders : {len(rows)}")
    print(f"PASS               : {passed}")
    print(f"FAIL               : {failed}")
    print(f"CSV report         : {REPORT_PATH}")
    print("===========================================")
    print("Note: This checks scan folders, not unique patient counts.")


if __name__ == "__main__":
    main()
