"""
BraTS 2023 Adult GLI - Validation Dataset Verification

Checks the four MRI modalities in every validation scan folder.
Validation scans are expected not to contain segmentation masks.

Run from Anaconda Prompt:
    python Adult_GLI/Scripts/02_validation_verification.py
"""

import csv

import nibabel as nib
from config import VALIDATION_DIR, RESULTS_DIR
REPORT_PATH = RESULTS_DIR / "validation_dataset_verification.csv"
REQUIRED_MODALITIES = ["t1c", "t1n", "t2f", "t2w"]


def check_scan(scan_dir):
    scan_id = scan_dir.name
    result = {
        "scan_id": scan_id,
        "status": "PASS",
        "missing_modalities": "",
        "shape": "",
        "spacing": "",
        "orientation": "",
        "issues": "",
    }
    issues = []

    files = {
        modality: scan_dir / f"{scan_id}-{modality}.nii.gz"
        for modality in REQUIRED_MODALITIES
    }

    missing = [name for name, path in files.items() if not path.is_file()]
    result["missing_modalities"] = ";".join(missing)

    if missing:
        issues.append("Missing required MRI modality file(s)")
        result["status"] = "FAIL"
        result["issues"] = "; ".join(issues)
        return result

    reference_shape = None
    reference_spacing = None
    reference_orientation = None

    for modality, file_path in files.items():
        try:
            image = nib.load(str(file_path))
            if len(image.shape) != 3:
                issues.append(
                    f"{modality}: expected 3D image, got shape {image.shape}"
                )
            shape = tuple(int(value) for value in image.shape[:3])
            spacing = tuple(
                round(float(value), 5)
                for value in image.header.get_zooms()[:3]
            )
            orientation = "".join(nib.aff2axcodes(image.affine))

            if reference_shape is None:
                reference_shape = shape
                reference_spacing = spacing
                reference_orientation = orientation
            else:
                if shape != reference_shape:
                    issues.append(f"{modality}: shape differs from other modalities")
                if spacing != reference_spacing:
                    issues.append(f"{modality}: spacing differs from other modalities")
                if orientation != reference_orientation:
                    issues.append(
                        f"{modality}: orientation differs from other modalities"
                    )

        except Exception as exc:
            issues.append(
                f"{modality}: read error: {type(exc).__name__}: {exc}"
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
    if not VALIDATION_DIR.is_dir():
        raise FileNotFoundError(
            f"Validation folder not found:\n{VALIDATION_DIR}\n"
            "Check the folder path before running the script."
        )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    scan_folders = sorted(
        path for path in VALIDATION_DIR.iterdir() if path.is_dir()
    )

    if not scan_folders:
        raise RuntimeError(f"No scan folders found in:\n{VALIDATION_DIR}")

    print(f"Validation directory: {VALIDATION_DIR}")
    print(f"Scan folders found: {len(scan_folders)}")
    print("Checking four MRI modalities in each scan...\n")

    rows = []
    for index, scan_dir in enumerate(scan_folders, start=1):
        row = check_scan(scan_dir)
        rows.append(row)

        if index == 1 or index % 25 == 0 or index == len(scan_folders):
            print(
                f"Processed {index}/{len(scan_folders)} "
                f"| Current scan: {scan_dir.name} "
                f"| Status: {row['status']}"
            )

    fieldnames = [
        "scan_id",
        "status",
        "missing_modalities",
        "shape",
        "spacing",
        "orientation",
        "issues",
    ]

    with REPORT_PATH.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    passed = sum(row["status"] == "PASS" for row in rows)
    failed = len(rows) - passed

    print("\n========== VALIDATION VERIFICATION SUMMARY ==========")
    print(f"Total scan folders : {len(rows)}")
    print(f"PASS               : {passed}")
    print(f"FAIL               : {failed}")
    print(f"CSV report         : {REPORT_PATH}")
    print("=====================================================")
    print("Note: Validation scans are checked for four MRI modalities.")
    print("No segmentation mask is expected in this validation dataset.")


if __name__ == "__main__":
    main()
