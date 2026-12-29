---
summary: Grille and four screw holes for 40, 60, 80, 92 and 120 mm square fans, in a wall or a floor, printed without supports, with its open area worked out
kind: feature (Cut only)
status: untested
---
# Fan mount

![A corner of a box with a 40 mm grille in the floor and one in the wall](assets/preview.png)

In use, taken apart: a 40 x 10 mm fan (a simple stand-in) behind a wall, with four M3x16 screws, washers and nuts.

![Fan, wall, screws, washers and nuts](assets/assembled.png)

**Use it** to screw a square axial fan against the inside of a flat wall, floor or lid, with a grille in front of its blades.
**Don't use it** to keep fingers, dust or water out: the slots are 2.5 wide and nothing here was checked against a safety standard. For air without a fan, use `vent`.

## Presets
Fan size plus direction, for example `80 wall`:
- `wall`: prints **upright**. Slots and screw holes end in a 45° point at the top, as in `vent`, so there is no overhang or bridge.
- `floor`: prints **flat on the bed**, also for a lid that prints flat. Square slots, round holes.

| Preset | Hole spacing | Fan's own opening | Grille | Open area `wall` | `floor` | Share of the fan's opening | Sunon page |
|---|---|---|---|---|---|---|---|
| `40` | 32 | 40.4 | 38 | 648 mm² | 645 mm² | 51%, 50% | 29 |
| `60` | 50 | 63.5 | 58 | 1444 mm² | 1462 mm² | 47%, 48% | 44 |
| `80` | 71.5 | 77.2 | 78 | 2710 mm² | 2734 mm² | 58%, 58% | 56 |
| `92` | 82.5 | 91.3 | 90 | 3515 mm² | 3576 mm² | 54%, 55% | 67 |
| `120` | 105 | 123.6 | 118 | 6181 mm² | 6257 mm² | 52%, 53% | 75 |

The spacing has ± 0.3 in the drawings. "Own opening" is the diameter of the inlet of one model per size; where it is wider than the frame, the frame's sides cut it off, and that is
the area the share uses. Other models differ. The fan's hub blocks part of its opening too, and that isn't taken off. It is the area of the holes, not an air flow.
**About half stays open:** for more air, make `slot_w` larger or `bar_w` smaller. Not every fan of a size has these holes: Noctua's NF-A12x25r, for one, is listed with 93 x 83. Measure yours.

## What you must supply
**The fan, and four screws with nuts that suit it.** The fans' holes are 4.3 ± 0.3 in every drawing used, and Sunon recommends **M4** machine screws (data sheets of an 80 and a 120 mm fan).

| Screw | Through a 4.3 hole? | |
|---|---|---|
| M4 | Yes, the maker's choice | **Not in `hardware/fasteners.yaml`:** look in the mixed box. Set `screw_d` to 4.7 (`screw_clearance_d`, untested). On a 40 mm fan the head may be at most 7.2 across |
| M3 | Yes, with about 1.3 of play | On hand up to 20 long, and **the default**. Put a washer (7 across) under the nut |
| M2.5 | Yes, but loose | Its nut is 5 across flats, on a hole that may be 4.6: only with a washer. Not recommended |
| M2 | Falls through | Head 3.8 and nut 4 are smaller than the hole. Don't use it |

**Length** = wall + the plastic the screw goes through in the fan + 0.5 washer + 2.4 nut. Look at the fan's corner first:
- **Solid corner** (the drawings of the 40 mm fans have 4 holes, not 8): the screw goes through the whole fan. With a 2.4 wall: M3x16 for a 10 mm fan, M3x20 for a 10 mm fan in a wall up to 7.
  **For a 20 mm deep fan you need more than 25 mm, which isn't on hand.**
- **Flanges** (8 holes, most of the larger fans): the screw only goes through the near flange. That is 4 in the drawing of the 120 x 25. M3x12 then fits a 2.4 wall. The nut goes behind the flange: check that it fits there.

## Placing it
Origin in the middle of the fan, on the **outside** face, **+Z pointing out**, +Y up. There is no `Add`: only cut `Cut`. In a wall **+Y must point up**.
The matrices for every wall and the floor are in the card of `vent`: they are the same here.

- The fan's frame lies against the inside, `frame` wide around the origin. Keep that square flat and free of posts.
- `thickness` must be at least the wall. Anything behind it within that depth is cut too.
- `Cut` clears a square a little larger than the fan, `above` high, outside the surface.
- Screw heads lie on the outside. To sink them, use thicker plastic and cut `screw-hole` at the four corners too.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `frame` | preset | 30 to 140 | Side of the fan |
| `spacing` | preset | 24 to 125 | Screw holes, middle to middle |
| `open_d` | preset: `frame` - 2 | 28 to 120 | Circle that the grille fills |
| `inlet_d` | preset | 28 to 140 | The fan's own opening. Only used for `open_share` |
| `screw_d` | 3.6 | 2.6 to 5.7 | Screw holes: M3 from `printing/fits.yaml` |
| `lead` | 0.2 | 0 to 1 | Chamfer where the screws go in, to guide them. The heads rest around it, so keep it small |
| `slot_w` | 2.5 | 2.5 to 6 | Width of a slot. Default from `vent` |
| `bar_w` | 1.6 | 1.2 to 4 | Plastic between slots and between rows. Default from `vent` |
| `slot_l` | 40 | 30 to 60 | Longest slot wanted. A wider grille gets 2 rows, or 3 at most |
| `thickness` | 5 | 1 to 20 | How far everything goes in |
| `above` | 0.5 | 0.2 to 5 | Space cleared outside. It joins the holes into one body |

For another fan, change `frame`, `spacing`, `open_d` and `inlet_d` together. Leave plastic beside the screws: `spacing` x 1.41 - `open_d` must be larger than the screw head.
Worked out, don't edit: everything else, with **`open_area`** (mm²) and **`open_share`** (%). For your own sizes, read them as shown under "Open area" in the card of `vent`.

## Print
`wall` upright, `floor` flat, both without supports. No test print is needed: no bridge, and the only fit is a screw hole that is `proven`. `test.3mf` is the corner in the picture.
It can check the hole spacing against a real 40 mm fan.

## Known limits
- Checked in CAD: every preset and both ends of the ranges against openings worked out one by one; pins at the drawings' hole positions; `open_area` and `open_share`; no overhang and
  no bar under 1.6 in the test print and in walls with the 60, 80, 92 and 120.
- Not checked: air flow, noise, how much the bars vibrate or bend, and whether blades that stick out touch them. Some fans have no room there: hold a ruler across the frame.
- Not checked with a real fan. No strength simulation: the screws clamp the fan and its weight is small (32.5 to 220 g for these models).

## Results
None yet.

## Sources
- Hole spacing, hole size, openings, weights: Sunon, *DC Brushless Fan & Blower* catalogue 240-E, printed pages in the table
  ([PDF at DigiKey](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5342/Sunon_DC_Brushless_Fan__26_Blower__240_E_-2487579[1].pdf)). Models EF40201, PE60251, PF80251, PF92251, PMD1212PTB.
- M4, and a second drawing of the spacing: Sunon data sheets [PF80252V1](https://sy-dep-epc-lpc.web.cern.ch/components/datasheets/epc-lpc%20(converters)/PF80252V1%201000U%20A99-24VDC%20Axial%20Fan%2080x25-Sunon.pdf)
  (page 6: 71.5) and [D12042330G](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/8885/%28D12042330G-01%29-0.pdf) (page 8: 105).
- Noctua's 93 x 83: [search result for its product page](https://noctua.at/en/products/fan/nf-a12x25r-pwm/specification), not opened.
- Points, slot sizes and rows: `vent`.
