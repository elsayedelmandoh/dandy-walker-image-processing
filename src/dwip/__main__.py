"""Command line entry point: ``python -m dwip``."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from . import enhance, filters, io, pipeline, segment
from .metrics import entropy, rms_contrast, sharpness


def _load(path: str) -> np.ndarray:
    return io.load_gray(path)


def cmd_info(args) -> None:
    image = _load(args.image)
    print(f"file        {args.image}")
    print(f"shape       {image.shape[0]} x {image.shape[1]}")
    print(f"range       {image.min():.3f} .. {image.max():.3f}")
    print(f"entropy     {entropy(image):.3f} bits")
    print(f"rms         {rms_contrast(image):.4f}")
    print(f"sharpness   {sharpness(image):.6f}")


def cmd_steps(args) -> None:
    print("available steps:")
    for name in sorted(pipeline.METHODS):
        print(f"  {name}")


def cmd_enhance(args) -> None:
    image = _load(args.image)
    steps = [s.strip() for s in args.steps.split(",") if s.strip()]
    result = pipeline.apply_steps(image, steps)
    out = Path(args.out)
    io.save_gray(out, result)
    print(f"steps       {' -> '.join(steps)}")
    print(f"entropy     {entropy(image):.3f} -> {entropy(result):.3f} bits")
    print(f"rms         {rms_contrast(image):.4f} -> {rms_contrast(result):.4f}")
    print(f"sharpness   {sharpness(image):.6f} -> {sharpness(result):.6f}")
    print(f"written     {out}")


def cmd_segment(args) -> None:
    image = _load(args.image)
    labels, thresholds = segment.multiotsu_classes(image, classes=args.classes)
    fractions = segment.class_fractions(labels, classes=args.classes)
    print("thresholds  " + ", ".join(f"{t:.3f}" for t in thresholds))
    for index, fraction in enumerate(fractions):
        print(f"band {index}     {fraction * 100:5.1f}% of the frame")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    io.save_gray(out, labels / max(1, args.classes - 1))
    print(f"written     {out}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dwip", description="Image processing for brain MRI.")
    sub = parser.add_subparsers(dest="command", required=True)

    info = sub.add_parser("info", help="print shape and image statistics")
    info.add_argument("image")
    info.set_defaults(func=cmd_info)

    steps = sub.add_parser("steps", help="list the available processing steps")
    steps.set_defaults(func=cmd_steps)

    enhance_cmd = sub.add_parser("enhance", help="run steps on one image and write the result")
    enhance_cmd.add_argument("image")
    enhance_cmd.add_argument("--steps", default="pipeline", help="comma-separated step names")
    enhance_cmd.add_argument("--out", required=True)
    enhance_cmd.set_defaults(func=cmd_enhance)

    segment_cmd = sub.add_parser("segment", help="split an image into intensity bands")
    segment_cmd.add_argument("image")
    segment_cmd.add_argument("--classes", type=int, default=3)
    segment_cmd.add_argument("--out", required=True)
    segment_cmd.set_defaults(func=cmd_segment)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
