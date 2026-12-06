"""Rebuild the reviewed V5 from layout.json in a new Fusion document."""

import math
import runpy
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
model = SimpleNamespace(**runpy.run_path(str(HERE / "model.py")))
OUT = HERE.parent / "out" / "cat-head-rebuilt.f3d"
TITLE = "Cat Head - V5 Eyes and Mouth"
BOUNDARIES = "Head edges"
GROUP = "cat_bike"
FOOTPRINT = "Base footprint - optional split"
NAMES = {"+": "Right eye", "-": "Left eye"}
FACE = "Mouth surround surface"
OFFSET = "10 mm"
BASE, MOUTH, RIM, TOL = model.BASE, model.MOUTH, model.RIM, model.TOL


def sketch_on_xy(root, name):
    sketch = root.sketches.add(root.xYConstructionPlane)
    sketch.name = name
    sketch.areProfilesShown = False
    sketch.areConstraintsShown = False
    sketch.areDimensionsShown = False
    sketch.arePointsShown = False
    return sketch


def create_edges(root, height, nodes, edges, offsets):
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
        for plane, ratio, offset in zip(planes, nodes[name], offsets):
            if ratio == 0:
                plane = offset
            dim = s.sketchDimensions.addDistanceBetweenPointAndSurfaceDimension(p, plane, True)
            dim.parameter.expression = OFFSET if ratio == 0 else f"headHeight * {abs(ratio):.15f}"
    return points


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


def create(app, data):
    import adsk.core as core
    import adsk.fusion as fusion

    nodes, edges = model.inputs(data)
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
    for name, value, comment in (
        ("eyeRim", 3, "Minimum eye border in mm"),
        ("mouthRim", RIM, "Uniform mouth border in mm"),
    ):
        param = design.userParameters.add(
            name, core.ValueInput.createByString(f"{value} mm"), "mm", comment
        )
        param.isFavorite = True
    create_edges(root, h, nodes, edges, offset_planes)
    return design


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

    edges = root.sketches.itemByName(BOUNDARIES)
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
        linked[i].attributes.add(GROUP, "node", model.key(i))
    lines = sketch.sketchCurves.sketchLines
    for a, b in zip(BASE, BASE[1:]+BASE[:1]):
        lines.addByTwoPoints(linked[a], linked[b])
    seam = lines.addByTwoPoints(linked[31], linked[57])
    seam.isConstruction = True
    seam.attributes.add(GROUP, "role", "optional split")
    sketch.isLightBulbOn = False
    edges.isLightBulbOn = True


def base_views(app, design, data):
    """Store touchpad-friendly views of the six-corner contact plane."""
    import adsk.core as core

    front_view(app, 33)
    vp = app.activeViewport
    p = {int(k): v for k, v in data["points"].items()}
    up = model.bed_normal(p)
    across = (1., 0., 0.)
    rear = model.cross(up, across)
    bounds = [[model.dot(axis, v) for v in p.values()] for axis in (across, rear, up)]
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


def eye_sketch(design, data, side):
    import adsk.core as core
    import adsk.fusion as fusion

    root = design.rootComponent
    head = root.sketches.itemByName("Head edges")
    pts = corners(head)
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
    first = model.loops(data, side, 330, 3)[1]
    second = model.loops(data, side, 330, 4)[1]
    dims = sketch.sketchDimensions
    orient = fusion.DimensionOrientations
    axes = (orient.HorizontalDimensionOrientation, orient.VerticalDimensionOrientation)
    inner = []
    for i, (q, r) in enumerate(zip(first, second)):
        p, nxt = local(q), local(r)
        node = sketch.sketchPoints.add(point(p.x, p.y, 0))
        node.attributes.add(GROUP, "aperture", str(i))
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
    outer, inner = model.loops(data, side, height, rim)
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
    assert abs(face.area*100 - (model.area(outer)-model.area(inner))) < 0.001
    actual = [aperture[i] for i in range(4)]
    assert abs(min(model.margins(outer, actual))-rim) < TOL
    return actual


def eye_views(app, design):
    import adsk.core as core

    vp = app.activeViewport
    front_view(app, 33)
    for name, target, direction, size in (
        ("Eyes close-up", (0,7,15), (0,-90,0), 24),
        ("Face three-quarter", (0,13,16.5), (-50,-80,10), 43),
        ("Face front", (0,13,16.5), (0,-90,0), 39.5),
    ):
        cam = vp.camera
        cam.isFitView = False
        cam.isSmoothTransition = False
        cam.target = core.Point3D.create(*target)
        cam.eye = core.Point3D.create(*model.xyz_sum(target, direction))
        cam.upVector = core.Vector3D.create(0,0,1)
        cam.setExtents(size,size)
        vp.camera = cam
        design.namedViews.add(vp.camera, name)
    vp.setCurrentAsHome(False)
    vp.refresh()


def add_mouth(root, data):
    import adsk.core as core
    import adsk.fusion as fusion

    head = root.sketches.itemByName("Head edges")
    p = corners(head)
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
    for pos in model.opening(data)[1]:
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


def check_sketch(sketch, expected, spans, split=None):
    assert sketch.isFullyConstrained
    nodes = corners(sketch)
    actual = {i: xyz(p.worldGeometry) for i, p in nodes.items()}
    assert actual.keys() == expected.keys()
    assert all(math.dist(q, expected[i]) < TOL for i, q in actual.items())
    assert sketch.sketchCurves.count == len(spans)
    remaining = set(spans)
    for line in sketch.sketchCurves.sketchLines:
        ends = []
        for pt in (line.startSketchPoint, line.endSketchPoint):
            i = int(pt.attributes.itemByName(GROUP, "node").value[1:])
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
            p = xyz(vertex.geometry)
            i, = (j for j, q in enumerate(coords) if math.dist(q, p) < TOL)
            return i
        remaining = model.pairs([0, 1, 2, 3])
        for edge in loop.edges:
            assert core.Line3D.cast(edge.geometry)
            remaining.remove(tuple(sorted((index(edge.startVertex), index(edge.endVertex)))))
        assert not remaining
    # Probe both wings and the original internal divider for missing material.
    for ids in ((0, 2), (0, 1, 2), (0, 2, 3)):
        q = model.times(0.1/len(ids), model.xyz_sum(*(inner[i] for i in ids)))
        ok, uv = face.geometry.evaluator.getParameterAtPoint(core.Point3D.create(*q))
        assert ok and not face.evaluator.isParameterOnFace(uv)
    assert abs(face.area*100 - (model.area(outer)-model.area(inner))) < .001


def measure(design, data):
    root = design.rootComponent
    assert root.bRepBodies.count == 3 and all(t.healthState == 0 for t in design.timeline)
    h = design.userParameters.itemByName("headHeight").value*10
    w = design.userParameters.itemByName("mouthRim").value*10
    expected = {int(i): model.times(h/330, q) for i, q in data["points"].items()}
    spans = set().union(*(model.pairs(loop) for loop in data["polygons"].values()))
    assert len(spans) == 134 and (3, 4) not in spans
    nodes = check_sketch(root.sketches.itemByName("Head edges"), expected, spans)
    for i, (x,y,z) in nodes.items():
        assert math.dist((-x,y,z), nodes[data["paired"][str(i)]]) < TOL
    flat, _ = model.contact(nodes)
    base = BASE
    footprint = root.sketches.itemByName(FOOTPRINT)
    assert footprint.profiles.count == 1
    check_sketch(footprint, {i: nodes[i] for i in base}, model.pairs(base) | {(31,57)}, (31,57))
    r, l = (measure_eye(design, data, side) for side in "+-")
    assert all(math.dist((-x,y,z), q) < TOL for (x,y,z), q in zip(r,l))
    outer, inner = model.opening(data, h, w)
    check_mouth(root, outer, inner)
    print(f"Height {h:g}, mouth border {w:g}, base error {flat:.2g} mm. "
          f"Open mouth {model.area(inner):.2f}, each eye {model.area(r):.2f} mm².")


def mouth_views(app, design, data):
    import adsk.core as core

    vp = app.activeViewport
    cam = vp.camera
    cam.isFitView = cam.isSmoothTransition = False
    a, b = (data["points"][i] for i in ("3", "4"))
    up = model.unit(model.sub(a, b))
    q = model.times(.05, model.xyz_sum(a, b))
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


def export(design, output):
    if output.exists():
        raise FileExistsError(output)
    manager = design.exportManager
    if not manager.execute(manager.createFusionArchiveExportOptions(str(output))):
        raise RuntimeError(f"Could not export {output}")
    print(output)


def complete(app, design, data):
    root = design.rootComponent
    add_footprint(root)
    for side in ("+", "-"):
        surround(root, side, eye_sketch(design, data, side))
    add_mouth(root, data)
    if not design.computeAll():
        raise RuntimeError("Could not recompute V5")
    measure(design, data)
    base_views(app, design, data)
    eye_views(app, design)
    mouth_views(app, design, data)


def run(_context, output=OUT):
    import adsk.core as core

    output = Path(output)
    if output.exists():
        raise FileExistsError(output)
    app = core.Application.get()
    data = model.layout()
    design = create(app, data)
    complete(app, design, data)
    output.parent.mkdir(parents=True, exist_ok=True)
    export(design, output)
