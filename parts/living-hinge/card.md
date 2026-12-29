---
summary: Long thin strip that bends, joining a light lid to its box, printed flat in one piece
kind: feature (Add only)
status: untested
---
# Living hinge

A closed case, cut through. The strip (green) bends round the back in a half circle:

![A closed case with the bent strip behind it](assets/assembled.png)

The test print, five strips as they lie on the bed:

![preview](assets/preview.png)

**The strip has to be long.** Folding 180 degrees with a strip 0.4 thick takes 30 mm of it to stay under the strain limit. A short one, as in bought
polypropylene boxes, is stretched far past what PETG takes without damage.

**Use it** for light lids and covers that open now and then, printed in one piece without hardware or assembly, where a bulge of about 11 mm behind the case is fine.

**Don't use it**
- for a lid that opens every day, carries weight or must last: **expect PETG to crack in the end**. Use [`pin-hinge`](../pin-hinge/card.md): it takes lids of
  1.6 to 5 mm, opens up to 180 degrees, turns instead of bending, and its pin can be replaced. It isn't printed yet either.
- for parts 11 mm thick or more that fold up to 90 degrees: [`print-in-place-hinge`](../print-in-place-hinge/card.md) also prints in one piece, and nothing in it bends.
- to position the lid. The strip lets it move sideways and twist: add a lip.
- to keep the lid shut or open. The strip pushes back: add a latch or magnets.
- in PLA, for anything but a mock-up: see the bend counts below.

## Placing it
Print both parts flat, side by side, open, with their outer faces on the bed. **z = 0 is the bed and the outer face**, +Z points into the parts, and the fold line is Y,
at x = 0. Part A ends at x = -`space`/2 and part B starts at x = `space`/2 (`space` is 34 mm at the default size).

Join `Add` to A, and B to that: they become one body. There is no `Cut`. The parts need a straight edge of at least `width` + 2 x `root` there, and must be at least
`thickness` + `root` high at that edge. It only works flat on the bed: standing up, the layers would peel apart.

**Closed height.** The strip bends evenly only if the closed case is `closed_height` high, 20.8 mm by default. So make the heights of the two halves add up to that:
2 x `length` / π + `thickness`. A lower case squeezes the bend, and the strain rises above the number shown.

| Thickness | Shortest length for 180° | Case height then | Shortest length for 90° |
|---|---|---|---|
| 0.2 | 15.0 | 9.7 | 7.5 |
| 0.4 | 29.9 | 19.4 | 15.0 |
| 0.6 | 44.9 | 29.2 | 22.4 |

**For a higher case** use two hinges with a stiff back between them, like a book cover, each with `fold_angle` 90 and `length` 16.
The closed case is then the back's width + 2 x `root` + 4 x `length` / π + `thickness` high: the back + 22.8 mm. Calculated for an even bend; only the flat, open shape was checked in CAD.
Ignore `closed_height` there, it is for one hinge folded 180 degrees.

**Why not several thin strips after each other?** Dividing the length changes nothing: the strain depends on the total length that bends. Only a thinner or a longer strip helps.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `length` | 32 | 8 to 60 | The part that bends, between the roots |
| `thickness` | 0.4 | 0.2 to 0.6 | Whole layers only. 0.2 is a single layer: easy to tear |
| `width` | 40 | 10 to 200 | Along the fold line. As wide as the parts allow |
| `root` | 1 | 0.6 to 1.5 | 45 degree ramp and widening where the strip meets each part, against tearing at the corners |
| `fold_angle` | 180 | 90 to 180 | How far it folds. Only used for the strain |

Worked out, shown in the file (don't set them):

| Name | Default | What it is |
|---|---|---|
| `space` | 34 | Distance between the parts on the bed |
| `strain_percent` | 1.96 | `thickness` x fold angle in radians / (2 x `length`) x 100 |
| `strain_limit` | 2.1 | `snap_strain`, `along_layers`, in `printing/fits.yaml` |
| `length_needed` | 29.9 | Shortest length that stays at the limit |
| `closed_height` | 20.8 | Outer face to outer face when folded 180 degrees |

**The ranges allow sizes that are over the limit**, for the test print. After changing a size, check that `strain_percent` is below `strain_limit`.

The limit is worked out from data sheets, not measured (see `printing/fits.yaml`). It is for plastic pulled along its printed lines. Here the lines cross the fold at 45 degrees, which may be
weaker, so the real limit is probably a little lower.

## Print
PETG, 0.2 mm layers, first layer 0.2, no supports. Keep the part's edges square to the bed's edges.

**Lines should cross the fold line**, never run along it: then the fold pulls on lines and not on the seams between them. Bambu Studio does this by itself: with *Infill direction* at its
default of 45, the layers alternate between +45 and -45 degrees. Checked by slicing the test print with the "0.20mm Standard @BBL P3C" profile. Two ways to spoil it:
- Turning the part 45 degrees on the bed: every other layer then runs along the fold.
- Setting *Infill direction* to 0: the second layer then runs exactly along it.

**Test print** (`test.3mf`, about 20 minutes and 8 g). The grips are just high enough to touch when the strip makes an even half circle.

| Number | Thickness | Length | Strain | Question |
|---|---|---|---|---|
| 1 | 0.4 | 32 | 1.96 % | The default: does it last? |
| 2 | 0.4 | 16 | 3.93 % | Is the limit too careful? |
| 3 | 0.4 | 8 | 7.85 % | Does a short one survive at all? |
| 4 | 0.2 | 16 | 1.96 % | Is a single layer strong enough? |
| 5 | 0.6 | 32 | 2.95 % | Is thicker better in spite of more strain? |

1. Fold each strip until the grips lie flat on each other, bed side outwards, and open it flat again. That is one bend.
2. After 20 bends look at the outside, mostly near the grips: white lines, cracks, a strip that no longer lies flat?
3. Go on up to 100 bends, or until it breaks. Note the count for each number, and where it broke.
4. Pull each surviving strip lengthwise by hand. Does it tear?

Good: no cracks after 100. The shortest strip that does that wins, and may allow a higher limit for this part.

## What others found
[Balderrama-Armendariz and others, 2016](https://utw10945.utweb.utexas.edu/sites/default/files/2016/188-Balderrama-Armendariz.pdf) folded printed hinges by 180 degrees until they broke, five of each. Theirs were only
1.5 mm long, and were first bent ten times at 80 °C:

| Material | Bends, average | Lowest |
|---|---|---|
| PETG | 857 | 733 |
| PLA | 163 | 136 |
| Polypropylene | over a million | 980520 |

So a PETG hinge stretched far past the limit can still last hundreds of bends, but it does break. Don't count on their number here: another printer, another shape, and heated first.
They found no significant difference between lines at 0 and at 45 degrees, in PLA. [Hubs](https://www.hubs.com/knowledge-base/how-design-living-hinges-3d-printing/) recommends 0.4 to 0.6 mm and at least two layers,
and calls these hinges suitable for prototypes: one of its designs broke after 25 bends.

## Known limits
- Nothing is printed yet: how many bends it lasts, how it looks after a while, and whether it tears are unknown.
- The strain assumes an even bend. A lid pushed on crookedly, or a case lower than `closed_height`, bends it more sharply in one place.
- It springs back. By calculation the default strip pushes a 50 mm deep lid open with about 60 g at its front edge. Kept shut for weeks, PETG will stay partly bent.
- No strength simulation: the strip fails by bending far, and `tools/strength.py` only handles small movements. No load is claimed.
- Checked in CAD: sizes at both ends of all ranges; two parts joined with it; two hinges with a stiff back, turned a quarter; the closed case and the five test strips touch nowhere they shouldn't.
  The closed strip is drawn as a half circle, not simulated.

## Results
None yet: print `test.3mf`.

## Sources
- Strain of an evenly bent strip: thickness / (2 x bend radius), with radius = length / angle. Plain bending formula.
- The two pages above, both opened 2026-12-29. Strain limit: see `snap_strain` in `printing/fits.yaml` and the sources in [`snap-latch`](../snap-latch/card.md).
- Own design.
