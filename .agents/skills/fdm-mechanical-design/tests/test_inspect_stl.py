"""Geometry-based regression tests for inspect_mesh."""

import importlib.util
import math
from pathlib import Path
import unittest

import numpy as np
import trimesh


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "inspect_stl.py"
SPEC = importlib.util.spec_from_file_location("inspect_stl", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
inspect_mesh = MODULE.inspect_mesh


def stepped_mesh():
    # Extrude an L-shaped XZ profile along Y, leaving a raised underside.
    profile = [(0, 0), (10, 0), (10, 5), (20, 5), (20, 10), (0, 10)]
    vertices = [(x, y, z) for y in (0, 10) for x, z in profile]
    cap = [(0, 1, 2), (0, 2, 5), (2, 3, 4), (2, 4, 5)]
    faces = list(cap) + [tuple(i + 6 for i in reversed(t)) for t in cap]
    for i in range(6):
        j = (i + 1) % 6
        faces.extend([(i, i + 6, j + 6), (i, j + 6, j)])
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
    mesh.fix_normals()
    return mesh


class InspectMeshTests(unittest.TestCase):
    def test_box_volume_sections_and_normalized_load(self):
        mesh = trimesh.creation.box(extents=[10, 20, 30])
        result = inspect_mesh(mesh, 1.0, [0, 3, -4])
        self.assertAlmostEqual(result["volume_mm3"], 6000)
        self.assertAlmostEqual(result["bed_contact_mm2"], 200)
        self.assertAlmostEqual(result["sharp_inside_edge_length_mm"], 0)
        self.assertAlmostEqual(result["min_layer_area_mm2"], 200)
        self.assertAlmostEqual(result["load_z_fraction"], 0.8)
        self.assertAlmostEqual(result["unsupported_area_mm2"], 0)

    def test_annulus_sections_subtract_vertical_through_hole(self):
        sections = 64
        mesh = trimesh.creation.annulus(r_min=3, r_max=5, height=10,
                                        sections=sections)
        area = sections * math.sin(2 * math.pi / sections) * (25 - 9) / 2
        result = inspect_mesh(mesh, 0.5, None)
        self.assertAlmostEqual(result["min_layer_area_mm2"], area, places=5)
        self.assertAlmostEqual(result["volume_mm3"], area * 10, places=5)
        self.assertIsNone(result["load_z_fraction"])
        self.assertAlmostEqual(result["unsupported_area_mm2"], 0)

    def test_horizontal_load_has_zero_z_fraction(self):
        result = inspect_mesh(trimesh.creation.box(), 0.1, [3, 4, 0])
        self.assertAlmostEqual(result["load_z_fraction"], 0)

    def test_zero_load_direction_is_rejected(self):
        with self.assertRaises(ValueError):
            inspect_mesh(trimesh.creation.box(), 0.1, [0, 0, 0])

    def test_non_watertight_mesh_is_rejected(self):
        mesh = trimesh.creation.box()
        mesh.update_faces(np.arange(len(mesh.faces) - 1))
        self.assertFalse(mesh.is_watertight)
        with self.assertRaises(ValueError):
            inspect_mesh(mesh, 0.1, None)

    def test_step_counts_raised_underside_but_excludes_bottom(self):
        mesh = stepped_mesh()
        self.assertTrue(mesh.is_watertight)
        result = inspect_mesh(mesh, 1.0, None)
        self.assertAlmostEqual(result["volume_mm3"], 1500)
        self.assertAlmostEqual(result["min_layer_area_mm2"], 100)
        self.assertAlmostEqual(result["unsupported_area_mm2"], 100)
        self.assertAlmostEqual(result["sharp_inside_edge_length_mm"], 10)

    def test_disconnected_solids_are_rejected(self):
        box = trimesh.creation.box()
        with self.assertRaises(ValueError):
            inspect_mesh(box + box.copy().apply_translation([2, 0, 0]), 0.2, None)

    def test_partial_last_layer(self):
        mesh = stepped_mesh().apply_transform(trimesh.transformations.rotation_matrix(
            math.pi, [1, 0, 0]))
        result = inspect_mesh(mesh, 8, None)
        self.assertAlmostEqual(result["min_layer_area_mm2"], 100)
        self.assertAlmostEqual(result["min_layer_z_from_bed_mm"], 9)


if __name__ == "__main__":
    unittest.main()
