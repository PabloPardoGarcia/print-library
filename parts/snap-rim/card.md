---
summary: Low bead on a lid's lip that clicks into a groove inside the box wall, invisible from outside, for cases you rarely open
kind: feature (AddA + CutB)
status: untested
---
# Snap rim

A shut box, cut across. The bead of the lid sits in the groove on both sides:

![Box and lid, cut across](assets/assembled.png)

The test print, one box and three lids:

![Test print](assets/preview.png)

**Not sure which snap fit to use?** See [`guides/SNAP-FITS.md`](../../guides/SNAP-FITS.md).

**Use it** for a case that is opened now and then, with nothing showing outside. There are no arms to break: the box wall itself bends out a little.
**Don't use it** on a box with thick or very short walls, or ribs and corner posts near the bead: the wall can't bend. Not for a lid opened every day.

## Placing it
Origin on the **inside** face of the wall, at the rim, in the middle of the bead. +Z the way the lid opens, +Y out through the wall.
Join `AddA` (a piece of lip with the bead) to the lid, which starts at the rim and must be 1 mm thick or more. Cut `CutB` from the box.

- **Put it on two opposite sides**, the longer ones, in the middle of each. For the opposite side turn it by 180 degrees about Z.
- The bead at most half as long as the free wall: near the corners the wall is stiff.
- **Make a way to open it.** Without one a good fit is hard to open: cut a notch in the outside of the rim, 14 long, 0.8 deep and 1.2 high as in the test box, for a coin or fingernail.
- The two lips also position the lid, but only across. Add plain lips on the other two sides.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `length` | 24 | 10 to 120 | Length of the bead |
| `span`, `box_h` | 50, 20 | 40 to 200, 18 to 120 | Free inside length and inside height of the box. **Set them to your box:** they don't change the shape, only the strain |
| `wall` | 2 | 1.6 to 3 | Wall of the box. `wall_left` behind the groove must stay 0.8 or more: with a 1.6 wall `bead` at most 0.7 |
| `lip_t` | 2 | 1.6 to 3 | Thickness of the lip |
| `bead` | 0.6 | 0.4 to 0.8 | How far the bead stands out. `snap_fit` in `printing/fits.yaml`, a guess |
| `rim_gap` | 0.15 | 0.1 to 0.2 | Lip to wall, on **each** side. A guess, from the lip of `screw-box` |
| `hold_angle` | 45 | 30 to 60 | Slope that holds. More holds harder |
| `slack` | 0.1 | 0 to 0.3 | How far the shut lid can lift |

Worked out: `bend` (how far each wall moves out, 0.45), `lip_h` (how far the lip reaches in, 4.5), `strain_along` and `strain_across`. Inside the ranges they stay at or below 1.6 % and 1.0 %, against limits of 2.1 and 1.0.

## How hard it holds
Estimates for PETG with friction 0.4, both sides together, for a wall of 2 and a box 20 high. Not tested, and rough: a real wall is stiffer than this sum near its floor and corners.

| Free wall | `bead` | Press shut | Pull open, straight up |
|---|---|---|---|
| 50 | 0.4 | 1.8 kg | 3.5 kg |
| 50 | 0.6 | 3.4 kg | 6 kg |
| 50 | 0.8 | 5 kg | 9 kg |
| 100 | 0.6 | 2.9 kg | 5 kg |

Lifting one side at the notch takes much less. A higher box is softer.

## Print
Box upright, lid upside down with its lip up. PETG, 0.2 mm layers, recipe `standard`, no supports. The slopes are 45 degrees or steeper to print, so nothing hangs.

## Test print
`test.3mf`: about 51 min and 26 g by the slicer. The lids have one, two and three dots inside: bead 0.4, 0.6 and 0.8. The box's grooves are deep enough for all three.
1. Press each lid on. Does it go in by hand and click? Does it lie flat all round?
2. Turn the box over and shake it. Does the lid stay?
3. Open it with a coin or fingernail in the notch. Which is the nicest?
4. The best one 20 times: any white marks on the wall, or a looser click?

## Known limits
- Checked in CAD: volumes at both ends of all ranges, and on a box with seven sets of values: shut without touching, play up and sideways, and that both beads catch by the calculated volume. The bending wall is not modelled, only calculated.
- Not simulated: the force depends on how the wall bends, which the strength tool doesn't work out.
- The layers of the box wall are pulled apart a little each time (`strain_across`). A low, thick box is the worst case.
- Not tight against water or dust.

## Results
None yet.

## Sources
- Strain limit and beam formula: Bayer's guide and Prusament's data sheet, see the sources in [`snap-latch`](../snap-latch/card.md). Prying loads and wear are not in them.
- The idea of a bead and groove all along a rim is common in moulded cases. Own design.
