"""Print-in-place hinge between two blocks, with its pin printed in the hole. AddA and CutA for one, AddB and CutB for the other.

Mechanism and gaps chosen from a test print. There it crossed a 24 mm tube; here it joins flat blocks.
A is at x < 0, B at x > 0, the axis runs along Y half a barrel below the top (z = 0).
"""
from math import cos, pi, radians, sqrt, tan

RANGES = {"width": (14.0, 60.0), "barrel_d": (10.5, 16.0), "pin_d": (4.0, 5.5), "open_angle": (60.0, 110.0),
          "pin_gap": (0.3, 0.5), "side_gap": (0.3, 0.6), "pocket_gap": (0.4, 0.8)}
MID, OVER = 0.35, 1.0                            # B's knuckle as a share of the width; how far cuts run past the ends
OVERHANG = (60.0, "undersides of the printed pin and pocket, as in the original")
MIN_GAP = 0.3                                    # smallest gap between the halves as printed
# No MIN_WALL: the knuckles end in a sharp edge below. Calculated: 1.09 between the hole and the sloped underside, see web()


def defaults(fits):
    f = fits["print_in_place_hinge"]
    return {"width": 20.0, "barrel_d": 11.0, "pin_d": 5.0, "open_angle": 93.0, **{k: f[k]["value"] for k in ("pin_gap", "side_gap", "pocket_gap")}}


def shape(p):
    r = p["barrel_d"] / 2
    return {"r": r, "pocket": r + p["pocket_gap"], "trough": r / cos(radians(p["open_angle"] / 2)), "mid": MID * p["width"],
            "inner": MID * p["width"] / 2 + p["side_gap"], "pin": pi * p["pin_d"] ** 2 / 4, "hole": pi * (p["pin_d"] / 2 + p["pin_gap"]) ** 2,
            "knuckle": pi * r * r - r * r / 2 * (pi / 2 - 1)}


def volumes(p):
    s = shape(p)
    around = pi / 2 * (s["pocket"] ** 2 + s["trough"] ** 2)
    outer = p["width"] / 2 - s["inner"]
    return {"AddA": 2 * outer * s["knuckle"] + 2 * s["inner"] * s["pin"], "CutA": 2 * s["inner"] * (around - s["pin"]),
            "AddB": s["mid"] * s["knuckle"], "CutB": (p["width"] + 2 * OVER - s["mid"]) * around + s["mid"] * s["hole"]}


def web(p):
    """Thinnest plastic round the hole: to the 45 degree underside of the knuckle."""
    return p["barrel_d"] / 2 * sqrt(0.5) - p["pin_d"] / 2 - p["pin_gap"]


def commands(hw, fits):
    d = defaults(fits)
    notes = {"width": "Hinge length along its axis. Same as the width of the blocks.", "barrel_d": "Knuckle diameter. The blocks must be at least this thick.",
             "pin_d": "Printed pin.", "open_angle": "How far B can fold up before the edges meet.", "pin_gap": "Pin to hole, all round.",
             "side_gap": "Between neighbouring knuckles.", "pocket_gap": "Knuckle to the pocket it turns in."}
    c = [("parameters.add", {"name": k, "expression": f"{v} {'deg' if k == 'open_angle' else 'mm'}", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": note}) for n, e, note in [
        ("mid_w", f"{MID}*width", "Worked out: length of B's knuckle, in the middle"),
        ("inner", "mid_w/2 + side_gap", "Worked out: where A's knuckles start, from the middle"),
        ("trough_d", "barrel_d/cos(open_angle/2)", "Worked out: room above the axis for the edges to swing through")]]
    z = "-barrel_d/2"

    def cyl(name, dia, y, length, op, body):
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        return ("solid.cylinder", {"diameter": dia, "height": length, "base": [0, y, z], "axis": [0, 1, 0], "operation": op, "name": name, **where})

    def wedge(name, side, body):
        """Take away the corner under the knuckle that reaches over the gap, leaving a printable 45 degree underside."""
        x = f"{side}*barrel_d/2"
        return [("sketch.create", {"plane": "XZ", "offset": "-width/2 - 1 mm", "name": name}),            # sketch y is -z
                ("sketch.line", {"points": [[x, "barrel_d/2"], ["0 mm*barrel_d/barrel_d", "barrel_d"], [x, "barrel_d"]], "closed": True}),
                ("sketch.finish", {}),
                ("solid.extrude", {"sketch": name, "distance": "width + 2 mm", "operation": "cut", "targets": [body], "name": name + " cut"})]

    def pocket(name, y, length):
        big = f"trough_d + 2 mm"
        return [cyl(name, "trough_d", y, length, "new", name),
                ("solid.box", {"length": big, "width": f"{length} + 2 mm", "height": big, "corner": [f"-({big})/2", f"{y} - 1 mm", f"{z} - ({big})"], "operation": "cut", "targets": [name], "name": name + " upper half"}),
                cyl(name + " lower", "barrel_d + 2*pocket_gap", y, length, "join", name)]

    end = f"(width/2 + {OVER} mm)"
    c += [cyl("Pin", "pin_d", "-width/2", "width", "new", "AddA"),
          cyl("Knuckle A1", "barrel_d", "-width/2", "width/2 - inner", "join", "AddA"),
          cyl("Knuckle A2", "barrel_d", "inner", "width/2 - inner", "join", "AddA"), *wedge("Underside A", 1, "AddA"),
          *pocket("CutA", "-inner", "2*inner"), cyl("Keep the pin", "pin_d", "-inner", "2*inner", "cut", "CutA"),
          cyl("Knuckle B", "barrel_d", "-mid_w/2", "mid_w", "new", "AddB"), *wedge("Underside B", -1, "AddB"),
          *pocket("CutB", f"-{end}", f"{end} - mid_w/2"), *pocket("CutB2", "mid_w/2", f"{end} - mid_w/2"),
          cyl("Pin hole", "pin_d + 2*pin_gap", "-mid_w/2 - 1 mm", "mid_w + 2 mm", "join", "CutB"),
          ("solid.combine", {"target": "CutB", "tools": ["CutB2"], "operation": "join", "name": "One tool"})]
    return c


LONG, THICK = 20.0, 14.0                         # test blocks


def blocks(p, fits, z=0.0, thick=THICK):
    """Two blocks joined by the hinge, top at z, and their calculated volumes."""
    gap, w = fits["print_in_place_hinge"]["face_gap"]["value"], p["width"]
    over = {k: f"{v} {'deg' if k == 'open_angle' else 'mm'}" for k, v in p.items()}
    c = [("solid.box", {"length": LONG, "width": w, "height": thick, "corner": [x, -w / 2, z - thick], "body_name": n}) for n, x in (("A", -gap / 2 - LONG), ("B", gap / 2))]
    c.append(("component.insert_design", {"path": "part.sc", "name": "Hinge", "translate": [0, 0, z], "parameters": over}))
    c += [("solid.combine", {"target": n, "tools": [t + n], "operation": op}) for t, op in (("Add", "join"), ("Cut", "cut")) for n in "AB"]

    s, n, own, across = shape(p), 20000, 0.0, 0.0      # own: pocket inside the block; across: knuckle outside it
    dz = thick / n
    for i in range(n):
        h = -(i + 0.5) * dz + s["r"]                    # height above the axis
        R = s["trough"] if h > 0 else s["pocket"]
        if abs(h) < R:
            own += max(0.0, sqrt(R * R - h * h) - gap / 2) * dz
        if abs(h) < s["r"]:
            reach = sqrt(s["r"] ** 2 - h * h) if h > 0 else h + s["r"]
            across += (gap / 2 + reach) * dz if h > -s["r"] else 0.0
            # near the barrel's lowest point its own side may not reach the block's face yet
            near = sqrt(s["r"] ** 2 - h * h)
            across -= max(0.0, gap / 2 - near) * dz
    full = LONG * thick
    return c, {"A": w * full + (w - 2 * s["inner"]) * across + 2 * s["inner"] * (s["pin"] - own),
               "B": w * full + s["mid"] * (across - s["hole"]) - (w - s["mid"]) * own}


def checks(hw, fits):
    d = defaults(fits)
    yield "calculated size", [("component.insert_design", {"path": "part.sc"})], volumes(d)
    for i, end in enumerate(("low", "high")):
        p = {k: v[i] for k, v in RANGES.items()}
        over = {k: f"{v} {'deg' if k == 'open_angle' else 'mm'}" for k, v in p.items()}
        yield f"{end} end of every range", [("component.insert_design", {"path": "part.sc", "parameters": over})], volumes(p)
    assert web(d) >= 1.0, "too little plastic round the hole at the default size"
    look, r_max = ("inspect.interference", {}), RANGES["barrel_d"][1]
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    for what, p, thick in [("default", d, THICK), ("widest", {**d, "width": RANGES["width"][1]}, THICK), ("parts as thin as the knuckle", d, d["barrel_d"]),
                           ("largest knuckle", {**d, "barrel_d": r_max}, r_max), ("smallest angle", {**d, "open_angle": RANGES["open_angle"][0]}, THICK),
                           ("largest angle", {**d, "open_angle": RANGES["open_angle"][1]}, THICK), ("low end", low, THICK), ("high end", high, r_max)]:
        c, want = blocks(p, fits, thick=thick)
        fold = lambda angle: ("solid.move", {"bodies": ["B"], "axis": [0, 1, 0], "origin": [0, 0, -p["barrel_d"] / 2], "angle": f"{-angle} deg"})
        steps, short = 8, 0.1
        yield f"{what}: folds to {p['open_angle']:g} degrees without touching", c + [look] + [x for _ in range(steps) for x in (fold((p["open_angle"] - short) / steps), look)], want
        # Past the stop each top edge is inside the other half, over the whole width: two tangents to the barrel, less the room both troughs leave
        past, s = 1.0, shape(p)
        a, b = radians(p["open_angle"]), radians(p["open_angle"] + past)
        bite = s["r"] ** 2 * (tan(b / 2) - tan(a / 2)) - s["trough"] ** 2 * (b - a) / 2
        yield f"{what}: {past:g} degree further it hits the stop", c + [fold(p["open_angle"] + past), ("solid.combine", {"target": "A", "tools": ["B"], "operation": "intersect"})], {"A": bite * p["width"]}

    # Two hinges in a row, everything lying on its side: (x, y, z) goes to (x, -z, y)
    want, g, w = blocks(d, fits)[1], fits["print_in_place_hinge"]["face_gap"]["value"], d["width"]
    far = 2 * LONG + g                           # from the first axis to the second
    ends = {"A": (-g / 2 - LONG, LONG), "Middle": (g / 2, 2 * LONG), "B": (far + g / 2, LONG)}
    c = [("solid.box", {"length": long, "width": THICK, "height": w, "corner": [x, 0, -w / 2], "body_name": n}) for n, (x, long) in ends.items()]
    c += [("component.insert_design", {"path": "part.sc", "name": f"Hinge {i + 1}", "matrix": [1, 0, 0, x, 0, 0, -1, 0, 0, 1, 0, 0]}) for i, x in enumerate((0, far))]
    c += [("solid.combine", {"target": n, "tools": [k + t for t in tools], "operation": op}) for k, op in (("Add", "join"), ("Cut", "cut"))
          for n, tools in (("A", ["A"]), ("Middle", ["B", "A (2)"]), ("B", ["B (2)"]))] + [look]
    c += [x for _ in range(6) for x in (("solid.move", {"bodies": ["B"], "axis": [0, 0, 1], "origin": [far, d["barrel_d"] / 2, 0], "angle": "-15 deg"}), look)]
    yield "two hinges in a row, on their side", c, {"A": want["A"], "Middle": want["A"] + want["B"], "B": want["B"]}


def printable(hw, fits):
    return blocks(defaults(fits), fits, THICK)


def assembled(hw, fits):
    """Folded 60 degrees open."""
    p = defaults(fits)
    return blocks(p, fits)[0] + [("solid.move", {"bodies": ["B"], "axis": [0, 1, 0], "origin": [0, 0, -p["barrel_d"] / 2], "angle": "-60 deg"}), ("inspect.interference", {})]


def cutaway(hw, fits):
    """Y of the cut through the middle knuckle: the printed pin in its hole."""
    return 0.0


def loads(hw, fits):
    """For tools/strength.py. Both halves print together, flat."""
    p = defaults(fits)
    z0, up = -p["barrel_d"] / 2, {"flat, as it must print": (0, 0, 1)}
    off = lambda x, z: (x * x + (z - z0) ** 2) ** 0.5
    return [{"name": "Pulled apart, the half with the pin", "note": "The two blocks are pulled away from each other, so the other half's knuckle pulls on the middle of the pin.",
             "commands": blocks(p, fits)[0], "remove": ["B"], "force": (1, 0, 0), "up": up, "held": lambda x, y, z, a, b, c: x < -LONG,
             "push": lambda x, y, z, a, b, c: (abs(off(x, z) - p["pin_d"] / 2) < 0.06) & (a > 0.5) & (abs(y) < MID * p["width"] / 2), "look": (1, -0.7, 0.7)},
            {"name": "Pulled apart, the half with the hole", "note": "The same pull, on the knuckle around the pin.",
             "commands": blocks(p, fits)[0], "remove": ["A"], "force": (-1, 0, 0), "up": up, "held": lambda x, y, z, a, b, c: x > LONG,
             "push": lambda x, y, z, a, b, c: (abs(off(x, z) - p["pin_d"] / 2 - p["pin_gap"]) < 0.06) & (a > 0.5), "look": (-1, -0.7, 0.7)}]
