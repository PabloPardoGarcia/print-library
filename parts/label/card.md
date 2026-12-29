---
summary: Text set by the project that inserts it, raised, sunk or filled level in a surface, or on a plate as long as the text
kind: feature (Add only, or Cut only) or standalone (Label), one file each
status: untested
---
# Label

Sunk in the front, raised and filled level on top, and as a plate:

![The four versions](assets/assembled.png)

The test print, raised on the left and sunk on the right:

![preview](assets/preview.png)

**Use it** to put a name, size or direction on a part, or to make a loose name plate.
**Don't use it** for text under 4 mm high (5 mm when sunk), for fonts with thin strokes, or for raised text on a side wall: the letters would hang in the air.

| File | What it is | Bodies |
|---|---|---|
| `part.sc` | Raised text | `Add`: join it |
| `part-sunk.sc` | Sunk text | `Cut`: cut it |
| `part-flush.sc` | Sunk text with a filling in another colour that fits it exactly | `Cut`, then `Inlay`, `Inlay (2)` and so on, one per loose piece: keep them apart |
| `part-plate.sc` | Plate with raised text, as long as the text needs | `Label` |

## Setting the text
**The words are a parameter, `words`.** Give them when inserting the part. This makes a 60 x 20 plate with raised text (run and measured on 2026-12-29):

```json
{"commands": [
  {"command": "solid.box", "params": {"length": 60, "width": 20, "height": 3, "corner": [0, 0, 0], "body_name": "Plate"}},
  {"command": "component.insert_design", "params": {"path": "/path/to/print-library/parts/label/part.sc", "name": "Name", "translate": [30, 10, 3], "parameters": {"words": "Fuse box 3", "cap_h": "6 mm"}}},
  {"command": "solid.combine", "params": {"target": "Plate", "tools": ["Add"], "operation": "join"}}
]}
```

To change the words later, in the saved project. The joined plate follows:

```json
{"command": "component.set_link_parameters", "params": {"component": "Name", "parameters": {"words": "Spare fuses"}, "merge": true}}
```

- Type the words as they are, without extra quotes. Spaces, accents and signs such as `:` and `%` work.
- **It can't use the project's own parameters**, as with every linked part: `"words": "title"` prints the word "title".
- For text that must follow a size in the project, don't insert this part. Draw it there with `sketch.text`: `"text_expression": "'W' + number(width, 0)"` gives W40, and W58 after `width` changes to 58.
- The font is Arial Bold, which must be installed (it comes with macOS). To change it, edit `FONT` in `part.py` and work out its `INK` numbers again.

## Placing it
Origin: in the surface, in the middle of the text, halfway up a capital letter. **+Z** points out of the surface and the text reads along **+X**.
On a wall that faces -Y: `"matrix": [1,0,0,x, 0,0,-1,y, 0,1,0,z]`.

- **Raised:** the letters stand on a slab, `base` thick, that disappears in the surface. Without it, each letter would be a loose body, and their number would change with the words.
  The surface must be at least `base` thick and larger than the text.
- **Sunk:** the same slab lies above the surface, in the air. Insert it before anything else stands there, since it cuts 1 mm outwards.
- **Does it fit?** Nothing warns when the text is wider than the surface. The text is about 0.7 x `cap_h` wide per character. To be sure, run `inspect.measure` after inserting and before joining: the size of
  `Add` or `Cut` in X is the exact width of the text. "Fuse box 3" at 6 mm is 42.8 mm.
- **Plate:** its length follows the words, with `margin` at both ends. Its height is `cap_h` + 2 x `margin`, whatever the letters, so a set of labels is equally high.
  Keep `margin` at 0.35 x `cap_h` or more if the text has a g, j, p, q or y. One line only.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `words` | Label | | The text |
| `cap_h` | 6 | 3 to 40 | Height of a capital letter. Under 5, see "Smallest text" |
| `relief` | 0.6 | 0.2 to 1.2 | How far it stands out, or how deep it is. Whole layers |
| `base` | 0.4 | 0.2 to 1 | Hidden slab (raised only) |
| `margin` | 3 | 2 to 10 | Plate around the text (plate only) |
| `plate_t` | 1.6 | 0.8 to 4 | Plate under the text, whole layers (plate only) |
| `corner_r` | 1.5 | 0.5 to 3 | Rounded corners (plate only) |

Worked out: `stroke` (level stroke of a capital H, 0.169 x `cap_h`) and, for the plate, `swap_layer`.

## Smallest text
Found by slicing the test plate with Bambu Studio's own "0.20mm Standard @BBL P3C" settings for the 0.4 nozzle. **Not printed.**

| Capital height | Raised | Sunk |
|---|---|---|
| 3 | **Loses strokes:** the bar of the e is missing, so it reads "3 aog5" | **Letters run together:** the wall between a, e and g is missing |
| 4 | Complete | Doubtful: letters just apart, and the middles of a and e are single dots of plastic that can come loose |
| 5 | Complete | Complete, with thin walls between the letters |
| 6 | Complete | Complete |

- So use 4 mm or more for raised text and 5 mm or more for sunk text. The default of 6 suits both.
- Raised text of 3 mm does come out complete in the slicer with *Wall generator* set to **Arachne**. *Classic* is the default and drops strokes thinner than one line. Arachne doesn't rescue sunk text.
- Always look at the text in the slicer's preview before printing.
- `fit-gauge` and `joint-gauge` have sunk Arial Bold, 0.6 deep, 2.6 to 3.4 mm high. They were printed on this printer, but nobody said how well their labels read. Those labels are
  mostly figures, which have larger gaps than small letters.

## Two colours
**Without a multi-colour unit: change the filament once, at one height.** Everything above that height gets the second colour, everywhere on the bed.

1. Use raised text on a flat top. The surface under it must be at a whole number of layers.
2. First layer in the second colour = height of the surface above the bed / layer height + 1. For the plate that is `swap_layer`: 1.6 / 0.2 + 1 = **layer 9**.
3. In Bambu Studio, slice, drag the layer slider in the preview to that layer, right-click its + and choose *Add Pause*. The pause comes before that layer. Slice again and check the preview.
   Don't choose *Change Filament* without trying it first: users without a unit reported in 2023 that the printer ignored it. Newer versions may differ.
4. When the printer stops, change the filament, push some through until the colour is clean, and resume.

**Sunk text can do it the other way round:** the last layers of the surface get the second colour, and the letters show the first one underneath. Change at (height of the surface - `relief`) / layer height + 1.

**With a multi-colour unit:** use `part-flush.sc`. Cut `Cut` from the part, leave the `Inlay` bodies in place, and give them their own filament in the slicer. The surface is level.
Every layer that has both colours costs two filament changes, so keep `relief` low. It can't be done with one change by hand, because both colours are in the same layers.

Different materials may not stick to each other: stay with PETG on PETG.

## Print
Text facing up, or sunk in a side wall. 0.2 mm layers, no supports.

**Test print** (`test.3mf`, optional, about 8 minutes): capitals of 3, 4, 5 and 6 mm. To try two colours as well, change filament at layer 9.
Report the smallest raised and the smallest sunk row that you can read easily at arm's length, and whether any letter came loose.

## Known limits
- Nothing is printed yet. Whether 0.6 mm covers the colour below it is an estimate.
- Slicing shows what the printer will try, not how it looks: PETG strings between small letters.
- Sunk text facing the bed was not tried.
- SolidCraft doesn't move pairs such as AV closer together, so they stand a little wider than in a text program.
- Raised and sunk text may have several lines, with a real line break in `words`. Tried once with two lines: one body, but its volume was not checked.
- Checked in CAD against sizes calculated from the font file: five texts in the raised, sunk and plate versions, and both ends of all ranges; the reading direction and position of an L; sunk text in an upright wall; that the filling
  fits exactly, by adding it back to get the whole block; two labels in one design; words changed after inserting.

## Results
None yet: print `test.3mf`.

## Sources
- Arial Bold, the font file that comes with macOS: outlines, widths and stroke thickness.
- Bambu Studio's P3C profile: line width 0.42, layers and first layer 0.2.
- Other guides ask for more: [John Kray's rules](https://john-kray.squarespace.com/design-rules) want strokes of 0.9 mm raised and 0.5 mm sunk, which is 5.3 and 3 mm capitals in this font.
- Pause or change filament: [Bambu Lab forum](https://forum.bambulab.com/t/filament-change-colour-without-ams/5460), posts from 2023 and 2024.
- Own design.
