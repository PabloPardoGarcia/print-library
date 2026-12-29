"""Box with a lid that slides in a dovetail along both long sides. No hardware.

Origin: middle of the front edge of the underside. The lid slides in along +Y and stops against the back wall. Its front end, the
head, is as wide as the box and replaces the top of the front corners: the grooves only start behind the head, where the outside
is straight, so they never cut into a rounded corner. At the back `corner` limits the radius for the same reason.

The angle, corner cut and lead-in are joint-gauge's, read through dovetail-slide. That part can't be inserted here: a linked part's sizes
are fixed numbers, so the joint wouldn't follow the box, its width ends at 60, and its lead-in would hang over the bed under a lid lying flat.

Closed, the lid lies on the ledge (z = rim). gap is the total play as in joint_gap: with the lid lifted by gap / 2, half of it is
on every face, square to it.
"""
import importlib.util
from math import pi, sqrt
from pathlib import Path

USES = ["dovetail-slide", "magnet-pocket"]       # the first for its numbers, the second only to check the card's magnets


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


SLIDE = other("dovetail-slide")
CORNER, LEAD, SLANT, SQUARE = SLIDE.CORNER, SLIDE.LEAD, SLIDE.SLANT, SLIDE.SQUARE
FREER = SLIDE.EXTRA * SQUARE                     # sideways, at the lid's tip and at the grooves' entry
SIDE = (SQUARE + SLANT) / 2                      # sideways room at rest on each side, per mm of gap
LEDGE = 1.2                                      # how far the lid lies on the side and back walls
STRAIGHT = 1.0                                   # of the outside, between the rounded front corners and the end of the head
SHOULDER = 0.5                                   # between the lid's head and the grooves' front ends, so the back wall is the stop
WALL_MIN = 1.2                                   # least plastic between the grooves' back corners and the rounded outside
# The click: on each side an arm in the lid, cut free at its front end, with a pad that has the bump.
ARM_L, ARM_T, SLOT, PAD, FLAT = 14.0, 1.8, 1.2, 4.0, 1.0     # length with the pad, thickness, slot beside it, pad, bump's flat top
LEVER = ARM_L - PAD / 2 - FLAT / 2                # from the arm's root to the near edge of the bump's top
NOTCH_LONG = 0.4                                 # notch longer than the bump
GRIP_W, GRIP_D, GRIP_SIDE = 20.0, 10.0, 12.0     # thumb recess across and along the slide, and least width of the box beside it

SIZE = {"inner_l": 80.0, "inner_w": 50.0, "inner_h": 25.0, "wall": 3.2, "floor_t": 2.0, "lid_t": 3.0, "corner_r": 3.0, "edge": 0.8, "grip": 1.0}
RANGES = {"inner_l": (30.0, 240.0), "inner_w": (25.0, 240.0), "inner_h": (5.0, 200.0), "wall": (3.0, 6.0), "floor_t": (1.2, 5.0), "lid_t": (2.4, 5.0),
          "corner_r": (2.0, 6.0), "edge": (0.4, 1.0), "grip": (0.0, 1.0), "gap": (0.1, 0.6), "click": (0.0, 0.5)}
TEST_SIZE = {"inner_l": 30.0, "inner_w": 25.0, "inner_h": 5.0, "floor_t": 1.2}
TEST_CLICKS = (0.2, 0.35, 0.5)                   # one lid each; the box's notches are made for the largest
NO_CLICK = [f"{n} {w}" for n in ("Notch", "Bump") for w in ("ramp in", "flat body", "ramp out")] + ["Join pads"] + [
    f"{n} {side}" for n in ("Slot beside arm", "Slot before arm", "Outside of arm") for side in ("right", "left")]
WARNINGS = {**{n: "does nothing when click = 0, by design" for n in NO_CLICK},
            **{n: "does nothing when grip = 0, by design" for n in ("Grip", "Grip end 1", "Grip end -1")}}     # the volumes would show one that is missing otherwise
HIDE = ("browser.visibility", {"folder": "sketches", "visible": False})     # the lofts' sketches stay in the picture otherwise
MIN_WALL = 0.48                                  # only at the edges of the pads, 0.49, which the arms back up. Thinnest wall: 0.87, behind the notches
MIN_GAP = 3.0                                    # between the pieces of the test print
NOTCH_EXTRA = 0.1                                # commands() replaces it with the value in fits.yaml


def defaults(fits):
    return {**SIZE, "gap": fits["joint_gap"]["dovetail_sliding"]["value"], "click": fits["slide_lid_click"]["overlap"]["value"]}


# ---- Sizes and volumes from plane geometry, independent of the CAD

def shape(p, notch_click=None):
    s = {"outer_l": p["inner_l"] + 2 * p["wall"], "outer_w": p["inner_w"] + 2 * p["wall"], "rim": p["floor_t"] + p["inner_h"]}
    s["top"], s["room"] = s["rim"] + p["lid_t"], p["gap"] * SIDE
    s["skin"], back = p["wall"] - LEDGE - s["room"], p["wall"] - LEDGE
    s["corner"] = min(p["corner_r"], s["skin"] + back - WALL_MIN + sqrt(2 * (s["skin"] - WALL_MIN) * (back - WALL_MIN)))
    s["head"], s["end"], s["foot"] = max(s["corner"] + STRAIGHT, p["wall"]), p["wall"] + p["inner_l"] + LEDGE, p["inner_w"] / 2 + LEDGE
    s["arm_x"] = s["foot"] - p["lid_t"] * SLANT               # outer face of the arms: the lid's narrow face
    s["free"] = s["head"] + SLOT                              # the arms' free ends
    s["root"], s["mid"] = s["free"] + ARM_L, s["free"] + PAD / 2
    s["bump"] = s["room"] + p["click"] * SQUARE if p["click"] else 0.0
    n = p["click"] if notch_click is None else notch_click
    s["notch"] = (n + NOTCH_EXTRA) * SQUARE if n else 0.0
    return s


def lid_side(p, z):
    """Half the lid's width at z above its underside, away from the tip and the arms."""
    foot = shape(p)["foot"]
    return foot - z * SLANT if z >= CORNER else foot - CORNER + z * (1 - SLANT)


def lid_profile(p, z):
    """[(y, half width)] of the lid behind its head: the outermost plastic, joined by straight lines."""
    s, w = shape(p), lid_side(p, z)
    end = s["end"] - max(0.0, CORNER - z)
    at = lambda y: (y, w - FREER * max(0.0, (y - s["end"] + LEAD) / LEAD))
    tip = [at(s["end"] - LEAD), at(end)]
    if not p["click"]:
        return [(s["head"], w)] + tip
    b, slot = s["bump"], s["arm_x"] - ARM_T - SLOT
    return [(s["head"], slot), (s["free"], slot), (s["free"], w), (s["mid"] - FLAT / 2 - b, w), (s["mid"] - FLAT / 2, w + b), (s["mid"] + FLAT / 2, w + b),
            (s["mid"] + FLAT / 2 + b, w), (s["free"] + PAD, w), (s["free"] + PAD, s["arm_x"]), (s["root"], s["arm_x"]), (s["root"], w)] + tip


def groove_profile(p, z, notch_click=None):
    s = shape(p, notch_click)
    w, start, n = s["foot"] + s["room"] - z * SLANT, s["head"] + SHOULDER, s["notch"]
    half = (FLAT + NOTCH_LONG) / 2
    notch = [(s["mid"] - half - n, w), (s["mid"] - half, w + n), (s["mid"] + half, w + n), (s["mid"] + half + n, w)] if n else []
    return [(start, w + FREER), (start + LEAD, w)] + notch + [(s["end"], w)]


def under(points):
    return sum((b[0] - a[0]) * (a[1] + b[1]) / 2 for a, b in zip(points, points[1:]))


def value(points, y):
    for a, b in zip(points, points[1:]):
        if a[0] <= y <= b[0] and b[0] > a[0]:
            return a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0])
    return None


def simpson(f, a, b):
    """Exact for the areas here: they are at most quadratic between a and b."""
    return (b - a) / 6 * (f(a) + 4 * f((a + b) / 2) + f(b))


def rounded(l, w, r):
    return l * w - (4 - pi) * r * r


def head_area(p, deep, t=0.0):
    """The front `deep` of the rounded outline, moved in by t."""
    s = shape(p)
    return (s["outer_w"] - 2 * t) * (deep - t) - (2 - pi / 2) * (s["corner"] - t) ** 2


def lid_area(p, z):
    """Of the lid behind its head, less the arms' slots."""
    slots = 2 * SLOT * ARM_L if p["click"] else 0.0
    return 2 * under(lid_profile(p, z)) - slots


def grip_area(p):
    w = min(GRIP_W, p["inner_w"] - GRIP_SIDE)
    return (w - GRIP_D) * GRIP_D + pi * GRIP_D ** 2 / 4


def volumes(p, notch_click=None):
    s, e, h = shape(p), p["edge"], p["lid_t"]
    outline = lambda t: rounded(s["outer_l"] - 2 * t, s["outer_w"] - 2 * t, s["corner"] - t)
    front = lambda deep: head_area(p, deep) * (h - e) + simpson(lambda t: head_area(p, deep, t), 0, e)
    groove = simpson(lambda z: 2 * under(groove_profile(p, z, notch_click)), 0, h)
    box = outline(0) * (s["top"] - 2 * e) + 2 * simpson(outline, 0, e) - p["inner_l"] * p["inner_w"] * p["inner_h"] - front(s["head"] + SHOULDER) - groove
    plate = simpson(lambda z: lid_area(p, z), 0, CORNER) + simpson(lambda z: lid_area(p, z), CORNER, h)
    return {"Box": box, "Lid": front(s["head"]) + plate - grip_area(p) * p["grip"]}


def sized(p, notch_click=None):
    s, v = shape(p), volumes(p, notch_click)
    return {"Box": (v["Box"], (s["outer_w"], s["outer_l"], s["top"])), "Lid": (v["Lid"], (s["outer_w"], s["end"], p["lid_t"]))}


def bite(p, dx=0.0, dy=0.0, dz=0.0, n=1500):
    """Overlap of the right side of the lid with the wall, after moving the lid by (dx, dy, dz) from closed. In thin slices over the height."""
    total, high = 0.0, p["lid_t"] - dz
    for i in range(n):
        z = (i + 0.5) * high / n                 # in the lid; the wall is dz higher
        lid, groove = [(y + dy, w + dx) for y, w in lid_profile(p, z)], groove_profile(p, z + dz)
        cuts = sorted({y for y, _ in lid + groove if groove[0][0] <= y <= groove[-1][0]})
        for a, b in zip(cuts, cuts[1:]):
            eps = (b - a) * 1e-9
            ends = [(value(lid, y), value(groove, y)) for y in (a + eps, b - eps)]
            if b - a < 1e-9 or any(v is None for e in ends for v in e):
                continue
            u, v = (l - g for l, g in ends)
            total += (b - a) * ((u + v) / 2 if min(u, v) >= 0 else 0.0 if max(u, v) <= 0 else max(u, v) ** 2 / 2 / abs(u - v)) * high / n
    return total


def same_as_gauge(p):
    """The outlines must be joint-gauge's, point for point, apart from the width."""
    g, d = SLIDE.GAUGE, p["gap"] / 2
    shift = shape(p)["foot"] - g.DOVETAIL["width"] / 2
    rail, groove = g.dovetail(0.0, p["lid_t"], CORNER), g.dovetail(d, p["lid_t"] - d)
    pairs = [(lid_side(p, 0), rail[0][0]), (lid_side(p, CORNER), rail[1][0]), (lid_side(p, p["lid_t"]), rail[2][0]),
             (groove_profile(p, 0)[-1][1], groove[0][0]), (groove_profile(p, p["lid_t"])[-1][1], groove[1][0])]
    if any(abs(a - b - shift) > 1e-9 for a, b in pairs):
        raise SystemExit(f"  FAIL  outline differs from joint-gauge: {pairs}, shift {shift}")


# ---- The CAD

def parameters(p, fits):
    extra, most = fits["slide_lid_click"]["notch_extra"]["value"], fits["snap_strain"]["along_layers"]["value"]
    notes = {"inner_l": "Inside length, along the slide (Y).", "inner_w": "Inside width (X).", "inner_h": "Inside height, up to the lid.",
             "wall": "Walls. The grooves are cut into them.", "floor_t": "Floor.", "lid_t": "Lid, and depth of the grooves.",
             "corner_r": "Outside corners. Limited to what the grooves leave room for: see corner.", "edge": "Chamfer around the outside, top and bottom.",
             "grip": "Depth of the thumb recess in the lid. 0 = none.", "gap": "TOTAL play of the lid, half on each side, square to the faces. dovetail_sliding in fits.yaml. Above 0.5, look at strain_percent.",
             "click": "How far the bumps sit behind the notches' edges, on each side. 0 = no bumps, arms or slots. slide_lid_click in fits.yaml."}
    c = [("parameters.add", {"name": k, "expression": f"{p[k]} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k in notes]
    back = f"(wall - {LEDGE} mm)"
    return c + [("parameters.add", {"name": k, "expression": e, "comment": "Worked out: " + note}) for k, e, note in [
        ("outer_l", "inner_l + 2*wall", "outside length"),
        ("outer_w", "inner_w + 2*wall", "outside width"),
        ("rim", "floor_t + inner_h", "height of the ledge the lid lies on"),
        ("top", "rim + lid_t", "height of the closed box"),
        ("room", f"gap*{SIDE:.12f}", "sideways room beside the lid at rest, on each side"),
        ("skin", f"wall - {LEDGE} mm - room", "thickness of the wall beside the foot of the groove"),
        ("corner", f"min(corner_r, skin + {back} - {WALL_MIN} mm + sqrt(2*(skin - {WALL_MIN} mm)*({back} - {WALL_MIN} mm)))", f"corner radius used: leaves {WALL_MIN} beside the grooves' back corners"),
        ("head", f"max(corner + {STRAIGHT} mm, wall)", "length of the lid's full-width front end"),
        ("lid_end", f"wall + inner_l + {LEDGE} mm", "where the lid stops"),
        ("foot", f"inner_w/2 + {LEDGE} mm", "half the lid's widest part"),
        ("arm_x", f"foot - lid_t*{SLANT:.12f}", "half the lid's top"),
        ("bump", f"if(gt(click; 0 mm); room + click*{SQUARE:.12f}; -0.2 mm)", "how far the bumps stick out sideways. Negative = inside the lid"),
        ("notch", f"if(gt(click; 0 mm); (click + {extra} mm)*{SQUARE:.12f}; -0.05 mm)", "how far the notches go into the walls, sideways"),
        ("strain_percent", f"150*{ARM_T} mm*max(bump, 0 mm)/({LEVER} mm)^2", f"most an arm is strained, in %, when the lid lies against one side. Keep it under {most}: snap_strain in fits.yaml"),
        ("slots_z", "if(gt(click; 0 mm); rim; rim + 3*lid_t)", "height of the tools that cut the arms free. Above the lid = no arms"),
    ]]


def rail(out="0 mm"):
    right = [(f"foot - {CORNER} mm + ({out})", "rim"), (f"foot - {CORNER * SLANT:.12f} mm + ({out})", f"rim + {CORNER} mm"), (f"arm_x + ({out})", "top")]
    return right + [(f"-({x})", z) for x, z in reversed(right)]


def groove(out="0 mm"):
    """Goes on 1 mm above the box, so nothing is left there."""
    right = [(f"foot + room + ({out})", "rim"), (f"arm_x + room - {SLANT:.12f} mm + ({out})", "top + 1 mm")]
    return right + [(f"-({x})", z) for x, z in reversed(right)]


def prism(name, outline, start, long, op, body):
    where = {"body_name": body} if op == "new" else {"targets": [body]}
    return SLIDE.section(name, start, outline) + [("solid.extrude", {"sketch": name, "distance": long, "operation": op, "name": f"{name} body", **where})]


def ramp(name, one, y1, two, y2, op, body):
    c = SLIDE.section(f"{name} from", y1, one) + SLIDE.section(f"{name} to", y2, two)
    return c + [("solid.loft", {"sections": [{"sketch": f"{name} from"}, {"sketch": f"{name} to"}], "operation": op, "targets": [body], "name": name})]


def block(name, body, size, corner, op="cut"):
    where = {"body_name": body} if op == "new" else {"targets": [body]}
    return ("solid.box", {"length": size[0], "width": size[1], "height": size[2], "corner": corner, "operation": op, "name": name, **where})


def loop(p, z, front_only=False):
    """A point on every edge around the outside at height z."""
    s = shape(p)
    W, L, r = s["outer_w"] / 2, s["outer_l"], s["corner"]
    k = r * (1 - sqrt(0.5))
    c = [[0, 0, z], [W - k, k, z], [k - W, k, z]]
    if front_only:
        return c + [[W, (r + s["head"]) / 2, z], [-W, (r + s["head"]) / 2, z]]
    return c + [[W, L / 2, z], [-W, L / 2, z], [0, L, z], [W - k, L - k, z], [k - W, L - k, z]]


def bumps(name, op, body, out, half, outline):
    """Outline moved out sideways over 2 x half around the arms' pads, with 45 degree ramps before and after."""
    mid = f"(head + {SLOT + PAD / 2} mm)"
    a, b = f"{mid} - {half} mm", f"{mid} + {half} mm"
    return (ramp(f"{name} ramp in", outline(), f"{a} - abs({out})", outline(out), a, op, body) + prism(f"{name} flat", outline(out), a, f"{2 * half} mm", op, body)
            + ramp(f"{name} ramp out", outline(out), b, outline(), f"{b} + abs({out})", op, body))


def box(p):
    """Body Box."""
    s = shape(p)
    c = [block("Outside", "Box", ("outer_w", "outer_l", "top"), ["-outer_w/2", 0, 0], "new"),
         ("solid.fillet", {"edges": [[x * s["outer_w"] / 2, y, s["top"] / 2] for x in (-1, 1) for y in (0, s["outer_l"])], "radius": "corner", "body": "Box", "name": "Box corners"}),
         ("solid.chamfer", {"edges": loop(p, 0) + loop(p, s["top"]), "distance": "edge", "body": "Box", "name": "Box edges"}),
         block("Room for the head", "Box", ("outer_w + 2 mm", f"head + {SHOULDER + 1} mm", "lid_t + 1 mm"), ["-outer_w/2 - 1 mm", "-1 mm", "rim"])]
    start = f"(head + {SHOULDER} mm)"
    c += prism("Groove", groove(), start, f"lid_end - {start}", "cut", "Box")
    c += ramp("Groove entry", groove(f"{FREER:.12f} mm"), start, groove(), f"{start} + {LEAD} mm", "cut", "Box")
    c += bumps("Notch", "cut", "Box", "notch", (FLAT + NOTCH_LONG) / 2, groove)
    return c + [block("Inside", "Box", ("inner_w", "inner_l", "inner_h + 1 mm"), ["-inner_w/2", "wall", "floor_t"])]


def lid(p, name="Lid", bump="bump"):
    """A lid in place on the box. All names carry the body's name when there are several."""
    s = shape(p)
    W, tag = s["outer_w"] / 2, "" if name == "Lid" else f" {name}"
    n = lambda x: x + tag
    c = [block(n("Head"), name, ("outer_w", "head", "lid_t"), ["-outer_w/2", 0, "rim"], "new"),
         ("solid.fillet", {"edges": [[x * W, 0, s["rim"] + p["lid_t"] / 2] for x in (-1, 1)], "radius": "corner", "body": name, "name": n("Head corners")}),
         ("solid.chamfer", {"edges": loop(p, s["top"], True), "distance": "edge", "body": name, "name": n("Head edges")})]
    c += prism(n("Plate"), rail(), "head - 1 mm", f"lid_end - head + {1 - LEAD} mm", "join", name)
    c += ramp(n("Lid lead-in"), rail(), f"lid_end - {LEAD} mm", rail(f"-{FREER:.12f} mm"), "lid_end", "join", name)
    c.append(("solid.chamfer", {"edges": [[0, s["end"], s["rim"]]], "distance": f"{CORNER} mm", "body": name, "name": n("Tip")}))
    # Cut the arms free, then put the pads with their bumps on them.
    far = f"{ARM_T + SLOT} mm"
    for side in (1, -1):
        x = lambda inner, wide: inner if side > 0 else f"-({inner}) - ({wide})"
        t = f" {'right' if side > 0 else 'left'}"
        for what, inner, wide, y, long in (("Slot beside arm", f"arm_x - {far}", f"{SLOT} mm", "head", f"{SLOT + ARM_L} mm"),
                                           ("Slot before arm", f"arm_x - {far}", f"{far} + 10 mm", "head", f"{SLOT} mm"),
                                           ("Outside of arm", "arm_x", "10 mm", "head", f"{SLOT + ARM_L} mm")):
            c.append(block(n(what + t), name, (wide, long, "lid_t"), [x(inner, wide), y, "slots_z"]))
    pads = n("Pads")
    c += prism(pads, rail(), f"head + {SLOT} mm", f"{PAD} mm", "new", pads)
    c += bumps(n("Bump"), "join", pads, bump, FLAT / 2, rail)
    middle = f"arm_x - {ARM_T / 2} mm"
    c.append(block(n("Between pads"), pads, (f"2*({middle})", f"{PAD + 2} mm", "lid_t + 2 mm"), [f"-({middle})", f"head + {SLOT - 1} mm", "rim - 1 mm"]))
    c.append(("solid.combine", {"target": name, "tools": [pads, f"{pads} (1)"], "operation": "join", "name": n("Join pads")}))
    # The tools start at the recess's floor and reach above the lid: with grip = 0 they only touch it.
    w, y = f"min({GRIP_W} mm, inner_w - {GRIP_SIDE} mm)", "head + 1 mm"
    c.append(block(n("Grip"), name, (f"{w} - {GRIP_D} mm", f"{GRIP_D} mm", "lid_t"), [f"-({w} - {GRIP_D} mm)/2", y, "top - grip"]))
    for side in (1, -1):
        c.append(("solid.cylinder", {"diameter": GRIP_D, "height": "lid_t", "base": [f"{side}*({w} - {GRIP_D} mm)/2", f"{y} + {GRIP_D / 2} mm", "top - grip"],
                                     "operation": "cut", "targets": [name], "name": n(f"Grip end {side}")}))
    return c


def commands(hw, fits):
    global NOTCH_EXTRA
    NOTCH_EXTRA = fits["slide_lid_click"]["notch_extra"]["value"]
    p = defaults(fits)
    same_as_gauge(p)
    return parameters(p, fits) + box(p) + lid(p) + [HIDE]


def change(new, old):
    return [("parameters.change", {"name": k, "expression": f"{v} mm"}) for k, v in new.items() if v != old[k]]


def move(x, y, z, body="Lid"):
    return ("solid.move", {"bodies": [body], "translate": [round(v, 9) for v in (x, y, z)]})


def strain(p):
    return 150 * ARM_T * shape(p)["bump"] / LEVER ** 2


def past_stop(p, d, n=1500):
    """Overlap when the lid is pushed d past the stop."""
    s, total = shape(p), 0.0
    for i in range(n):
        points = [(y + d, w) for y, w in lid_profile(p, (i + 0.5) * p["lid_t"] / n)]
        if points[-1][0] > s["end"]:
            total += 2 * under([(s["end"], value(points, s["end"]))] + [q for q in points if q[0] > s["end"]]) * p["lid_t"] / n
    return total


def pressed(p, d, n=1500):
    """Overlap when the lid is pushed d down into the ledge and the front wall. Only without slots: it then covers the whole inside."""
    return sum(head_area(p, shape(p)["head"]) + lid_area(p, (i + 0.5) * d / n) - p["inner_l"] * p["inner_w"] for i in range(n)) * d / n


def checks(hw, fits):
    d = defaults(fits)
    built = lambda p: commands(hw, fits) + change(p, d)
    touch, both = ("inspect.interference", {}), ("solid.combine", {"target": "Box", "tools": ["Lid"], "operation": "intersect", "name": "What overlaps"})
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    high["click"] = 0.35                         # with the largest gap, more click overstrains the arms: the card has the limit
    tight = {**low, "wall": 3.0, "lid_t": 5.0, "corner_r": 6.0, "edge": 1.0, "grip": 1.0, "gap": 0.5, "click": 0.5}
    loose = {**tight, "gap": high["gap"], "click": high["click"]}
    long = {**low, "inner_l": 240.0, "gap": 0.3, "click": 0.2, "corner_r": 6.0, "grip": 0.5}
    cases = {"low end of every range": low, "high end of every range": high, "without the click": {**d, "click": 0.0},
             "smallest box, thin walls, thickest lid, largest corners and click": tight, "the same with the largest gap": loose, "long, narrow and thin": long,
             "wide and short, thick walls, thin lid, small corners": {**high, "inner_l": 30.0, "inner_h": 5.0, "lid_t": 2.4, "corner_r": 2.0, "gap": 0.1}}
    for what, p in cases.items():
        if strain(p) > fits["snap_strain"]["along_layers"]["value"] or shape(p)["bump"] > SLOT - 0.1:
            raise SystemExit(f"  FAIL  {what}: the arm bends {shape(p)['bump']:.2f} mm, strain {strain(p):.2f} %")
    yield "default size", built(d) + [touch], sized(d)
    for what, p in cases.items():
        yield what, built(p) + [touch], sized(p)

    # Movement and gaps, without the click: arms that bend can't be checked as solid bodies.
    for what, p in (("default", d), ("low ends", low), ("high ends", high), ("smallest with thickest lid", loose)):
        p = {**p, "click": 0.0}
        s, short = shape(p), 0.005
        lift, travel = 1.5 * p["gap"], s["end"] - s["head"] - SHOULDER
        stops = sorted({*(travel * k / 12 for k in range(13)), 0.5, 1.0, travel - 0.5, travel - 1.0, travel + 1.0})
        c, here = [touch], 0.0
        for y in stops[1:]:
            c += [move(0, here - y, 0), touch]
            here = y
        yield f"{what}: the lid slides {travel:.1f} mm, from closed to clear of the box", built(p) + c, None
        yield f"{what}: the back wall stops it", built(p) + [move(0, 0.05, 0), both], {"Box": past_stop(p, 0.05)}
        yield f"{what}: it lies on the ledge all round", built(p) + [move(0, 0, -0.05), both], {"Box": pressed(p, 0.05)}
        for where, y in (("closed", 0.0), ("half open", -round(travel / 2, 3))):
            yield (f"{what}, {where}: lifts {lift:.2f} mm and no more", built(p) + [move(0, y, lift - short), touch, move(0, 0, short + 0.1), both],
                   {n: bite(p, dy=y, dz=lift + 0.1) for n in ("Box", "Box (1)")})
        for side in (-1, 1):
            yield (f"{what}: {s['room']:.3f} mm of room {'right' if side > 0 else 'left'} of the resting lid",
                   built(p) + [move(side * (s["room"] - short), 0, 0), touch, move(side * (short + 0.1), 0, 0), both], {"Box": bite(p, dx=s["room"] + 0.1)})
        # Lifted by half the gap, that half must be on both slanted sides.
        yield (f"{what}: half the gap on each slanted side", built(p) + [move(p["gap"] / 2 * SQUARE - short, 0, p["gap"] / 2), touch, move(-p["gap"] * SQUARE + 2 * short, 0, 0), touch], None)

    for what, p in (("default", d), ("smallest with thickest lid", tight), ("the same with the largest gap", loose)):
        yield f"{what}: the bumps catch behind their notches when the lid is pulled 1 mm", built(p) + [move(0, -1, 0), both], {n: bite(p, dy=-1.0) for n in ("Box", "Box (1)")}
        out = [move(0, -5.5, 0), touch] + [move(0, -4, 0), touch] * 4
        yield f"{what}: the bumps touch nothing once out of the grooves", built(p) + out, None
        # A pin around the groove's back corner, just under the ledge, must be plastic all the way.
        s, r = shape(p), WALL_MIN - 0.005
        pin = ("solid.cylinder", {"diameter": 2 * r, "height": 0.2, "base": [s["foot"] + s["room"], s["end"], s["rim"] - 0.2], "operation": "new", "body_name": "Pin"})
        yield (f"{what}: {WALL_MIN:g} mm of plastic around the grooves' back corners", built(p) + [pin, ("solid.combine", {"target": "Pin", "tools": ["Box"], "operation": "intersect"}), ("solid.remove", {"bodies": ["Lid"]})],
               {"Pin": pi * r * r * 0.2})

    # In use: in a project with its own sizes, with the card's magnets instead of the click.
    p, m = {**d, "inner_l": 60.0, "lid_t": 5.0, "click": 0.0}, other("magnet-pocket")
    preset = next(q for q in m.presets(hw, fits) if q["name"].endswith("open"))
    s, y, post = shape(p), p["wall"] + 5.1, 10.2
    pocket = lambda name, **where: ("component.insert_design", {"path": "../magnet-pocket/part.sc", "configuration": preset["name"], "name": name, "parameters": {"push": "0 mm"}, "translate": [0, y, s["rim"]], **where})
    c = [("component.insert_design", {"path": "part.sc", "name": "My box", "parameters": {k: f"{p[k]} mm" for k in ("inner_l", "lid_t", "click")}}),
         ("solid.box", {"length": post, "width": post, "height": p["inner_h"], "corner": [-post / 2, p["wall"], p["floor_t"]], "operation": "join", "targets": ["Box"]}),
         pocket("In box"), pocket("In lid", axis=[1, 0, 0], angle="180 deg"),
         ("solid.combine", {"target": "Box", "tools": ["Cut"], "operation": "cut"}), ("solid.combine", {"target": "Lid", "tools": ["Cut (2)"], "operation": "cut"}), touch]
    v, hole = volumes(p), m.volume({**preset, "push": 0.0})
    yield "in a project, held shut by two magnets", c, {"Box": v["Box"] + post * post * p["inner_h"] - hole, "Lid": v["Lid"] - hole}

    c, want = test(hw, fits, labels=False)
    yield "test print before the labels", c, want


def test(hw, fits, labels=True):
    """The smallest box, very low, with a lid for each click. All as they lie on the bed."""
    p = {**defaults(fits), **TEST_SIZE}
    p["click"] = max(TEST_CLICKS)
    s = shape(p)
    places = [(s["outer_w"] + 6, 0), (0, -s["outer_l"] - 6), (s["outer_w"] + 6, -s["outer_l"] - 6)]
    c, want = parameters(p, fits) + box(p), {"Box": sized(p)["Box"]}
    for i, click in enumerate(TEST_CLICKS):
        name, (x, y) = f"Lid {click:g}", places[i]
        c += lid(p, name, f"(room + {click * SQUARE:.12f} mm)")
        c.append(move(x, y, -s["rim"], name))
        want[name] = sized({**p, "click": click})["Lid"]
        if labels:
            c += [("sketch.create", {"plane": "XY", "offset": p["lid_t"], "name": f"Label {click:g}"}),
                  ("sketch.text", {"text": f"{click:g}", "at": [x, y + 24], "height": 6, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
                  ("sketch.finish", {}),
                  ("solid.extrude", {"sketch": f"Label {click:g}", "distance": -0.6, "operation": "cut", "targets": [name], "name": f"Engrave {click:g}"})]
    return c + [HIDE], want


def printable(hw, fits):
    return test(hw, fits)[0], None


def assembled(hw, fits):
    """The default box, lid partly open. Beside it the same box closed and cut across behind the arms, to show the lid in its grooves."""
    p = defaults(fits)
    s = shape(p)
    away, half = s["outer_w"] + 25, s["outer_l"] / 2
    block_at = lambda body: block(f"Cut open {body}", body, (s["outer_w"] + 2, half + 1, s["top"] + 2), [away - s["outer_w"] / 2 - 1, -1, -1])
    return commands(hw, fits) + [move(0, -35, 0), ("component.insert_design", {"path": "part.sc", "name": "Closed", "translate": [away, 0, 0]}),
                                 block_at("Box (2)"), block_at("Lid (2)"), ("inspect.interference", {})]


def loads(hw, fits):
    """For tools/strength.py."""
    p = defaults(fits)
    s = shape(p)
    mid = p["wall"] + p["inner_l"] / 2
    return [{"name": "Lid pressed in the middle", "note": f"A 20 mm wide spot in the middle of the closed lid is pressed down, on a box {p['inner_l']:g} x {p['inner_w']:g} mm inside. A larger box holds less.",
             "commands": commands(hw, fits), "remove": ["Box"], "force": (0, 0, -1), "pull": False, "up": {"lid flat": (0, 0, 1)}, "mesh": 1.2,
             "held": lambda x, y, z, a, b, c: (c < -0.9) & (z < s["rim"] + 0.01) & (abs(x) > p["inner_w"] / 2 + 0.3),
             "push": lambda x, y, z, a, b, c: (z > s["top"] - 0.01) & (x * x + (y - mid) ** 2 < 100), "look": (0.6, -1, 0.8)},
            {"name": "Box lifted by its lid", "note": "The lid pulls up on the grooves, evenly along both sides. The box's underside is held.",
             "commands": commands(hw, fits), "remove": ["Lid"], "force": (0, 0, 1), "square": True, "up": {"box upright": (0, 0, 1)}, "mesh": 1.3,
             "held": lambda x, y, z, a, b, c: z < 0.01, "push": lambda x, y, z, a, b, c: (z > s["rim"] + 0.01) & (c < -0.1) & (abs(a) > 0.5), "look": (0.6, -1, 0.8)}]
