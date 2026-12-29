---
summary: Four small bars that you bend with a hanging weight until they give, to measure how strong your prints are along and across the layers
kind: calibration print
status: untested
---
# Strength bars

![preview](assets/preview.png)

**Use it** once per filament, to replace the maker's strengths in `printing/filaments.yaml` with your own. Everything in the Strength section of the cards depends on them.
**Don't use it** to learn how a part behaves under a load that stays on for weeks, in the heat, or under knocks.

Two bars lie flat, so the layers run along them. Two stand upright, so the weight pulls the layers apart. The arm is 5 mm wide and 4 mm high, and it
gives where it starts, 35 mm from the hole.

## Print
As exported, all four together, no supports, with a **5 mm brim** for the upright pair. PETG Basic first. Use the `solid` recipe from
`guides/PRINTING.md` (0.2 mm layers, 4 walls, 100 % infill with the pattern `zig-zag`; not tried), so everything is solid plastic. Use the temperature, speed and cooling of your real parts. The slicer estimates 1 h 20 min and 15 g.

## Test
You need a clamp, some cord, a bag or bucket, water, and a kitchen scale. **Wear eye protection**: upright bars can snap. Put something soft under the bucket and keep your feet away.

1. Clamp the whole foot (the 20 mm long block) to a table edge, with the rest sticking out level. The 5 mm wide sides face up and down, so the cord hangs straight down from the hole.
2. Hang the bucket from the hole. Add water slowly, about 100 g every few seconds.
3. Stop when the bar snaps, or folds and keeps sinking. Flat bars probably fold.
4. Weigh the bucket with its water and cord. Write down the weight in kg, and whether it snapped or folded.

| Filament | Flat gives at about | Upright gives at about |
|---|---|---|
| PETG Basic | 3.1 kg | 2.5 kg |
| PETG Matte | 2.5 kg | 1.8 kg |
| PLA Basic | 3.0 kg | 2.6 kg |
| PLA Translucent | 3.3 kg | 1.6 kg |

These come from the maker's bending strengths. Yours will probably be lower: the maker's bars were dried and solid. Much lower for the upright pair means weak layers: try more heat or less cooling.

## Using the result
Bending stress in MPa = weight in kg x 9.81 x 35 x 6 / (5 x 4²) = **weight x 25.75**. Average each pair, then, per direction:

    new X = X x (flat stress / bend_X)        new Z = Z x (upright stress / bend_Z)

Here `X`, `Z`, `bend_X` and `bend_Z` are the maker's values. When you repeat the test, start from those again, not from an `X` you already replaced.

Put the new `X` and `Z` in `printing/filaments.yaml`, with `status` `proven`, the date and the print settings, and run `python3 tools/strength.py`.
The tensile strength is scaled by the bending result because plastic always takes more in bending than in a straight pull.
That is also why the Strength section below gives lower weights than the table above: it uses the tensile strength, and stops where the plastic starts to give.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Weight on the end of a bar.** The foot is clamped. The weight hangs from the hole, square to the bar.

![Weight on the end of a bar](assets/strength.png)

| Filament | flat | upright |
|---|---|---|
| PETG Basic | 1.92 kg, safe **0.64 kg** (plastic yields) | 1.46 kg, safe **0.49 kg** (layers part) |
| PETG Matte | 1.72 kg, safe **0.57 kg** (plastic yields) | 1.12 kg, safe **0.37 kg** (layers part) |
| PLA Basic | 1.56 kg, safe **0.52 kg** (plastic yields) | 1.31 kg, safe **0.44 kg** (layers part) |
| PLA Translucent | 2.22 kg, safe **0.74 kg** (plastic yields) | 1.08 kg, safe **0.36 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Two bars per direction show a big difference, not a small one. If a pair differs by more than 20 %, print another set.
- A flat bar sinks about 1 cm in PETG Basic, and about half that in the others, before it gives, which shortens the lever a little and makes it look slightly stronger.
- The formula ignores the small extra stress where the foot's taper meets the arm: see the simulation above.

## Results
None yet.

## Sources
- Bending strengths: `bend_X` and `bend_Z` in `printing/filaments.yaml`, from Bambu's data sheets.
- Own design.
