---
summary: Loose double-ended clip that snaps two parts together, with a slot for each. Prints flat, so it is strong whichever way the parts print
kind: loose body Clip, and feature (CutA + CutB)
status: untested
---
# Snap clip

Two parts joined, cut through the middle, and a loose clip:

![Two parts joined by a clip](assets/assembled.png)

The test print, two joints and three clips:

![Test print](assets/preview.png)

**Not sure which snap fit to use?** See [`guides/SNAP-FITS.md`](../../guides/SNAP-FITS.md).

**Use it** to join two halves of a case, or panels edge to edge, with nothing showing outside. It works in any print direction of the parts, and a broken clip is reprinted on its own.
**Don't use it** in thin walls: each part must be about 19.5 deep and 8.5 thick at the default size. Not for a lid you open every day (`snap-latch`), nor to position the parts exactly: add pegs or a lip.

## Placing it
Origin in the plane where the parts meet, in the middle of the clip. Part A is below (-Z), part B above. The arms bend along X; Y is the clip's thickness.
Cut `CutA` from part A and `CutB` from part B. Each slot reaches 0.5 past the meeting plane, so don't swap them. Print `Clip` separately, or remove it.
Use at least two clips, or the parts can turn about one.

## Presets
| Preset | `hold_angle` | |
|---|---|---|
| `removable` | 45 | Pull the parts apart to open it again |
| `fixed` | 80 | Holds for good: there is no way to reach the hooks. To open it you break the clip |

The slots differ a little, so use the same preset for clip and slots.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `arm_t` | 1.6 | 1.2 to 2.4 | Thickness of the arms. Thicker is stronger and makes the clip longer |
| `hook` | 0.8 | 0.6 to 1.4 | How far the hooks stick out. More holds harder and makes the clip longer |
| `thick` | 4 | 3 to 10 | Thickness of the clip. Twice as thick holds twice as much |
| `hold_angle` | preset | 35 to 80 | Slope of the holding faces |
| `gap` | 0.5 | 0.2 to 0.6 | Total play across: `tab_sliding` in `printing/fits.yaml`, proven for a plain tab |
| `slack` | 0.2 | 0 to 0.4 | How far the parts can move apart before the hooks touch, on each side. `snap_fit` in `printing/fits.yaml`, a guess |

**The arms can't be overstrained.** They touch each other after `hook` + 0.2, and their length `arm_l` is worked out so that this is 2.1 % strain, the limit for printed PETG along the layers.
Useful worked-out values: `tip` (half the clip's length, 17.3), `slot_deep` (17.8) and `slot_wide` (7.3). Don't edit them.

## How hard it holds
Estimates for PETG with friction 0.4, per clip, not tested:

| | Push in | Pull out, `removable` |
|---|---|---|
| `thick` 4 | 0.8 kg | 1.5 kg |
| `thick` 8 | 1.7 kg | 3 kg |

A `fixed` clip should hold until something breaks: see Strength.

## Print
Clip: flat, as in the test print, never standing. The parts: any way. PETG, 0.2 mm layers, recipe `standard`, no supports, no brim in the slots.

## Test print
`test.3mf`: about 34 min and 8 g by the slicer. One mark = removable, two marks = fixed. There is a spare removable clip.
1. Removable: push a clip into one part, then press the other on. Does it click by hand? Are the parts tight together, or is there a gap you can see or feel?
2. Pull them apart. Too easy, right, or too hard? Do it 20 times: any white marks, or a looser click?
3. Fixed, last, because it may not come apart: does it hold a firm pull?

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Two parts pulled apart, fixed clip.** The default clip with `hold_angle` 80, 4 mm thick. One part holds the hooks of one end, the other pulls at the other end. **Not simulated:** the hooks slipping off, and the parts themselves. The removable clip lets go much earlier: see How hard it holds.

![Two parts pulled apart, fixed clip](assets/strength.png)

| Filament | lying flat | standing, don't |
|---|---|---|
| PETG Basic | 13.1 kg, safe **4.4 kg** (plastic yields) | 9.57 kg, safe **3.2 kg** (layers part) |
| PETG Matte | 11.8 kg, safe **3.9 kg** (plastic yields) | 7.32 kg, safe **2.4 kg** (layers part) |
| PLA Basic | 10.6 kg, safe **3.5 kg** (plastic yields) | 8.61 kg, safe **2.9 kg** (layers part) |
| PLA Translucent | 15.2 kg, safe **5.1 kg** (plastic yields) | 7.08 kg, safe **2.4 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Checked in CAD at both presets and both ends of all ranges: volumes, no touching when joined or within the slack, and that the hooks catch by the calculated volume. The arms are not bent in CAD: that they go in is calculated.
- Not checked: how it feels, wear, and parts pried apart at an angle, which loads one hook more.
- A clip kept under load slowly gives way, PLA soonest.
- The slack lets the joint rattle a little. For a tight joint, try `slack` 0 after the test print.

## Results
None yet.

## Sources
- Strain limit and beam formula: Bayer's guide and Prusament's data sheet, see the sources in [`snap-latch`](../snap-latch/card.md). Prying loads and wear are not in them.
- Printing snap arms flat: [Core77](https://www.core77.com/posts/65318/how-to-design-snap-fit-components), read as a search summary. Own design.
