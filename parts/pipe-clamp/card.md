---
summary: Two-piece clamp for a round rod, tube or pole of 8 to 60 mm, closed with two M3 screws and nuts, with a flat face to join other parts to
kind: standalone part (two printed pieces)
status: untested
---
# Pipe clamp

On a pole, cut through the screws. The flat mounting face is at the bottom, and the halves don't meet: that gap is what makes it grip.

![assembled](assets/assembled.png)

The test print, with a rod to clamp:

![preview](assets/preview.png)

**Use it** to fix something light to a broomstick, tent pole, table leg, tripod leg or rail, or to put a pole on a tripod.
**Don't use it** where slipping or breaking could hurt someone, on a thin-walled tube that dents, or on anything that must not be squeezed, such as a battery.

**You need** two M3x12 screws, two M3 nuts and two M3 washers, all in `hardware/fasteners.yaml`.

## Measure the pole
Set `pole_d` to what you measure, with a caliper, in a few places and directions. `pole_tol` is how much it may be off, each way.
The bore is wider than the thickest pole, so it goes on without force. The gap is worked out so that the thinnest pole is still squeezed:

| Worked out | Default | From |
|---|---|---|
| `bore_d` | 25.8 | `pole_d` + `pole_tol` + `bore_extra` |
| `gap` | 2.1 | 2 x `pole_tol` + `bore_extra` + `squeeze`: between the halves, as drawn |
| `left_thin` | 1.0 | Gap still open when the halves touch the **thinnest** pole (24.7). Always equal to `squeeze` |
| `left_thick` | 1.6 | The same with the **thickest** pole (25.3) |
| `screw_min`, `screw_max` | 11, 13 | Screw lengths that fill the nut and don't reach the end of the hole. A washer adds 0.5 to both |

- **Check the screw again after changing `pole_tol`, `squeeze` or `ear_t`.** With washers and 4 mm ears, M3x12 fills the nut only while 2 x `pole_tol` + `squeeze` is 2.1 or less.
- **`left_thin` is all there is for tightening.** At the safe load the ears of the default clamp bend about 0.8 mm (simulated), so 1.0 leaves a little for print errors.
- If the halves meet before it grips, the pole is thinner than you said: set `pole_d` again, or wrap the pole in tape.
- **Don't make `pole_tol` large to be safe.** It widens the gap, and then a thick pole can break the cap before the halves meet. The gap isn't a safe stop.
- A strip of rubber around the pole grips better and protects it: add twice its thickness to `pole_d`.

## Placing it
Bodies `Base` and `Cap`. **Origin in the middle of the mounting face**, +Z towards the pole, which runs along Y. The screws are at x = ±`screw_x`.
Join `Base` to your object and leave `Cap` a separate piece. The nuts slide in **from the sides** (±X), so they stay reachable: keep 10 mm free there, and room above the screws for a hex key.

To join: `insert_design` with `translate` on the object's surface, then `solid.combine` your body with `Base`. With a second clamp the bodies are `Base (2)` and `Cap (2)`.

## On a tripod
`tripod-mount` sinks flush into the mounting face. Its insert goes in from the bore, before the pole is there. It needs a longer and thicker base, `length` 40 or more and `back` 14.5 or more:

```json
{"commands": [
  {"command": "component.insert_design", "params": {"path": "/path/to/print-library/parts/pipe-clamp/part.sc", "name": "Clamp", "parameters": {"length": "40 mm", "back": "14.5 mm"}}},
  {"command": "component.insert_design", "params": {"path": "/path/to/print-library/parts/tripod-mount/part.sc", "name": "Mount", "axis": [1, 0, 0], "angle": "180 deg", "translate": [0, 0, 5]}},
  {"command": "solid.combine", "params": {"target": "Base", "tools": ["Add"], "operation": "join"}},
  {"command": "solid.combine", "params": {"target": "Base", "tools": ["Cut"], "operation": "cut"}}
]}
```

- 5 is the mount's `height`. The clamp must also be at least 40 wide (the mount's `base_d`): it is from `pole_d` 12 on.
- The base alone is joined and cut; the cap stays as it is. The way in for the soldering iron comes out in the middle of the bore: a 10 mm hole that the pole covers.
- Printed with the pole upright, the insert's hole and way in lie on their side, so their round roofs are 7.4 and 10 mm wide (not tried).
- **The tripod's screw may reach at most 14 mm in**, or it pushes on the pole. ISO screws reach 4.7 (see the card of `tripod-mount`).

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `pole_d` | 25 | 8 to 60 | Pole diameter, measured |
| `pole_tol` | 0.3 | 0 to 1 | How much thicker or thinner the pole may be, each way |
| `length` | 20 | 12 to 60 | Along the pole. Longer resists tilting better |
| `wall` | `pole_d`/4, at least 5 | 4 to 16 | Cap around the pole. Follows `pole_d` unless you set it |
| `back` | `pole_d`/5, at least 6 | 4 to 40 | Plastic between the mounting face and the bore. Follows `pole_d` unless you set it. A thin pole gets more, to keep the screw holes closed |
| `ear_t` | 4 | 4 to 8 | Thickness of the cap's ears. With washers and the default gap, M3x12 fits 4 to 4.5 and M3x16 fits 6.5 to 8. Nothing on hand fits between |
| `edge` | 1 | 0.4 to 1.5 | Chamfer along the outside edges |
| `bore_extra` | 0.5, `printing/fits.yaml` | 0.2 to 1 | Bore wider than the thickest pole |
| `squeeze` | 1, `printing/fits.yaml` | 0.4 to 2 | Gap left for tightening on the thinnest pole |

Also worked out: `centre` (pole's axis above the mounting face, 18.9), `split`, `arch_r`, `screw_x`, `wide` (over the ears, 56.3), `ear_top`.

## Print
| | |
|---|---|
| **Pole upright** (as in `test.3mf`) | Best. The layers are rings around the pole, so neither the screws nor the bending pull them apart. Only small roofs over the holes, at most 3.6 wide |
| Mounting face on the bed | For a base joined to an object that must print that way. No supports either: the bore opens upwards. The roof of the nut slot is then a 5.7 mm bridge. See the Strength section for the difference |

4 walls or more (suggested, not tried). No supports.

## Put it on
1. Slide a nut into each side until it stops under the hole, and check with a screw that it catches.
2. Lay the pole in the base, put the cap on, and turn both screws, with washers, until they just touch.
3. Tighten them **in turns, a little each time**, keeping both gaps equal. **Count turns, don't go by feel:** the safe 7 kg per screw takes only about 0.04 Nm (torque = 0.2 x pull x diameter), 0.8 N at the end of a 50 mm key. One turn closes the gap by 0.5.
4. Try one turn past touching, then a quarter turn at a time, and stop when it holds. By the simulation the default clamp reaches its safe limit at about 1.5 turns; its gap closes after 2 to 3. Once it closes, stop: more tightening adds nothing.

## Test print
`test.3mf` is the clamp for 10 mm (`length` 12), with a 10 mm rod to try it on. It uses nothing up. **Better still, use something of your own**, such as a broomstick or a marker pen: measure it and ask for the test in that size (`pole_d` in `TEST`, `part.py`).

1. Does the rod drop into the bore? Do the nuts slide in, and stay put while the screw catches?
2. Turn both screws until they touch, then one turn more, then a quarter turn at a time until the rod holds. Note the turns, and measure the gap on both sides before and after. It should start near 1.3 and stay open. By the simulation this small clamp starts to fail at about 2.5 turns, just before the gap closes: stop at 2.
3. Try to turn the rod and pull it out by hand. Does it hold?
4. Loosen and tighten it 20 times, by the same number of turns. White marks or cracks in the cap, on top or where the ears start?

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Screws tightened, cap.** The load is that of **both screws together**, half on each. The pole pushes back on a strip in the middle, a third of the pole wide, which is the worst case: a pole that fills the bore spreads it.

![Screws tightened, cap](assets/strength.png)

| Filament | pole upright | pole lying |
|---|---|---|
| PETG Basic | 45.1 kg, safe **15 kg** (plastic yields) | 42.4 kg, safe **14 kg** (plastic yields) |
| PETG Matte | 41.5 kg, safe **14 kg** (plastic yields) | 40.9 kg, safe **14 kg** (plastic yields) |
| PLA Basic | 36.5 kg, safe **12 kg** (plastic yields) | 34.8 kg, safe **12 kg** (plastic yields) |
| PLA Translucent | 52.4 kg, safe **17 kg** (plastic yields) | 50.6 kg, safe **17 kg** (layers part) |

The two mesh sizes differ by 16 %, so take these numbers as rough.

**Screws tightened, base.** The same pull, from the nuts on the plastic above their slots.

![Screws tightened, base](assets/strength-2.png)

| Filament | pole upright | pole lying |
|---|---|---|
| PETG Basic | 54.8 kg, safe **18 kg** (plastic yields) | 53.1 kg, safe **18 kg** (plastic yields) |
| PETG Matte | 49.6 kg, safe **17 kg** (plastic yields) | 49.2 kg, safe **16 kg** (plastic yields) |
| PLA Basic | 44.5 kg, safe **15 kg** (plastic yields) | 43.4 kg, safe **14 kg** (plastic yields) |
| PLA Translucent | 63.6 kg, safe **21 kg** (plastic yields) | 62.7 kg, safe **21 kg** (plastic yields) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## How far it bends
Simulated once with the same solver, PETG Basic, pole upright. Load of both screws together, with the pole pushing on a narrow strip:

| `pole_d` x `length` | Weakest half starts to fail at | The gap closes by, per 10 kg (cap + base) |
|---|---|---|
| 10 x 12 (test print) | 32 kg, the cap | 0.39 mm |
| 25 x 20 (default) | 42 kg, the cap | 0.49 mm |
| 60 x 20 | 61 kg, the base | 0.43 mm |

The other two sizes were simulated before the screw holes got their 0.2 chamfer. It is far from the weakest spot, so they should still hold.

A coarser mesh than the Strength section, so its numbers differ by a few percent. A pole that fills the bore spreads the load, so a real clamp should bend less and hold more.
This is why `wall` and `back` follow `pole_d`: with `wall` 4, the cap of a 60 mm clamp gave way at 16 kg.

## Known limits
**Checked in CAD:** calculated volumes and sizes at both ends of all ranges, and for a thin pole with everything else large and the other way round. For the thinnest and thickest pole in each: the halves
reach the pole without meeting, and still don't meet when tightened by all of `squeeze`. Nuts, washers and screws go in and don't touch anything up to fully closed.
The combination with `tripod-mount`: volume, and insert, pole and a 14 mm screw together.

**Not checked:** how much it holds before it slips, and creep. Plastic under tension slowly gives way, so check the screws after a day and then now and then. Knocks and twisting loads aren't simulated.
One pair of screws in the middle: for a clamp much longer than 40, use two clamps.

## Results
None yet.

## Sources
Holes from `screw-hole` and `nut-trap`, tripod base from `tripod-mount`, clearances from `printing/fits.yaml` (`joint_gap`, `pipe_clamp`). Wall, ears and distances: own estimates, adjusted with the simulation. No bought item's size is used except the screws, nuts and washers in `hardware/fasteners.yaml`.
