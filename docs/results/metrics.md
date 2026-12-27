# Measured results

Every figure below was produced by `scripts/run_experiments.py` on 60 public
brain-MRI slices (12 subjects x 5 coronal slices). Each method was run on each of the
three degradations, and scored against the clean slice it came from. `none` is the
degraded image before any processing, so the gap between `none` and a method is what
that method bought.

Reference values for the clean slices: entropy 5.94 bits, sharpness 0.02211, RMS contrast 0.1525 (means over the same 60 slices).

PSNR and SSIM compare a result with the clean slice, so a contrast method that
deliberately remaps the tones scores lower on them even when it makes the image more
readable. That is why entropy and sharpness are reported next to them, and why the
figures in `docs/images` are part of the result, not decoration.

## gaussian-noise

| Method | PSNR (dB) | SSIM | Entropy (bits) | Sharpness | Time (ms) |
| --- | --- | --- | --- | --- | --- |
| `bilateral` | 27.51 +/- 0.18 | 0.650 +/- 0.024 | 6.47 | 0.04924 | 29.6 |
| `clahe` | 14.83 +/- 0.72 | 0.333 +/- 0.052 | 6.90 | 0.25546 | 3.7 |
| `gaussian-1` | 26.77 +/- 0.82 | 0.717 +/- 0.016 | 6.47 | 0.00162 | 0.3 |
| `hist-eq` | 8.22 +/- 0.86 | 0.239 +/- 0.071 | 6.95 | 0.26660 | 1.6 |
| `median-3` | 27.54 +/- 0.53 | 0.761 +/- 0.014 | 6.28 | 0.01025 | 3.8 |
| `none` | 25.39 +/- 0.08 | 0.561 +/- 0.028 | 6.34 | 0.07570 | 0.0 |
| `pipeline` | 13.45 +/- 0.77 | 0.326 +/- 0.052 | 6.73 | 0.11897 | 8.3 |
| `restore` | 21.62 +/- 0.45 | 0.490 +/- 0.030 | 6.22 | 0.16509 | 28.0 |
| `unsharp` | 17.63 +/- 0.33 | 0.341 +/- 0.030 | 5.91 | 0.34531 | 0.4 |
| `wiener` | 20.75 +/- 0.89 | 0.478 +/- 0.015 | 6.45 | 0.03460 | 2.5 |

## gaussian-blur

| Method | PSNR (dB) | SSIM | Entropy (bits) | Sharpness | Time (ms) |
| --- | --- | --- | --- | --- | --- |
| `bilateral` | 24.32 +/- 1.01 | 0.711 +/- 0.022 | 6.00 | 0.00091 | 27.2 |
| `clahe` | 12.69 +/- 1.14 | 0.576 +/- 0.074 | 7.14 | 0.00226 | 3.8 |
| `gaussian-1` | 24.41 +/- 1.21 | 0.773 +/- 0.020 | 6.02 | 0.00019 | 0.3 |
| `hist-eq` | 8.33 +/- 0.83 | 0.341 +/- 0.062 | 7.46 | 0.00268 | 1.1 |
| `median-3` | 25.07 +/- 1.17 | 0.809 +/- 0.017 | 6.01 | 0.00039 | 2.1 |
| `none` | 25.30 +/- 1.17 | 0.822 +/- 0.016 | 6.03 | 0.00035 | 0.0 |
| `pipeline` | 11.97 +/- 1.16 | 0.554 +/- 0.080 | 6.91 | 0.00807 | 6.4 |
| `restore` | 25.42 +/- 0.92 | 0.759 +/- 0.022 | 5.88 | 0.00298 | 27.8 |
| `unsharp` | 27.22 +/- 1.02 | 0.899 +/- 0.009 | 5.81 | 0.00152 | 0.4 |
| `wiener` | 27.65 +/- 1.03 | 0.907 +/- 0.009 | 5.99 | 0.00178 | 2.4 |

## low-light

| Method | PSNR (dB) | SSIM | Entropy (bits) | Sharpness | Time (ms) |
| --- | --- | --- | --- | --- | --- |
| `bilateral` | 15.98 +/- 1.39 | 0.379 +/- 0.018 | 4.72 | 0.00171 | 27.3 |
| `clahe` | 15.20 +/- 0.97 | 0.329 +/- 0.054 | 6.85 | 0.27227 | 3.8 |
| `gaussian-1` | 16.09 +/- 1.45 | 0.415 +/- 0.014 | 4.79 | 0.00015 | 0.3 |
| `hist-eq` | 8.18 +/- 0.86 | 0.229 +/- 0.069 | 6.92 | 0.29933 | 1.6 |
| `median-3` | 16.15 +/- 1.44 | 0.441 +/- 0.016 | 4.71 | 0.00097 | 3.9 |
| `none` | 16.29 +/- 1.46 | 0.416 +/- 0.012 | 4.85 | 0.00788 | 0.0 |
| `pipeline` | 13.35 +/- 0.84 | 0.313 +/- 0.053 | 6.73 | 0.12807 | 8.2 |
| `restore` | 16.23 +/- 1.40 | 0.403 +/- 0.019 | 4.81 | 0.00626 | 27.8 |
| `unsharp` | 16.77 +/- 1.51 | 0.372 +/- 0.014 | 4.74 | 0.03790 | 0.4 |
| `wiener` | 16.61 +/- 1.47 | 0.445 +/- 0.017 | 4.99 | 0.00332 | 2.3 |

