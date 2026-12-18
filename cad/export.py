"""Build the 500 mm lower-body print set with OpenSCAD 2021.01 or newer."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile, ZIP_DEFLATED

source = Path(__file__).resolve().parent / "lower-body.scad"
destination = Path(sys.argv[1] if len(sys.argv) > 1 else "lower-body-stl")
destination.mkdir(parents=True, exist_ok=True)


def export(job):
    name, side = job
    path = destination / f"{name}{side}.stl"
    command = [
        "openscad", "--hardwarnings", "--export-format", "binstl",
        "-D", f'piece="{name}"', "-D", f"mirror_part={'true' if side == '-R' else 'false'}",
        "-o", str(path), str(source),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode or "WARNING:" in result.stderr or "ERROR:" in result.stderr:
        raise RuntimeError(f"{path}: {result.stderr}")
    return path


jobs = [("gauges", ""), ("bridge", "")]
jobs += [(name, side) for name in ("carrier", "roll_cover", "elbow", "pitch_cover",
                                  "thigh", "rod", "shin")
         for side in ("-L", "-R")]
with ThreadPoolExecutor(max_workers=4) as pool, ZipFile(
    destination / "elf-lower-body.zip", "w", ZIP_DEFLATED
) as archive:
    for path in pool.map(export, jobs):
        archive.write(path, path.name)
        print(path)
    for name in ("README.md", "assets/icon.svg", "assets/character-base-turnaround.svg",
                 "assets/lower-body-preview.png", "assets/hip-mounts.png", "assets/knee-linkage.png",
                 "cad/lower-body.scad", "cad/sts3215.scad", "cad/export.py"):
        archive.write(source.parent.parent / name, name)
