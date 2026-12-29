---
summary: Clip that holds one to eight cables side by side on a wall or under a desk, with one screw or double-sided tape. The cables click in
kind: standalone part (body Clip)
status: untested
---
# Cable clip

In use, with three cables and one screw:

![Three cables in a clip on a wall](assets/assembled.png)

The test print, four clips on their sides. The number is the opening in % of the cable's diameter:

![Four clips with different openings](assets/preview.png)

Each cable has its own slot between two arms. Push it in: the arms bend apart, and the hooks close over it. To take it out, pull it straight out, one end first.

**Use it** for round cables of one thickness, to keep them in place along a wall, a desk or inside a case.
**Don't use it** to take a pull on a cable (that is `cable-entry`), for flat cables, for cables that get hot, or for mains wiring in a wall.

## The cable
**The cables are unknown, so 5 mm is an example. Measure the cable and set `cable_d`.** The clip is made for that size:
- **Thinner:** goes in, but may fall out once it is thinner than `mouth` (4 mm by default).
- **Thicker:** up to `cable_d` + `cable_gap` it goes into the slot, but bends the arms past the strain limit: 2.6 % by the formula for 5.4 mm in the default clip, where 2.1 is the limit. Make a new size instead.
- Mixed thicknesses need one clip each.

The slot is deeper than the cable is thick, so the arms are long enough to bend. The cable can move a few mm in it. The hooks slope 45° on both sides, so by their shape
it takes about as much force to pull the cable out as to push it in.

## Fixing it
- **One screw:** the hole is beside the cable, or between the cables if there are more. The default is M3, flat under the head. For a wood screw, measure it and set `clear_d` = thread + 0.6 up to 3 mm, + 0.7 above that (estimate, as M4 in `printing/fits.yaml`), and `head_d` = widest part of the head.
  Countersunk: also set `cone_angle` to its full angle, 90 for metric screws, and `base_t` so that 1.5 is left under `cone_h`. A thread of 4 and a head of 7.5 are checked in CAD. Put the screw in before the cables.
- **Double-sided tape:** on the back, which is flat; leave the hole empty. The back is 21.8 x 10 for one cable and 39.9 x 10 for three. Set `width` higher for more tape.
  Press the clip on, and wait as long as the tape's maker says before pushing cables in. How well it holds is not tested.
- With one screw a long row can turn. Use tape as well from three cables on (suggested).

## Placing it
Origin on the back, on the screw's axis. +Z points away from the wall, the cables run along Y, the slots lie side by side along X.
Presets `1 cable` (default), `2 cables`, `3 cables` and `4 cables` set `count` only. Half the cables go on each side of the screw; an odd one goes to the right.
The nearest cable is at `first` (10.4), the next ones `pitch` (9.3) further. An 11 mm bit holder (estimate) fits between the arms.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `count` | 1 | 1 to 8 | Number of cables |
| `cable_d` | 5, example | 3 to 10 | Cable diameter. **Measure it** |
| `mouth_share` | 0.8, `printing/fits.yaml` | 0.6 to 0.9 | Opening between the hooks = `cable_d` x this. The test print settles it |
| `cable_gap` | 0.4, `printing/fits.yaml` | 0.2 to 1 | Slot wider than the cable, in total. The same value as in `cable-entry` |
| `arm_t` | 1.2 | 1 to 2.4 | Thickness of the arms. Thicker is stiffer, and makes the arms longer |
| `width` | 10 | 8 to 25 | Width along the cable. More than `recess_d`. Wider holds harder |
| `base_t` | 3.5 | 2.4 to 6 | Thickness of the base |
| `tab` | 13 | 12 to 25 | Room for the screw and the screwdriver |
| `clear_d` | 3.6, `printing/fits.yaml` | 2.6 to 5.7 | Hole the screw passes through |
| `head_d` | 5.5, `hardware/fasteners.yaml` | 3.8 to 10 | Widest part of the screw's head |
| `cone_angle` | 0 | 0, or 60 to 120 | Countersunk head: full angle of its cone |
| `lead` | 0.2 | 0 to 1 | Chamfer where the screw goes in, to guide it. The head rests around it, so keep it small. Ignored with `cone_angle` |

Worked out, don't edit: `mouth`, `half`, `hook`, `bend`, `fit_h`, `arm_l`, `strain_percent`, `tip`, `top` (height, 12.7 by default), `pitch`, `first`, `recess_d`, `cone_h`, and the row's ends.

## The arms can't be overstrained by a cable of the right size
Each arm moves `bend` = (`cable_d` - `mouth`) / 2. The file works out the arm's length from that: long enough for 1.5 x `arm_t` x `bend` / `arm_l`² to stay at 1.89 %,
which is 0.9 of the 2.1 % for layers along the arm (`snap_strain` in `printing/fits.yaml`, worked out, not measured). So a smaller opening gives a taller clip.

A simulation of the whole clip, with the hooks pushed apart by `bend`, gave less strain than the formula at every size tried:

| `cable_d`, `mouth_share`, `arm_t` | Arm length | Formula | Simulated, highest | Force on each hook |
|---|---|---|---|---|
| 5, 0.8, 1.2 (default) | 6.9 | 1.89 % | 1.26 % | 5.9 N |
| 5, 0.6, 1.2 | 9.8 | 1.89 % | 1.52 % | 4.9 N |
| 5, 0.9, 1.2 | 4.9 | 1.89 % | 1.05 % | 6.8 N |
| 3, 0.8, 1.2 | 5.3 | 1.89 % | 1.13 % | 6.6 N |
| 10, 0.6, 2.4 | 19.5 | 1.89 % | 1.87 % | 10.6 N |

It treats the cable as hard. A real one gives a little, so the arms bend less. The force is sideways on the hook, not the push needed to get the cable in.

## Print
**On its side**, as in `test.3mf`: the outline of the arms on the bed, `width` upright. The layers then run along the arms. Never print it on its back: the layers would lie across the arms, which then
take less than half the strain (1.0 %). No supports. The only overhang is the roof of the screw hole.
PETG, 0.2 mm layers. Give it at least 3 walls, so the arms are solid.

## Test print
`test.3mf` has four clips for a 5 mm cable, with openings of 3, 3.5, 4 and 4.5 mm: 60, 70, 80 and 90 %. Take a round cable of 4.8 to 5.1 mm, as close to 5 as you can, and measure it. For another size, ask for the test with that `cable_d`.
Hold a clip on the table, or stick it on with tape. For each number:
1. Push the cable in with a thumb. Does it click? Easy, firm, or too hard?
2. Hold the clip upside down and shake the cable. Then pull it straight out. Does it fall out, hold lightly, or hold well?
3. In and out 20 times. Any white marks, cracks, or arms that stay bent?

Good: goes in with one thumb, doesn't fall out when shaken, unchanged after 20 times. Report the cable's diameter and the best number.

**The numbers are only right for a cable of exactly 5 mm.** For another, `mouth_share` = number / 100 x 5 / measured diameter: clip 80 on a 4.8 cable is really 0.83.
A thicker cable, such as 5.2, bends the arms past the strain limit, so white marks would then prove nothing.

## Known limits
- Nothing is printed yet. How hard it clicks, how well it holds and how long the arms last are unknown. No load is claimed, so there is no Strength section: a cable slips out long before the arms break.
- The first layers spread a little, which narrows the opening at one side of the clip.
- Checked in CAD: calculated volumes and sizes for 1 to 4 cables and at both ends of the ranges; cables, screw and bit holder in place; a cable level with the hooks runs into both of them.

## Results
None yet.

## Sources
Beam formula and strain limit: see `snap-latch`. Own design. Sizes not named here are estimates.
