---
summary: Hinge with a separate pin for boxes with thin lids, opens up to 180 degrees and stops there. Pin printed, filament or an M3 screw
kind: feature (AddA + CutA for the wall, AddB + CutB for the lid) and a loose Pin
status: untested
---
# Pin hinge

Left, the test pieces put together. Right, the same closed and cut along the pin, with the closed end and its push-out hole at the left:

![assembled](assets/assembled.png)

As they are printed:

![preview](assets/preview.png)

**Nothing here has been printed.** `peg_snug` and `peg_sliding` are proven, but on `joint-gauge`'s 5 mm peg, 4.4 long and standing up, not in this hinge.

**Use it** for lids of 1.6 to 5 mm on a box, or two thin plates that fold together. It opens 90 to 180 degrees, as set.
**Don't use it** where nothing may stick out behind the box (it takes 8 mm at the default size), to carry a load (not tested),
or as the only thing that lines up a lid: it has play. Give the lid a lip, and a latch to keep it shut.

## Placing it
Insert it with the lid **closed**. The origin is the corner where the box meets the lid:

- x = 0 is the outer face of the wall and the edge of the lid, which must be flush. +X points into the box.
- z = 0 is the joint: the top of the wall and the underside of the lid. +Z points up.
- y = 0 is the middle of the hinge. The axis runs along Y.

The origin is not on the axis, so that the hinge stays in place when a size changes. The axis is at x = -`axis_x`, z = `axis_z`.

1. Set `lid_t` to the thickness of the lid. The wall may have any thickness from `root` (1 mm) up, and has no parameter.
2. The wall must reach at least `foot` down from the joint, with a flat outer face there.
3. Join `AddA` to the box and `AddB` to the lid, then cut `CutA` from the box and `CutB` from the lid. Never mix the two sides.
   `Pin` stays a loose body: print it. Delete it if you use filament or a screw.
4. Box and lid may be wider than the hinge. Keep a space as long as the pin free at the -Y end: it goes in there.
   With two hinges on one lid, leave that much between them.
5. Check the swing: turn the lid about Y through (-`axis_x`, 0, `axis_z`) by a negative angle, with `inspect.interference`.

| Preset | `barrel_d` | `axis_x` | `axis_z` | `foot` | Knuckles | Sticks out |
|---|---|---|---|---|---|---|
| `Printed pin 3` | 7.35 | 4.17 | -1.27 | 13.30 | 5 of 5.60 | 8.3 |
| `Filament 1.75` | 5.58 | 3.29 | -0.39 | 9.76 | 5 of 5.60 | 6.6 |
| `Screw M3x20` | 7.35 | 4.17 | -1.27 | 13.30 | 3 of 7.00 | 8.3 |

These are for `lid_t` 2.4 and 180 degrees. Read them from the worked-out parameters after a change.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `width` | 30 | 15 to 150 | Whole length of the hinge. 22 in the screw preset |
| `knuckle` | 6 | 5 to 15 | Wanted knuckle length. The number becomes the nearest odd one, at least 3, and all knuckles get the same length |
| `pin_d` | 3 | 1.75 to 5 | Pin |
| `lid_t` | 2.4 | 1.6 to 5 | Lid thickness. Keep it 1 mm or more under `barrel_d` |
| `open_angle` | 180 | 90 to 180 | Where it stops |
| `wall` | 1.2 | 1 to 3 | Thinnest plastic round the hole, at its point. Elsewhere it is thicker |
| `root` | 1 | 0.6 to 3 | How far the hinge reaches into wall and lid |
| `end_wall` | 1.2 | 0.8 to 2 | Closed end behind the pin |
| `pin_snug` | `peg_snug` 0.4 | 0 to 0.5 | **Total** play in the wall's knuckles |
| `pin_sliding` | `peg_sliding` 0.5 | 0.2 to 0.6 | **Total** play in the lid's knuckles |
| `gap` | 0.5 | 0.3 to 0.6 | **Per side**: between knuckle ends, and from the lid's knuckles to the wall |

Keep `gap` above half of `pin_snug` + `pin_sliding`, the most the lid can shift, or its knuckles rub on the wall.

`gap` is `side_gap` of `print_in_place_hinge` (0.4, proven), or 0.05 more than the lid can shift on its pin if that is larger, as it is now.
The price is that the lid can shift 0.5 mm either way along the axis.

## The pin
It sits snug in the wall's knuckles and the lid turns on it. It goes in at the -Y end until it meets the closed end at +Y, and lies
0.5 mm inside. **To take it out,** push through the small hole in the closed end (2.25 mm at the default size, three quarters of the pin) with a piece of 1.75 filament.
Holes come out smaller than drawn on this printer, so if the filament doesn't fit, use a thinner nail or wire.

- **Printed:** the default. Print it lying down, so the layers run along it. A flat on its underside replaces the part that would lean out past
  45 degrees: 2.1 mm wide, and the pin is 2.56 instead of 3 high. The other three quarters of the circle are round.
- **Filament 1.75:** cut 28 mm from a straight piece (`pin_l` is 28.3). Its push-out hole is only 1.31 mm and may close up: clear it with a needle.
- **Screw M3x20:** goes in from the -Y end, its head stays outside. The hole in the wall's knuckles is 3.2 (`screw_snug`, an estimate), for the thread
  to grip. It may be too tight: on `fit-gauge` an M3 screw only fell through at 3.6. Try it before relying on it, and raise `pin_snug` if it won't go in. The screws in `hardware/fasteners.yaml` are too short for a longer hinge.

## The stop
At `open_angle` the edge of the lid lies flat against the square corners of the wall's knuckles. For that the lid's edge must be at x = 0 and not
rounded there. The play in the pin lets it go slightly further.

## Print
No supports: no surface leans out more than 45 degrees. PETG, 0.2 mm layers, 3 walls, as the gaps were measured.

- **Box:** upright, as it stands. The knuckles grow out of the wall on a 45 degree slope. Their holes have a point on top.
- **Lid:** outer face on the bed. The knuckles are level with that face, and their holes point away from the bed.
- **Pin:** flat side down, with a brim if it comes loose.

**Test print** (`test.3mf`, 30 mm wide): a piece of box wall, a lid and the pin.
1. Push the pin into the wall piece without the lid. Good: it goes in by hand and stays. Say if it needs a tool, or falls out.
2. Take it out through the small hole, add the lid and put the pin back.
3. Open and close it 20 times. Good: the lid turns freely, stops flat at 180 degrees, and the pin hasn't crept out.
4. Look at the holes, the slope under the knuckles and the pin's underside.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Lid pulled up, the box's half.** Pulling a closed lid straight up at the hinge. The wall is held 8 mm from the hinge. The pin itself is not simulated.

![Lid pulled up, the box's half](assets/strength.png)

| Filament | box upright |
|---|---|
| PETG Basic | 62.3 kg, safe **21 kg** (layers part) |
| PETG Matte | 47 kg, safe **16 kg** (layers part) |
| PLA Basic | 55.6 kg, safe **19 kg** (layers part) |
| PLA Translucent | 45.4 kg, safe **15 kg** (layers part) |

**Lid pulled up, the lid's half.** Pulling a closed lid straight up at the hinge. The lid is held 8 mm from the hinge. The pin itself is not simulated. The lid itself gives before the hinge: a thicker one holds more, and a pull further from the hinge, less.

![Lid pulled up, the lid's half](assets/strength-2.png)

| Filament | lid flat |
|---|---|
| PETG Basic | 10.9 kg, safe **3.6 kg** (plastic yields) |
| PETG Matte | 9.35 kg, safe **3.1 kg** (layers part) |
| PLA Basic | 8.8 kg, safe **2.9 kg** (plastic yields) |
| PLA Translucent | 9.06 kg, safe **3 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Not known until printed: both pin fits, whether the pin stays in, how the pin and the holes come out, wear, and real strength (the Strength section is a simulation, without the pin).
- Checked in CAD: sizes at both ends of all ranges and for each preset; the swing in 12 steps and the stop, at the default size, 150 mm wide,
  with a stop at 110 degrees, and with a 5 mm lid; the gaps; the pin going in; the M3x20 screw in place, and the swing with it;
  two hinges on one lid, lying on their side.
- Not every combination of parameters was tried. The swing with the filament preset wasn't.
- The edges of the knuckles are sharp, because they are the stop and the bearing faces.

## Results
None yet: print `test.3mf`.

## Sources
Own design. Gaps from `printing/fits.yaml`, screw from `hardware/fasteners.yaml`. 1.75 mm is the nominal filament size, not measured.
