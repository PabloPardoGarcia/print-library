---
summary: Ball bearing for shafts and turntables, printed rings around bought balls, any size, closed with M3 screws
kind: standalone (Inner + Outer, printed twice)
status: untested
---
# Ball bearing

Put together, cut through the middle:

![Bearing with its balls, cut open](assets/assembled.png)

The test print, two halves of the outer ring and three inner rings:

![Test print](assets/preview.png)

**Use it** for turntables, wheels, large or odd sizes, and slow shafts. It carries loads from the side, from above, and tilting ones.
**Don't use it** for fast running, near heat, or where a failure could hurt someone. Where a standard metal bearing fits, such as a 608, that runs better and lasts longer. For something small with nothing to buy: `print-in-place-bearing`.

## You need
- **Balls:** `balls` of them, all the same size: steel balls, or 6 mm airsoft BBs. **Measure them** and set `ball_d`. A few spare ones help.
- **Screws:** 2 x `pairs` M3 with nuts. Length: `total_h` + 2.4 for the nut, or longer. With the default size, M3x12.

## Placing it
Axis on Z, from z = 0 to `total_h`. Screw 1 is at +X. Bodies: `Inner`, `Outer`, and `Outer 2`, the same half turned over. The balls aren't in the file.

- Join `Inner` to what turns, or push a shaft through `bore`: for a snug one, `bore` = shaft + 0.4 (`joint_gap` in `printing/fits.yaml`).
- The outer ring bolts to your part with its own screws, if they are longer. Leave the opening in the middle free: only the inner ring may turn there.
- Something flat on top would rub on both rings. Raise it by 0.5 or more over the ring it isn't joined to.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `bore` | 20 | 8 to 120 | Hole in the inner ring, as drawn |
| `ball_d` | 6 | 4 to 12 | Diameter of the balls |
| `wall` | 2.4 | 1.6 to 6 | Plastic between the hole and the inner race |
| `rim` | 1.6 | 1.2 to 5 | Plastic above and below the races |
| `pairs` | 2 | 2 to 6 | Half the number of screws. Keep `beside` above 5.2, or screws and pegs get too close |
| `gap` | 0.1 | 0 to 0.3 | From a ball to each slope of the races. `bearing` in `printing/fits.yaml`, a guess |

Read back: `balls` (17), `od` (outside, 56.2), `total_h` (9), `screw_r` (circle of the screws, radius 24.7), `beside`. As drawn, the inner ring can shift 2.8 x `gap` each way, 0.28 by default.

| `bore` | `ball_d` | `balls` | `od` | `total_h` |
|---|---|---|---|---|
| 10 | 4 | 15 | 40.5 | 7.6 |
| 20 | 6 | 17 | 56.2 | 9.0 |
| 120 (`pairs` 4) | 6 | 69 | 156.2 | 9.0 |

## Print
Outer halves with the outside down and the pegs up, twice the same; inner ring flat. PETG, 0.2 mm layers, recipe `standard`, no supports. The V-grooves slope at 45 degrees. A seam in the race can be felt: a scraper or a few turns with the balls in smooths it.

## Putting it together
1. Lay one half on the table, race up, and the inner ring in its middle.
2. Put the balls in from above, along the edge of the inner ring. When no more fit, there is still a gap of up to about one ball. That is right.
3. Put the other half on. It fits when its pegs find the holes.
4. Tighten the screws crosswise, a little at a time, while you turn the inner ring.

## Test print
`test.plan.yaml` prints `test.3mf`: about 37 min and 15 g by the slicer. It needs 13 balls of 6 mm and four M3x12 with nuts. The three inner rings, with one, two and three dots, give gaps of 0, 0.1 and 0.2.
1. Do the halves go together by hand and lie flat on each other?
2. For each ring, with the screws tight: does it turn freely, does it catch, does it wobble?
3. Turn the best one 100 times. Is it still the same? Are there dents in the races?

## Known limits
- Checked in CAD at five sizes, both ends of all ranges among them: volumes and sizes; balls, pegs and screws in place without touching; the room for a ball; and the way in for the balls, except with no gap at all, where it is only calculated.
- **No load is given.** Balls press on tiny spots and dent plastic long before a ring breaks, which `tools/strength.py` can't simulate. PETG also gives way slowly: a heavy thing left standing on it makes dents you can feel.
- There is no cage: neighbouring balls rub on each other. Fine for slow turning.
- Open on both sides, so dust gets in.

## Results
None yet.

## Sources
- V-grooves with four touching points: a usual form for slewing rings. Own design.
- Split ring instead of a hole to fill in the balls: a maker on [Instructables](https://instructables.com/3d-Printed-Bearing) could feel the filling hole while turning. Known from a search summary.
- Printed races with 6 mm airsoft BBs work after a few tries at the gap: [a student at NC State](https://austinwells.wordpress.ncsu.edu/2021/01/18/3d-printed-bearings), also from a search summary.
