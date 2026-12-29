---
summary: Clearance hole for a screw, with its head sunk, countersunk or on the surface. Presets for the screws in hardware/fasteners.yaml
kind: feature (Cut only)
status: untested
---
# Screw hole

In use, cut through the middle: a held part with one screw head sunk and one on the surface. The lower part is simplified: it stands for an insert or a nut:

![assembled](assets/assembled.png)

The test print from below, with the recesses on the bed:

![preview](assets/preview.png)

Cut through the middle of the holes. The two small steps above each recess are the bridging steps:

![cutaway](assets/cutaway.png)

**Use it** for the hole in the part being held. The screw goes into `heatset-boss` or `nut-trap` in the other part.
**Don't use it** as a hole for the screw to cut its own thread in: the screw drops through. To hang something on a wall screw, use `keyhole-mount`.

## Presets
- `M2` `M2.5` `M3`: socket head, sunk 0.2 below the surface.
- `M2 surface` `M2.5 surface` `M3 surface`: plain hole, head sits on top. For thin parts.
- Other heads get a preset when they are added to `hardware/fasteners.yaml`, such as `M4 button` or `M3 countersunk`: see "Adding a screw" in `AGENTS.md`.

**Countersunk:** the cone centres the screw, so holes must line up with less error than with a flat head. It needs no bridging steps
to print face down. Checked in CAD only, never printed.

## Placing it
Origin on the surface the screw goes in from, +Z pointing out towards the screwdriver. There is no `Add`: only cut `Cut`.
Leave at least 1.5 mm of plastic under the head (part thickness - `recess`, and less the cone's depth `cone_h` for countersunk; suggested, not tested). What 1.5 mm holds is under Strength.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `clear_d`, `recess_d` | M2: 2.6, 4.4. M2.5: 3.3, 5.1. M3: 3.6, 6.1 | preset | Hole and head recess diameters, from `printing/fits.yaml` |
| `recess` | head height + 0.2, or 0 | 0 to 9 | Head recess depth |
| `thickness` | 10 | 4 to 60 | How far the hole goes in. Longer than the part is fine: only the target body is cut |
| `bridge` | 0.2, or 0 | 0 to 0.4 | Two small steps above the recess, so it prints face down without supports. Set to the layer height, or to 0 if the recess faces up on the bed: the head then rests on more plastic and holds more, see Strength. Ignored for a countersunk head or with `recess` 0 |
| `cone_angle` | 0 | 0, or 60 to 120 | Countersunk head: full angle of its cone, 90 for metric screws. 0 = flat under the head. Its depth follows `recess_d` and `clear_d` |
| `above` | 1 | 0.5 to 30 | Space cleared above the surface, over the head |
| `lead` | sunk 0.4, on the surface 0.2 | 0 to 1 | 45 degree chamfer at the surface: guides the screw or its head in, and keeps the opening clear when it lies on the bed. Never deeper than `recess`. Ignored for a countersunk head level with the surface: its cone does the same |
| `lead_out` | 0 | 0 to 1 | The same at the far end. Set 0.4 when that side lies on the bed, and `thickness` to the part's real thickness: with a longer one the chamfer misses the part |

**A head on the surface rests around the chamfer**, so keep `lead` small there: 0.2 takes about 18 % of the ledge under an M3 head and 30 % under M2 and M2.5, 0.4 would take 37 % and 63 %. With 0 the whole ledge is left.

`thickness` must be more than `recess + 2*bridge`, or `recess + cone_h` for a countersunk head. Don't edit `cone_h` and `step`: they are worked out. Both ends of the ranges are checked in CAD for each screw size.

## Screw length
Screw length = plastic under the head + how far it goes into the insert or nut. Lengths on hand are in `hardware/fasteners.yaml`.
The shortest M3 is 8 mm.

## Print
No supports, whichever way the recess faces. `test.3mf` has the three socket head presets with the recess on the bed, the harder way. Check that the recesses print
cleanly, and also that the M2.5 screw drops through.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**M3 head pulling on 1.5 mm of plastic, with bridging steps.** The held part is pulled off its screw. It is a block of 20 x 20 mm, 4.7 mm thick, held at its sides, and 1.5 mm of it is left under the sunk head. The steps leave the head little to rest on, and that plastic gives first. **Not simulated:** the screw, what it is screwed into, and the force of tightening it, which comes on top. A thin part can bend before this.

![M3 head pulling on 1.5 mm of plastic, with bridging steps](assets/strength.png)

| Filament | flat, recess up or down | on its side |
|---|---|---|
| PETG Basic | 31.9 kg, safe **11 kg** (plastic yields) | 29.6 kg, safe **9.9 kg** (layers part) |
| PETG Matte | 25.1 kg, safe **8.4 kg** (layers part) | 20.8 kg, safe **6.9 kg** (layers part) |
| PLA Basic | 26.3 kg, safe **8.8 kg** (plastic yields) | 26.3 kg, safe **8.8 kg** (layers part) |
| PLA Translucent | 24.3 kg, safe **8.1 kg** (layers part) | 20.8 kg, safe **6.9 kg** (layers part) |

**M3 head pulling on 1.5 mm of plastic, `bridge` 0.** The held part is pulled off its screw. It is a block of 20 x 20 mm, 4.7 mm thick, held at its sides, and 1.5 mm of it is left under the sunk head. For a recess that faces up on the bed. **Not simulated:** the screw, what it is screwed into, and the force of tightening it, which comes on top. A thin part can bend before this.

![M3 head pulling on 1.5 mm of plastic, `bridge` 0](assets/strength-2.png)

| Filament | flat, recess up or down | on its side |
|---|---|---|
| PETG Basic | 43.4 kg, safe **14 kg** (layers part) | 39.1 kg, safe **13 kg** (plastic yields) |
| PETG Matte | 31.5 kg, safe **11 kg** (layers part) | 28.4 kg, safe **9.5 kg** (layers part) |
| PLA Basic | 36.6 kg, safe **12 kg** (plastic yields) | 33.1 kg, safe **11 kg** (plastic yields) |
| PLA Translucent | 31.2 kg, safe **10 kg** (layers part) | 28.4 kg, safe **9.5 kg** (layers part) |

**M2 head pulling on 1.5 mm of plastic, with bridging steps.** The held part is pulled off its screw. It is a block of 20 x 20 mm, 3.7 mm thick, held at its sides, and 1.5 mm of it is left under the sunk head. The steps leave the head little to rest on, and that plastic gives first. **Not simulated:** the screw, what it is screwed into, and the force of tightening it, which comes on top. A thin part can bend before this.

![M2 head pulling on 1.5 mm of plastic, with bridging steps](assets/strength-3.png)

| Filament | flat, recess up or down | on its side |
|---|---|---|
| PETG Basic | 14.7 kg, safe **4.9 kg** (plastic yields) | 14.5 kg, safe **4.8 kg** (plastic yields) |
| PETG Matte | 13.1 kg, safe **4.4 kg** (plastic yields) | 13.1 kg, safe **4.4 kg** (plastic yields) |
| PLA Basic | 11.9 kg, safe **4 kg** (plastic yields) | 11.8 kg, safe **3.9 kg** (plastic yields) |
| PLA Translucent | 16.4 kg, safe **5.5 kg** (layers part) | 13.7 kg, safe **4.6 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- The M2.5 hole (3.3) is an estimate: 3.1 needed some help. This test print settles it. M4 and larger were never tried.
- The fit gauge had its recesses facing up. Face down is not printed yet.
- The Strength section is a simulation, for M2 and M3 with a flat head only. Not covered: countersunk heads, which also push the plastic apart, and the force of tightening.

## Results
This part: none yet. Its sizes come from `fit-gauge`, printed 2026-12-29 in PETG Basic, 0.2 layers, 3 walls: M2 fell through at 2.6 and M3 at 3.6, and the heads of
M2, M2.5 and M3 sat fully in a recess 0.6 wider than the head.

## Sources
Own design. Screws from `hardware/fasteners.yaml`, clearances from `printing/fits.yaml`.
