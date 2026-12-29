---
summary: Round jar with a screw-on lid, any size, closes in three quarters of a turn, no hardware
kind: standalone (Jar + Lid)
status: untested
---
# Screw-lid jar

The jar at its default size, closed and cut through the middle:

![Closed jar cut through the middle](assets/assembled.png)

The test print, one small jar and three lids:

![Test print](assets/preview.png)

**Nothing here has been printed.** The gap in the thread is a guess until the test print is done.

**Use it** for dry things in a round container that must stay shut when it falls over: screws, inserts, beads, small parts.
**Don't use it** for food or drink: nothing here is meant or checked for contact with food, and the grooves between layers and in the thread can't be cleaned well.
**It isn't watertight or airtight.** The lid lies on the rim without a seal, and printed walls can leak too. For a box that isn't round: `screw-box`, `slide-lid-box`.

## Using it
Insert `part.sc` with your sizes in `parameters`. It gives the bodies `Jar` and `Lid`, closed. The origin is the middle of the jar's **underside**, +Z up. Then join and cut your own
features on `Jar` and `Lid`.

- Leave the outside of the jar free from `skirt` up to `top`: the lid goes there. The parameter `skirt` is the height of the closed lid's lower end. Nothing may stick out
  under it either, up to the lid's own width.
- The whole inside of the jar is free, and the opening is as wide as the inside.
- Don't make the lid's top or the rim uneven: the lid stops where they meet.
- To print the lid, turn it over: `"axis": [1, 0, 0], "angle": "180 deg"`.

## How the thread works
Right-handed, two starts, so the lid can go on in two positions. One turn moves it by 2 x `pitch` (9 mm). Each ridge is three quarters of a turn long, so the lid is off after
270 degrees, and going on it can take up to half a turn more to find a start. The jar's rim stops the lid. About 14 degrees further the flanks press on each other, and it is tight.

The ridges are trapeziums with 45 degree flanks, the same on jar and lid, with flat crests 1.05 and 0.84 wide. They end in a slope that stops 0.4 high, so nothing tapers to an edge.

**`gap` is the total play on the diameter**, as in `joint_gap`: every face of the lid's thread is moved out by half of it, square to itself. The jar doesn't change with it, so a jar
fits lids with other gaps. At 0.5 the lid can move 0.25 sideways each way, and 0.35 up and down each way in the thread. Flanks overlap by 0.95 mm on each side, and at least 0.7
when the lid is pushed over.

The jar of the test print and a lid as they are printed, cut through the middle:

![Ridges of the jar and of a lid lying on its top](assets/cutaway.png)

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `inner_d`, `inner_h` | 50, 40 | 20 to 120, 20 to 200 | Inside diameter and height of the jar |
| `wall` | 2 | 1.6 to 4 | Wall of the jar, and of the lid behind its grooves |
| `floor_t` | 2 | 1.2 to 5 | Floor of the jar and top of the lid |
| `pitch` | 4.5 | 4 to 8 | Height from one ridge to the next |
| `thread_h` | 1.2 | 0.8 to 2.4 | How far the ridges stick out. **Limited to `pitch` / 2 - 0.8, without a message**: `depth` is what is really used |
| `gap` | 0.5 | 0.2 to 1 | **Total** play of the thread, see above: `screw_thread` in `printing/fits.yaml` |
| `edge` | 0.6 | 0.4 to 1 | Chamfer around the jar's underside and the lid's top |
| `grip` | 0.8 | 0 to 1.2 | Depth of the grooves around the lid, one every 8 mm or so. 0 = smooth |

- The lid is wider than the jar: `inner_d` + 4 x `wall` + 2 x `depth` + `gap` + 2 x `grip`, 62.5 at the defaults.
- The lid's skirt is 2.5 x `pitch` + `depth` + 2.2 high, 14.65 at the defaults. **`inner_h` + `floor_t` must be more than that**, or the lid reaches the table before it is shut:
  look at `skirt`, it must be above 0. With the coarsest thread (`pitch` 8, `thread_h` 2.4) `inner_h` must be about 25.

## Print
Jar upright, lid with its top on the bed, as in the test print. No supports: the flanks hang over by 45 degrees and nothing by more. 0.2 mm layers, 3 walls (suggested, not tried).
Put the seam where it doesn't matter, or `aligned`: a seam blob on the flanks feels like a tight thread.

## Test print
`test.3mf`: one jar (24 inside, 31 high) and three lids with 0.3, 0.5 and 0.7 on the inside of their tops. About 19 cm³ of plastic at most, all PETG Basic, 0.2 layers, 3 walls. The jar is
complete and can be used afterwards. With a lid shut, 16.5 mm of it sticks out to hold.

1. Screw each lid on and off once, without force. Some may be stiff the first time.
2. Good: it finds its start within half a turn, turns with two fingers, and stops on the rim.
3. Shut it hand-tight, turn the jar upside down and shake it. Then pull the lid straight up. Good: it stays on.
4. Take the best one and open and shut it 20 times. Good: it feels the same, and there is no white dust or worn ridge.
5. Look at the undersides of the ridges, on the jar and in a lid. Good: no hanging threads of plastic.

Report which lids turn freely, which wobble, and which is the nicest. If none turns, say how far each one went.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Lid pulled straight off: the lid.** Jar 50 mm wide inside, closed. The jar's ridges press down on the lid's, square to the flanks, while the lid's top is held. The jar isn't shown: its thread held more.

![Lid pulled straight off: the lid](assets/strength.png)

| Filament | top on the bed |
|---|---|
| PETG Basic | 288 kg, safe **96 kg** (plastic yields) |
| PETG Matte | 269 kg, safe **90 kg** (plastic yields) |
| PLA Basic | 236 kg, safe **79 kg** (plastic yields) |
| PLA Translucent | 274 kg, safe **91 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Nothing is printed. The gap, the size of the ridges, the grip and the walls are estimates.
- Checked in CAD, at the default size, in the smallest jar and in the largest one: the lid screws off with nothing touching, also when it is lifted by 95 % of its play, and
  it can't come off without turning. Both pieces match volumes worked out by hand at both ends of all ranges.
- Not checked: the force to close it, whether it loosens by itself when shaken or carried, wear, warping of a wide lid, or a thread crossed by putting the lid on crooked.
- One gap is meant for all sizes. The test is 24 mm wide: a jar of 100 mm may come out less round and need more.
- **Don't plan a load on the thread.** Expect a real lid to hold much less than the simulation says. It spreads the pull evenly over both ridges and takes the walls as solid. It also leaves out that the lid stretches and the
  ridges can slip over each other: they only overlap by 0.95 mm.

## Results
None yet.

## Sources
The shape follows general practice for printed jar threads: 45 degree flanks, flat crests, coarse pitch, two starts. The sizes are our own, and no standard or other design was copied.
The gap starts from `joint_gap` in `printing/fits.yaml`.
