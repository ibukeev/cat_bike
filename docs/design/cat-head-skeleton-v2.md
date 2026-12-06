# Cat-head skeleton V2 review

December 6, 2026. The requested change is a straight, symmetric, planar
edge layout for the new Fusion skeleton. This is an isolated mathematical
shape study. The [V1 checkpoint](cat-head-restart-plan.md), V1 archives,
ear and eye hardware, retained CAD, print packages and aluminum interface
remain unchanged. No part placements or hardware dimensions are proposed.

## Review criteria

- Use the whole V1 graph, its source node IDs, and the same coordinates.
  Use X = 0 as the center plane. Solve one set of shared dimensions for
  paired vertices. Keep the chin-to-ear height parameter and the width and
  depth of V1. Keep the front projection of both ear tips and preserve the
  four rear opening corners. Keep the muzzle fold through P002–P003 and
  P003–P034. Use 330 mm as the comparison height.
- Minimize corner movement, especially in the front outline. Report the
  largest movement, changes to the openings, and any removed nodes. Inspect
  the front, side, underside, rear and oblique views before adopting changes.
- Test both the corners and which edges join them for reflection symmetry.
  Require straight spans, no duplicates, a connected graph, and no crossing
  faces or doubled edges. Include both eye and ear openings when checking
  flatness. Require plane and position residuals below 0.0001 mm at each
  test size. This is a numerical sketch tolerance, well below the 0.001 mm
  resolution of the starting table. It is unrelated to printer tolerances.
- PETG remains the first material to try later. Thickness, print splits,
  bed fit, supports, lighting and mechanical attachment are outside this
  review. No physical part or production mirror is authorized here.

## Geometry check

The projected polygons describe possible panels. Only the shared line sketch
is in Fusion. The viewport shows rear edges through the face. In the shaded
review images, the eye, ear and rear loops are tinted for readability.

| At 330 mm height | V1 | V2 proposal |
| --- | ---: | ---: |
| Width × depth | 303.831 × 269.3445 mm | Unchanged |
| Shared corners / straight spans | 67 / 160 | 62 / 133 |
| Facets excluding openings | 88 | 68 |
| Largest facet corner deviation from a best-fit plane | 3.81 mm | < 0.0001 mm |
| Eye / ear rim deviation from a best-fit plane | 0.95 / 10.41 mm | Both < 0.0001 mm |
| Smallest angle between incident spans | 1.09° | 11.68° |
| Boundary edges without a reflected counterpart | 3 | 0 |

V1 contained only straight lines. Its problems included a 1.35 mm centerline
offset at P004, rear diagonals that differed by side, a doubled jaw seam,
and an overlapping triangle pair in each of QUAD021/035. Flattening the
muzzle into a single plane would lose its roughly 37° crease. V2 uses a
triangular nose, removes the redundant P059 junction, and keeps both folds.
It also removes P029/P055 and P032/P058 below the cheeks. Combining the almost
coplanar runs gives a wider jaw facet on each side. In total 36 V1 spans are
removed and 9 introduced. The triangulation used to check the shape adds no
lines to the sketch.

The largest retained corner motion is **11.89 mm directly rearward at
P025/P051**. The tips and those bends keep their front projection. Any other
retained corner moves at most 6.28 mm in space. Maximum retained corner motion
in the front projection is 3.81 mm. Eye corners move up to 2.28 mm. The
ear-base junctions sit on straight spans. Both ear openings are now planar
quadrilaterals. The older eye and ear parts need a fresh fit check.

## Validation before export

All six V1 and V2 tests passed with NumPy 2.3.5. Both the unaltered V1
archive and the source node table serve as independent references. Negative
tests reject asymmetry, an out-of-plane eye, a crossing and coplanar overlap.
Every edge has two incident polygons when the five opening rims are temporarily
capped. The graph is connected and has matching paired IDs and edges.
Intersection tests on the 120 triangles include the caps. They allow only
shared boundaries. The jaw, brow and ear seat have concave corners. A valid
triangulation for each avoids crossing the outline.

The isolated sketch in Fusion 2707.1.23 passed before export. The in-memory
test assigned node IDs to real shared sketch points, recomputed at 190, 220,
400 and 330 mm, and read back positions, endpoint identity, curve types,
mirrored positions, and each rim and facet. All four timeline items were
healthy. The sketch was fully constrained. Maximum coordinate error was
below 3 × 10⁻¹³ mm. The paired position residual was zero. The largest
distance to a plane through the three widest-spanning corners was
1.15 × 10⁻⁹ mm. No solid, cloud save, FreeCAD operation or print export
was involved.

Zero-distance dimensions and direct coincidence to the origin planes both
left three points marked movable. The final sketch measures the nine zero
coordinates from hidden parallel planes 10 mm from the origins. Keep those
fixed. Use only `headHeight` for scale. The other 177 dimensions are
proportional to it.

| Local file | SHA-256 |
| --- | --- |
| V1 F3D | `7D29429252E12FF51B05F5A4EEF9D0C5D0ABFF474915D0E4D93091AB34412861` |
| V1 sketch builder | `4C25B9128ABD91F3BDE39D6D31982BCCE1B7F35A8B56A881CE2B6D6057B553A4` |
| V2 solver | `76811562084794E9AB32F26236690C1EC240398CFFF0CEB7CCE47A2DD499A548` |
| V2 sketch builder | `6C3ACC8971F34ACD8EBA4CBA694123FAE50DFFC0273B006701AFC42EA699DC6D` |
| V2 checked layout | `716482E60371D27A9FD0C5F9F698615841565DAF4A0DBFD4E8E4C2A14ADA54B4` |
| V2 F3D | `9A92F569CE7042E7BCE79545B032832C2C113F41B7F705DB32D2C37E4A3DC6C4` |

## Review files

The active design is **Cat Head – V2 Flat Facets**, at 330 mm. The
[source directory](../../hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/)
contains the scripts. Its local `out/` subdirectory contains
`layout-v2.json` and `cat-head-skeleton-v2.f3d`. In Fusion, use
**Open → Open from my computer** to reopen the local snapshot. Resize
through **Modify → Change Parameters → headHeight**. All 29 archive
entries passed checksum and length checks after export. The V1 file hash
was unchanged. The live V2 design was tested before export. The V2 archive
has not been reopened in a second tab.

The comparison sheets in the repository root's `out/` are
`cat-head-v2-comparison.png` (front, oblique, side) and
`cat-head-v2-underside.png` (rear, top, underside). These use the same
view and scale for both versions. All generated outputs are local and ignored
by Git. V1 remains available and neither design has been promoted.

## Preliminary bed fit and next review

### Shared underside plane

**The two base facets cannot lie flush on a single bed in V2.** The
330 mm Fusion sketch was read without edits. The large central trapezoid
P005–P031–P057–P035 and the smaller rear trapezoid P031–P072–P060–P057
are each planar to within 0.0001 mm. Their planes differ by **2.1414°**.
Extending the large trapezoid as the bed plane leaves the back edge
P060–P072 **1.939 mm below it**.

Using the front edge P005–P035 and rear edge P060–P072 as contacts puts
all 62 vertices on or above the bed. The shared seam P031–P057 lies
**1.449 mm above the bed**. This gap scales with head height. The local
side view in `out/cat-head-v2-bed-contact.png` at the checkout root
exaggerates the vertical scale 12 times.

**Possible adjustment, checked in memory only.** Intersect the front-to-rear
contact plane with the existing jaw and lower rear facet planes on each side.
At 330 mm this moves P031 by (−1.212, −0.534, −1.701) mm in XYZ and P057
by the same amount with the X sign reversed. Each moves 2.156 mm in total.
Using unrounded coordinates, all six base corners lie on the supporting
plane and the remaining 56 corners are above it. Symmetry, flatness of all
polygons, and the intersection checks passed. The Fusion document and
archive remain unchanged.

Even with this adjustment, the combined outline at 330 mm leaves only
9.24 mm clearance after a hypothetical 10 mm brim in the best sampled
orientation. Separate outlines meet the 10 mm clearance criterion. Before
joining them, check the actual solid, brim and first layer in the slicer.

To repeat the V2 angle and gap check, run this Python in the sketch
source directory after regenerating the layout. The symmetric front and
rear edges run along X, so the YZ section gives the normal distances.

```python
import json, math
from pathlib import Path

p = json.loads(Path("out/layout-v2.json").read_text())["points"]
def slope(a, b):
    return math.atan2(p[b][2] - p[a][2], p[b][1] - p[a][1])

angle = abs(slope("5", "31") - slope("31", "72"))
tilt = slope("5", "72")
gap = {k: (z - p["5"][2]) * math.cos(tilt)
          - (y - p["5"][1]) * math.sin(tilt) for k, (x, y, z) in p.items()}
print(math.degrees(angle), gap["31"], gap["57"], min(gap.values()))
```

### Individual outlines

Use the [recorded 250 × 210 mm bed][bed] and the [10 mm clearance
requirement, A-37][fit]. Project each loop separately into its own plane.
Search in 0.1° steps for the centered orientation with the largest minimum
margin. As a conservative example, reserve another 10 mm on every side for
a brim. The numbers below are the remaining margins after that allowance.

| Head height | Bottom | Each jaw | Outlines below 10 mm |
| ---: | ---: | ---: | --- |
| 330 mm | 18.26 mm | 22.00 mm | None |
| 400 mm | 1.98 mm | 4.64 mm | Bottom and both jaws |

At 330 mm each jaw can lie in a 186.0 × 145.9 mm rectangle before the
allowance. The longest single edge is 175.3 mm. This calculation excludes
wall thickness, hardware, ribs, supports and any grouping of facets. It
does not qualify a print or predict how an assembled ear will fit.

1. Compare the front and oblique views, especially the triangular nose,
   cleaner brow and depth change at the ears. Confirm the preferred shape.
2. Hold a 330 mm outline on the bike. Check steering, sight line and lamp.
   Mark lit cheek and side areas before deciding which edges become ribs.
3. Test the tip where P007–P008 and P007–P027 meet at 11.68° and the
   long jaw span at the chosen rib thickness. Check joint crowding,
   support needs and deformation in PETG. Check real sliced footprints
   including supports and brim against A-37.

## Regenerate locally

From the checkout root with Python and NumPy, run

```sh
python -B -m unittest discover -s tests/automated -p "test_cat_head*skelet*.py"
python -B hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/optimize_skeleton.py
```

The solver validates the polygons and prints the bed margins. It refuses to
overwrite a different layout. For a fresh Fusion sketch use this Fusion MCP
Python script with `featureType="script"` and `readOnly=false`. Set
`CAT_BIKE_DIR` in Fusion's environment to the checkout path or assign that
path to `repo`. Fusion uses only the standard library and its own API.

```python
def run(_context):
    import os
    import runpy
    from pathlib import Path

    repo = Path(os.environ["CAT_BIKE_DIR"])
    folder = repo / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton"
    model = runpy.run_path(str(folder / "build_skeleton_v2.py"))
    target = model["OUTPUT"]
    if target.exists():
        target = target.with_name("cat-head-skeleton-v2-rebuilt.f3d")
    model["run"](_context, output=target)
```

Existing archives are protected from overwrite. The first live sketch
received the offset planes during testing. The builder places the planes
first and performs the same dimension replacements and live checks.

[bed]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/source/create_right_upper_as_printed_10mm_brim_layout_v1.py
[fit]: ../../hardware/mechanical/CAT_HEAD_MOUNT_AND_SHELL_PHYSICAL_FIT_REVIEW_2026-07-28.md
