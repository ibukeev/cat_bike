"""Check the Fusion sketch inputs against the independent corner and eye tables."""

import csv
import runpy
import unittest
from collections import defaultdict
from pathlib import Path


TEMPLATES = Path(__file__).resolve().parents[2] / "hardware/mechanical/fabrication/templates"
TABLES = TEMPLATES / "cat-head-wireframe-prototype/versions/v1-shape-approved-cardboard-prototype"
reference = runpy.run_path(str(TEMPLATES / "cat-head-parametric-skeleton/build_skeleton.py"))["reference"]


class SkeletonTests(unittest.TestCase):
    def test_corner_positions(self):
        nodes, _, _ = reference()
        with (TABLES / "data/gemini_3d_plus_symmetry_nodes.csv").open(newline="") as f:
            source = {r["physical_node_id"]: r for r in csv.DictReader(f)}
        for key, (x, y, z) in nodes.items():
            point = source[key]
            self.assertAlmostEqual(x * 220, float(point["x_mm"]))
            self.assertAlmostEqual(y * 220 - 66.884, float(point["y_mm_depth"]))
            self.assertAlmostEqual(z * 220 - 110, float(point["z_mm_up"]))

    def test_connected_boundaries_and_open_eyes(self):
        nodes, edges, guides = reference()
        self.assertFalse(set(edges) & set(guides))
        graph = defaultdict(set)
        for a, b in edges:
            graph[a].add(b)
            graph[b].add(a)
        seen = set()
        todo = {"P001"}
        while todo:
            key = todo.pop()
            seen.add(key)
            todo |= graph[key] - seen
        self.assertEqual(seen, nodes.keys())
        with (TABLES / "panel-candidates/eye_insert_panels.csv").open(newline="") as f:
            eyes = list(csv.DictReader(f))
        self.assertEqual(len(eyes), 2)
        for eye in eyes:
            rim = eye["node_ids"].split()
            self.assertEqual(len(rim), 4)
            for i, key in enumerate(rim):
                self.assertIn(rim[i-1], graph[key])
                self.assertNotIn(rim[i-2], graph[key])


if __name__ == "__main__":
    unittest.main()
