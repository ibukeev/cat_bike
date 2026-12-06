"""Rebuild the cat's facet boundaries as a height-driven Fusion 3D sketch."""

import csv
import math
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "cat-head-cardboard-fabrication-v1"
OUTPUT = HERE / "out" / "cat-head-skeleton-v1.f3d"
TITLE = "Cat Head - Parametric Skeleton"
BOUNDARIES = "Head edges"
GUIDES = "Facet diagonals"
GROUP = "cat_bike"


def reference():
    """Match OBJ corners to physical node IDs in panel order."""
    with (SOURCE / "data/cardboard_panels.csv").open(newline="") as f:
        panels = {row["panel_id"]: row for row in csv.DictReader(f)}
    vertices = []
    nodes = {}
    owners = defaultdict(list)
    seen = set()
    for row in (SOURCE / "assembly/accepted-panels-3d.obj").read_text().splitlines():
        if row.startswith("v "):
            x, y, z = map(float, row.split()[1:])
            nodespace = (x / 220, (y + 66.884) / 220, (z + 110) / 220)
            vertices.append(nodespace)
        elif row.startswith("g "):
            panel_id = row.split()[1]
        elif row.startswith("f "):
            panel = panels[panel_id]
            names = panel["node_ids"].split()
            indices = list(map(int, row.split()[1:]))
            assert panel_id not in seen and len(names) == len(indices) == 3
            seen.add(panel_id)
            for name, index in zip(names, indices):
                xyz = vertices[index - 1]
                assert name not in nodes or nodes[name] == xyz, name
                nodes[name] = xyz
            for a, b in zip(names, names[1:] + names[:1]):
                owners[tuple(sorted((a, b)))].append(panel["source_panel_id"])
    assert seen == panels.keys() and len(seen) == 115
    assert len(nodes) == len(set(nodes.values())) == 67
    assert len({p["source_panel_id"] for p in panels.values()}) == 88
    guides = {e for e, p in owners.items() if len(p) == 2 and p[0] == p[1]}
    edges = owners.keys() - guides
    # One long edge coincides with two shorter spans. Keep the shared junction.
    assert {("P002", "P059"), ("P034", "P059")} <= edges
    a, b, c = (nodes[i] for i in ("P002", "P059", "P034"))
    assert math.isclose(math.dist(a, b) + math.dist(b, c), math.dist(a, c))
    edges.remove(("P002", "P034"))
    assert (len(edges), len(guides)) == (160, 27)
    return nodes, sorted(edges), sorted(guides)


def sketch_on_xy(root, name):
    sketch = root.sketches.add(root.xYConstructionPlane)
    sketch.name = name
    sketch.areProfilesShown = False
    sketch.areConstraintsShown = False
    sketch.areDimensionsShown = False
    sketch.arePointsShown = False
    return sketch


def create_edges(root, height, nodes, edges):
    import adsk.core as core

    s = sketch_on_xy(root, BOUNDARIES)
    s.isComputeDeferred = True
    points = {}
    planes = (root.yZConstructionPlane, root.xZConstructionPlane, root.xYConstructionPlane)
    for name, xyz in sorted(nodes.items()):
        # Fusion works in cm internally. Starting on the correct side of each
        # plane sets the sign for its unsigned point-to-plane dimension.
        point = core.Point3D.create(*(ratio * height.value for ratio in xyz))
        p = s.sketchPoints.add(point)
        p.attributes.add(GROUP, "node", name)
        points[name] = p
    for a, b in edges:
        s.sketchCurves.sketchLines.addByTwoPoints(points[a], points[b])
    s.isComputeDeferred = False
    for name, p in points.items():
        for plane, ratio in zip(planes, nodes[name]):
            dim = s.sketchDimensions.addDistanceBetweenPointAndSurfaceDimension(p, plane, True)
            dim.parameter.expression = f"headHeight * {abs(ratio):.15f}"
    return points


def create_guides(root, points, guides):
    sketch = sketch_on_xy(root, GUIDES)
    linked = {}
    for name in sorted({n for e in guides for n in e}):
        p = sketch.include(points[name]).item(0)
        p.attributes.add(GROUP, "node", name)
        linked[name] = p
    for a, b in guides:
        line = sketch.sketchCurves.sketchLines.addByTwoPoints(linked[a], linked[b])
        line.isConstruction = True
    sketch.isLightBulbOn = False
    root.sketches.itemByName(BOUNDARIES).isLightBulbOn = True


def measure(design, data):
    """Read back model points, endpoint sharing and connectivity after recompute."""
    nodes, edges, guides = data
    h = design.userParameters.itemByName("headHeight").value * 10
    worst = 0
    coords = []
    for name, spans in ((BOUNDARIES, edges), (GUIDES, guides)):
        s = design.rootComponent.sketches.itemByName(name)
        assert s.isFullyConstrained and s.healthState == 0, name
        points = {}
        actual = []
        for line in s.sketchCurves.sketchLines:
            assert line.isConstruction == (name == GUIDES)
            pair = []
            for p in (line.startSketchPoint, line.endSketchPoint):
                key = p.attributes.itemByName(GROUP, "node").value
                assert key not in points or points[key] == p, key
                pair.append(key)
                points[key] = p
            actual.append(tuple(sorted(pair)))
        assert sorted(actual) == spans, name
        for key, p in points.items():
            pos = tuple(v * 10 for v in p.worldGeometry.asArray())
            err = math.dist(pos, [v * h for v in nodes[key]])
            assert err < 0.0001, (key, h, pos, err)
            worst = max(worst, err)
            if name == BOUNDARIES:
                coords.append(pos)
    assert len(coords) == len(nodes)
    bounds = [round(max(axis) - min(axis), 4) for axis in zip(*coords)]
    print(f"{h:g} mm, XYZ {bounds} mm, max point error {worst:.3g} mm")


def front_view(app, h):
    import adsk.core as core

    vp = app.activeViewport
    cam = vp.camera
    cam.cameraType = core.CameraTypes.OrthographicCameraType
    cam.isSmoothTransition = False
    cam.target = core.Point3D.create(0, h * 0.4, h / 2)
    cam.eye = core.Point3D.create(0, -h * 3, h / 2)
    cam.upVector = core.Vector3D.create(0, 0, 1)
    cam.isFitView = True
    vp.camera = cam
    vp.setCurrentAsFront()
    vp.setCurrentAsHome(False)
    vp.refresh()


def verify_and_export(app, design, data, output):
    h = design.userParameters.itemByName("headHeight")
    for value in (190, 220, 330):
        h.expression = f"{value} mm"
        assert design.computeAll()
        measure(design, data)
    front_view(app, h.value)
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    manager = design.exportManager
    if not manager.execute(manager.createFusionArchiveExportOptions(str(output))):
        raise RuntimeError(f"Archive export failed for {output}")
    print(output)


def run(_context, output=OUTPUT):
    import adsk.core as core
    import adsk.fusion as fusion

    if output.exists():
        raise FileExistsError(output)
    data = reference()
    app = core.Application.get()
    doc = app.documents.add(core.DocumentTypes.FusionDesignDocumentType)
    doc.name = TITLE
    design = fusion.Design.cast(app.activeProduct)
    if design.designType != fusion.DesignTypes.ParametricDesignType:
        design.designType = fusion.DesignTypes.ParametricDesignType
    h = design.userParameters.add(
        "headHeight", core.ValueInput.createByString("220 mm"),
        "mm", "Lowest chin point to highest ear tip"
    )
    h.isFavorite = True
    points = create_edges(design.rootComponent, h, data[0], data[1])
    create_guides(design.rootComponent, points, data[2])
    verify_and_export(app, design, data, output)
