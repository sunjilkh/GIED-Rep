# Data files

## split_seed42.csv

Stratified train / validation / test partition for the deduplicated GIED archive
(n = 7,478 images).

| Column         | Description                                      |
|----------------|--------------------------------------------------|
| `image_id`     | Row index in metadata.csv (1-based)              |
| `class_label`  | Diagnostic class folder name                     |
| `relative_path`| Path relative to archive root, e.g. `Cancer/001.jpg` |
| `split`        | `train`, `val`, or `test`                        |

**Split policy:** 70% / 15% / 15%, `random_state=42`, stratified by class.

**Counts (deduplicated archive):**

| Split | Images |
|-------|-------:|
| train |  5,234 |
| val   |  1,122 |
| test  |  1,122 |

Regenerate after downloading a new metadata.csv:

```bash
python scripts/generate_split_seed42.py --metadata /path/to/metadata.csv --out data/split_seed42.csv
```
