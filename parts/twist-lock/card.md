---
summary: Twist lock (bayonet) for round parts from 20 to 120 mm. Push in, turn about 36 degrees, and it clicks
kind: feature (AddA + AddB + CutB)
status: untested
---
# Twist lock

Locked, cut through the middle. Right: a lug under its ledge. Left: a spring finger with its bump in the dimple:

![Locked, cut through the middle](assets/assembled.png)

The test print, socket and plug:

![Test print](assets/preview.png)

**Not sure which snap fit to use?** See [`guides/SNAP-FITS.md`](../../guides/SNAP-FITS.md).

**Use it** for round lids, covers, lamp or sensor heads and feet that come off by hand but must not pull off. The lugs carry the pull; the spring fingers only stop it turning by itself.
**Don't use it** where it must be tight: the locked parts have a little play, and water and dust get in. For jars use `screw-lid`. Nor where strong shaking or a twisting load could turn it open.

## Placing it
Origin on the axis, in the plane where the two parts meet. +Z points out of the socket. It is drawn **locked**.

- **Part A (lid):** join `AddA`, a tube with lugs and fingers. It reaches 1 mm into the lid, so the lid must be thicker than that.
- **Part B (base):** join `AddB`, the collar, then cut `CutB`. The collar's foot is at `-socket_h`: let it stand on, or reach into, your base. For a socket sunk in solid plastic, leave `AddB` out.
- **It locks clockwise, seen from the lid.** Put a mark on both parts for open and locked.
- It goes in at any of three positions, 120 degrees apart. If the lid must sit one way round only, this part can't do that.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `d` | 40 | 20 to 120 | Outside diameter of the plug's tube, without lugs |
| `wall` | 1.6 | 1.2 to 2.4 | Wall of the tube and fingers. Thicker is stronger and makes the plug longer |
| `lug` | 1.6 | 1.2 to 2.5 | How far the lugs stick out |
| `lug_angle` | 30 | 15 to 40 | Width of a lug, and most of the turn |
| `cover` | 2 | 1.5 to 5 | Plastic above the ledge, which carries the pull |
| `finger` | 6 | 4.5 to 8 | Width of a finger. On a small plug it gets narrower by itself: read `finger_w` |
| `click` | 0.3 | 0.2 to 0.5 | How far the fingers are pressed in while turning. More clicks harder and makes the plug longer |
| `collar` | 2 | 1.6 to 5 | Wall of the collar outside the lugs |
| `gap` | 0.5 | 0.3 to 0.6 | Total play in the socket: `peg_sliding` in `printing/fits.yaml`, proven for a plain peg |
| `slack` | 0.2 | 0 to 0.4 | How far the locked parts can move apart. `snap_fit` in `printing/fits.yaml`, a guess |

Read back for your design: `plug_h` (how deep the plug goes, 16.7), `socket_h` (17.2), `collar_d` (outside of the collar, 47.7) and `turn_angle` (36.4). Inside the plug, `d` - 2 x `wall` stays free.

**The fingers can't be overstrained.** They stand up in print, so they bend across the layers. Their length is worked out for 1 % strain with the bump pressed in level with the tube, and the socket stops them there.

## How hard it turns
Estimates for PETG with friction 0.4, to get past the click, not tested:

| `d` | To turn it | With the hand on the collar's diameter |
|---|---|---|
| 20 | 0.08 Nm | about 0.6 kg |
| 40 | 0.17 Nm | about 0.7 kg |
| 100 | 0.5 Nm | about 0.9 kg |

That is a light click. For a firmer one use a larger `click` or `wall`. The pull it holds is under Strength.

## Print
Plug with the lid flat on the bed and the tube up; socket upright. PETG, 0.2 mm layers, recipe `standard`, no supports. Lugs and ledges slope at 45 degrees. Put the seam away from the lugs if it catches.

## Test print
`test.3mf`: about 39 min and 16 g by the slicer, with `d` 30. The two square plates line up when it is locked.
1. Push the plug in and turn it clockwise. Does it go in freely, and do you feel the click?
2. Does it stay locked when you shake it? Does the lid rattle?
3. Pull hard, straight. Does it hold?
4. Open and lock it 20 times: any white marks on the fingers, or a weaker click?

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Lid pulled straight off, the plug.** The plug is held at its top and the ledge pushes on the lugs, square to their slope. 40 mm, all three lugs carrying alike: a crooked pull puts more on one. **Not simulated:** twisting it hard, and the parts it is joined to.

![Lid pulled straight off, the plug](assets/strength.png)

| Filament | standing, as it prints |
|---|---|
| PETG Basic | 51.1 kg, safe **17 kg** (layers part) |
| PETG Matte | 38 kg, safe **13 kg** (layers part) |
| PLA Basic | 45.7 kg, safe **15 kg** (layers part) |
| PLA Translucent | 37.1 kg, safe **12 kg** (layers part) |

**Lid pulled straight off, the socket.** The collar is held at its foot and the lugs push up on the ledge. 40 mm, all three lugs carrying alike: a crooked pull puts more on one. **Not simulated:** twisting it hard, and the parts it is joined to.

![Lid pulled straight off, the socket](assets/strength-2.png)

| Filament | standing, as it prints |
|---|---|
| PETG Basic | 66.7 kg, safe **22 kg** (plastic yields) |
| PETG Matte | 55.8 kg, safe **19 kg** (layers part) |
| PLA Basic | 55.4 kg, safe **18 kg** (plastic yields) |
| PLA Translucent | 54.3 kg, safe **18 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Checked in CAD at seven sizes, with both ends of all ranges: volumes, locked without touching, and that lugs, stops and bumps catch by the calculated volume. Without its bumps, the plug turns open in four steps and lifts out in four without touching. The bending fingers are only calculated.
- Not checked: how it feels, wear, and a lid pried up at one side, which puts most of the load on one lug.
- The slits are 1 wide. If strings of plastic close them, the fingers can't bend.
- A long thin plug can be bent off its lid: its layers are pulled apart.

## Results
None yet.

## Sources
- Strain limit and beam formula: see the sources in [`snap-latch`](../snap-latch/card.md). Hand formula with an allowance for the curve of the finger.
- The bayonet is a common joint, as on lamps and camera lenses. Own design.
