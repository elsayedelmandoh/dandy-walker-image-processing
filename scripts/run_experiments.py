#!/usr/bin/env python3
"""Score every processing step on the 60 sample slices and draw the figures.

What it does, in one run:

1. loads the 60 public slices in ``data/samples`` (grayscale, cropped to the scan);
2. builds three degradations of each slice: Gaussian noise, Gaussian blur, and a
   low-light version (scaled down, then noise added);
3. runs each method in ``dwip.pipeline.SCORED_METHODS`` on every degraded slice
   and measures PSNR, SSIM, entropy and sharpness against the clean slice, plus
   the wall-clock time of the call;
4. writes ``docs/results/metrics.csv``, ``docs/results/metrics.md`` and the
   figures in ``docs/images``, and measures the Dandy-Walker case image the same
   way into ``docs/results/dandy_walker_case.json``.

Every number in the documentation comes from this script's output.
"""

from __future__ import annotations

import csv
import json
import statistics
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dwip import enhance, filters, io, pipeline, segment  # noqa: E402
from dwip.metrics import entropy, psnr, rms_contrast, sharpness, ssim  # noqa: E402

SAMPLES = ROOT / "data" / "samples"
DANDY = ROOT / "data" / "dandy_walker" / "dandy_walker_t2_sagittal.jpg"
RESULTS = ROOT / "docs" / "results"
IMAGES = ROOT / "docs" / "images"

INK = "#2E3944"
MUTED = "#6B7C8C"
LIGHT = "#AEB9C4"
GOLD = "#A8894F"
PAPER = "#FFFFFF"


def degradations():
    return {
        "gaussian-noise": lambda image, rng: np.clip(image + rng.normal(0.0, 0.06, image.shape), 0.0, 1.0),
        "gaussian-blur": lambda image, rng: ndimage.gaussian_filter(image, sigma=1.5),
        "low-light": lambda image, rng: np.clip(image * 0.30 + rng.normal(0.0, 0.02, image.shape), 0.0, 1.0),
    }


def load_samples() -> list[tuple[str, np.ndarray]]:
    paths = sorted(SAMPLES.glob("*.png"))
    if not paths:
        raise SystemExit("no samples found: run scripts/download_data.py first")
    return [(path.stem, io.load_gray(path)) for path in paths]


def run_grid(samples):
    rows = []
    clean_stats = {"entropy_bits": [], "sharpness": [], "rms_contrast": []}
    rng = np.random.default_rng(20221201)
    for name, clean in samples:
        clean_stats["entropy_bits"].append(entropy(clean))
        clean_stats["sharpness"].append(sharpness(clean))
        clean_stats["rms_contrast"].append(rms_contrast(clean))
        for degradation_name, degrade in degradations().items():
            degraded = degrade(clean, rng)
            rows.append(score_row(name, degradation_name, "none", clean, degraded, 0.0))
            for method in pipeline.SCORED_METHODS:
                start = time.perf_counter()
                result = pipeline.METHODS[method](degraded)
                elapsed_ms = (time.perf_counter() - start) * 1000.0
                rows.append(score_row(name, degradation_name, method, clean, result, elapsed_ms))
    return rows, clean_stats


def score_row(image, degradation, method, clean, result, elapsed_ms):
    return {
        "image": image,
        "degradation": degradation,
        "method": method,
        "psnr_db": psnr(clean, result),
        "ssim": ssim(clean, result),
        "entropy_bits": entropy(result),
        "rms_contrast": rms_contrast(result),
        "sharpness": sharpness(result),
        "runtime_ms": elapsed_ms,
    }


def aggregate(rows):
    grouped: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        grouped.setdefault((row["degradation"], row["method"]), []).append(row)
    summary = []
    for (degradation, method), items in sorted(grouped.items()):
        entry = {"degradation": degradation, "method": method, "n": len(items)}
        for metric in ("psnr_db", "ssim", "entropy_bits", "rms_contrast", "sharpness", "runtime_ms"):
            values = [item[metric] for item in items if np.isfinite(item[metric])]
            entry[f"{metric}_mean"] = statistics.fmean(values) if values else float("nan")
            entry[f"{metric}_std"] = statistics.pstdev(values) if len(values) > 1 else 0.0
        summary.append(entry)
    return summary


def write_csv(summary) -> Path:
    RESULTS.mkdir(parents=True, exist_ok=True)
    target = RESULTS / "metrics.csv"
    fields = ["degradation", "method", "n",
              "psnr_db_mean", "psnr_db_std", "ssim_mean", "ssim_std",
              "entropy_bits_mean", "sharpness_mean", "rms_contrast_mean", "runtime_ms_mean"]
    with target.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for entry in summary:
            writer.writerow({key: round(entry[key], 4) if isinstance(entry[key], float) else entry[key]
                             for key in fields})
    return target


def write_markdown(summary, clean_stats, sample_count) -> Path:
    lines = [
        "# Measured results",
        "",
        f"Every figure below was produced by `scripts/run_experiments.py` on {sample_count} public",
        "brain-MRI slices (12 subjects x 5 coronal slices). Each method was run on each of the",
        "three degradations, and scored against the clean slice it came from. `none` is the",
        "degraded image before any processing, so the gap between `none` and a method is what",
        "that method bought.",
        "",
        "Reference values for the clean slices: entropy "
        f"{statistics.fmean(clean_stats['entropy_bits']):.2f} bits, sharpness "
        f"{statistics.fmean(clean_stats['sharpness']):.5f}, RMS contrast "
        f"{statistics.fmean(clean_stats['rms_contrast']):.4f} (means over the same {sample_count} slices).",
        "",
        "PSNR and SSIM compare a result with the clean slice, so a contrast method that",
        "deliberately remaps the tones scores lower on them even when it makes the image more",
        "readable. That is why entropy and sharpness are reported next to them, and why the",
        "figures in `docs/images` are part of the result, not decoration.",
        "",
    ]
    for degradation in ("gaussian-noise", "gaussian-blur", "low-light"):
        lines += [f"## {degradation}", "",
                  "| Method | PSNR (dB) | SSIM | Entropy (bits) | Sharpness | Time (ms) |",
                  "| --- | --- | --- | --- | --- | --- |"]
        for entry in summary:
            if entry["degradation"] != degradation:
                continue
            psnr_text = (f"{entry['psnr_db_mean']:.2f} +/- {entry['psnr_db_std']:.2f}"
                         if np.isfinite(entry["psnr_db_mean"]) else "identical")
            lines.append(
                f"| `{entry['method']}` | {psnr_text} | "
                f"{entry['ssim_mean']:.3f} +/- {entry['ssim_std']:.3f} | "
                f"{entry['entropy_bits_mean']:.2f} | {entry['sharpness_mean']:.5f} | "
                f"{entry['runtime_ms_mean']:.1f} |"
            )
        lines.append("")
    target = RESULTS / "metrics.md"
    target.write_text("\n".join(lines) + "\n")
    return target


WORKING_SIDE = 512


def dandy_walker_case() -> dict:
    clean = io.load_gray(DANDY, max_side=WORKING_SIDE)
    cases = {
        "original": clean,
        "clahe": enhance.clahe(clean, clip_limit=0.01),
        "pipeline": pipeline.full_pipeline(clean),
        "gamma-0.7": enhance.gamma_correct(clean, gamma=0.7),
    }
    labels, thresholds = segment.multiotsu_classes(clean, classes=3)
    fractions = segment.class_fractions(labels, classes=3)
    record = {
        "image": str(DANDY.relative_to(ROOT)),
        "shape": list(clean.shape),
        "thresholds": [round(t, 4) for t in thresholds],
        "band_fractions": [round(f, 4) for f in fractions],
        "measurements": {
            name: {
                "entropy_bits": round(entropy(image), 4),
                "sharpness": round(sharpness(image), 6),
                "rms_contrast": round(rms_contrast(image), 4),
            }
            for name, image in cases.items()
        },
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "dandy_walker_case.json").write_text(json.dumps(record, indent=2) + "\n")
    return record


def figures(samples, summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({
        "figure.facecolor": PAPER,
        "axes.facecolor": PAPER,
        "axes.edgecolor": "#C7CDD3",
        "axes.labelcolor": INK,
        "text.color": INK,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })
    IMAGES.mkdir(parents=True, exist_ok=True)
    clean = dict(samples)["sub-01_slice_171"]
    rng = np.random.default_rng(7)

    def panel(ax, image, title):
        ax.imshow(image, cmap="gray", vmin=0.0, vmax=1.0)
        ax.set_title(title, color=INK)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    # Figure 1: the three degradations.
    fig, axes = plt.subplots(1, 4, figsize=(11, 2.6))
    panel(axes[0], clean, "clean slice")
    for ax, (name, degrade) in zip(axes[1:], degradations().items()):
        panel(ax, degrade(clean, rng), name)
    fig.tight_layout()
    fig.savefig(IMAGES / "fig-01-degradations.png", dpi=160)
    plt.close(fig)

    # Figure 2: methods on the noisy slice.
    noisy = degradations()["gaussian-noise"](clean, np.random.default_rng(11))
    choices = [("none", noisy), ("median-3", pipeline.METHODS["median-3"](noisy)),
               ("bilateral", pipeline.METHODS["bilateral"](noisy)),
               ("clahe", pipeline.METHODS["clahe"](noisy)),
               ("pipeline", pipeline.METHODS["pipeline"](noisy))]
    fig, axes = plt.subplots(1, 5, figsize=(13, 2.7))
    for ax, (name, image) in zip(axes, choices):
        panel(ax, image, name)
    fig.tight_layout()
    fig.savefig(IMAGES / "fig-02-methods.png", dpi=160)
    plt.close(fig)

    # Figures 3 and 4: the measured comparison.
    methods = ["none"] + pipeline.SCORED_METHODS
    order = ["gaussian-noise", "gaussian-blur", "low-light"]
    colours = {"gaussian-noise": MUTED, "gaussian-blur": LIGHT, "low-light": GOLD}
    width = 0.26
    positions = np.arange(len(methods))

    for metric, label, filename, scale in (
        ("psnr_db", "PSNR against the clean slice (dB)", "fig-03-psnr-ssim.png", None),
        ("ssim", "SSIM against the clean slice", "fig-04-ssim.png", None),
    ):
        fig, ax = plt.subplots(figsize=(10, 3.4))
        for offset, degradation in zip((-width, 0.0, width), order):
            values = [next(entry[metric + "_mean"] for entry in summary
                           if entry["degradation"] == degradation and entry["method"] == method)
                      for method in methods]
            ax.bar(positions + offset, values, width=width, label=degradation,
                   color=colours[degradation], edgecolor="none")
        ax.set_xticks(positions)
        ax.set_xticklabels(methods, rotation=20, ha="right")
        ax.set_ylabel(label)
        ax.legend(frameon=False, fontsize=8, ncol=3)
        ax.grid(axis="y", color="#E4E8EC", linewidth=0.8)
        ax.set_axisbelow(True)
        fig.tight_layout()
        fig.savefig(IMAGES / filename, dpi=160)
        plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(11, 3.3))
    for ax, metric, label in ((axes[0], "entropy_bits_mean", "Entropy of the result (bits)"),
                              (axes[1], "sharpness_mean", "Sharpness of the result (Laplacian variance)")):
        for offset, degradation in zip((-width, 0.0, width), order):
            values = [next(entry[metric] for entry in summary
                           if entry["degradation"] == degradation and entry["method"] == method)
                      for method in methods]
            ax.bar(positions + offset, values, width=width, label=degradation,
                   color=colours[degradation], edgecolor="none")
        ax.set_xticks(positions)
        ax.set_xticklabels(methods, rotation=25, ha="right")
        ax.set_title(label, color=INK)
        ax.grid(axis="y", color="#E4E8EC", linewidth=0.8)
        ax.set_axisbelow(True)
    axes[1].set_yscale("log")
    axes[0].legend(frameon=False, fontsize=8, ncol=3)
    fig.tight_layout()
    fig.savefig(IMAGES / "fig-05-reference-free.png", dpi=160)
    plt.close(fig)

    # Figure 6: the Dandy-Walker case.
    dw = io.load_gray(DANDY, max_side=WORKING_SIDE)
    labels, thresholds = segment.multiotsu_classes(dw, classes=3)
    mask, otsu = segment.otsu_mask(dw)
    cleaned = segment.clean_mask(mask)
    band_cmap = matplotlib.colors.ListedColormap(["#1B1F24", "#7C8A96", "#D9DEE3"])
    fig, axes = plt.subplots(2, 3, figsize=(9.5, 6.2))
    panel(axes[0, 0], dw, "original (public case image)")
    panel(axes[0, 1], enhance.clahe(dw, clip_limit=0.01), "CLAHE, clip 0.01")
    panel(axes[0, 2], pipeline.full_pipeline(dw), "full pipeline")
    axes[1, 0].imshow(dw, cmap="gray", vmin=0.0, vmax=1.0)
    axes[1, 0].contour(cleaned, levels=[0.5], colors=[GOLD], linewidths=1.1)
    axes[1, 0].set_title(f"Otsu mask, threshold {otsu:.2f}", color=INK)
    axes[1, 0].set_xticks([]); axes[1, 0].set_yticks([])
    for spine in axes[1, 0].spines.values():
        spine.set_visible(False)
    axes[1, 1].imshow(labels, cmap=band_cmap, vmin=0, vmax=2)
    axes[1, 1].set_title("three intensity bands (multi-Otsu)", color=INK)
    axes[1, 1].set_xticks([]); axes[1, 1].set_yticks([])
    for spine in axes[1, 1].spines.values():
        spine.set_visible(False)
    panel(axes[1, 2], enhance.gray_level_slice(dw, low=0.45, high=0.9), "gray-level slice, 0.45-0.90")
    fig.tight_layout()
    fig.savefig(IMAGES / "fig-06-dandy-walker.png", dpi=160)
    plt.close(fig)

    # Figure 7: segmentation on a sample slice.
    fig, axes = plt.subplots(1, 3, figsize=(10, 2.8))
    panel(axes[0], clean, "clean slice")
    labels_s, _ = segment.multiotsu_classes(clean, classes=3)
    axes[1].imshow(labels_s, cmap="gray", vmin=0, vmax=2)
    axes[1].set_title("three intensity bands", color=INK)
    axes[1].set_xticks([]); axes[1].set_yticks([])
    for spine in axes[1].spines.values():
        spine.set_visible(False)
    edges = filters.sobel_edges(clean)
    panel(axes[2], edges, "Sobel gradient magnitude")
    fig.tight_layout()
    fig.savefig(IMAGES / "fig-07-segmentation.png", dpi=160)
    plt.close(fig)


def main() -> int:
    samples = load_samples()
    rows, clean_stats = run_grid(samples)
    summary = aggregate(rows)
    csv_path = write_csv(summary)
    md_path = write_markdown(summary, clean_stats, len(samples))
    case = dandy_walker_case()
    figures(samples, summary)
    print(f"slices      {len(samples)}")
    print(f"measurements {len(rows)}")
    print(f"csv         {csv_path.relative_to(ROOT)}")
    print(f"table       {md_path.relative_to(ROOT)}")
    print(f"case        docs/results/dandy_walker_case.json")
    print(f"figures     {len(list(IMAGES.glob('fig-*.png')))} in docs/images")
    print("dandy-walker bands: " + ", ".join(f"{f * 100:.1f}%" for f in case["band_fractions"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
