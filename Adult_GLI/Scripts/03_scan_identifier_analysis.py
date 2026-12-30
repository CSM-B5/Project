
import os
import re
import pandas as pd
from config import TRAIN_PATH, VAL_PATH, OUTPUT_PATH

OUTPUT_PATH.mkdir(parents=True, exist_ok=True)


def analyze_scans(folder_path, dataset_name):

    scan_records = []

    for folder in sorted(os.listdir(folder_path)):

        full_path = os.path.join(folder_path, folder)

        if not os.path.isdir(full_path):
            continue

        # Extract patient ID
        match = re.match(r"(BraTS-GLI-\d+)-\d+$", folder)

        if match:
            patient_id = match.group(1)

            scan_records.append({
                "Dataset": dataset_name,
                "Patient_ID": patient_id,
                "Scan_ID": folder
            })

    return scan_records


# Analyze training and validation
train_records = analyze_scans(TRAIN_PATH, "Training")
val_records = analyze_scans(VAL_PATH, "Validation")

train_df = pd.DataFrame(train_records)
val_df = pd.DataFrame(val_records)

combined_df = pd.concat([train_df, val_df], ignore_index=True)

# Count unique patients
train_patients = set(train_df["Patient_ID"])
val_patients = set(val_df["Patient_ID"])

# Count scans per patient
train_counts = train_df["Patient_ID"].value_counts()
val_counts = val_df["Patient_ID"].value_counts()

# Find multiple scans
train_multiple = train_counts[train_counts > 1]
val_multiple = val_counts[val_counts > 1]

# Find overlapping patients
overlap = train_patients.intersection(val_patients)

# Save reports
combined_df.to_csv(
    OUTPUT_PATH / "scan_identifier_details.csv",
    index=False
)

train_counts.to_csv(
    OUTPUT_PATH / "training_patient_scan_counts.csv"
)

val_counts.to_csv(
    OUTPUT_PATH / "validation_patient_scan_counts.csv"
)

# Display results
print("\n========== SCAN IDENTIFIER ANALYSIS ==========")

print("\nTRAINING DATASET")
print("Total scans:", len(train_df))
print("Unique patients:", len(train_patients))
print("Patients with multiple scans:", len(train_multiple))

print("\nVALIDATION DATASET")
print("Total scans:", len(val_df))
print("Unique patients:", len(val_patients))
print("Patients with multiple scans:", len(val_multiple))

print("\nPATIENT OVERLAP")
print("Common patient IDs:", len(overlap))

if overlap:
    print("Overlapping IDs:", sorted(overlap))

print("\nREPORTS SAVED IN:", OUTPUT_PATH)
print("==============================================")
