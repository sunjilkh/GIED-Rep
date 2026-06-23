# Example results — raw ResNet50 baseline

These files were extracted from an executed `GIED_Raw_ResNet50_Colab.ipynb` using
`scripts/extract_colab_notebook_results.py`.

They correspond to the Technical Validation baseline reported in the Scientific Data
manuscript. Metrics were obtained on the **raw, imbalanced** test partition defined
in `data/split_seed42.csv`.

Reproduce locally:

```bash
python scripts/extract_colab_notebook_results.py \
  --notebook notebooks/GIED_Raw_ResNet50_Colab.ipynb \
  --out example_results/raw_resnet50
```

Note: headline accuracy may differ slightly if the notebook was run on the
pre-deduplication archive (n = 7,499) versus the final release (n = 7,478).
