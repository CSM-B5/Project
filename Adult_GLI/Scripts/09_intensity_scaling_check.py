
from config import BASE_DIR, RESULT_DIR
import os
import nibabel as nib
import numpy as np
import pandas as pd

SCAN_IDS = [
    "BraTS-GLI-00001-000",
    "BraTS-GLI-01163-000",
    "BraTS-GLI-01310-000"
]

MODALITIES = ["t1c", "t1n", "t2f", "t2w"]

results = []
RESULT_DIR.mkdir(parents=True, exist_ok=True)

print("\n========== NIFTI INTENSITY SCALING CHECK ==========\n")

for scan_id in SCAN_IDS:

    print("\n" + "=" * 65)
    print("SCAN:", scan_id)
    print("=" * 65)

    scan_path = os.path.join(BASE_DIR, scan_id)

    if not os.path.isdir(scan_path):
        print("SCAN FOLDER NOT FOUND")
        continue

    for modality in MODALITIES:

        filename = f"{scan_id}-{modality}.nii.gz"
        filepath = os.path.join(scan_path, filename)

        if not os.path.exists(filepath):
            print("Missing:", filename)
            continue

        img = nib.load(filepath)
        proxy = img.dataobj
        header = img.header

        raw_data = np.asanyarray(proxy.get_unscaled())
        scaled_data = img.get_fdata(dtype=np.float32)

        nonzero = scaled_data[scaled_data != 0]

        slope = proxy.slope
        intercept = proxy.inter

        print(f"\nModality: {modality.upper()}")
        print("Stored datatype:", raw_data.dtype)
        print("Shape:", img.shape)
        print("Spacing:", header.get_zooms()[:3])
        print("Proxy slope:", slope)
        print("Proxy intercept:", intercept)
        print("Header datatype:", header.get_data_dtype())
        print("Raw minimum:", np.min(raw_data))
        print("Raw maximum:", np.max(raw_data))
        print("Scaled minimum:", np.min(scaled_data))
        print("Scaled maximum:", np.max(scaled_data))

        percentiles = None

        if nonzero.size > 0:
            percentiles = np.percentile(
                nonzero, [1, 50, 99, 99.9]
            )

            print("Scaled P1, P50, P99, P99.9:")
            print(percentiles)

        results.append({
            "Scan_ID": scan_id,
            "Modality": modality.upper(),
            "Stored_Datatype": str(raw_data.dtype),
            "Header_Datatype": str(header.get_data_dtype()),
            "Slope": slope,
            "Intercept": intercept,
            "Raw_Minimum": np.min(raw_data),
            "Raw_Maximum": np.max(raw_data),
            "Scaled_Minimum": np.min(scaled_data),
            "Scaled_Maximum": np.max(scaled_data),
            "Scaled_P1": percentiles[0] if percentiles is not None else np.nan,
            "Scaled_P50": percentiles[1] if percentiles is not None else np.nan,
            "Scaled_P99": percentiles[2] if percentiles is not None else np.nan,
            "Scaled_P99_9": percentiles[3] if percentiles is not None else np.nan
        })

output = RESULT_DIR / "intensity_scaling_comparison.csv"

pd.DataFrame(results).to_csv(output, index=False)

print("\nResults saved to:")
print(output)

print("\n========== CHECK COMPLETED ==========")
