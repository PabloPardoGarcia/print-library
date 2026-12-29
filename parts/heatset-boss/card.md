---
summary: Post or flush hole for a brass heat-set insert, M2 to M6 and 1/4-20, with a preset per insert
kind: feature (Add + Cut)
status: untested
---
# Heat-set insert boss

In use, cut through the middle: a screw holds a part on the post, and goes into the insert. The insert is drawn as a plain sleeve:

![assembled](assets/assembled.png)

The test print, with standing posts for M2, M2.5 and M3:

![preview](assets/preview.png)

Cut through the middle of the holes:

![cutaway](assets/cutaway.png)

**Use it** for screws that go in and out more than a few times, or for machine screws in thin parts.
**Don't use it** where the insert can't be reached with a soldering iron, straight from above.

## Presets
Thread x insert length, one per insert on hand: `M2x2.5` `M2x3` `M2x4` `M2.5x4` `M2.5x5` `M3x4` `M3x5` `M3x6` `M4x4` `M4x6` `M4x8`
`M5x6` `M5x10` `M6x8` `1/4-20x12.7`

## Placing it
- **Standing post:** put the origin on the surface. The hole stops at the surface, so the wall under it stays whole.
- **Flush hole:** sink it by its own height: `translate` z = surface - `height`. Join and cut as usual. The post
  disappears into the part, which must be thicker than `height` and reach past the foot on every side, or the post sticks out.
- The post is `insert_od - undersize + 2*wall` across, and `2*foot` wider at the bottom. Keep that clear of walls and boards.
- For another direction, turn the component with `axis` and `angle`.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `insert_od`, `insert_len` | preset | preset | Insert size |
| `undersize` | 0.4 to 0.6, preset | 0.2 to 0.8 | How much smaller than the insert the hole is, from `printing/fits.yaml` |
| `wall` | 2.0 to 3.0, preset | 1.8 to 6 | Plastic around the hole |
| `extra` | 1.5 | 0.5 to 4 | Hole depth below the insert, for melted plastic and the screw tip |
| `height` | `depth` (= `insert_len + extra`) | 4 to 60 | Post height. Taller keeps the hole at the top; shorter lets it go into the part below |
| `lead` | 0.4 | 0.2 to 0.6 | Chamfer at the mouth |
| `foot` | 1.0 | 0.2 to 3 | Flare at the bottom, for strength |

At the mouth the wall is `wall - lead` thick. Both ends of the ranges are checked in CAD on the smallest insert, M3x5 and the largest. The hole goes `depth - height` below the surface
when `height` is the smaller: the part must be thicker than that.

Screw length: thickness of the part being held + up to `insert_len + extra`. Longer hits the bottom of the hole.

## Print
Post upright, no supports, 4 walls or more so the insert melts into solid plastic (suggested, not tried yet).
`test.3mf` has one post for each screw size on hand (now M2x3, M2.5x4, M3x5). Optional: it uses up one insert per post.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Sideways on an M3x5 post 20 mm high.** The held part pushes the screw sideways at the top of a post with `height` 20. The part is held under its 3 mm floor. A post twice as high holds about half. **Not simulated: the insert tearing loose or turning,** which may well come first. 

![Sideways on an M3x5 post 20 mm high](assets/strength.png)

| Filament | post upright | post lying down |
|---|---|---|
| PETG Basic | 14.7 kg, safe **4.9 kg** (layers part) | 21.7 kg, safe **7.2 kg** (plastic yields) |
| PETG Matte | 11.3 kg, safe **3.8 kg** (layers part) | 19.8 kg, safe **6.6 kg** (plastic yields) |
| PLA Basic | 13.2 kg, safe **4.4 kg** (layers part) | 17.6 kg, safe **5.9 kg** (plastic yields) |
| PLA Translucent | 10.8 kg, safe **3.6 kg** (layers part) | 25.2 kg, safe **8.4 kg** (plastic yields) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Round holes come out smaller than drawn on this printer, so expect inserts to go in tight. How to adjust `undersize` is in `printing/fits.yaml`.
- `undersize` comes from published hole sizes, except M2.5 and 1/4-20, which are estimates.
- Insert sizes are read off the box lid. Only M3 is confirmed, at about 5 mm across.
- How hard a screw can pull before the insert tears loose is not known: it can't be simulated here and is not tested. The Strength section covers only a tall post pushed sideways.

## Results
None yet. The first project that uses a boss is the test:
record here how each insert went in and held.

## Sources
Own design. Inserts from `hardware/fasteners.yaml`. The sources of the hole sizes are in `printing/fits.yaml`.
