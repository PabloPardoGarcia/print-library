---
summary: Box with a lid held by four screws in heat-set inserts and positioned by a lip, any size, for M2, M2.5 or M3
kind: standalone (Box + Lid)
status: untested
---
# Screw-together box

Closed, cut through two of its screws. They go into heat-set inserts in the corner columns:

![assembled](assets/assembled.png)

The default box in `test.3mf`, with its lid turned over to show the lip:

![preview](assets/preview.png)

**Use it** for a box that is opened now and then, such as a case for electronics.
**Don't use it** for a box you open often (`hinged-box`, `slide-lid-box`), where water or dust must stay out (there is no seal), where nothing may stand above
the lid, or to carry a known load: its strength is neither tested nor simulated.

Made from `heatset-boss` and `screw-hole`. Choose the file by screw size:

| File | Needs, with the 3 mm lid | Corner columns |
|---|---|---|
| `part.sc` | 4 M3x5 inserts, 4 M3x8 screws | 9.3 mm |
| `part-M2.5.sc` | 4 M2.5x4 inserts, 4 M2.5x6 or M2.5x8 screws | 7.1 mm |
| `part-M2.sc` | 4 M2x3 inserts, 4 M2x6 screws | 6.8 mm |
| `part-lip-test.step` | Nothing. Not a box: the test print for the lip, see Print | |

A file is added for each new screw size in `hardware/fasteners.yaml` that has an insert. The build prints which screws fit.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `inner_l`, `inner_w`, `inner_h` | 60, 40, 25 | 25 to 240, 25 to 240, 8 to 200 | Inside size. The corner columns take about 9 x 9 mm of each corner with M3, 7 x 7 mm with M2 and M2.5 |
| `wall` | 2.4 | 1.8 to 3.5 | Walls and floor |
| `lid_t` | 3 | 2 to 6 | Lid. If you change it, recheck the screw: it must reach at least 3/4 of the insert length into the box, and no more than insert length + 1.5 |
| `corner_r` | 4 | 3 to 6 | Outside corners. Must be more than `wall` and less than 3.4 x (`wall` - 0.5) |
| `lip` | 2 | 0 to 5 | How far the lid's lip reaches into the box. 0 gives a flat lid without a lip |
| `lip_t` | 2.4 | 1.2 to 3.5 | Lip thickness |
| `lip_gap` | 0.15 | 0.05 to 0.3 | Lip to wall, on each side. From `printing/fits.yaml`, untested |
| `lip_lead` | 0.4 | 0.2 to 0.8 | Chamfer on the lip's lower outside edge, to guide it in |

**Check `corner_r` when you change `wall`.** Above that limit the corner columns stick out through the rounded corners, and SolidCraft
gives no error. With a 1.8 wall the largest is 4.4; with a 3.5 wall the smallest is just over 3.5.
Both ends of the ranges are checked in CAD for every screw size. At 240 the box alone fills the bed: print the lid separately.
With a larger screw the columns are wider: the inside must be at least 2 x `post_d` long and wide, which is more than 25 from M6 up.
Don't edit `post_d`: it comes from the insert preset.

## The lip
Four straight ribs under the lid, one along each wall. They stop 0.4 mm + `lip_gap` before the corner columns, so they stay clear of the
columns, the inserts and the screws, and `corner_r` doesn't affect them. The walls stop the lid from shifting, the screws only hold it down.

- **It is on by default.** Without it only the screws position the lid. 2 mm is enough for a lead-in and 1.6 mm of straight side, and
  leaves most of even the lowest box (8 mm) free.
- **It takes room.** Next to the walls, 2 mm less height is free, up to 2.6 mm from the wall. For something tall against a wall, lower `lip` or set it to 0.
- **Keep `lip_gap` small.** The lid's holes are drawn with 0.3 mm of play on each side of the screw (0.4 for M2.5), but holes come out smaller than drawn on
  this printer, by an amount nobody measured. If less play is left than `lip_gap`, the screws stop the lid before the lip does. Use the smallest gap that works in the lip test.

## Using it
Insert `part.sc` with your sizes in `parameters`. It gives the bodies `Box` and `Lid`, lid in place on top. The origin is the centre
of the underside. Then join and cut your own features (standoffs, cable openings) on `Box` and `Lid`.
The screw heads stand above the lid (3 mm for M3).
Keep your own features on `Box` and `Lid` out of the lip's way: it is part of `Lid`.
The lid's holes are plain, with the 0.2 chamfer of `screw-hole` on the outside: any head that is flat underneath works, countersunk doesn't.

## Print
Box upright. **Lid with its outside face on the bed and the lip pointing up**: turn it over in the slicer, because `part.sc` has it in place on the
box. No supports, 4 walls (suggested, not tried yet). `test.3mf` has both laid out this way. With `lip` = 0 either side of the lid can go down.

**Print this first:** `part-lip-test.step`, about 65 x 65 mm and 5 mm high, about 8 cm³ of plastic. It has the four corners of the smallest
box as a low frame, and three lids with a gap of 0.1, 0.15 and 0.2 marked on them. No screws or inserts. It is a closed frame and not a
single corner, because a gap can only be felt when the lip has a wall on both sides. Print it in PETG, 0.2 mm layers, as it lies.

Put each lid on the side of the frame that was on top while printing. Good: it goes on by hand, lies flat all round, and hardly moves
sideways. Report which lids go on, and which is the tightest that still lies flat.

## Known limits
- Nothing is printed. `lip_gap` is an estimate.
- The test's walls are 25 mm long. Long walls can bow, which the test doesn't show: a large box may need more gap.
- The software checks cover the closed box, lowering the lid straight down, and pushing it towards each wall, for every screw size at the
  default size and in the smallest box. They don't cover a tilted lid, warping or strength.

## Results
None yet. When built, note how the inserts went in (this also tests `heatset-boss`) and whether the lid lines up.

## Sources
Hardware sizes: `hardware/fasteners.yaml`. Gaps: `printing/fits.yaml`. The lip is our own design.
