"""Fit the annotated front-view eye inside each V3 socket. Units are mm."""

import json
import math
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
V3 = runpy.run_path(str(HERE / "build_skeleton_v3.py"))
sub, dot, cross, unit = (V3[k] for k in ("subtract", "dot", "cross", "unit"))
ROLES = HERE.parents[1] / "3d-print/cat-head-full-size-v1/config/gate1-panel-roles.json"


def xyz_sum(*terms):
    return tuple(map(sum, zip(*terms)))


def times(c, v):
    return tuple(c*x for x in v)


def trace():
    """Low inner, low outer, high outer, high inner. X and Z at 330 mm."""
    right, left = json.loads(ROLES.read_text(encoding="utf-8"))["eye_aperture_front_svg"]
    # Gate 4 SVG frame (40,80,390,320), margin 18; horizontal center 235,
    # baseline 382, usable height 284. Average after reflecting the left.
    result = []
    for a, b in zip((2, 1, 0, 3), (0, 3, 2, 1)):
        x = (right[a][0] - left[b][0])/2
        z = 382 - (right[a][1] + left[b][1])/2
        result.append((330*x/284, 330*z/284))
    return result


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


def fit(outer, border):
    """Solve the three active offsets in the plane (scale, X shift, Y shift).

    Bottom, outer and top boundaries limit this particular silhouette.
    Test the fourth boundary and the maximum scale independently in tests.
    """
    u, v, n = basis(outer)
    x0, y0, z0 = outer[0]
    raw = [(x, y0 - ((x-x0)*n[0] + (z-z0)*n[2])/n[1], z) for x, z in trace()]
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
    inside = fit(ref, border*330/height)
    def position(loop):
        return [times(height/330, (x if side == "+" else -x, y, z)) for x,y,z in loop]
    outer, inner = position(ref), position(inside)
    if abs(min(margins(outer, inner))-border) > V3["TOL"]:
        raise ValueError("The shape cannot meet the minimum border.")
    return outer, inner
