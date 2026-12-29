---
summary: Four posts with heat-set inserts that hold a circuit board, from its hole spacing, for M2 or M2.5. Presets for Raspberry Pi 4, 5 and Zero 2 W
kind: feature (Add1 to Add4 + Cut1 to Cut4)
status: untested
---
# Circuit board standoffs

In use: a Raspberry Pi 4 sized board on its four posts, held by screws:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

**Use it** to fix a board with four holes in a rectangle to a floor or wall.
**Don't use it** for boards with little free space around their holes, such as the Raspberry Pi Pico (see Known limits), or where a
soldering iron can't reach the posts from straight above.

| File | Needs | Screws on hand that fit a 1 to 1.6 mm board | Board hole | Post |
|---|---|---|---|---|
| `part.sc` | 4 M2.5x4 inserts | M2.5x6 | 2.7 or more | 7.1 mm, 6 at the top |
| `part-M2.sc` | 4 M2x4 inserts | M2x6 | 2.2 or more (estimate) | 6.8 mm, 6 at the top |

M2 uses the 4 mm insert, not the 3 mm one of `heatset-boss`: with a 1 mm board an M2x6 would hit the bottom of the shorter hole.
Longer screws on hand hit the bottom with these boards.

## Presets
Only for boards whose maker's drawing was opened (see Sources). All in `part.sc`, seen from above:

| Preset | Holes X, Y | Board outline X, Y | Where the outline is, from the origin | Free ring around each hole |
|---|---|---|---|---|
| `Pi 4` | 58, 49 | 85 x 56 | X -32.5 to 52.5, Y -28 to 28. USB and network at +X, power and HDMI at -Y | 6 mm |
| `Pi 5` | 58, 49 | 85 x 56 | Same | About 5.8, scaled from the drawing |
| `Pi Zero 2 W` | 58, 23 | 65 x 30 | X -32.5 to 32.5, Y -15 to 15. Ports at -Y | About 6, scaled from the drawing |

The Pi 5 has a model with all its plugs in `hardware/pi-5`: insert it at `[-32.5, -28, height]` from this part. All have their holes 3.5 mm from the edges. Plugs and connectors stick out past the outline: see the drawings.

## Placing it
- The origin is the centre of the four holes, on the surface that carries the posts. +Z points to the board.
- It has **four Add and four Cut bodies**. Join `Add1` to `Add4`, then cut `Cut1` to `Cut4`. A second copy's are `Add1 (2)` and so on.
- With `height` under 5.5 the holes go `5.5 - height` into the floor, which must be thicker than that.
- The underside of the board is at `height`. Keep the outline 0.5 mm or more from walls (estimate). The feet reach 1.05 mm past the
  edge of a Raspberry Pi, and may run into a wall: they join it.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `hole_x`, `hole_y` | 58, 49 | 12 to 200 | Hole spacing, centre to centre |
| `height` | 6 | 4 to 40 | Mounting face to the underside of the board. Must be more than the tallest part under it |
| `pad_d` | 6 | 5.5 to 6.6 | Diameter that touches the board, below it a 45° bevel to the full post |

Don't edit `post_d`: it comes from the insert preset.

## Print
Posts upright, no supports, 4 walls or more so the inserts melt into solid plastic (suggested, not tried yet).
`test.3mf` is a Raspberry Pi 4 sized floor with its posts. **It needs no separate test print:** the first project is the test.

## Known limits
- **Room under the board.** The post touches the board only inside the 6 mm ring of the Pi drawings, but the full 7.1 mm starts 0.55 lower. A part
  under the board and closer than 3.55 mm to a hole's centre could touch the bevel. The drawings show only the top in plan: look at the
  underside before the first use.
- **Thin rim.** At the top, the plastic around the insert's mouth is 1.05 mm (M2.5) or 1.2 mm (M2). It may bulge when the insert goes in: file it flat.
- **Pico.** Its holes have a 3.8 mm ring, and the nearest pins are 3.25 mm from the hole's centre. These posts would touch the pins' solder.
- The drawings give no board thickness for the Pi boards, and no hole size for the Zero 2 W. Try one screw first.
- Four posts always: for a board with holes that don't form a rectangle, place `heatset-boss` four times.

## Results
None yet. In the first project, note how the inserts went in, whether the rims stayed flat, and whether the board lay flat with all four screws in.

## Sources
Opened 2026-12-28:
- [Raspberry Pi 4 mechanical drawing](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf): hole 2.7, ring 6
- [Raspberry Pi 5 mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf): hole 2.7. It calls its sizes approximate
- [Raspberry Pi Zero 2 W mechanical drawing](https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf)
- [Raspberry Pi Pico datasheet](https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf), figure 3: 1 mm thick, holes 2.1, ring 3.8
- [JLCPCB on board thickness](https://jlcpcb.com/blog/standard-pcb-thickness): 1.6 mm is the most common
