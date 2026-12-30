
import os
import nibabel as nib
import numpy as np
import pandas as pd
from config import TRAIN_DIR, RESULTS_DIR

OUTPUT_PATH = RESULTS_DIR
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

# MRI modalities
MODALITIES = ["t1c", "t1n", "t2f", "t2w"]

results = []

print("\nStarting MRI modality intensity analysis...")
print("Analysing all training scans. Please wait.\n")

# Process every scan folder
for index, folder in enumerate(sorted(os.listdir(TRAIN_DIR)), start=1):

    folder_path = os.path.join(TRAIN_DIR, folder)

    if not os.path.isdir(folder_path):
        continue

    for modality in MODALITIES:

        image_file = os.path.join(
            folder_path,
            folder + "-" + modality + ".nii.gz"
        )

        if not os.path.exists(image_file):
            print("Missing file:", image_file)
            continue

        try:
            # Load MRI image
            image = nib.load(image_file)
            data = np.asarray(image.dataobj, dtype=np.float32)

            # Select non-zero finite voxels
            values = data[np.isfinite(data) & (data != 0)]

            if values.size == 0:
                print("No valid voxels:", folder, modality)
                continue

            # Calculate intensity statistics
            results.append({
                "Scan_ID": folder,
                "Modality": modality.upper(),
                "Nonzero_Voxels": int(values.size),
                "Mean": float(np.mean(values, dtype=np.float64)),
                "Std": float(np.std(values, dtype=np.float64)),
                "Minimum": float(np.min(values)),
                "Maximum": float(np.max(values)),
                "Median": float(np.median(values))
            })

        except Exception as e:
            print("Error:", folder, modality, str(e))

    if index % 100 == 0:
        print("Processed scan folders:", index)


# Create DataFrame
df = pd.DataFrame(results)

# Save individual scan statistics
df.to_csv(
    OUTPUT_PATH / "mri_modality_scan_statistics.csv",
    index=False
)

# Calculate dataset-level summary
summary = []

for modality in MODALITIES:

    data = df[df["Modality"] == modality.upper()]

    if data.empty:
        continue

    total_voxels = data["Nonzero_Voxels"].sum()

    # Voxel-weighted mean
    overall_mean = np.average(
        data["Mean"],
        weights=data["Nonzero_Voxels"]
    )

    # Combined standard deviation
    total_sum_squared = (
        data["Nonzero_Voxels"] *
        (data["Std"] ** 2 + data["Mean"] ** 2)
    ).sum()

    overall_variance = (
        total_sum_squared / total_voxels
    ) - overall_mean ** 2

    overall_std = np.sqrt(max(overall_variance, 0))

    summary.append({
        "Modality": modality.upper(),
        "Total_Scans": len(data),
        "Total_Nonzero_Voxels": int(total_voxels),
        "Mean_Intensity": overall_mean,
        "Std_Intensity": overall_std,
        "Minimum_Intensity": data["Minimum"].min(),
        "Maximum_Intensity": data["Maximum"].max(),
        "Median_of_Scan_Medians": data["Median"].median()
    })

summary_df = pd.DataFrame(summary)

# Save summary
summary_df.to_csv(
    OUTPUT_PATH / "mri_modality_summary.csv",
    index=False
)

# Display results
print("\n========== MRI MODALITY ANALYSIS ==========")

print("\nDATASET-LEVEL INTENSITY SUMMARY")
print(summary_df.to_string(index=False))

print("\nSuccessfully processed scan-modality pairs:", len(df))

print("\nReports saved in:", OUTPUT_PATH)

print("===========================================")
