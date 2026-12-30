
import os
import nibabel as nib
import numpy as np
import pandas as pd
from config import TRAIN_DIR, RESULTS_DIR

OUTPUT_PATH = RESULTS_DIR
OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

# BraTS 2023 segmentation labels
LABELS = {
    0: "Background",
    1: "NCR_NET",
    2: "Edema",
    3: "Enhancing_Tumor"
}

scan_results = []

print("\nStarting segmentation label analysis...")
print("Please wait. All training scans are being analysed.\n")

# Process every scan folder
for folder in sorted(os.listdir(TRAIN_DIR)):

    folder_path = os.path.join(TRAIN_DIR, folder)

    if not os.path.isdir(folder_path):
        continue

    seg_file = os.path.join(folder_path, folder + "-seg.nii.gz")

    if not os.path.exists(seg_file):
        print("Missing segmentation:", folder)
        continue

    try:
        # Load segmentation mask
        image = nib.load(seg_file)
        mask = np.asarray(image.dataobj)

        # Calculate voxel volume
        spacing = image.header.get_zooms()[:3]
        voxel_volume_mm3 = np.prod(spacing)
        voxel_volume_cm3 = voxel_volume_mm3 / 1000.0

        # Count voxels
        total_voxels = mask.size
        label_counts = {}

        for label in LABELS:
            label_counts[label] = int(np.count_nonzero(mask == label))

        # Tumour statistics
        tumour_voxels = sum(
            label_counts[label] for label in [1, 2, 3]
        )

        tumour_volume_cm3 = tumour_voxels * voxel_volume_cm3

        background_percentage = (
            label_counts[0] / total_voxels
        ) * 100

        tumour_percentage = (
            tumour_voxels / total_voxels
        ) * 100

        # Check unexpected labels
        unique_labels = np.unique(mask)

        unexpected_labels = [
            int(x) for x in unique_labels
            if x not in LABELS
        ]

        # Store scan results
        result = {
            "Scan_ID": folder,
            "Shape": str(mask.shape),
            "Voxel_Volume_mm3": voxel_volume_mm3,
            "Total_Voxels": total_voxels,
            "Background_Voxels": label_counts[0],
            "NCR_NET_Voxels": label_counts[1],
            "Edema_Voxels": label_counts[2],
            "Enhancing_Tumor_Voxels": label_counts[3],
            "Tumor_Voxels": tumour_voxels,
            "Tumor_Volume_cm3": tumour_volume_cm3,
            "Background_Percentage": background_percentage,
            "Tumor_Percentage": tumour_percentage,
            "Unexpected_Labels": str(unexpected_labels)
        }

        scan_results.append(result)

    except Exception as e:
        print("Error processing", folder, ":", str(e))


# Convert results into DataFrame
df = pd.DataFrame(scan_results)

# Save individual scan statistics
df.to_csv(
    OUTPUT_PATH / "segmentation_scan_statistics.csv",
    index=False
)

# Calculate overall label statistics
total_voxels = df["Total_Voxels"].sum()

label_columns = {
    "Background": "Background_Voxels",
    "NCR_NET": "NCR_NET_Voxels",
    "Edema": "Edema_Voxels",
    "Enhancing_Tumor": "Enhancing_Tumor_Voxels"
}

summary = []

for label_name, column in label_columns.items():

    count = int(df[column].sum())

    summary.append({
        "Label": label_name,
        "Total_Voxels": count,
        "Percentage": (count / total_voxels) * 100
    })

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    OUTPUT_PATH / "segmentation_label_summary.csv",
    index=False
)

# Count scans containing each tumour label
availability = []

for label_name, column in [
    ("NCR_NET", "NCR_NET_Voxels"),
    ("Edema", "Edema_Voxels"),
    ("Enhancing_Tumor", "Enhancing_Tumor_Voxels")
]:

    availability.append({
        "Label": label_name,
        "Scans_Present": int((df[column] > 0).sum()),
        "Scans_Absent": int((df[column] == 0).sum())
    })

availability_df = pd.DataFrame(availability)

availability_df.to_csv(
    OUTPUT_PATH / "segmentation_label_availability.csv",
    index=False
)

# Tumour volume statistics
volume_stats = df["Tumor_Volume_cm3"].describe()

# Display results
print("\n========== SEGMENTATION ANALYSIS SUMMARY ==========")

print("Successfully analysed scans:", len(df))

print("\nOVERALL LABEL DISTRIBUTION")
print(summary_df.to_string(index=False))

print("\nLABEL AVAILABILITY")
print(availability_df.to_string(index=False))

print("\nTUMOUR VOLUME STATISTICS (cm3)")
print(volume_stats)

print("\nScans with unexpected labels:",
      (df["Unexpected_Labels"] != "[]").sum())

print("\nREPORTS SAVED IN:", OUTPUT_PATH)

print("===================================================")
