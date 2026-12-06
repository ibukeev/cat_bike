"""V5 geometry in mm. X across the face, Y toward the rear, Z up."""

import json
import math
from itertools import combinations
from pathlib import Path

BASE = [5, 31, 72, 60, 57, 35]
MOUTH = [3, 42, 4, 13]
RIM = 2
TOL = 0.0001


def layout():
    data = json.loads(Path(__file__).with_name("layout.json").read_text(encoding="utf-8"))
    assert data["height"] == 330 and data["polygons"]["mouth"] == MOUTH
    return data


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return tuple(a[i-2]*b[i-1] - a[i-1]*b[i-2] for i in range(3))


def unit(v):
    length = math.hypot(*v)
    return tuple(x/length for x in v)


def bed_normal(p):
    # Orient the normal toward the head.
    return unit(cross(sub(p[5], p[35]), sub(p[72], p[5])))


def contact(p):
    n = bed_normal(p)
    heights = {i: dot(sub(xyz, p[5]), n) for i, xyz in p.items()}
    residual = max(abs(heights[i]) for i in BASE)
    clearance = min(heights[i] for i in heights if i not in BASE)
    if residual > TOL or clearance <= TOL:
        raise ValueError(f"Invalid contact: base error {residual}, other clearance {clearance} mm")
    return residual, clearance


def pairs(loop):
    return {tuple(sorted((a, b))) for a, b in zip(loop, loop[1:]+loop[:1])}


def key(i):
    return f"P{int(i):03}"


def inputs(data):
    nodes = {key(i): [v/data["height"] for v in p] for i,p in data["points"].items()}
    edges = set()
    for loop in data["polygons"].values():
        for i, j in zip(loop, loop[1:] + loop[:1]):
            edges.add(tuple(sorted((key(i), key(j)))))
    assert (len(nodes), len(edges)) == (62, 134)
    return nodes, sorted(edges)


def plane_error(xyz):
    """Distance from each corner to the plane of the largest triangle."""
    def delta(a, b):
        return tuple(x-y for x,y in zip(a,b))
    def normal(a, b, c):
        u, v = delta(b,a), delta(c,a)
        return tuple(u[i-2]*v[i-1] - u[i-1]*v[i-2] for i in range(3))
    base = max(combinations(xyz, 3), key=lambda t: math.hypot(*normal(*t)))
    n = normal(*base)
    return max(abs(sum(x*y for x,y in zip(n, delta(p,base[0])))) for p in xyz) / math.hypot(*n)


def xyz_sum(*terms):
    return tuple(map(sum, zip(*terms)))


def times(c, v):
    return tuple(c*x for x in v)


def basis(loop):
    x = unit(sub(loop[1], loop[0]))
    normal = unit(cross(x, sub(loop[2], loop[0])))
    return x, cross(normal, x), normal


def inward(loop):
    n = basis(loop)[2]
    return [unit(cross(n, sub(b, a))) for a, b in zip(loop, loop[1:] + loop[:1])]


def margins(outer, inner):
    return [min(dot(v, sub(q, p)) for q in inner) for v, p in zip(inward(outer), outer)]


def area(loop):
    return math.hypot(*xyz_sum(*(cross(a, b) for a, b in zip(loop, loop[1:]+loop[:1]))))/2


def fit(outer, border, trace):
    """Solve the three active offsets in the plane (scale, X shift, Y shift).

    Bottom, outer and top boundaries limit this particular silhouette.
    Test the fourth boundary and the maximum scale independently in tests.
    """
    u, v, n = basis(outer)
    x0, y0, z0 = outer[0]
    raw = [(x, y0 - ((x-x0)*n[0] + (z-z0)*n[2])/n[1], z) for x, z in trace]
    center = times(0.25, xyz_sum(*raw))
    rel = [sub(q, center) for q in raw]
    rows, rhs = [], []
    for side, p in zip(inward(outer)[:3], outer):
        rows.append((min(dot(side, r) for r in rel), dot(side, u), dot(side, v)))
        rhs.append(border + dot(side, sub(p, center)))
    a, b, c = rows
    scale, dx, dy = times(1/dot(a, cross(b,c)), xyz_sum(
        times(rhs[0], cross(b,c)), times(rhs[1], cross(c,a)), times(rhs[2], cross(a,b))))
    if scale <= 0:
        raise ValueError("The requested border consumes the opening.")
    return [xyz_sum(center, times(scale,r), times(dx,u), times(dy,v)) for r in rel]


def loops(data, side, height=330, border=3):
    """Calculate both boundaries, retaining equal proportions on both sides."""
    if height <= 0 or border < 0 or side not in ("+", "-"):
        raise ValueError("Invalid eye parameters")
    ref = [data["points"][str(k)] for k in data["polygons"]["eye+"]]
    inside = fit(ref, border*330/height, data["eye_trace_xz"])
    def position(loop):
        return [times(height/330, (x if side == "+" else -x, y, z)) for x,y,z in loop]
    outer, inner = position(ref), position(inside)
    if abs(min(margins(outer, inner))-border) > TOL:
        raise ValueError("The shape cannot meet the minimum border.")
    return outer, inner


def opening(data, height=330, rim=RIM):
    if height <= 0 or rim <= 0:
        raise ValueError("Expected positive height and mouth border")
    outer = [times(height/330, data["points"][str(k)]) for k in MOUTH]
    n = inward(outer)
    inner = []
    for i, v in enumerate(outer):
        # Intersect adjacent inward offsets, including the concave lower lip.
        bisector = xyz_sum(n[i-1], n[i])
        dist = rim / (1 + dot(n[i-1], n[i]))
        inner.append(xyz_sum(v, times(dist, bisector)))
    if inner[0][2] <= inner[2][2] or inner[3][0] <= 0:
        raise ValueError("The border closes the mouth")
    return outer, inner
