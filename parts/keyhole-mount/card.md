---
summary: Keyhole that hangs a part on a screw in the wall, for flat, pan or countersunk heads. Measure the screw first
kind: feature (Cut only)
status: untested
---
# Keyhole mount

In use, cut through the middle: the wall is on the left, and the screw head sits behind the lip:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

The screw's head goes in through the wide hole. The part then drops, the shank slides into the narrow slot, and the lip holds the head.

**Use it** for light things that hang on a wall and must come off again, with a flat back at least `deep` + 2 thick (7.8 for the pan example).
**Don't use it** where the part can be pushed up or knocked (it lifts off), on a ceiling, or where something falling could hurt anyone: no load was ever tested, the Strength section is a simulation.
For a part that stays put, use `screw-hole`.

## The screw
**The defaults are examples, not the user's screws.** Ask the user to measure the screw, and set `head_d`, `head_h`, `shank_d` and `cone_angle`.

| Preset | `head_d` | `head_h` | `shank_d` | `cone_angle` | From |
|---|---|---|---|---|---|
| `example pan 4` (default) | 8 | 2.8 | 4 | 0 | 4 mm wood screw, DIN 7996 |
| `example countersunk 4` | 7.5 | 2.2 | 4 | 90 | 4 mm wood screw, DIN 7997 |

- **Flat underneath** (pan, round, button, hex): `cone_angle` 0. With a washer, `head_d` is the washer and `head_h` includes it.
- **Countersunk:** set `cone_angle`. The lip then slopes like the head, so the head bears on a face and not on an edge.
- One keyhole takes a range of screws. The pan example holds any flat head from 6.6 to 8 wide and up to 2.8 high, with a shank up to 4.
- `hold` is how far the lip reaches under the head on each side (1.7 for the pan example). Keep it at 1 or more (estimate).

**How far to drive it in:** leave the top of the head `deep` - 0.5 away from the wall (5.3 for the pan example, 4.7 for the countersunk one).
It works up to 0.5 further out or in. Too far in and the lip doesn't fit behind the head; too far out and the part doesn't touch the wall.

## Placing it
- Origin on the back of the part, **where the screw sits when the part hangs**. +Z points out of the back, towards the wall.
- **+Y is up when it hangs.** The wide hole is at y = -`travel`, below the seat. There is no `Add`: only cut `Cut`.
- For a back in the plane y = 0 facing -Y, with Z up, insert it with `"axis": [1, 0, 0], "angle": "90 deg"`.
- **Thickness:** at least `deep` + 2, which leaves 2 mm behind the head. Leave 4 mm around the channel. Both are estimates.
- The part goes on `travel` higher than it ends up: keep that space free above it.
- Put the seat above the part's centre of gravity, near the top, or the part tips away from the wall.

**Two side by side:** give both the same height, as far apart as the part allows, and at least `wide` + 4 between centres. The distance between the
origins is the distance between the screws. It may be wrong by up to `slot_extra` (0.6). For more, raise `slot_extra` and check that `hold` stays at 1 or more.
A height difference between the screws tilts the part. Mark the wall through a paper print of the back.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `head_d` | 8, example | 5 to 16 | Widest part of the head |
| `head_h` | 2.8, example | 1 to 8 | Height of the whole head, cone included |
| `shank_d` | 4, example | 2.5 to 8 | Screw diameter over the thread |
| `cone_angle` | 0 | 0, or 60 to 120 | Countersunk head: full angle of its cone, 90 for metric screws. 0 = flat underneath |
| `travel` | 10 | 9 to 30, and at least `head_d` + `head_extra` | How far the part drops onto its seat |
| `lip` | 2 | 1.2 to 5 | Plastic between the wall and the head: it carries the part. Estimate |
| `head_extra` | 1, `printing/fits.yaml` | 0.5 to 2 | Entry hole and channel wider than the head |
| `slot_extra` | 0.6, `printing/fits.yaml` | 0.3 to 1.5 | Slot wider than the shank |
| `head_room` | 1, `printing/fits.yaml` | 0.5 to 3 | Channel deeper than the head: how exactly the screw must be driven |
| `above` | 1 | 0.5 to 30 | Space cleared outside the back |

Worked out, don't edit: `wide` (hole and channel), `slot`, `cone_h`, `deep` (whole cut), `hold`.
The ranges are independent in SolidCraft, but the screw isn't: `head_d` must be at least `shank_d` + `slot_extra` + 2 to be held.

## Print
| Back of the part | What hangs over | |
|---|---|---|
| On the bed | The end of the channel, behind the head: a flat bridge `wide` across (9 for the pan example, up to 18). The lip lies on the bed | Good. A slightly sagging bridge only uses up `head_room` |
| Upright, +Y up or down | Only the round end of the channel and slot, steeper than 45° over its last part | Good. Layers run across the lip, so it splits more easily: use `lip` 3 for anything heavier (estimate) |
| Facing up | The lip itself, flat and in the air, 2.2 wide on each side of the slot | Not for flat heads. With `cone_angle` 90 or less it slopes and has no overhang past 45° |

Use 4 walls. No supports in any of these: they can't be taken out of the channel.

## Test print
`test.3mf` has both examples: the pan one with its back on the bed, the countersunk one with its back upright. Find a screw that fits an example (see
"The screw"), or ask for the test with the measured screw. Drive it into scrap wood, hang each block 20 times and pull on it. Good means: it goes on
without looking, drops all the way, doesn't come off when pulled straight, and the lip shows no white marks or cracks.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Hanging on one screw.** The part's weight pulls it down, so the screw pushes up on the end of the slot.

![Hanging on one screw](assets/strength.png)

| Filament | back on the bed | upright |
|---|---|---|
| PETG Basic | 31.5 kg, safe **11 kg** (plastic yields) | 27.4 kg, safe **9.1 kg** (layers part) |
| PETG Matte | 28.2 kg, safe **9.4 kg** (plastic yields) | 21 kg, safe **7 kg** (layers part) |
| PLA Basic | 25.6 kg, safe **8.5 kg** (plastic yields) | 24.4 kg, safe **8.1 kg** (layers part) |
| PLA Translucent | 36.3 kg, safe **12 kg** (plastic yields) | 20.1 kg, safe **6.7 kg** (layers part) |

**Pulled off the wall.** The screw's head pulls on the lip from behind.

![Pulled off the wall](assets/strength-2.png)

| Filament | back on the bed | upright |
|---|---|---|
| PETG Basic | 45.8 kg, safe **15 kg** (layers part) | 46.5 kg, safe **15 kg** (plastic yields) |
| PETG Matte | 33.2 kg, safe **11 kg** (layers part) | 36.2 kg, safe **12 kg** (layers part) |
| PLA Basic | 40.9 kg, safe **14 kg** (layers part) | 39 kg, safe **13 kg** (plastic yields) |
| PLA Translucent | 32.8 kg, safe **11 kg** (layers part) | 35.7 kg, safe **12 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
Checked in CAD: calculated volumes at the defaults and at both ends of the ranges; a stand-in screw goes in, slides and seats without touching, for both
examples and the largest heads; pulled straight out from the seat, the lip stops it. Not checked: real strength, the screw's hold in the wall, how it feels, the bridge in a real print.
Nothing stops the part from being lifted off.

## Results
None yet.

## Sources
- Head sizes: DIN 7996 and DIN 7997 tables at [fasten.it](https://fasten.it/norms/norm/din_7996) ([countersunk](https://fasten.it/norms/norm/din_7997)). The tables of
  [Aspen Fasteners](https://www.aspenfasteners.com/content/pdf/Metric_DIN_7997_spec.pdf) give the same sizes, and "approximately 90°" for the cone. Not the standards themselves. Opened 2026-12-28.
- Gaps, lip and wall thickness: estimates.
