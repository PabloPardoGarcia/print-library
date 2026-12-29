---
summary: Base with a 1/4-20 heat-set insert, to put an object on a camera tripod. The insert goes in from inside, so the screw pulls it into the plastic
kind: feature (Add + Cut)
status: untested
---
# Tripod mount

In use, cut through the middle: the tripod plate below, with its screw in the insert:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)
![cut through the middle: the insert goes in at the top and rests on the shoulder at the bottom](assets/cutaway.png)

**Use it** to put a box, holder or other object on a tripod, light stand or quick-release plate with a 1/4-20 screw.
**Don't use it** where a soldering iron can't reach the base from inside the object, or for the larger 3/8-16 screw.
It takes one 1/4-20x12.7 insert.

## Why the insert goes in from inside
A tripod screw comes from below and pulls the insert down when tightened. An insert pressed in from below would be pulled back out
the way it went in, held only by its ridges. Here it goes in from **above**, down to a shoulder: the screw pulls it into the plastic.

What that means for the shape:
- The hole is open to the inside of the object. The base has a post of 13.4 mm across around the insert.
- The shoulder (`lip`) is only 1 mm, because it takes length from the screw. ISO 1222 has the screw stand 4.5 ± 0.2 mm above the plate,
  so 3.3 to 3.7 mm reaches into the insert. The same standard allows a camera to lose just under 1 mm there to a chamfer.
- The shoulder is a ring only 0.2 mm wide inside the insert's hole. Its strength also comes from the ridges, which melt into the plastic above it.

**A screw can't be too long:** the insert is 12.7 mm and the hole goes on into the object. A 30 mm screw is checked in CAD.

## Placing it
The origin is on the mounting face. **+Z points down, to the tripod**, so turn it over: `"axis": [1, 0, 0], "angle": "180 deg"`.

- **Flush, best for a box:** `translate` z = underside + `height`. The tripod face is level with the underside, and the base
  thickens the floor inside. The object prints upright without supports and still stands on a table. The underside must be at least `base_d` wide.
- **Standing out below:** `translate` z = underside. An object wider than the base then needs supports, or must be printed another way up.

The post rises `13.2 + lip - height` above the mounting face: 9.2 with the defaults. Above it, `Cut` removes a way in of `shaft_d` x `shaft`:
- In an open box it cuts only air. In a solid object **`shaft` must reach open air**, or the insert is shut out.
- Check that it doesn't go through something you need. Put the mount in before adding anything above it.
- Put it under the object's centre of gravity. Keep 7 mm from the centre to inside walls for the post.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `base_d` | 40 | 25 to 100 | Diameter on the tripod plate. 40 covers a plate of the common 38 mm size; larger only helps on a larger plate |
| `height` | 5 | 3 to 13 | Mounting face to tripod face |
| `lip` | 1 | 0.6 to 1.5 | Shoulder under the insert. Thicker is stronger, but the screw reaches less far in |
| `edge` | 0.6 | 0.4 to 1.5 | Chamfer around the tripod face |
| `shaft_d`, `shaft` | 10, 20 | 9 to 16, 1 to 200 | Way in for the insert and iron: diameter and length |
| `screw_d` | 7, `printing/fits.yaml` | 6.6 to 7.2 | Hole for the tripod screw, through the shoulder |

Don't edit `hole_depth`: it comes from the insert preset.

## Print and put in the insert
Tripod face on the bed, no supports, 4 walls or more so the insert melts into solid plastic (suggested, not tried yet).

1. Press the insert in from inside until it **rests on the shoulder**: its top is then 0.5 mm below the edge of the post. Don't push on after that: the shoulder is hot and thin.
2. When cold, measure from the tripod face to the brass: it should be 1 mm. Scrape away plastic that came through the screw hole.
3. Try a tripod screw by hand before putting weight on it.

**No separate test print:** it would use up an insert, so the first project is the test. `test.3mf` is the mount on its own. Without an insert
it can show whether a tripod screw drops through the hole. Holes come out smaller than drawn on this printer, so try the tripod's screw
in the part before pressing the insert in. If it rubs, raise `screw_d` to 7.1, which narrows the shoulder from 0.2 to 0.15.

<!-- strength: written by tools/strength.py -->
## Strength

**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to
fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: PETG Basic, first print direction.

**Pulled off the tripod.** The tripod's screw pulls on the insert. The object is held around the base. **Take this as an upper limit:** the insert tearing loose isn't simulated and may come first. A load that tilts the object pulls much harder than its own weight.

![Pulled off the tripod](assets/strength.png)

| Filament | tripod face on the bed | on its side |
|---|---|---|
| PETG Basic | at most 162 kg, safe limit **unknown** (plastic yields) | at most 155 kg, safe limit **unknown** (plastic yields) |
| PETG Matte | at most 156 kg, safe limit **unknown** (plastic yields) | at most 108 kg, safe limit **unknown** (layers part) |
| PLA Basic | at most 135 kg, safe limit **unknown** (plastic yields) | at most 130 kg, safe limit **unknown** (plastic yields) |
| PLA Translucent | at most 160 kg, safe limit **unknown** (layers part) | at most 108 kg, safe limit **unknown** (layers part) |

In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.
PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.
<!-- /strength -->

## Known limits
- No load was tested. The Strength section is a simulation, and an upper limit. Don't trust it with anything valuable until it has held the real weight for a while, with a hand under it.
- Melted plastic pushed ahead of the insert has little room, only the screw hole. The insert may stop short of the shoulder: step 2 shows it.
- No hole for the anti-turn pin that some video plates have, 14 mm from the screw. Sink or remove the pin.
- `screw_d` and the plate size are estimates. Screws on real tripods may be longer or shorter than ISO 1222 says.

## Results
None yet. In the first project, note: did the insert reach the shoulder, how much plastic came through, did the screw catch easily, and did it hold.

## Sources
Opened 2026-12-28:
- [ISO 1222:2010, Tripod connections, preview](https://cdn.standards.iteh.ai/samples/55918/c73a7958dcef45ada49bf2fdcc959786/ISO-1222-2010.pdf),
  figure 1: screw 4.5 ± 0.2 above the plate, thread hole deeper than 5.5. Clause 4: flat face, recess around the screw at most 12 mm wide. Figures 2 and 3: the pin
- [ANSI/SMPTE 220-1996](https://pub.smpte.org/doc/st220/19961028-pub/st0220-1996_stable2015.pdf): camera base at least 4.8 mm thick at the screw, 6.1 recommended
- [Really Right Stuff on its dovetail](https://kb.reallyrightstuff.com/knowledge/what-is-the-rrs-dovetail-standard-1): 1.5 inch (38.1 mm) system, plate base 35 mm wide

Plate width varies: shops also list plates of 39 x 45 and 80 x 60 mm (seen in search results only).
