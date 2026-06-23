"""
Reproduce the stratified 70/15/15 train/validation/test split (seed 42)
used in GIED_Raw_ResNet50_Colab.ipynb.

Usage:
  python generate_split_seed42.py --metadata ../data/metadata_example.csv --out ../data/split_seed42.csv

Point --metadata at the metadata.csv from the deposited GIED archive.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

CLASSES = ["Cancer", "Gerd", "Gerd Normal", "Polyp", "Polyp Normal", "Spot"]
SEED = 42
VAL_FRAC = 0.15
TEST_FRAC = 0.15


def main() -> None:
    p = argparse.ArgumentParser(description="Generate split_seed42.csv for GIED")
    p.add_argument("--metadata", required=True, help="Path to metadata.csv")
    p.add_argument("--out", default="split_seed42.csv", help="Output CSV path")
    args = p.parse_args()

    df = pd.read_csv(args.metadata)
    cls2idx = {c: i for i, c in enumerate(CLASSES)}
    unknown = set(df["class_label"].unique()) - set(CLASSES)
    if unknown:
        raise SystemExit(f"Unknown class labels: {unknown}")

    labels = df["class_label"].map(cls2idx).values
    idx = np.arange(len(labels))
    train_frac = 1.0 - VAL_FRAC - TEST_FRAC

    train_idx, temp_idx = train_test_split(
        idx, train_size=train_frac, stratify=labels, random_state=SEED
    )
    rel_val = VAL_FRAC / (VAL_FRAC + TEST_FRAC)
    val_idx, test_idx = train_test_split(
        temp_idx, train_size=rel_val, stratify=labels[temp_idx], random_state=SEED
    )

    rows = df.to_dict("records")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["image_id", "class_label", "relative_path", "split"])
        for i in train_idx:
            w.writerow([rows[i]["image_id"], rows[i]["class_label"],
                        rows[i]["relative_path"], "train"])
        for i in val_idx:
            w.writerow([rows[i]["image_id"], rows[i]["class_label"],
                        rows[i]["relative_path"], "val"])
        for i in test_idx:
            w.writerow([rows[i]["image_id"], rows[i]["class_label"],
                        rows[i]["relative_path"], "test"])

    print(f"Wrote {out.resolve()}")
    print(f"  train: {len(train_idx):,}  val: {len(val_idx):,}  test: {len(test_idx):,}")
    print(f"  seed={SEED}  fractions: train {train_frac:.0%} / val {VAL_FRAC:.0%} / test {TEST_FRAC:.0%}")


if __name__ == "__main__":
    main()
