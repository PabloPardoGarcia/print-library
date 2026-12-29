"""Rectangular box with a lid on a pin hinge at the back and a snap latch at the front. Made from pin-hinge and snap-latch.

A linked part's sizes can't follow a parameter, only its position can. So the hinge, the latch and the lid's thickness
are fixed and the box changes round them. part.sc has one hinge, part-2-hinges.sc has two, for long boxes.

Origin: the centre of the underside. The latch faces -Y, the hinge +Y. The lid is closed and turns about the hinge's axis.
Lip: four straight ribs under the lid that stop before the corners. The front one leans back, because the lid's arc
carries its lower edge forwards, towards the wall.
"""
import importlib.util
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path

USES = ["pin-hinge", "snap-latch"]
DEFAULT, TWO = "1-hinge", "2-hinges"
LID_T, OPEN = 4.0, 110.0                         # fixed: both linked parts are inserted for this lid and this stop
SIZE = {"inner_l": 80.0, "inner_w": 50.0, "inner_h": 30.0, "wall": 2.4, "corner_r": 4.0, "lip": 2.0, "lip_t": 2.4, "lip_lead": 0.4}    # and lip_gap, from fits.yaml
RANGES = {"inner_l": (55.0, 240.0), "inner_w": (25.0, 230.0), "inner_h": (10.0, 200.0), "wall": (1.8, 3.5), "corner_r": (3.0, 6.0),
          "lip": (0.0, 5.0), "lip_t": (2.0, 3.5), "lip_gap": (0.05, 0.3), "lip_lead": (0.2, 0.8)}
TWO_FROM = 120.0                                 # shortest inside length with two hinges: the second pin goes in between them
WARNINGS = {"Lid lip": "with lip = 0 the ribs lie inside the lid and add nothing, which is what 0 means"}
OVERHANG = (13.7, "from snap-latch: the hook's holding face and the roof of its pocket, a bridge of 8.5 mm. Not printed yet")
MIN_GAP = 3.0                                    # between the loose pieces on the bed
INSIDE_R = 0.6                                   # least radius of the inside corners
EDGE = 0.5                                       # flat front left beside the latch's root block, before the corner rounds off
TEST_SIZE = {"inner_l": 55.0, "inner_w": 25.0, "inner_h": 10.0}
LOOK = ("inspect.interference", {})


def other(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


HINGE, LATCH = other("pin-hinge"), other("snap-latch")


def defaults(fits):
    return {**SIZE, "lip_gap": fits["lid_lip_gap"]["screw-box"]["value"]}


def variants(hw):
    return [DEFAULT, TWO]


def linked(fits):
    """Sizes of the hinge and the latch: their own defaults, so their test prints count for this box too."""
    return {**HINGE.defaults(fits), "lid_t": LID_T, "open_angle": OPEN}, {**LATCH.defaults(fits), "lid_t": LID_T}


def commands(hw, fits, variant=DEFAULT):
    s, (h, a) = defaults(fits), linked(fits)
    k, n = LATCH.shape(a), 2 if variant == TWO else 1
    notes = {"inner_l": "Inside length (X), along the hinge." + (f" With two hinges at least {TWO_FROM:g}." if n == 2 else ""), "inner_w": "Inside width (Y), from hinge to latch.",
             "inner_h": "Inside height.", "wall": "Wall and floor thickness.", "corner_r": "Outside corner radius.",
             "lip": "How far the lid's lip reaches into the box. 0 = flat lid without a lip.", "lip_t": "Lip thickness.",
             "lip_gap": "Lip to wall, EACH SIDE. lid_lip_gap in fits.yaml. Keep it under 0.25, half the latch's play, or the lip no longer positions the lid.",
             "lip_lead": "Chamfer that guides the lip in."}
    low = lambda q: TWO_FROM if n == 2 and q == "inner_l" else RANGES[q][0]
    c = [("parameters.add", {"name": q, "expression": f"{max(s[q], low(q))} mm", "comment": "{} Range {:g} to {:g}".format(notes[q], low(q), RANGES[q][1])}) for q in notes]
    c += [("parameters.add", {"name": q, "expression": e, "comment": note}) for q, e, note in [
        ("lid_t", f"{LID_T} mm", "FIXED, don't change: the linked hinge and latch are made for this lid thickness"),
        ("outer_l", "inner_l + 2*wall", "Worked out"),
        ("outer_w", "inner_w + 2*wall", "Worked out"),
        ("rim", "wall + inner_h", "Worked out: height of the box without its lid"),
        ("rib_end", "corner_r + lip_t", "Worked out: the lip's ribs stop this far before the next wall"),
        ("lean", "(lip + 1 mm)/(2*(inner_w + wall))", "Worked out: how much the front rib leans back per mm, to clear the wall as the lid turns"),
        ("latch_x", f"max(0 mm, {a['root_w'] - k['root_x'] + EDGE} mm + corner_r - outer_l/2)", "Worked out: middle of the hook. Off centre in a short box, to keep the arm's root off the rounded corner")]]
    L, W, rim = outside({**s, "inner_l": max(s["inner_l"], low("inner_l"))})

    def block(name, l, w, z, tall, r, il, iw):
        """A box centred on Z with rounded upright edges. il and iw are its size now, to find those edges."""
        return [("solid.box", {"length": l, "width": w, "height": tall, "corner": [f"-({l})/2", f"-({w})/2", z], "operation": "new", "name": name, "body_name": name}),
                ("solid.fillet", {"edges": [[x * il / 2, y * iw / 2, (rim + 1) if name == "Lid" else rim - 5] for x in (-1, 1) for y in (-1, 1)], "radius": r, "body": name, "name": f"{name} corners"})]
    c += block("Box", "outer_l", "outer_w", 0, "rim", "corner_r", L, W)
    c += block("Cavity", "inner_l", "inner_w", "wall", "inner_h", f"max(corner_r - wall, {INSIDE_R} mm)", L - 2 * s["wall"], W - 2 * s["wall"])
    c += [("solid.combine", {"target": "Box", "tools": ["Cavity"], "operation": "cut", "name": "Hollow"})]
    c += block("Lid", "outer_l", "outer_w", "rim", "lid_t", "corner_r", L, W)
    # Each rib is a profile (inwards from the wall, up) drawn 5 and 10 mm from the sketch's origin, so nothing crosses 0.
    along = {q: f"{q}/2 - rib_end" for q in ("inner_l", "inner_w")}
    ribs = {"front": ([f"-({along['inner_l']})", "-inner_w/2 - 5 mm"], [0, 1, 0], "inner_l"), "back": ([along["inner_l"], "inner_w/2 + 5 mm"], [0, -1, 0], "inner_l"),
            "right": (["inner_l/2 + 5 mm", f"-({along['inner_w']})"], [-1, 0, 0], "inner_w"), "left": (["-inner_l/2 - 5 mm", along["inner_w"]], [1, 0, 0], "inner_w")}
    for name, (at, inwards, q) in ribs.items():
        lean = "lean" if name == "front" else "0*lean"
        face = f"5 mm + lip_gap + {lean}*(lip - lip_lead)"
        c += [("sketch.create", {"plane": {"origin": [*at, "rim - lip - 10 mm"], "x_dir": inwards, "y_dir": [0, 0, 1]}, "name": f"Rib {name} outline"}),
              ("sketch.line", {"points": [[f"5 mm + lip_gap - {lean}*lid_t/2", "10 mm + lip + lid_t/2"], [face, "10 mm + lip_lead"], [f"{face} + lip_lead", "10 mm + 0*lip"],
                                          ["5 mm + lip_gap + lip_t", "10 mm + 0*lip"], ["5 mm + lip_gap + lip_t", "10 mm + lip + lid_t/2"]], "closed": True}),
              ("sketch.finish", {}),
              ("solid.extrude", {"sketch": f"Rib {name} outline", "distance": f"{q} - 2*rib_end", "operation": "new", "body_name": f"Rib {name}", "name": f"Rib {name}"})]
    c.append(("solid.combine", {"target": "Lid", "tools": [f"Rib {r}" for r in ribs], "operation": "join", "name": "Lid lip"}))
    # Hinge: its +X points into the box (-Y here), its Y runs along X. Latch: its Y points up, its Z out of the front (-Y).
    for i in range(n):
        c.append(("component.insert_design", {"path": "../pin-hinge/part.sc", "name": f"Hinge {i + 1}", "parameters": HINGE.given(h),
                                              "matrix": [0, 1, 0, ["0*outer_l", "-outer_l/4", "outer_l/4"][i + n - 1], -1, 0, 0, "outer_w/2", 0, 0, 1, "rim"]}))
    c.append(("component.insert_design", {"path": "../snap-latch/part.sc", "name": "Latch", "parameters": LATCH.units(a), "matrix": [1, 0, 0, "latch_x", 0, 0, -1, "-outer_w/2", 0, 1, 0, "rim"]}))
    # SolidCraft pins the first linked part in place; unpinned, it follows the box's size like the others.
    c.append(("occurrence.ground", {"occurrence": "Hinge 1:1", "grounded": False}))
    # Side A of the hinge belongs to the box, side A of the latch to the lid.
    nth = lambda b, i: b if i == 0 else f"{b} ({i + 1})"
    for kind, op in (("Add", "join"), ("Cut", "cut")):
        for body, mine, latch in (("Box", "A", "B"), ("Lid", "B", "A")):
            c.append(("solid.combine", {"target": body, "tools": [nth(kind + mine, i) for i in range(n)] + [nth(kind + latch, n)], "operation": op, "name": f"{body}: {'add' if op == 'join' else 'cut'} hinge and latch"}))
    return c


# Expected sizes, worked out without the CAD

def outside(s):
    return s["inner_l"] + 2 * s["wall"], s["inner_w"] + 2 * s["wall"], s["wall"] + s["inner_h"]


def rounded(l, w, r):
    return l * w - (4 - pi) * r * r


def clip(poly, a, b, c):
    """The part of a convex polygon where a*x + b*y <= c."""
    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        d, e = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if d <= 0:
            out.append(p)
        if d * e < 0:
            out.append(tuple(m + (o - m) * d / (d - e) for m, o in zip(p, q)))
    return out


def size_of(poly):
    return abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1]))) / 2


def rib(s, front):
    """Profile of a rib below the lid: (inwards from the wall, up from the rim)."""
    lean = (s["lip"] + 1) / (2 * (s["inner_w"] + s["wall"])) if front else 0.0
    face, back, mid = s["lip_gap"] + lean * (s["lip"] - s["lip_lead"]), s["lip_gap"] + s["lip_t"], LID_T / 2
    return clip([(s["lip_gap"] - lean * mid, mid), (face, s["lip_lead"] - s["lip"]), (face + s["lip_lead"], -s["lip"]), (back, -s["lip"]), (back, mid)], 0, 1, 0)


def rib_l(s, q):
    return s[q] - 2 * (s["corner_r"] + s["lip_t"])


def latch_x(s, fits):
    a = linked(fits)[1]
    return max(0.0, a["root_w"] - LATCH.shape(a)["root_x"] + EDGE + s["corner_r"] - outside(s)[0] / 2)


def hinges_x(s, n):
    return [0.0] if n == 1 else [-outside(s)[0] / 4, outside(s)[0] / 4]


def catch_volume(a):
    k = LATCH.shape(a)
    return LATCH.volumes(a)["AddB"][0] - (a["hook_w"] + a["gap"]) * (k["deep"] - a["bar"]) * a["hook"]


def knuckles(h):
    """Volume of the wall's and the lid's knuckles, with their holes."""
    q, (A, B), (ha, hb) = HINGE.shape(h), HINGE.profiles(h), HINGE.holes(h)
    few = (q["n"] - 1) // 2
    return HINGE.area(A) * (few + 1) * q["l"] - ha, HINGE.area(B) * few * q["l"] - hb


def pins(h, n):
    return {("Pin", "Pin (2)")[i]: HINGE.pin_volume(h) for i in range(n)}


def expected(fits, s, n=1):
    h, a = linked(fits)
    L, W, rim = outside(s)
    q, k, (ka, kb) = HINGE.shape(h), LATCH.shape(a), knuckles(h)
    ri = max(s["corner_r"] - s["wall"], INSIDE_R)
    plate = rounded(L, W, s["corner_r"])
    lip = sum(2 * size_of(rib(s, False)) * rib_l(s, "inner_w") if side else (size_of(rib(s, True)) + size_of(rib(s, False))) * rib_l(s, "inner_l") for side in (0, 1)) if s["lip"] else 0.0
    out = q["c"] + max(q["r"], -min(x for x, _ in q["stop"]))
    up = max(q["r"], max(z for _, z in q["stop"])) - q["h"]
    return {"Box": (plate * rim - rounded(s["inner_l"], s["inner_w"], ri) * s["inner_h"] + n * ka + catch_volume(a), (L, W + out + a["pad"], rim + up)),
            "Lid": (plate * LID_T + lip + n * kb + LATCH.volumes(a)["AddA"][0], (L, W + q["c"] + q["r"] + a["finger"] + a["arm_t"] / sqrt(2), LID_T + max(k["drop"], s["lip"]))),
            **pins(h, n)}


def change(new, old):
    return [("parameters.change", {"name": k, "expression": f"{v} mm"}) for k, v in new.items() if v != old[k]]


def built(hw, fits, s, n=1):
    start = defaults(fits)
    if n == 2:
        start["inner_l"] = max(start["inner_l"], TWO_FROM)
    return commands(hw, fits, TWO if n == 2 else DEFAULT) + change(s, start)


def axis(fits, s):
    q, (_, W, rim) = HINGE.shape(linked(fits)[0]), outside(s)
    return [0, W / 2 + q["c"], rim - q["h"]]


def turn(fits, s, angle, bodies=("Lid",)):
    """Open the lid further by this many degrees."""
    return ("solid.move", {"bodies": list(bodies), "axis": [1, 0, 0], "origin": axis(fits, s), "angle": f"{-angle} deg"})


def move(body, x=0.0, y=0.0, z=0.0):
    return ("solid.move", {"bodies": [body], "translate": [round(x, 6), round(y, 6), round(z, 6)]})


def cube(name, lo, hi, op="new", body=None):
    where = {"body_name": name} if op == "new" else {"targets": [body]}
    return ("solid.box", {"length": hi[0] - lo[0], "width": hi[1] - lo[1], "height": hi[2] - lo[2], "corner": list(lo), "operation": op, "name": name, **where})


def hook_in_catch(fits, s, angle):
    """Area the hook shares with the catch above the pocket when the unbent lid is open this far. Seen from the side:
    (out of the front, up from the rim)."""
    a = linked(fits)[1]
    k, (_, y, z), (_, W, rim), t = LATCH.shape(a), axis(fits, s), outside(s), radians(angle)
    top, tip = -a["bar"] - a["gap"], k["inner"] - a["hook"]
    hook = [(k["inner"] + a["arm_t"] / 2, top), (tip, top), (tip, top - LATCH.LAND), (k["inner"], -k["low"]), (k["inner"] + a["arm_t"] / 2, -k["low"])]
    far, up = y + W / 2, z - rim                 # the axis is this far behind the front and above the rim
    p = [((x + far) * cos(t) - (v - up) * sin(t) - far, (x + far) * sin(t) + (v - up) * cos(t) + up) for x, v in hook]
    for side in ((1, 0, a["pad"]), (-1, 0, 0), (0, 1, 0), (0, -1, a["bar"])):
        p = clip(p, *side) if p else p
    return size_of(p) if p else 0.0


def first_touch(fits, s):
    """Angle at which the closed latch stops the lid."""
    lo, hi = 0.0, 3.0
    while not hook_in_catch(fits, s, hi) > 0:
        hi /= 2
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if hook_in_catch(fits, s, mid) > 0 else (mid, hi)
    return hi


def clear_angle(fits, s):
    """Angle from which the whole hook is above the rim."""
    a = linked(fits)[1]
    k, (_, y, z), (_, W, rim) = LATCH.shape(a), axis(fits, s), outside(s)
    d, v = y + W / 2 + k["inner"] - a["hook"], k["low"] + z - rim
    return degrees(atan2(v, d) + asin((z - rim) / hypot(d, v))) + 0.5


def swing_bent(fits, s, n):
    """Open the lid with its arm bent: the arm is a second copy of the latch, turned about its root by `bend`, and the lid loses its own."""
    a = linked(fits)[1]
    k, x, (L, W, rim) = LATCH.shape(a), latch_x(s, fits), outside(s)
    at = [x + k["bend_x"], -W / 2 - k["inner"], 0]
    c = [cube("Without arm", (x + k["bend_x"], -W / 2 - 40, 0), (x + 60, -W / 2, rim + 20), "cut", "Lid"),
         ("component.insert_design", {"path": "../snap-latch/part.sc", "name": "Bent", "parameters": LATCH.units(a), "matrix": [1, 0, 0, x, 0, 0, -1, -W / 2, 0, 1, 0, rim]}),
         ("solid.remove", {"bodies": ["CutA", "AddB", "CutB"]}),
         cube("Without root", (x - 60, -W / 2 - 40, 0), (x + k["bend_x"], -W / 2 + 5, rim + 20), "cut", "AddA"),
         ("solid.move", {"bodies": ["AddA"], "axis": [0, 0, 1], "origin": at, "angle": f"{-degrees(asin(a['hook'] / a['arm_l']))} deg"})]
    look = ("inspect.interference", {"bodies": ["Lid", "AddA"], "against": ["Box", *pins(linked(fits)[0], n)]})
    past = clear_angle(fits, s)
    steps = [past / 16] * 16 + [(OPEN - past) / 12] * 12
    return c + [look] + [v for d in steps for v in (turn(fits, s, d, ("Lid", "AddA")), look)]


def checks(hw, fits):
    d, (h, a) = defaults(fits), linked(fits)
    q, k = HINGE.shape(h), LATCH.shape(a)
    low, high = ({p: v[i] for p, v in RANGES.items()} for i in (0, 1))
    tight = {**low, "corner_r": 6.0, "lip": 5.0, "lip_lead": 0.2}       # shortest arc, deepest lip, least gap and lead-in, least flat front
    cases = {"default size": (d, 1), "smallest box with the deepest lip": (tight, 1), "largest": (high, 1),
             "long and narrow": ({**d, "inner_l": 240.0, "inner_w": 25.0, "lip": 5.0}, 1), "short and deep": ({**d, "inner_l": 55.0, "inner_w": 230.0}, 1),
             "two hinges, shortest and narrow": ({**d, "inner_l": TWO_FROM, "inner_w": 25.0}, 2), "two hinges, largest": (high, 2)}
    flat = outside(tight)[0] / 2 - tight["corner_r"]
    x = latch_x(tight, fits)
    assert x + k["catch_w"] / 2 <= flat and x + k["root_x"] - a["root_w"] >= -flat and h["width"] / 2 <= flat, "hinge or latch runs onto a rounded corner"
    assert q["h"] - q["foot"] <= RANGES["wall"][0] + RANGES["inner_h"][0], "the hinge reaches below the lowest box"
    assert d["lip_gap"] < a["gap"] / 2 and d["lip_gap"] < (h["pin_snug"] + h["pin_sliding"]) / 2, "the hinge or latch would position the lid, not the lip"

    sizes = {**{f"{w}, volumes and outside sizes": v for w, v in cases.items()}, "low end of every range": (low, 1), "lip = 0 is a flat lid": ({**d, "lip": 0.0}, 1),
             "thick wall, small corners": ({**d, "wall": 3.5, "corner_r": 3.0}, 1), "lip shallower than its lead-in": ({**d, "lip": 0.5, "lip_lead": 0.8}, 1)}
    for what, (s, n) in sizes.items():
        yield what, built(hw, fits, s, n) + [LOOK], expected(fits, s, n)

    for file, what, n in (("part.sc", "short and deep", 1), (f"part-{TWO}.sc", "two hinges, largest", 2)):
        s = cases[what][0]
        yield f"{file} inserted in a project with new sizes", [("component.insert_design", {"path": file, "name": "Case", "parameters": {k2: f"{v} mm" for k2, v in s.items()}, "matrix": [0, -1, 0, 7, 1, 0, 0, 5, 0, 0, 1, 3]}), LOOK], {
            b: (v[0], (v[1][1], v[1][0], v[1][2])) if isinstance(v, tuple) else v for b, v in expected(fits, s, n).items()}

    for what, (s, n) in cases.items():
        c, (L, W, rim), x, own = built(hw, fits, s, n), outside(s), latch_x(s, fits), pins(h, n)
        # Positions: only what lies inside blocks at the calculated places is left.
        ka, foot = knuckles(h)[0], q["h"] - q["foot"]      # with 1 mm of the wall, so the knuckles stay one body
        far = q["c"] + max(q["r"], -min(v for v, _ in q["stop"]))
        spots = [(at - h["width"] / 2, at + h["width"] / 2) for at in hinges_x(s, n)]
        # Tools first, so each keeps its own name. The box keeps its catch, the lid its knuckles.
        c2 = c + [cube("At catch", (x - k["catch_w"] / 2, -W / 2 - a["pad"], rim - k["deep"] - LATCH.FLOOR - a["pad"]), (x + k["catch_w"] / 2, -W / 2, rim)),
                  ("solid.combine", {"target": "Box", "tools": ["At catch"], "operation": "intersect"})]
        yield f"{what}: the catch is where it should be", c2 + [("solid.remove", {"bodies": ["Lid", *own]})], {"Box": catch_volume(a)}
        for i, (x0, x1) in enumerate(spots):
            pin = list(own)[i]
            y, z = axis(fits, s)[1:]
            c2 = c + [cube("At hinge", (x0, W / 2 - 1, rim - foot), (x1, W / 2 + far, rim + 20)), ("solid.combine", {"target": "Box", "tools": ["At hinge"], "operation": "intersect"}),
                      cube("At pin", (x0 + HINGE.SHORT, y - h["pin_d"] / 2, z - h["pin_d"] / 2 * sqrt(0.5)), (x1 - h["end_wall"], y + h["pin_d"] / 2, z + h["pin_d"] / 2)),
                      ("solid.combine", {"target": pin, "tools": ["At pin"], "operation": "intersect"}), ("solid.remove", {"bodies": ["Lid"] + [p for p in own if p != pin]})]
            yield f"{what}: hinge {i + 1} and its pin are where they should be", c2, {"Box": ka + h["width"] * foot, pin: own[pin]}

        yield f"{what}: opens to {OPEN:g} degrees with the arm bent past the catch", c + swing_bent(fits, s, n), None
        past = clear_angle(fits, s)
        yield f"{what}: the arm springs back once it is out", c + [v for t in [past] + [(OPEN - past) / 8] * 8 for v in (turn(fits, s, t), LOOK)], expected_volumes(fits, s, n)
        over = 3.0
        bite = HINGE.area(HINGE.turned(HINGE.profiles(h)[0], -OPEN - over), q["h"], q["r"], q["c"]) * q["l"]
        stops = n * ((q["n"] - 1) // 2 + 1)
        yield f"{what}: {over:g} degrees further it hits the stop", c + [turn(fits, s, OPEN + over), ("solid.combine", {"target": "Box", "tools": ["Lid"], "operation": "intersect"})], {
            **{f"Box ({i})" if i else "Box": bite for i in range(stops)}, **own}
        touch = first_touch(fits, s)
        pull = touch + degrees(0.5 / (W + q["c"]))
        yield f"{what}: free up to {touch:.2f} degrees, where the latch stops it", c + [turn(fits, s, 0.97 * touch), LOOK], None
        yield f"{what}: pulled half a mm further, the hook is held", c + [turn(fits, s, pull), ("solid.combine", {"target": "Lid", "tools": ["Box"], "operation": "intersect"})], {
            "Lid": hook_in_catch(fits, s, pull) * a["hook_w"], **own}
        for name, dx, dy in (("front", 0, -1), ("back", 0, 1), ("left", -1, 0), ("right", 1, 0)):
            go, bit = s["lip_gap"], 0.04         # less than the play of latch and pin, so only the lip touches
            if go + bit > 0.195:
                continue
            deep = size_of(clip([(u - go - bit, v) for u, v in rib(s, name == "front")], 1, 0, 0)) * rib_l(s, "inner_w" if dx else "inner_l")
            yield f"{what}: the lip stops the lid after {go:g} mm to the {name}", c + [move("Lid", dx * (go - 0.005), dy * (go - 0.005)), LOOK, move("Lid", dx * (bit + 0.005), dy * (bit + 0.005)),
                                                                                       ("solid.combine", {"target": "Lid", "tools": ["Box"], "operation": "intersect"})], {"Lid": deep, **own}
        run = h["width"] + 2
        yield f"{what}: pins go in from the left", c + [v for p in own for v in [move(p, -run), LOOK] + [w for _ in range(16) for w in (move(p, run / 16), LOOK)]], expected_volumes(fits, s, n)


def expected_volumes(fits, s, n):
    """Without the outside sizes, which change as the lid turns."""
    return {b: v[0] if isinstance(v, tuple) else v for b, v in expected(fits, s, n).items()}


def printable(hw, fits):
    """The smallest box, its lid beside it on its outside face, and the pin on its flat."""
    s, (h, _) = {**defaults(fits), **TEST_SIZE}, linked(fits)
    L, W, rim = outside(s)
    c = built(hw, fits, s) + [("solid.move", {"bodies": ["Lid"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg"}), move("Lid", L + 8, 0, rim + LID_T)]
    _, y, z = axis(fits, s)
    return c + [move("Pin", 0, -W / 2 - 12 - y, h["pin_d"] / 2 * sqrt(0.5) - z)], expected_volumes(fits, s, 1)


def assembled(hw, fits):
    """The default box, partly open, turned to show the hinge as well as the latch."""
    s = defaults(fits)
    return commands(hw, fits) + [turn(fits, s, 75), ("solid.move", {"bodies": ["Box", "Lid", "Pin"], "axis": [0, 0, 1], "origin": [0, 0, 0], "angle": "-25 deg"})]
