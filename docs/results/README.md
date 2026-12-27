# Results

- `metrics.csv` and `metrics.md`: every measured number, per degradation and per
  method, over the 60 sample slices. Regenerate with `python scripts/run_experiments.py`.
- `dandy_walker_case.json`: the measurements for the public Dandy-Walker case
  image, at a working resolution of 512 pixels on the long side.
- `../images/fig-*.png`: the figures embedded in the top-level README.

## The Dandy-Walker case, measured

| | entropy (bits) | sharpness | RMS contrast |
| --- | --- | --- | --- |
| original | 7.15 | 0.00185 | 0.271 |
| CLAHE, clip 0.01 | 7.69 | 0.00598 | 0.306 |
| full pipeline | 7.57 | 0.01790 | 0.330 |
| gamma 0.7 | 7.00 | 0.00155 | 0.242 |

The three intensity bands cover 50.6%, 33.5% and 15.8% of the frame, split at
0.34 and 0.70. Those are fractions of dark, mid and bright pixels. They say
nothing about what any of those pixels are.
