# Which snap fit?

For agents: choose here, then read the part's card. **None of these has been printed yet**, apart from the plain gaps they are based on. Say so when you use one.

## Choose
| You want to | Use | Opens |
|---|---|---|
| Shut a lid that is opened often, on a box | [`snap-latch`](../parts/snap-latch/card.md): sideways arm with a pull tab | By hand, any time |
| Shut a case that is rarely opened, nothing visible | [`snap-rim`](../parts/snap-rim/card.md): bead and groove in the wall | With a coin in a notch |
| Join two halves or thick panels, nothing visible | [`snap-clip`](../parts/snap-clip/card.md): loose clip in two slots | Pulled apart, or never |
| Fix a cover or panel through a hole | [`snap-peg`](../parts/snap-peg/card.md): loose peg, or a post | Pulled out, or squeezed from behind |
| Fix a round part that comes off by hand but must not pull off | [`twist-lock`](../parts/twist-lock/card.md): lugs, with a light click | Turned about 36 degrees |
| Shut a sliding lid | [`slide-lid-box`](../parts/slide-lid-box/card.md) | Slides |
| Hold a cable | [`cable-clip`](../parts/cable-clip/card.md) | By hand |
| Shut a round jar | [`screw-lid`](../parts/screw-lid/card.md): turns, no snap | By hand |

**Use something else** when it carries weight or must stay shut for safety (`screw-hole` with an insert or nut), when it opens many times a day (`magnet-pocket`), near heat, or for a circuit board (`board-standoffs`).

## Which way does it print?
This decides more than anything else. A printed arm that bends **across** its layers takes about half the strain: 1.0 % instead of 2.1 % for our PETG (`snap_strain` in `printing/fits.yaml`, calculated).

| Part of the design | Good choice |
|---|---|
| The arm can lie flat with the part | An arm on the part: `snap-latch` |
| The arm would stand up | A loose piece that prints flat: `snap-clip`, loose `snap-peg` |
| It must stand up and be one piece | Long arms: `snap-peg` in `part-post.sc` |
| Round, and it must carry a pull | `twist-lock`: solid lugs carry it, the springs only click |
| No room for arms | `snap-rim` |

## Rules for all of them
- **A snap holds, it doesn't position.** Add a lip, pegs or a step for that.
- Two or more, spread out: parts turn about a single one.
- Slope of the holding face: 45 degrees opens again by pulling, about 80 holds for good.
- An arm at rest must not stay bent: plastic slowly gives way.
- Keep the worked-out strain under the limit after every change. In `snap-clip` and `snap-peg` the arm's length follows by itself.
- PETG, not PLA, for anything opened more than a few times.
- For a fixed joint, tell the user before printing that it won't come apart.
