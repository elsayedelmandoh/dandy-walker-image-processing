# The images this project runs on

Two public sources. Nothing here is patient data collected for this project, and
no private or clinical record is stored in the repository.

## 1. The 60 sample slices

| | |
| --- | --- |
| What | 60 coronal T1-weighted brain MRI slices, 256 x 176 pixels, 8-bit PNG |
| Subjects | 12 (sub-01, 05, 11, 17, 23, 29, 35, 41, 47, 53, 59, 71), 5 slices each (151, 161, 171, 181, 191) |
| Where | Hugging Face dataset [`g4m3r/T1w_MRI_Brain_Slices`](https://huggingface.co/datasets/g4m3r/T1w_MRI_Brain_Slices), file `images.zip` (352 MB) |
| Original study | OpenNeuro release [ds003592](https://openneuro.org/datasets/ds003592), Spreng et al., *Neurocognitive aging data release with behavioral, structural, and multi-echo functional MRI measures* (2022) |
| Licence | the dataset card lists MIT; the study it is built from is a public OpenNeuro release |
| Kept in the repo | the 60 slices in `data/samples`, about 2.5 MB in total |

The dataset card describes 301 healthy adults with 30 coronal slices each. This
project uses 60 of those slices, chosen to spread the subjects across the
release, and does not use the age, sex or education columns at all.

`data/manifest.json` records the source URL, byte size and SHA-256 of every
sample file, so the copy in this repo can be checked against the source.

## 2. The Dandy-Walker case image

| | |
| --- | --- |
| What | one sagittal T2-weighted MRI, 923 x 958 pixels, JPEG, used as the worked example |
| Where | Wikimedia Commons, [`Dandy-Walker-Variante - MRT T2 sagittal.jpg`](https://commons.wikimedia.org/wiki/File:Dandy-Walker-Variante_-_MRT_T2_sagittal.jpg) |
| Author | Hellerhoff |
| Licence | CC BY-SA 3.0 |
| Kept in the repo | `data/dandy_walker/dandy_walker_t2_sagittal.jpg`, unmodified |

The image keeps its own CC BY-SA 3.0 licence. The MIT licence in this repository
covers the code, not that file.

## Getting the data again

```bash
python scripts/download_data.py                        # downloads the 352 MB archive, keeps 60 slices
python scripts/download_data.py --archive images.zip   # reuse a local copy of images.zip
```

The script skips files that are already present and fails if a file's hash no
longer matches the manifest.

## What the images are not

These are research and teaching images. This repository does no diagnosis, no
measurement of clinical features and no comparison with any patient group, and
nothing here is a medical device or a clinical tool.
