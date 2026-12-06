"""Create a separate Fusion review of the concept eyes on the V3 skeleton."""

import json
import math
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
EYE = runpy.run_path(str(HERE / "eye_opening.py"))
V3 = EYE["V3"]
V2 = V3["V2"]
OUT = HERE / "out" / "cat-head-skeleton-v4.f3d"
TITLE = "Cat Head - V4 Concept Eyes"
NAMES = {"+": "Right eye", "-": "Left eye"}
TOL = V3["TOL"]


def start(app, data):
    import adsk.core as core
    import adsk.fusion as fusion

    # Open a separate document. Nothing is added to a user's open V3 tab.
    mgr = app.importManager
    options = mgr.createFusionArchiveImportOptions(str(V3["OUTPUT"]))
    doc = mgr.importToNewDocument(options)
    assert doc and doc == app.activeDocument
    doc.name = TITLE
    design = fusion.Design.cast(app.activeProduct)
    V3["measure"](design, data)
    assert design.userParameters.itemByName("headHeight").value == 33
    assert design.rootComponent.sketches.count == 2
    param = design.userParameters.add(
        "eyeRim", core.ValueInput.createByString("3 mm"), "mm",
        "Minimum in-plane border around each opening. Trial range 2 to 4 mm."
    )
    param.isFavorite = True
    return design


def eye_sketch(design, data, side):
    import adsk.core as core
    import adsk.fusion as fusion

    root = design.rootComponent
    head = root.sketches.itemByName("Head edges")
    pts = V3["corners"](head)
    original = [pts[i] for i in data["polygons"]["eye"+side]]
    settings = root.constructionPlanes.createInput()
    # Opposite winding gives both planes outward normals.
    a, b, c = original[:3]
    if not settings.setByThreePoints(a, b if side == "+" else c, c if side == "+" else b):
        raise ValueError("Missing eye plane")
    plane = root.constructionPlanes.add(settings)
    plane.name = NAMES[side] + " plane"
    plane.isLightBulbOn = False
    sketch = root.sketches.add(plane)
    sketch.name = NAMES[side] + " opening"
    sketch.areConstraintsShown = sketch.areDimensionsShown = sketch.arePointsShown = False
    linked = [fusion.SketchPoint.cast(sketch.project2([p], True)[0]) for p in original]
    point = core.Point3D.create
    def local(xyz):
        return sketch.modelToSketchSpace(point(*(x/10 for x in xyz)))

    # With three active boundary constraints the solution is affine in both
    # headHeight and eyeRim. Recover exact coefficients from two offsets.
    first = EYE["loops"](data, side, 330, 3)[1]
    second = EYE["loops"](data, side, 330, 4)[1]
    dims = sketch.sketchDimensions
    orient = fusion.DimensionOrientations
    axes = (orient.HorizontalDimensionOrientation, orient.VerticalDimensionOrientation)
    inner = []
    for i, (q, r) in enumerate(zip(first, second)):
        p, nxt = local(q), local(r)
        node = sketch.sketchPoints.add(point(p.x, p.y, 0))
        node.attributes.add(V3["GROUP"], "aperture", str(i))
        inner.append(node)
        for axis, orientation in enumerate(axes):
            # Dimension from the lowest projected reference on each axis.
            # The distances are positive for any nested eye on either side.
            ref = min(linked, key=lambda v: v.geometry.asArray()[axis])
            change = 10 * (nxt.asArray()[axis] - p.asArray()[axis])
            length = 10 * (p.asArray()[axis] - ref.geometry.asArray()[axis])
            k = (length-3*change)/330
            dim = dims.addDistanceDimension(ref, node, orientation, point(p.x+1,p.y+1,0))
            dim.parameter.expression = f"headHeight * ({k:.14f}) + eyeRim * ({change:.14f})"
    lines = sketch.sketchCurves.sketchLines
    for loop in (linked, inner):
        for a, b in zip(loop, loop[1:] + loop[:1]):
            lines.addByTwoPoints(a, b)
    head.isLightBulbOn = True
    assert sketch.isFullyConstrained and sketch.profiles.count == 2
    return sketch


def surround(root, side, sketch):
    import adsk.fusion as fusion

    ring, = (p for p in sketch.profiles if p.profileLoops.count == 2)
    patches = root.features.patchFeatures
    feature = patches.add(patches.createInput(ring, fusion.FeatureOperations.NewBodyFeatureOperation))
    feature.name = NAMES[side] + " open surround"
    body = feature.bodies.item(0)
    body.name = NAMES[side] + " surround surface"
    sketch.isLightBulbOn = False
    return body


def xyz(point):
    return tuple(10*x for x in point.asArray())


def measure_eye(design, data, side):
    import adsk.core as core

    height = design.userParameters.itemByName("headHeight").value * 10
    rim = design.userParameters.itemByName("eyeRim").value * 10
    assert rim > 0
    outer, inner = EYE["loops"](data, side, height, rim)
    root = design.rootComponent
    sketch = root.sketches.itemByName(NAMES[side] + " opening")
    assert sketch.isFullyConstrained and sketch.profiles.count == 2
    body = root.bRepBodies.itemByName(NAMES[side] + " surround surface")
    assert not body.isSolid and body.faces.count == 1
    face = body.faces.item(0)
    assert core.Plane.cast(face.geometry)
    assert sorted(loop.isOuter for loop in face.loops) == [False, True]
    # From the BRep, check the endpoints and existence of every straight edge.
    aperture = {}
    for loop in face.loops:
        expected = outer if loop.isOuter else inner
        remaining = {frozenset((k, (k+1)%4)) for k in range(4)}
        for edge in loop.edges:
            assert core.Line3D.cast(edge.geometry)
            endpoints = []
            for vertex in (edge.startVertex, edge.endVertex):
                pos = xyz(vertex.geometry)
                k = min(range(4), key=lambda j: math.dist(pos, expected[j]))
                assert math.dist(pos, expected[k]) < TOL
                endpoints.append(k)
                if not loop.isOuter:
                    aperture[k] = pos
            remaining.remove(frozenset(endpoints))
        assert not remaining
    # Verify the trimmed face excludes the middle of the opening.
    center = core.Point3D.create(*(sum(values)/40 for values in zip(*inner)))
    ok, uv = face.geometry.evaluator.getParameterAtPoint(center)
    assert ok and not face.evaluator.isParameterOnFace(uv)
    assert abs(face.area*100 - (EYE["area"](outer)-EYE["area"](inner))) < 0.001
    actual = [aperture[i] for i in range(4)]
    assert abs(min(EYE["margins"](outer, actual))-rim) < TOL
    return actual


def measure(design, data):
    root = design.rootComponent
    assert root.bRepBodies.count == 2 and all(t.healthState == 0 for t in design.timeline)
    h = design.userParameters.itemByName("headHeight").value*10
    rim = design.userParameters.itemByName("eyeRim").value*10
    head = root.sketches.itemByName("Head edges")
    nodes, spans = V2["inputs"](data)
    assert head.isFullyConstrained and head.sketchCurves.count == len(spans)
    points = V3["corners"](head)
    actual = {i: xyz(p.worldGeometry) for i, p in points.items()}
    assert len(actual) == len(nodes)
    for i, p in actual.items():
        assert math.dist(p, EYE["times"](h, nodes[V2["key"](i)])) < TOL
    checked = set(spans)
    for line in head.sketchCurves.sketchLines:
        assert not line.isConstruction
        ends = []
        for p in (line.startSketchPoint, line.endSketchPoint):
            label = p.attributes.itemByName(V3["GROUP"], "node").value
            assert p == points[int(label[1:])]
            ends.append(label)
        checked.remove(tuple(sorted(ends)))
    assert not checked
    V3["contact"](actual)
    footprint = root.sketches.itemByName(V3["FOOTPRINT"])
    assert footprint.isFullyConstrained and footprint.profiles.count == 1
    linked = V3["corners"](footprint)
    assert set(linked) == set(V3["BASE"])
    assert all(math.dist(xyz(pt.worldGeometry), actual[i]) < TOL for i, pt in linked.items())
    right = measure_eye(design, data, "+")
    left = measure_eye(design, data, "-")
    residual = max(math.dist((-x,y,z), q) for (x,y,z), q in zip(right,left))
    assert residual < TOL
    print(f"{h:g} mm head, {rim:g} mm rim, aperture {EYE['area'](right):.3f} mm², "
          f"symmetry error {residual:.3g} mm")


def verify(design, data):
    height = design.userParameters.itemByName("headHeight")
    rim = design.userParameters.itemByName("eyeRim")
    for h, w in ((190,3), (220,3), (400,3), (330,2), (330,4), (330,3)):
        if round(height.value*10, 6) != h:
            height.expression = f"{h} mm"
        if round(rim.value*10, 6) != w:
            rim.expression = f"{w} mm"
        if not design.computeAll():
            raise RuntimeError("Could not recompute eye openings")
        measure(design, data)


def set_views(app, design):
    import adsk.core as core

    vp = app.activeViewport
    V2["V1"]["front_view"](app, 33)
    for name, target, direction, size in (
        ("Eyes close-up", (0,7,15), (0,-90,0), 24),
        ("Face three-quarter", (0,13,16.5), (-50,-80,10), 43),
        ("Face front", (0,13,16.5), (0,-90,0), 39.5),
    ):
        cam = vp.camera
        cam.isFitView = False
        cam.isSmoothTransition = False
        cam.target = core.Point3D.create(*target)
        cam.eye = core.Point3D.create(*EYE["xyz_sum"](target, direction))
        cam.upVector = core.Vector3D.create(0,0,1)
        cam.setExtents(size,size)
        vp.camera = cam
        design.namedViews.add(vp.camera, name)
    vp.setCurrentAsHome(False)
    vp.refresh()


def run(_context, output=OUT):
    import adsk.core as core

    if output.exists():
        raise FileExistsError(output)
    data = V3["flatten"](json.loads(V2["LAYOUT"].read_text()))
    app = core.Application.get()
    design = start(app, data)
    for side in ("+", "-"):
        sketch = eye_sketch(design, data, side)
        surround(design.rootComponent, side, sketch)
        measure_eye(design, data, side)
    verify(design, data)
    set_views(app, design)
    V2["export"](design, output)
