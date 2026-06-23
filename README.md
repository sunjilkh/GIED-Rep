# GIED — Code Repository

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.XXXXXXX.svg)](https://doi.org/10.5281/zenodo.XXXXXXX)

Custom code accompanying the *Scientific Data* descriptor:

> **Gastrointestinal endoscopy images across six diagnostic classes from a Bangladeshi hospital** (GIED)

This repository contains scripts and notebooks used to (1) build the per-image metadata table, (2) define the reproducible train/validation/test split, and (3) run the raw-data ResNet50 technical-validation baseline reported in the manuscript.

**The image archive itself is not hosted here.** Download the 7,478-image dataset from Mendeley/Dataverse `[repository DOI — to be inserted]`.

---

## Repository layout

```
gied-code-repo/
├── README.md
├── LICENSE
├── requirements.txt
├── CITATION.cff
├── scripts/
│   ├── build_gied_metadata.py          # Build metadata.csv from class folders
│   ├── generate_split_seed42.py        # Reproduce 70/15/15 stratified split
│   └── extract_colab_notebook_results.py  # Extract metrics/figures from executed notebook
├── notebooks/
│   └── GIED_Raw_ResNet50_Colab.ipynb   # Raw imbalanced ResNet50 baseline (Colab)
├── data/
│   └── split_seed42.csv                # Train/val/test partition (seed 42)
├── example_results/
│   └── raw_resnet50/                   # Example outputs from executed notebook
└── reference/
    └── smote_benchmark/                # Legacy SMOTE notebooks (reference only)
```

---

## Quick start

### 1. Environment

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Build metadata from a local image archive

After downloading the GIED class-folder archive:

```bash
python scripts/build_gied_metadata.py \
  --root /path/to/GIED \
  --out metadata.csv
```

**Output columns:** `image_id`, `class_label`, `relative_path`, `filename`, `format`, `width_px`, `height_px`, `device_make`, `device_model`

- `image_id` = first 16 hex characters of SHA-256(`relative_path`) — not reversible to patient identity
- Pixel dimensions read with [Pillow](https://python-pillow.org/)
- `device_make` / `device_model` from EXIF when present (often empty)

### 3. Reproduce the paper split

```bash
python scripts/generate_split_seed42.py \
  --metadata /path/to/metadata.csv \
  --out data/split_seed42.csv
```

Split policy: **stratified 70% train / 15% validation / 15% test**, `random_state=42`.  
The committed `data/split_seed42.csv` was generated from the deduplicated 7,478-image release.

### 4. Run the ResNet50 baseline (Google Colab)

1. Upload the GIED class-folder archive and `metadata.csv` to Colab `/content/`
2. Open `notebooks/GIED_Raw_ResNet50_Colab.ipynb`
3. Run all cells (GPU runtime recommended)

The notebook trains ResNet50 on **raw, imbalanced** images only — no SMOTE, no synthetic oversampling.

### 5. Extract results from an executed notebook

```bash
python scripts/extract_colab_notebook_results.py \
  --notebook notebooks/GIED_Raw_ResNet50_Colab.ipynb \
  --out example_results/raw_resnet50
```

Writes `metrics_summary.json`, confusion matrix PNG, learning-curve PNG, per-epoch CSV, and classification report.

---

## Class distribution (deduplicated release)

| Class        | Images | Share  |
|-------------|-------:|-------:|
| Cancer      |    402 |   5.4% |
| Gerd        |    996 |  13.3% |
| Gerd Normal |  1,131 |  15.1% |
| Polyp       |    958 |  12.8% |
| Polyp Normal|  3,546 |  47.4% |
| Spot        |    445 |   6.0% |
| **Total**   | **7,478** | 100% |

---

## SMOTE benchmark (reference only)

The `reference/smote_benchmark/` folder contains the original four-model notebooks (InceptionV3, VGG16, MobileNet-V2, ResNet50) that applied **SMOTE before the train/test split**. That ordering introduces data leakage and the resulting metrics are **not** reported in the Scientific Data manuscript.

These notebooks are included solely for transparency and historical comparison. **Do not use them for deployment-realistic evaluation.**

---

## Citation

When using this code or the GIED dataset, please cite the Scientific Data descriptor (in press) and this repository:

```bibtex
@article{gied2026,
  title   = {Gastrointestinal endoscopy images across six diagnostic classes from a Bangladeshi hospital},
  journal = {Scientific Data},
  year    = {2026},
  note    = {in press}
}

@software{gied_code_2026,
  title   = {GIED: code for metadata generation and technical validation},
  author  = {[Author list]},
  year    = {2026},
  doi     = {10.5281/zenodo.XXXXXXX},
  url     = {https://github.com/[username]/gied-code}
}
```

Replace DOI and GitHub URL before final submission.

---

## License

Code in this repository is released under the [MIT License](LICENSE).

The GIED image dataset is subject to the terms of the data repository licence (see dataset README).

---

## Contact

For dataset or code questions, open a GitHub issue or contact the corresponding author listed in the manuscript.
