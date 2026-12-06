# V5 mouth opening review

December 6, 2026. The rider liked the [V4 eyes](cat-head-skeleton-v4.md)
and identified the missing mouth. Preserve V4 and all printed parts.

## Reference and proposed correction

The [role table][roles] assigns **TRI005** and **TRI006** to the mouth.
The [source triangles][panels] share P003–P004. [Rev113][rev113] joined
the old translucent panes as a single piece. V1 drew the triangle boundaries
without carrying over their opening role. V2 combined TRI005/007 and
TRI006/009 into the two chin quads, removing the lower lip on each side.
V3 and V4 retained those quads.

- Restore P004–P013 and P004–P042. Omit P003–P004 so there is no
  divider across the light. The opening tapers to the corners.
- Keep the front projection. At 330 mm, bring P004 forward 7.202 mm
  along Y to meet the plane through P003, P013 and P042. Retain the
  other 61 corners, V4 eyes, six-point flat base and optional split.
- Set a 2 mm trial in-plane border with an independent `mouthRim`
  parameter. One open planar surround is the only new surface. No
  thickness, LED, lens seat, joint or production cut is included.
- Require both eyes and the mouth to be open. Check every original corner,
  edge, facet, border and bed contact against the allowed changes at
  0.0001 mm numerical tolerance. Review in front, angled and profile views.

## Review files and measurements

The local [Fusion archive][cad] opens independently of V4. In **Named
Views**, choose **Mouth close-up** to look squarely at the opening, or
**Face front** and **Face three-quarter** for the expression. Hide
**Sketches → Head edges** to see just the three open surrounds. Under
**Modify → Change Parameters**, change `mouthRim` to adjust the border
in the mouth plane. The [three-view preview][image] uses aqua for light
and copper for the surrounding facets. These fills are illustrative.

At the default 330 mm height, the clear opening measures **68.44 ×
23.13 mm** from the front and spans **68.44 × 27.74 mm** in its own
plane. It has **774.64 mm²** of open area. Each eye retains **1385.71 mm²**
of open area with a 3 mm minimum border. The mouth points downward and
disappears in exact side view. Side lighting remains a separate design task.

## Validation

All 17 skeleton tests passed. The capped reference mesh is connected
with 62 corners, 134 straight edges, planar facets and no intersections.
The mouth tests check the border on every edge and the uninterrupted
center. The actual CAD has no caps. The 2 mm border is a trial width,
independent of head height. Both lips stay centered.

In Fusion the five sketches remained fully constrained at 190, 220,
330 and 400 mm with the default border, and at 330 mm with 1.5 and
3 mm mouth borders. Each surround has one planar face with an empty
inner loop. Both wings and the center of the mouth were checked for
material. Mirrored edges, eye outlines, all corner positions and the
optional base seam passed. The bed plane error stayed below 0.000001 mm.
The controls were restored to their defaults. All 31 archive entries
passed length and checksum checks. The live document was used for
the scale tests. No print or lighting test has been run.

| Local file | SHA-256 |
| --- | --- |
| Input V4 F3D | `9BBDA2AFC49D2B38152EB9C685E260E91B21D35FA7BE94AF3D0E7C0BE95202BE` |
| V5 builder | `5D386CB5C63DCC335FE9A0EA5D20271A8CFABB0F24FEB95079C08F037FBED426` |
| V5 F3D | `19526652A6731899C81EF15945EF8AA5D1F5438BB46C6F46E18BA6C142EBD1B3` |

## Regenerate

Use the [V4 checkpoint](cat-head-skeleton-v4.md) to rebuild the layout
and V4 archive if missing. From the checkout root with NumPy installed run

```sh
python -B -m unittest discover -s tests/automated -p "test_cat_head*skelet*.py"
```

Set `CAT_BIKE_DIR` to this checkout in Fusion's environment. Run this
Python script via Fusion MCP. It imports a separate document and refuses
to overwrite an existing archive.

```python
def run(_context):
    import os
    import runpy
    from pathlib import Path

    repo = Path(os.environ["CAT_BIKE_DIR"])
    folder = repo / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton"
    model = runpy.run_path(str(folder / "build_skeleton_v5.py"))
    target = model["OUT"]
    if target.exists():
        target = target.with_name("cat-head-skeleton-v5-rebuilt.f3d")
    model["run"](_context, output=target)
```

## Next physical check

Backlight a paper mask at the planned angle and bike mounting height.
Check visibility from standing height, straight ahead and off to either
side. Check the pointed ends and lip strength once thickness and retention
are designed. Fit of the Rev113 diffuser is unverified. Keep the old
release intact and do not use this surface study for printing.

[cad]: ../../hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/out/cat-head-skeleton-v5.f3d
[image]: ../../out/cat-head-v5-mouth.png
[roles]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/config/gate1-panel-roles.json
[panels]: ../../hardware/mechanical/fabrication/templates/cat-head-cardboard-fabrication-v1/data/cardboard_panels.csv
[rev113]: ../../hardware/mechanical/fabrication/3d-print/cat-head-midsize-bm-2026/releases/mouth-rev113/CHECKPOINT.md
