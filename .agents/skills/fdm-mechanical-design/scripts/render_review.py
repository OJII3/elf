# /// script
# requires-python = ">=3.10"
# dependencies = ["pyvista>=0.46,<0.50", "numpy>=1.26"]
# ///
"""Render one STL from six viewpoints at a common orthographic scale."""

import argparse
from pathlib import Path

import numpy as np
import pyvista as pv


def render(part, output, axis, offset, span):
    mesh = pv.read(part).triangulate().clean()
    center = np.array(mesh.center)
    normal = np.eye(3)[axis]
    if offset is None:
        offset = center[axis]
    if not mesh.bounds[2 * axis] < offset < mesh.bounds[2 * axis + 1]:
        raise ValueError("Cut must be inside the STL bounds in model coordinates")
    origin = center.copy()
    origin[axis] = offset
    cut = mesh.clip_closed_surface(normal=normal, origin=origin)
    cap = np.isclose(cut.cell_centers().points[:, axis], offset, atol=1e-5, rtol=0)
    if not cap.any():
        raise ValueError("Cut missed the part; choose another --at coordinate")

    up = (0, 0, 1)
    views = [
        ("A   Front oblique", (1, -1.5, 0.85), up),
        ("B   Rear / underside", (-1, 1.5, -0.85), up),
        (f"C   Cut   {'XYZ'[axis]} = {offset:g} mm", -normal + [0.3, -0.35, 0.25],
         (0, 1, 0) if axis == 2 else up),
        ("D   Front  (-Y)", (0, -1, 0), up),
        ("E   Right  (+X)", (1, 0, 0), up),
        ("F   Top  (+Z)", (0, 0, 1), (0, 1, 0)),
    ]
    if span is None:
        span = mesh.length * 1.14
    if not np.isfinite(span) or span <= 0:
        raise ValueError("View span must be positive and finite")
    plot = pv.Plotter(shape=(2, 3), window_size=(2160, 1440), off_screen=True,
                      border_color="#d2dae1", border_width=1)
    for i, (label, direction, vertical) in enumerate(views):
        plot.subplot(*divmod(i, 3))
        plot.set_background("#f7f9fc")
        body = cut if i == 2 else mesh
        surface = cut.extract_cells(~cap) if i == 2 else body
        plot.add_mesh(surface, color="#80b6cb", ambient=0.32, diffuse=0.72)
        if i == 2:
            plot.add_mesh(cut.extract_cells(cap), color="#ed872a", lighting=False)
        edges = body.extract_feature_edges(feature_angle=35, manifold_edges=False)
        if edges.n_cells:
            plot.add_mesh(edges, color="#253e51", line_width=1.5)
        plot.camera_position = [center + mesh.length * np.array(direction) * 3,
                                center, vertical]
        plot.enable_parallel_projection()
        plot.camera.parallel_scale = span / 2
        plot.reset_camera_clipping_range()
        plot.add_text(label, position=(24, 658), font_size=16, color="#17374e")
    plot.screenshot(output)
    plot.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--axis", choices=list("xyz"), default="x")
    parser.add_argument("--at", type=float, help="cut coordinate in mm; default: bounds center")
    parser.add_argument("--span", type=float, help="panel width in mm; reuse for comparisons")
    args = parser.parse_args()
    render(args.part, args.output, "xyz".index(args.axis), args.at, args.span)
