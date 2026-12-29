# Hardware models: guide for agents

CAD models of bought things, to design around and to check fit against. Units are mm. The list is in [`hardware/README.md`](../hardware/README.md).

| Where | What |
|---|---|
| `hardware/fasteners.yaml` | Screws, inserts, nuts, washers and magnets the parts are made for |
| `hardware/fasteners/` | Their models, one preset per size, made from `hardware/fasteners.yaml` |
| `hardware/<component>/spec.yaml` | A component's numbers, each with its source. **Design from these** |
| `hardware/<component>/card.md` | The same as a readable page with pictures, tips, and what isn't certain. Read it first |
| `hardware/<component>/model.sc`, `.step` | The thing itself, in simple blocks: right in size and place, not in looks |
| `hardware/<component>/keepout.sc`, `.step` | Space to leave free: plugs and their cables, a lens's view, air, small parts |
| `hardware/connectors.yaml` | Sizes of plugs, shared by all components and by `parts/port-cutouts` |

## Using a model
1. Read the card: tips and "Not certain". Tell the user which uncertain sizes matter for the design, and ask them to measure those.
2. Insert `model.sc` where the component goes. Every component has its origin at a corner or in its middle, as its card says; `keepout.sc` and `model.sc` share it.
3. Run `inspect.interference`: nothing may overlap your part.
4. Do the same with `keepout.sc`. An overlap there needs a reason: a wall with an opening for the plug is fine, a rib in front of the socket isn't.
   Keep-out spaces may overlap each other and their own model: only your own bodies count.
5. **Never join a model into a printed part, and don't export it for printing.** Hide or delete it first.

Put the full path of this library in place of `/path/to/print-library`:

```json
{"command": "component.insert_design", "params": {"path": "/path/to/print-library/hardware/pi-5/model.sc", "name": "Pi", "translate": [-32.5, -28, 6]}},
{"command": "component.insert_design", "params": {"path": "/path/to/print-library/hardware/fasteners/screw.sc", "configuration": "M2.5x6", "name": "Screw 1", "translate": [-29, -24.5, 7.4]}},
{"command": "inspect.interference", "params": {}}
```

These are the Pi 5 and one screw on `board-standoffs` with its preset `Pi 5` and height 6: its origin is the middle of the four holes.
Models follow the rules for parts in `AGENTS.md`, "Using a part": the first one inserted is pinned, and second copies get numbered body names.
In another CAD tool, import the `.step` files, or use the numbers.

## Adding a component
1. **Look for the maker's own sources first:** mechanical drawing, STEP file, board file. Open them; don't use sizes you remember. For something without any, ask the user to measure it.
2. Copy the `spec.yaml` of a similar component. Its keys:

| Key | What it is |
|---|---|
| `name`, `summary` | For the card and the list |
| `frame` | Where the origin is and where the axes point, in words. For a board: a corner, on its underside, parts up |
| `tips`, `unsure` | What a designer must know, and what to measure |
| `sources` | Short names with links and dates. Every size names one in its `source`. Use `estimate` for what you worked out or assumed |
| `board`, `holes` | The board, and holes to cut in it, with the screw that fits |
| `bodies` | The parts: `name`, `shape`, `color`, `source`, and `cut` for what is taken away |
| `ports` | Sockets: `connector` from `connectors.yaml`, `at` the middle of the mouth, `out` the way it faces. The plug's space follows |
| `keep_out` | Other space to leave free, each with a `why` |
| `maker_model` | Link to the maker's STEP file, with `axes` and `offset` that turn it into our frame. `skip` leaves out what lies wholly in a box |

   A shape is a block `{x: [a, b], y: [a, b], z: [a, b], r: 2}`, a cylinder `{d: 5, at: [x, y], z: [a, b]}`, or a hexagon `{flats: 14, at: [x, y], z: [a, b]}`. A list of shapes is joined into one body.
   Draw what a case could touch. Cover the rest with one low keep-out block, free around the holes. When sources disagree, use the larger size and say so in `unsure`.
3. `python3 tools/hardware.py <name>` draws it and checks that its bodies are closed, as large as the numbers say, and don't overlap.
4. `python3 tools/hardware.py --compare <name>` checks it against the maker's file: every point of theirs must lie inside our model or its keep-out space, and no body
   of ours may be more than 0.4 larger (`larger` in the spec allows more, for a reason given in `unsure`). The first run on a big file takes minutes; its points are then kept in `~/.cache/print-library`.
5. Look at both pictures. After the user has measured something, change its size and `source`, and take it off `unsure`.

`model.sc`, `keepout.sc`, `card.md` and `assets/` are generated. A model edited by hand is not overwritten without `--force`.

A new screw, insert or nut only needs its line in `hardware/fasteners.yaml` (see `AGENTS.md`), then `python3 tools/hardware.py fasteners`.
A new connector goes in `connectors.yaml`. With an `opening`, it also becomes a preset of `port-cutouts`: run `python3 tools/build.py port-cutouts` too.
