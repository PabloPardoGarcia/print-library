---
summary: Foot for a box, glued on after printing, plain or with a recess for a stick-on rubber pad. Also a recess for a pad straight in the box
kind: feature (Cut or CutPad) and a separate Foot
status: untested
---
# Foot

In use, a corner of a box cut through the middle: the foot sits on the underside, its peg in the floor, and the rubber pad in the foot:

![assembled](assets/assembled.png)

The test print from below: a piece of floor with the hole for a peg and a pad's recess, a foot for a pad and a plain foot:

![preview](assets/preview.png)

**Use it** under a box such as `screw-box`, to keep it off the table, leave air for a `vent` in the floor, or stop it sliding.
**Don't use it** where a foot carries a heavy load sideways, or gets pulled: only glue holds it.

## Why the foot is a separate piece
`screw-box` prints standing on its underside. Feet that are part of it would lift the whole floor off the bed, and everything between them would need supports.
So nothing sticks out of the box: it keeps its flat underside, with a small blind hole. The foot prints on its own and is **glued on**. Its peg puts it in the right place, the glue holds it.

| You want | Do |
|---|---|
| Feet under a box | Cut `Cut` in the box. Print `Foot` once per corner and glue it on |
| Only rubber pads, no feet | Cut `CutPad` in the box, `pad_sink` deep. Leave `Foot` and `Cut` out |
| Feet on something whose underside is **not** on the bed | Join `Foot`, preset `plain`, and don't cut anything. The peg disappears into the floor. The feet then point up while printing |

## Placing it
The origin is on the **underside** of the box, in the middle of the foot. +Z points out of it, towards the table.
For a box with its underside at z = 0, insert it with `"axis": [1, 0, 0], "angle": "180 deg"`. Keep the middle of a foot at least `foot_d`/2 + 2 from the box's sides (8 + 2 = 10 at the defaults).

The hole goes 1.3 into the floor, which leaves 1.1 of the 2.4 in `screw-box`. `CutPad` goes 1.0 deep and leaves 1.4. In a thinner floor, leave at least 0.8 (estimate).

## Presets
`pad` (default) and `plain`. They differ only in `pad_sink`.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `foot_d` | 16 | 14 to 40 | Diameter |
| `height` | 5 | 3 to 25 | Underside of the box to the end of the foot. The pad adds its thickness less `pad_sink` |
| `edge` | 0.8 | 0.4 to 1 | Chamfer around the end |
| `peg_d`, `peg_h` | 6, 1 | 4 to 10, 0.6 to 3 | The peg. The hole is `peg_h` + `glue_room` deep: leave at least 0.8 of the floor, so in a 2.4 floor `peg_h` 1.3 at most |
| `peg_play` | 0.5, `printing/fits.yaml` | 0.2 to 0.8 | Hole wider than the peg, total. `joint_gap`, sliding |
| `glue_room` | 0.3 | 0.2 to 0.6 | Hole deeper than the peg |
| `pad_d` | 10 | 6 to 10.6 | **Diameter of your rubber pad: measure it.** 10 is an example, not a pad anyone here has |
| `pad_sink` | 1 | 0 to 1.5 | How deep the pad sits. Must be less than its thickness, which is also yours to measure |
| `pad_extra` | 0.6, `printing/fits.yaml` | 0.2 to 1 | Recess wider than the pad, total |

Worked out: `rim_left`, the flat ring around the pad. Keep it over 0.8. A larger pad needs a larger `foot_d`, and a longer bridge than was checked.

## Print
Box: standing on its underside, as always. The small hole's roof is a round bridge of 6.5 mm, the pad's recess in the box one of 10.6 mm.
Foot: its end on the bed, **peg up**, no supports. The roof of the pad's recess is a round bridge of 10.6 mm. If it sags a little, the pad hides it, but the pad must still lie flat to stick.

## Known limits
Checked in CAD: calculated volumes at both presets and both ends of the ranges, foot and pad in place without touching, the floor still closed, and the foot joined to a floor.
Not checked: a real pad, glue on PETG (which kind holds is not known here), the bridges, and a table that isn't flat: with four feet one can stay off it.
No strength simulation: the glue is probably the weakest spot, and nothing here can calculate it.
No print is needed before the first project. Print one foot first to see the roof of its recess: `test.3mf` has one of each, 5 mm high.

## Results
None yet.

## Sources
Our own design. The peg's play: `joint_gap` in `printing/fits.yaml`. The pad's recess, `glue_room` and the pad's size: estimates.
