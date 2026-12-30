
import os
import nibabel as nib
import numpy as np
import pandas as pd
from config import TRAIN_DIR, RESULTS_DIR

OUTPUT_PATH = RESULTS_DIR
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

MODALITIES = ["t1c", "t1n", "t2f", "t2w"]

results = []

print("\nStarting MRI intensity outlier analysis...\n")

for index, folder in enumerate(sorted(os.listdir(TRAIN_DIR)), start=1):

    folder_path = os.path.join(TRAIN_DIR, folder)

    if not os.path.isdir(folder_path):
        continue

    for modality in MODALITIES:

        image_file = os.path.join(
            folder_path, folder + "-" + modality + ".nii.gz"
        )

        if not os.path.exists(image_file):
            continue

        try:
            image = nib.load(image_file)

            data = np.asarray(image.dataobj, dtype=np.float32)

            finite_mask = np.isfinite(data)
            values = data[finite_mask]

            nonzero = values[values != 0]

            if nonzero.size == 0:
                continue

            percentiles = np.percentile(
                nonzero, [1, 50, 99, 99.9]
            )

            negative_count = int(np.sum(nonzero < 0))

            results.append({
                "Scan_ID": folder,
                "Modality": modality.upper(),
                "Total_Voxels": data.size,
                "Nonzero_Voxels": nonzero.size,
                "Negative_Voxels": negative_count,
                "Negative_Percentage": (
                    negative_count / nonzero.size
                ) * 100,
                "P1": percentiles[0],
                "P50": percentiles[1],
                "P99": percentiles[2],
                "P99_9": percentiles[3],
                "Maximum": float(np.max(nonzero)),
                "Nonfinite_Voxels": int(data.size - finite_mask.sum()),
                "NIfTI_Slope": image.dataobj.slope,
                "NIfTI_Intercept": image.dataobj.inter
            })

        except Exception as e:
            print("Error:", folder, modality, str(e))

    if index % 100 == 0:
        print("Processed folders:", index)


# Convert results to DataFrame
df = pd.DataFrame(results)

# Save scan-level report
df.to_csv(
    OUTPUT_PATH / "mri_intensity_outlier_scan_details.csv",
    index=False
)

# Modality-level summary
summary = df.groupby("Modality").agg(
    Scans_Analysed=("Scan_ID", "count"),
    Mean_P1=("P1", "mean"),
    Mean_P50=("P50", "mean"),
    Mean_P99=("P99", "mean"),
    Mean_P99_9=("P99_9", "mean"),
    Maximum_Intensity=("Maximum", "max"),
    Total_Negative_Voxels=("Negative_Voxels", "sum"),
    Scans_With_Negative_Values=(
        "Negative_Voxels",
        lambda x: int((x > 0).sum())
    ),
    Total_Nonfinite_Voxels=("Nonfinite_Voxels", "sum")
).reset_index()

summary.to_csv(
    OUTPUT_PATH / "mri_intensity_outlier_summary.csv",
    index=False
)

# Display top 10 scans with highest maximum intensity
print("\n========== INTENSITY OUTLIER ANALYSIS ==========")

print("\nMODALITY SUMMARY")
print(summary.to_string(index=False))

print("\nTOP 10 HIGHEST INTENSITY SCANS")

top_scans = df.sort_values(
    "Maximum", ascending=False
).head(10)

print(
    top_scans[
        ["Scan_ID", "Modality", "P99", "P99_9", "Maximum",
         "Negative_Voxels", "NIfTI_Slope", "NIfTI_Intercept"]
    ].to_string(index=False)
)

print("\nTotal scan-modality pairs:", len(df))

print("\nReports saved in:", OUTPUT_PATH)

print("================================================")
