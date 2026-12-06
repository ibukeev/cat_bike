"""Verify the contact plane independently of the Fusion sketch solver."""

import sys
import unittest
from pathlib import Path

import numpy as np


SCRIPTS = Path(__file__).resolve().parents[2] / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton"
sys.path.insert(0, str(SCRIPTS))
import build_skeleton_v3 as cad
import optimize_skeleton as shape
sys.path.pop(0)


class FlatBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = shape.solve()
        cls.after = cad.flatten(cls.before)

    def test_preserve_shape_and_optional_seam(self):
        self.assertEqual(self.before["polygons"], self.after["polygons"])
        changed = {i for i, p in self.before["points"].items()
                   if p != self.after["points"][i]}
        self.assertEqual(changed, {"31", "57"})
        self.assertEqual(shape.validate(self.after)["edges"], 133)
        for f in ("bottom", "bottom-rear"):
            self.assertIn((31, 57), shape.spans(self.after["polygons"][f]))

    def test_contact_across_sizes(self):
        for h in (190, 220, 330, 400):
            p = {int(k): np.array(v)*h/330 for k, v in self.after["points"].items()}
            # Check against an independent plane fit and its signed distances.
            base = np.array([p[i] for i in cad.BASE])
            center = base.mean(axis=0)
            normal = np.linalg.svd(base-center)[2][-1]
            normal *= np.sign(normal[2])
            self.assertLess(np.max(abs((base-center) @ normal)), cad.TOL)
            closest = min((v-center) @ normal for i, v in p.items() if i not in cad.BASE)
            self.assertGreater(closest, 24.5*h/330)
            self.assertAlmostEqual(cad.contact(p)[1], closest)

    def test_reject_bent_base_and_below_bed_corner(self):
        with self.assertRaises(ValueError):
            cad.contact({int(k): v for k, v in self.before["points"].items()})
        p = {int(k): v for k, v in self.after["points"].items()}
        p[4] = [0, p[5][1], -0.01]
        with self.assertRaises(ValueError):
            cad.contact(p)

    def test_split_margins(self):
        data = {**self.after, "polygons": {**self.after["polygons"], "combined": cad.BASE}}
        margins = shape.bed_margins(data, 330)
        self.assertAlmostEqual(margins["combined"]["margin_mm"] - 10, 9.24, places=2)
        for facet in self.after["polygons"]:
            self.assertGreater(margins[facet]["margin_mm"] - 10, 10)
