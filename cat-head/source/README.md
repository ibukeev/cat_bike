# Rebuild the Fusion skeleton

Open the [reviewed file](../cad/cat-head-v5.f3d) for ordinary edits.
To recreate V5 from scratch, use these three files together.

- [layout.json](layout.json) holds the 330 mm reference corners, their
  mirror partners, named facet loops and averaged eye outline.
- [model.py](model.py) calculates the eye and mouth borders and base plane.
- [build.py](build.py) creates a new Fusion document with constrained
  edges, three open surrounds, an optional base split and six named views.

The builder uses Fusion's Python API and the standard library. From any
checkout, run the following as a Fusion Python script or through Fusion
MCP. Set `CAT_BIKE_DIR` to the repository folder in Fusion's environment,
or replace the `Path(...)` expression with that folder's path.

```python
def run(_context):
    import os
    import runpy
    from pathlib import Path

    repo = Path(os.environ["CAT_BIKE_DIR"])
    builder = runpy.run_path(str(repo / "cat-head/source/build.py"))
    builder["run"](_context)
```

The result stays open and is exported locally to
`cat-head/out/cat-head-rebuilt.f3d`. The builder refuses to overwrite
an existing file. For another run, pass a new path with
`builder["run"](_context, output=builder["OUT"].with_name("trial.f3d"))`.

Run the geometry checks from the checkout root with Python 3.

```sh
python -B -m unittest discover -s cat-head/tests
```

## V5 checkpoint

The current CAD is the original reviewed Fusion file. Its SHA-256 is
`19526652a6731899c81ef15945ef8aa5d1f5438bb46c6f46e18ba6c142ebd1b3`.
The independent builder recreates its geometry. A fresh Fusion export
can have different bytes and internal IDs.

The cleanup check reopened the original, rebuilt the 62 corners and 134
straight edges, and resized the rebuild to 190, 400 and back to 330 mm.
The base stayed flat. At 330 mm the mouth is open across its center
(774.64 mm²) and both eyes are open (1385.71 mm² each). Keep the lower
lip in the plane of the mouth. Earlier chin facets closed that opening.
Four offline tests also cover 220 mm and independent border changes.

No printable panels or hardware were added. Next, review the proposed
side lighting and bike clearances in the [plan](../PLAN.md).
