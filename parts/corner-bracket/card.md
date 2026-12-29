---
summary: L-bracket with two ribs that joins a shelf or panel to a wall or another panel, for M4 screws in the wood inserts, M3, or a measured wood screw
kind: standalone part (body Bracket)
status: untested
---
# Corner bracket

In use, joining two panels:

![Bracket in the corner of two panels, with its four screws](assets/assembled.png)

As it prints, with the wall leg on the bed:

![One bracket on the bed](assets/preview.png)

Two legs with two screw holes each, and a rib along each side. The space between the ribs is open, so a straight screwdriver reaches every screw.

**Use it** under a light shelf (at least two brackets), or to hold two panels square. It works with the ribs below the shelf or above it.
**Don't use it** where a failure could hurt someone or break something dear, near heat, or for a load nobody has tested: see Strength.

## The screws
| Preset | `clear_d` | `head_d` | `cone_angle` | For |
|---|---|---|---|---|
| `M4` (default) | 4.7, `printing/fits.yaml` | 8, example | 0 | M4 with a flat underside, into the wood inserts |
| `M3` | 3.6, `printing/fits.yaml` | 5.5 | 0 | The M3 socket screws on hand |
| `example countersunk 4` | 4.7 | 7.5, example | 90 | A 4 mm countersunk wood screw |

The hole and head sizes are the ones `screw-hole` uses, but the holes belong to the bracket, so all of them are parameters.

**With the M4 wood inserts, in printed panels**
- Cut a `wood-insert-hole` (preset `M4x10`) in the panel at each hole, its origin on the panel's face. From the corner they are at `hole_in` and at the leg's length - `hole_end`: 18 and 40 by default.
- The panel must be thicker than the 11.5 deep hole: 15 was used in the check. Keep about 3 mm of plastic around each hole.
- Screw length: at most `leg_t` + 11.5 (16.5 by default), so M4 x 14 or 16. **No M4 screw is in `hardware/fasteners.yaml`:** ask the user what is there, and measure its head.

**With any wood screw, into wood.** Measure the screw, don't guess, and set:
1. `clear_d` = diameter over the thread + 0.7. Holes come out smaller than drawn on this printer: the proven M2 and M3 holes are thread + 0.6.
2. `head_d` = widest part of the head, or of the washer under it.
3. `cone_angle` = 0 if the head is flat underneath. For a countersunk head its full angle, 90 for metric screws; the cone is made 0.6 wider than the head.
4. Check `room` (more than `recess_d`), and for a countersunk head that `cone_h` leaves 1.5 of `leg_t` (estimate).

The screw must be shorter than `leg_t` + the shelf's thickness. In a brick or plaster wall the plug decides what it holds, not the bracket.

## Placing it
The wall is the plane x = 0, the shelf's underside is z = 0, and y = 0 is the middle. The bracket is at x > 0, z < 0. For a bracket standing on a floor or shelf, turn it 180 degrees about X.
**Screwdriver:** anything straight up to `driver_max` thick reaches every screw, also with the other screws in if their heads are no higher than `corner`: 18 mm by default. A thicker handle must stay outside the bracket, so the
bit and its holder must stick out further than the other leg is long. An 11 mm bit holder (estimate) is checked at both ends of the ranges.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `wall_l`, `shelf_l` | 50, 50 | 40 to 120 | Length of the leg on the wall, and under the shelf |
| `width` | 24 | 20 to 60 | Width of the bracket |
| `leg_t` | 5 | 3 to 8 | Thickness of both legs |
| `rib_t` | 3 | 2 to 6 | Thickness of each rib |
| `corner` | 4 | 2 to 6 | 45° filling in the inside corner |
| `hole_in` | 18 | 17 to 30 | From the corner to the first hole in each leg |
| `hole_end` | 10 | 7 to 12 | From the end of a leg to its second hole |
| `clear_d` | 4.7, `printing/fits.yaml` | 2.6 to 6.8 | Hole the screw passes through |
| `head_d` | 8, example | 3.8 to 12 | Widest part of the head or washer |
| `cone_angle` | 0 | 0, or 60 to 120 | Countersunk head: full angle of its cone |
| `lead` | 0.2 | 0 to 1 | Chamfer where the screws go in, to guide them. A flat head rests around it, so keep it small. Ignored with `cone_angle` |
| `lead_out` | 0.4 | 0 to 1 | The same against the wall and shelf: one of these sides lies on the bed, where the first layers spread |
| `relief` | 1 | 0.5 to 2 | Bevel on the outside corner, for paint or filler in the corner |
| `edge` | 1 | 0.4 to 1.5 | Bevel on the outside edges a hand touches. At most half of `rib_t` |

Worked out, don't edit: `recess_d`, `cone_h`, `room` (between the ribs), `driver_max`.
The ranges are independent in SolidCraft, the sizes aren't. Keep `room` above `recess_d` and above the screwdriver, and the two holes of a leg at least `recess_d` + 1 apart.

## Rib shape and print direction
Simulated before choosing, in PETG Basic, all with 50 mm legs 5 thick and the load on the last 10 mm of the shelf leg. In kg until the weakest spot starts to fail, not safe limits:

| Shape | Width | Wall screws | On its side | Wall leg on the bed | Shelf leg on the bed | On the ribs' slope |
|---|---|---|---|---|---|---|
| No rib | 24 | 2 | 6.7 | 6.5 | 7 | 6 |
| One rib at the side, 4 thick | 24 | 2 | 20.8 | 19.6 | 23.1 | 24.5 |
| One rib at the side, 6 thick | 24 | 2 | 24.7 | 21.2 | 26.4 | 27.4 |
| Two ribs at the sides, 2 thick | 24 | 2 | 39.6 | 38.7 | 38.2 | 40.1 |
| **Two ribs at the sides, 3 thick** | 24 | 2 | 41.7 | **42.7** | 42.6 | 42 |
| One rib in the middle, 4 thick | 32 | 4 | 71.1 | 64 | 64.4 | 72.2 |
| Two ribs at the sides, 3 thick | 32 | 4 | 53.5 | 54.3 | 67.9 | 65.2 |

- **Two ribs at the sides, chosen.** With the same amount of plastic they hold 1.5 to 2 times as much as one rib, which lets the bracket twist.
- **A rib in the middle** needs a row of screws on each side of it: twice the screws and a third more width. Compare it only with the last row: with four wall screws it is about as
  strong as two ribs (between 5 % weaker and 33 % stronger) with less plastic. Two ribs were chosen because they need only two screws in the wall. For a wide, strong bracket a middle rib is worth a new part.
- **The print direction hardly matters** at the chosen size in PETG Basic: under 3 % between them here, less than the simulation can tell apart. The plastic gives way around the screw heads, not at the corner.
- **On its side** is the usual advice for a bracket, but the upper rib would hang in the air. Only a one-rib bracket prints that way, at half the strength.
- **On the ribs' slope** it stands on two narrow edges with everything at 45°. No gain.
- So: **wall leg on the bed**. It gives a flat back, no supports, and a large first layer. The shelf leg on the bed is just as good.

These rows are from a simpler model without bevels, so they differ a little from the Strength section.

## Print
Wall leg on the bed, no supports. The roofs of the shelf leg's holes are the only overhang, and stay under 7 mm across. PETG, 0.2 mm layers.
Use the `solid` recipe from `guides/PRINTING.md`: 4 walls, 100 % infill, pattern `zig-zag`. The simulation assumes solid plastic, and 4 walls alone leave it hollow inside (16 g instead of 20 g).

## Test print
`test.3mf` is one bracket at the default size. Screw its wall leg to something solid with two screws, flat heads or washers up to 8 across. Ask for the screws first if they aren't 4 mm.
1. Do the screws drop through, and does a screwdriver reach all four holes?
2. Does it sit flat on both faces, right into the corner?
3. Mount it with the shelf leg on top and the ribs below. Hang a weight from the outer hole of the shelf leg, low over the floor and away from feet: 5 kg, then 10, then 14, one hour each. Measure how far the end has dropped.
4. Take it off. White marks or cracks around the wall screws or at the corner?

Good: 14 kg for an hour, back to its shape afterwards, no marks. That checks the simulated safe limit for a short time in this position only. It doesn't show where the bracket breaks, or what it carries for months.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Shelf on top, weight at its end.** The weight presses on the last 10 mm of the shelf leg. The wall leg is held under the heads of its two screws.

![Shelf on top, weight at its end](assets/strength.png)

| Filament | wall leg on the bed | shelf leg on the bed | on the ribs' slope |
|---|---|---|---|
| PETG Basic | 40.9 kg, safe **14 kg** (plastic yields) | 42 kg, safe **14 kg** (layers part) | 45.4 kg, safe **15 kg** (plastic yields) |
| PETG Matte | 31.1 kg, safe **10 kg** (layers part) | 31.1 kg, safe **10 kg** (layers part) | 32.3 kg, safe **11 kg** (layers part) |
| PLA Basic | 34.2 kg, safe **11 kg** (plastic yields) | 37.5 kg, safe **12 kg** (plastic yields) | 37.7 kg, safe **13 kg** (plastic yields) |
| PLA Translucent | 30.5 kg, safe **10 kg** (layers part) | 30.5 kg, safe **10 kg** (layers part) | 32.7 kg, safe **11 kg** (layers part) |

**Bracket above the shelf.** Turned over, with its ribs above the shelf: the weight hangs on the outer shelf screw and opens the corner. Held the same way. The picture is upside down.

![Bracket above the shelf](assets/strength-2.png)

| Filament | wall leg on the bed | shelf leg on the bed | on the ribs' slope |
|---|---|---|---|
| PETG Basic | 38.5 kg, safe **13 kg** (layers part) | 40.6 kg, safe **14 kg** (layers part) | 39.7 kg, safe **13 kg** (layers part) |
| PETG Matte | 27.9 kg, safe **9.3 kg** (layers part) | 29.3 kg, safe **9.8 kg** (layers part) | 28.1 kg, safe **9.4 kg** (layers part) |
| PLA Basic | 34.4 kg, safe **11 kg** (layers part) | 36.4 kg, safe **12 kg** (layers part) | 35.3 kg, safe **12 kg** (layers part) |
| PLA Translucent | 27.7 kg, safe **9.2 kg** (layers part) | 29.1 kg, safe **9.7 kg** (layers part) | 28.1 kg, safe **9.4 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Nothing is printed yet. No load was ever tested, and a shelf's load that stays on for months is not simulated: plastic slowly gives way.
- **The Strength numbers are for the default `M4` preset, with heads 8 across.** The presets `M3` and `example countersunk 4` have smaller heads and were not simulated: expect less.
- The simulation holds the wall leg under both screw heads. A loose screw, a small head or one screw only gives far less. It doesn't know if the wall holds the screw.
- Checked in CAD: calculated volumes at the presets and both ends of the ranges; where all four holes are, with pins; every screw and a screwdriver at four sizes; on two panels with M4 wood inserts.
- Not checked: loads from the side, a bracket with uneven legs under load, and other sizes than the default under load.

## Results
None yet.

## Sources
- Example heads: 4 mm wood screws of DIN 7996 (8 wide) and DIN 7997 (7.5 wide), from the tables named in the card of `keyhole-mount`. Not measured.
- Screwdriver, wall thicknesses and distances: estimates. Own design.
