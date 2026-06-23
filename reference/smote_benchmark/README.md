# Legacy SMOTE benchmark notebooks (reference only)

These Jupyter notebooks train InceptionV3, VGG16, MobileNet-V2, and ResNet50 on a
**SMOTE-balanced dataset created before the train/test split**. That protocol leaks
information between partitions and produces artificially high accuracy (97–98%).

## Contents

| Notebook          | Description                                      |
|-------------------|--------------------------------------------------|
| `InceptionV3.ipynb` | SMOTE + InceptionV3 training pipeline          |
| `VGG16.ipynb`       | SMOTE + VGG16 training pipeline                |
| `MobileNet_V2.ipynb`| SMOTE + MobileNet-V2 training pipeline         |
| `ResNet50.ipynb`    | SMOTE + ResNet50 training pipeline             |
| `Resize.ipynb`      | Image resize utility used in the legacy pipeline |

## Important

- **Not used in the Scientific Data manuscript** technical validation
- **Not modified** for the current submission
- For deployment-realistic evaluation, use `notebooks/GIED_Raw_ResNet50_Colab.ipynb` and `data/split_seed42.csv` instead

## Historical context

These notebooks were part of the earlier GastroEndoNet / Data in Brief workflow. They
remain here for reproducibility of prior experiments only.
