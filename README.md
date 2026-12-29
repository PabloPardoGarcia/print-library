# Print library

Adjustable 3D-print parts made in [SolidCraft](https://solidcraft.io), an open-source CAD program: hinges, snap fits, screw bosses, boxes, gears and more. They are written so that an AI agent can pick a part, set its sizes and build it
into a new design, instead of inventing a hinge or guessing a gap every time. People can use them just as well.

<table>
<tr>
<td width="33%"><a href="parts/hinged-box/card.md"><img src="parts/hinged-box/assets/assembled.png" alt="Box with a hinged lid"></a><br>Box with a hinged lid</td>
<td width="33%"><a href="parts/gear/card.md"><img src="parts/gear/assets/assembled.png" alt="Gears, ring and rack"></a><br>Gears, ring and rack</td>
<td width="33%"><a href="parts/worm-gear/card.md"><img src="parts/worm-gear/assets/assembled.png" alt="Worm and wheel"></a><br>Worm and wheel</td>
</tr>
<tr>
<td width="33%"><a href="parts/grid-bin/card.md"><img src="parts/grid-bin/assets/assembled.png" alt="Gridfinity bins, cut open"></a><br>Gridfinity bins, cut open</td>
<td width="33%"><a href="parts/snap-peg/card.md"><img src="parts/snap-peg/assets/assembled.png" alt="Snap-in pegs, cut open"></a><br>Snap-in pegs, cut open</td>
<td width="33%"><a href="parts/printed-bolt/card.md"><img src="parts/printed-bolt/assets/assembled.png" alt="Printed bolts, cut open"></a><br>Printed bolts, cut open</td>
</tr>
<tr>
<td width="33%"><a href="parts/pipe-clamp/card.md"><img src="parts/pipe-clamp/assets/assembled.png" alt="Pipe clamp, cut open"></a><br>Pipe clamp, cut open</td>
<td width="33%"><a href="parts/twist-lock/card.md"><img src="parts/twist-lock/assets/assembled.png" alt="Twist lock, cut open"></a><br>Twist lock, cut open</td>
<td width="33%"><a href="parts/pin-hinge/card.md"><img src="parts/pin-hinge/assets/assembled.png" alt="Hinge with a pin"></a><br>Hinge with a pin</td>
</tr>
</table>

All parts are in the [catalog](CATALOG.md). Every part has a card with pictures, its sizes and limits, how to print it, and where its numbers come from.

## How far to trust it
**Most parts have not been printed yet.** Each part in the catalog has a status:

| Status | Meaning |
|---|---|
| `proven` | Printed and tried. So far only two test plates and the hole for a wood insert |
| `published` | From manufacturers' figures, not tried on this printer |
| `untested` | Calculated or estimated only. This is most of the library |

Software checks every part: that it is a closed solid, that its sizes can change, and that it needs no supports or says where it does.
That can't show that a print fits or holds, so print the part's `test.3mf` first.

Strength figures in the cards are **simulations, not tests on real prints**. Don't rely on these parts where a failure could hurt someone.

The gaps that are measured come from one printer, a Bambu Lab P3C, in PETG Basic; the others are estimates. On another printer or filament, print the [joint gauge](parts/joint-gauge/card.md) and the
[fit gauge](parts/fit-gauge/card.md), and put your own values in [`printing/fits.yaml`](printing/fits.yaml).

## Use a part
- **In SolidCraft:** insert the part's `part.sc` in your design, pick a preset or set its sizes, then join its `Add` bodies and cut its `Cut` bodies. [`AGENTS.md`](AGENTS.md) has an example.
- **In another CAD program:** import `part.step`. It has the default size only.
- **Just to try one:** open its `test.3mf` in your slicer.

## Use it with an AI agent
Clone the repository, then tell your agent about it, for example in your project's `AGENTS.md` or `CLAUDE.md`:

```
For anything that will be 3D printed, use the parts and gaps in /path/to/print-library.
Read AGENTS.md there first.
```

[`AGENTS.md`](AGENTS.md) leads the agent to everything else. The library describes its owner's printer, screws and filaments, so change these to match yours:
the `.yaml` files in `printing/`, and `hardware/fasteners.yaml`.

## What's inside

| Where | What |
|---|---|
| [`CATALOG.md`](CATALOG.md), `parts/` | The parts |
| [`hardware/`](hardware/README.md) | Models of bought things to design around, such as a Raspberry Pi 5, sensors and screws |
| [`printing/`](printing) | What depends on your printer: gaps and hole sizes, each with its status, filaments and their strengths, slicer recipes, [the settings that matter and when to use them](printing/settings.yaml), [profiles to import in Bambu Studio](printing/bambu-studio), and an [example print plan](printing/example/dome.plan.yaml) |
| [`guides/`](guides) | Choosing [snap fits](guides/SNAP-FITS.md) and [gears](guides/GEARS.md), [printing](guides/PRINTING.md), [designing a part](guides/DESIGN.md), [hardware models](guides/HARDWARE.md) |
| `tools/` | Scripts that build, check, simulate and slice the parts |

## Change or add a part
A part is made by its `part.py`; the models and pictures are generated from it. Follow [`guides/DESIGN.md`](guides/DESIGN.md), then build:

```
python3 tools/build.py gear
```

The tools were made on a Mac and haven't been tried on other systems. They need:
- [uv](https://docs.astral.sh/uv/) and [SolidCraft](https://solidcraft.io) (made with version 0.72.1), to build
- FreeCAD, only for `tools/strength.py`
- Bambu Studio, only for `tools/slice.py`

## Licence
[MIT](LICENSE): use, change and sell the parts, and keep the copyright notice. [`THIRD-PARTY.md`](THIRD-PARTY.md) names the work of others that some parts build on.
