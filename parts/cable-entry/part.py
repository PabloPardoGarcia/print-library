"""Notch in a box wall for a round cable, with a saddle inside that a cable tie straps it to. Add and Cut.

The origin is on the wall's inside face, on the cable's axis. +Z points into the box and +Y up, to the open rim.
"""
import importlib.util
from math import cos, pi, radians, sin
from pathlib import Path

USES = ["screw-box"]                             # only for the checks and the simulation: the entry in a real box

RANGES = {"cable_d": (3.0, 10.0), "wall": (1.6, 6.0), "tie_w": (2.4, 5.0), "tie_t": (0.8, 2.0), "cover": (2.0, 20.0), "edge_r": (0.4, 1.5),
          "tongue": (1.6, 5.0), "back": (1.6, 6.0), "post": (1.6, 5.0), "above": (0.5, 5.0), "cable_gap": (0.0, 1.0), "tie_gap": (0.3, 1.0)}
OVERHANG = (50.0, "roof of the tie slot, a bridge as long as the tie is wide")
# No MIN_WALL: it would measure the points of the engraved digits. The thinnest plastic of the part itself is SIDE.
SIDE, PAST = 1.0, 1.0                            # plastic beside the cradle's rounded end; how far Cut runs on past each rounded edge
# The rounded edges are four flats per quarter circle, at most 0.02 x edge_r off a true round.
ROUND = [radians(a) for a in (0, 22.5, 45, 67.5, 90)]


def defaults(fits):
    f = fits["cable_entry"]
    return {"cable_d": 5.0, "wall": 2.4, "tie_w": 3.5, "tie_t": 1.3, "cover": 3.5, "edge_r": 1.0, "tongue": 2.4, "back": 2.0, "post": 2.4,
            "above": 1.0, "cable_gap": f["notch_extra"]["value"], "tie_gap": f["tie_slot_extra"]["value"]}


def shape(p):
    r, sw, sh = (p["cable_d"] + p["cable_gap"]) / 2, p["tie_w"] + p["tie_gap"], p["tie_t"] + p["tie_gap"]
    long = p["back"] + sw + p["post"]
    return {"r": r, "sw": sw, "sh": sh, "long": long, "w": 2 * (r + p["edge_r"] + SIDE), "front": r + p["tongue"] + sh, "rim": p["cable_d"] / 2 + p["cover"],
            "below": r + p["tongue"] + sh + long}


def outline(p):
    """Radius of the notch along Z, as (z, r) points from the outside in."""
    s, e = shape(p), p["edge_r"]
    outside = [(-p["wall"] + e * (1 - cos(t)), s["r"] + e * (1 - sin(t))) for t in ROUND]
    inside = [(s["long"] - e * (1 - cos(t)), s["r"] + e * (1 - sin(t))) for t in reversed(ROUND)]
    return [(-p["wall"] - PAST, s["r"] + e), *outside, *inside, (s["long"] + PAST, s["r"] + e)]


def notch(p, top, start, end):
    """Volume of the notch from z = start to end: half a cone with a straight-sided part of height top above it."""
    return sum((b - a) * (pi * (q * q + q * r + r * r) / 6 + (q + r) * top) for (a, q), (b, r) in zip(outline(p), outline(p)[1:]) if a >= start - 1e-9 and b <= end + 1e-9)


def expected(p):
    """{body: (volume, size)} worked out from plane geometry."""
    s, e = shape(p), p["edge_r"]
    top, big, ends = s["rim"] + p["above"], s["r"] + e, (-p["wall"] - PAST, s["long"] + PAST)
    add = s["w"] * (s["long"] * s["front"] + s["long"] ** 2 / 2 - s["sw"] * s["sh"])
    return {"Add": (add, (s["w"], s["front"] + s["long"], s["long"])), "Cut": (notch(p, top, *ends), (2 * big, top + big, ends[1] - ends[0]))}


def used(p):
    """What one entry adds to the volume of a wall."""
    s = shape(p)
    flat = lambda top: pi * s["r"] ** 2 / 2 + 2 * s["r"] * top    # area of the notch between its rounded edges
    e, m, long = p["edge_r"], p["wall"], s["long"]
    through = notch(p, s["rim"], -m, e - m) + (m - e) * flat(s["rim"])
    cradle = notch(p, 0.0, long - e, long) + (long - e) * flat(0.0)
    return expected(p)["Add"][0] - cradle - through


def commands(hw, fits):
    d = defaults(fits)
    notes = {"cable_d": "Cable diameter. Measure it", "wall": "Thickness of the wall it goes through", "tie_w": "Cable tie width. Measure it",
             "tie_t": "Cable tie thickness. Measure it", "cover": "From the top of the cable to the rim of the wall. Room for the tie: more than its thickness plus the lid's lip", "edge_r": "Rounding where the cable can bend: outside, and at the end of the saddle. Less than wall, tongue and post",
             "tongue": "Plastic between the cable and the tie slot", "back": "From the wall to the tie slot. This is what a pull on the cable pushes against", "post": "Plastic past the tie slot",
             "above": "How far the notch is cut past the rim", "cable_gap": "Notch width = cable plus this. From fits.yaml", "tie_gap": "Tie slot = tie plus this, both ways. From fits.yaml"}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{}. Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
        ("notch_r", "(cable_d + cable_gap)/2", "radius of the notch's round bottom"),
        ("slot_w", "tie_w + tie_gap", "tie slot along the cable"), ("slot_h", "tie_t + tie_gap", "tie slot height"),
        ("saddle_l", "back + slot_w + post", "how far the saddle reaches into the box"),
        ("saddle_w", f"2*(notch_r + edge_r + {SIDE} mm)", "saddle width"),
        ("rim", "cable_d/2 + cover", "from the cable's axis up to the rim of the wall. Place the origin this far below the rim"),
        ("roof", "notch_r + tongue", "from the cable's axis down to the roof of the tie slot"),
        ("below", "roof + slot_h + saddle_l", "room needed under the cable's axis, on the inside of the wall")]]
    zero = "0 mm*cable_d/cable_d"                            # an expression, so the point stays fixed
    c += [("sketch.create", {"plane": "YZ", "offset": "-saddle_w/2", "name": "Side view"}),
          ("sketch.line", {"points": [[zero, zero], [zero, "saddle_l"], ["-roof - slot_h", "saddle_l"], ["-below", zero]], "closed": True}),
          ("sketch.finish", {}),
          ("solid.extrude", {"sketch": "Side view", "distance": "saddle_w", "operation": "new", "name": "Saddle", "body_name": "Add"}),
          ("solid.box", {"length": "saddle_w + 2 mm", "width": "slot_h", "height": "slot_w", "corner": ["-saddle_w/2 - 1 mm", "-roof - slot_h", "back"], "operation": "cut", "targets": ["Add"], "name": "Tie slot"})]

    # The notch, cut across the cable at each step of its rounding, and lofted from one to the next. Lofted because the overhang
    # check can't measure part of a cone or torus.
    out = [(f"-wall + edge_r*{1 - cos(t):.9f}", f"(notch_r + edge_r*{1 - sin(t):.9f})") for t in ROUND]
    end = [(f"saddle_l - edge_r*{1 - cos(t):.9f}", f"(notch_r + edge_r*{1 - sin(t):.9f})") for t in reversed(ROUND)]
    for i, (z, r) in enumerate(out + end):
        c += [("sketch.create", {"plane": "XY", "offset": z, "name": f"Notch {i + 1}"}),
              ("sketch.line", {"points": [[f"-{r}", zero], [f"-{r}", "rim + above"], [r, "rim + above"], [r, zero]]}),
              ("sketch.arc.center_point", {"center": [zero, zero], "start": "l1.start", "end": "l3.end"}), ("sketch.finish", {})]
    n = len(ROUND)
    c += [("solid.extrude", {"sketch": f"Notch {n}", "distance": "wall + saddle_l - 2*edge_r", "operation": "new", "name": "Notch", "body_name": "Cut"}),
          ("solid.extrude", {"sketch": "Notch 1", "distance": f"-{PAST} mm", "operation": "new", "name": "Outside", "body_name": "Outside"}),
          ("solid.extrude", {"sketch": f"Notch {2 * n}", "distance": f"{PAST} mm", "operation": "new", "name": "Inside", "body_name": "Inside"})]
    steps = [i for i in range(1, 2 * n) if i != n]
    c += [("solid.loft", {"sections": [{"sketch": f"Notch {i}"}, {"sketch": f"Notch {i + 1}"}], "operation": "new", "name": f"Rounding {i}", "body_name": f"Rounding {i}"}) for i in steps]
    c.append(("solid.combine", {"target": "Cut", "tools": ["Outside", "Inside", *(f"Rounding {i}" for i in steps)], "operation": "join", "name": "One tool"}))
    return c


def screw_box():
    spec = importlib.util.spec_from_file_location("screw_box", Path(__file__).parent.parent / "screw-box" / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


BACK_WALL = lambda x, y, z: [1, 0, 0, x, 0, 0, -1, y, 0, 1, 0, z]    # box inside at -Y, rim up


def walls(p, xs, floor=0.0, deep=0.0, low=2.0, body="Wall"):
    """An upright wall, inside face at y = 0, with an entry at every x, and its calculated volume. p: sizes, or a list with one per entry."""
    ps = p if isinstance(p, list) else [p] * len(xs)
    wall, s = ps[0]["wall"], [shape(q) for q in ps]
    high = floor + low + max(q["below"] + q["rim"] for q in s)
    wide = xs[0] + xs[-1]
    c = [("solid.box", {"length": wide, "width": wall, "height": high, "corner": [0, 0, 0], "body_name": body})]
    v = wide * wall * high
    if floor:
        c.append(("solid.box", {"length": wide, "width": deep + 1, "height": floor, "corner": [0, -deep, 0], "operation": "join", "targets": [body], "name": "Floor"}))
        v += wide * deep * floor
    for i, (q, x) in enumerate(zip(ps, xs)):
        c.append(("component.insert_design", {"path": "part.sc", "name": f"Entry {i + 1}", "matrix": BACK_WALL(x, 0, high - s[i]["rim"]), "parameters": {k: f"{n} mm" for k, n in q.items()}}))
        v += used(q)
    names = [f" ({i + 1})" if i else "" for i in range(len(xs))]
    c += [("solid.combine", {"target": body, "tools": [t + n for n in names], "operation": op}) for t, op in (("Add", "join"), ("Cut", "cut"))]
    return c, v, (wide, high)


def strapped(p, x, y, z):
    """Bodies Cable and Tie in an entry in a back wall: inside face at y, cable's axis at x and z. And their volumes."""
    s, t = shape(p), p["tie_t"]
    y0, half = y - (p["back"] + s["sw"] / 2 + p["tie_w"] / 2), s["w"] / 2 + 0.1
    low, top = z - s["r"] - p["tongue"] - s["sh"] / 2, z + p["cable_d"] / 2
    c = [("solid.cylinder", {"diameter": p["cable_d"], "height": 50, "base": [x, y - 30, z], "axis": [0, 1, 0], "operation": "new", "body_name": "Cable"}),
         ("solid.box", {"length": 2 * (half + t), "width": p["tie_w"], "height": top - low + 1.5 * t, "corner": [x - half - t, y0, low - t / 2], "operation": "new", "body_name": "Tie"}),
         ("solid.box", {"length": 2 * half, "width": p["tie_w"] + 2, "height": top - low - t / 2, "corner": [x - half, y0 - 1, low + t / 2], "operation": "cut", "targets": ["Tie"]})]
    return c, {"Cable": pi * p["cable_d"] ** 2 / 4 * 50, "Tie": p["tie_w"] * (2 * (half + t) * (top - low + 1.5 * t) - 2 * half * (top - low - t / 2))}


def in_box(hw, fits, p, lip):
    """The default screw-box, closed, with an entry in the middle of its back wall, and its volumes. Also that wall's inside face and the cable's height."""
    m = screw_box()
    b = {**m.defaults(fits), "lip": lip}
    p = {**p, "wall": b["wall"]}
    y, z = b["inner_w"] / 2, b["wall"] + b["inner_h"] - shape(p)["rim"]
    c = [("component.insert_design", {"path": "../screw-box/part.sc", "name": "Box", "parameters": {"lip": f"{lip} mm"}}),
         ("component.insert_design", {"path": "part.sc", "name": "Entry", "matrix": BACK_WALL(0, y, z), "parameters": {k: f"{n} mm" for k, n in p.items()}}),
         ("solid.combine", {"target": "Box", "tools": ["Add"], "operation": "join"}), ("solid.combine", {"target": "Box", "tools": ["Cut"], "operation": "cut"})]
    v = m.expected(hw, fits, b)
    return c, {**v, "Box": v["Box"] + used(p)}, b, y, z


def checks(hw, fits):
    d = defaults(fits)
    yield "calculated size", [("component.insert_design", {"path": "part.sc"})], expected(d)
    ends = [{k: x[i] for k, x in RANGES.items()} for i in (0, 1)]
    mixed = [{**ends[i], "edge_r": RANGES["edge_r"][1 - i], "cable_d": RANGES["cable_d"][1 - i]} for i in (0, 1)]
    for what, p in zip(("low end of every range", "high end of every range", "low ends, thick cable, large rounding", "high ends, thin cable, small rounding"), ends + mixed):
        yield what, [("component.insert_design", {"path": "part.sc", "parameters": {k: f"{x} mm" for k, x in p.items()}})], expected(p)
    s, long, high = shape(d), 50.0, 40.0                     # the same in a wall that runs the other way, inside at +X
    side = [("solid.box", {"length": d["wall"], "width": long, "height": high, "corner": [-d["wall"], 0, 0], "body_name": "Side wall"}),
            ("component.insert_design", {"path": "part.sc", "matrix": [0, 0, 1, 0, 1, 0, 0, 25, 0, 1, 0, high - s["rim"]]}),
            ("solid.combine", {"target": "Side wall", "tools": ["Add"], "operation": "join"}), ("solid.combine", {"target": "Side wall", "tools": ["Cut"], "operation": "cut"})]
    yield "turned into a side wall", side, {"Side wall": (d["wall"] * long * high + used(d), (d["wall"] + s["long"], long, high))}
    for what, p in (("default", d), ("low ends", ends[0]), ("high ends", ends[1])):
        s = shape(p)
        c, v, (wide, high) = walls(p, [20.0, 60.0])
        yield f"{what}: two in one wall", c, {"Wall": (v, (wide, p["wall"] + s["long"], high))}
        # The cable is lowered in from above with its plug on, then the tie goes through from the side. Nothing may touch.
        z, far = high - s["rim"], 30.0
        cable = pi * p["cable_d"] ** 2 / 4 * 2 * far
        c = c + [("solid.cylinder", {"diameter": p["cable_d"], "height": 2 * far, "base": [20, -far, z + 30], "axis": [0, 1, 0], "operation": "new", "name": "Cable", "body_name": "Cable"}),
              ("inspect.interference", {})]
        for _ in range(12):
            c = c + [("solid.move", {"bodies": ["Cable"], "translate": [0, 0, -2.5]}), ("inspect.interference", {})]
        y, zt = -(p["back"] + s["sw"] / 2 + p["tie_w"] / 2), z - s["r"] - p["tongue"] - s["sh"] / 2 - p["tie_t"] / 2
        c += [("solid.box", {"length": 30, "width": p["tie_w"], "height": p["tie_t"], "corner": [-35, y, zt], "operation": "new", "name": "Tie", "body_name": "Tie"})]
        for _ in range(10):
            c += [("solid.move", {"bodies": ["Tie"], "translate": [4, 0, 0]}), ("inspect.interference", {})]
        yield f"{what}: cable drops in from above and the tie goes through", c, {"Wall": v, "Cable": cable, "Tie": 30 * p["tie_w"] * p["tie_t"]}

    # In a real box, with the lid on. A lip only fits above the tie if cover leaves room for both.
    lip = screw_box().SIZE["lip"]
    for cover, deep in ((3.0, 0.0), (d["cover"], lip), (3.0, lip)):
        p = {**d, "cover": cover}
        c, v, b, y, z = in_box(hw, fits, p, deep)
        strap, more = strapped(p, 0, y, z)
        low, over = deep - (cover - p["tie_t"]), b["lip_gap"] + b["lip_t"] - p["back"] - p["tie_gap"] / 2
        what = f"in a closed screw-box, cover {cover:g}, lip {deep:g}: "
        if low <= 0 or over <= 0:
            yield what + "nothing touches the tie", c + strap + [("inspect.interference", {})], {**v, **more}
        else:
            bite = low * over * (shape(p)["w"] + 0.2 + 2 * p["tie_t"])
            yield what + "the lip hits the tie", c + strap + [("solid.combine", {"target": "Lid", "tools": ["Tie"], "operation": "intersect"})], {"Box": v["Box"], "Cable": more["Cable"], "Lid": bite}


def printable(hw, fits):
    """A strip of box wall with some floor, as it prints in a box: notches for a 4, 5 and 6 mm cable."""
    d, sizes, floor, deep = defaults(fits), [4.0, 5.0, 6.0], 2.4, 19.0
    c, _, _ = walls([{**d, "cable_d": n} for n in sizes], [9.0, 27.0, 45.0], floor, deep, body="Cable entry test")
    for n, x in zip(sizes, [9.0, 27.0, 45.0]):
        c += [("sketch.create", {"plane": "XY", "offset": floor, "name": f"Label {n:g}"}),
              ("sketch.text", {"text": f"{n:g}", "at": [x, -deep + 4.5], "height": 5, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
              ("sketch.finish", {}),
              ("solid.extrude", {"sketch": f"Label {n:g}", "distance": -0.6, "operation": "cut", "targets": ["Cable entry test"], "name": f"Engrave {n:g}"})]
    return c, None


def assembled(hw, fits):
    """One entry seen from inside the box, with its cable and the tie round it."""
    p = defaults(fits)
    c, _, (_, high) = walls(p, [20.0])
    return c + strapped(p, 20, 0, high - shape(p)["rim"])[0] + [("inspect.interference", {})]


def loads(hw, fits):
    """For tools/strength.py. The pull acts at the cable's height, so it is put on the cradle. On the web behind the tie slot, where the tie
    really pushes, it would sit lower on the wall and leave out the tilting: the same spot then fails at 1.45 times the load."""
    p = defaults(fits)
    s = shape(p)
    c, _, _, y, z = in_box(hw, fits, p, 0.0)
    return [{"name": "Cable pulled from outside", "note": "The strapped cable pulls its cradle and the wall outwards, in the back wall of the default `screw-box`. The box's underside is held, and the lid doesn't help. "
             "A longer or thinner wall holds less. The cable slipping in the tie, and the tie itself, are not simulated.",
             "commands": c, "remove": ["Lid"], "force": (0, 1, 0), "up": {"box upright": (0, 0, 1)}, "mesh": 1.3, "held": lambda x, y, z, a, b, c: z < 0.01,
             "push": lambda u, v, w, a, b, c: (v < y - 0.1) & (v > y - s["long"] + p["edge_r"]) & (w < z) & (abs((u * u + (w - z) ** 2) ** 0.5 - s["r"]) < 0.05), "look": (0.7, -1, 1.3)}]
