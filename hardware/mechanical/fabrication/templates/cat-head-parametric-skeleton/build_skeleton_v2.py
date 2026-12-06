"""Create a new Fusion line sketch from a checked layout. No cloud save."""

import json
import math
import runpy
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
V1 = runpy.run_path(str(HERE / "build_skeleton.py"))
LAYOUT = HERE / "out" / "layout-v2.json"
OUTPUT = HERE / "out" / "cat-head-skeleton-v2.f3d"
TITLE = "Cat Head - V2 Flat Facets"
TOL = 0.0001
OFFSET = "10 mm"


def key(i):
    return f"P{int(i):03}"


def inputs(data):
    nodes = {key(i): [v/data["height"] for v in p] for i,p in data["points"].items()}
    edges = set()
    for loop in data["polygons"].values():
        for i, j in zip(loop, loop[1:] + loop[:1]):
            edges.add(tuple(sorted((key(i), key(j)))))
    assert (len(nodes), len(edges)) == (62, 133)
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


def measure(design, data):
    nodes, edges = inputs(data)
    root = design.rootComponent
    s = root.sketches.itemByName(V1["BOUNDARIES"])
    assert s and s.healthState == 0 and s.isFullyConstrained
    assert s.sketchDimensions.count == 3*len(nodes)
    assert s.sketchCurves.count == s.sketchCurves.sketchLines.count == len(edges)
    assert root.bRepBodies.count == 0
    actual, corners = [], {}
    for line in s.sketchCurves.sketchLines:
        assert not line.isConstruction
        ends = []
        for pt in (line.startSketchPoint, line.endSketchPoint):
            i = pt.attributes.itemByName(V1["GROUP"], "node").value
            assert i not in corners or corners[i] == pt, i
            corners[i] = pt
            ends.append(i)
        actual.append(tuple(sorted(ends)))
    assert corners.keys() == nodes.keys() and sorted(actual) == edges
    h = 10 * design.userParameters.itemByName("headHeight").value
    xyz = {i: tuple(v*10 for v in p.worldGeometry.asArray()) for i,p in corners.items()}
    pos = max(math.dist(xyz[i], [h*r for r in n]) for i,n in nodes.items())
    symmetry = 0
    for i,j in data["paired"].items():
        x, y, z = xyz[key(i)]
        symmetry = max(symmetry, math.dist((-x,y,z), xyz[key(j)]))
    flat = max(plane_error([xyz[key(i)] for i in loop]) for loop in data["polygons"].values())
    assert max(pos, symmetry, flat) < TOL, (h, pos, symmetry, flat)
    print(f"{h:g} mm: position {pos:.3g}, symmetry {symmetry:.3g}, plane {flat:.3g} mm")


def create(app, data):
    import adsk.core as core
    import adsk.fusion as fusion

    nodes, edges = inputs(data)
    doc = app.documents.add(core.DocumentTypes.FusionDesignDocumentType)
    doc.name = TITLE
    design = fusion.Design.cast(app.activeProduct)
    if design.designType != fusion.DesignTypes.ParametricDesignType:
        design.designType = fusion.DesignTypes.ParametricDesignType
    h = design.userParameters.add("headHeight", core.ValueInput.createByString("330 mm"),
                                  "mm", "Lowest chin point to highest ear tip")
    h.isFavorite = True
    root = design.rootComponent
    # A zero distance to an origin plane can leave the Fusion solver unable
    # to determine a degree of freedom. Measure those coordinates from
    # parallel planes instead. This does not displace the sketch.
    offset_planes = []
    for axis, base in zip("XYZ", (root.yZConstructionPlane, root.xZConstructionPlane,
                                  root.xYConstructionPlane)):
        settings = root.constructionPlanes.createInput()
        settings.setByOffset(base, core.ValueInput.createByString(OFFSET))
        plane = root.constructionPlanes.add(settings)
        plane.name = axis + " datum offset"
        plane.isLightBulbOn = False
        offset_planes.append(plane)
    points = V1["create_edges"](root, h, nodes, edges)
    dims = root.sketches.itemByName(V1["BOUNDARIES"]).sketchDimensions
    # V1 adds dimensions in sorted corner order, X then Y then Z.
    changes = [(dims.item(3*j+k), points[name], offset_planes[k])
               for j, name in enumerate(sorted(nodes))
               for k, x in enumerate(nodes[name]) if x == 0]
    for dim, pt, plane in changes:
        assert dim.parameter.value == 0
        dim.deleteMe()
        guide = dims.addDistanceBetweenPointAndSurfaceDimension(pt, plane, True)
        guide.parameter.expression = OFFSET
    return design


def verify(app, design, data):
    h = design.userParameters.itemByName("headHeight")
    for size in (190, 220, 400, 330):
        h.expression = f"{size} mm"
        assert design.computeAll()
        measure(design, data)
    V1["front_view"](app, h.value)
    vp = app.activeViewport
    cam = vp.camera
    cam.isFitView = False
    cam.isSmoothTransition = False
    cam.setExtents(39.5, 39.5)
    vp.camera = cam
    vp.setCurrentAsHome(False)


def export(design, output):
    if output.exists():
        raise FileExistsError(output)
    manager = design.exportManager
    if not manager.execute(manager.createFusionArchiveExportOptions(str(output))):
        raise RuntimeError(f"Could not export {output}")
    print(output)


def run(_context, output=OUTPUT):
    import adsk.core as core

    if output.exists():
        raise FileExistsError(output)
    app = core.Application.get()
    data = json.loads(LAYOUT.read_text())
    design = create(app, data)
    verify(app, design, data)
    export(design, output)
