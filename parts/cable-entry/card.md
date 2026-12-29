---
summary: Notch in a box wall for a round cable, with a saddle inside to strap it down with a cable tie, so a pull doesn't reach the connector
kind: feature (Add + Cut)
status: untested
---
# Cable entry

In use, seen from inside the box: the cable drops into the notch and a tie holds it to the cradle:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

The cable drops into the notch from above, with its plug already on. A cable tie holds it down on the saddle.

**Use it** in the wall of a box that is open at the top while you fit the cable, and prints standing up.
**Don't use it** for mains voltage (nothing here is tested for that), where dust or water must stay out (the notch stays open above the cable), or for flat cables.

## Why a cable tie and not a printed clamp
- One printed piece. A clamp adds a loose part, two screws and two inserts or nuts, and needs more room.
- A tie takes up differences in cable thickness. A clamp grips only a narrow range, and PETG under steady screw pressure slowly gives way (general knowledge, not tested here).
- A pull on the cable pushes the tie against the plastic between its slot and the wall, along the layers, not across them.
- To take the cable out again you cut the tie.

## Placing it
Origin on the **inside** face of the wall, on the cable's axis. **+Z points into the box, +Y up** to the open rim. Place it `rim` below the rim:
`rim` = `cable_d`/2 + `cover`, 6 by default. Join `Add`, then cut `Cut`. For a wall whose inside face is at Y = 0, with H the height of its rim:

| The inside of the box is towards | `matrix` |
|---|---|
| -Y | `[1,0,0,x, 0,0,-1,0, 0,1,0,H - rim]` |
| +Y | `[-1,0,0,x, 0,0,1,0, 0,1,0,H - rim]` |
| +X, inside face at X = 0 | `[0,0,1,0, 1,0,0,y, 0,1,0,H - rim]` |
| -X, inside face at X = 0 | `[0,0,-1,0, -1,0,0,y, 0,1,0,H - rim]` |

- Room needed inside, by default: 8.5 into the box, 9.4 wide, and 15.5 below the cable's axis (the parameters `saddle_l`, `saddle_w` and `below`).
- Leave room beside the saddle to push the tie through, and for its head. Put the head beside the cable, not on top.
- Keep the saddle clear of corner columns.
- **A lid's lip must clear the tie.** Keep `cover` more than the lip + `tie_t`. The default 3.5 suits the 2 mm lip of `screw-box` and `hinged-box`. For a deeper lip raise `cover`, or cut the lip away there.

**Fitting it:** push the tie through the slot, lay the cable in from above, close the tie firmly and cut its end off. Leave some slack between the tie and the connector.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `cable_d` | 5 | 3 to 10 | Cable diameter. **Measure it** |
| `wall` | 2.4 | 1.6 to 6 | Thickness of the wall. Must match, or the outside rounding is in the wrong place |
| `tie_w`, `tie_t` | 3.5, 1.3 | 2.4 to 5, 0.8 to 2 | Cable tie width and thickness. **Measure them.** 1.3 is an estimate. A smaller tie fits too, with more play |
| `cover` | 3.5 | 2 to 20 | From the top of the cable to the rim. Must be more than `tie_t` + the lid's lip, or the lid sits on the tie |
| `edge_r` | 1 | 0.4 to 1.5 | Rounding where the cable can bend: on the outside, and at the inner end of the saddle. Less than `wall`, `tongue` and `post` |
| `tongue` | 2.4 | 1.6 to 5 | Plastic between the cable and the tie slot |
| `back` | 2 | 1.6 to 6 | Plastic between the wall and the tie slot. It takes the pull |
| `post` | 2.4 | 1.6 to 5 | Plastic past the tie slot. It takes a push |
| `above` | 1 | 0.5 to 5 | How far the notch is cut past the rim |
| `cable_gap`, `tie_gap` | `printing/fits.yaml` | 0 to 1, 0.3 to 1 | Notch width = cable + 0.4. Tie slot = tie + 0.6, both ways |

Don't edit `notch_r`, `slot_w`, `slot_h`, `saddle_l`, `saddle_w`, `rim`, `roof` and `below`: they are worked out.
The rounding is made of four flats per quarter circle, at most 0.02 mm off a true round by default.

## Print
Upright, as the box prints, without supports. The notch is open at the top, the underside of the saddle slopes at 45°, and the only bridge is
the roof of the tie slot: as long as the tie is wide plus 0.6, 4.1 mm by default.

`test.3mf` is a strip of box wall with notches for a 4, 5 and 6 mm cable. The number is the cable's diameter. In PETG, 0.2 mm layers, 3 walls:
1. Does a tie go through each slot without clearing it out?
2. Measure a cable. Does it drop into the notch with its number without force, and without rattling?
3. Strap it down and pull on it by hand from outside, 20 times, as hard as someone might by accident. Mark the cable first, at the wall.
   Good: the mark moves less than 1 mm, and nothing cracks or turns white.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Cable pulled from outside.** The strapped cable pulls its cradle and the wall outwards, in the back wall of the default `screw-box`. The box's underside is held, and the lid doesn't help. A longer or thinner wall holds less. The cable slipping in the tie, and the tie itself, are not simulated.

![Cable pulled from outside](assets/strength.png)

| Filament | box upright |
|---|---|
| PETG Basic | 12.8 kg, safe **4.3 kg** (plastic yields) |
| PETG Matte | 11.2 kg, safe **3.7 kg** (layers part) |
| PLA Basic | 10.5 kg, safe **3.5 kg** (plastic yields) |
| PLA Translucent | 11.3 kg, safe **3.8 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Nobody has pulled on it: the load under Strength is only simulated, and leaves out the grip on the cable. A smooth, hard cable may slide in the tie.
- Checked in CAD: sizes at both ends of the ranges, the cable lowered in from above, the tie going through its slot, and the strapped cable in the back wall of the default `screw-box` with its lid on (with `cover` 3 its lip does hit the tie). Not checked: `hinged-box`, closing the tie and the room for its head.

## Results
None yet.

## Sources
Tie widths of 2.5, 3.5 and 4.6 mm (T18R, T30R, T50R): [HellermannTyton catalogue 2022, page 40](https://www.hellermanntyton.com/shared/assets/HT_Product_Cat_2022_1_1_040-041_COM.pdf). It gives no thickness.
