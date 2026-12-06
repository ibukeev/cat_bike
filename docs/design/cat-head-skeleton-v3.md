# Cat-head skeleton V3 · flat base

December 6, 2026. The rider approved flattening the V2 underside and
keeping its seam as an optional print split. Use the 330 mm trial size.
The baseline is the [V2 skeleton](cat-head-skeleton-v2.md#shared-underside-plane).
Keep both previous archives, all hardware and print packages unchanged.

## Shape contract

Use the V2 front edge P005–P035 and rear edge P072–P060 to define the
bed plane. Move only P031 and P057 along the intersection of their
existing jaw and lower rear planes until they meet the bed plane. The
approved displacement at P031 is approximately (−1.212, −0.534, −1.701)
mm at 330 mm height. The X sign reverses at P057. Retain all edges, all
other coordinates, reflection symmetry about X = 0 and the existing
`headHeight` control. P031–P057 is an optional division on the flat base.

Test the six base corners for coplanarity and require every other corner
above the bed. Check every facet, rim and edge at the V2 numerical
tolerance of 0.0001 mm. Check both the whole footprint and the separate
outlines on the recorded 250 × 210 mm bed. Assume a 10 mm brim and a
minimum 10 mm gap to the bed boundary on all sides. Thickness, joinery,
materials and final print layout remain open.

## Results before export

Both V3 sketches were fully constrained in Fusion 2707.1.23. The 133
straight spans share 62 corners. Only P031 and P057 moved, by 2.156 mm
each at 330 mm. The ear tips, eyes, rear opening and overall dimensions
are unchanged. Ten V1–V3 tests passed, including rejection of the bent
V2 base and a synthetic point below the bed. No intersecting facets
were detected.

The live checks recomputed the design at 190, 220, 400 and 330 mm.
Worst distance of any base corner from the plane through P035, P005
and P072 was below 0.000001 mm. The nearest non-base corner is 24.517 mm
above that plane at 330 mm. All corners, shared endpoints, facet planes,
paired positions, linked projections and timeline items passed. V2's
1.45 mm seam gap is gone. The optional divider was tested in both states
and returned to construction geometry.

| Local file | SHA-256 |
| --- | --- |
| V2 local archive | `9A92F569CE7042E7BCE79545B032832C2C113F41B7F705DB32D2C37E4A3DC6C4` |
| V2 local layout | `716482E60371D27A9FD0C5F9F698615841565DAF4A0DBFD4E8E4C2A14ADA54B4` |
| V3 builder | `A0B2960608C6E09069359DEAA06C198049C272A8AF07A27B08A166DBD044A305` |
| V3 local archive | `73118CBD10D49DB0A8CDC2F1FD910FE5FE7F46EFAD21B9569B3F5DCD6C24C19F` |

## Review in Fusion

**Cat Head – V3 Flat Base** is active in the side view with the base level.
The local snapshot is `out/cat-head-skeleton-v3.f3d` under the
[sketch directory][source]. To reopen it use **File → Open → Open from
my computer**. Both previous F3D hashes were unchanged. All 30 archive
entries passed size and checksum checks. The named views, linked sketch
and parameter names were also found in the archive. The four-size test
used the live Fusion document.

- Under **Named Views**, choose **Bed level** or **Base from below**.
  The print plane slopes relative to the original horizontal plane when
  the head is upright. These views line up with the print plane.
- **Sketches → Head edges** shows the unchanged set of connections.
  The two base facets now share a straight seam with no bend.
- To inspect just the base, hide **Head edges** and show **Base footprint -
  optional split**. This linked sketch is hidden by default. Its six edges
  enclose one profile. Edit it, select the dashed divider and press
  [**X**][shortcut] to make two profiles. Toggle it again to return to one.
  The model contains no solids. Neither mode makes a cut or adds joint clearance.
- Change `headHeight` under **Modify → Change Parameters** to resize both sketches.
  For a static comparison of the underside and bed-level views see
  `out/cat-head-v3-base.png` at the repository root.

## Print planning and next checks

At 330 mm the minimum edge clearances after a 10 mm brim are shown
below. Each footprint was centered and rotated individually in 0.1°
increments. The one-piece layout misses the project's 10 mm target.

| Outline | Flat bounding box at sampled angle | Clearance |
| --- | ---: | ---: |
| Combined | 211.51 × 171.51 mm | 9.24 mm |
| Large front trapezoid | 172.89 × 152.49 mm | 18.75 mm |
| Short rear trapezoid | 146.78 × 106.80 mm | 41.60 mm |

Use the split as the working print option at 330 mm. Check first-layer
contact, support and brim clearance on actual sliced parts after adding
thickness and joints. Dry-fit both pieces on a flat surface to check
rocking or a gap at the seam. No print package or physical fit is approved.

## Regenerate

Run these commands in the checkout with Python and NumPy.

```sh
python -B -m unittest discover -s tests/automated -p "test_cat_head*skelet*.py"
python -B hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/optimize_skeleton.py
```

The second command validates or creates the V2 input layout. With
`CAT_BIKE_DIR` set to the checkout root in Fusion's environment, run
the following via Fusion MCP as a Python script with `readOnly=false`.
The builder derives V3 from V2 in memory. It always creates a separate
document and refuses to overwrite an archive.

```python
def run(_context):
    import os
    import runpy
    from pathlib import Path

    repo = Path(os.environ["CAT_BIKE_DIR"])
    folder = repo / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton"
    model = runpy.run_path(str(folder / "build_skeleton_v3.py"))
    target = model["OUTPUT"]
    if target.exists():
        target = target.with_name("cat-head-skeleton-v3-rebuilt.f3d")
    model["run"](_context, output=target)
```

[source]: ../../hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/
[shortcut]: https://help.autodesk.com/cloudhelp/ENU/Fusion-GetStarted/files/GUID-F0491540-0324-470A-B651-2238D0EFAC30.htm
