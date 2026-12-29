---
summary: Bevel gears for shafts that cross at 90 degrees, with straight or spiral teeth, any ratio up to 1 to 5
kind: loose body Gear, used in pairs
status: untested
---
# Bevel gear

A spiral pair, 16 and 24 teeth, in the test stand:

![Pair in the test stand](assets/assembled.png)

The test print:

![Test print](assets/preview.png)

**Which gear do I need?** See [`guides/GEARS.md`](../../guides/GEARS.md).

**Use it** to turn a drive round a corner, with or without changing its speed.
**Don't use it** for shafts at another angle than 90 degrees, or for a large reduction: use `worm-gear`.

## Making a pair
Insert the part twice.
1. **Swap `teeth` and `mate`** in the second. The ratio is one divided by the other.
2. **Same** `module`, `face`, `press_angle` and `backlash`.
3. **Opposite sign** of `spiral_angle`, and of `shift` if you use it.
4. `shift` must be at least `shift_min`, for the gear with fewer teeth. 0 is enough from 13 teeth in an equal pair, and from 16 in a 1 to 2 pair.

## Placing it
**The origin is where the two shafts cross.** The gear sits on +Z with its small end towards the origin. Its flat back is at `far`.
- Second gear: turn it about Z by 180 + 180 / its teeth, then by 90 degrees about Y. Its shaft is then on +X, and the teeth mesh.
- **Both gears push each other outwards.** Put a wall or washer behind each back, or they climb out of mesh. Leave about 0.4 there. More makes the play larger.
- The wall behind one gear must stay clear of the other gear's tips: `tip_r`.
- Neither shaft may reach past the origin.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `module` | 2 | 1.5 to 5 | Size of the teeth at their big end |
| `teeth`, `mate` | 20, 20 | 12 to 60 | Teeth of this gear, and of the other. At most about 1 to 5 |
| `face` | 8 | 4 to 20 | Length of the teeth. At most a third of `cone_l` |
| `spiral_angle` | 0 | -35 to 35 | 0 = straight. Spiral runs quieter |
| `press_angle`, `backlash`, `shift` | 20, 0.3, 0 | 20 to 25, 0 to 1, -0.4 to 0.4 | As in `gear` |
| `hub` | 3 | 0.5 to 10 | Plastic added on the inside for a longer hole. Keep `inner_z` above 0 |
| `shaft`, `gap`, `flat` | 5, 0.4, 0 | 2 to 20, 0.1 to 0.6, 0 to 2 | As in `gear` |

Read back `hub_wall`, the plastic round the hole at its thinnest: above 1.5.

## Print
On its flat back, small end up. PETG, 0.2 mm layers, recipe `standard`, no supports.

## Test print
`test.3mf`: about 47 min and 16 g by the slicer.
1. Hold both gears in place in the stand, meshed, and push a pin into each from outside, through the wall. The pins are snug in the stand, and the gears turn on them.
2. Turn one gear. Does the other follow without tight spots, all the way round?
3. Do the gears stay against their walls? How much play is there?

## Known limits
- Checked in CAD: volumes in six sizes, and five pairs, straight and spiral, that touch nothing while rolling through a tooth and through 85 % of the play.
- **Not simulated.** Count on clearly less than a `gear` of the same module and width: the teeth get smaller towards the inner end.
- The teeth are the usual approximation of a true bevel gear (Tredgold). Not made to fit bought ones.
- Not checked: noise, wear and heat.

## Results
None yet.

## Sources
- Tredgold's method: the teeth are drawn as those of a flat gear on the cone square to them, then projected onto the big end. Own drawing.
- Involute teeth with the usual heights: 1 module above the pitch circle, 1.25 below. Own drawing.
- Printing advice, read as search summaries: [Sovol](https://www.sovol3d.com/blogs/news/3d-printing-gears-that-actually-work-backlash-orientation-and-material-tips), [Sculpteo](https://www.sculpteo.com/blog/2019/11/20/3d-printed-gears-pro-design-tips-and-software-advice/).
