---
summary: Snap latch for a lid, a sideways arm with a hook that clicks into a catch on the box, released by pulling a tab
kind: feature (AddA + CutA, AddB + CutB)
status: untested
---
# Snap latch

Closed, on the front of a box (lid and box in different colours):

![assembled](assets/assembled.png)

As it prints, and cut through:

![preview](assets/preview.png)
![Cut through the hooks and pockets](assets/cutaway.png)

**Two limits first**
- **Pulling the tab too far can overstrain the arm: nothing stops it.** Closing never does: every combination inside the ranges stays at or below 2.0 %
  strain, against a limit of 2.1 %. By hand, don't take the hook further out than `bend_limit` (2.0 mm at the default size; 1.2 mm is enough to open it).
- **Outside the ranges nothing is guaranteed.** SolidCraft doesn't enforce them. After changing a size, look at `strain_percent` (must stay below `strain_limit`)
  and `overlap_least` (keep it at 0.5 or more).

**Use it** to hold a lid shut on a box that prints upright, without hardware.
**Don't use it** as the only thing that positions the lid (it needs a lip or a hinge), for a known load, or near heat: PETG softens at about 70 °C.

## How it works
The arm runs sideways along the front of the lid and bends away from the box. Closing the lid slides the hook's slope over the catch until it clicks under it.
To open, put a finger behind the tab, pull it towards you and lift the lid. When closed, the arm is not bent.

## Orientation on the bed
The arm runs along X and bends along Z. Its layers must run along the arm, so **X must never stand upright**.

| Piece | Prints | Why |
|---|---|---|
| Box with the catch (B) | Upright, open side up (Y up) | The pocket's roof is a short bridge |
| Lid with the arm (A) | Upside down, outside on the bed (Y down) | The arm starts level with the lid's top, so it lies on the bed too |
| Lid, outside up | No | The arm would hang in the air |
| Either, with X upright | No | The layers would be pulled apart. Printed PETG yields at half the strain that way |

So an upright box works because the arm lies sideways. A usual snap arm hanging down from the lid would stand upright on the bed, with its layers across the bend.
The arm goes on the lid, not on the box: high up on an upright box it would start in the air.

## Placing it
Origin: on the front of the box, at the rim, at the middle of the hook. **+Z** points out of the front, **+Y** the way the lid opens, **X** along the edge.
The front faces of lid and box must be level with each other (z = 0) and meet at y = 0. The part is drawn closed.

Set `lid_t` to the lid's thickness. Join `AddA` to the lid and `AddB` to the box, then cut `CutA` from the lid and `CutB` from the box. Never mix the two sides.
`CutB` is the pocket plus the room in front of the box where the arm bends and a finger goes; `CutA` keeps the lid out from behind the arm.

On an upright box whose front faces -Y, with its rim at height 30, insert it with `"matrix": [1,0,0,x, 0,0,-1,0, 0,1,0,30]`.

At the default size it needs 22.5 mm plus the 15 mm root block to the left of the hook's middle, 12.5 mm to its right, 10 mm below the rim, and stands out 9.4 mm.
Keep that space free, plus 2 to 3 mm in front for the bend.

**With a hinge:** the hook comes in along an arc. Turn the lid with the arm bent and run `inspect.interference`: only a straight way in is checked here.
`hinged-box` checks the arc, for boxes 25 mm or more wide inside.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `arm_l` | 17 | 17 to 30 | Part of the arm that bends. Longer bends more easily but holds less |
| `arm_t` | 2 | 1.6 to 2.4 | Arm thickness |
| `hook` | 1.2 | 1 to 1.6 | How far the hook sticks out of the arm |
| `hook_w` | 8 | 6 to 12 | Hook width. The pocket's bridge is this plus `gap` |
| `lid_t` | 4 | 3 to 8 | Lid thickness |
| `bar` | 3 | 2 to 5 | Catch above the pocket: what the hook pulls on |
| `pad` | 2 | 2 to 4 | How far the catch stands out. The pocket never reaches the box wall |
| `finger` | 8 | 6 to 12 | Room between the box and the tab's tip |
| `root_w` | 15 | 6 to 20 | Block that joins the arm to the lid. It is the weak spot when the lid is pulled: wider holds more |
| `ramp_angle` | 35 | 25 to 45 | Slope of the hook. Smaller closes more easily and makes it longer |
| `gap` | `tab_sliding` in `printing/fits.yaml` (0.5) | 0.2 to 0.5 | **Total** play. Sideways: half on each side. Out from the box: half between arm and catch, half behind the hook. Opening: all of it, since the lid rests on the rim |

Worked out, shown in the file (don't set them):

| Name | Default | What it is |
|---|---|---|
| `bend` | 1.2 | Most the arm bends going in, if it rests against the catch |
| `overlap` | 0.95 | Hook behind the catch when closed |
| `overlap_least` | 0.7 | The same with all the play used up. Never below 0.5 inside the ranges |
| `strain_percent` | 1.25 | 1.5 x `arm_t` x `bend` / `arm_l`² x 100. At worst 1.99, with `arm_l` 17, `arm_t` 2.4 and `hook` 1.6 |
| `strain_limit` | 2.1 | `snap_strain` in `printing/fits.yaml`, layers along the arm. Across the layers it would be 1.0 |
| `bend_limit` | 2.0 | How far out the hook may go before the arm reaches the limit |

**The strain limit is worked out, not measured.** Prusa's data sheet gives 5.1 % strain at yield for printed PETG along the layers and 2.5 ± 0.5 % across them.
Bayer's guide allows about 70 % of the yield strain for this kind of plastic, once, and about 60 % of that for frequent use: 5.1 x 0.7 x 0.6 = 2.1 %.

## Print
Everything as exported, no supports, no brim. PETG, 0.2 mm layers, 3 walls, as `gap` was measured. Each pair has the depth of its hook on it: 1, 1.3 and 1.6 mm.

Hold a lid piece over its box piece, its lip behind the wall, press until it clicks, pull the tab and lift. Then for each pair:
1. Does it click fully shut, so the lid rests on the rim? Does the tab open it easily?
2. Shut, does it stay when you pull the lid straight up without touching the tab? If you can, hang a weight or a luggage scale on it: how many kg does it hold?
   The simulation says 3.7 for a 1.2 hook. Pull until damage only as the last step.
3. Open and close it 20 times. Any white marks or cracks at the arm's root, an arm that stays bent, or a looser click?
4. Are the hook's flat face and the pocket's roof clean, or do threads hang down?

Good: clicks by hand, opens with one finger, holds a firm pull, and is unchanged after 20 times. The smallest depth that does this wins.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Closed lid pulled up.** Pulling the lid without touching the tab, so the catch holds the hook. The lid is held at its back.

![Closed lid pulled up](assets/strength.png)

| Filament | lid upside down |
|---|---|
| PETG Basic | 3.71 kg, safe **1.2 kg** (layers part) |
| PETG Matte | 2.67 kg, safe **0.89 kg** (layers part) |
| PLA Basic | 3.29 kg, safe **1.1 kg** (layers part) |
| PLA Translucent | 2.64 kg, safe **0.88 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Nothing is printed yet. How hard it closes, opens and holds is unknown: the Strength section is a simulation, at the default size only.
- The hook's holding face is a flat ledge of up to 1.6 mm and the pocket's roof a bridge of 8.5 mm. If they sag more than `gap` together, it won't click shut.
- The strain formula treats the root as rigid and ignores the extra stress at the 1.5 mm rounding.
- The bent arm is checked as a straight arm turned about its root, with a straight way in.
- A pull on the closed lid also twists the arm. The simulation includes that, but not the hook slipping off the catch.
- The finger room is an estimate: checked with a round rod as thick as `finger`, half behind the tab.

## Results
None yet.

## Sources
- [Bayer, Snap-Fit Joints for Plastics](https://fab.cba.mit.edu/classes/S62.12/people/vernelle.noel/Plastic_Snap_fit_design.pdf): the beam formula (page 9), 70 % of yield strain (page 11), 60 % for frequent use (page 12).
- [Prusament PETG data sheet](https://cdn.shopify.com/s/files/1/1745/6181/files/PETG_TechSheet_ENG.pdf): strain at yield, along and across the layers.
- [Bambu PETG Basic data sheet V2.0, reseller's copy](https://www.additive-x.com/shop/mpattachments/file/viewonline/id/580/product_id/2330): gives no strain at yield. It breaks at 11.2 % along and 5.7 % across the layers, also half; softening 65 to 78 °C.
- Own design.
