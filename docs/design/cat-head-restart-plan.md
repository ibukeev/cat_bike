# Cat-head restart notes

Use the [project plan](cat-head-project-plan.md) for the current sequence
and the [Fusion skill](../../.agents/skills/cat-head-cad-change-control/SKILL.md)
for design reviews. These notes keep the original references, field
feedback and fit tests available as needed.

December 6, 2026 · Fusion skeleton V5 review

The current [V5 mouth review](cat-head-skeleton-v5.md) restores one
continuous opening with an adjustable border. It preserves the
[V4 concept eyes](cat-head-skeleton-v4.md) that the rider liked.
The [V3 flat base](cat-head-skeleton-v3.md) includes the approved underside
adjustment, optional split and bed checks.
The [V2 facet review](cat-head-skeleton-v2.md) records the earlier shape
comparison and the bend that V3 removes.
The V1 trial and field observations remain below.

**Agreed direction.** Keep the overall faceted silhouette and begin a new parametric edge skeleton from scratch. Head height is adjustable. More facets must let light from inside the head show through.

The rider confirms the aluminum is still stock. Nothing has been cut
or drilled. The summer workflow spent too long on checks that explained
little about fit in 3D. In Fusion, show mating parts together and explain
the decision a slow check could change before running it.

## Burning Man field feedback

The rider reported the following about the 190 mm head installed on the bike. [Midsize build][midsize]

- Zip ties alone held the head adequately.
- The entire 190 mm head was printed in PETG. The rider saw no deformation at Burning Man.
- The head looked too small on the bike for the desired dramatic effect.
- Most of the visible light came through the eyes and mouth, with a little on the sides. Too few openings and whiskers left much of the head dark.
- The rider found the evenness of the light in the eyes and mouth mostly acceptable. Prioritize lighting more of the head.

**Proposed design response.** Compare larger silhouettes on the bike. Mark the extra illuminated facets and whisker attachment points before choosing rib locations and thicknesses. Check for shadows from ribs behind each opening. Reassess mounting once the larger head's size and weight are known.

**Material choice for the rebuild.** Try PETG first for the frame and panels. ASA is optional. Use the earlier ASA checklist as a reference for fit and load tests. [Earlier release checklist][physical-release]

## Shape reference for the new skeleton

Use the **220 mm accepted panel surface** as the shape reference for a fresh Fusion design. Its vertex positions and labeled facet boundaries also supplied the 330 mm master. Start with shared points and straight lines in 3D. Deciding which lines need physical ribs, and how thick those ribs should be, comes after the shape review. [Surface coordinates][surface] · [Panel and node IDs][panels] · [Original scaling method][scale]

### Checks on the reference

- The surface has 67 unique corners and 115 triangles grouped into 88 named facets. Matching the panel IDs and corner order to the OBJ gives the same 67 positions as the frozen node table. [Nodes][nodes] · [Panel edges][panel-edges]
- Of 188 distinct triangle edges, 27 divide a single named facet. Keep those diagonals as optional construction guides. Several facets bend across the diagonal, especially near the muzzle. Preserve the triangle data for later panel design.
- Among the other 161 edges, P002–P034 runs exactly through P059. Use P002–P059 and P059–P034 once each. This gives **160 spans in one connected network**. Trace the two eye rims from the existing corner IDs. Keep the small centerline offsets for the first comparison. [Eye outlines][eye-outlines]
- The original wireframe notes report 72 nodes and 166 rods. The retained CSVs contain 69 nodes and 162 rods, including six spokes to two extra points at the eyes. The accepted panel boundaries give us a direct record of the visible facet layout. [Wireframe notes][wire-notes] · [Rod table][rods]

## Fusion skeleton V1 checkpoint

**Open the CAD.** In Fusion choose **File → Open → Open from my computer**. The local export is `hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/out/cat-head-skeleton-v1.f3d`. It opens at **330 mm** as a size trial. This archive is a snapshot. Export a new revision to keep subsequent edits locally. The generated `out/` directory is excluded from Git. [Rebuild script][skeleton] · [Reference checks][skeleton-tests]

**Resize.** Under **Modify → Change Parameters**, edit the favorite `headHeight` to a positive length. It measures from the lowest chin point to the highest ear tip. In the reference frame X runs across the face, Y runs rearward, and Z points up. Source coordinates in millimeters become `(x, y + 66.884, z + 110) × headHeight / 220`. Keep future rib thicknesses, fastener sizes and clearances independent of height.

**Inspect.** Under **Sketches**, `Head edges` contains all 160 spans. Edges that meet at a corner share one sketch point with its source ID. Switch on `Facet diagonals` to see 27 linked construction lines. The sketches have no thickness. The wireframe shows the back through the face. No physical ribs, openings, whiskers or mount have been assigned. Existing FreeCAD assemblies are untouched.

Measured bounds of the new skeleton, excluding any future fittings or panels, are below.

| Height | Width | Depth |
| ---: | ---: | ---: |
| 190 mm | 174.9 mm | 155.1 mm |
| 220 mm | 202.6 mm | 179.6 mm |
| 330 mm | 303.8 mm | 269.3 mm |
| 400 mm | 368.3 mm | 326.5 mm |

**Validation.** Both automated tests passed. All 67 reference positions match the independent node table, the graph is connected, and both four-sided eye rims are open. Fusion recomputed at 190, 220 and 330 mm. The local archive reopened at 330 mm with 201 dimensions driven by `headHeight`. Editing the reopened copy to 190, 400 and 190 mm updated the points and guides automatically. At each step both sketches were fully constrained and healthy, all endpoint pairs matched, and the maximum corner error was below 0.000001 mm. Checked front, side, top, rear and three-quarter views. The 190 mm comparison tab shows the new skeleton at the old height. Only the 330 mm archive was exported.

**Rejected method.** A Scale feature reported no error while the trial sketch points stayed still. The finished sketch uses three distances from each shared corner to the origin planes. These dimensions must be added with sketch computation enabled.

**Next physical review.** Compare the 190 and 330 mm outlines on the bike, checking the rider's view, steering, cables and fork lamp. Mark where light should show from the front and side before assigning structural ribs. The final size, stiffness, mounting and printability remain untested.

### Regenerate

Run `python tests/automated/test_cat_head_parametric_skeleton.py` from the repository root. Then run the following Python via Fusion MCP with `featureType="script"` and `readOnly=false`. Set `CAT_BIKE_DIR` in Fusion's environment to the checkout root or supply the root as `repo` in this script. A new design opens and a fresh local archive is exported. An existing archive is never overwritten.

```python
def run(_context):
    import os
    import runpy
    from pathlib import Path

    repo = Path(os.environ["CAT_BIKE_DIR"])
    script = repo / "hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/build_skeleton.py"
    model = runpy.run_path(str(script))
    target = model["OUTPUT"]
    if target.exists():
        target = target.with_name("cat-head-skeleton-v1-rebuilt.f3d")
    model["run"](_context, output=target)
```

## What survived

| Reference | What we can use it for |
| --- | --- |
| 100 mm single-shell and modular prototypes | Judge the faceted silhouette, visible seams, and assembly order. The scaled holes and walls need full-size samples for fastener and strength tests. [Tiny prototypes][tiny] |
| 190 mm Rev112 head and Rev113 one-piece mouth | Inspect the two eye panes, mouth, rear zip-tie paths, and how they were serviced. Two head slicer profiles survive. Identifying the actual job, any hand fitting, and event wear would tell us which details to reuse. [Build files and profiles][midsize] |
| Full-size V6, V5, and V2 | V6 is the latest working assembly. V5 preserves the right socket/root reference. V2 contains the editable sources for the retained lower prints. Blender V10 records the exterior, ear-fit V3 records the accepted fit shape, and rear-cassette V5 identifies which facets belong to the cover. V34 is older recovery context. [Working and frozen files][index] |
| Full-size manual parts | Keep the user's left-lower master, manually edited right-lower connector, and bilateral V3 eye release available for comparison. The eye package preserves the carrier, lens, and removable LED plate as separate parts. [Selected print set][parts] |

The three working FCStd files match the September hash inventory. The August notes describe the V8 right-socket recovery as unsaved at that time. The retained V6 contains the shape, hidden and labelled for review. An earlier right-top print stopped over the missing socket. Check which features actually reach the printed part when reviewing a future mount. [Retained hashes][hashes] · [Socket recovery record][socket] · [September checkpoint][checkpoint]

## Defects to design against

The physical-fit record contains 29 findings and 39 acceptance tests. Use its IDs to record results against the exact part and print job. The August closure matrix also identifies which fixes reached digital or visual review. [Physical findings and test definitions][fit] · [Prior results][matrix]

| Area and findings | What happened | What closes it on the rebuild |
| --- | --- | --- |
| Bike mount and rear cover · F-01–06 | Rails met shell material, the rear base needed cutting, bolt access was cramped, and small flanges carried load. The fork light sits in the steering envelope. | Insert and remove the actual rails and rear assembly along their full paths. Reach every fastener with its washer, nut, and tool. Sweep steering and cables with the lamp fitted and check the beam. A-01–06, A-38–39. |
| Ears and under-ear inserts · F-07–14, F-22 | Corners and the lower center bound up. Clamping moved the insert out of plane. The outer ear flapped and opposing pins met. | Hand-seat the insert flush before tightening. Test separated, accessible retention points and the complementary round-hole/slot joint. Remove the ear and insert in order, then check the outer tip under hand load. A-07–12, A-18, A-27. |
| Center, nose, and side glow panels · F-15–18 | Skirts hit reinforcing ribs. Top-only retention let the center flap. A narrow connector broke during installation. | Keep useful light-blocking skirts. Put the center's third fixing at the lower nose-side owner and give the front and side panels two separated roots into the panel body. Test installation, stiffness, and tool reach on one side. A-13–17, A-19–22. |
| Eyes · F-19–21, F-23–24, F-28 | The bucket hit the shell, a frame printed as a loose island, the bezel separated, and thin tabs flexed. A V2 carrier corner touched the shell in CAD even though their overlap volume was zero. | Use the bilateral V3 release as the component reference. Verify positive clearance through insertion and removal, continuous layers from bezel to chamber, upper/lower retention, and rear-plate access with wiring installed. A-23–26, A-28–32. [Measured corner correction][eye] |
| Shells, seams, and print bed · F-25–27, F-29 | Reinforcement broke through visible facets and collided across seams. The retained 0.25 mm lower meshes have 27 connected shells on the right and 16 on the left. The right slicer handoff reported eight automatic repairs. | Assign ribs to one side of each seam, close the whole shell by hand, preserve the exterior and mirror-panel landing faces, and verify one connected body per intended structural print. Check actual first-layer extrusion with brim and supports for **10 mm clear on every XY side**. A-33–37. [Lower mesh records][lower] · [Right-upper layout trial][brim] |

## CAD tools on Windows

Use Fusion through MCP for the new skeleton trial. A successful trial means a height edit updates the connected geometry in the document. Keep FreeCAD available for inspecting the earlier native assemblies and PrusaSlicer for comparing historical print jobs. The earlier automation uses a Linux-specific runtime and has its own review workflow. [Runtime record][runtime] · [Earlier CAD workflow][workflow]

## Fit tests and historical design targets

Use these by topic when relevant. The project plan above sets the build
order. Earlier component dimensions and materials are reference values.

1. **Choose the bike envelope.** Use the installed-head feedback and a front and side mock-up at both steering stops. The previous full-size brief specified a frame-fixed, no-weld mount, the existing fork lamp and 30 × 90 mm boss spacing. Its mass target was 1.2 kg excluding the bike-side clamp, with redesign above 1.5 kg. [Fit record][fit] · [Original brief][brief]
2. **Decide how to build the edges.** Identify load-bearing ribs, panel seams and openings on the reviewed skeleton. Test a long PETG rib bordering a light opening, its junction and its mating panel at the intended size and thickness. Check for sag, joint movement and changes in panel fit under sustained load in the heat. Use the result to choose the section thickness and material for that part.
3. **Check the mount against the chosen size.** If reusing the measured 19 × 19 × 2 mm tube and V0.5-M2 21 mm socket, keep their real dimensions. Review the V0.6 wider-plate proposal and the removable rear cover. Prove socket fit and the complete installation path on a sample and a mock-up. [Shared interface][interface] · [V0.6 proposal][plate]
4. **Test real mating parts.** Inspect an eye, an ear/under-ear insert and a glow panel with their neighbors visible. Adjust both sides of a joint together. Test insertion, fastening, light leaks and removal in the intended print orientation before repeating the detail. Preserve the hand-edited lower masters when comparing sides. [Issue matrix][matrix] · [Manual masters][parts]
5. **Reconcile lighting before fixing holes in the cheeks.** The electrical plan calls for seven lit whiskers per side, 14 glow facets, and 52 physical pixels. The later bench carrier has eight fiber positions per cheek, and the mechanical plan groups 20 facets into nine windows. Match actual window IDs, active fibers, and wiring to the selected exterior. Bench-test one cheek, one eye, and one representative window with the real LEDs and diffusers. Check night appearance, hotspots, cable bend, and access through the rear opening. [Lighting plan][light] · [Carrier prototype][carrier] · [Mechanical brief][brief]
6. **Qualify the assembled head.** Dry-assemble both sides, remove the cover and one eye with the wiring in place, and weigh the complete head. Use the saved printer profile to inspect layers and supports. Before riding, run the documented mount/tether, heat, vibration, lighting, steering, and progressive ride checks. Save the exact CAD/3MF, material and profile, measurements, photos, and failures alongside each milestone so the next session can resume on either OS. [Physical release checklist][physical-release] · [Lighting checks][light-tests]

[skeleton]: ../../hardware/mechanical/fabrication/templates/cat-head-parametric-skeleton/build_skeleton.py
[skeleton-tests]: ../../tests/automated/test_cat_head_parametric_skeleton.py
[surface]: ../../hardware/mechanical/fabrication/templates/cat-head-cardboard-fabrication-v1/assembly/accepted-panels-3d.obj
[panels]: ../../hardware/mechanical/fabrication/templates/cat-head-cardboard-fabrication-v1/data/cardboard_panels.csv
[panel-edges]: ../../hardware/mechanical/fabrication/templates/cat-head-cardboard-fabrication-v1/data/panel_edge_matching.csv
[scale]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/source/generate_gate1_master.py
[nodes]: ../../hardware/mechanical/fabrication/templates/cat-head-wireframe-prototype/versions/v1-shape-approved-cardboard-prototype/data/gemini_3d_plus_symmetry_nodes.csv
[rods]: ../../hardware/mechanical/fabrication/templates/cat-head-wireframe-prototype/versions/v1-shape-approved-cardboard-prototype/data/gemini_3d_plus_symmetry_rods.csv
[eye-outlines]: ../../hardware/mechanical/fabrication/templates/cat-head-wireframe-prototype/versions/v1-shape-approved-cardboard-prototype/panel-candidates/eye_insert_panels.csv
[wire-notes]: cat-head-verified-rods-plan.md
[checkpoint]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/REBUILD_CHECKPOINT_2026-09-10.md
[midsize]: ../../hardware/mechanical/fabrication/3d-print/cat-head-midsize-bm-2026/README.md
[tiny]: ../../hardware/mechanical/fabrication/3d-print/cat-head-tiny-prototypes/README.md
[index]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/README.md
[parts]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/output/FINAL_PRINT_SET/README.md
[hashes]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/RETAINED_FILES.json
[socket]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/REAR_INTERFACE_V06_V8_RIGHT_SOCKET_RECOVERY_CHECKPOINT_2026-08-23.md
[fit]: ../../hardware/mechanical/CAT_HEAD_MOUNT_AND_SHELL_PHYSICAL_FIT_REVIEW_2026-07-28.md
[matrix]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/FEEDBACK_CLOSURE_MATRIX_2026-08-08.md
[eye]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/source/cad-change-control/review-only/right-eye-carrier-corner-clearance-repair-v3/RIGHT_EYE_CARRIER_CORNER_CLEARANCE_REPAIR_V3_CHECKPOINT_2026-08-19.md
[lower]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/working/README.md
[brim]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/output/50-slicer-projects/right-upper-as-printed-10mm-brim-layout-v1/README.md
[runtime]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/source/cad-change-control/v2/freecad-runtime-1.1.3-r20260725-occt-7.8.1.json
[workflow]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/source/cad-change-control/WORKFLOW_V2.md
[brief]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/FABRICATION_PLAN.md
[interface]: ../../hardware/mechanical/interfaces/cat-head-shell-aluminum-interface-v05.json
[plate]: ../../hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/REAR_INTERFACE_V06_WIDER_PLATE_IMPLEMENTATION_CHECKPOINT_2026-08-22.md
[light]: ../../hardware/electrical/leds/cat-head-lighting-development-plan.md
[carrier]: ../../hardware/mechanical/fabrication/3d-print/cat-head-whisker-carrier-v0/README.md
[physical-release]: ../../hardware/mechanical/CAT_HEAD_FINAL_ASA_RELEASE_CHECKLIST_2026-07-28.md
[light-tests]: ../../tests/manual/cat-head-lighting-gates.md
