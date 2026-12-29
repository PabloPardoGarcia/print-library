"""Snap rim: a low bead on a lid's lip that clicks into a groove inside the box wall. One straight piece, used on two opposite sides.

Origin: on the inside face of the wall, at the box's rim, in the middle of the piece. +Z the way the lid opens, +Y out through the wall, X along it.
Bodies: AddA (lip with its bead, joins to the lid), CutB (groove, from the box).

There are no arms: the wall between the box's corners bends out by `bend` while the bead passes. That is why it needs a length of free wall.
"""
from math import pi, radians, tan

CREST, RAMP, SINK, TOP, LOW, EDGE = 0.4, 30.0, 1.0, 1.5, 0.6, 0.4
#  flat top of the bead; slope that leads it in; how far the lip reaches into the lid; plain lip above the bead; plain lip below; chamfer at the lip's end
DEEP, SPARE = 0.1, 0.3                           # groove deeper than the bead, and longer at each end and lower
NOTCH = (14.0, 0.8, 1.2)                         # the test box's opening notch: long, into the wall, down from the rim
OUT = 0.5
STIFF = 1750.0                                   # MPa, printed PETG: only for the force estimate in the card
RANGES = {"length": (10.0, 120.0), "span": (40.0, 200.0), "box_h": (18.0, 120.0), "wall": (1.6, 3.0), "lip_t": (1.6, 3.0), "bead": (0.4, 0.8), "rim_gap": (0.1, 0.2), "hold_angle": (30.0, 60.0), "slack": (0.0, 0.3)}
OVERHANG = (40.0, "roof of the opening notch, a bridge 0.8 deep")


def defaults(fits):
    f = fits["snap_fit"]
    return {"length": 24.0, "span": 50.0, "box_h": 20.0, "wall": 2.0, "lip_t": 2.0, "bead": f["rim_bead"]["value"], "rim_gap": f["rim_gap"]["value"], "hold_angle": 45.0, "slack": 0.1}


def unit(k):
    return "deg" if k.endswith("angle") else "mm"


def shape(p):
    cot, b = 1 / tan(radians(p["hold_angle"])), p["bead"]
    s = {"cot": cot, "bend": b - p["rim_gap"], "deep": b + DEEP, "peak": TOP + b * cot}
    s["foot"] = s["peak"] + CREST + b / tan(radians(RAMP))
    s["lip_h"] = s["foot"] + LOW + EDGE
    s["roof"] = TOP + p["rim_gap"] * cot - p["slack"]            # where the groove starts, down from the rim
    s["low"] = max(s["peak"] + CREST, s["roof"] + s["deep"] * cot) + SPARE
    s["left"] = p["wall"] - s["deep"]
    s["along"] = 1200 * s["bend"] * p["wall"] / p["span"] ** 2      # % strain, wall held at both corners and pushed in the middle
    s["across"] = 150 * s["bend"] * p["wall"] / p["box_h"] ** 2     # % strain, wall held at the floor and pushed at its rim
    return s


def lip_area(p):
    s = shape(p)
    b = p["bead"]
    return p["lip_t"] * (s["lip_h"] + SINK) + b * (b * s["cot"] / 2 + CREST + b / tan(radians(RAMP)) / 2) - EDGE ** 2 / 2


def groove_area(p):
    s = shape(p)
    e = s["deep"]
    return e * e * s["cot"] / 2 + e * (s["low"] - s["roof"] - e * s["cot"]) + e * e / tan(radians(RAMP)) / 2


def volumes(p):
    s = shape(p)
    long = p["length"] + 2 * SPARE
    inside = OUT * (s["low"] + s["deep"] / tan(radians(RAMP)) - s["roof"])            # the part of the cut inside the box, where there is nothing
    return {"AddA": lip_area(p) * p["length"], "CutB": (groove_area(p) + inside) * long}


def force(p):
    """Estimate, N per side: to bend the wall out (as a beam between the corners plus a strip standing on the floor), and to pull the lid off with friction 0.4."""
    s = shape(p)
    i = lambda wide: wide * p["wall"] ** 3 / 12
    out = STIFF * s["bend"] * (192 * i(p["box_h"] / 2) / p["span"] ** 3 + 3 * i(p["span"] / 2) / p["box_h"] ** 3)
    lift = lambda angle: (0.4 + tan(radians(angle))) / (1 - 0.4 * tan(radians(angle)))
    return out, out * lift(RAMP), out * lift(p["hold_angle"])


def commands(hw, fits):
    d = defaults(fits)
    notes = {"length": "Length of the bead. At most half of span: near the corners the wall can't bend.", "span": "Free length of the box wall, inside, from corner to corner. Only for the strain.",
             "box_h": "Inside height of the box. Only for the strain.", "wall": "Thickness of the box wall.", "lip_t": "Thickness of the lid's lip.", "bead": "How far the bead stands out. More holds harder. snap_fit in fits.yaml.",
             "rim_gap": "Lip to wall, on each side. snap_fit in fits.yaml.", "hold_angle": "Slope that holds the lid. More holds harder.", "slack": "How far the shut lid can lift before the bead touches."}
    c = [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **u}) for n, e, note, u in [
        ("cot", "cos(hold_angle)/sin(hold_angle)", "for the holding slope", {"unit": ""}), ("bend", "bead - rim_gap", "how far each wall bends out, and how far the bead sits behind the edge", {}),
        ("deep", f"bead + {DEEP} mm", "depth of the groove", {}), ("wall_left", "wall - deep", "wall behind the groove. Keep 0.8 or more", {}),
        ("peak", f"{TOP} mm + bead*cot", "top of the bead, down from the rim", {}), ("foot", f"peak + {CREST} mm + bead*{1 / tan(radians(RAMP)):.9f}", "lower end of the bead", {}),
        ("lip_h", f"foot + {LOW + EDGE} mm", "how far the lip reaches into the box", {}), ("roof", f"{TOP} mm + rim_gap*cot - slack", "upper end of the groove", {}),
        ("low", f"max(peak + {CREST} mm; roof + deep*cot) + {SPARE} mm", "lower end of the groove", {}),
        ("strain_along", "1200*bend*wall/(span*span)", "strain in %, wall bent between the corners. Keep under snap_strain along_layers in fits.yaml, 2.1", {"unit": ""}),
        ("strain_across", "150*bend*wall/(box_h*box_h)", "strain in %, wall bent out from the floor. Keep under across_layers, 1.0", {"unit": ""})]]

    def prism(name, points, long, body):
        return [("sketch.create", {"plane": "YZ", "offset": f"-({long})/2", "name": f"{name} outline"}), ("sketch.line", {"points": points, "closed": True}), ("sketch.finish", {}),
                ("solid.extrude", {"sketch": f"{name} outline", "distance": long, "operation": "new", "body_name": body, "name": name})]

    o = "0*bead"
    c += prism("Lip", [["-rim_gap - lip_t", f"{o} + {SINK} mm"], ["-rim_gap", f"{o} + {SINK} mm"], ["-rim_gap", f"{o} - {TOP} mm"], ["bend", "-peak"], ["bend", f"-peak - {CREST} mm"], ["-rim_gap", "-foot"],
                       ["-rim_gap", f"-lip_h + {EDGE} mm"], [f"-rim_gap - {EDGE} mm", "-lip_h"], ["-rim_gap - lip_t", "-lip_h"]], "length", "AddA")
    c += prism("Groove", [[f"{o} - {OUT} mm", "-roof"], [o, "-roof"], ["deep", "-roof - deep*cot"], ["deep", "-low"], [o, f"-low - deep*{1 / tan(radians(RAMP)):.9f}"], [f"{o} - {OUT} mm", f"-low - deep*{1 / tan(radians(RAMP)):.9f}"]], f"length + {2 * SPARE} mm", "CutB")
    return c


def insert(p, name="Rim", **where):
    return ("component.insert_design", {"path": "part.sc", "name": name, "parameters": {k: f"{v} {unit(k)}" for k, v in p.items()}, **where})


# ---- A small box to try it in. Beads on the two long sides

IN = (50.0, 30.0)                                # inside
FLOOR, PLATE = 2.0, 2.4
BEADS = [0.4, 0.6, 0.8]


def body(name, n):
    return name if n == 1 else f"{name} ({n})"


def rims(p, n, z):
    """Both sides, for lid number n."""
    return [insert(p, f"Front {n}", matrix=[-1, 0, 0, 0, 0, -1, 0, -IN[1] / 2, 0, 0, 1, z]), insert(p, f"Back {n}", translate=[0, IN[1] / 2, z])]


def box(p, name="Box", groove=None):
    """A box with grooves deep enough for `groove`, or for p's own bead."""
    w, h = p["wall"], p["box_h"]
    q = {**p, "bead": groove or p["bead"]}
    x, y = IN[0] + 2 * w, IN[1] + 2 * w
    c = [("solid.box", {"length": x, "width": y, "height": h + FLOOR, "corner": [-x / 2, -y / 2, -h - FLOOR], "operation": "new", "body_name": name}),
         ("solid.box", {"length": IN[0], "width": IN[1], "height": h, "corner": [-IN[0] / 2, -IN[1] / 2, -h], "operation": "cut", "targets": [name]}),
         *rims(q, 0, 0), ("solid.box", {"length": NOTCH[0], "width": NOTCH[1] + 1, "height": NOTCH[2] + 1, "corner": [-NOTCH[0] / 2, -y / 2 - 1, -NOTCH[2]], "operation": "cut", "targets": [name], "name": "Notch"}),
         ("solid.combine", {"target": name, "tools": ["CutB", "CutB (2)"], "operation": "cut"}), ("solid.remove", {"bodies": ["AddA", "AddA (2)"]})]
    v = x * y * (h + FLOOR) - IN[0] * IN[1] * h - 2 * groove_area(q) * (p["length"] + 2 * SPARE) - NOTCH[0] * NOTCH[1] * NOTCH[2]
    return c, v


def lid(p, name, n):
    w = p["wall"]
    x, y = IN[0] + 2 * w, IN[1] + 2 * w
    c = [("solid.box", {"length": x, "width": y, "height": PLATE, "corner": [-x / 2, -y / 2, 0], "operation": "new", "body_name": name}), *rims(p, n, 0),
         ("solid.combine", {"target": name, "tools": ["AddA", "AddA (2)"], "operation": "join"}), ("solid.remove", {"bodies": ["CutB", "CutB (2)"]})]
    return c, x * y * PLATE + 2 * (lip_area(p) - p["lip_t"] * SINK) * p["length"]


def caught(p, up, n=40000):
    """What bead and wall share when the lid is lifted by `up` without the wall bending: both sides, in thin layers."""
    s = shape(p)
    top, end, v = 0.0, s["foot"] + 1, 0.0
    for i in range(n):
        z = top + (i + 0.5) * (end - top) / n                    # down from the rim
        q = z + up                                               # the same height on the lifted lip
        t = min((q - TOP) / s["cot"], p["bead"], (s["foot"] - q) * tan(radians(RAMP))) - p["rim_gap"]
        wall = max(0.0, min((z - s["roof"]) / s["cot"], s["deep"], s["deep"] - (z - s["low"]) * tan(radians(RAMP)))) if z > s["roof"] else 0.0
        v += max(0.0, t - wall)
    return 2 * v * (end - top) / n * p["length"]


def checks(hw, fits):
    touch = ("inspect.interference", {})
    d = defaults(fits)
    along, across = (fits["snap_strain"][k]["value"] for k in ("along_layers", "across_layers"))
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    # The thickest wall and tallest bead on the shortest, lowest box is the most a wall is ever bent
    worst = shape({**high, "span": low["span"], "box_h": low["box_h"], "rim_gap": low["rim_gap"]})
    print(f"  note  highest strain inside the ranges: {worst['along']:.2f} % along, {worst['across']:.2f} % across the layers; limits {along} and {across}")
    assert worst["along"] <= along and worst["across"] <= across
    for what, p in [("default", d), ("low end of every range", low), ("high end of every range", {**high, "length": 60.0}), ("high end, longest", high)]:
        yield what, [insert(p)], volumes(p)
    for what, p in [("default", d)] + [(f"bead {b}", {**d, "bead": b}) for b in BEADS] + [("steep hold, no slack", {**d, "hold_angle": 60.0, "slack": 0.0}), ("low box, thick wall", {**d, "wall": 3.0, "box_h": 18.0, "lip_t": 3.0}), ("flat hold, wide gap", {**d, "hold_angle": 30.0, "rim_gap": 0.2, "slack": 0.3})]:
        (a, va), (b, vb) = box(p), lid(p, "Lid", 1)
        shut = a + b
        yield f"{what}: shut on a box, touching nothing", shut + [("solid.move", {"bodies": ["Lid"], "translate": [0, 0, 0.001]})] * (p["slack"] > 0) + [touch], {"Box": va, "Lid": vb}
        if p["slack"]:
            yield f"{what}: lifted by 95 % of its slack", shut + [("solid.move", {"bodies": ["Lid"], "translate": [0, 0, 0.95 * p["slack"]]}), touch], None
            side = min(p["rim_gap"], p["slack"] / shape(p)["cot"])   # further, the slope of the bead touches and pushes the lid down
            yield f"{what}: pushed {0.95 * side:.3f} sideways", shut + [("solid.move", {"bodies": ["Lid"], "translate": [0, 0.95 * side, 0.0005]}), touch], None
        up = p["slack"] + 0.3
        yield (f"{what}: lifted further, both beads hold by the calculated volume", shut + [("solid.move", {"bodies": ["Lid"], "translate": [0, 0, up]}), ("solid.combine", {"target": "Lid", "tools": ["Box"], "operation": "intersect"})],
               {"Lid": caught(p, up) / 2, "Lid (1)": caught(p, up) / 2})


def printable(hw, fits):
    """One box, its grooves deep enough for every lid, and three lids with a bead of 0.4, 0.6 and 0.8, marked with one to three dots inside."""
    d = defaults(fits)
    c, v = box(d, groove=max(BEADS))
    x, y = IN[0] + 2 * d["wall"] + 5, IN[1] + 2 * d["wall"] + 5
    c.append(("solid.move", {"bodies": ["Box"], "translate": [0, 0, d["box_h"] + FLOOR]}))
    want = {"Box": v}
    for i, (b, (tx, ty)) in enumerate(zip(BEADS, ((x, 0), (0, y), (x, y))), 1):
        name = f"Lid {i}"
        q, w = lid({**d, "bead": b}, name, i)
        c += q + [("solid.move", {"bodies": [name], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg"}), ("solid.move", {"bodies": [name], "translate": [tx, ty, PLATE]})]
        for m in range(i):                       # one, two or three dots inside
            c.append(("solid.cylinder", {"diameter": 3, "height": 1, "base": [tx + 6 * (m - (i - 1) / 2), ty, PLATE - 0.6], "operation": "cut", "targets": [name]}))
        want[name] = w - i * pi * 9 / 4 * 0.6
    return c, want


# No MIN_WALL: it reports the depth of the marks. Calculated: wall_left behind the groove, 1.1 for the test box, whose grooves are cut for the tallest bead
MIN_GAP = 2.0


def assembled(hw, fits):
    """A shut box, cut across."""
    d = defaults(fits)
    return box(d)[0] + lid(d, "Lid", 1)[0]


SECTION = "x=0"
