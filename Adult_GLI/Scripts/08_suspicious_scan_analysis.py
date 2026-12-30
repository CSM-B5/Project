from config import BASE_DIR, RESULT_DIR
import os
import nibabel as nib
import numpy as np
import pandas as pd


SUSPICIOUS_SCANS = [
    "BraTS-GLI-01163-000",
    "BraTS-GLI-01310-000"
]

MODALITIES = ["t1c", "t1n", "t2f", "t2w"]

records = []
RESULT_DIR.mkdir(parents=True, exist_ok=True)

print("\n========== SUSPICIOUS SCAN DETAILED ANALYSIS ==========\n")

for scan_id in SUSPICIOUS_SCANS:

    print("\n" + "=" * 65)
    print("SCAN:", scan_id)
    print("=" * 65)

    scan_path = os.path.join(BASE_DIR, scan_id)

    if not os.path.isdir(scan_path):
        print("Scan folder not found:", scan_path)
        continue

    for modality in MODALITIES:

        file_path = os.path.join(
            scan_path,
            f"{scan_id}-{modality}.nii.gz"
        )

        if not os.path.exists(file_path):
            print(modality, "FILE MISSING")
            continue

        img = nib.load(file_path)
        data = img.get_fdata(dtype=np.float32)

        nonzero = data[data != 0]

        if nonzero.size == 0:
            print(modality, "No nonzero voxels")
            continue

        percentiles = np.percentile(
            nonzero, [1, 25, 50, 75, 99, 99.9]
        )

        header = img.header

        print(f"\nModality: {modality.upper()}")
        print("Shape:", data.shape)
        print("Spacing:", header.get_zooms()[:3])
        print("Slope:", header.get_slope_inter()[0])
        print("Intercept:", header.get_slope_inter()[1])
        print("Nonzero voxels:", nonzero.size)
        print("Negative voxels:", np.sum(nonzero < 0))
        print("Minimum:", np.min(nonzero))
        print("Maximum:", np.max(nonzero))
        print("P1, P25, P50, P75, P99, P99.9:")
        print(percentiles)

        records.append({
            "Scan_ID": scan_id,
            "Modality": modality.upper(),
            "Shape": str(data.shape),
            "Spacing": str(header.get_zooms()[:3]),
            "Nonzero_Voxels": nonzero.size,
            "Negative_Voxels": np.sum(nonzero < 0),
            "Minimum": np.min(nonzero),
            "P1": percentiles[0],
            "P25": percentiles[1],
            "P50": percentiles[2],
            "P75": percentiles[3],
            "P99": percentiles[4],
            "P99_9": percentiles[5],
            "Maximum": np.max(nonzero)
        })

    seg_path = os.path.join(
        scan_path,
        f"{scan_id}-seg.nii.gz"
    )

    if os.path.exists(seg_path):
        seg_img = nib.load(seg_path)
        seg = np.asarray(seg_img.dataobj)

        labels, counts = np.unique(seg, return_counts=True)

        print("\nSEGMENTATION LABEL COUNTS:")
        for label, count in zip(labels, counts):
            print(f"Label {label}: {count}")

        print("Segmentation shape:", seg.shape)
        print("Segmentation spacing:", seg_img.header.get_zooms()[:3])

    else:
        print("\nSegmentation file missing!")

    print("\nChecking related scan folders...")

    patient_prefix = "-".join(scan_id.split("-")[:-1])

    for folder in sorted(os.listdir(BASE_DIR)):
        if folder.startswith(patient_prefix):
            print("Related scan:", folder)

output_file = os.path.join(
    RESULT_DIR,
    "suspicious_scan_detailed_analysis.csv"
)

pd.DataFrame(records).to_csv(output_file, index=False)

print("\nDetailed analysis saved to:")
print(output_file)

print("\n========== ANALYSIS COMPLETED ==========")