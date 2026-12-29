---
summary: Box with a hinged lid and a snap latch, any size, no hardware. The lid opens to 110 degrees
kind: standalone (Box + Lid + Pin)
status: untested
---
# Hinged box

The default size, partly open:

![assembled](assets/assembled.png)

The test print, which is the smallest box:

![preview](assets/preview.png)

**Nothing here has been printed**, and neither have the hinge and the latch it is made from.

**Use it** for a box you open often, printed without hardware.
**Don't use it** where nothing may stick out: the hinge takes 9.1 mm behind the box, the latch 9.4 mm in front plus 2 to 3 mm to bend.
Not for a known load, near heat (PETG softens at about 70 °C), or as a tight box: the lid rests on the rim without a seal.
For a lid that is rarely opened, `screw-box` is simpler.

| File | Inside length | Hinges |
|---|---|---|
| `part.sc` | 55 to 240 | One, in the middle. Bodies `Box`, `Lid`, `Pin` |
| `part-2-hinges.sc` | 120 to 240 | Two, a quarter of the length from each end. Also `Pin (2)`, the same pin |

From about 120 long two hinges hold the lid straighter. That is a judgement, not a calculation.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `inner_l` | 80 (120 with two hinges) | 55 to 240 (from 120) | Inside length, along the hinge |
| `inner_w` | 50 | 25 to 230 | Inside width, from hinge to latch |
| `inner_h` | 30 | 10 to 200 | Inside height |
| `wall` | 2.4 | 1.8 to 3.5 | Walls and floor |
| `corner_r` | 4 | 3 to 6 | Outside corners. Inside corners are `corner_r` - `wall`, at least 0.6, so any combination works |
| `lip` | 2 | 0 to 5 | How far the lid's lip reaches into the box. 0 gives a flat lid, with only the loose hinge and latch to position it |
| `lip_t` | 2.4 | 2 to 3.5 | Lip thickness |
| `lip_gap` | 0.15 | 0.05 to 0.3 | Lip to wall, **on each side**. From `lid_lip_gap` in `printing/fits.yaml`, the same estimate as `screw-box` |
| `lip_lead` | 0.4 | 0.2 to 0.8 | Chamfer on the lip's lower outside edge |

**Keep `lip_gap` under 0.25,** the sideways play of the latch, or the latch positions the lid and not the lip. The hinge has more play (0.45 across, 0.5 along) and follows.

### What follows the box and what is fixed
A linked part's sizes can't follow a parameter, only its position can.

| | Follows the box | Fixed |
|---|---|---|
| Hinge | Stays centred on the back (or at a quarter and three quarters), level with the rim | 30 mm wide, 3 mm printed pin, stops at 110 degrees |
| Latch | Stays on the front, in the middle. In a box under 79.2 mm inside, at the default wall and corners, the hook moves to the right, so the arm's root stays off the rounded corner | All of it: arm 17 mm, hook 1.2 mm |
| Lid | Length, width, corners, lip | **4 mm thick.** `lid_t` is shown in the file but don't change it: hinge and latch wouldn't follow |

Hinge and latch have the sizes of their own test prints, so those results count here. To change the hook, the lid thickness or the stop for every
hinged box, change `LID_T`, `OPEN` or `linked()` in `part.py`, and build.

It stops at 110 degrees and not at 180: the lid then stays open by itself with its weight just behind the hinge. At 180 it would hang behind the box and could tip a light one.

## The lip
Four straight ribs, one along each wall, that stop before the corners. They keep the lid in place; the hinge and latch only hold it.

**The front rib leans back** (`lean`). The lid turns on an arc, which carries the rib's lower edge forwards. A straight rib of 5 mm in the narrowest box
would run 0.3 mm into the wall, and one of 2 mm would lose half its gap. Leaning, it keeps the full `lip_gap` all the way.
The arc helps the latch: everything on the arm below the rim moves away from the box as the lid opens.

## Using it
Insert `part.sc` with your sizes in `parameters`. The origin is the centre of the underside, the latch faces -Y and the hinge +Y, the lid is closed.
Then join and cut your own features on `Box` and `Lid`. Keep free:
- the back, 9.1 mm down from the rim over the width of a hinge, and 30 mm beside the left end of the hinge (seen from the front), where the pin goes in;
- the front, 10 mm down from the rim, from 38 mm left to 13 mm right of the hook;
- inside the box, the lip along the walls. Check anything tall on the lid through the swing: turn `Lid` about X through the axis,
  4.2 mm behind the back and 0.3 mm above the rim, by a negative angle.

**Assembly:** hold the lid closed on the box and push the pin in from the left (seen from the front), until it stops. The flat on the pin may point any way.
**To take it apart,** push the pin out through the small hole at the other end with a piece of 1.75 filament.
**To open,** put a finger behind the tab, pull it just over 1 mm towards you and lift. Don't pull it further than 2 mm: see `snap-latch`.

## Print
No supports, PETG, 0.2 mm layers, 3 walls, as the gaps were measured.

- **Box:** upright, as it stands.
- **Lid: outside face on the bed**, lip and hook pointing up. Turn it over in the slicer: `part.sc` has it in place on the box. The latch's arm then lies
  along the bed, so its layers run along it. **Never print the lid standing on its left or right side:** the arm would break between the layers.
- **Pin:** lying down on its flat.

`test.3mf` lies this way. The largest box and its lid each need a plate of their own.

**Test print,** after those of `pin-hinge` and `snap-latch` have worked: the smallest box, 55 x 25 x 10 mm inside. It uses nothing up. Those two prints
settle the pin's fit and the click. This one adds what they can't show: whether hinge, lip and latch agree with each other when the lid turns on its arc.
The smallest box is the hardest case, because its arc is the tightest.
1. Put it together. Good: the pin goes in by hand while the lid lies flat on the rim.
2. Close it slowly. Good: the lip drops in without rubbing, the latch clicks, and the lid lies on the rim all round. If something catches, say where: front lip, back lip, sides or hook.
3. Lift the closed lid by its front edge without touching the tab. Good: it holds.
4. Open and close it 20 times. Good: it feels the same, stays open at its stop, and shows no white marks at the arm's root or the hinge.

## Known limits
- Not known until printed: how it closes and holds, wear, strength, and whether a long lid lies flat. The latch holds only at the middle of the front, so the corners of a long lid can lift.
- The whole box is not simulated. The Strength sections of `snap-latch` and `pin-hinge` have the hook and the knuckles, simulated only.
- Don't force the lid past its stop: a long lid is a long lever on small knuckles. How much it takes is not known.
- Checked in CAD: seven boxes (default, smallest with a 5 mm lip, largest, long and narrow, short and deep, two hinges at both ends). For each, the volumes, the places of
  hinge, pin and catch, the swing to 110 degrees with the arm bent by 1.2 mm, the swing with the arm back in place, the stop, the hook held when pulled, and the pin going in.
  The lip's gap on all four sides was checked where it is 0.15 or less.
- The swing is checked about the exact axis. A lid that sags by the pin's play, or a warped lid, is not.
- The bent arm is a straight arm turned about its root, as in `snap-latch`.
- Whether an open box tips over is not calculated: it depends on what is in it.

## Results
None yet: print `test.3mf`.

## Sources
Own design, made from `pin-hinge` and `snap-latch`, with the lip idea of `screw-box`. Gaps from `printing/fits.yaml`. Sources for the latch's strain limit are in its card.
