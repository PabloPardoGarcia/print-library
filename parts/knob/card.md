---
summary: Knob to tighten a screw by hand. One holds an M3 nut or an M3 screw that turns with it, the other a 1/4-20 insert
kind: standalone part (one printed piece)
status: untested
---
# Knob

In use, cut through the middle. Left: `part.sc` with an M3 screw and its nut. Right: `part-insert.sc` with the 1/4-20 insert, on a threaded stud:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

Cut through the middle: the nut rests on the ledge, and the screw's head goes in the wider part above it:

![cutaway](assets/cutaway.png)

**Use it** to tighten and loosen something without a tool: a clamp, a lid, a bracket on a tripod screw.
**Don't use it** where the joint must be really tight, or could hurt someone if it came loose.

## Which one
| You need | File | Hardware |
|---|---|---|
| A knob **with a screw** sticking out | `part.sc` | M3 socket head screw + M3 nut |
| A knob **that goes on** an M3 screw or stud | `part.sc`, the same print | M3 nut |
| A knob that goes on a 1/4-20 screw or stud | `part-insert.sc` | 1/4-20x12.7 heat-set insert |

**A knob with a 1/4-20 screw sticking out isn't here.** No 1/4-20 screw is listed in `hardware/fasteners.yaml`. If the user has one, measure its head first.

## How the M3 screw is kept from turning
The head is round, so nothing printed can grip it from outside, and a printed hex key 2.5 mm thick would shear off. So **a nut is tightened hard
against the underside of the head**, and the hex pocket holds the nut.

1. Run the nut all the way up to the head. Tighten it there with a hex key in the head and pliers or a 5.5 mm spanner on the nut.
2. Push both into the pocket from the top, nut first, until the nut rests on the floor.

- **Loosening** turns the nut against the head, so it can only get tighter there: the screw always comes along.
- **Tightening** too hard can turn the nut away from the head. It then pulls the screw up through the floor, as an ordinary nut does, so it still tightens.
- Only friction keeps the nut in, with or without a screw. Hold a finger on top while starting a nut knob on a screw or stud, or the thread pushes the nut out.
- A knob with a screw can fall out of it when it isn't screwed in. If that is a nuisance, use a drop of glue, or a second nut on the screw, tight against the bottom of the knob (it takes 2.4 mm of the screw).

What sticks out below is the screw's length - 2.4 - `floor_t`. With the default floor:

| Screw | M3x8 | M3x12 | M3x16 | M3x20 |
|---|---|---|---|---|
| Sticks out | 2.6 | 6.6 | 10.6 | 14.6 |

As a nut knob, a long screw is no problem: the pocket is open at the top.

## Which way it pulls
A tightened screw pulls whatever holds it **down, towards the work**. So the nut and the insert both go in **from the top** and rest on a floor below them:
the pull presses them into the plastic. An insert put in from the bottom would be pulled out the way it went in.

Printed on its bottom, that pull is across the layers. On flat work the floor is only squeezed between the nut and the work, which layers stand well.
Only over a wide hole does the floor bend, which is what is simulated below. **Avoid that with M3:** by the usual rule torque = 0.2 x pull x diameter, the safe 26 kg is reached at about 0.15 Nm,
only 13 N (1.3 kg) at the rim of the 24 mm grip, and a hand does more. Use a plate or a large washer over the hole. An M3 washer (7 mm) under the knob only keeps it from scratching the work.

## Placing it
A separate piece, body `Knob`. Origin in the middle of the bottom, the screw's axis on Z. To use a preset file, insert `part.sc` or `part-insert.sc`.
Keep room for fingers: about 15 mm around `grip_d` (a guess).

## Parameters
| Name | M3 | 1/4-20 | Range | What it is |
|---|---|---|---|---|
| `grip_d` | 24 | 36 | 18 to 60, from 24 for 1/4-20 | Diameter over the lobes. Larger turns harder, and breaks things more easily |
| `height` | 10 | 17 | 8 to 40 | Never less than `floor_t` + `seat`: `tall` is the real height |
| `lobes` | 5 | 5 | 3 to 8, whole | Number of lobes. No unit: give it as `"6"`, not `"6 mm"` |
| `dent` | 2 | 3 | 1 to 4 | Depth of the hollows. Small lobes get less, or they would come loose |
| `edge` | 1 | 1.2 | 0.4 to 1.2 | Chamfer around the top and bottom |
| `lead` | 0.4 | none | 0 to 0.8 | Chamfer where the nut and the screw's head go in. Only in `part.sc` |
| `floor_t` | 3 | 2 | 2 to 6 | Plastic under the nut or insert. It takes this much of the screw's length |

The head of the M3 screw ends 5.4 above the floor: below `height` 8.4 (`floor_t` 3) it stands out of the top. On a small grip `dent` is limited, so at least 3.1 of plastic stays beside the nut's corners. Worked out, don't edit: `seat`, `hole_d`, `mouth_d`, `lobe_r`, `lobe_at`, `core_r`, `tall`, `flats`.

## Print
On its bottom, as exported. No supports, no overhang past 45° and no bridges. 4 walls or more: the nut turns against them, and the insert melts into them (suggested, not tried).
Insert: press it in from the top with a soldering iron until it rests on the shoulder, its top then 0.5 mm below the edge of the hole. The shoulder is only 0.2 mm wide, so don't push on.

## Test print
`test.3mf` is the M3 knob. It uses nothing up: nut and screw come out again. Put in an M3x16 with its nut and screw it into any M3 nut held in pliers, with a flat piece between that has a hole of about 4 mm.
Draw a line across the screw's head and the knob.
1. Do the nut and the head go in by hand, all the way to the floor?
2. Tighten and loosen it 20 times as hard as you comfortably can. Good means: the line stays whole and the pocket's corners look unharmed. If it shifts, take the nut out: still tight against the head means it turned in the pocket, loose means it only came away from the head.
3. Is it comfortable to hold, or too small?

The 1/4-20 knob has no test print: it would use up an insert. The first project is its test.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**M3 screw or nut tightened.** The nut pulls the floor down. The worst case: the work only touches the knob outside a circle of 12 mm, as over a wide hole. On flat work, or with a washer, the floor is only squeezed.

![M3 screw or nut tightened](assets/strength.png)

| Filament | bottom on the bed | on its side |
|---|---|---|
| PETG Basic | 79.2 kg, safe **26 kg** (layers part) | 99.3 kg, safe **33 kg** (plastic yields) |
| PETG Matte | 58.7 kg, safe **20 kg** (layers part) | 81.6 kg, safe **27 kg** (layers part) |
| PLA Basic | 70.7 kg, safe **24 kg** (layers part) | 81.7 kg, safe **27 kg** (plastic yields) |
| PLA Translucent | 57.3 kg, safe **19 kg** (layers part) | 80.1 kg, safe **27 kg** (layers part) |

**1/4-20 insert tightened.** The screw pulls the insert down, on the shoulder and the wall that its ridges are melted into. The work touches the knob outside a circle of 20 mm. **Take this as an upper limit:** the insert tearing loose or turning isn't simulated and may come first.

![1/4-20 insert tightened](assets/strength-2.png)

| Filament | bottom on the bed | on its side |
|---|---|---|
| PETG Basic | at most 636 kg, safe limit **unknown** (plastic yields) | at most 613 kg, safe limit **unknown** (plastic yields) |
| PETG Matte | at most 549 kg, safe limit **unknown** (layers part) | at most 550 kg, safe limit **unknown** (layers part) |
| PLA Basic | at most 522 kg, safe limit **unknown** (plastic yields) | at most 506 kg, safe limit **unknown** (plastic yields) |
| PLA Translucent | at most 527 kg, safe limit **unknown** (layers part) | at most 530 kg, safe limit **unknown** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
Checked in CAD: calculated volumes and sizes at both ends of all ranges and with 3, 5 and 8 lobes; nut and screw go in from above and stop on the floor; the pocket's walls block a turned nut;
the insert stops on its shoulder, and a 30 mm screw passes through. **Not checked: the turning force.** Nothing simulates the nut's corners rounding out the pocket, or the insert turning in its hole. How it feels isn't known either.
The pocket is the nut + 0.2 (`nut_flats_extra`, untested), and the hole for a 1/4-20 screw is an estimate (7.0).

## Results
None yet.

## Sources
Nut pocket from `nut-trap`, insert hole from `heatset-boss`, sizes from `hardware/fasteners.yaml`. Shape, sizes of the grip and floor: own estimates.
