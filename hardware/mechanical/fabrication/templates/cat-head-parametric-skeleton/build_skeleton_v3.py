"""Keep the V2 line layout and bring its two base facets into one plane."""

import copy
import json
import math
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = runpy.run_path(str(HERE / "build_skeleton_v2.py"))
TOL = V2["TOL"]
OUTPUT = HERE / "out" / "cat-head-skeleton-v3.f3d"
TITLE = "Cat Head - V3 Flat Base"
BASE = [5, 31, 72, 60, 57, 35]
FOOTPRINT = "Base footprint - optional split"
GROUP = V2["V1"]["GROUP"]


def subtract(a, b):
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
    return unit(cross(subtract(p[5], p[35]), subtract(p[72], p[5])))


def contact(p):
    n = bed_normal(p)
    heights = {i: dot(subtract(xyz, p[5]), n) for i, xyz in p.items()}
    residual = max(abs(heights[i]) for i in BASE)
    clearance = min(heights[i] for i in heights if i not in BASE)
    if residual > TOL or clearance <= TOL:
        raise ValueError(f"Invalid contact: base error {residual}, other clearance {clearance} mm")
    return residual, clearance


def flatten(source):
    """Slide a seam endpoint along its two adjacent planes, preserving both."""
    assert source["height"] == 330
    p = {int(i): xyz for i, xyz in source["points"].items()}
    def normal(name):
        ids = source["polygons"][name]
        vectors = [cross(p[i], p[j]) for i, j in zip(ids, ids[1:]+ids[:1])]
        return unit(tuple(map(sum, zip(*vectors))))

    n = bed_normal(p)
    direction = unit(cross(normal("jaw+"), normal("rear-lower+")))
    step = dot(subtract(p[5], p[31]), n) / dot(direction, n)
    delta = [step*x for x in direction]
    assert math.dist(delta, [-1.212, -0.534, -1.701]) < 0.001
    assert p[57] == [-p[31][0], *p[31][1:]]
    p[31] = [x+d for x, d in zip(p[31], delta)]
    p[57] = [-p[31][0], *p[31][1:]]
    contact(p)
    result = copy.deepcopy(source)
    for i in (31, 57):
        result["points"][str(i)] = p[i]
    return result


def corners(sketch):
    result = {}
    for p in sketch.sketchPoints:
        tag = p.attributes.itemByName(GROUP, "node")
        if tag:
            result[int(tag.value[1:])] = p
    return result


def add_footprint(root):
    """Linked planar outline. A construction line can divide it into two profiles."""
    import adsk.fusion as fusion

    edges = root.sketches.itemByName(V2["V1"]["BOUNDARIES"])
    p = corners(edges)
    cp = root.constructionPlanes.createInput()
    if not cp.setByThreePoints(p[35], p[5], p[72]):
        raise ValueError("Could not define the base contact plane")
    plane = root.constructionPlanes.add(cp)
    plane.name = "Base contact plane"
    plane.isLightBulbOn = False
    sketch = root.sketches.add(plane)
    sketch.name = FOOTPRINT
    sketch.arePointsShown = sketch.areConstraintsShown = sketch.areDimensionsShown = False
    linked = {}
    for i in BASE:
        entities = sketch.project2([p[i]], True)
        assert len(entities) == 1
        linked[i] = fusion.SketchPoint.cast(entities[0])
        linked[i].attributes.add(GROUP, "node", V2["key"](i))
    lines = sketch.sketchCurves.sketchLines
    for a, b in zip(BASE, BASE[1:]+BASE[:1]):
        lines.addByTwoPoints(linked[a], linked[b])
    seam = lines.addByTwoPoints(linked[31], linked[57])
    seam.isConstruction = True
    seam.attributes.add(GROUP, "role", "optional split")
    sketch.isLightBulbOn = False
    edges.isLightBulbOn = True


def measure(design, data, split=False):
    V2["measure"](design, data)
    root = design.rootComponent
    edges = root.sketches.itemByName(V2["V1"]["BOUNDARIES"])
    outline = root.sketches.itemByName(FOOTPRINT)
    assert all(t.healthState == 0 for t in design.timeline)
    assert outline.isFullyConstrained and outline.profiles.count == (2 if split else 1)
    def xyz(pt):
        return [10*x for x in pt.worldGeometry.asArray()]
    p = {i: xyz(pt) for i, pt in corners(edges).items()}
    residual, clearance = contact(p)
    nodes = corners(outline)
    assert set(nodes) == set(BASE)
    assert all(math.dist(p[i], xyz(pt)) < TOL for i, pt in nodes.items())
    pairs = {(a, b) for a, b in zip(BASE, BASE[1:]+BASE[:1])} | {(31, 57)}
    for line in outline.sketchCurves.sketchLines:
        a, b = (int(pt.attributes.itemByName(GROUP, "node").value[1:])
                for pt in (line.startSketchPoint, line.endSketchPoint))
        assert line.isConstruction == (not split and {a, b} == {31, 57})
        pairs.remove((a, b) if (a, b) in pairs else (b, a))
    assert not pairs and outline.sketchCurves.count == 7
    print(f"Base error {residual:.3g} mm, nearest other corner {clearance:.3f} mm, "
          f"profiles {outline.profiles.count}")


def verify(design, data):
    h = design.userParameters.itemByName("headHeight")
    for size in (190, 220, 400, 330):
        h.expression = f"{size} mm"
        assert design.computeAll()
        measure(design, data)
    outline = design.rootComponent.sketches.itemByName(FOOTPRINT)
    seam, = (line for line in outline.sketchCurves.sketchLines if line.isConstruction)
    seam.isConstruction = False
    assert design.computeAll()
    measure(design, data, split=True)
    seam.isConstruction = True
    assert design.computeAll()
    measure(design, data)


def review_views(app, design, data):
    """Store touchpad-friendly views of the six-corner contact plane."""
    import adsk.core as core

    V2["V1"]["front_view"](app, 33)
    vp = app.activeViewport
    p = {int(k): v for k, v in data["points"].items()}
    up = bed_normal(p)
    across = (1., 0., 0.)
    rear = cross(up, across)
    bounds = [[dot(axis, v) for v in p.values()] for axis in (across, rear, up)]
    mid = [(max(b)+min(b))/20 for b in bounds]  # midpoint in cm
    center = [mid[0]*x + mid[1]*y + mid[2]*z for x, y, z in zip(across, rear, up)]
    poses = [("Base from below", [-x for x in up], [-x for x in rear]),
             ("Bed level", across, up)]
    for name, direction, vertical in poses:
        camera = vp.camera
        camera.isFitView = False
        camera.isSmoothTransition = False
        camera.target = core.Point3D.create(*center)
        camera.eye = core.Point3D.create(*(c+90*x for c, x in zip(center, direction)))
        camera.upVector = core.Vector3D.create(*vertical)
        camera.setExtents(36, 36)
        vp.camera = camera
        design.namedViews.add(vp.camera, name)
        assert design.namedViews.itemByName(name)
    vp.refresh()


def run(_context, output=OUTPUT):
    import adsk.core as core

    if output.exists():
        raise FileExistsError(output)
    data = flatten(json.loads(V2["LAYOUT"].read_text()))
    app = core.Application.get()
    design = V2["create"](app, data)
    app.activeDocument.name = TITLE
    add_footprint(design.rootComponent)
    verify(design, data)
    review_views(app, design, data)
    V2["export"](design, output)
