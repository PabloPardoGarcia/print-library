# Designing and testing a part

For agents adding or changing a part. Using a part in a project is covered in `AGENTS.md`. If there is a `QUEUE.md`, it says what to work on.

## 1. Before modelling
- Check `CATALOG.md`. Extending a part, or making a new one from existing parts (`USES`), beats starting over.
- Write `card.md` first: what it is for, when not to use it, how it is placed, its parameters and ranges.
- Take hardware from `hardware/fasteners.yaml` and gaps from `printing/fits.yaml`. For a bought item that isn't there (a connector, a board), get
  the maker's drawing or ask the user to measure it. Record the source. Never fill in a size from memory.
- Keep **locating** and **holding** apart: a lip or peg positions the part, a screw, latch or magnet keeps it there.
- Decide how it lies on the bed before its shape. Layers split apart easily, so arms and pins that bend should lie flat.
- **Write down the numbers the result must have** before building: volume, outside size, gaps. Work them out
  from the dimensions. A number read off the model proves nothing.

## 2. Shape rules
| Rule | Value | From |
|---|---|---|
| Overhang without supports | up to 45° from vertical | Usual limit. Prusa gives 45 to 60° |
| Gap between parts that move, printed in one piece | 0.3 or more **on each side** | Prusa; and proven here for the hinge |
| Gap between pieces printed separately | `joint_gap` in `printing/fits.yaml`, which is the **total** play: half on each side. Say which of the two you mean wherever you name a gap | Measured with `joint-gauge` on 2026-12-29, in PETG Basic |
| Walls in the slicer | 3 for parts that fit together: the fits were measured with 3. 4 around inserts. Under a real load, the `solid` recipe: 4 walls alone leave thick places hollow. See [`PRINTING.md`](PRINTING.md) | Measured; suggested |
| Bottom edges that must fit something | 0.4 chamfer, because the first layers spread | Estimate |
| Where a screw, nut or peg goes in | 45 degree chamfer, parameter `lead`: 0.4 at a head recess or nut pocket, 0.2 where a flat head rests on that edge. None on a countersunk hole, nor on the ledge under a sunk head. It guides the piece in, and keeps the opening clear where the first layers spread | Estimate |
| Outside edges a hand touches | Rounded or chamfered, with its own parameter. Not on mating faces | |
| Strain in a straight snap arm | 1.5 x thickness x deflection / length² | Beam formula. Compare with a sourced limit for the material |

- A pocket that opens on the bed needs a bridged roof: `screw-hole` shows the two-step way.
- Bodies and origin follow `AGENTS.md`: `Add` and `Cut`, origin on the mounting face, +Z out.

## 3. Building in SolidCraft
A part's folder has `part.py`, `card.md` and the generated models. Pictures go in its `assets/`: link them as `![What it shows](assets/preview.png)`.

Copy the `part.py` closest to yours: `wood-insert-hole` (one cut, with ranges), `heatset-boss` (Add + Cut with presets),
`print-in-place-hinge` (moves), `screw-box` (made from other parts).

- Every size is a named parameter, with its purpose and range in the comment. SolidCraft doesn't enforce ranges.
- Positions must be expressions too: a plain number never follows a parameter.
- Choose the origin so that no sketch dimension reaches 0 within its range: the shape can flip over.
- A cut that misses still reports success. Only the volume shows it.
- On the XZ plane, sketch y is world -Z.
- Put brackets round a worked-out value before subtracting it: `a - (b - c)`, not `a - b - c`.
- Lofts leave their sketches visible in pictures. Hide them with `browser.visibility` `{"folder": "sketches", "visible": false}` as the last command.
- The lip of a hinged lid swings forwards as it turns, so a straight front lip hits the wall. Lean it back: see `lean` in `parts/hinged-box/part.py`.
- A sketch point written as an expression without a parameter (`"40 mm + 0 mm"`) isn't constrained: include one, as in `"0*width"`.
- Text can be a parameter: see `label`. For text on an upright wall, the overhang check can't measure real letters: `button` draws its digits from straight strokes.
- A parameter without a unit needs `"unit": ""` in `parameters.add`. `floor` can't be a parameter's name.
- `solid.extrude` with `taper` gives sloped sides, also round corners, with less work than a loft: see `grid-bin`.
- SolidCraft can't measure the overhang of helical faces, of parts of a sphere or torus, or of some steep cones. The build then measures the triangles of `test.3mf` instead, all overhanging area together against `OVERHANG`: see `screw-lid`.
- Join everything before cutting, and unpin linked parts whose position follows a parameter (see `AGENTS.md`).

`part.py` provides:

| Name | What it is |
|---|---|
| `commands(hw, fits)` | The commands that make `part.sc` |
| `checks(hw, fits)` | Yields (what, commands, expected). Expected is `{body: volume}` or `{body: (volume, (x, y, z) size)}` |
| `printable(hw, fits)` | Commands and expected volumes for the test print, as it lies on the bed |
| `RANGES` | `{parameter: (lowest, highest)}`. Lengths in mm; names ending in `angle` in degrees. A third value gives another unit: `(1, 6, "")` for a whole number. Only `part.sc` is swept: cover other variants in `checks` |
| `OVERHANG` | `(largest area in mm² of one face, why it prints)`. Without it no overhang past 45° is allowed |
| `MIN_WALL` | Thinnest wall allowed in the test print |
| `MIN_GAP` | Smallest gap allowed between the bodies of the test print |
| `WARNINGS` | `{feature: why its SolidCraft warning is harmless}`. Any other warning fails the build |
| `cutaway(hw, fits)` | Returns the Y to cut the test print at, for a second picture (`cutaway.png`) that shows the inside. Link it in the card |
| `assembled(hw, fits)` | Returns commands that show the part in use, for a picture with each body in its own colour (`assembled.png`). For anything made of more than one piece, or used with a screw, nut, cable or plug. Number bodies of the same kind (`Screw 1`, `Screw 2`) to give them one colour. Screws, inserts and boards have models in `hardware/`: see `HARDWARE.md`. Link it in the card |
| `SECTION` | Cuts that picture open: `"x=0"`, or `"y=0,flip"` to keep the far side. A text, or a function of `hw` and `fits` |
| `VIEW = "below"` | Preview from underneath, for features that face the bed |
| `loads(hw, fits)` | The loads to simulate, for a part that carries any: see section 5 |
| `USES`, `variants`, `DEFAULT` | Parts it is made from; several files per part. See `screw-box` |

## 4. Testing in software
`python3 tools/build.py <part>` stops at the first failure. It checks:

1. The timeline has no failing features or unexplained warnings, and every sketch is fully constrained.
2. Bodies are closed, and volumes (and sizes, where given) match your calculation.
3. Every parameter in `RANGES` rebuilds at both ends, one at a time.
4. The test print has no undeclared overhang, thin wall or small gap, rests on the bed and fits it.
5. Nothing overlaps at any `inspect.interference` step in your checks.

It can't know the following, so do it yourself:

- **Volume at the ends of the ranges.** "Rebuilds" doesn't mean "right". Yield one check with everything at its low end and one at its high end.
- **What must stay the same.** Change one size and calculate that the screw spacing, hole or mating face didn't move.
- **Positions.** The volume is the same when a hole sits in the wrong place. Put pins with 0.01 play at the calculated coordinates and run
  `inspect.interference`: `gauge()` in `board-standoffs` does this.
- **Movement.** Step through the whole travel with `inspect.interference`, at the default and largest size. Go just past
  the stop once too: it must collide there. `inspect.interference` can only show that nothing touches, so to show that something
  does, `solid.combine` the two bodies with `intersect` and check the volume you calculated. `keyhole-mount` does this.
  If the overlap is in several places, it comes out as several bodies, `A` and `A (1)`.
- **Going together.** Can each part, screw, plug and screwdriver get in, in order? `inspect.sweep_clearance` checks a path, `inspect.socket_reach` a tool.
- **In use.** Insert the part twice in a block, join, cut, and measure. Turn it on its side once.
- **That the checks work.** In a copy of the library outside this folder, break the part on purpose (a smaller gap, a moved hole) and see the build fail.
- **Look at every picture.** Together they must show what the part is for and how it works. If the preview alone doesn't, add `assembled` (the part in use)
  or `cutaway` (what is hidden inside). A picture is never proof of a size.

`MIN_WALL` measures straight through the plastic, so it also reports the tiny steps of a bridged roof, small shoulders and edges that taper to nothing. It looks at a sample
of points, so it can miss a thin rim: passing is not proof. Leave it out there and calculate the wall.

## 5. Simulating strength
For a part that carries a load, describe each load in `loads()` and run `python3 tools/strength.py <part>`. It needs FreeCAD.app (for Gmsh and CalculiX, no window) and uv.
It writes the Strength section of the card with a picture per load. `--self-test` compares the solver with textbook answers: run it after changing the tool.

`loads()` returns a list of dictionaries:

| Key | What it is |
|---|---|
| `name`, `note` | Title, and one or two sentences: what pulls, and what is held |
| `commands`, `remove` | Commands that make the solid, as in `checks`, and the bodies to leave out. One closed body must remain |
| `force` | Direction, as a vector of length 1 |
| `push`, `held` | Functions of `(x, y, z, a, b, c)`, arrays with points on the surface and the outward direction there. True where the load acts, and where the part is fixed |
| `square` | True if the load presses square to a slanted surface, as in a dovetail |
| `up` | `{print direction: vector that points up on the bed}`. Every sensible direction, the usual one first |
| `upper` | True if something that isn't simulated may give first, such as an insert tearing loose. The card then says "at most" and gives no safe limit |
| `cut`, `look`, `top`, `pull`, `mesh` | Picture and mesh, all optional: `("x", 0.0, "below")` cuts it open; camera direction; which way is up; `False` if the load pushes; a factor on the mesh size for big parts |

- **Hold the part where the real object would,** not right beside the weak spot: nothing within 0.8 mm of a held face is judged.
- Look at the picture. The red spot must be somewhere that makes sense, and the arrow must point the right way.
- `meshes differ` over 15 %: don't trust the number.
- Use it to compare: two shapes, two print directions, two filaments. A small red spot in a blue part is a corner to round or thicken.
- Not included: contact between pieces, screws and pins, knocks, heat, wear, loads that stay on for weeks, or walls with sparse infill inside.

## 6. When a real print is needed
| Question | Real print? |
|---|---|
| Size, position, overlap, travel | No, software settles it |
| New arrangement of `proven` parts and fits | No. The first project is enough |
| How tight a fit is, or whether printed-together parts come free | **Yes** |
| Anything that bends, clicks, grips or turns | **Yes**, repeated: 20 cycles, say |
| A bridge or overhang longer than any printed before | **Yes** |
| Strength | **Yes**, with the real load. A simulation is only a guide: always call it one |
| Heat-set inserts | Not as a separate test: they are used up. The first project is the test |

A good test print:
- answers one question, and prints as fast as possible: only the joint, not the whole object;
- has 3 to 5 values side by side with a number on each, if the question is "how much";
- uses the final material, orientation and layer height;
- uses nothing up, and says in the card what to try and what counts as good.

**The user prints, not you.** Tell them which print you need, add it to "Prints for the user" in `QUEUE.md` if there is one, and carry on with work that doesn't depend on it.
Until they answer, the part stays `untested`. Never write a result nobody reported.

When they answer, add a row to the card, and update `printing/fits.yaml` and the status:

| Date | Material, layer, orientation | Tried | Result |
|---|---|---|---|
| 2027-01-15 (example) | PETG, 0.2, flat | gaps 0.1 / 0.2 / 0.3 | 0.1 stuck, 0.2 slides, 0.3 rattles: chose 0.2 |

A failure is worth a row too: it stops the next agent trying it again.

## 7. The card
Front matter: `summary`, `kind`, `status`. Then: preview, **Use it** / **Don't use it**, Placing it, Parameters (default, range, what it is), Print,
Known limits (what was not checked), Results, Sources (drawings, or a design whose idea you used).

## 8. Finished when
- [ ] The full `python3 tools/build.py` passes, not only your part: others may be made from it.
- [ ] You looked at every picture, each is in the card with a caption, and you saw a check fail on a deliberately broken copy.
- [ ] The card has every section above, and says what is untested.
- [ ] If it carries a load: `loads()` is there, `tools/strength.py` has run, and you looked at its pictures.
- [ ] `python3 tools/slice.py` slices the test print with the recipe the card names, without warnings.
- [ ] The user knows which print you need. `QUEUE.md`, if there is one, is updated.
- [ ] Your report lists what was checked, what wasn't, and any estimated number.
