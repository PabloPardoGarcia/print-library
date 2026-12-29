---
summary: Hinge printed in one piece with its pin, joining two thick blocks that fold up to 90 degrees
kind: feature (AddA + CutA, AddB + CutB)
status: untested
---
# Print-in-place hinge

Folded 60 degrees open. It prints flat, already joined:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

Cut through the middle knuckle, with the pin printed in its hole:

![cutaway](assets/cutaway.png)

**The default gaps are proven, this shape is not.** The mechanism was printed and chosen on a 24 mm round tube.
Here it joins flat blocks.

**Use it** for parts at least 11 mm thick that lie flat and fold up to about 90 degrees: rings, handles, stands.
**Don't use it** for thin box lids, or for anything that must fold 180 degrees.

## Placing it
Print the two parts lying flat, side by side. `A` is at x < 0 and `B` at x > 0, both with their top at z = 0, with a 0.3 mm gap
between them (`face_gap` in `printing/fits.yaml`), centred on x = 0. Both must be exactly as wide (Y) as `width`: where a part is
wider than the hinge, its top edges jam as soon as it opens.

Join `AddA` to A and `AddB` to B. Then cut `CutA` from A and `CutB` from B. Never mix the two sides.
Check the swing: turn B about Y through z = -`barrel_d`/2 and run `inspect.interference`.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `width` | 20 | 14 to 60 | Length along the axis = width of the parts |
| `barrel_d` | 11 | 10.5 to 16 | Knuckle diameter. The parts must be at least this thick |
| `pin_d` | 5 | 4 to 5.5 | Printed pin |
| `open_angle` | 93 | 60 to 110 | How far it can fold |
| `pin_gap`, `side_gap`, `pocket_gap` | `printing/fits.yaml` | 0.3 to 0.5, 0.3 to 0.6, 0.4 to 0.8 | Clearances, **per side**. Only the defaults (0.3, 0.4, 0.5) are proven. Larger is looser |

Keep `barrel_d` at least 1.42 x (`pin_d` + 2 x `pin_gap`) + 2.8, so 1 mm of plastic stays between the hole and the sloped underside of the knuckle.
Both ends of every range are checked in CAD, but not every combination.

## Print
Flat, top up, no supports, no brim in the gap. The undersides of the pin and its pocket lean out past 45 degrees, as in the original. The first time, work the hinge back and forth to break it free.
For the original, a filament preset with changed fan speeds was made ("Bambu PETG Basic @BBL P3C - Hinges").

**Test print** (`test.3mf`): two blocks of 20 x 20 x 14 mm, joined.
1. Work it back and forth. Good: it breaks free by hand, without a crack.
2. Fold it up. Good: it reaches 90 degrees.
3. Fold it 20 times and pull the blocks apart by hand. Good: they stay together, and it turns the same as before.

## Known limits
- Not known until printed: whether this shape breaks free, how it turns, wear, and real strength.
- Checked in CAD: sizes at both ends of all ranges; the swing to `open_angle` and that it stops there, at the default size, 60 wide, with the largest knuckle, the smallest and
  largest angle, both ends of all ranges, and in parts as thin as the knuckle; two hinges in a row, on their side.
- In a part only 11 thick the pockets just cut through its underside. The hinge works, but leaves shallow openings there. For a closed underside make it 12.5 or thicker.
- The Strength section is a simulation of a straight pull on 14 mm blocks. Bending it past its stop is not included.

## Results
2026-12 (tube version), P3C, PETG: printed pin chosen over a 3 mm metal pin. This block version: none yet, print `test.3mf`.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Pulled apart, the half with the pin.** The two blocks are pulled away from each other, so the other half's knuckle pulls on the middle of the pin.

![Pulled apart, the half with the pin](assets/strength.png)

| Filament | flat, as it must print |
|---|---|
| PETG Basic | 74.1 kg, safe **25 kg** (plastic yields) |
| PETG Matte | 66.3 kg, safe **22 kg** (plastic yields) |
| PLA Basic | 60.3 kg, safe **20 kg** (plastic yields) |
| PLA Translucent | 85.7 kg, safe **29 kg** (plastic yields) |

**Pulled apart, the half with the hole.** The same pull, on the knuckle around the pin.

![Pulled apart, the half with the hole](assets/strength-2.png)

| Filament | flat, as it must print |
|---|---|
| PETG Basic | 38.9 kg, safe **13 kg** (layers part) |
| PETG Matte | 29.5 kg, safe **9.8 kg** (layers part) |
| PLA Basic | 31.9 kg, safe **11 kg** (plastic yields) |
| PLA Translucent | 28.5 kg, safe **9.5 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Sources
Mechanism and gaps: own design, chosen from a test print. Gaps from `print_in_place_hinge` in `printing/fits.yaml`.
