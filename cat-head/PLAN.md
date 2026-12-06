# Cat-head project plan

**Next decision** — Which parts of the face and sides should glow, and
how large should the head look on the bike?

The goal is a dramatic head that reads as a cat from the front and
side at night, is light enough to mount, and comes apart for repairs.
The 190 mm PETG head held up at Burning Man, but it looked small and
most of the light came through the eyes and mouth.

## Starting point

[The V5 Fusion skeleton](README.md) defines the shape,
mirrored eyes, continuous mouth and flat base. Its surfaces have no
thickness. Start at **330 mm** and try other heights on the bike.
**PETG** is the first material to try. The aluminum is still uncut stock.

Keep `headHeight` as the size control. Leave skin, ribs, diffuser
thickness, clearances and hardware dimensions in millimeters. Changing
height will require another look at the mount, module space and bed fit.

## Milestones

| Stage | What we make | Decision before moving on |
| --- | --- | --- |
| 1. Shape and light | A rotatable panel layout with day and night views, plus a view inside the head. | Choose a working size, which panels transmit light and where the mount and modules fit. |
| 2. One working section | A full-size cheek and temple sample with a thin opaque skin, a removable light window, one internal rib and a joint to the next section. | Choose skin and diffuser thickness, rib shape and connector style based on stiffness, weight, light and ease of assembly. |
| 3. Bike mount | A rear mounting mock-up with the plate, rails, sockets and removable cover. Start this alongside stage 2. | Choose the plate and rail arrangement once the assembly goes in, fastens securely and comes back out. Check clearance on the bike before cutting metal. |
| 4. Complete printable design | Group neighboring facets into shell sections. Fit the eyes, mouth, ear and side diffusers, whiskers and wiring. | Set the final cuts and print count once the pieces fit the printer and the modules can be installed and serviced. |
| 5. Build and ride checks | The assembled, wired head on the bike. | Check night visibility, weight, mount retention and steering before a gradual riding trial. |

## First Fusion review

Use the same viewpoint to compare two proposed lighting layouts.

- **A** lights the eyes, mouth, inner ears and both temples. The eye
  surrounds and whisker attachment points stay opaque.
- **B** adds cheek or forehead light. Look from the side and from
  standing height to see whether the face keeps its expression.

Mark proposed print seams separately from facet edges. V5 has 74 named
regions including openings. Several opaque facets can share one printed
skin. Hide the skin to see the space reserved for the rails, LED modules,
whisker carriers and wiring. Show where each part enters and which way
it comes out. Label approximate parts and simulated light. Leave screw
holes and wall dimensions open at this review.

## Decisions that affect several parts

- **Strength and light.** Preserve the outside planes and add material
  inward. Compare plain and ribbed samples under the same load. Backlight
  the window with the intended LED spacing. Check for shadows, hotspots
  and light leaking at seams. Add ribs only where they reduce flex or
  carry load into the mounting pads.
- **Plate and rails.** At 330 mm the rear opening matches the outline of
  the [narrow plate][interface] at 60 mm top width, 120 mm bottom width
  and 79.66 mm height. The [wider proposal][plate] is 90 mm at the top
  and 160 mm at the bottom. Show how each would seat and which parts
  must pass through the opening. Test a socket on the actual 19 × 19 ×
  2 mm tube. Carry the load through the permanent shell, leaving the
  rear cover removable. Check tool, cable and fork-lamp clearance.
- **Seams and connectors.** Give each seam rib one owner. Separate
  alignment from clamping and spread fasteners far enough to prevent
  flapping. Keep the [optional base split](references/bike.md).
  At 330 mm the combined outline leaves only 9.24 mm after a 10 mm
  brim. Check each finished part for print height and 10 mm clear on
  every bed edge with brim and supports.
- **Modules and whiskers.** Try one removable eye diffuser and LED
  carrier, a single mouth diffuser and a removable cheek carrier.
  Compare the [seven lit whiskers per side][light] with the
  [eight-position prototype][carrier] before placing holes. Check
  fiber bends, snagging and access with the rails installed.

## How we decide a part is ready

Use the [Fusion review skill](../.agents/skills/cat-head-cad-change-control/SKILL.md)
to show the fit and resolve local problems together. Before a full print,
inspect the exported parts and layers for missing sockets, disconnected
tabs and weak joints. Before riding, check the loaded mount, independent
tether, heat, vibration and full steering travel with the light and cables
fitted. The [bike notes](references/bike.md) record earlier
failures and physical targets. Only the V5 shape review is complete.
No hardware, print layout or material thickness has been approved.

[interface]: ../archive/cat-head-2026/hardware/mechanical/interfaces/cat-head-shell-aluminum-interface-v05.json
[plate]: ../archive/cat-head-2026/hardware/mechanical/fabrication/3d-print/cat-head-full-size-v1/REAR_INTERFACE_V06_WIDER_PLATE_IMPLEMENTATION_CHECKPOINT_2026-08-22.md
[light]: ../archive/cat-head-2026/hardware/electrical/leds/cat-head-lighting-development-plan.md
[carrier]: ../archive/cat-head-2026/hardware/mechanical/fabrication/3d-print/cat-head-whisker-carrier-v0/README.md
