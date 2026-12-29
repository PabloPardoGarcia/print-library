---
summary: Storage bin that fits Gridfinity baseplates and stacks, in grid units, with optional dividers, scoops, label shelves and magnet holes, plus a baseplate
kind: standalone
status: untested
---
# Grid bin

![A baseplate cell and two low bins, as printed for the test](assets/preview.png)

In use, cut open: the screw bin on a 2 x 2 baseplate, with one M3 screw of each length, and two stacked bins behind it.

![Bins on a baseplate, cut open](assets/assembled.png)

**Use it** to sort small things in a drawer, together with any other Gridfinity bins and baseplates.
**Don't use it** for liquids, as a box with a lid (`slide-lid-box`), or where bins must stay put when tilted: they only stand in the baseplate.

## Files and presets
- `part.sc`: the bin, body `Bin`. `part-base.sc`: the baseplate, body `Base`, only with `units_x` and `units_y`.

| Preset | Outside, without lip | What it is |
|---|---|---|
| `1x1x3`, `2x1x3`, `2x2x6` | 41.5 x 41.5 x 21, 83.5 x 41.5 x 21, 83.5 x 83.5 x 42 | Open bins |
| `screws 2x1x4` | 83.5 x 41.5 x 28 | Four compartments with scoop and label shelf: one for each length of a screw size in `hardware/fasteners.yaml`. Each is 19.4 x 39.1 and holds 14 cm³. 25 pieces of the largest, M3x20, are 5.3 cm³ of steel, so they should fit loose; not tried |
| `test 1x1x2` | 41.5 x 41.5 x 14 | For the test print |

The lip adds 4 to the height. Print one `screws 2x1x4` each for M2, M2.5 and M3. For nuts and washers, set `across` to 2 or 3.

## Placing it
Origin in the middle, on the underside. A bin at the baseplate's origin is in place; the next cell is 42 further. The front, with the scoops, is -Y; label shelves are at the back.
A bin on top of another comes to rest 0.35 below a whole number of units, on the slopes of the lip: put it at 7 x `units_h` - 0.34.
An even number of cells has its middle between two cells: shift a 1-wide bin by 21 on a 2-wide baseplate.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `units_x`, `units_y` | 1 | 1 to 6 | Grid cells of 42. Also in the baseplate. 6 is 252 wide, the most that fits the bed: check that the slicer accepts it |
| `units_h` | 3 | 2 to 12 | Height in units of 7, without the lip |
| `across`, `along` | 1 | 1 to 8 | Compartments along X and Y. Dividers = this minus 1. Keep each at least 6 wide |
| `wall` | 1.2 | 0.8 to 2.4 | Outside walls |
| `div_t` | 1.2 | 0.8 to 3 | Dividers. They end 0.5 below the bin's height |
| `floor_t` | 2.25 | 1.2 to 6 | Floor above the feet. 2.25 puts it at 7 |
| `scoop` | 0 | 0 to 20 | Radius of the curve at the front of the floor, to slide things out. 0 = none |
| `label` | 0 | 0 to 20 | Depth of the label shelf at the back. The lip covers its last 1.4. 0 = none |
| `lip` | 1 | 0 or 1 | 1 = other bins can stand on top. 0 = flat top; the rim keeps leaning in by 1.4, which stiffens it |
| `magnets` | 0 | 0 or 1 | 1 = four magnet holes under each cell |

All except `wall`, `div_t`, `floor_t`, `scoop` and `label` are whole numbers without a unit (`"2"`, not `"2 mm"`).
A scoop or shelf that doesn't fit is made smaller without a message: `curve` and `shelf` are the sizes used. Don't edit the other worked-out values.

## Fit
All gaps come from the specification, not from `printing/fits.yaml`: 0.25 to each side between foot and baseplate, 0.5 in total. That is the same as `tab_sliding`, which is `proven` on this
printer for joints up to 14 long, so bins should drop in easily. A 42 mm foot hasn't been tried.
Our baseplate is open underneath, so a bin in it stands on the table, 0.35 above the slopes. A bin on another bin does rest on the slopes.

**Magnets:** the user's 6 x 2 magnets are exactly the size gridfinity.xyz names. Its drawing has holes of 6.5; here they are 6.4 (`magnet_pocket`, proven) and 2.2 deep (the drawing gives no
depth). They sit where the drawing has them, 26 apart. Without glue they may drop out. Our baseplate is an open frame **without magnets**: holes only help on someone else's magnetic plate.
The drawing also has 3 mm screw holes in the middle of the magnet holes. They are left out.

## Print
As they stand, without supports. All slopes are 45°: feet, underside of the lip, label shelves. Only these are flat overhangs, and all are short bridges: the 0.5 gap between the feet of
larger bins, and the roofs of the magnet holes (6.4 across).
Two edges are sharp in the drawing, the top of the lip and of the baseplate. Here they end in a 0.4 flat, 0.4 lower, because a nozzle can't print less. The slopes that carry the bin are unchanged.

## Test print
`test.3mf`: one baseplate cell and two low bins, 0.2 layers, PETG Basic. No dividers, magnets or other hardware.

1. Does a bin drop into the baseplate by its own weight, in all four directions, and lift out with one hand? How much does it move sideways?
2. Does the second bin stand flat on the first, without rocking, and come off easily?
3. Are the feet clean where they start on the bed, and is the lip's thin edge whole?
4. If you know someone with Gridfinity: does it fit their plate? That is the only real test of compatibility.

## Known limits
- Checked in CAD: 15 bins and 3 baseplates against volumes and outside sizes worked out from the drawing, among them both ends of the size ranges and 6 x 6 x 12; 0.245 of free movement to each side; contact on
  both slopes, on the plate and on the lip, at the calculated depth; 3 x 2 on 3 x 2; magnets at the drawn positions; M3 screws in the screw bin.
- Not checked: a real print, a bin or plate from someone else, how stiff large thin bins or a large open baseplate are. No strength simulation: it only holds small things.
- Many compartments in a small bin aren't refused: under about 6 wide the rounded corners meet and it fails.
- The baseplate is a frame 4.25 high with 0.4 to 0.8 wide edges on top. It lies loose; there is no way to screw it down.

## Results
None yet.

## Sources
- **Specification:** [Gridfinity Design Reference v5](https://gridfinity.xyz/assets/img/spec_draft_willtree8.jpg), drawing by willtree8, on [gridfinity.xyz](https://gridfinity.xyz/specification/) (unofficial community site).
  Used: 42 grid, 41.5 bin, 7 height unit, feet 0.8 / 1.8 / 2.15, baseplate 0.7 / 1.8 / 2.15, lip 0.7 / 1.8 / 1.9, corner diameters 7.5 and 8, magnet holes 4.8 from the foot's edge.
- **Second source for the numbers:** `standard.scad` and `gridfinity-baseplate.scad` in [Gridfinity Rebuilt](https://github.com/kennetek/gridfinity-rebuilt-openscad) (Kenneth Hodson, MIT).
  Same grid, feet, baseplate, lip and corners. It cites the same site, so it confirms how the drawing is read more than that the drawing is right.
- **Licence: MIT.** Gridfinity is by Zack Freedman. His [video](https://www.youtube.com/watch?v=ra_9zU-mnl8) calls it free and open-source hardware, and Gridfinity Rebuilt reproduces its MIT licence, "Copyright (c) 2023 Zachary Freedman and Voidstar Lab LLC".
  Keep that notice when you share these models: see [`THIRD-PARTY.md`](../../THIRD-PARTY.md). The drawing above is marked CC BY-NC-SA. That is about the drawing, which isn't included here.
- Only the sizes were used: the model is our own. Extra depth of the magnet holes: `magnet-pocket`.
