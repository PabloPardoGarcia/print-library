---
summary: Small test plate that settles screw and head-recess holes for M2, M2.5 and M3
kind: calibration print
status: proven
---
# Fit gauge

![preview](assets/preview.png)

**Use it** once per material: print `test.3mf` and drop screws through it. Nothing gets used up. Results go in `printing/fits.yaml`.
**Don't use it** for heat-set inserts: those use published sizes, checked in the first real project. For pegs, tabs and magnets there is `joint-gauge`.

## Print
As exported: flat, no supports. 0.2 mm layers and 3 walls, as in the print below. Use the material and settings of your real parts.

## Reading it
For M2 and M3, columns 1, 2 and 3 are the ISO 273 close, normal and loose holes. For M2.5 they are the value in `printing/fits.yaml` and 0.2 either side. The head recess is 0.2, 0.4 and 0.6 wider than the head.

| Row | Hole diameter | Recess diameter |
|---|---|---|
| M2 | 2.2, 2.4, 2.6 | 4.0, 4.2, 4.4 |
| M2.5 | 3.1, 3.3, 3.5 | 4.7, 4.9, 5.1 |
| M3 | 3.2, 3.4, 3.6 | 5.7, 5.9, 6.1 |

Pick the smallest column where the screw drops through freely and the head sits in the recess.

A screw added to `hardware/fasteners.yaml` gets its own row: its head type is under the size (csk = countersunk). Rows not in this table use the value in `printing/fits.yaml` and 0.2 either side (M8: ISO 273), and the same recess steps.
For countersunk, pick the column where the head ends up level with the surface or just below.

## Known limits
- Printed in PETG Basic only, with the recesses facing up.
- Printed with the older M2.5 holes. No need to print it again in PETG: the test print of `screw-hole` settles the 3.3 hole.
- A screw that needs column 3 may still be tight: there is no larger hole to compare with.

## Results
The plate printed then had 2.7, 2.9 and 3.1 for M2.5.

| Date | Material, layer, walls | Screw | Result |
|---|---|---|---|
| 2026-12-29 | PETG Basic, 0.2, 3 walls | M2 | falls through in column 3 (2.6) |
| | | M2.5 | goes through column 3 (3.1) with some help: `printing/fits.yaml` uses 3.3, an estimate |
| | | M3 | falls through in column 3 (3.6) |

All three needed the loosest hole, so holes come out smaller than drawn. All three heads sat fully in the recess of column 3 (0.6 wider than the head).

## Sources
Own design. Hole sizes from ISO 273, screws from `hardware/fasteners.yaml`.
