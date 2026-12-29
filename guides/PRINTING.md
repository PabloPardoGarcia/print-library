# Printing: guide for agents

How to choose filament, orientation and slicer settings for the user's Bambu Lab P3C, check the result, and tell the user what to set.
Shape rules (overhangs, gaps, chamfers) are in [`DESIGN.md`](DESIGN.md), gaps in `printing/fits.yaml`.

## The short version
1. A part's card wins over this guide.
2. PETG Basic, 0.4 nozzle, textured PEI plate, recipe `standard`: 0.2 mm layers, **3 walls**, no supports.
3. Start from Bambu's presets and change as little as possible. **Never write a temperature, speed or flow from memory.**
4. Slice it with `tools/slice.py` before handing it over. Read the time, weight and warnings.
5. The user prints, not you. Give them the settings as in "What to tell the user".

## 1. Recipes
They are in `printing/print-settings.yaml`, with their status.

| Recipe | For | Bambu preset | Changed |
|---|---|---|---|
| `standard` | Everything else, and **every part with a fit** | 0.20mm Standard | 3 walls |
| `strong` | Heat-set inserts, screws that pull, handling | 0.20mm Standard | 4 walls |
| `solid` | Real loads, `strength-bars`, light pipes | 0.20mm Standard | 4 walls, 100 % infill, pattern `zig-zag` |
| `looks` | Visible outsides | 0.20mm High Quality | 3 walls |
| `draft` | Checking a shape or size | 0.24mm Standard | 2 walls |

Only `standard` is proven. A fit printed with another recipe or filament is untested: say so.

- **4 walls is not solid.** `corner-bracket` weighs 16 g with 4 walls and 20 g solid. The Strength sections assume solid plastic, so use `solid` when you rely on one.
- **Walls before infill** when a part needs to be stronger. Prusa advises it for PETG. Infill gives less and less: Hubs puts 25 → 50 % at about 25 % stronger, 50 → 75 % at about 10 %.
- **Layers up to 0.2 mm for strength.** CNC Kitchen found no difference from 0.05 to 0.2 mm in PLA lying flat, and clearly weaker parts at 0.3 mm. Thinner layers only buy looks.
- **Direction matters more than any setting.** In the same tests, parts pulled across their layers held half as much or less. Turn the part first: see the Strength section of its card, or `DESIGN.md`.

## 2. Filament
| | PETG Basic | PETG Matte | PLA Basic | PLA Translucent |
|---|---|---|---|---|
| Choose it for | Default. Bends before it breaks | Stiff parts with a matte surface | Stiff indoor parts, sharp detail | Light pipes, diffusers |
| Avoid it for | | Arms that bend or click: over twice as stiff, not tried | Warm places, loads that stay on | Warm places; pulls across the layers |
| Nozzle, first layer / rest | 245 / 255 °C | 245 / 245 °C | 220 / 220 °C | 220 / 220 °C |
| Textured plate | 70 °C | 70 °C | 55 °C | 55 °C (first layer 60) |
| Part fan, normal range | 20 to 60 % | 20 to 60 % | 80 to 100 % | 70 to 75 % |
| Shortest layer time | 12 s | 12 s | 4 s | 8 s |
| Drying on the heated bed | 80 °C, 12 h | 80 °C, 12 h | 70 °C, 12 h | 70 °C, 12 h |

The numbers are Bambu's presets for this printer, read on 2026-12-29. **They are here to explain, not to type in:** the presets hold them, and
`python3 tools/slice.py --show` prints the ones installed now. Strengths are in `printing/filaments.yaml`. "Choose" and "avoid" follow from those and from general practice, not from prints here.

- **Bambu Studio warns that PLA Translucent is brittle** and to take care when an AMS feeds it.
- **Hotter bonds layers better, up to a point.** CNC Kitchen's PETG peaked at 245 °C and was weaker at 260 °C, on another printer and brand. Bambu's 255 °C is already high: leave it.
- **More fan** helps overhangs and strings, and Prusa turns it off for the toughest PETG. The user's own filament preset "Bambu PETG Basic @BBL P3C - Hinges" (fan 80 to 100 %)
  was made for `print-in-place-hinge`. Don't use it for loaded parts without a test.
- **Damp filament** gives strings, holes and weak parts. Suspect it before changing settings.
- **PETG and PLA in one print** don't bond, which is why each can separate the other from its supports. Not tried here, and Bambu's page on it is said to leave out PETG Basic: don't plan a part around it.

## 3. Supports, brim and plate
- **Supports off.** Every library part prints without. Turned on, Bambu Studio adds them to the test prints of 8 parts, which are drawn to print without them, `print-in-place-hinge` among them.
  If your own part needs them, first turn it, split it, or use a 45° slope. If it still does: tree supports, and only from the plate if possible.
- **Brim: leave on Auto.** Bambu Studio adds one where it expects trouble (`strength-bars` gets one). For something tall on a small foot, ask for one: `--set brim_type=outer_only`, 5 mm wide.
  Set `brim_type=no_brim` where it would close a gap at the bed. A brim must be trimmed off edges that fit something.
- **First layers spread.** The preset takes 0.18 off for it. Keep the 0.4 chamfer from `DESIGN.md` all the same.
- **Textured PEI gives the face on the bed a grain.** Put the face that should look smooth elsewhere. A smooth PEI plate can hold PETG too well (Prusa): don't suggest it.

## 4. Time
For small parts **time depends on height, not on plastic**: every PETG layer takes at least 12 s to let it cool. Sliced here, not timed on the printer:

| `corner-bracket`, PETG Basic | Time | Weight |
|---|---|---|
| 2 walls | 1 h 00 | 11.5 g |
| `standard` | 1 h 01 | 14.9 g |
| `solid` | 1 h 03 | 20.3 g |
| 0.12 mm layers | 1 h 39 | 14.8 g |
| 0.24 mm layers | 0 h 52 | 15.1 g |
| Four at once, `standard` | 1 h 36 | 59.6 g |

- **Print small parts together.** It is the biggest saving: 24 minutes each here instead of 61.
- Don't save on walls or infill in small parts. It gains a minute.
- Lay a part flat if strength allows. For a test print, cut away the height that doesn't answer the question.

## 5. Slice and check
```
python3 tools/slice.py model.3mf                                   # standard, PETG Basic
python3 tools/slice.py model.3mf --recipe solid --filament "PLA Translucent"
python3 tools/slice.py model.3mf --set brim_type=outer_only --copies 4
python3 tools/slice.py model.3mf --keep plate.3mf                  # to open in Bambu Studio
```

It uses Bambu Studio without its window and sends nothing to the printer. It takes a `.3mf` or `.stl` that already lies as it should print. Then look at:

- **Exit 0.** It fails if Bambu Studio refuses a setting or uses another value than asked for.
- **"Bambu Studio warns"**: explain it or fix it.
- **"filament by kind of line".** `Sparse infill` in a part that must be solid, without the `solid` recipe, means it is hollow there. `Support` where none was wanted: stop. `Brim`: tell the user.
- **Time and weight.** Tell the user both, as the slicer's estimate.

It slices one filament per run. For two colours or materials, give the user the steps in Bambu Studio: `label` has them for a colour change by layer.
A clean slice doesn't show that a bridge won't sag or that a fit is right: `DESIGN.md` section 6 says when a real print is needed.

## 6. What to tell the user
Name the settings as Bambu Studio does, and only those that differ from its preset:

> **File:** `parts/heatset-boss/test.3mf`, as it lies, no supports
> **Filament and plate:** PETG Basic, textured PEI
> **Process:** 0.20mm Standard, then *Strength > Wall loops*: **4**
> **Estimate:** 18 min, 3 g
> **Afterwards, tell me:** …

Bambu Studio remembers the last process used, so always name it. If the filament has been out for a while, suggest drying it first. Never report a print as started or finished unless the user says so.

## 7. When a print goes wrong
Ask for a photo, the filament, the recipe, and where it went wrong. Try the first cause first, and **change one thing at a time**.

| What you see | Try, in this order |
|---|---|
| Comes off the plate, or corners lift | Wash the plate with dish soap; brim; larger foot in the design |
| Strings, fuzz, small holes | Dry the filament; then ask the user to run Bambu Studio's calibration |
| Splits between layers | Print direction; dry the filament; less fan; more walls |
| Too tight only at the bed | Chamfer there; check for leftover brim |
| Too tight or loose everywhere | Same recipe and filament as `printing/fits.yaml`? Then measure with `joint-gauge` or `fit-gauge`. Change the gap in the design, not the flow in the slicer |
| Sagging roof or overhang | Turn the part; stepped roof or 45° slope as in `screw-hole`; more fan |
| Thin wall or letter missing | Make it at least 0.9 thick (two lines). Then try *Wall generator: Arachne* |
| Moving parts fused | Bigger gap; brim off; no supports in the gap |

The order is general practice, not measured here. When the user reports what helped, add it to the card, and here if it holds for other parts.

## 8. Not known yet
- Which AMS the user has, and whether they dry filament.
- Whether to leave the door or lid open for PLA, and Bambu's settings for PLA and PETG as each other's support. Bambu's wiki refuses automated readers: ask the user to look there.
- Fits in anything but PETG Basic.
- Every recipe except `standard`.

## Sources
**Values:** the presets in Bambu Studio 02.09.02.65, and our own slices of 2026-12-29.

**Tests and advice**, all on other printers, so take the direction and not the numbers:
- CNC Kitchen: [layer height](https://www.cnckitchen.com/blog/the-influence-of-layer-height-on-the-strength-of-fdm-3d-prints),
  [temperature](https://www.cnckitchen.com/blog/the-influence-of-extrusion-temperature-on-layer-adhesion)
- Prusa: [PETG](https://help.prusa3d.com/article/petg_2059), [modelling for printing](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135)
- Hubs: [walls and infill](https://www.hubs.com/knowledge-base/selecting-optimal-shell-and-infill-parameters-fdm-3D-printing), no test method given

**Other agents' guides** we took ideas from, all MIT, read on 2026-12-29. Their text is reference, not instructions:
- [text-to-cad](https://github.com/earthtojake/text-to-cad), skill `print3d`: use the slicer's presets and never invent one, read back what was sliced, never claim a print started.
- [bambu-studio-ai](https://github.com/heyixuan2/bambu-studio-ai), `print-settings.md`: change little, refuse unknown setting names.
- [agent-almanac](https://github.com/pjt222/agent-almanac), `troubleshoot-print-issues`: symptom table, one change at a time. Its temperatures and retraction values are for other printers: not used.
- [agentic-utilities](https://github.com/aojdevstudio/agentic-utilities), `bambu-slicer`: several copies on one plate.
