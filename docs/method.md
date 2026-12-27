# What the pipeline does, operation by operation

Every function lives in `src/dwip`. Images are loaded as one grayscale channel
of floats in `[0, 1]` and cropped to the scan before anything else, so the
measurements describe the anatomy rather than the black padding around it.

## Denoising

| Step | Function | What it does |
| --- | --- | --- |
| `median-3` | `filters.median_denoise` | Replaces each pixel with the median of its 3 x 3 window. Removes isolated bright or dark pixels and keeps edges. |
| `gaussian-1` | `filters.gaussian_denoise` | Convolution with a Gaussian of sigma = 1 pixel. Smooths grain, also smooths edges. |
| `bilateral` | `filters.bilateral_denoise` | Averages nearby pixels only when their intensities are close, so edges survive the smoothing. |

## Deblurring and sharpening

| Step | Function | What it does |
| --- | --- | --- |
| `wiener` | `filters.wiener_deconvolve` | Wiener deconvolution against a Gaussian point-spread function (sigma = 1.5 pixels, balance 0.01). Tries to undo a known blur. |
| `unsharp` | `filters.unsharp_mask` | Adds a scaled copy of the high-pass residual back: `I + 1.5 (I - G2 * I)`. |
| `laplacian` | `filters.laplacian_sharpen` | `I - 0.5 * laplace(I)`, the Laplacian sharpening the original reports used. |

## Contrast

| Step | Function | What it does |
| --- | --- | --- |
| `hist-eq` | `enhance.histogram_equalization` | Global histogram equalization: spreads the intensities over the full range. |
| `clahe` | `enhance.clahe` | Contrast-limited adaptive histogram equalization with clip limit 0.01 over tiles of an eighth of the image. Boosts local contrast and stops flat areas from being amplified into noise. |
| `stretch` | `enhance.contrast_stretch` | Linear stretch between the 1st and 99th intensity percentiles. |
| `gamma-0.7` | `enhance.gamma_correct` | `I ** 0.7`, which lifts the dark end. |
| `gray-slice` | `enhance.gray_level_slice` | Keeps the band between two intensities and dims everything outside it. This is the gray-level slicing from the reports. |

## Segmentation and edges

| Step | Function | What it does |
| --- | --- | --- |
| Otsu mask | `segment.otsu_mask` | One global threshold chosen by Otsu's method, plus the threshold value. |
| Three bands | `segment.multiotsu_classes` | Multi-level Otsu splits the histogram into three intensity bands and labels each pixel. |
| Mask cleanup | `segment.clean_mask` | Removes specks below a minimum area and closes one-pixel gaps. |
| Sobel edges | `filters.sobel_edges` | Gradient magnitude, scaled to `[0, 1]`. |

The bands are intensity bands, not anatomy. The code separates dark, mid and
bright pixels and reports how much of the frame each covers. It does not label
tissue, fluid or any structure, and no result here is read as a finding.

## Composites

| Step | Chain | Purpose |
| --- | --- | --- |
| `restore` | bilateral -> unsharp | Fidelity first: remove grain, restore edges, leave the tones where they were. |
| `pipeline` | median 3 -> CLAHE -> unsharp | Visibility first: clean the grain, spread the local contrast, sharpen. Trades fidelity for readability, which the numbers show. |

## How the experiment is built

`scripts/run_experiments.py` takes each of the 60 clean slices and makes three
degraded copies:

| Degradation | How |
| --- | --- |
| `gaussian-noise` | add Gaussian noise, sigma = 0.06 of the intensity range |
| `gaussian-blur` | Gaussian blur, sigma = 1.5 pixels |
| `low-light` | multiply by 0.30, then add Gaussian noise, sigma = 0.02 |

Each method runs on each degraded copy and the result is scored against the
clean slice it came from:

| Metric | Definition | Read it as |
| --- | --- | --- |
| PSNR | `10 log10(1 / MSE)` against the clean slice, in dB | how close the result stayed to the original intensities |
| SSIM | structural similarity against the clean slice | whether structure survived, independent of overall brightness |
| Entropy | Shannon entropy of the 256-bin intensity histogram, in bits | how many intensity levels the result actually uses |
| RMS contrast | standard deviation of the intensities | overall spread of the tones |
| Sharpness | variance of the Laplacian | fine edge energy |
| Time | wall-clock milliseconds per call on the machine that ran the script | relative cost between methods |

PSNR and SSIM are fidelity measures: a contrast method that deliberately remaps
the tones scores worse on them even when the result is easier to read. Entropy
and sharpness are reference-free, so they show what the remapping bought. Both
groups are reported for that reason, and the figures are part of the result.
