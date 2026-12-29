---
summary: Bearing printed in one piece with its rollers, nothing to buy or put together. Default the size of a 608 (8 x 22 x 7)
kind: loose bodies Inner, Outer and Rollers, printed together
status: untested
---
# Print-in-place bearing

As it comes off the bed:

![Bearing with twelve rollers](assets/assembled.png)

The test print, and the same cut through the middle: the ridges of the rings sit in the waists of the rollers.

![Test print](assets/preview.png)
![Cut through the middle](assets/cutaway.png)

**Use it** for things turned slowly or by hand with little load: small wheels, spool holders, knobs, toys.
**Don't use it** where it must run true or quietly, fast, near heat, or where a failure could hurt someone. It has play in every direction. For more load or a large ring: `ball-bearing`. A bought metal 608 has the same outside size and is better in every way.

It has rollers, not balls: a ball printed in place would stand on a tiny spot and need supports.

## Placing it
Axis on Z, from z = 0 to `height`. Bodies: `Inner`, `Outer`, `Roller`, `Roller (2)` and so on. To build it into a wheel, join `Outer` to the wheel, and print it all together, flat. Keep anything you join 0.5 away from the rollers.
For a loose bearing in a pocket: pocket = `od` + 0.4 (`joint_gap` peg_snug in `printing/fits.yaml`).

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `shaft` | 8 | 3 to 80 | Diameter of the shaft |
| `fit` | 0.4 | 0 to 0.6 | Hole wider than the shaft by this. 0.4 is snug (`joint_gap` in `printing/fits.yaml`) |
| `roller_d` | 3.4 | 3.4 to 14 | Diameter of the rollers |
| `height` | 7 | 6 to 25 | Along the shaft |
| `wall` | 1.4 | 1.4 to 6 | Thinnest place of both rings |
| `gap` | 0.3 | 0.2 to 0.35 | On each side of a roller, within a layer. `bearing` in `printing/fits.yaml`, a guess |

**For a wanted outside diameter:** `roller_d` = (outside - `shaft` - `fit`) / 2 - 2 x `wall` - 2 x `gap`. Changing `gap` changes the outside too, unless you work this out again.

Read back: `od` (22), `rollers` (12), `end_h` (2.2, the straight part that carries the load), `waist_d` (1.8, keep it above 1.5). As drawn, the inner ring can shift 2 x `gap` in every direction: 0.6 by default.

## Print
**Brim off** (`brim_type` `no_brim`). On Auto, Bambu Studio adds a brim here between the rollers too, and it can glue them to the rings. Flat, PETG, 0.2 mm layers, recipe `standard`, no supports.
The rollers stand on 2.8 mm circles: wash the plate first. Let it cool before taking it off, then turn it back and forth until it breaks free. The gap is widened at the bed, where the first layers spread.

## Test print
`test.plan.yaml` prints `test.3mf` with the brim off: about 28 min and 6 g by the slicer. Three bearings of 8 x 22 x 7. One notch = gap 0.2, two = 0.25, three = 0.3.
1. Which ones break free by hand? Did a roller come loose from the bed?
2. Which turns best, and which rattles?
3. Turn the best one 100 times, and push the inner ring hard from one side. Do all rollers stay in?
4. Does an 8 mm rod or M8 bolt go in by hand?

## Known limits
- Checked in CAD at five sizes, both ends of all ranges among them: volumes and sizes, nothing touching as printed, nor with the inner ring lifted by 95 % of its play; a little past that, it is stopped.
- Calculated: also with all the play on one side, a roller is wider than the way out between the ridges. Not checked: how hard a push breaks that.
- **No load is given.** The rollers touch the rings in thin lines, which `tools/strength.py` can't simulate.
- There is no cage, so neighbouring rollers rub on each other.

## Results
None yet.

## Sources
- Gap: makers of similar bearings report 0.12 to 0.25 on [Printables](https://www.printables.com/model/1715172-a-better-608-bearing) and [other pages](https://www.printables.com/model/70024-parametric-roller-and-slide-bearing-updated), known from search summaries. 0.3 is proven here in `print-in-place-hinge`.
- Size of a 608, 8 x 22 x 7: [SKF, at RS](https://au.rs-online.com/web/p/ball-bearings/2867530).
- Rollers with a waist are common in printed bearings. Own design.
