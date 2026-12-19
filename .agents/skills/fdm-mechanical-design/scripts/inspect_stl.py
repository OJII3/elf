# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.26", "trimesh>=4.6,<6", "scipy>=1.12"]
# ///
"""Geometric screening of one FDM part, in mm, with the build axis along +Z."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
import trimesh


def section_area(mesh, z):
    segments, faces = trimesh.intersections.mesh_plane(
        mesh, [0, 0, 1], [0, 0, z], return_faces=True
    )
    # Orient each segment using the surface normal. The signed shoelace sum
    # subtracts holes and adds disjoint islands without reconstructing loops.
    a, b = segments[:, 0, :2], segments[:, 1, :2]
    nx, ny = mesh.face_normals[faces, :2].T
    dx, dy = (b - a).T
    orientation = np.sign(nx * dy - ny * dx)
    return float(orientation @ (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2)


def inspect_mesh(mesh, layer_height, load_dir):
    if not mesh.is_volume or mesh.body_count != 1:
        raise ValueError("Expected one closed, consistently oriented solid in mm")
    if not math.isfinite(layer_height) or layer_height <= 0:
        raise ValueError("Layer height must be positive and finite")
    fraction = None
    if load_dir is not None:
        length = math.hypot(*load_dir)
        if not math.isfinite(length) or length == 0:
            raise ValueError("Load direction must be finite and nonzero")
        fraction = abs(load_dir[2]) / length

    bottom, top = mesh.bounds[:, 2]
    # Sample the middle of the last partial layer as well.
    layers = math.ceil((top - bottom) / layer_height)
    areas = []
    for i in range(layers):
        low = bottom + i * layer_height
        if low >= top:
            break
        z = (low + min(low + layer_height, top)) / 2
        areas.append((section_area(mesh, z), z))
    area, height = min(areas)
    on_bed = mesh.triangles[:, :, 2].max(axis=1) <= bottom + 1e-6
    overhang = mesh.face_normals[:, 2] < -math.cos(math.pi / 4) - 1e-9
    corners = (~mesh.face_adjacency_convex) & (mesh.face_adjacency_angles >= math.pi / 3)
    edges = mesh.vertices[mesh.face_adjacency_edges[corners]]
    lengths = np.linalg.norm(edges[:, 1] - edges[:, 0], axis=1)
    return {
        "size_mm": mesh.extents.tolist(),
        "sharp_inside_edge_length_mm": float(lengths.sum()),
        "volume_mm3": float(mesh.volume),
        "bed_contact_mm2": float(mesh.area_faces[on_bed].sum()),
        "unsupported_area_mm2": float(mesh.area_faces[overhang & ~on_bed].sum()),
        "min_layer_area_mm2": area,
        "min_layer_z_from_bed_mm": float(height - bottom),
        "load_z_fraction": fraction,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", type=Path)
    parser.add_argument("--layer-height", type=float, required=True, help="mm")
    parser.add_argument("--load-dir", type=float, nargs=3, metavar=("X", "Y", "Z"))
    args = parser.parse_args()
    try:
        mesh = trimesh.load_mesh(args.part, file_type="stl")
        result = inspect_mesh(mesh, args.layer_height, args.load_dir)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
