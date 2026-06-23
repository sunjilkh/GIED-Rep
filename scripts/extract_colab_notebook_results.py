"""
Extract figures, logs, and metrics from an executed GIED_Raw_ResNet50_Colab.ipynb.

Usage:
  python extract_colab_notebook_results.py --notebook "../GIED_Raw_ResNet50_Colab.ipynb"
"""
from __future__ import annotations

import argparse
import base64
import json
import re
from pathlib import Path


def extract_notebook(nb_path: Path, out_dir: Path) -> None:
    nb = json.loads(nb_path.read_text(encoding="utf-8"))
    out_dir.mkdir(parents=True, exist_ok=True)

    all_stdout: list[str] = []
    img_idx = 0
    epoch_lines: list[str] = []

    for cell_i, cell in enumerate(nb.get("cells", [])):
        if cell.get("cell_type") != "code":
            continue
        for out in cell.get("outputs", []):
            otype = out.get("output_type", "")
            if otype == "stream":
                text = "".join(out.get("text", []))
                if text.strip():
                    all_stdout.append(f"--- cell {cell_i} ({out.get('name', 'stdout')}) ---\n{text}")
                    for line in text.splitlines():
                        if re.match(r"Epoch \d+/\d+", line.strip()):
                            epoch_lines.append(line.strip())
            elif otype == "display_data":
                data = out.get("data", {})
                png_b64 = data.get("image/png")
                if png_b64:
                    img_idx += 1
                    raw = base64.b64decode(png_b64)
                    # name by order: 1=confusion, 2=curves (typical notebook order)
                    if img_idx == 1:
                        fname = "ResNet50_RawMeta_confusion.png"
                    elif img_idx == 2:
                        fname = "ResNet50_RawMeta_curves.png"
                    else:
                        fname = f"figure_{img_idx:02d}.png"
                    (out_dir / fname).write_bytes(raw)
            elif otype == "execute_result":
                data = out.get("data", {})
                png_b64 = data.get("image/png")
                if png_b64:
                    img_idx += 1
                    (out_dir / f"figure_{img_idx:02d}.png").write_bytes(
                        base64.b64decode(png_b64)
                    )

    (out_dir / "training_log_full.txt").write_text("\n\n".join(all_stdout), encoding="utf-8")
    (out_dir / "training_epochs.txt").write_text("\n".join(epoch_lines) + "\n", encoding="utf-8")

    # CSV history from epoch lines
    hist_rows = []
    for line in epoch_lines:
        em = re.search(
            r"Epoch (\d+)/(\d+) \| train acc ([\d.]+) f1 ([\d.]+) \| val acc ([\d.]+) f1 ([\d.]+)",
            line,
        )
        if em:
            hist_rows.append({
                "epoch": int(em.group(1)),
                "train_acc": float(em.group(3)),
                "train_macro_f1": float(em.group(4)),
                "val_acc": float(em.group(5)),
                "val_macro_f1": float(em.group(6)),
            })
    if hist_rows:
        import csv
        csv_path = out_dir / "training_history.csv"
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(hist_rows[0].keys()))
            w.writeheader()
            w.writerows(hist_rows)

    # Parse headline test metrics from stdout
    metrics: dict[str, str | float | int] = {
        "source_notebook": str(nb_path.resolve()),
    }
    full_text = "\n".join(all_stdout)
    for key, pattern in [
        ("test_accuracy_pct", r"Accuracy\s+:\s+([\d.]+)%"),
        ("test_macro_f1_pct", r"Macro-F1\s+:\s+([\d.]+)%"),
        ("test_cwf1_pct", r"CWF1\s+:\s+([\d.]+)%"),
        ("test_cancer_recall_pct", r"Cancer recall:\s+([\d.]+)%"),
        ("best_val_macro_f1", r"best val macro-F1 ([\d.]+)"),
        ("early_stop_epoch", r"Early stop epoch (\d+)"),
    ]:
        m = re.search(pattern, full_text)
        if m:
            val = m.group(1)
            metrics[key] = float(val) if "." in val else int(val)

    if epoch_lines:
        metrics["n_epochs_logged"] = len(epoch_lines)
        # best val f1 from epoch lines
        best_ep, best_f1 = None, -1.0
        for line in epoch_lines:
            em = re.search(r"Epoch (\d+)/\d+.*val acc ([\d.]+) f1 ([\d.]+)", line)
            if em:
                f1 = float(em.group(3))
                if f1 > best_f1:
                    best_f1, best_ep = f1, int(em.group(1))
        if best_ep is not None:
            metrics["best_val_macro_f1_epoch"] = best_ep
            metrics["best_val_macro_f1_from_log"] = best_f1

    (out_dir / "metrics_summary.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )

    # Per-class report block
    report_m = re.search(
        r"(={5,}\s*RAW HOLDOUT TEST\s*={5,}.*?weighted avg.*)",
        full_text,
        re.DOTALL,
    )
    if report_m:
        (out_dir / "test_classification_report.txt").write_text(
            report_m.group(1).strip() + "\n", encoding="utf-8"
        )

    readme = f"""GIED Raw ResNet50 Colab — extracted results
=============================================
Source: {nb_path.name}

Files:
  metrics_summary.json          — headline test metrics
  test_classification_report.txt — per-class precision/recall/F1
  training_history.csv          — epoch, train/val acc & macro-F1
  training_epochs.txt           — one line per epoch
  training_log_full.txt         — all notebook stdout
  ResNet50_RawMeta_confusion.png — confusion matrix (if present)
  ResNet50_RawMeta_curves.png    — accuracy / macro-F1 curves (if present)

Note: Full results JSON and .pth were saved on Colab only unless you downloaded them.
"""
    (out_dir / "README.txt").write_text(readme, encoding="utf-8")

    print(f"Wrote {img_idx} image(s) and logs to {out_dir.resolve()}")
    for k, v in metrics.items():
        if k != "source_notebook":
            print(f"  {k}: {v}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument(
        "--notebook",
        default=str(
            Path(__file__).resolve().parent.parent
            / "notebooks"
            / "GIED_Raw_ResNet50_Colab.ipynb"
        ),
        help="Path to executed .ipynb",
    )
    p.add_argument(
        "--out",
        default=str(
            Path(__file__).resolve().parent.parent
            / "example_results"
            / "raw_resnet50"
        ),
        help="Output directory",
    )
    args = p.parse_args()
    extract_notebook(Path(args.notebook), Path(args.out))


if __name__ == "__main__":
    main()
