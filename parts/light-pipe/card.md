---
summary: Light pipe in PLA Translucent that brings an LED's light from the board to the outside of a case, with a tube around it that shields the LED next to it
kind: feature (Add + Cut) and a separate Pipe
status: untested
---
# Light pipe

In use, cut through the middle: two pipes over two LEDs. The tubes are part of the case and are meant to keep the light of one out of the other:

![assembled](assets/assembled.png)

The test print, a plate in PETG and two pipes in PLA Translucent:

![preview](assets/preview.png)

**Use it** to see an LED on a board that points at a lid or wall. The top of the LED may be 6 to 30 mm from the outside of the wall.
**Don't use it** as a lens or to light something up, or to keep water out. The LED must point straight at the wall. If it points along its board, the board stands square to the wall and the tube may hit it: not checked.

## Placing it
The origin is on the **outside** of the wall, straight in front of the LED. +Z points out of the wall.

- Join `Add` (the tube) and cut `Cut`. The wall must be exactly `wall` thick. **`Pipe` stays separate**: export it on its own and print it in PLA Translucent.
- `setback` = outside of the wall to the board - height of the LED above the board. Measure the LED. Its size isn't in this library, and the one in the picture is made up.
- The pipe goes in from the outside until its 45° flange lies in its seat, flush with the wall. The flange stops it going in; only the snug hole keeps it from
  coming out. If it is loose, use a drop of glue on the flange's cone.
- **Two LEDs side by side:** at least 7.2 between the axes at the defaults, so the tubes touch at most and 0.8 of wall stays between the flanges.
  For closer LEDs, lower `pipe_d` and `flange_w`: the distance is the larger of `barrier_d` and `flange_d` + `snug` + 0.8.
- **Thin wall, wide flange:** the tube then gets thicker than `barrier`, so at least 0.8 of plastic stays where it meets the wall. Look at `barrier_d` for its real size.
- With `shade` above 0 the tube goes past the LED's top: the LED must then fit inside `inner_d` (4.8), and parts around it must stay clear of `barrier_d` (7.2).

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `wall` | 2.4 | 1.2 to 4 | Wall thickness |
| `setback` | 10 | 6 to 30 | Outside of the wall to the top of the LED |
| `pipe_d` | 4 | 2.5 to 8 | Diameter of the pipe |
| `flange_w` | 1 | 0.6 to 2 | Flange wider than the pipe, on each side. The window you see is `pipe_d` + 2 x this |
| `rim` | 0.4 | 0.2 to 0.6 | Straight edge of the flange |
| `led_gap` | 0.5, `printing/fits.yaml` | 0.2 to 2 | End of the pipe to the LED, so the pipe never presses on it |
| `snug` | 0.4, `printing/fits.yaml` | 0.1 to 0.8 | Hole wider than the pipe, **total** |
| `grip` | 4 | 2 to 8 | Length of the snug part of the hole. Past it the hole is 0.4 wider |
| `barrier` | 1.2 | 0.8 to 2.4 | Wall of the tube |
| `shade` | 0 | -3 to 3 | How far the tube reaches past the LED's top, towards the board. Negative: stops short |

## How much light gets through
**Not known for this part.** Nothing was measured, and no figure was found for a pipe of this filament.
- Known: a study of 1 mm thick samples in another brand of transparent PLA found that print direction, layer height, temperature, speed, cooling and
  extrusion multiplier all matter. Flat samples, where the light crosses the layers, let less through than ones with upright layers (about 194 against 246 lux of 300).
  It also found less extrusion and a hotter nozzle better.
- So **this pipe prints the less clear way**, standing on its flange, because it then needs no supports. In a pipe of 5 to 30 mm the light crosses many more layers than in 1 mm. Expect a glow, not a clear picture of the LED.
- Unknown: how it falls with length, how much a tube of 1.2 mm really blocks (dark PETG surely more than white), and whether the slits between tube and board let a neighbour's light in.
- Sensible guesses: print the pipe solid (100 % infill), keep it short and wide.

## Print
Wall flat, outside on the bed: the tubes grow up, and nothing needs supports. Pipe standing on its flange, with the `solid` recipe from `guides/PRINTING.md`: 100 % infill needs the pattern `zig-zag`, Bambu Studio refuses it with `grid`.

**In an upright wall** the tube would hang in the air. Leave `Add` out, or give it supports. Without the tube only the wall holds the pipe (1.2 mm past the seat with a 2.4 wall): glue it. The light shield is then gone too.

## Test print
`test.3mf` has a plate of 55 x 23 mm with ten holes, and two pipes of 3 and 5 mm. **Two materials:** print the plate in PETG and the bodies `Pipe 3 PLA` and `Pipe 5 PLA` in
PLA Translucent, as two jobs. Both 0.2 layers, as they lie. The notches in the edge count the gap: one is 0.2, then 0.3, 0.4, 0.5, and five is 0.6.

1. From the smooth side, push each pipe into its row, starting with the five notches. Which holes does it go into fully by hand, with the flange flush?
2. In which of those does it stay when the plate is shaken with the pipes pointing down? Report the tightest that goes in by hand, for each pipe.
3. Hold a single small LED against the end of the best one's tube. Is it bright enough in a lit room? Does the hole next to it glow too? A phone torch is wider than one tube and lights the next one directly:
   with a torch, cover the other tubes and answer only the first question.

## Known limits
Checked in CAD: calculated volumes at the defaults and both ends of the ranges, three sizes in a wall without touching, the flange meeting its seat exactly when flush, and the way in.
Not checked: the fit (`snug` starts from a value measured with PETG in PETG), light, and PLA in a warm case: it softens at a lower temperature than PETG.
The flange may stand out a little, because holes come out smaller than drawn on this printer. No strength simulation: it carries no load.

## Results
None yet.

## Sources
- [Study of the translucency of printed PLA, Polymers 2024, 16(20), 2862](https://www.mdpi.com/2073-4360/16/20/2862), opened 2026-12-29. Its samples were 1 mm thick, Plasty Mladeč PLA, on a Prusa MK4.
- Gaps: `light_pipe` in `printing/fits.yaml`. The shape is our own.
