---
summary: Pocket that holds an M2, M2.5 or M3 nut, open at the surface or fed from the side
kind: feature (Cut only)
status: untested
---
# Nut trap

In use, cut through the middle: the nut slides in from the side, and the screw comes from below:

![assembled](assets/assembled.png)

The test print from below, with open pockets at the front and side slots behind them:

![preview](assets/preview.png)

Cut through the open pockets:

![cutaway](assets/cutaway.png)

**Use it** instead of a heat-set insert when you want no soldering, or a nut you can take out again. What the plastic holds is simulated, not tested.
**Don't use it** when there is no room for the nut, or its pocket would show: use `heatset-boss`.

## Presets
- `M2` `M2.5` `M3`: pocket open at the surface. The screw comes from the opposite side and pulls the nut in.
- `M2 side` `M2.5 side` `M3 side`: the nut slides in from the side and is held under 2 mm of plastic. The screw can come from either end.

## Placing it
Origin on the surface, on the screw's axis, +Z pointing out. There is no `Add`: only cut `Cut`.
The side slot runs along +X: turn it with `axis` [0,0,1] and `angle`, and set `slot` to at least the distance from the axis to the outside wall.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `flats`, `pocket_h` | preset | preset | Pocket size: nut + 0.2 across the flats (`printing/fits.yaml`) and in height |
| `cover` | 0, or 2 | 0 to 6 | Plastic between the surface and the nut |
| `slot` | 0, or 10 | 0 to 60 | Slot length from the axis |
| `thickness` | 10 | 4 to 60 | How far the screw hole goes in |
| `clear_d` | 2.6, 3.3 or 3.6 | preset | Screw hole for M2, M2.5 or M3, from `printing/fits.yaml` |
| `bridge` | 0.2, or 0 | 0 to 0.4 | Two small steps above an open pocket, so it prints face down. Set to the layer height |
| `lead` | 0.4, or 0 | 0 to 1 | 45 degree chamfer around an open pocket: helps the nut find its way in, and keeps the opening clear on the bed. Ignored with a `cover` or a `slot`: chamfer the slot's mouth in your own part if you want one there |
| `lead_out` | 0 | 0 to 1 | Chamfer at the far end of the screw hole, where the screw comes in. Set `thickness` to the part's real thickness with it |

`thickness` must be more than `cover + pocket_h + 2*bridge`. A covered pocket needs a `slot`, or the nut can't get in.
Both ends of the ranges are checked in CAD for each nut size.

## Print
No supports. Print an open pocket facing the bed or facing up; for facing up, set `bridge` to 0. `test.3mf` has all six presets, with the open pockets on the bed.
Check that each nut pushes in by hand, doesn't turn and comes out again, and that the holes are clear.
The roof of a side slot is a bridge with a hole in it, so that hole may need clearing.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**M3 nut in an open pocket.** The screw pulls the nut against 2 mm of plastic under the pocket. The block, 20 x 20 mm, is held at its sides. **Not simulated:** the nut turning in its pocket when the screw is tightened, the force of tightening itself, and the thread. Any of these may be the real limit.

![M3 nut in an open pocket](assets/strength.png)

| Filament | flat, pocket up or down | on its side |
|---|---|---|
| PETG Basic | 53.6 kg, safe **18 kg** (layers part) | 49.5 kg, safe **16 kg** (layers part) |
| PETG Matte | 40.1 kg, safe **13 kg** (layers part) | 34.8 kg, safe **12 kg** (layers part) |
| PLA Basic | 45.3 kg, safe **15 kg** (plastic yields) | 44.1 kg, safe **15 kg** (layers part) |
| PLA Translucent | 39.1 kg, safe **13 kg** (layers part) | 34.9 kg, safe **12 kg** (layers part) |

**M3 nut under the cover of a side slot.** The screw comes from the side of the surface and pulls the nut against the 2 mm cover. The block is held at its bottom. **Not simulated:** the nut turning in its pocket when the screw is tightened, the force of tightening itself, and the thread. Any of these may be the real limit.

![M3 nut under the cover of a side slot](assets/strength-2.png)

| Filament | flat, slot sideways | on its side |
|---|---|---|
| PETG Basic | 41.8 kg, safe **14 kg** (plastic yields) | 36.2 kg, safe **12 kg** (layers part) |
| PETG Matte | 31 kg, safe **10 kg** (layers part) | 26.7 kg, safe **8.9 kg** (layers part) |
| PLA Basic | 34.5 kg, safe **11 kg** (plastic yields) | 32.3 kg, safe **11 kg** (layers part) |
| PLA Translucent | 30.6 kg, safe **10 kg** (layers part) | 26.2 kg, safe **8.7 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- The pocket's 0.2 is an estimate. In `joint-gauge` a flat tab was snug at 0.2, but a round peg only at 0.4.
- The M2.5 screw hole (3.3) is an estimate too. M2 and M3 are proven in `fit-gauge`, not in this part.
- The Strength section is a simulation, for M3 with 2 mm of plastic only. M2 and M2.5 hold less. The nut turning in its pocket is not calculated.

## Results
None yet.

## Sources
Own design. Nuts from `hardware/fasteners.yaml` (ISO 4032 sizes, not measured), clearances from `printing/fits.yaml`.
