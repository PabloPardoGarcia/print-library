---
summary: Ribbed hole for the M4 x 10 screw-in wood insert, so the insert doesn't wedge the part apart
kind: feature (Cut only)
status: proven
---
# Ribbed hole for a wood insert

The test print from below:

![preview](assets/preview.png)

Cut through the middle and through two of the ribs, with the recess for the flange on the bed:

![cutaway](assets/cutaway.png)

The insert's thread cuts into six rounded ribs only, and the plastic it pushes aside goes into the gaps between them.
**Use it** for M4 joints that need no soldering, in parts with room for a hole 9 mm across and 11.5 mm deep.
**Don't use it** for other inserts: brass heat-set ones, also M4, go in `heatset-boss`.

## Placing it
Preset `M4x10`. Origin on the surface the insert goes in from, +Z pointing out. There is no `Add`: only cut `Cut`.
Leave about 3 mm of plastic around the hole, as in the printed block.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `hole_d` | 8.4 | 8.0 to 8.8 | Between the ribs |
| `rib_d` | 6.4 | 6.0 to 7.2 | Across the rib tips. Smaller grips harder |
| `depth` | 11.5 | 10.5 to 20 | Insert length + 1.5. The insert is 10 long |
| `flange_d`, `flange_h` | 9, 1 | preset | Recess that lets the flange sit flush |

Only the defaults are proven. Both ends of the ranges are checked in CAD, not printed.

## Print
Printed with the hole opening on the bed, in PETG. Use 4 walls, so there is solid plastic around the ribs.

## Known limits
- Proven for the M4 x 10 insert only, with the opening on the bed. A hole lying on its side is not tried.
- The insert's thread was taken as 8 mm across, not measured.
- How hard the insert can be pulled is not measured or simulated.

## Results
2026-12-12, P3C, PETG: chosen from a block with a plain 7.0 hole and ribs to 6.4, 6.8 and 7.2.
The hole here has the same volume as the one that was printed.

## Sources
Own design, chosen from a test print. Insert from `hardware/fasteners.yaml`.
