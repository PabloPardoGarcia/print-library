---
summary: Printed bolt with a coarse thread, with its nut or a threaded hole for your own part, for clamps, vices and jigs. No metal
kind: standalone (Bolt + Nut), and feature (Cut only)
status: untested
---
# Printed bolt

In use, cut through the middle. Left: `part.sc`, a bolt with a hand knob, and its nut. Right: `part-hex.sc` screwed into a block with `part-hole.sc` cut into it:

![Bolt with nut, and bolt in a threaded hole](assets/assembled.png)

The test print, an upright bolt, a lying one, and three nuts:

![Test print](assets/preview.png)

**Nothing here has been printed yet.** The gap is close to that of a printed vice the user made: see Sources.

**Use it** to move or press something by hand: a vice, a clamp, a jig, an adjustable foot, a big cap or plug.
**Don't use it** where a metal screw fits: `screw-hole` with `nut-trap` or `heatset-boss` is smaller and stronger. Not where a failure could hurt someone, nor to hold a load
for weeks: plastic slowly gives way. It doesn't fit metal screws or nuts: the thread is our own.

## Which file
| You need | File | Bodies |
|---|---|---|
| A bolt to turn **by hand** | `part.sc` | `Bolt`, `Nut` |
| A bolt for a spanner, or one that prints **lying down** | `part-hex.sc`, with `lying` 1 for that | `Bolt`, `Nut` |
| A **threaded hole** in your own part | `part-hole.sc` | `Cut` |

Remove the body you don't need with `solid.remove`. Any bolt fits any nut and hole of the same `d` and `pitch`.

## Sizes
Presets are named diameter x pitch. All values can be changed.

| Preset | `d` | `pitch` | `length` | `head_h` | `grip` | `nut_h` | `nut_wall` | For |
|---|---|---|---|---|---|---|---|---|
| `10x3` | 10 | 3 | 25 | 8 | 5 | 10 | 3 | Light clamps. The ridges are only 0.8 high |
| `12x3` | 12 | 3 | 30 | 10 | 6 | 12 | 3.5 | |
| `16x4`, the default | 16 | 4 | 40 | 12 | 7 | 14 | 4 | Vices and clamps. Close to the user's vice (15.6 x 3.8) |
| `20x5` | 20 | 5 | 50 | 14 | 9 | 18 | 5 | Large clamps |

Nothing under 10: use metal there.

## Placing it
- **Bolt:** origin on the axis, **under the head**, +Z to the tip.
- **Hole:** origin where it opens, going down -Z, `length` deep. It clears 1 mm above the surface for its chamfer. For a hole right through, make `length` more than the thickness.
- Bolt and hole mesh when both origins are at the same point and the bolt is turned over (`"axis": [1, 0, 0], "angle": "180 deg"`). Every full `pitch` further out they mesh again.
  To show the bolt in between, turn it 360 degrees x distance / `pitch`.

```json
{"command": "component.insert_design", "params": {"path": "/path/to/print-library/parts/printed-bolt/part-hole.sc", "configuration": "16x4", "name": "Thread", "translate": [20, 20, 30], "parameters": {"length": "40 mm"}}},
{"command": "solid.combine", "params": {"target": "Block", "tools": ["Cut"], "operation": "cut"}}
```

- Leave at least `nut_wall` of plastic round the hole's thread, and make it at least as deep as `nut_h`.
- For a vice or clamp the bolt must turn in the moving jaw without coming out. That end isn't included: draw a groove and a clip on the tip, as the user's vice has.

## The thread
Right-handed, one start: one turn moves it by `pitch`. The ridges are trapeziums with 45 degree flanks, so they print without supports, upright or in a hole. The ridge is `pitch`/2 - 0.7 high,
with a flat crest of 0.7.

- **`gap` is the total play on the diameter**, as in `joint_gap`: each face of the nut's thread is moved out by half of it, square to itself. The bolt doesn't change with it.
- The tip and the mouths have a chamfer 0.4 deeper than the thread. It cuts the ridge to a point there, so the nut finds its start.

The upright test bolt and a nut, cut through the middle:

![Section of a bolt and a nut](assets/cutaway.png)

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `d`, `pitch` | 16, 4 | 10 to 40, 3 to 6 | Outside diameter of the bolt's thread, and the distance between ridges |
| `length` | 40 | 15 to 150 | Bolt: from under the head to the tip. Hole: its depth |
| `head_h` | 12 | 6 to 30 | Height of the head. **Never less than 2 x `pitch`, without a message**: `tall` is the real one |
| `grip` | 7 | 3 to 20 | Knob only: how far it sticks out past the thread. The knob is `d` + 2 x `grip` wide |
| `nut_h` | 14 | 6 to 40 | Height of the nut |
| `nut_wall` | 4 | 2.5 to 10 | Plastic round the nut's thread. Nut and hex head are `d` + `gap` + 2 x `nut_wall` across the flats |
| `gap` | 0.5 | 0.2 to 0.8 | See above: `screw_thread` in `printing/fits.yaml` |
| `lying` | 0 | 0 or 1, no unit | Hex only: 1 cuts a flat along the whole bolt, to print it lying down |

## Print
0.2 mm layers, no supports, PETG. Recipe `strong` from `guides/PRINTING.md` for light use, `solid` for a vice or clamp (suggested, not tried; the user's vice bolt had 5 walls and 40 % infill).

| Way | Good | Bad |
|---|---|---|
| **Upright on its head** | Round, clean thread. How the user's vice bolt was printed | A pull or a sideways knock works on the layers |
| **Lying on its flat** (`lying` 1) | The layers run along the bolt | The thread is missing on a quarter of the way round, and is rougher next to the flat |

- Tall and thin: over about 80 mm upright, add a brim (a guess).
- Nut: flat on the bed. A hole prints upright or, up to 16, lying on its side as in the vice.
- Put the seam on `aligned`. A blob on the flanks feels like a tight thread: run the nut up and down a few times.

## Test print
`test.3mf`, preset `16x4` with short bolts: one upright, one lying, and nuts with a gap of 0.3, 0.5 and 0.7, marked on the side. PETG Basic, recipe `standard`: about 55 min and 16 g by the slicer.

1. Screw each nut on the **upright** bolt, from the tip to the head and back. Good: it starts within a turn, and turns with two fingers all the way.
2. Which nuts wobble? Which is the nicest?
3. The same three on the **lying** bolt. Do they turn as well? Does the thread catch next to the flat?
4. Take the best nut and run it up and down 20 times. Good: it feels the same and there is no white dust.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Bolt pulled by its nut.** 16 x 4 bolt, only the first 14 mm of it, with a small head. The head is held from below, as by the work it clamps, and a nut of 8 mm pulls towards the tip, square to the flanks.

![Bolt pulled by its nut](assets/strength.png)

| Filament | standing on its head | lying |
|---|---|---|
| PETG Basic | 190 kg, safe **63 kg** (layers part) | 267 kg, safe **89 kg** (plastic yields) |
| PETG Matte | 143 kg, safe **48 kg** (layers part) | 210 kg, safe **70 kg** (layers part) |
| PLA Basic | 170 kg, safe **57 kg** (layers part) | 218 kg, safe **73 kg** (plastic yields) |
| PLA Translucent | 138 kg, safe **46 kg** (layers part) | 208 kg, safe **69 kg** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- Checked in CAD, for all four sizes and at both ends of all ranges: volumes worked out by hand, and nut and bolt touching nowhere. For `16x4` and `10x3` also: the nut screws off the tip, stays clear
  when pushed by 95 % of its play, and grips when pulled without turning. The default bolt also in a hole in a block.
- Not checked: how it feels, wear, how hard a hand can press with it, and whether it loosens by itself.
- One gap for all sizes: long threads and large diameters may need more. A long nut adds up any error in the pitch.
- The knob gives a hand a lot of force. A long lever or a spanner can twist the bolt off, and twisting isn't simulated.

## Results
None yet.

## Sources
- **Shape and gap:** the bolt of a small vice the user printed, "桌面小台钳" by CCV on MakerWorld (Standard Digital File License, so measured only, nothing copied). Measured in its file: 15.6 across, pitch 3.8, ridges
  about 1.5 high with flanks at about 50 degrees to the axis, upright on its knob. Its nut has about 0.35 on the radius and 0.2 square to each flank. Ours at `gap` 0.5 has 0.25 on both.
- **Gap built into the thread, then a chamfer deeper than the thread:** [CADclass, 3D printed bolts](https://www.youtube.com/watch?v=WIeVtkEeLQM). It moves the faces by 0.4 in Fusion, more than here: the test print goes up to 0.35 a side.
- Thread construction from `screw-lid`. Sizes of heads, nuts and presets are our own estimates.
