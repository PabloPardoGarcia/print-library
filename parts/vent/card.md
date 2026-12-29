---
summary: Grille of slots for a wall or a floor, any size, printed without supports, with its open area worked out
kind: feature (Cut only)
status: untested
---
# Vent

The test print, seen from inside the box: `floor` lying flat and `wall` standing, both with `slot_l` 20, so in two rows:

![preview](assets/preview.png)

**Use it** to let air through a wall or floor that is flat where the grille goes.
**Don't use it** to keep out water, dust or fingers, or on a sloping or curved wall: the slots go straight in from a flat face.

## Presets
- `wall`: for a grille that prints **upright**. Each slot ends in a 45° point at the top, so there is no overhang or bridge.
- `floor`: for a grille that prints **flat on the bed**, with square ends. In a lid that prints flat too.

**Why points and not bridges:** a bridge as long as a slot is wide would probably print, but it sags a little, and with many slots that is many chances to go wrong.
A point costs very little: 1.6% of the open area at the default size. `wall` also prints fine flat; `floor` in a wall would need bridges.

## Placing it
Origin in the middle of the grille, on the **outside** face, **+Z pointing out**. X is the width, +Y the height. There is no `Add`: only cut `Cut`.
In a wall **+Y must point up**, or the points are at the wrong end. With Z the height of the grille's middle:

| The wall's outside is towards | `matrix` |
|---|---|
| -Y, outside face at Y = 0 | `[1,0,0,x, 0,0,-1,0, 0,1,0,z]` |
| +Y, outside face at Y = W | `[-1,0,0,x, 0,0,1,W, 0,1,0,z]` |
| +X, outside face at X = L | `[0,0,1,L, 1,0,0,y, 0,1,0,z]` |
| -X, outside face at X = 0 | `[0,0,-1,0, -1,0,0,y, 0,1,0,z]` |
| Floor, underside at Z = 0 | `[1,0,0,x, 0,-1,0,y, 0,0,-1,0]` |

- Leave some solid plastic around the grille: `width` and `height` are the opening, without a frame. 5 mm is a suggestion, not tested.
- `thickness` past the inside face cuts into posts or bosses behind the grille, if they are already joined to the wall.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `width` | 40 | 10 to 200 | Room for the grille, across the slots. As many slots as fit, centred: the rest is shared evenly between both sides |
| `height` | 40 | 10 to 200 | Height of the grille, along the slots. Always filled exactly |
| `slot_w` | 2.5 | 1.5 to 6 | Width of a slot |
| `bar_w` | 1.6 | 1 to 5 | Plastic between the slots, and between rows |
| `slot_l` | 40 | 15 to 60 | Longest slot allowed. A higher grille gets more rows, so that no bar is long and floppy. 40 is an estimate |
| `thickness` | 5 | 1 to 20 | How far the slots go in. At least the thickness of the wall |
| `above` | 0.5 | 0.2 to 5 | Space cleared outside the face. It joins the slots into one body |
| `pointed` | preset | 0 or 1 | 1 = points at the top, 0 = square ends |

Worked out, don't edit: `count` and `rows` (number of slots), `long`, `across` (width the slots really take up), `tip` and **`open_area`** in mm².
To make both side margins 0, choose `width` = n x `slot_w` + (n - 1) x `bar_w`.

**Bars:** the thinnest allowed, 1 mm, is more than two lines of a 0.4 mm nozzle (0.8). Every bar has the same width at any size, because what is left over goes to the sides.

## Open area
`open_area` = `count` x `rows` x `slot_w` x (`long` - `tip`/2). At the default size: 984 mm² for `wall` and 1000 mm² for `floor`, out of 1600.
A project can't see the parameters of a linked part, so ask the part itself, with the sizes you use:

```sh
echo '{"commands": [{"command": "config.activate", "params": {"row": "wall"}},
  {"command": "parameters.change", "params": {"name": "width", "expression": "60 mm"}},
  {"command": "parameters.list", "params": {}}]}' > ask.json
solidcraft-cli run ask.json --in parts/vent/part.sc --results --json-out answer.json    # nothing is saved to the part
```

It is the area of the holes, not an air flow: narrow slots slow the air down more than one hole of the same area.

## Print
`wall` upright, `floor` flat, both without supports. No test print is needed: there is nothing to fit and no bridge. `test.3mf` shows one of each, if you want to see them.
On the bed the first layers spread a little, so floor slots may be slightly narrower at the bottom.

## Known limits
- Checked in CAD: number of slots, size and `open_area` against slots counted and placed one by one, for 9 sizes in both presets, including both ends of the ranges; no overhang; no bar under `bar_w`.
- Many slots are slow: 1040 of them (200 x 200 with the narrowest slots and bars) took about a minute to build.
- Not checked: how stiff the bars are, and any air flow.

## Results
None yet.

## Sources
None: worked out from the shape rules in `guides/DESIGN.md`.
