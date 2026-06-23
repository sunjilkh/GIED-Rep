# Publishing checklist (GitHub + Zenodo)

Use this checklist when making the code repository public alongside the
*Scientific Data* manuscript.

## 1. Pre-flight

- [ ] Replace `[username]`, author names, and placeholder DOIs in `README.md` and `CITATION.cff`
- [ ] Confirm `data/split_seed42.csv` matches the deposited dataset `metadata.csv`
- [ ] Run `python scripts/build_gied_metadata.py` on the final archive and diff against Mendeley `metadata.csv`
- [ ] Re-execute `notebooks/GIED_Raw_ResNet50_Colab.ipynb` on Colab if metrics need updating for n = 7,478

## 2. Create GitHub repository

```bash
cd gied-code-repo
git init
git add .
git commit -m "Initial public release: GIED metadata and validation code"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/gied-code.git
git push -u origin main
```

Suggested repository name: `gied-code` or `GIED-scientific-data`

## 3. Archive on Zenodo (recommended for Scientific Data)

1. Log in to [zenodo.org](https://zenodo.org) with your GitHub account
2. Enable Zenodo–GitHub integration for the new repository
3. Create a **GitHub release** (tag e.g. `v1.0.0`) — Zenodo will mint a DOI automatically
4. Copy the Zenodo DOI into:
   - Manuscript **Code availability** section
   - `README.md` badge and citation block
   - `CITATION.cff` `doi` field

## 4. Manuscript Code availability text

After Zenodo DOI is assigned, replace the placeholder in the manuscript with:

> Custom code used to generate the metadata table and to perform the technical
> validation experiments is available at https://github.com/YOUR_USERNAME/gied-code
> and archived on Zenodo (https://doi.org/10.5281/zenodo.XXXXXXX).

## 5. What is NOT in this repository

| Item | Where to find it |
|------|------------------|
| 7,478 JPG images | Mendeley / Dataverse dataset deposit |
| `metadata.csv` (full) | Bundled with image archive on Mendeley |
| Patient data | Not distributed |

## 6. Repository size notes

- SMOTE reference notebooks are stored **without cell outputs** (~30 KB each)
- Re-run locally or on Colab to reproduce their historical results
- Main ResNet50 notebook is ~1 MB (code only; run on Colab with GPU)
