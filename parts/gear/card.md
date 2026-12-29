---
summary: Gears for parallel shafts, any size. Spur, helical and herringbone, plus a ring with inner teeth for planetary sets, and a rack
kind: loose bodies Gear (part.sc), Ring (part-ring.sc), Rack (part-rack.sc)
status: untested
---
# Gear

Left: a planetary set with herringbone teeth. Right: a helical pair, and a spur gear on a rack:

![Planetary set, helical pair, rack](assets/assembled.png)

The test print, a stand and four gears:

![Test print](assets/preview.png)

**Which gear do I need?** See [`guides/GEARS.md`](../../guides/GEARS.md).

**Use it** to change speed or force between parallel shafts, or to turn turning into sliding (rack).
**Don't use it** where a broken tooth could hurt someone, near heat, or for fast running for hours: printed teeth wear and soften. For shafts that cross use `bevel-gear` or `worm-gear`.

## Presets
All three files have them. Then set `teeth`, `module` and the rest.

| Preset | `helix_angle` | `double` | |
|---|---|---|---|
| `spur` | 0 | 0 | Straight teeth. Simplest, and slides on along the shaft |
| `helical` | 20 | 0 | Quieter, but pushes along its shaft: give it a stop on both sides |
| `herringbone` | 30 | 1 | Quiet, no push along the shaft, and keeps itself in line. **Can't slide in along the shaft** next to its mate |

## Making a pair
1. **Same** `module`, `press_angle`, `width`, `double` and `backlash` in both.
2. **Opposite sign** of `helix_angle` for two gears side by side, and for a gear and its rack. The **same sign** for a gear inside a ring.
3. **Distance between the shafts:** `module` x (teeth + teeth) / 2. Inside a ring: `module` x (ring teeth - gear teeth) / 2. Rack: from the gear's axis to the pitch line is `module` x teeth / 2.
4. **Few teeth:** below 17 (below 12 with `press_angle` 25), read `shift_min` and set `shift` to at least that. Give the other gear the same with a minus. The distance stays as it was.
5. **Ratio:** teeth of the driven gear / teeth of the driving one.

**To draw them in mesh,** with the second gear on +X: turn it about its own axis by 180 + 180 / its teeth. A gear in a ring: move it along +X, don't turn it.
Then check with `inspect.interference`.

**Planetary set:** ring teeth = sun + 2 x planet. With three planets, (sun + ring) must divide by 3. Ring held, sun driving, carrier out: ratio 1 + ring / sun.
The ring should have at least 12 teeth more than the gear in it.

## Placing it
- `part.sc` and `part-ring.sc`: axis on Z, from z = 0 to `width`. A tooth (ring: a space) is at +X, half way up.
- `part-rack.sc`: runs along +X from x = 0, teeth towards +Y, pitch line at y = 0. Its first tooth is at x = half a pitch. `rack_l` is its length.
- Join a hub, spokes or a second gear to it as you like. For a set screw add `screw-hole` or `heatset-boss` to a hub.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `module` | 2 | 1 to 5 | Size of the teeth. 1.5 or more prints well with a 0.4 nozzle |
| `teeth` | 20, ring 60, rack 12 | 10 to 120, ring from 34, rack from 2 | Number of teeth. Outside diameter: `module` x (teeth + 2) |
| `width` | 8 | 3 to 40 | Along the shaft. Usual is 4 to 6 modules |
| `helix_angle`, `double` | preset | -35 to 35, 0 or 1 | Slope of the teeth. Positive is right-hand. `double` 1 turns them back half way |
| `press_angle` | 20 | 20 to 25 | 25 gives stronger teeth and allows fewer, but doesn't fit bought gears |
| `backlash` | 0.3 | 0 to 1 | Play between the teeth of the pair, each gear giving half. `gear_teeth` in `printing/fits.yaml`, a guess |
| `shift` | 0 | -0.5 to 0.5 | Gear only. See "Making a pair" |
| `shaft`, `gap` | 5, 0.4 | 2 to 30, 0.1 to 0.6 | Gear only. Shaft diameter and play: 0.4 is snug, 0.5 turns freely (`joint_gap` in `printing/fits.yaml`) |
| `flat` | 0 | 0 to 2 | Gear only. Taken off one side of a D-shaped shaft. **Measure the shaft.** The flat is at +X |
| `rim`, `back` | 5, 4 | 3 to 20, 2 to 20 | Plastic outside the ring's teeth, below the rack's |

Read back: `tip_w` (width of a tooth at its tip, keep it above 0.8) and `hub_wall` (plastic round the hole, keep it above 2).

**Module and pressure angle are measured on the end face.** That is why the distance doesn't depend on the slope. A bought helical gear is usually measured square to its teeth instead: its number is smaller, by the cosine of the slope.

## How much it carries
From the simulation below, for one tooth at the default size: 7 kg safe at the pitch circle. In other sizes, roughly: **safe kg = 7 x (module / 2) x (width / 8)**. An estimate, and only for solid teeth.
Torque in Nm = kg x 9.81 x pitch radius in mm / 1000: about 1.4 Nm for the default gear. A round shaft slips long before that: use a D shaft, a set screw, or make gear and shaft one piece.

## Print
Flat on the bed, never standing. PETG, 0.2 mm layers, recipe `standard`, no supports. With modules up to 2 the teeth come out solid with 3 walls. If the first layer spreads and the teeth catch, scrape the edge.
Grease helps against wear and squeaking.

## Test print
`test.3mf`: about 48 min and 13 g by the slicer. Module 1.5, 18 teeth. The gear without dots goes on the middle peg, the others round it. One dot = 0.1 play, two = 0.3, three = 0.5.
1. Put on one gear at a time next to the middle one. Which turn freely all the way round, and which bind?
2. Hold the middle one still. How much do they rattle?
3. Turn the best one 50 times. Any dust, squeaks or tight spots?

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**One tooth pushed at its tip.** The default spur gear: module 2, 8 wide. The whole force on the outer third of a single tooth, the worst moment of the turn; the gear is held in its hole. Gears with more teeth are a little stronger. **Not simulated:** the grip on the shaft, wear and heat.

![One tooth pushed at its tip](assets/strength.png)

| Filament | flat, as it prints | standing on its rim |
|---|---|---|
| PETG Basic | 21.6 kg, safe **7.2 kg** (plastic yields) | 13.5 kg, safe **4.5 kg** (layers part) |
| PETG Matte | 19.6 kg, safe **6.5 kg** (plastic yields) | 10.3 kg, safe **3.4 kg** (layers part) |
| PLA Basic | 17.6 kg, safe **5.9 kg** (plastic yields) | 12.2 kg, safe **4.1 kg** (layers part) |
| PLA Translucent | 25.1 kg, safe **8.4 kg** (plastic yields) | 9.99 kg, safe **3.3 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Checked in CAD: volumes in 17 sizes with both ends of the ranges. Six pairs, planetary sets and gears on racks touch nothing while rolling through a tooth and, for pairs, through 90 % of the play. As a one-off: a pair touches just past its play, and our gears mesh with SolidCraft's own.
- Not checked: noise, wear, heat, and speed. Teeth in the CAD are exact; printed ones aren't.
- Not made for gears with fewer than 10 teeth.
- A herringbone planetary set can't be put together from loose pieces: print it in place (not tried), or use helical gears and turn them in together.

## Results
None yet.

## Sources
- Involute teeth with the usual heights: 1 module above the pitch circle, 1.25 below. Own drawing.
- Printing advice, read as search summaries: [Sovol](https://www.sovol3d.com/blogs/news/3d-printing-gears-that-actually-work-backlash-orientation-and-material-tips), [Sculpteo](https://www.sculpteo.com/blog/2019/11/20/3d-printed-gears-pro-design-tips-and-software-advice/).
