---
summary: Sliding dovetail joint between two parts, with a lead-in at the open end and a stop at the other
kind: feature (AddA, CutB)
status: untested
---
# Dovetail slide

In use, slid half way together:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

**Use it** for a part that slides on and off without tools: a lid, a removable mount, a module on a base.
**Don't use it** for something that must stay put on its own (see Holding it), that turns, or that moves many times a day: wear is not tested.

## Presets
- `sliding`: moves freely, for a lid or a mount taken off often.
- `snug`: goes in by hand and stays by friction. Don't rely on that friction to carry anything.

The gap is `dovetail_sliding` or `dovetail_snug` from `joint_gap` in `printing/fits.yaml`: **total** play, half on each side, square to the faces.
Both are proven on `joint-gauge` (0.5 and 0.1, PETG Basic), whose joint is 14 mm long. A long snug rail may bind. The angle, corner cut and lead-in come from that gauge, so its result applies here.

## Placing it
Two parts whose faces meet at z = 0: **A** below, **B** above. Insert it with both in the position they have when fully together.

- Origin: in the middle of the joint's width, on the face where the parts meet, at the **open end** of the groove.
- A slides into B along **+Y**. The groove is open at y = 0 and closed at y = `length`, where the rail's end stops.
- Join `AddA` (rail) to A, cut `CutB` (groove) from B. To design only one of the parts, `solid.remove` the other body.
- B's edge must be at y = 0, or the rail can't get in.
- For another direction turn the insert with `axis` and `angle`.

**B needs this much plastic:**

| Where | At least | Default size |
|---|---|---|
| Thickness | `height` + 2 | 5 |
| Beyond y = `length`, in +Y | 2: this is the stop. Without it the rail slides out the other end | 32 long |
| Each side of the groove | 3 from the widest part of the rail | 15 wide |

These are estimates, not tested loads.

## Holding it
The groove guides, the slanted sides stop it lifting out, and the closed end stops it in one direction. **Nothing stops it sliding back out**, apart from friction with `snug`.
The simple way to lock it is a screw across the joint, half way along. It is an M2x10 with a nut: A 5 thick, B 5 thick, default joint size, with the screw's head on top of B:

- `screw-hole`, preset `M2 surface`, at (0, `length`/2, top of B), `thickness` through both parts. Cut **both** A and B with it.
- `nut-trap`, preset `M2`, under A at (0, `length`/2, bottom of A), turned 180 degrees about X. Cut only A.

An M2 hole leaves about 1.5 mm of rail on each side at the default size. For M3 make `width` at least 10. A printed latch (`snap-latch`) could replace the screw later, but
needs its own test print.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `width` | 9 | 7 to 60 | Widest part of the rail, at its top |
| `height` | 3 | 2 to 5 | Rail height above the faces that meet |
| `length` | 30 | 10 to 200 | Rail length, and how far the groove goes in |
| `gap` | preset | 0.1 to 0.5 | Total play |

Keep `width` at least 1.15 x `height` + 3, so 3 mm of rail is left where it meets A. The angle (30 degrees from vertical), the 0.6 corner cut and the lead-in
(0.3 freer per side on both pieces, tapering over 1 mm) are fixed.

With the faces touching, B can lift by the size of `gap` and shift sideways by 0.58 x `gap` each way.

## Print
No supports, no brim. 0.2 mm layers, 3 walls, as the gaps were measured.

| Part | Prints without supports | Avoid |
|---|---|---|
| A, rail | Rail up, or standing on either end | Rail down; lying on its side |
| B, groove | Groove opening up, or standing with the **open end up** | Groove opening on the bed: its roof is a bridge as wide as the joint, and the first layers narrow the opening. Open end down: the stop is then a bridge |

The gauge tests rail up and groove up. Standing prints may fit differently.

## Test print
`test.3mf`: a rail block and a grooved block, 30 mm slide, `sliding`, with the 0.5 gap measured on `joint-gauge`.

1. Slide the rail in at the open end. Good: it finds its way in without aiming, and moves the whole way with one finger.
2. Push it to the stop. Good: the blocks' ends are level, within about 0.3 mm.
3. Pull the blocks apart by hand and wiggle them. Good: they stay together, without cracking.
4. Slide it in and out 20 times. Good: it feels the same at the end.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Pulled apart, the rail.** The two parts are pulled straight apart, evenly along the whole 30 mm. The rail's base is held.

![Pulled apart, the rail](assets/strength.png)

| Filament | faces flat | slide standing up |
|---|---|---|
| PETG Basic | 235 kg, safe **78 kg** (layers part) | 231 kg, safe **77 kg** (plastic yields) |
| PETG Matte | 168 kg, safe **56 kg** (layers part) | 207 kg, safe **69 kg** (plastic yields) |
| PLA Basic | 190 kg, safe **63 kg** (plastic yields) | 187 kg, safe **62 kg** (plastic yields) |
| PLA Translucent | 169 kg, safe **56 kg** (layers part) | 266 kg, safe **89 kg** (plastic yields) |

**Pulled apart, the groove.** The two parts are pulled straight apart, evenly along the whole 30 mm. The top is held, as in a bigger part; 2 mm of plastic above the groove, 5 mm beside it.

![Pulled apart, the groove](assets/strength-2.png)

| Filament | faces flat | slide standing up |
|---|---|---|
| PETG Basic | 90.8 kg, safe **30 kg** (layers part) | 149 kg, safe **50 kg** (plastic yields) |
| PETG Matte | 68.7 kg, safe **23 kg** (layers part) | 137 kg, safe **46 kg** (plastic yields) |
| PLA Basic | 81.7 kg, safe **27 kg** (layers part) | 119 kg, safe **40 kg** (plastic yields) |
| PLA Translucent | 66.9 kg, safe **22 kg** (layers part) | 160 kg, safe **53 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Checked in CAD: gap on all faces, travel over the whole length, the stop, and the lift, for both presets and at both ends of all ranges together.
  Also the screw lock at the default size, and two grooves in one block with one turned on its side.
- Not checked: tilting while only partly in, real strength (the Strength section is a simulation, at the default size), wear, and long rails. A long rail may bend or bind and need a larger gap; the gauge's is 14 mm.
- Standing on end, layer lines run across the slide, and the rail can split off between layers.

## Results
None yet.

## Sources
Shape, lead-in and gap definition: `joint-gauge`. No drawing or outside design.
