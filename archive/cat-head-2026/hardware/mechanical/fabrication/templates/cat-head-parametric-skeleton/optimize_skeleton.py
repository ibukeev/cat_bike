"""Fit a symmetric set of flat polygons to V1 in review coordinates (mm)."""

import json
import math
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np

import build_skeleton as v1


HEIGHT = 330
REFLECTION = np.array([-1, 1, 1])
OUTPUT = v1.HERE / "out" / "layout-v2.json"
OPEN = {"eye+", "eye-", "ear+", "ear-", "rear-opening"}
TOL = 1e-4

# Positive-X boundary loops in V1 corner IDs. The second half uses paired IDs.
# Eye and ear loops denote open apertures. They count as faces only in checks.
SIDE = {
    "nose-side": [2, 11, 3],
    "bridge": [1, 2, 11, 15],
    "muzzle": [3, 11, 12, 13],
    "chin": [3, 4, 5, 13],
    "jaw": [5, 13, 30, 20, 21, 31],
    "cheek-front": [12, 13, 30, 14],
    "cheek": [14, 17, 20, 30],
    "brow": [1, 9, 16, 19],
    "forehead": [1, 9, 23, 22],
    "inner-eye": [1, 15, 19],
    "eye": [15, 17, 16, 19],
    "whisker": [11, 12, 14, 15],
    "lower-eye": [14, 15, 17],
    "outer-eye": [16, 17, 20],
    "temple": [16, 20, 26],
    "temple-rear": [20, 21, 26],
    "top-front": [9, 10, 23],
    "top-side": [9, 10, 27],
    "crown": [10, 24, 28, 27],
    "ear-base": [9, 16, 8, 27],
    "under-ear": [16, 26, 8],
    "ear": [7, 8, 26, 25],
    "inner-ear": [7, 8, 27],
    "ear-ridge": [7, 27, 28],
    "ear-back": [7, 28, 69],
    "ear-outer-upper": [7, 25, 69],
    "ear-outer-lower": [25, 26, 69],
    "ear-seat": [26, 67, 28, 69],
    "rear-crown": [24, 28, 67, 68],
    "rear-side": [21, 26, 67, 71],
    "rear-lower": [21, 31, 72, 70, 71],
    "rear-upper": [67, 68, 70, 71],
}
CENTER = {
    "nose": [2, 3, 34],
    "nose-top": [33, 1, 2, 34],
    "brow-center": [1, 22, 33],
    "chin-tip": [4, 5, 35],
    "bottom": [5, 31, 57, 35],
    "bottom-rear": [31, 72, 60, 57],
    "rear-base": [72, 70, 63, 60],
    "rear-top": [24, 65, 68],
    "rear-opening": [65, 68, 70, 63],
}
# The ear-base triangle has an intermediate junction on one edge.
STRAIGHT = [(27, 8, 16)]


def baseline():
    nodes, edges, _ = v1.reference()
    points = {int(k[1:]): HEIGHT * np.array(v) for k, v in nodes.items()}
    paired = {}
    for i, xyz in points.items():
        k = min(points, key=lambda j: math.dist(xyz * REFLECTION, points[j]))
        if (k != i and not np.array_equal(xyz * REFLECTION, points[k])) or (
            k == i and abs(xyz[0]) > 1.4
        ):
            raise ValueError(f"Unrecognized source node P{i:03d}")
        paired[i] = k
    assert all(paired[paired[i]] == i for i in paired)
    return points, paired, {tuple(int(k[1:]) for k in edge) for edge in edges}


def loops(paired):
    return {
        **CENTER,
        **{name + "+": ids for name, ids in SIDE.items()},
        **{name + "-": [paired[i] for i in ids] for name, ids in SIDE.items()},
    }


def fit(original, paired):
    """Project the V1 positions onto successive linearizations of flatness.

    Each step minimizes weighted motion from V1, including the motion of
    both members of every pair. No constraint involves a mesh normal.
    """
    ids = sorted(set(i for face in SIDE.values() for i in face))
    seed = np.zeros((max(ids) + 1, 3))
    freedom = np.zeros_like(seed)
    for i in ids:
        seed[i] = (original[i] + original[paired[i]] * REFLECTION) / 2
        # Prefer to adjust depth. Keep the drawn face close to the reference.
        freedom[i] = np.array([0.75, 1, 0.75]) / (1 if paired[i] == i else math.sqrt(2))
        if paired[i] == i:
            freedom[i, 0] = 0
    for i in (3, 5, 7, 68, 70):
        freedom[i] = 0
    freedom[25, [0, 2]] = 0  # preserve the ear's outer corner in front view
    freedom[2, 1] = 0   # muzzle stays behind the nose
    axes = np.nonzero(freedom)
    # Use the largest base triangle for the most stable signed height.
    ids4 = []
    for name, poly in SIDE.items():
        if len(poly) < 4 or name == "ear-base":
            continue
        def area(tri):
            a, b, c = seed[list(tri)]
            return np.linalg.norm(np.cross(b-a, c-a))
        tri = max(combinations(poly, 3), key=area)
        ids4.extend([*tri, i] for i in poly if i not in tri)

    def residual(batch):
        a, b, c, d = batch[:, ids4, :].transpose(2, 0, 1, 3)
        normal = np.cross(b-a, c-a)
        distances = np.sum((d-a)*normal, axis=-1) / np.linalg.norm(normal, axis=-1)
        terms = [distances]
        for i, middle, j in STRAIGHT:
            vec = batch[:, j] - batch[:, i]
            along = int(np.argmax(abs(seed[j]-seed[i])))
            delta = batch[:, middle] - batch[:, i]
            scaled = vec * (delta[:, along] / vec[:, along])[:, None]
            terms.append(np.delete(delta-scaled, along, axis=1))
        return np.column_stack(terms)

    eps = 0.0001
    motion = np.zeros(len(axes[0]))
    steps = np.zeros((motion.size, *seed.shape))
    steps[np.arange(motion.size), axes[0], axes[1]] = eps * freedom[axes]
    for _ in range(160):
        points = seed.copy()
        points[axes] += motion * freedom[axes]
        err = residual(points[None])[0]
        jac = ((residual(points+steps) - residual(points-steps)) / (2*eps)).T
        new = np.linalg.lstsq(jac, jac @ motion - err, rcond=1e-10)[0]
        if np.max(abs(new-motion)) < 1e-7 and np.max(abs(err)) < 1e-9:
            break
        motion = (new + motion) / 2
    else:
        raise ValueError("Flatness solver failed to converge")
    result = {i: points[i].round(9) for i in ids}
    result.update({paired[i]: points[i].round(9)*REFLECTION for i in ids if paired[i] != i})
    return result


def solve():
    original, paired, _ = baseline()
    points = fit(original, paired)
    polygons = loops(paired)
    return {
        "height": HEIGHT,
        "points": {str(k): list(points[k]) for k in sorted(points)},
        "polygons": polygons,
        "paired": {str(k): paired[k] for k in sorted(points)},
    }


def spans(poly):
    return [tuple(sorted((a, b))) for a, b in zip(poly, poly[1:] + poly[:1])]


def flatness(points):
    xyz = np.array(points)
    offsets = xyz - xyz.mean(axis=0)
    normal = np.linalg.svd(offsets, full_matrices=False)[2][-1]
    return float(np.max(abs(offsets @ normal)))


def tessellate(p, loop):
    """Choose a valid fan, including for a concave or subdivided polygon."""
    xyz = np.array([p[i] for i in loop])
    n = np.cross(xyz, np.roll(xyz, -1, axis=0)).sum(axis=0)
    n /= np.linalg.norm(n)
    best, tris = 0, []
    for i in range(len(loop)):
        ids = loop[i:] + loop[:i]
        fan = [(ids[0], b, c) for b, c in zip(ids[1:], ids[2:])]
        quality = min(np.cross(p[b]-p[a], p[c]-p[a]) @ n for a,b,c in fan)
        if quality > best:
            best, tris = quality, fan
    if best < 1e-4:  # doubled triangle area, mm^2
        raise ValueError(f"No overlap-free nondegenerate fan for {loop}")
    return tris


def check_intersections(p, triangles):
    """Clip every nearby edge against every triangle, including coplanar pairs.

    Only a shared vertex or an entire shared edge may touch. Test aperture
    caps as well, to keep the interiors of the openings clear.
    """
    edges = sorted({e for tri in triangles for e in spans(tri)})
    segments = np.array([[p[i], p[j]] for i, j in edges])
    lower, upper = segments.min(axis=1), segments.max(axis=1)
    for tri in triangles:
        vertices = np.array([p[i] for i in tri])
        u, v = vertices[1:] - vertices[0]
        n = np.cross(u, v)
        n /= np.linalg.norm(n)
        sides = np.roll(vertices, -1, axis=0) - vertices
        inward = np.cross(n, sides) / np.linalg.norm(sides, axis=1)[:, None]
        nearby = (upper >= vertices.min(axis=0)-TOL) & (lower <= vertices.max(axis=0)+TOL)
        for k in np.flatnonzero(nearby.all(axis=1)):
            edge = edges[k]
            shared = set(edge) & set(tri)
            if len(shared) == 2:
                continue
            a, b = segments[k]
            d, h = (segments[k] - vertices[0]) @ n
            d, h = (0 if abs(x) < TOL else x for x in (d, h))
            if d*h > 0:
                continue
            lo, hi = (d/(d-h), d/(d-h)) if d != h else (0.0, 1.0)
            for start, normal in zip(vertices, inward):
                x, y = (segments[k] - start) @ normal
                x, y = (0 if abs(t) < TOL else t for t in (x, y))
                if x < 0 and y < 0:
                    hi = -1
                    break
                if x < 0:
                    lo = max(lo, x/(x-y))
                elif y < 0:
                    hi = min(hi, x/(x-y))
            if lo > hi + 1e-10:
                continue
            if shared:
                joint = p[next(iter(shared))]
                if max(math.dist(a+t*(b-a), joint) for t in (lo, hi)) < TOL:
                    continue
            raise ValueError(f"Edge {edge} crosses or touches triangle {tri}")


def bed_margins(data, height):
    """Center each flat outline on the recorded bed. Sample rotations every 0.1°."""
    radians = np.deg2rad(np.arange(1800)/10)
    c, s = np.cos(radians), np.sin(radians)
    margins = {}
    for name, loop in data["polygons"].items():
        xyz = np.array([data["points"][str(i)] for i in loop]) * height / data["height"]
        xyz -= xyz[0].copy()
        u = xyz[1] / np.linalg.norm(xyz[1])
        n = np.cross(xyz, np.roll(xyz, -1, axis=0)).sum(axis=0)
        v = np.cross(n / np.linalg.norm(n), u)
        x, y = (xyz @ u)[:, None], (xyz @ v)[:, None]
        w = np.ptp(x*c - y*s, axis=0)
        d = np.ptp(y*c + x*s, axis=0)
        free = np.minimum(250-w, 210-d) / 2
        k = int(np.argmax(free))
        margins[name] = dict(margin_mm=float(free[k]), angle_deg=k/10,
                             width_mm=float(w[k]), depth_mm=float(d[k]))
    return margins


def validate(data):
    orig, paired, old = baseline()
    p = {int(k): np.array(v) for k, v in data["points"].items()}
    faces = data["polygons"]
    assert data["height"] == HEIGHT and faces == loops(paired)
    assert data["paired"] == {str(i): paired[i] for i in p}
    assert orig.keys() - p.keys() == {29, 32, 55, 58, 59}
    assert all(np.array_equal(p[i] * REFLECTION, p[paired[i]]) for i in p)
    assert all(math.dist(p[i], orig[i]) < TOL for i in (5, 7, 35, 37, 63, 65, 68, 70))
    assert max(abs(np.ptp(list(p.values()), axis=0) - np.ptp(list(orig.values()), axis=0))) < TOL
    for a, mid, b in STRAIGHT:
        u = p[b] - p[a]
        t = (p[mid]-p[a]) @ u / (u @ u)
        assert 0 < t < 1 and math.dist(p[mid], p[a] + t*u) < TOL
    counts = Counter(e for poly in faces.values() for e in spans(poly))
    edges = set(counts)
    assert all(c == 2 for c in counts.values())
    assert len(p)-len(edges)+len(faces) == 2
    assert edges == {tuple(sorted([paired[i], paired[j]])) for i, j in edges}
    assert edges == {e for name, poly in faces.items() if name not in OPEN for e in spans(poly)}
    graph = defaultdict(set)
    for i, j in edges:
        graph[i].add(j)
        graph[j].add(i)
    todo, seen = {1}, set()
    while todo:
        k = todo.pop()
        seen.add(k)
        todo.update(graph[k] - seen)
    assert seen == p.keys()
    residual = max(flatness([p[i] for i in poly]) for poly in faces.values())
    assert residual < TOL, residual
    tris = [t for poly in faces.values() for t in tessellate(p, poly)]
    assert all(c == 2 for c in Counter(e for t in tris for e in spans(t)).values())
    check_intersections(p, tris)
    def angle(a,b,c):
        u, v = p[a]-p[b], p[c]-p[b]
        return math.degrees(math.atan2(np.linalg.norm(np.cross(u, v)), u @ v))
    angles = [angle(a,k,b) for k in p for a,b in combinations(graph[k], 2)]
    lengths = [math.dist(p[i], p[j]) for i,j in edges]
    return {
        "corners": len(p), "edges": len(edges), "facets": len(faces)-len(OPEN),
        "apertures": len(OPEN), "removed_edges": len(old-edges), "added_edges": len(edges-old),
        "plane_residual_mm": residual, "min_angle_deg": min(angles),
        "length_range_mm": [min(lengths), max(lengths)],
        "max_motion_mm": max(math.dist(p[i], orig[i]) for i in p),
        "max_front_motion_mm": max(math.dist(p[i][::2], orig[i][::2]) for i in p),
    }


if __name__ == "__main__":
    layout = solve()
    print(json.dumps(validate(layout), indent=2))
    for height in (330, 400):
        checks = bed_margins(layout, height)
        print(height, "mm, tightest outlines",
              sorted(checks.items(), key=lambda row: row[1]["margin_mm"])[:3])
    OUTPUT.parent.mkdir(exist_ok=True)
    if OUTPUT.exists():
        if json.loads(OUTPUT.read_text()) != layout:
            raise FileExistsError(OUTPUT)
    else:
        with OUTPUT.open("x") as stream:
            json.dump(layout, stream, indent=2)
