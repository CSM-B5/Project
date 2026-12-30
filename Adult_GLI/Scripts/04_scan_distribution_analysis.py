
import pandas as pd
from config import RESULTS_DIR

INPUT_FILE = RESULTS_DIR / "scan_identifier_details.csv"
OUTPUT_PATH = RESULTS_DIR

# Read scan identifier details
df = pd.read_csv(INPUT_FILE)

# Calculate scans per patient
patient_counts = (
    df.groupby(["Dataset", "Patient_ID"])
    .size()
    .reset_index(name="Number_of_Scans")
)

# Analyse each dataset
for dataset in ["Training", "Validation"]:

    data = patient_counts[
        patient_counts["Dataset"] == dataset
    ]

    distribution = (
        data["Number_of_Scans"]
        .value_counts()
        .sort_index()
    )

    print(f"\n========== {dataset.upper()} SCAN DISTRIBUTION ==========")

    for scans, patients in distribution.items():
        print(f"Patients with {scans} scan(s): {patients}")

    print("Total unique patients:", len(data))
    print("Total scans:", data["Number_of_Scans"].sum())
    print("Maximum scans per patient:", data["Number_of_Scans"].max())

# Save detailed patient scan counts
patient_counts.to_csv(
    OUTPUT_PATH / "patient_scan_distribution.csv",
    index=False
)

# Save distribution summary
summary = (
    patient_counts.groupby(["Dataset", "Number_of_Scans"])
    .size()
    .reset_index(name="Number_of_Patients")
)

summary.to_csv(
    OUTPUT_PATH / "scan_distribution_summary.csv",
    index=False
)

print("\nReports saved successfully!")
print("Output folder:", OUTPUT_PATH)
