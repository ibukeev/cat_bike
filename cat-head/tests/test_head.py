"""Small checks for the V5 geometry. No CAD runtime or archived inputs."""

from collections import Counter
import math
from pathlib import Path
import runpy
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "source"
model = runpy.run_path(str(SOURCE / "build.py"))["model"]


class HeadTest(unittest.TestCase):
    def setUp(self):
        self.data = model.layout()

    def test_boundaries_and_contact(self):
        points = {int(i): xyz for i, xyz in self.data["points"].items()}
        regions = self.data["polygons"]
        edges = Counter(e for loop in regions.values() for e in model.pairs(loop))
        self.assertEqual((len(points), len(edges), len(regions)), (62, 134, 74))
        self.assertEqual(set(edges.values()), {2})  # includes virtual opening boundaries
        self.assertNotIn((3, 4), edges)
        self.assertIn((31, 57), edges)
        self.assertLess(model.contact(points)[0], model.TOL)
        for i, (x, y, z) in points.items():
            self.assertEqual([-x, y, z], points[self.data["paired"][str(i)]])
        for loop in regions.values():
            self.assertLess(model.plane_error([points[i] for i in loop]), model.TOL)

    def test_reviewed_openings(self):
        eye = model.loops(self.data, "+")[1]
        mouth = model.opening(self.data)[1]
        self.assertAlmostEqual(model.area(eye), 1385.71, places=2)
        self.assertAlmostEqual(model.area(mouth), 774.64, places=2)

    def test_resize_and_borders(self):
        for h in (190, 220, 330, 400):
            for w in (2, 3, 4):
                outer, eye = model.loops(self.data, "+", h, w)
                other = model.loops(self.data, "-", h, w)[1]
                self.assertEqual(other, [(-x, y, z) for x, y, z in eye])
                self.assertAlmostEqual(min(model.margins(outer, eye)), w)
                self.assertLess(model.plane_error(outer + eye), model.TOL)
            for w in (1.5, 2, 3):
                outer, mouth = model.opening(self.data, h, w)
                self.assertGreater(mouth[0][2], mouth[2][2])
                self.assertGreater(mouth[2][2], mouth[1][2])
                self.assertLess(model.plane_error(outer + mouth), model.TOL)
                for i, n in enumerate(model.inward(outer)):
                    for j in (i, (i + 1) % 4):
                        self.assertAlmostEqual(model.dot(n, model.sub(mouth[j], outer[i])), w)
                x, y, z = mouth[3]
                self.assertLess(math.dist(mouth[1], (-x, y, z)), model.TOL)

    def test_reject_closed_apertures(self):
        with self.assertRaises(ValueError):
            model.loops(self.data, "+", 330, 100)
        with self.assertRaises(ValueError):
            model.opening(self.data, 330, 100)
