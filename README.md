# Dandy-Walker image processing

Image-processing pipeline for brain MRI in Python. It denoises, deblurs, sharpens, stretches the contrast and splits an image into intensity bands, and it scores every step against the clean original so the effect of each one is a measured number.

The project started as a CS303 Image Processing report on Dandy-Walker malformation images. The reports are kept in `docs/reports/`. This repository is the working code they described, rewritten in Python, run on 60 public brain-MRI slices and on one public Dandy-Walker case image.

## Table of contents

- [Overview](#overview)
- [Key features](#key-features)
- [Data](#data)
- [Method](#method)
- [Results](#results)
- [Repository layout](#repository-layout)
- [Setup](#setup)
- [Usage](#usage)
- [Tests](#tests)
- [Scope](#scope)
- [Contributing](#contributing)
- [Author](#author)

## Overview

The original reports showed one image before and after each operation: sharpening, median filtering, histogram modification, thresholding, gray-level slicing, contrast enhancement, edge detection. A screenshot shows that something changed. It does not show whether the change helped.

This repository turns each of those operations into a function, applies it to degraded copies of public MRI slices, and measures the result against the clean slice. Three degradations are used: Gaussian noise, Gaussian blur and a low-light version. Nine settings are compared on each, including two composites, which gives 1,800 scored runs over 60 slices.

## Key features

- **Eleven processing steps**, each one function in `src/dwip`: median, Gaussian and bilateral denoising, Wiener deconvolution, unsharp masking, Laplacian sharpening, histogram equalization, CLAHE, percentile stretching, gamma correction and gray-level slicing.
- **Threshold segmentation**: Otsu, multi-level Otsu for three intensity bands, mask cleanup with morphology, and Sobel edge maps.
- **Five metrics per run**: PSNR, SSIM, entropy, RMS contrast and sharpness, plus the wall-clock time of the call.
- **Reproducible data**: `scripts/download_data.py` fetches the public images and checks their SHA-256 against `data/manifest.json`.
- **No paid services, no API keys, no GPU.** NumPy, SciPy, scikit-image, Matplotlib and Pillow, on a CPU.

## Data

| | |
| --- | --- |
| 60 sample slices | coronal T1-weighted brain MRI, 12 subjects x 5 slices, from the public Hugging Face dataset [`g4m3r/T1w_MRI_Brain_Slices`](https://huggingface.co/datasets/g4m3r/T1w_MRI_Brain_Slices), built from the OpenNeuro release [ds003592](https://openneuro.org/datasets/ds003592) (Spreng et al., 2022) |
| 1 case image | sagittal T2-weighted MRI of a Dandy-Walker variant, from [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Dandy-Walker-Variante_-_MRT_T2_sagittal.jpg), author Hellerhoff, CC BY-SA 3.0 |

Both sources are public and both are credited in [`docs/data.md`](docs/data.md), which also lists the exact files, their sizes and their hashes. The case image keeps its own CC BY-SA 3.0 licence; the MIT licence here covers the code.

## Method

Every operation is documented with its parameters in [`docs/method.md`](docs/method.md). In short:

1. Load the image as one grayscale channel in `[0, 1]` and crop it to the scan.
2. Degrade it: add Gaussian noise (sigma 0.06), blur it (sigma 1.5 pixels), or scale it to 30% brightness and add noise.
3. Run one method on the degraded image.
4. Score the result against the clean slice: PSNR and SSIM for fidelity, entropy and sharpness for what the tones did, and the time the call took.

Two composites are compared with the single steps:

| Composite | Chain | Purpose |
| --- | --- | --- |
| `restore` | bilateral denoise, then unsharp | fidelity first, tones left where they were |
| `pipeline` | median 3, then CLAHE, then unsharp | visibility first, at a cost in fidelity |

## Results

The full tables are in [`docs/results/metrics.md`](docs/results/metrics.md) and the raw numbers in [`docs/results/metrics.csv`](docs/results/metrics.csv). Clean-slice reference values, means over the 60 slices: entropy 5.94 bits, sharpness 0.02211, RMS contrast 0.1525.

What the measurements say, with the numbers they came from:

| Degradation | Best fidelity | Numbers | What it means |
| --- | --- | --- | --- |
| Gaussian noise | `median-3` | PSNR 27.54 dB, SSIM 0.761, up from 25.39 dB and 0.561 with no processing | a 3 x 3 median removes the grain and keeps the edges, in 3.8 ms per slice |
| Gaussian blur | `wiener` | PSNR 27.65 dB, SSIM 0.907, against 25.30 dB and 0.822 unprocessed | deconvolution wins, but `unsharp` is within 0.5 dB at 0.4 ms, six times faster |
| Low light | `clahe` | entropy 6.85 bits, up from 4.85, while PSNR falls from 16.29 to 15.20 dB | local contrast is bought with fidelity, which is exactly what the two metric families are there to show |

![The clean slice and the three degradations](docs/images/fig-01-degradations.png)

*Figure 1. One sample slice and the three degradations the experiment uses.*

![PSNR of every method against the clean slice, per degradation](docs/images/fig-03-psnr-ssim.png)

*Figure 2. PSNR against the clean slice. `none` is the degraded image before any processing, so the gap to its right is what each method bought.*

![SSIM of every method against the clean slice, per degradation](docs/images/fig-04-ssim.png)

*Figure 3. SSIM against the clean slice. It moves with PSNR here, which is why both are reported rather than one.*

![Entropy and sharpness of every method](docs/images/fig-05-reference-free.png)

*Figure 4. Entropy and sharpness, which need no clean reference. This is where the contrast methods show their gain.*

![Five settings applied to the noisy slice](docs/images/fig-02-methods.png)

*Figure 5. The noisy slice, then four ways of cleaning it. CLAHE amplifies the grain that the median filter removed.*

### The Dandy-Walker case image

The same pipeline on the public case image, at a working resolution of 512 pixels on the long side. Measured on the original and the two composites:

| | entropy (bits) | sharpness | RMS contrast |
| --- | --- | --- | --- |
| original | 7.15 | 0.00185 | 0.271 |
| CLAHE, clip 0.01 | 7.69 | 0.00598 | 0.306 |
| full pipeline | 7.57 | 0.01790 | 0.330 |

The three intensity bands cover 50.6%, 33.5% and 15.8% of the frame, split at 0.34 and 0.70.

![The Dandy-Walker case image, enhanced and segmented](docs/images/fig-06-dandy-walker.png)

*Figure 6. The case image, two enhancements, the Otsu mask outline, the three intensity bands, and gray-level slicing between 0.45 and 0.90.*

![Segmentation and edges on a sample slice](docs/images/fig-07-segmentation.png)

*Figure 7. Three intensity bands and the Sobel gradient magnitude on a clean sample slice.*

## Repository layout

```
src/dwip/          the package: io, metrics, filters, enhance, segment, pipeline, CLI
scripts/           download_data.py, run_experiments.py
tests/             25 tests over metrics, filters, pipeline, segmentation and io
data/samples/      60 public MRI slices
data/dandy_walker/ the public case image
data/manifest.json source URL, size and SHA-256 of every data file
docs/method.md     every operation, its parameters and the metric definitions
docs/data.md       where the images come from and what their licences are
docs/results/      metrics.csv, metrics.md, the case measurements
docs/images/       the figures used here
docs/reports/      the original course reports, unchanged
```

## Setup

```bash
git clone https://github.com/elsayedelmandoh/dandy-walker-image-processing.git
cd dandy-walker-image-processing
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

The data is already in the repository. To fetch it again from the sources:

```bash
python scripts/download_data.py
```

## Usage

```bash
python -m dwip steps                      # list every processing step
python -m dwip info data/dandy_walker/dandy_walker_t2_sagittal.jpg
python -m dwip enhance data/dandy_walker/dandy_walker_t2_sagittal.jpg \
    --steps median-3,clahe,unsharp --out out/enhanced.png
python -m dwip segment data/dandy_walker/dandy_walker_t2_sagittal.jpg \
    --classes 3 --out out/bands.png
python scripts/run_experiments.py         # rebuild every number and figure in docs/
```

`scripts/run_experiments.py` takes about 20 seconds on a laptop CPU and rewrites `docs/results/` and `docs/images/`.

## Tests

```bash
pytest            # or: uv run pytest
```

25 tests cover the metric definitions, the filters, the step registry, the segmentation helpers and the image loader.

## Scope

This is image-processing work on public research images. It is not a diagnostic tool, it makes no clinical claim, and nothing here should be read as a finding about any person.

- The three bands the segmentation produces are **intensity bands**, not anatomy. The code separates dark, mid and bright pixels and reports how much of the frame each covers.
- PSNR and SSIM measure fidelity to a clean reference, so a contrast method that deliberately remaps the tones scores worse on them even when the result is easier to read. Entropy and sharpness are reported next to them for that reason.
- The times are wall-clock milliseconds on one machine, useful for comparing methods with each other, not as a performance claim.
- The case study is a single public image. It shows the pipeline working; it is not a study of the condition.

## Contributing

Issues and pull requests are welcome. If you add a step, register it in `src/dwip/pipeline.py`, add it to `SCORED_METHODS` if it should be measured, and run `python scripts/run_experiments.py` so the tables stay true.

## Author

**Elsayed Elmandoh** - NLP/LLM Engineer

[elsayedelmandoh.github.io](https://elsayedelmandoh.github.io/)
