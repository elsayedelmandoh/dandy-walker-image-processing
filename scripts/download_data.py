#!/usr/bin/env python3
"""Fetch the public images this project runs on.

Two sources, both public and both credited in ``docs/data.md``:

* 60 coronal T1-weighted slices from the Hugging Face dataset
  ``g4m3r/T1w_MRI_Brain_Slices``, which is built from the OpenNeuro release
  ds003592 (Spreng et al., "Neurocognitive aging data release", 2022). The
  dataset ships as one 352 MB archive, so the script downloads it, keeps the
  60 slices the experiments use and discards the rest.
* one sagittal T2-weighted MRI of a Dandy-Walker variant from Wikimedia
  Commons, CC BY-SA 3.0, author Hellerhoff.

The script writes ``data/manifest.json`` with the URL, byte size and SHA-256 of
every file it saved, and checks those hashes when a file is already present.

    python scripts/download_data.py                 # fetch and extract
    python scripts/download_data.py --archive images.zip   # reuse a local copy
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "data" / "samples"
DANDY = ROOT / "data" / "dandy_walker"
MANIFEST = ROOT / "data" / "manifest.json"

ARCHIVE_URL = "https://huggingface.co/datasets/g4m3r/T1w_MRI_Brain_Slices/resolve/main/images.zip"

SUBJECTS = ["sub-01", "sub-05", "sub-11", "sub-17", "sub-23", "sub-29",
            "sub-35", "sub-41", "sub-47", "sub-53", "sub-59", "sub-71"]
SLICES = [151, 161, 171, 181, 191]

DANDY_URL = "https://upload.wikimedia.org/wikipedia/commons/9/9d/Dandy-Walker-Variante_-_MRT_T2_sagittal.jpg"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, target: Path) -> Path:
    if target.exists():
        return target
    request = urllib.request.Request(url, headers={"User-Agent": "dwip-data/1.0"})
    with urllib.request.urlopen(request, timeout=300) as response, target.open("wb") as handle:
        while True:
            chunk = response.read(1 << 20)
            if not chunk:
                break
            handle.write(chunk)
    return target


def extract_slices(archive: Path) -> list[dict]:
    entries = []
    SAMPLES.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as bundle:
        for subject in SUBJECTS:
            for index in SLICES:
                member = f"images/{subject}_slice_{index}.png"
                target = SAMPLES / f"{subject}_slice_{index}.png"
                if not target.exists():
                    target.write_bytes(bundle.read(member))
                entries.append({
                    "path": str(target.relative_to(ROOT)),
                    "source": f"{ARCHIVE_URL}#{member}",
                    "bytes": target.stat().st_size,
                    "sha256": sha256(target),
                })
                print(f"saved   {target.relative_to(ROOT)}  {target.stat().st_size:,} bytes")
    return entries


def fetch_dandy() -> dict:
    target = DANDY / "dandy_walker_t2_sagittal.jpg"
    DANDY.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        download(DANDY_URL, target)
        print(f"saved   {target.relative_to(ROOT)}  {target.stat().st_size:,} bytes")
    return {"path": str(target.relative_to(ROOT)), "source": DANDY_URL,
            "bytes": target.stat().st_size, "sha256": sha256(target)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", help="a local images.zip to reuse instead of downloading")
    args = parser.parse_args()

    entries: list[dict] = []
    if args.archive:
        entries.extend(extract_slices(Path(args.archive)))
    else:
        with tempfile.TemporaryDirectory() as workspace:
            archive = download(ARCHIVE_URL, Path(workspace) / "images.zip")
            entries.extend(extract_slices(archive))
    entries.append(fetch_dandy())

    if MANIFEST.exists():
        previous = {item["path"]: item for item in json.loads(MANIFEST.read_text())["files"]}
        for entry in entries:
            old = previous.get(entry["path"])
            if old and old["sha256"] != entry["sha256"]:
                print(f"hash mismatch for {entry['path']}: {old['sha256']} -> {entry['sha256']}")
                return 1
    MANIFEST.write_text(json.dumps({"files": entries}, indent=2) + "\n")
    print(f"manifest {MANIFEST.relative_to(ROOT)}  {len(entries)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
