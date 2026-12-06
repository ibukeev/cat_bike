---
name: cat-head-cad-change-control
description: Plan, model or review cat-head geometry and assembly in Autodesk Fusion. Show how mating parts fit, move, carry load and transmit light. Use the separate legacy procedure for changes to retained FreeCAD or Blender assemblies and print packages.
---

# Cat-head CAD reviews

## Choose the workstream

- For the new Fusion head, start with the [current head](../../../cat-head/README.md), [plan](../../../cat-head/PLAN.md) and [rebuild checkpoint](../../../cat-head/source/README.md). For a plan or critique, leave geometry untouched.
- Skip the archive in ordinary work. Use the [archive index](../../../archive/cat-head-2026/README.md) to locate a specific old reference. Interpret legacy paths from that archive root or the pre-move revision. For a change to retained assemblies, old releases or their validation tooling, read [Legacy FreeCAD change control](references/legacy-freecad.md) and [project constraints](references/project-constraints.md). Those rules and existing holds still apply to those assets, even if imported into Fusion. Treat old parts used for comparison as read-only. A historical dimension or approval does not authorize a new design.
- Use the local Autodesk Fusion MCP connection for live Fusion work. Legacy FreeCAD tools are only needed for legacy tasks. Neither connection is required for planning. Never execute embedded scripts from an imported file.

## Understand the assembly before changing it

1. Identify the current file, component and revision. When connected, check the active document before editing. Preserve user edits and a recoverable last-good version. If live CAD is unavailable, label any offline study and say what could not be inspected.
2. Name the physical question. Find the actual mating faces, edge IDs or named datums and inspect both parts together. Use model coordinates and units for measurements. If the location is ambiguous, show the alternatives and ask only for the missing decision.
3. Show the smallest view that explains the fit. Keep recognizable neighbors visible. Rotate the assembly, section a hidden joint or show the path of insertion. Trace what touches, carries load, blocks light or has to come out first. Label stand-ins, hidden parts and untested assumptions.

## Iterate in Fusion

- Keep one working assembly. Revise mating features together and correct them in the same session. Within the agreed scope, bring the user decisions about appearance, assembly or function. Handle routine CAD selections and corrections yourself. Try one representative joint before repeating it. Mirror shared geometry about the head center plane and inspect each side's actual hardware and cable access.
- Keep the approved silhouette, flat base and intended openings visible through changes. Drive shape with `headHeight`. Keep stock sizes, fasteners, wall and rib sections and clearances in real millimeters. Recheck affected fits and print boundaries after resizing.
- Compare the result from the same viewpoint. If it looks wrong, inspect the location and revise it. Use local measurements to answer the question. A zero overlap can still leave parts touching, and a visible feature can be absent from the export.
- Before a slow check, name the failure it could catch and the decision it could change. Run it only if both are clear. Reuse evidence for unchanged features when their dependencies are unchanged. No fixed screenshot pack, new chat or whole-head validation is required per edit.
- After a meaningful change, update the short checkpoint required by [AGENTS.md](../../../AGENTS.md). Use cat-head/out/ for trial exports. Keep only the reviewed CAD milestone in cat-head/cad/. Separate what was seen in CAD, what was measured and what was physically tried.

## Before fabrication or riding

- At a fabrication decision, check the actual exported part and sliced layers for intended connected bodies, missing sockets, isolated tabs, weak joints and bed clearance with brim and supports. Inspect the joint in context. Test an uncertain fit or light path on a small full-size sample.
- Before riding, verify the assembled load path, retention, independent tether, steering, lamp and wiring clearance. Use the relevant [physical checks](../../../cat-head/references/bike.md#failures-worth-preventing) and record unresolved failures.
- Keep reviews distinct from permission to fabricate, modify frozen assets or publish. Advance only within the user's requested scope.
