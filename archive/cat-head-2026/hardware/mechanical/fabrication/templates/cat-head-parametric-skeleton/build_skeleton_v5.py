"""Restore the Rev113 mouth silhouette as a single flat window in a V4 copy."""

import copy
import csv
import json
import math
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = runpy.run_path(str(HERE / "build_skeleton_v4.py"))
V3 = V4["V3"]
V2 = V4["V2"]
GEOM = V4["EYE"]
TOL = V4["TOL"]
TITLE = "Cat Head - V5 Eyes and Mouth"
OUT = HERE / "out" / "cat-head-skeleton-v5.f3d"
MOUTH = [3, 42, 4, 13]
FACE = "Mouth surround surface"
RIM = 2


def layout(source):
    """Reconstruct the mouth from the original role assignments."""
    names = json.loads(GEOM["ROLES"].read_text(encoding="utf-8"))["mouth_opening_panels"]
    table = V2["V1"]["SOURCE"] / "data" / "cardboard_panels.csv"
    with table.open(newline="", encoding="utf-8") as stream:
        facets = {row["panel_id"]: {int(i[1:]) for i in row["node_ids"].split()}
                  for row in csv.DictReader(stream) if row["panel_id"] in names}
    assert facets == {"TRI005": {3, 4, 13}, "TRI006": {3, 4, 42}}
    model = copy.deepcopy(source)
    p, f = model["points"], model["polygons"]
    a, b, c = (p[i] for i in ("3", "4", "13"))
    assert a[0] == b[0] == 0 and c[1:] == p["42"][1:]
    assert f["chin+"] == [3, 4, 5, 13] and f["chin-"] == [3, 4, 35, 42]
    # In side view the YZ coordinates on the window plane form a line.
    b[1] = a[1] + (c[1]-a[1]) * (b[2]-a[2]) / (c[2]-a[2])
    f.update({"chin+": [4,5,13], "chin-": [4,35,42], "mouth": MOUTH.copy()})
    return model


def opening(data, height=330, rim=RIM):
    if height <= 0 or rim <= 0:
        raise ValueError("Expected positive height and mouth border")
    outer = [GEOM["times"](height/330, data["points"][str(k)]) for k in MOUTH]
    n = GEOM["inward"](outer)
    inner = []
    for i, v in enumerate(outer):
        # Intersect adjacent inward offsets, including the concave lower lip.
        bisector = GEOM["xyz_sum"](n[i-1], n[i])
        dist = rim / (1 + GEOM["dot"](n[i-1], n[i]))
        inner.append(GEOM["xyz_sum"](v, GEOM["times"](dist, bisector)))
    if inner[0][2] <= inner[2][2] or inner[3][0] <= 0:
        raise ValueError("The border closes the mouth")
    return outer, inner


def start(app, source, data):
    import adsk.core as core
    import adsk.fusion as fusion

    mgr = app.importManager
    doc = mgr.importToNewDocument(mgr.createFusionArchiveImportOptions(str(V4["OUT"])))
    assert doc and app.activeDocument == doc
    doc.name = TITLE
    design = fusion.Design.cast(app.activeProduct)
    V4["measure"](design, source)
    assert design.userParameters.itemByName("headHeight").value == 33
    root = design.rootComponent
    head = root.sketches.itemByName("Head edges")
    p = V3["corners"](head)
    ydim, = (d for d in p[4].sketchDimensions if d.surface == root.xZConstructionPlane)
    lines = head.sketchCurves.sketchLines
    seam, = (l for l in lines if l.startSketchPoint == p[3] and l.endSketchPoint == p[4])
    if not seam.deleteMe():
        raise RuntimeError("Could not remove the internal mouth seam")
    ydim.parameter.expression = f"headHeight * {data['points']['4'][1]/330:.15f}"
    for corner in (13, 42):
        lines.addByTwoPoints(p[4], p[corner])
    param = design.userParameters.add("mouthRim", core.ValueInput.createByString(f"{RIM} mm"),
                                      "mm", "In-plane border of the continuous mouth opening")
    param.isFavorite = True
    return design


def add_mouth(root, data):
    import adsk.core as core
    import adsk.fusion as fusion

    head = root.sketches.itemByName("Head edges")
    p = V3["corners"](head)
    cp = root.constructionPlanes.createInput()
    if not cp.setByThreePoints(p[3], p[42], p[13]):
        raise ValueError("Missing mouth plane")
    plane = root.constructionPlanes.add(cp)
    plane.name = "Mouth plane"
    plane.isLightBulbOn = False
    s = root.sketches.add(plane)
    s.name = "Mouth opening"
    s.areConstraintsShown = s.areDimensionsShown = s.arePointsShown = False
    outside = [fusion.SketchPoint.cast(s.project2([p[i]], True)[0]) for i in MOUTH]
    point = core.Point3D.create
    axes = (fusion.DimensionOrientations.HorizontalDimensionOrientation,
            fusion.DimensionOrientations.VerticalDimensionOrientation)
    inside = []
    # In each local direction the offset is linear in the border and the
    # reference distance is proportional to the head height.
    for pos in opening(data)[1]:
        q = s.modelToSketchSpace(point(*(v/10 for v in pos)))
        inside.append(s.sketchPoints.add(point(q.x,q.y,0)))
    for loop in (outside, inside):
        for a, b in zip(loop, loop[1:]+loop[:1]):
            s.sketchCurves.sketchLines.addByTwoPoints(a,b)
    for i, corner in enumerate(inside):
        q = corner.geometry
        for k, axis in enumerate(axes):
            ref = min(outside, key=lambda v: v.geometry.asArray()[k])
            outer = outside[i].geometry.asArray()[k]
            scale = (outer-ref.geometry.asArray()[k])/33
            offset = 10*(q.asArray()[k]-outer)/RIM
            if abs(offset) < 1e-10:
                align = (s.geometricConstraints.addVerticalPoints if k == 0
                         else s.geometricConstraints.addHorizontalPoints)
                align(outside[i], corner)
                continue
            dim = s.sketchDimensions.addDistanceDimension(ref, corner, axis, point(q.x+1,q.y+1,0))
            dim.parameter.expression = f"headHeight * ({scale:.14f}) + mouthRim * ({offset:.14f})"
    assert s.isFullyConstrained and s.profiles.count == 2
    ring, = (profile for profile in s.profiles if profile.profileLoops.count == 2)
    patches = root.features.patchFeatures
    patch = patches.add(patches.createInput(ring, fusion.FeatureOperations.NewBodyFeatureOperation))
    patch.name = "Continuous mouth opening"
    patch.bodies.item(0).name = FACE
    s.isLightBulbOn = False
    head.isLightBulbOn = True


def pairs(loop):
    return {tuple(sorted((a, b))) for a, b in zip(loop, loop[1:]+loop[:1])}


def check_sketch(sketch, expected, spans, split=None):
    assert sketch.isFullyConstrained
    nodes = V3["corners"](sketch)
    actual = {i: V4["xyz"](p.worldGeometry) for i, p in nodes.items()}
    assert actual.keys() == expected.keys()
    assert all(math.dist(q, expected[i]) < TOL for i, q in actual.items())
    assert sketch.sketchCurves.count == len(spans)
    remaining = set(spans)
    for line in sketch.sketchCurves.sketchLines:
        ends = []
        for pt in (line.startSketchPoint, line.endSketchPoint):
            i = int(pt.attributes.itemByName(V3["GROUP"], "node").value[1:])
            assert nodes[i] == pt
            ends.append(i)
        edge = tuple(sorted(ends))
        assert line.isConstruction == (edge == split)
        remaining.remove(edge)
    assert not remaining
    return actual


def check_mouth(root, outer, inner):
    import adsk.core as core

    s = root.sketches.itemByName("Mouth opening")
    assert s.isFullyConstrained and s.profiles.count == 2
    body = root.bRepBodies.itemByName(FACE)
    assert not body.isSolid and body.faces.count == 1
    face = body.faces.item(0)
    assert core.Plane.cast(face.geometry)
    assert sorted(loop.isOuter for loop in face.loops) == [False, True]
    for loop in face.loops:
        coords = outer if loop.isOuter else inner
        def index(vertex):
            p = V4["xyz"](vertex.geometry)
            i, = (j for j, q in enumerate(coords) if math.dist(q, p) < TOL)
            return i
        remaining = pairs([0, 1, 2, 3])
        for edge in loop.edges:
            assert core.Line3D.cast(edge.geometry)
            remaining.remove(tuple(sorted((index(edge.startVertex), index(edge.endVertex)))))
        assert not remaining
    # Probe both wings and the original internal divider for missing material.
    for ids in ((0, 2), (0, 1, 2), (0, 2, 3)):
        q = GEOM["times"](0.1/len(ids), GEOM["xyz_sum"](*(inner[i] for i in ids)))
        ok, uv = face.geometry.evaluator.getParameterAtPoint(core.Point3D.create(*q))
        assert ok and not face.evaluator.isParameterOnFace(uv)
    assert abs(face.area*100 - (GEOM["area"](outer)-GEOM["area"](inner))) < .001


def measure(design, data):
    root = design.rootComponent
    assert root.bRepBodies.count == 3 and all(t.healthState == 0 for t in design.timeline)
    h = design.userParameters.itemByName("headHeight").value*10
    w = design.userParameters.itemByName("mouthRim").value*10
    expected = {int(i): GEOM["times"](h/330, q) for i, q in data["points"].items()}
    spans = set().union(*(pairs(loop) for loop in data["polygons"].values()))
    assert len(spans) == 134 and (3, 4) not in spans
    nodes = check_sketch(root.sketches.itemByName("Head edges"), expected, spans)
    for i, (x,y,z) in nodes.items():
        assert math.dist((-x,y,z), nodes[data["paired"][str(i)]]) < TOL
    flat, _ = V3["contact"](nodes)
    base = V3["BASE"]
    footprint = root.sketches.itemByName(V3["FOOTPRINT"])
    assert footprint.profiles.count == 1
    check_sketch(footprint, {i: nodes[i] for i in base}, pairs(base) | {(31,57)}, (31,57))
    r, l = (V4["measure_eye"](design, data, side) for side in "+-")
    assert all(math.dist((-x,y,z), q) < TOL for (x,y,z), q in zip(r,l))
    outer, inner = opening(data, h, w)
    check_mouth(root, outer, inner)
    print(f"Height {h:g}, mouth border {w:g}, base error {flat:.2g} mm. "
          f"Open mouth {GEOM['area'](inner):.2f}, each eye {GEOM['area'](r):.2f} mm².")


def verify(design, data):
    for h, w in ((190,2), (220,2), (400,2), (330,1.5), (330,3), (330,2)):
        for name, value in (("headHeight", h), ("mouthRim", w)):
            parameter = design.userParameters.itemByName(name)
            if abs(10*parameter.value - value) > TOL:
                parameter.expression = f"{value} mm"
        if not design.computeAll():
            raise RuntimeError("Could not recompute V5")
        measure(design, data)


def set_views(app, design, data):
    import adsk.core as core

    vp = app.activeViewport
    cam = vp.camera
    cam.isFitView = cam.isSmoothTransition = False
    a, b = (data["points"][i] for i in ("3", "4"))
    up = GEOM["unit"](GEOM["sub"](a, b))
    q = GEOM["times"](.05, GEOM["xyz_sum"](a, b))
    cam.target = core.Point3D.create(*q)
    cam.eye = core.Point3D.create(q[0], q[1]-90*up[2], q[2]+90*up[1])
    cam.upVector = core.Vector3D.create(*up)
    cam.setExtents(13,13)
    vp.camera = cam
    design.namedViews.add(vp.camera, "Mouth close-up")
    cam.target = core.Point3D.create(0,13,16.5)
    cam.eye = core.Point3D.create(0,-77,16.5)
    cam.upVector = core.Vector3D.create(0,0,1)
    cam.setExtents(39.5,39.5)
    vp.camera = cam
    vp.setCurrentAsHome(False)
    vp.refresh()


def run(_context, output=OUT):
    import adsk.core as core

    if output.exists():
        raise FileExistsError(output)
    source = V3["flatten"](json.loads(V2["LAYOUT"].read_text()))
    data = layout(source)
    app = core.Application.get()
    design = start(app, source, data)
    add_mouth(design.rootComponent, data)
    verify(design, data)
    set_views(app, design, data)
    V2["export"](design, output)
