# Which gear?

For agents: choose here, then read the part's card. **None of these has been printed yet.** Say so when you use one.

## Choose
| The shafts are | You want | Use | Ratio in one step |
|---|---|---|---|
| Parallel | The simplest gear, easy to put together | [`gear`](../parts/gear/card.md), preset `spur` | up to about 1 to 6 |
| Parallel | Quieter running | `gear`, preset `helical`, with a stop at both ends of the shaft | up to about 1 to 6 |
| Parallel | Quiet, strong, stays in line | `gear`, preset `herringbone` | up to about 1 to 6 |
| In one line | A large reduction in little space | `gear` and its `part-ring.sc`: a planetary set | about 1 to 3 to 1 to 10 |
| One turns, one slides | Turning into straight movement | `gear` and its `part-rack.sc` | |
| Crossing at 90 degrees | Round a corner | [`bevel-gear`](../parts/bevel-gear/card.md) | up to about 1 to 5 |
| At 90 degrees, passing each other | A large reduction that holds its place | [`worm-gear`](../parts/worm-gear/card.md) | 1 to 10 and more |

**No gear needed?** To clamp or lift by hand, `printed-bolt` is simpler.

**Not here yet:** crossing at other angles, cycloidal drives, timing belt pulleys, ratchets.

## Herringbone: check that it can go together
Its teeth can't slide past each other along the shaft. One of the two must come in from the side, or both must go onto their shafts at the same time. If neither works, use `spur` or `helical`.

## Rules for all of them
- **Module 1.5 to 2 is a good start.** Bigger teeth print better and are stronger; smaller ones need more care. Below 1.5, test first.
- **17 teeth or more,** or read `shift_min`. A tooth count that doesn't share a factor with its mate's spreads the wear.
- **The distance between shafts decides how it runs.** 0.1 too close already takes about 0.07 of the play. Print the holes of both shafts in one piece, and hold each shaft at two places.
- **Play:** `gear_teeth` in `printing/fits.yaml`. Too little binds, too much only rattles: when in doubt, take more.
- **Fix the gear to its shaft.** A D shaft, a set screw, or gear and shaft in one piece. A round hole only grips lightly.
- **Print gears flat,** so that the layers run through the teeth.
- PETG is a good choice. Grease lowers wear. Printed gears are for hand-driven and slow things, not for hours at speed.
- **Strength:** see "How much it carries" in the card of `gear`. It is a simulation.
- Keep fingers and cables out: put a cover over gears driven by a motor.
