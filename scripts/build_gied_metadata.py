"""
Build GIED metadata.csv from class-folder images ONLY.
Does not modify Code/ notebooks.

Usage:
  python build_gied_metadata.py --root "D:/path/to/GIED/raw" --out metadata.csv

Fields are limited to what can be derived from files + folder labels.
Do NOT add patient age/sex unless you have real de-identified hospital records.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import os
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    Image = None

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


def image_id_from_path(rel_path: str) -> str:
    """Stable anonymized ID from relative path (not reversible to patient)."""
    return hashlib.sha256(rel_path.encode("utf-8")).hexdigest()[:16]


def scan_dataset(root: Path) -> list[dict]:
    rows = []
    class_dirs = sorted(
        d for d in root.iterdir() if d.is_dir() and not d.name.startswith(".")
    )
    for class_dir in class_dirs:
        label = class_dir.name
        for path in sorted(class_dir.rglob("*")):
            if path.suffix.lower() not in IMAGE_EXTS:
                continue
            rel = path.relative_to(root).as_posix()
            row = {
                "image_id": image_id_from_path(rel),
                "class_label": label,
                "relative_path": rel,
                "filename": path.name,
                "format": path.suffix.lower().lstrip("."),
            }
            if Image is not None:
                try:
                    with Image.open(path) as im:
                        row["width_px"] = im.width
                        row["height_px"] = im.height
                        exif = im.getexif()
                        # Optional: camera make/model if present in EXIF
                        row["device_make"] = exif.get(271, "") or ""
                        row["device_model"] = exif.get(272, "") or ""
                except Exception as e:
                    row["width_px"] = ""
                    row["height_px"] = ""
                    row["device_make"] = ""
                    row["device_model"] = ""
                    row["read_error"] = str(e)
            rows.append(row)
    return rows


def write_csv(rows: list[dict], out: Path) -> None:
    if not rows:
        raise SystemExit("No images found.")
    fieldnames = [
        "image_id",
        "class_label",
        "relative_path",
        "filename",
        "format",
        "width_px",
        "height_px",
        "device_make",
        "device_model",
    ]
    # include read_error only if any
    if any("read_error" in r for r in rows):
        fieldnames.append("read_error")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def main():
    p = argparse.ArgumentParser(description="Build GIED metadata.csv from image folders")
    p.add_argument("--root", required=True, help="Root folder with one subfolder per class")
    p.add_argument("--out", default="metadata.csv", help="Output CSV path")
    args = p.parse_args()
    root = Path(args.root)
    if not root.is_dir():
        raise SystemExit(f"Not a directory: {root}")
    rows = scan_dataset(root)
    out = Path(args.out)
    write_csv(rows, out)
    # summary
    from collections import Counter
    c = Counter(r["class_label"] for r in rows)
    print(f"Wrote {len(rows)} rows -> {out.resolve()}")
    for k, v in sorted(c.items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
