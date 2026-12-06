# V4 eye opening review

December 6, 2026. The rider asked to define the eyes using the original
concept. The [V3 flat-base skeleton](cat-head-skeleton-v3.md) stays
unchanged. This revision is for reviewing the openings. It does not
integrate eye hardware, change the retained CAD releases, or authorize printing.

## Shape and constraints

The [concept brief][brief] names the [copper head][style] and [front
reference sheet][sheet] as the visual references. The [geometric
drawing][drawing] and [midsize model][midsize] also show an eye rising
outward to a point, with four straight sides. The concept has a dark
border, an uninterrupted aqua light and no pupil.

The [earlier generator][generator] identifies the original eye quads as
placeholders. Use the two corrected front polygons in [the role table][roles]
with the [original front projection][projection]. Align corresponding
corners, reflect about X = 0 and average the traces. Preserve all four
edge angles, adapting translation and scale to the planar V3 sockets.

- Keep all 62 head corners and 133 edges, including the flat base seam.
- Use only the existing right P015–P017–P016–P019 and left
  P044–P046–P045–P048 boundaries. The source uses positive X for right.
- The trial height is 330 mm. Allow 3 mm minimum in-plane distance
  between aperture and socket outline, adjustable independently of height.
  This is a design choice. It specifies neither material thickness nor
  clearance for a lens.
- Require one closed four-sided inner loop per side, no material across
  the opening, symmetry and unchanged V3 dimensions within 0.0001 mm.
  Check full-height and reduced-height poses and an independent rim edit.
  Review the front, oblique and side views before choosing a physical
  surround, diffuser or LED carrier.

## V4 shape check

Each eye has one planar surround surface with a four-edge outer loop
and a four-edge inner loop. There is no face across the inner loop.
Both sketches are linked to the socket corners. The 3 mm trial rim
stays fixed as the head scales. The inner corner is lower than the
outer tip. The bottom outer corner turns inward and upward, leaving
a larger opaque cheek area below it.

Using the unadjusted average of the old annotations would put the
outer tip 0.20 mm beyond the upper socket edge. At 330 mm the fitted
eye preserves 89.90% of the averaged trace's linear size and all its
edge angles. It measures **60.61 × 45.82 mm** in front projection.
The actual open area in the eye plane is **1385.71 mm² per eye**.
This is an angular opening inside the old quad. The minimum 3 mm
border does not imply a uniform width on every side.

All 13 tests passed. Independent tests checked the largest feasible
uniform scale for the annotated shape, planar containment, matching
left and right boundaries and no intersecting edge strips. Fusion
2707.1.23 confirmed the four straight inner and outer edges, a planar
face with two loops, an open center, face area and rim spacing. The
isolated right-side check passed before the second opening was drawn.
At 190, 220, 330 and 400 mm height with a 3 mm rim, and at 330 mm
with 2 and 4 mm rims, the greatest left/right deviation in the Fusion
model was below 0.000001 mm. All V3 nodes and spans, base contact
and linked footprint were checked. All four sketches were fully
constrained. The default base footprint remains one profile with
the optional split. No physical parts were changed.

| Local file | SHA-256 |
| --- | --- |
| V3 F3D | `73118CBD10D49DB0A8CDC2F1FD910FE5FE7F46EFAD21B9569B3F5DCD6C24C19F` |
| Gate 1 role table | `3C15A5BCD979B70D0250EBABDB784A5EFC0A6AE297CC82873FBC19198F3BEBD1` |
| Eye fit script | `647B9D49FD3DDA75E9140301C916D93553A5BA147B92685FF6596D1824C25EAF` |
| Fusion V4 builder | `8F74C6164EFC8EB99FEAAD2B223FAEB4FFCB22A1E4496AA5E1D785E6FA30EE95` |
| V4 F3D | `9BBDA2AFC49D2B38152EB9C685E260E91B21D35FA7BE94AF3D0E7C0BE95202BE` |

## Review files

The local archive is `out/cat-head-skeleton-v4.f3d` under the
[sketch directory][source]. All 31 archive entries passed length and
checksum checks. The view, sketch, surface and control names were
present. The parametric checks used the live Fusion document.
V1–V3 archive hashes were unchanged.

- In **Cat Head – V4 Concept Eyes**, open **Named Views** and choose
  **Face front**, **Face three-quarter** or **Eyes close-up**.
- The front wireframe shows rear lines through the openings. Hide
  **Sketches → Head edges** to inspect the two surrounds in isolation.
  Their driving sketches are hidden. Each body is a zero-thickness
  surface. The middle of each surface is empty.
- Under **Modify → Change Parameters**, adjust `eyeRim` or `headHeight`.
  At 330 mm, changing the rim from 3 to 2 mm enlarges each opening
  from 1386 to 1505 mm². A 4 mm rim gives 1271 mm². Keep edits within
  the tested range. Thickness, edge strength and lens retention remain open.
- The three views in `out/cat-head-v4-eyes.png` at the checkout root
  show illustrative copper and aqua. The other facets and the virtual
  eye fill are for viewing the silhouette. They add no geometry to Fusion.

## Regenerate and review

Run `python -B -m unittest discover -s tests/automated -p "test_cat_head*skelet*.py"`
from the checkout with NumPy. If the V2 layout or V3 local archive is
absent, follow the [V3 regeneration instructions](cat-head-skeleton-v3.md#regenerate).
Then run this Python via Fusion MCP as a script with `readOnly=false`.
Set `CAT_BIKE_DIR` to the checkout root in Fusion's environment.

```python
def run(_context):
    import os
    import runpy
    from pathlib import Path

    repo = Path(os.environ["CAT_BIKE_DIR"])
    folder = repo / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton"
    model = runpy.run_path(str(folder / "build_skeleton_v4.py"))
    target = model["OUT"]
    if target.exists():
        target = target.with_name("cat-head-skeleton-v4-rebuilt.f3d")
    model["run"](_context, output=target)
```

The builder opens a separate copy of the V3 archive, validates it against
the V3 layout and exports to a new local file. Generated files stay out
of Git. No cloud save or print export is required.

**Next physical review.** Compare the expression at full scale from
straight ahead and from the side. Hold a flat paper mask over one
backlit diffuser. Check apparent brightness at riding distance before
choosing a border width. Once thickness is designed, check the sharp
tips, lens access, LED clearance and the old bezel separation issue.
Do not assume the earlier eye parts fit these openings.

[source]: ../../hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/
[brief]: design-proposal.md
[style]: ../../assets/references/cat-head/cat-head-reference-v3.png
[sheet]: ../../assets/references/cat-head/cat-head-reference-v4.png
[drawing]: ../../assets/references/cat-head/Gemini_Generated_Image_orxfnrorxfnrorxf.png
[midsize]: ../../hardware/mechanical/fabrication/3d-print/cat-head-midsize-bm-2026/releases/mouth-rev113/rev113-front-final-head-and-one-piece-mouth.png
[generator]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/source/generate_gate1_master.py#L629
[roles]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/config/gate1-panel-roles.json
[projection]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/source/generate_gate4_assembly_review.py
