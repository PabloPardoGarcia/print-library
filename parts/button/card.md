---
summary: Push button cut into a case wall, on a bending arm with a stop, that presses a small switch on the board behind it
kind: feature (Add1, Add2 + Cut)
status: untested
---
# Button

In use, cut through the middle: the cap is part of the wall, and its post presses the switch on the board. The two bars behind the cap are the stop:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

**Use it** to press a push switch on a board, with the tip of its plunger 5.5 to 30 mm behind the outside of a wall of 1.6 to 4 mm. It prints in one piece with the wall: nothing to assemble, lose or rattle.
**Don't use it** where water or dust must stay out (it has open slits), for a switch closer to the wall, or in a wall with less than 35 x 16.2 mm free.

A loose cap behind the wall was considered and not built: it is one more part to fit, it rattles, and it needs a stop of its own just the same.

## Placing it
The origin is on the **outside** of the wall, in the middle of the cap, straight in front of the switch's plunger.

| Direction | Is |
|---|---|
| +Z | Out of the wall, towards the finger |
| -Y | Along the arm, to its root |
| +X | Along the cap's width |

- Join `Add1` (cap and post) and `Add2` (the bars), then cut `Cut`. The wall must be exactly `wall` thick.
- **It needs room on the wall:** from Y -28.4 to +6.6, and 8.1 to each side. Inside, it reaches 5.2 in, the post 5.7.
- For a wall facing -Y, insert it with `"axis": [1, 0, 0], "angle": "90 deg"`: the arm then points down, which is also how it prints.

**`setback`** is the distance from the outside of the wall in to the tip of the plunger. With the board lying parallel to the wall:
`setback` = outside of the wall to the board - height of the switch above the board. **Measure your switch**, and that distance in the finished case if you can.

| Example | Height above the board | Plunger |
|---|---|---|
| Omron B3F-1000, 6 x 6 mm | 4.3 ± 0.2 (body 3.4) | 3.5 across, clicks after 0.25 (0.15 to 0.45) |
| The same series | 5, 7, 7.3 and 9.5 exist | |

Keep `setback` at least `setback_least` (4.6 at the defaults), or the switch's body hits the bars.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `wall` | 2.4 | 1.6 to 4 | Wall thickness |
| `setback` | 6 | 5.5 to 30 | Outside of the wall to the tip of the plunger |
| `cap_w`, `cap_l` | 10, 12 | 8 to 20, 12 to 24 | Cap, across and along the arm. The arm is as wide as the cap |
| `cap_up` | 1 | 0 to 2 | How far the cap stands out. 0 = flush |
| `rest` | 0.3, `printing/fits.yaml` | 0.1 to 1 | Gap between post and plunger when nobody presses |
| `press` | 0.5, `printing/fits.yaml` | 0.3 to 1 | How far the stop lets the post push the plunger |
| `arm_l`, `arm_t` | 20, 1.2 | 18 to 40, 0.8 to 1.4 | The part of the arm that bends |
| `slit` | 0.6, `printing/fits.yaml` | 0.4 to 1 | Gap on each side of the tongue |
| `post` | 3 | 2 to 3.4 | Side of the square post. It stands on its corner so it prints without supports |
| `bar_w`, `bar_t`, `rail` | 3, 2, 2.5 | 2.4 to 3.2, 1.6 to 3, 2 to 5 | The stop: width and thickness of the bars, width of the rails that carry them |

Worked out, don't edit, but look at them after a change: `strain_percent` must stay under `strain_limit`, `post_room` over 0.5, `setback` over `setback_least`.

## Travel and strain
- The cap moves `rest` + `press` = 0.8 until it lies on both bars. Pressed in the middle it reaches the far bar first, with the post about 0.6 in: a light press then brings it to the second.
- **The arm's most strain is 0.72 %**, with the cap flat on both bars: 3 x thickness x travel / length². That is twice the formula for a snap arm, because the cap stays
  parallel to the wall. The limit is 1.0 % for bending **across** the layers and 2.1 % along them, both worked out and not measured (`snap_strain`).
- **The stop can't protect every switch.** A switch 0.2 higher than expected gets pushed 0.7, one 0.2 lower 0.3. If a plunger reaches its own end before the cap reaches
  the bars, the switch takes the rest of the press. No source gives that end. So choose the smallest `press` that clicks every time.

## Print
| Wall | Works? |
|---|---|
| Upright, arm pointing down | Yes, the way it was designed. The arm bends across the layers, and stays under that limit. The end of the slit and the bars are bridges of 11.2 mm |
| Flat, outside on the bed (the lid of `screw-box`) | Yes, with `cap_up` = 0. The arm lies along the layers. The bars are bridges of 11.2 mm, 0.8 above the cap: a bridge that sags takes away travel |
| Upright, arm sideways or up | No: the slits become bridges of more than 20 mm, or the tongue starts in the air |
| Flat, outside up | No: the bars and the post would be on the bed |

No supports in the first two. Don't let the slicer add them behind the cap: they can't be removed.

## Test print
`test.3mf` is an upright box of 58 x 14 x 45 mm, open at the top, in PETG with 0.2 layers, as it lies. It has three buttons marked 3, 5 and 7: `press` 0.3, 0.5 and 0.7.
Behind each is a place for a loose 6 x 6 mm switch that is **4.3 mm high**: slide it in from above, plunger towards the button, pins in the two slots, until it rests on the ledge.

1. Before using a switch, press each button and look in from above: does the cap move freely, and do the bars stop it?
2. With the switch in, which buttons click every time, also pressed near an edge? Which is the smallest?
3. Is a switch pressed down all the time in one of them (no click left)?
4. Press the best one 50 times, a few of them hard. Does it feel the same, without white lines at the arm's root?

The answer is for that one switch, at an exact distance. Switches differ by ± 0.2 in height, and a board can sit a little off: in a project, measure `setback`, or take the next larger `press`.
With another height of switch the test gives no answer: change `SWITCH` in `part.py` and build again.

## Known limits
Checked in CAD: calculated volumes at the defaults and both ends of the ranges; one body in a wall; the cap free until 0.01 before the stop and touching both bars after it; the
tilted post clear of the bars; the switch clear of everything, and going into the test print. Checked for the defaults only, except the volumes.
Not checked: a real print, how it feels, wear, bridges that sag, and a board that bends away under the press. Support the board near the switch: `board-standoffs`.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Hard press on the stop.** The finger pushes the cap flat against both bars. The wall is held along its two long edges. The bending of the arm is not in this: see its strain.

![Hard press on the stop](assets/strength.png)

| Filament | wall upright | outside on the bed |
|---|---|---|
| PETG Basic | 20.3 kg, safe **6.8 kg** (plastic yields) | 20.6 kg, safe **6.9 kg** (plastic yields) |
| PETG Matte | 18.6 kg, safe **6.2 kg** (plastic yields) | 15.4 kg, safe **5.1 kg** (layers part) |
| PLA Basic | 16.4 kg, safe **5.5 kg** (plastic yields) | 16.6 kg, safe **5.5 kg** (plastic yields) |
| PLA Translucent | 23.5 kg, safe **7.8 kg** (plastic yields) | 15.2 kg, safe **5.1 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Results
None yet.

## Sources
- [Omron B3F datasheet](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3f.pdf), opened 2026-12-29: sizes, pretravel and forces (0.98 to 4.9 N) of the 6 x 6 mm models.
- [C&K PTS645 datasheet](https://docs.rs-online.com/f61e/0900766b815a8e5f.pdf), opened 2026-12-29: the same body and plunger size, heights 4.3 ± 0.1 to 13 mm. It gives no travel.
- Strain limits: `snap_strain` in `printing/fits.yaml`. Gaps, `rest` and `press`: estimates.
