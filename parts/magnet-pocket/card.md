---
summary: Pocket for the 6 x 2 disc magnets, open with a push-out hole or closed under a thin layer, with an optional polarity mark
kind: feature (Cut only)
status: untested
---
# Magnet pocket

In use, cut through the middle, just before the parts meet: an open pocket below, a closed one above, each with its magnet:

![assembled](assets/assembled.png)

The test print:

![preview](assets/preview.png)

Cut through the middle of the pockets, open on the left and closed on the right:

![cutaway](assets/cutaway.png)

**Use it** to hold something closed that must open without tools: a lid, a cover, a removable mount. Magnets hold, they don't position: add a lip, peg or
`dovetail-slide` for that.
**Don't use it** where the pull matters: it isn't calculated or tested, and drops with every layer in between.

## Presets
One pair for each magnet in `hardware/fasteners.yaml`. Another magnet is one more entry there, `{d: 6, h: 2}`, and a build.

- `6x2 open`: the magnet goes in by hand and lies 0.2 below the surface. A 3 mm hole behind it lets you push it out again.
- `6x2 closed`: under 0.6 of plastic (3 layers). The magnet goes in during a pause in the print and can't be taken out again.

The diameter is the magnet plus `magnet_pocket` from `joint_gap` in `printing/fits.yaml`: total play, 0.4, proven on `joint-gauge` in PETG Basic for the open pocket.
If the magnet doesn't stay in an open pocket on its own, use a drop of glue.

## Placing it
Origin on the surface that faces the other magnet, on the magnet's axis, +Z pointing out. There is no `Add`: only cut `Cut`.

- **Open:** `push` must reach the back of the part (at least part thickness - `pocket_h`), or the hole ends inside and can't be used.
  Is the back covered or visible? Set `push` to 0 and take the magnet out by its notch (`mark`) or not at all.
- **Closed:** leave at least 1 mm of plastic behind the pocket.
- Leave at least 2 mm of plastic around the pocket, and around the notch.

## Closed: where to pause
Everything must land on whole layers, or the slicer rounds it and the magnet may stick out into the nozzle's path. At 0.2 mm layers, first layer included:

| The surface | Pause when the print is this high | For the defaults |
|---|---|---|
| lies on the bed (recommended) | `cover` + `pocket_h` (the parameter `pause_z`) | 2.8 mm: 14 layers done, pause on **layer 15** |
| faces up | part height - `cover`. The part's height must be whole layers too | 10 mm part: 9.4 mm, 47 layers done, pause on **layer 48** |

If the surface isn't at the bottom or top of the whole print, count from the bed: the pocket's far wall from the bed is the pause height.
In Bambu Studio: slice, move the layer slider to that layer, right-click its handle, Add Pause, slice again. The pause comes **before** that layer
is printed. Check in the preview that the pocket is still open in the layer below it, and closed in the layer itself.
For another layer height, set `cover` and `pocket_h` to multiples of it, with `pocket_h` at least the magnet + 0.2.

During the pause: put the magnet in the right way round and press it flat. It must lie below the top of the plastic. Then continue. Surface down is recommended because
the cover is then printed flat on the bed, and the steel plate should help hold the magnet down. With the surface up, the cover itself has to bridge over the magnet.
A magnet can jump to steel parts of the print head: if it doesn't sit firmly, glue it and let that dry first.

Heat: ordinary N-grade magnets lose strength for good from 80 °C, and very thin ones earlier ([supermagnete](https://www.supermagnete.de/eng/faq/What-temperatures-can-magnets-withstand)).
The grade of the magnets on hand is unknown. Keep the bed under 80 °C; molten plastic does touch the magnet for a moment.

## Polarity
CAD can't check it. This works with any number of magnets:

1. Stack all magnets. They line up by themselves, so every top face is the same pole. Mark that face with a pen, one by one as you take them off.
2. On one part set `mark` to 1 in all pockets: a notch in the pocket's edge along +X. On the other part leave it at 0.
3. **Notch: dot towards you. No notch: dot away from you.** "Towards you" is as you look into the pocket while putting the magnet in.

This assumes both parts take their magnets from the same side: both through the surface that faces the other part (open), or both from behind (closed,
surface down). If one is open and the other closed with its surface down, give **both** a notch, or neither.
Before continuing a paused print, hold the other part's magnet near to check. The notch of a closed pocket is only visible during the pause.

## Parameters
| Name | Default | Range | What it is |
|---|---|---|---|
| `pocket_d`, `pocket_h` | preset | preset | Pocket size: magnet + gap, magnet + 0.2 |
| `cover` | 0, or 0.6 | 0 to 2 | Plastic between the surface and the magnet, in whole layers |
| `push` | 10, or 0 | 0 to 60 | How far the push-out hole goes on past the pocket |
| `mark` | 0 | 0 to 2 | Notch for polarity: how far it reaches out from the pocket. Turn it with `axis` [0,0,1] and `angle` |

Don't edit `pause_z`: it is worked out. Both ends of the ranges are checked in CAD.

## Print
No supports. Open pockets: facing up, or on a vertical wall. Facing the bed, the roof is a bridge with a hole in it: set `push` to 0 there.
A closed pocket only works lying flat, with its surface down or up.

## Test print
`test.3mf`, 0.2 mm layers, one pause **on layer 15** (2.8 mm). The magnet in the open pocket comes out again.
**The one in the closed pocket stays there for good, so it is optional:** without it, print with no pause and leave out step 3. That still shows whether the
cover and the roof print cleanly. The first project with a closed pocket is then the test of the pause.

1. Open pocket (with the notch): does the magnet go fully in by hand, and stay when turned over? Can you push it out from behind with something thinner than 3 mm?
2. Closed pocket: did the magnet stay down when the print continued? Is the bottom surface flat, and the inside of the pocket covered?
3. Does another magnet hold on to the closed side?

## Known limits
- Not checked: pull strength, what the heat does to the magnet, and polarity.
- The 0.6 cover, the 0.2 extra depth and the walls above are estimates. The magnet's size is the nominal one.
- The notch leaves the magnet a little less held on that side.
- Not made for magnets under 3.5 mm across (the push-out hole would be as wide), or over 12 mm: the closed roof would be a longer bridge than the build allows.

## Results
None yet.

## Sources
Magnet: `hardware/fasteners.yaml`. Gap, extra depth and push-out hole: `joint-gauge`. Pause: [Bambu Lab forum](https://forum.bambulab.com/t/setting-pause-in-bambu-studio/154801), users' answers.
Temperature: supermagnete, linked above.
