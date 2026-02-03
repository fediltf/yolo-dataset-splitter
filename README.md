# 🦷 YOLO Dataset Splitter (Dental X-Ray Edition)

A specialized tool for cleaning, remapping, and splitting YOLO datasets exported from **Label Studio**.
It automates the separation of anatomical (FDI) labels from pathological (Anomalies) labels.

## ✨ Features
* **Label Studio Native Support:** Ingests the standard YOLO export (`/images`, `/labels`, `notes.json`).
* **Intelligent Filtering:** 
    * **FDI Dataset:** Automatically filters for tooth numbers (FDI classes 11-48).
    * **Anomalies Dataset:** Filters for non-numeric pathology classes.
* **Dynamic Splitting:** User-adjustable Train/Validation/Test ratios via GUI sliders.
* **Auto-Remapping:** Resets class IDs to start from `0` for each specific dataset to ensure YOLO compatibility.
* **Auto-Config:** Generates `data.yaml` and `notes.json` for both output sets.

## 📸 Interface
![App Interface](./screenshots/app_gui.png)

## 🚀 How to Use
1. **Prerequisites:** Ensure you have Python installed.
2. **Run:** Execute the script using `python splitter_app.py`.
3. **Select Directories:** 
   * **Source:** The folder containing your Label Studio export.
   * **Output:** Where you want the two new datasets saved.
4. **Adjust Ratios:** Set your preferred split (e.g., 70/20/10).
5. **Execute:** Click **Split Dataset**.

## 📂 Project Structure
After splitting, the output directory will look like this:
```text
split_datasets/
├── fdi_dataset/
│   ├── train/ ...
│   ├── valid/ ...
│   ├── data.yaml
│   └── notes.json
└── anomalies_dataset/
    ├── train/ ...
    ├── valid/ ...
    ├── data.yaml
    └── notes.json
```
