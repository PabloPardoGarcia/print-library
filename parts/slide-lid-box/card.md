---
summary: Box with a lid that slides in a dovetail along both sides and clicks shut, any size, no hardware
kind: standalone (Box + Lid)
status: untested
---
# Slide-lid box

The box at its default size, partly open, and closed and cut across to show the lid in its grooves:

![assembled](assets/assembled.png)

The test print, a low box and three lids:

![preview](assets/preview.png)

**Use it** for a box that opens often and without tools: parts, cards, a small kit.
**Don't use it** where the lid must be dust- or watertight (it has two slots beside the click arms), where it must stay shut when dropped or
in a bag (the click's hold is not tested), or where nobody can reach the front: the lid needs its own length of free space there. For a lid that is screwed down: `screw-box`.

## Using it
Insert `part.sc` with your sizes in `parameters`. It gives the bodies `Box` and `Lid`, closed. The origin is the middle of the **front edge** of the
underside; the lid slides in along +Y and out along -Y. `inner_l` is along the slide. Then join and cut your own features on `Box` and `Lid`.

- Keep the grooves, the ledge the lid lies on, and everything above `rim` (`floor_t` + `inner_h`) free: the lid passes there.
- The opening is a little narrower than the inside, because the walls lean in over the lid: 49.8 at the default inside width of 50, and
  `inner_w` + 2.4 + 1.73 x `gap` - 1.155 x `lid_t` in general.
- The front wall is as thick as the others and ends where the lid lies on it. The lid's front end, as wide as the box, replaces its top and the front corners.

## Keeping it shut
- **Click (default).** On each side a bump on a bending arm in the lid drops into a notch in the wall. Its feel shouldn't depend much on the box's size, only on
  `click`, `gap` and `lid_t`. The bump grows with `gap`, so a looser lid clicks the same. `click` = 0 leaves out bumps, arms, slots and notches.
- **Friction.** `click` = 0 and `gap` = 0.1 (`dovetail_snug` in `printing/fits.yaml`). Only for short lids: a long one may bind.
- **Magnets.** `click` = 0, `lid_t` = 5, and two `6x2 open` pockets of `magnet-pocket` with `push` = 0. With the default `wall` = 3.2:
  1. Join a block of 10.2 x 10.2 to `Box`, against the inside of the front wall, from the floor up to `rim`: corner at (-5.1, `wall`, `floor_t`).
  2. Insert a pocket at (0, `wall` + 5.1, `rim`) and cut it from `Box`. Insert another at the same place, turned 180 degrees about X, and cut it from `Lid`.
  3. Read `magnet-pocket` on polarity. The lid's pocket opens on the bed, so its roof is a 6.4 mm bridge. The magnets lie 0.4 apart; their pull isn't known.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `inner_l`, `inner_w`, `inner_h` | 80, 50, 25 | 30 to 240, 25 to 240, 5 to 200 | Inside: along the slide, across it, and height up to the lid |
| `wall` | 3.2 | 3 to 6 | Walls. The grooves are cut into them, so they can't be thinner |
| `floor_t` | 2 | 1.2 to 5 | Floor |
| `lid_t` | 3 | 2.4 to 5 | Lid, and depth of the grooves |
| `corner_r` | 3 | 2 to 6 | Outside corners, as far as there is room: see below |
| `edge` | 0.8 | 0.4 to 1 | Chamfer around the outside, top and bottom |
| `grip` | 1 | 0 to 1 | Depth of the thumb recess in the lid. 0 = none |
| `gap` | 0.5 | 0.1 to 0.6 | **Total** play of the lid, half on each side, square to the faces: `dovetail_sliding` in `printing/fits.yaml` |
| `click` | 0.35 | 0 to 0.5 | How far the bump sits behind the edge of its notch, on each side, square to the slanted face: `slide_lid_click` in `printing/fits.yaml`. A guess |

**`corner_r` is limited, without a message.** A larger radius would thin the corner where the grooves meet at the back. The parameter `corner` is the
radius really used: it leaves 1.2 mm there. The largest with a gap of 0.5 is 2.4 for a 3 wall, 3.1 for 3.2, 5.9 for 4, and 6 from 4.1 up.
At the front the grooves start behind the rounding.

`strain_percent` is how much the arms bend at worst: 1.7 at the defaults and 2.1 with `click` and `gap` both at 0.5. Keep it under 2.1, `snap_strain` in `printing/fits.yaml`:
**with `gap` at 0.6, `click` may be 0.4 at most.** SolidCraft doesn't warn.

At rest the lid lies on the ledge. From there it can lift 1.5 x `gap` (0.75) and move sideways 0.87 x `gap` (0.43) each way, and then it is stopped.

## Long and wide lids
Every size in the ranges fits on the bed and is right in CAD. **Nobody knows yet how long a lid can be before it binds.**

- A lid that is bowed lengthwise by more than about 1.5 x `gap` (0.75 mm at 0.5) touches the ledge and the slanted sides at once. The gap stays the same, while a bow
  from warping usually grows with length, so a long lid is the more likely one to stick.
- The test lid is 34 mm long. For a box much longer than that, print the lid first and lay it on a flat table: if it rocks or lifts by more than 0.5 mm,
  raise `gap` to 0.6 (not tried) or `lid_t`. The default 0.5 was only tried on a joint 14 mm long.
- Long side walls can also bow in or out, by an amount the test doesn't show.
- A wide lid sags or bends when pressed in the middle: use a thicker `lid_t`. How much is not calculated.

## Print
Box upright, lid flat as it is in `part.sc`, wide side down. No supports: nothing hangs over by more than 45 degrees. 0.2 mm layers, 3 walls, as the gap was measured.
Clean any brim off the lid's sides. The arms lie flat, so their layers run along them.

The thinnest places at the defaults: 1.57 beside the foot of the groove, 1.22 at the first millimetre of its entry and 1.05 behind the notch.
With a 3 mm wall, and `gap` and `click` at 0.5, only 0.67 is left behind the notch: use a thicker wall there.

## Test print
`test.3mf`, 69 x 79 mm and 9 mm high, 11 cm³ of plastic at most. Its `gap` is the 0.5 that slid on `joint-gauge`. One low box with both grooves and the stop, and three
lids with a `click` of 0.2, 0.35 and 0.5 marked on them. The notches fit the largest, so the other two have a little more play when shut.

1. Slide each lid in. Good: it finds its way in, and moves with one finger until the click.
2. Push it shut. Good: you feel it click, and it stops with its front level with the box, within about 0.3 mm.
3. Turn the box over and shake it. Good: it stays shut.
4. Push it open with a thumb in the recess. Good: it opens without a second hand pulling, and the thumb doesn't slip.
5. Shut and half open, pull the lid up. Good: it stays in.
6. Take the best one and open and shut it 20 times. Good: it feels the same, and the arms show no white lines or cracks.

Report which lids stay shut, which is the nicest to open, and anything that sticks.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Lid pressed in the middle.** A 20 mm wide spot in the middle of the closed lid is pressed down, on a box 80 x 50 mm inside. A larger box holds less.

![Lid pressed in the middle](assets/strength.png)

| Filament | lid flat |
|---|---|
| PETG Basic | 48.2 kg, safe **16 kg** (plastic yields) |
| PETG Matte | 43.2 kg, safe **14 kg** (plastic yields) |
| PLA Basic | 39.8 kg, safe **13 kg** (plastic yields) |
| PLA Translucent | 56.6 kg, safe **19 kg** (plastic yields) |

**Box lifted by its lid.** The lid pulls up on the grooves, evenly along both sides. The box's underside is held.

![Box lifted by its lid](assets/strength-2.png)

| Filament | box upright |
|---|---|
| PETG Basic | 27.8 kg, safe **9.3 kg** (layers part) |
| PETG Matte | 20.4 kg, safe **6.8 kg** (layers part) |
| PLA Basic | 25 kg, safe **8.3 kg** (layers part) |
| PLA Translucent | 20.2 kg, safe **6.7 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Nothing is printed. The click's size, the arms (14 long, 1.8 thick), the grip and all wall thicknesses are estimates.
- Checked in CAD, without the click, at the default size, at both ends of all ranges and in the smallest box with the thickest lid and largest gap: the slide over its whole length, the stop,
  the ledge, how far it lifts shut and half open, the room on each side. With the click: that the bumps catch, and are free of the box again outside.
- Not checked: the force of the click, wear, strength of the walls beside the grooves, warping, and a lid that tilts when it is almost out.
- The strain is worked out for a simple straight arm. It ignores the extra stress in the square corner at the arm's root.

## Results
None yet.

## Sources
- Angle, corner cut, lead-in and gap: `joint-gauge`, through `dovetail-slide`. The lid isn't made from `dovetail-slide` itself, because a linked part's sizes are fixed numbers and
  wouldn't follow the box, and because its lead-in would hang over the bed under a flat lid.
- Strain limit: `snap_strain` in `printing/fits.yaml`, which names its sources (Prusament PETG data sheet and Bayer's snap-fit guide).
