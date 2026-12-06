"""Protect the single open mouth, paired eyes and flat V3 base."""

from collections import Counter
from pathlib import Path
import sys
import unittest

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[2] / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton"
sys.path.insert(0, str(SCRIPTS))
import build_skeleton_v5 as mouth
import eye_opening as eye
import optimize_skeleton as shape
sys.path.pop(0)


class ContinuousMouth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = eye.V3["flatten"](shape.solve())
        cls.data = mouth.layout(cls.source)

    def test_minimal_symmetric_edit(self):
        old = self.source["points"]
        p = self.data["points"]
        self.assertEqual(p.keys(), old.keys())
        for k, v in p.items():
            np.testing.assert_array_equal(np.array(v)*[-1,1,1], p[str(self.data["paired"][k])])
            if k == "4":
                np.testing.assert_allclose(np.subtract(v, old[k]), [0,-7.201614,0], atol=1e-6)
            else:
                self.assertEqual(v, old[k])
        def edges(data):
            return {e for loop in data["polygons"].values() for e in shape.spans(loop)}
        self.assertEqual(edges(self.source)-edges(self.data), {(3,4)})
        self.assertEqual(edges(self.data)-edges(self.source), {(4,13), (4,42)})
        self.assertEqual(self.data["polygons"]["mouth"], [3,42,4,13])
        for side in "+-":
            self.assertEqual(eye.loops(self.data, side), eye.loops(self.source, side))

    def test_whole_head_with_caps(self):
        p = {int(k): np.array(v) for k, v in self.data["points"].items()}
        loops = list(self.data["polygons"].values())
        self.assertLess(eye.V3["contact"](p)[0], mouth.TOL)
        self.assertLess(max(shape.flatness([p[i] for i in loop]) for loop in loops), mouth.TOL)
        edges = Counter(e for loop in loops for e in shape.spans(loop))
        self.assertEqual(set(edges.values()), {2})
        self.assertEqual(len(p)-len(edges)+len(loops), 2)
        reached = {3}
        while True:
            neighbors = {v for e in edges if reached.intersection(e) for v in e}
            if neighbors <= reached:
                break
            reached.update(neighbors)
        self.assertEqual(reached, p.keys())
        shape.check_intersections(p, [t for loop in loops for t in shape.tessellate(p, loop)])

    def test_flat_continuous_light_window_and_border(self):
        for h in (190, 220, 330, 400):
            for w in (1.5, 2, 3):
                a, b = mouth.opening(self.data, h, w)
                self.assertLess(shape.flatness(a+b), mouth.TOL)
                self.assertGreater(b[0][2], b[2][2])
                self.assertGreater(b[2][2], b[1][2])
                np.testing.assert_allclose(np.array(b)*[-1,1,1], [b[j] for j in (0,3,2,1)])
                for i, normal in enumerate(eye.inward(a)):
                    for j in (i, (i+1)%4):
                        self.assertAlmostEqual(np.dot(normal, np.subtract(b[j], a[i])), w)
                p = {i: np.array(q) for i, q in enumerate(a+b)}
                strips = [[i,(i+1)%4,(i+1)%4+4,i+4] for i in range(4)]
                tris = [t for loop in strips for t in shape.tessellate(p, loop)]
                shape.check_intersections(p, tris+[(4,5,6),(4,6,7)])
                self.assertAlmostEqual(sum(eye.area([p[i] for i in t]) for t in tris),
                                       eye.area(a)-eye.area(b))

    def test_invalid_dimensions(self):
        for h, w in ((0,2), (330,0), (330,100)):
            with self.assertRaises(ValueError):
                mouth.opening(self.data, h, w)
