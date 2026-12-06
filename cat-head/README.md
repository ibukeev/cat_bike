# Cat head

[Open the Fusion design](cad/cat-head-v5.f3d) · [Project plan](PLAN.md) · [Bike measurements and field notes](references/bike.md)

![Front, three-quarter and side views of V5. Aqua marks the two eyes and continuous mouth.](references/v5.png)

**Current design** — V5 is a parametric skeleton with three open,
zero-thickness surrounds. The image shows illustrative panels and light.
The printable shell, mount and lighting modules still need to be designed.

**Next decision** — Compare illuminated ears and temples with a version
that also lights the cheeks or forehead. Check the expression, side
visibility and space for rails and whiskers at the intended bike height.

## Open and resize

Download the F3D from the link above, or fetch just the current CAD with
`git lfs pull --include="cat-head/cad/*"` from the repository root.
In Fusion choose **File → Open → Open from my computer**. Open
`cad/cat-head-v5.f3d` and use **Named Views** for front, three-quarter,
eyes, mouth or underside. Hide **Head edges** to inspect the openings.

Under **Modify → Change Parameters**, `headHeight` sets the size from
chin to ear tip. It starts at 330 mm. The minimum eye border
(`eyeRim`, 3 mm) and the mouth border (`mouthRim`, 2 mm) keep their
dimensions as the head changes size. Check hardware and printer fit
again after a size change.

## Work on the design

- [Source and rebuild instructions](source/README.md) recreate the head in a new document.
- [Tests](tests/) cover symmetry, planarity and the openings.
- [Concept reference](references/concept.png) shows the intended appearance.
- Use `out/` for temporary local versions. It is ignored by Git.

Keep one reviewed CAD milestone in `cad/`. Use Git history for earlier
milestones. The [2026 archive](../archive/cat-head-2026/) is optional.
