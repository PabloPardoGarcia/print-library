---
summary: Test plate with a loose peg, tab and dovetail key that settles sliding and snug gaps, and the pocket for 6 x 2 magnets
kind: calibration print
status: proven
---
# Joint gauge

As it prints, with the loose key, tab and peg on the right:

![preview](assets/preview.png)

How the pieces go in: key (half way, from the front), tab, peg, and a magnet in its pocket. Any piece fits any column of its row:

![assembled](assets/assembled.png)

**Use it** once per material, before relying on a printed peg, tab, dovetail or magnet pocket. Nothing gets used up.
**Don't use it** for hinges printed in one piece (`print-in-place-hinge` has its own gaps) or for screws (`fit-gauge`).

## What the numbers mean
The number above a column is the **total** gap: how much bigger the opening is than the piece, on the diameter, width or thickness.
Half of it is on each side. So 0.4 means 0.2 all round. `joint_gap` in `printing/fits.yaml` uses the same definition.

On the dovetail the gap is measured square to each face, also the slanted ones: the groove is the key's shape with every face moved out by
half the gap. The whole gap is in the plate and the loose pieces have the plain size, so one piece tests all five.

## Print
As exported: everything in one go, no supports, no brim. 0.2 mm layers and 3 walls, as in the print below. Use the material and settings of your
real parts. Leave elephant foot, hole and contour compensation as you have them for real parts: the result includes them.

The peg and the key stand on their handles and the tab lies flat, as such joints normally print. The first layers can't touch the test:
the holes and slots are chamfered 0.6 at the bottom, as are the tab's edges, and the grooves and pockets start above the bed.

## Reading it
From front to back: dovetail groove, tab slot, peg hole, magnet pocket (the shallow one with a small hole in it). Hold the plate in your hand and start at
0.5, then work down. Don't force a piece in: note where it stops going.

| Row | Try | `sliding`: smallest column where | `snug`: smallest column where |
|---|---|---|---|
| Dovetail | Slide the key in from the front until 1 mm sticks out | it moves the whole way with one finger | it goes in by hand and stays when the plate is tipped |
| Tab | Push it in to its shoulders | it drops out when turned over | it goes in by hand and stays when turned over |
| Peg | Push it in to its handle | it turns freely and drops out | it goes in by hand and stays when turned over |
| Magnet | Press it in with a finger. Push it out from below with something thinner than 3 mm | | it goes fully in by hand and stays when turned over |

If even 0.5 is tight, or 0.1 is loose, say so: the plate then needs other gaps (`GAPS` in `part.py`).

## Sizes
Not parameters: they are fixed at the top of `part.py`.

| Piece | Size |
|---|---|
| Peg | 5 across, 4.4 long |
| Tab | 10 wide, 3 thick, 4.4 long |
| Dovetail | 9 at its widest, 3 high, sides 30 degrees from vertical, 14 long |
| Magnet pocket | 6 plus the gap, 2.2 deep: 0.2 deeper than the magnet in `hardware/fasteners.yaml` (estimate) |
| Gaps | 0.1, 0.2, 0.3, 0.4, 0.5 |

`DOVETAIL` and `dovetail()` in `part.py` hold the dovetail's shape: use the same numbers in a part that relies on this result. Its first millimetre is 0.3 freer on each side of both the
groove and the key, as a lead-in.

## Known limits
- Printed in PETG Basic only. Another filament needs its own print.
- Checked in CAD: every opening has the gap on its label, and each piece goes into all five. How tight that feels is what the print is for.
- It covers these sizes and directions only. A longer dovetail, a peg printed lying down, or a pocket that opens on the bed may need more.
- The dovetail's size, angle and lead-in are estimates. No strength is claimed for any joint.
- The magnet's size is the nominal one. Its strength and polarity are not tested.

## Results
| Date | Material, layer, walls | Row | Slides | Snug |
|---|---|---|---|---|
| 2026-12-29 | PETG Basic, 0.2, 3 walls | Dovetail | 0.5 | 0.1 |
| | | Tab | 0.5 | 0.2 |
| | | Peg | 0.5 | 0.4 |
| | | Magnet | 0.5 | 0.4 |

Sliding needed the largest gap on the plate, so 0.5 is known to work but there is no gap above it to compare with.

## Sources
Own design, after `fit-gauge`. Magnet from `hardware/fasteners.yaml`. The chamfer against spreading first layers follows `guides/DESIGN.md`, but 0.6 instead of 0.4.
