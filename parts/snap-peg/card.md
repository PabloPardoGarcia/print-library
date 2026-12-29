---
summary: Push-in peg with two spring arms that click behind a round hole, loose with a head, or growing out of a part as a post for a panel
kind: loose body Peg, and feature (Cut); part-post.sc is a feature (Add + Cut)
status: untested
---
# Snap peg

In use, cut through the middle. Left: a loose peg through two parts. Right: a panel on its post:

![Peg through two parts, and panel on a post](assets/assembled.png)

The test print:

![Test print](assets/preview.png)

**Not sure which snap fit to use?** See [`guides/SNAP-FITS.md`](../../guides/SNAP-FITS.md).

**Use it** to fix a cover, panel or bracket through a round hole without screws. The hooks need open space behind the hole, or a closed hole that `Cut` makes deep enough.
**Don't use it** for circuit boards with M2.5 or M3 holes: the thinnest peg is 6.5. Use `board-standoffs`. Nor for heavy loads: a screw holds far more.

## Which file
| You need | File | Bodies | Prints |
|---|---|---|---|
| To pin parts together, 12 or more thick in all | `part.sc` | `Peg`, `Cut` | Peg lying on its flat side |
| A panel held above a surface | `part-post.sc` | `Add`, `Cut` | Upright with the part it stands on |

The upright one bends across its layers, which takes only half the strain. So its arms are longer, and hidden inside the post. Prefer the loose peg where you can.

Presets in both: `removable` pulls out again, `fixed` holds until you squeeze the hooks together from behind.

## Placing it
- **`part.sc`:** origin on the surface the head rests on, +Z out of the head, the peg pointing down. Cut `Cut` from **every** part it goes through. It also makes room for the hooks if the last part is thicker.
- **`part-post.sc`:** origin on the surface the post stands on, +Z towards the panel. Join `Add` to that part and cut `Cut` from the panel, whose underside is at `post_h`.
- The arms bend along X.
- Use two or more pegs, or the panel turns about one.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `d` | 8 | 6.5 to 16 | Peg diameter. The hole is this plus `gap` |
| `arm_t` | 1.6 | 1.2 to 1.8 | Thickness of an arm in its middle. Thicker holds more and needs longer arms |
| `hook` | 0.7 | 0.6 to 1 | How far the hooks stick out |
| `hold_angle` | preset | 35 to 80 | Slope of the holding faces: 45 removable, 80 fixed |
| `gap` | 0.5 | 0.2 to 0.6 | Total play in the hole: `peg_sliding` in `printing/fits.yaml`, proven for a plain peg |
| `slack` | 0.2 | 0 to 0.4 | Play along the peg. `snap_fit` in `printing/fits.yaml`, a guess |
| `grip` | 12 | 6 to 40 | `part.sc`: thickness of everything it holds |
| `head_d`, `head_h` | 12, 2.4 | 10 to 30, 1.6 to 5 | `part.sc`: head |
| `stand`, `panel` | 14, 3 | 5 to 40, 1.2 to 6 | `part-post.sc`: height of the post, and the panel's thickness |

**`grip` and `stand` have a least value, without a message.** The arms need their length. Always read back `held` (loose: must equal `grip`) and `post_h` (must equal `stand`).
At the default size the least is 11.4 for `grip` and about 13.1 for `stand`. A smaller `arm_t` or `hook` lowers it: 10 with `arm_t` 1.2.

**The arms can't be overstrained:** the tongue between them stops them after `hook` + 0.1, and `arm_l` is worked out for that.

## How hard it holds
Estimates for PETG with friction 0.4, per peg at the default size, not tested:

| | Push in | Pull out, `removable` |
|---|---|---|
| Loose | 0.6 kg | 1.2 kg |
| Post | 0.2 kg | 0.4 kg |

A `removable` post holds very little: use `fixed` for anything but a light cover.

## Print
PETG, 0.2 mm layers, recipe `standard`, no supports. The loose peg lies on its flat side: never stand it up. Its holes print any way.

## Test print
`test.3mf`: about 45 min and 15 g by the slicer. One mark in the head = removable (two of them), two marks = fixed. The post is removable.
1. Lay the thin plate (its holes have a chamfer) on the thick one and push the removable pegs in, chamfer side first. Do they click by hand? Do the plates rattle?
2. Pull one out by its head, 20 times. Any white marks, or a looser click?
3. The fixed one: does it hold a firm pull? Does it come out when you squeeze the hooks?
4. Press the panel on the post and pull it off 20 times. Do the arms snap off? They are the weak ones.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Loose peg pulled by its head, `fixed`.** 8 mm peg through 12 mm. The head is held from below, the hooks are pulled away from it. **Not simulated:** the hooks slipping off, and the held parts. The removable one lets go much earlier: see How hard it holds.

![Loose peg pulled by its head, `fixed`](assets/strength.png)

| Filament | lying on its flat | standing, don't |
|---|---|---|
| PETG Basic | 12.7 kg, safe **4.2 kg** (plastic yields) | 10.3 kg, safe **3.4 kg** (layers part) |
| PETG Matte | 11.4 kg, safe **3.8 kg** (plastic yields) | 7.95 kg, safe **2.6 kg** (layers part) |
| PLA Basic | 10.3 kg, safe **3.4 kg** (plastic yields) | 9.23 kg, safe **3.1 kg** (layers part) |
| PLA Translucent | 14.7 kg, safe **4.9 kg** (plastic yields) | 7.63 kg, safe **2.5 kg** (layers part) |

**Panel pulled off its post, `fixed`.** 8 mm peg in a post of 14 mm, printed upright, so the layers are pulled apart. The post is held at its foot. **Not simulated:** the hooks slipping off, and the held parts. The removable one lets go much earlier: see How hard it holds.

![Panel pulled off its post, `fixed`](assets/strength-2.png)

| Filament | upright |
|---|---|
| PETG Basic | 13.8 kg, safe **4.6 kg** (layers part) |
| PETG Matte | 10.6 kg, safe **3.5 kg** (layers part) |
| PLA Basic | 12.4 kg, safe **4.1 kg** (layers part) |
| PLA Translucent | 10.2 kg, safe **3.4 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Checked in CAD for both files at both presets and both ends of all ranges: volumes, no touching in use or within the slack, and that the hooks catch by the calculated volume. The arms are not bent in CAD: that they go in is calculated.
- Not checked: how it feels, wear, sideways loads, and whether the slits stay open in print (0.8 wide at the default size).
- Pushed hard to one side, one hook has only `hook` - `gap` = 0.2 behind the edge.
- The strain of a round slice is estimated a little on the high side.

## Results
None yet.

## Sources
- Strain limit and beam formula: Bayer's guide and Prusament's data sheet, see the sources in [`snap-latch`](../snap-latch/card.md). Prying loads and wear are not in them.
- Pegs with flat sides that print lying down are a common idea in printed pins. Own design.
