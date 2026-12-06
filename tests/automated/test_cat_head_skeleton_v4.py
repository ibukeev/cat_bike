"""Verify V4 eye geometry separately from the Fusion solver."""

from itertools import combinations
import sys
import unittest
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[2] / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton"
sys.path.insert(0, str(SCRIPTS))
import eye_opening as eye
import optimize_skeleton as shape
sys.path.pop(0)


class ConceptEyes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = eye.V3["flatten"](shape.solve())

    def test_optimal_scale_and_annotated_slant(self):
        # Solve every triple of active constraints in the front plane.
        t = np.array(eye.trace())
        for height in (190, 220, 330, 400):
            for w in (2, 3, 4):
                a, b = map(np.array, eye.loops(self.data, "+", height, w))
                coef = np.linalg.lstsq(np.column_stack((a[:,0], a[:,2], np.ones(4))),
                                       a[:,1], rcond=None)[0]
                axes = np.array([[1, coef[0], 0], [0, coef[1], 1]])
                normal = np.cross(a[1]-a[0], a[2]-a[0])
                dirs = np.cross(normal, np.roll(a, -1, axis=0)-a)
                dirs /= np.linalg.norm(dirs, axis=1)[:, None]
                rows = np.column_stack(((dirs @ axes.T @ t.T).min(axis=1), dirs @ axes.T))
                limits = w + (dirs * (a - [0,coef[2],0])).sum(axis=1)
                scales = []
                for indices in combinations(range(4), 3):
                    j = list(indices)
                    s = np.linalg.solve(rows[j], limits[j])
                    if np.all(rows @ s >= limits-1e-7):
                        scales.append(s[0])
                front = b[:, [0,2]]
                np.testing.assert_allclose(front-front[0], max(scales)*(t-t[0]), atol=1e-7)
                self.assertGreater(front[2, 1], front[3, 1])

    def test_flat_openings_inside_unchanged_rims(self):
        for h in (190, 220, 330, 400):
            right = np.array(eye.loops(self.data, "+", h))
            left = np.array(eye.loops(self.data, "-", h))
            np.testing.assert_array_equal(left, right * [-1,1,1])
            for sign in "+-":
                rim, aperture = eye.loops(self.data, sign, h)
                ids = self.data["polygons"]["eye"+sign]
                expected = np.array([self.data["points"][str(i)] for i in ids])*h/330
                np.testing.assert_allclose(rim, expected, atol=1e-8)
                self.assertLess(shape.flatness(rim+aperture), 1e-6)
                self.assertAlmostEqual(min(eye.margins(rim, aperture)), 3)
                p = {i: np.array(xyz) for i,xyz in enumerate(rim+aperture)}
                strips = [[i, (i+1)%4, (i+1)%4+4, i+4] for i in range(4)]
                tris = [t for strip in strips for t in shape.tessellate(p, strip)]
                shape.check_intersections(p, tris+[(4,5,6),(4,6,7)])
                self.assertAlmostEqual(sum(eye.area([p[i] for i in row]) for row in tris),
                                       eye.area(rim)-eye.area(aperture))

    def test_reject_impossible_border(self):
        for w in (-1, 100):
            with self.assertRaises(ValueError):
                eye.loops(self.data, "+", 330, w)
