---
summary: Opening in a wall for a USB-C cable, sized for the plug's body so it goes in fully. Other connectors are one more entry in `hardware/connectors.yaml`
kind: feature (Cut only)
status: untested
---
# Port cutouts

In use, cut through the middle: the plug comes from the left, the socket sits behind the wall:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

A seated USB-C plug's body stops only 0.1 to 0.75 mm in front of the socket's mouth. Any wall in front of the mouth must therefore let the
**body** through, not only the metal tip. This cut does that, and goes only as deep into the wall as needed.

**Use it** for a USB-C socket on a circuit board behind or in a wall of 1 to 20 mm.
**Don't use it** as the only thing holding a cable, or for a socket screwed to the wall itself: use that socket's drawing.

## Placing it
There is no `Add`: only cut `Cut`. The origin is on the **outside** of the wall, on the socket's axis.

| Direction | Is |
|---|---|
| +Z | Out of the wall, towards the cable |
| +X | Along the socket's width |
| +Y | Away from the circuit board the socket stands on |

Take two numbers from the board's or socket's drawing:
1. **Height of the socket's axis above the board.** Example: 1.73 above the top of the board for the GCT USB4105. Other sockets differ, and some sit in a slot in the board.
2. **Where the mouth is**, which gives `setback`: from the outside of the wall in to the mouth. Example: the USB4105's mouth is level with the board's edge.
   With a 2 mm wall and 0.3 between wall and board edge, `setback` is 2.3, the default.

For a wall facing -Y with the board lying flat, insert it with `"axis": [1, 0, 0], "angle": "90 deg"` and
`"translate": [middle of the socket, outside of the wall, top of the board + axis height]`.
For the other walls take the matrix from the card of `vent`: its origin and directions are the same, with +Y up.

| Socket | `setback` | Result |
|---|---|---|
| Behind the wall | more than `wall` | The plug's opening goes right through. Usual when the mouth is level with the board's edge |
| Reaching into the wall | 0 to `wall` | Recess from the outside, `setback` + `behind` deep, then a smaller hole for the socket. Only if the socket sticks out past the board |
| Sticking out by 0.3 or more | negative | Only the smaller hole |

If less than `min_web` of wall would be left behind the recess, it goes right through.

**Two ports side by side:** at least 12.85 between their axes (7 when stacked), says the specification. At that distance two openings of this size run into
each other, which is fine. For a strip of wall between them, use at least 15.5 (13.35 + 2, rounded up).

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `wall` | 2 | 1 to 20 | Wall thickness |
| `setback` | 2.3 | -3 to 19 | From the outside of the wall in to the socket's mouth. Negative: it sticks out |
| `behind` | 0.3 | 0 to 1 | How far the plug's opening goes on past the mouth. Estimate |
| `min_web` | 0.8 | 0.4 to 2 | Thinnest wall left behind a recess. Estimate |
| `corner_r` | 2 | 1 to 3 | Corners of the plug's opening. At 2, a centred plug fits whatever its corners, down to a radius of 0.3 |
| `plug_w`, `plug_h` | 12.35, 6.5 | 8 to 40, 5 to 20 | Largest body of the plug. From the preset |
| `plug_extra` | 1, `printing/fits.yaml` | 0.4 to 2 | Opening larger than that, both sides together |
| `plug_up` | 0 | -1.5 to 1.5 | Middle of the plug's body above the socket's axis. From the preset |
| `socket_w`, `socket_h` | 8.94, 3.16 | 4 to 35, 2 to 15 | Socket's shell, outside. From the preset: check it against the drawing |
| `socket_r` | 2 | 0.5 to 8 | Corners of the socket's hole. More than half its height gives round ends |
| `socket_extra` | 0.6, `printing/fits.yaml` | 0.2 to 1.5 | Hole larger than the shell, both sides together |
| `inside`, `above` | 0.5, 1 | 0.1 to 5, 0.5 to 30 | Space cleared past the inside and outside of the wall |

Worked out, don't edit: `open_w`, `open_h`, `open_r`, `hole_w`, `hole_h`, `hole_r`, `wanted`, `recess`.
The board may sit 0.45 off sideways and in height together when the socket is behind the wall, but only 0.3 in any direction when it reaches into the wall.

**Bodies larger than the specification** exist, such as adapters and plugs with electronics inside. Measure the cable and set `plug_w` and `plug_h`.

## Adding a connector
Add it to `hardware/connectors.yaml` with an `opening`, with sizes from a drawing named in its comment, and build. The preset, the checks and a test plate follow.
Tried in a throwaway copy with two made-up connectors, one with square corners and one round. `plug_w` and `plug_h` must be larger than the socket's shell.

## Print
| Wall | What hangs over | |
|---|---|---|
| Upright | The roof: a flat bridge 13.35 long for USB-C, 9.35 of it between the rounded corners, resting on both sides | Short enough to print without supports or another shape (estimate; not printed yet). If it sags, raise `plug_extra` |
| Upright, socket on its side | The same, 7.5 long | |
| Flat, outside up | Nothing | |
| Flat, outside on the bed | Nothing if the opening goes right through. With a recess, its floor hangs in the air | Not with a recess |

## Test print
`test.3mf` is an upright 2 mm plate with three openings: `plug_extra` 0.5, 1 and 1.5, with the number on the foot in front of each.
Hold the plate's flat side against a phone or laptop and plug in a cable from the foot side, with every USB-C cable at hand. It stands for a socket whose mouth is
level with the inside of the wall. Good means: the plug goes in fully and charges, without searching for the hole and without scraping.
Report the number of the smallest opening that is good, any cable whose body doesn't fit (measure it), and whether the roofs sag.

## Known limits
Checked in CAD with a stand-in for the largest plug body and the socket: calculated volumes at the defaults and both ends of the ranges; the plug reaches the least
distance from the mouth without touching, with walls of 2, 4 and 20 mm, the socket behind, inside and sticking out, and the board off-centre; the floor of the recess
is where it was calculated. Not checked: a real cable, a real print, and pulling on the cable. The outside edge is sharp: chamfer it in the project if hands touch it.

## Results
None yet.

## Sources
Opened 2026-12-28.
- [USB Type-C Specification Release 2.0, August 2019](https://www.usb.org/sites/default/files/USB%20Type-C%20Spec%20R2.0%20-%20August%202019.pdf), from the USB-IF. A newer release exists and was not compared.
  - Figure 3-3: plug body 12.35 x 6.5 at most; bare metal shell 6.65 ± 0.10 long, 6.51 at least. No corner radius is given for the body.
  - Figure 3-1 and page 40: socket opening 8.34 x 2.56; shell 6.20 ± 0.20 long. The least distance between body and mouth is 6.51 - 6.40 = 0.11.
  - Figure 3-79: spacing between ports. Figure 3-80: the body must not touch the product.
- [GCT USB4085](https://gct.co/files/drawings/usb4085.pdf): shell 8.94 x 3.16 outside. The specification gives no outside size.
- [GCT USB4105](https://gct.co/files/drawings/usb4105.pdf): axis 1.73 above the board, shell 8.94 wide, mouth level with the board's edge. Its mating view shows the
  body at least 1.85 from the mouth. That is more than the specification requires, so the specification's smaller distance is used here.
- Gaps, corner radius, `behind` and `min_web`: estimates.
