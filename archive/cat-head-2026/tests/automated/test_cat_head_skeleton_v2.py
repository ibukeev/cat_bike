"""Regression checks on the V2 line drawing including deliberately bad inputs."""

import copy
import sys
import unittest
from pathlib import Path

import numpy as np


SCRIPTS = Path(__file__).resolve().parents[2] / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton"
sys.path.insert(0, str(SCRIPTS))
import build_skeleton_v2 as cad
import optimize_skeleton as shape
sys.path.pop(0)


class OptimizedHead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = shape.solve()

    def test_shape(self):
        stats = shape.validate(self.data)
        self.assertEqual((stats["edges"], stats["facets"], stats["apertures"]), (133, 68, 5))
        self.assertLess(stats["max_motion_mm"], 12)
        self.assertLess(stats["max_front_motion_mm"], 4)
        self.assertGreater(stats["min_angle_deg"], 11)
        nodes, edges = cad.inputs(self.data)
        self.assertEqual(len(edges), len(set(edges)))
        for size in (190, 220, 330, 400):
            for loop in self.data["polygons"].values():
                coords = [[size*t for t in nodes[cad.key(i)]] for i in loop]
                self.assertLess(cad.plane_error(coords), cad.TOL)

    def test_nominal_flat_footprints(self):
        # Reserve 10 mm all around for a hypothetical brim plus 10 mm clear.
        for size, expected in [(330, set()), (400, {"bottom", "jaw+", "jaw-"})]:
            checks = shape.bed_margins(self.data, size)
            self.assertEqual({k for k, v in checks.items() if v["margin_mm"] < 20}, expected)

    def test_asymmetry_and_twisted_eye_fail(self):
        bad = copy.deepcopy(self.data)
        bad["points"]["17"][1] += 0.01
        with self.assertRaises(AssertionError):
            shape.validate(bad)
        bad["points"]["46"][1] += 0.01
        with self.assertRaises(AssertionError):
            shape.validate(bad)

    def test_crossing_and_coplanar_overlap_fail(self):
        p = np.array([(0.,0,0), (3,0,0), (0,3,0), (1,1,1), (1,1,-1), (-1,1,1)])
        triangles = [(0,1,2), (3,4,5)]
        with self.assertRaises(ValueError):
            shape.check_intersections(p, triangles)
        p[3:] = [(1,1,0), (2,0.1,0), (1,0.1,0)]
        with self.assertRaises(ValueError):
            shape.check_intersections(p, triangles)


if __name__ == "__main__":
    unittest.main()
