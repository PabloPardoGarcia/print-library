---
summary: Worm for a large, quiet reduction between shafts at 90 degrees, printed in two halves without supports. Its wheel is a `gear`
kind: loose body Worm (part.sc, for models) or Half (part-half.sc, to print twice)
status: untested
---
# Worm gear

The test print put together:

![Worm and wheel in their frame](assets/assembled.png)

As it prints: two equal halves of the worm, the wheel, the frame and an axle:

![Test print](assets/preview.png)

**Which gear do I need?** See [`guides/GEARS.md`](../../guides/GEARS.md).

**Use it** for a slow, strong output from a fast or weak input: one turn of the worm moves the wheel on by one tooth (`starts` 1).
**Don't use it** for fast or long running: the teeth rub instead of rolling, get warm and wear. Nor to turn the worm by the wheel.
With one thread the wheel usually can't turn the worm back, so it holds its place. **Don't rely on that for safety:** shaking can undo it.

## Making a pair
1. Insert the worm and read back `lead_angle` and `worm_r`.
2. Wheel: [`gear`](../gear/card.md) with the same `module`, `press_angle` and `backlash`, **`helix_angle` = `lead_angle`** (same sign), `double` 0. A `width` of about half `worm_d` is enough.
3. **Distance between the shafts:** `worm_r` + `module` x wheel teeth / 2.
4. **Ratio:** wheel teeth / `starts`.

## Placing it
Origin on the worm's axis, in the middle of its length. Axis on Z, thread right-handed, with a thread at +X there.
**Wheel in mesh,** its shaft along Y: turn it about Z by 180 + 180 / its teeth, move it down by half its width, turn it by -90 degrees about X, move it along +X by the distance.
The worm is pushed along its shaft with the full force of the wheel: give it a wall at both ends.

**Halves:** `Half` is the side with y > 0. For the second one, turn a copy by 180 degrees about X. Both are the same piece.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `module` | 2 | 1.5 to 5 | The same as the wheel's |
| `starts` | 1 | 1 to 4, whole | Number of threads. More is faster, and rubs less |
| `worm_d` | 20 | 12 to 60 | Pitch diameter. Keep `hub_wall` above 2 |
| `length` | 30 | 12 to 80 | Four times `pitch` or more |
| `press_angle`, `backlash` | 20, 0.3 | 20 to 25, 0 to 1 | As in `gear` |
| `shaft`, `gap`, `flat` | 5, 0.4, 0 | 2 to 20, 0.1 to 0.6, 0 to 2 | As in `gear`. Use a D shaft: glue alone holds little |

## Print
**Two halves, flat side down.** PETG, 0.2 mm layers, recipe `standard`, no supports. A whole worm printed upright has threads that hang over by about 70 degrees and needs supports.
To join them: four pieces of 1.75 mm filament, about 7.5 long, in the holes, and glue on the flat faces. Clamp them on the shaft while the glue sets, and keep glue out of the shaft hole.

## Test print
`test.3mf`: about 1 h 5 min and 22 g by the slicer. You need glue and a bit of 1.75 filament.
1. Glue the halves. Do the threads meet at the seam? A fingernail shouldn't catch.
2. Put the worm between the walls, push the axle through, and the wheel on its peg. Turn the axle: 20 turns move the wheel round once. Does it run without tight spots?
3. Try to turn the wheel by hand. Does it hold?
4. Turn it 100 times. Any dust or loosening?

## Known limits
- Checked in CAD: volumes in five sizes and three halves, two halves make the whole, and five worms with their wheels touch nothing through a full turn and through 80 % of the play. As a one-off: they touch just past it.
- **Not simulated:** strength, the glued seam, rubbing and heat. The wheel is a plain helical gear, so it touches the worm in a small spot only. Bought wheels are hollowed to fit the worm and carry more.
- Only right-handed. The other hand would need its own drawing.

## Results
None yet.

## Sources
- Straight-sided thread in a cut along the axis, the usual simplest worm (type ZA). Own drawing, and own idea for the equal halves.
- Involute teeth with the usual heights: 1 module above the pitch circle, 1.25 below. Own drawing.
- Printing advice, read as search summaries: [Sovol](https://www.sovol3d.com/blogs/news/3d-printing-gears-that-actually-work-backlash-orientation-and-material-tips), [Sculpteo](https://www.sculpteo.com/blog/2019/11/20/3d-printed-gears-pro-design-tips-and-software-advice/).
