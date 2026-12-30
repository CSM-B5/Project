\# BraTS 2023 Adult Glioma Dataset Analysis



\## 1. Project Overview



This project focuses on the study and quality analysis of the BraTS 2023 Adult Glioma (GLI) MRI dataset.



The main objective is to understand the dataset structure, verify MRI scans, analyze segmentation labels, study MRI intensity distributions, and identify unusual scan intensity values before model development.



\## 2. Dataset



Dataset: ASNR-MICCAI-BraTS 2023 Adult GLI



The dataset contains:



\- Training dataset: 1,251 scans

\- Validation dataset: 219 scans

\- Four MRI modalities: T1C, T1N, T2F, and T2W

\- Training scans include segmentation masks.

\- Validation scans do not include segmentation masks.



\*\*Note:\*\* The original MRI dataset is not included in this GitHub repository because of its large size.



\## 3. Project Structure



```text

Adult\_GLI/

│

├── Scripts/

│   ├── config.py

│   ├── 01\_dataset\_verification.py

│   ├── 02\_validation\_verification.py

│   ├── 03\_scan\_identifier\_analysis.py

│   ├── 04\_scan\_distribution\_analysis.py

│   ├── 05\_segmentation\_label\_analysis.py

│   ├── 06\_mri\_modality\_analysis.py

│   ├── 07\_mri\_intensity\_outlier\_analysis.py

│   ├── 08\_suspicious\_scan\_analysis.py

│   └── 09\_intensity\_scaling\_check.py

│

├── Results/

│   └── CSV analysis reports

│

└── README.md

```



\## 4. Analysis Performed



1\. Training dataset verification.

2\. Validation dataset verification.

3\. Scan identifier and patient distribution analysis.

4\. Multiple-scan patient analysis.

5\. Segmentation label distribution analysis.

6\. MRI modality intensity analysis.

7\. MRI intensity outlier detection.

8\. Detailed suspicious scan investigation.

9\. NIfTI intensity scaling verification.



\## 5. Important Observations



\- All 1,251 training scans passed the initial folder verification.

\- All 219 validation scans passed the initial folder verification.

\- Training data contains 1,133 unique patient identifiers.

\- Validation data contains 199 unique patient identifiers.

\- No patient identifier overlap was found between training and validation.

\- Unusual intensity distributions were observed in some scans and investigated further.

\- No conclusion of data corruption has been made based only on intensity values.



\## 6. Requirements



Python 3, NumPy, Pandas, and NiBabel.



Install the required packages:



```bash

pip install numpy pandas nibabel

```



\## 7. Configuration



The `config.py` file uses an environment variable to locate the original dataset.



Set the dataset location before running the scripts:



```cmd

set BRATS\_ADULT\_ROOT=E:\\BraTs2023\\Adult

```



Update the path according to your local dataset location.



\## 8. Running the Scripts



Run the scripts from the repository root directory:



```cmd

python Adult\_GLI\\Scripts\\01\_dataset\_verification.py

```



Replace the script filename with the required analysis script.



\## 9. Current Project Status



Dataset verification and exploratory quality analysis have been completed.



The analysis scripts and CSV reports are organized for reproducibility.



Model development and segmentation training have not yet been completed.



