"""Living hinge: one long thin strip that joins two parts printed flat side by side, and bends as the lid folds over.

z = 0 is the outer face of both parts, which lies on the bed, and +Z points into them. The fold line is x = 0: part A is at
x < 0 and part B at x > 0, and the space between them is length + 2 x root. Folding turns B over on top of A, so the bed side
of the strip ends up outside and is stretched.
"""
from math import pi, radians

RANGES = {"length": (8.0, 60.0), "thickness": (0.2, 0.6), "width": (10.0, 200.0), "root": (0.6, 1.5), "fold_angle": (90.0, 180.0)}
DEFAULTS = {"length": 32.0, "thickness": 0.4, "width": 40.0, "root": 1.0, "fold_angle": 180.0}
MIN_WALL = 0.2                                   # the thinnest strip of the test print
TEST = [(0.4, 32.0), (0.4, 16.0), (0.4, 8.0), (0.2, 16.0), (0.6, 32.0)]     # thickness, length, numbered from 1
TEST_W, GRIP, PITCH = 12.0, 12.0, 19.0           # strip width, length of a grip along X, distance between strips
DEEP = 0.6                                       # engraved numbers


def strain(p):
    """Stretch of the outer face in %, when the whole strip bends to one even curve."""
    return 100 * p["thickness"] * radians(p["fold_angle"]) / (2 * p["length"])


def closed_height(p):
    """Outer face to outer face when folded flat, 180 degrees, in an even half circle."""
    return 2 * p["length"] / pi + p["thickness"]


def volume(p):
    ln, t, w, r = (p[k] for k in ("length", "thickness", "width", "root"))
    return t * (ln * w + 2 * r * (w + r)) + r * r * w


def size(p):
    return (p["length"] + 2 * p["root"], p["width"] + 2 * p["root"], p["thickness"] + p["root"])


def units(p):
    return {k: f"{v} {'deg' if k.endswith('angle') else 'mm'}" for k, v in p.items()}


def commands(hw, fits, sizes=None):
    notes = {"length": "Part that bends, between the two roots. Longer bends with less strain.", "thickness": "Whole layers: 0.2, 0.4 or 0.6 with 0.2 mm layers.",
             "width": "Along the fold line. Its straight edge on both parts must be at least width + 2*root.", "root": "Ramp and widening where the strip meets each part. The parts must be at least thickness + root high there.",
             "fold_angle": "How far it folds. Only used for the strain."}
    c = [("parameters.add", {"name": k, "expression": v, "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in units(sizes or DEFAULTS).items()]
    limit = fits["snap_strain"]["along_layers"]["value"]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
        ("space", "length + 2*root", "distance between the two parts on the bed"),
        ("strain_limit", f"{limit}", "most strain for frequent use, in %: snap_strain along_layers in fits.yaml"),
        ("strain_percent", "100*thickness*(fold_angle/180 deg)*pi/(2*length)", "stretch of the outer face when evenly bent, in %. Keep it under strain_limit"),
        ("length_needed", "100*thickness*(fold_angle/180 deg)*pi/(2*strain_limit)", "shortest length that stays at the limit"),
        ("closed_height", "2*length/pi + thickness", "outer face to outer face when folded 180 degrees. Make the two parts together this high")]]

    ends = [("-1", "A"), ("1", "B")]
    out = [["-length/2 - root", "-width/2 - root"], ["-length/2", "-width/2"], ["length/2", "-width/2"], ["length/2 + root", "-width/2 - root"],
           ["length/2 + root", "width/2 + root"], ["length/2", "width/2"], ["-length/2", "width/2"], ["-length/2 - root", "width/2 + root"]]
    c += [("sketch.create", {"plane": "XY", "name": "Outline"}), ("sketch.line", {"points": out, "closed": True}), ("sketch.finish", {}),
          ("solid.extrude", {"sketch": "Outline", "distance": "thickness", "operation": "new", "body_name": "Add", "name": "Strip"})]
    for s, n in ends:
        side = {"origin": ["0 mm", "-width/2", "0 mm"], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}          # normal -Y
        c += [("sketch.create", {"plane": side, "name": f"Ramp {n}"}),
              ("sketch.line", {"points": [[f"{s}*length/2", "thickness"], [f"{s}*(length/2 + root)", "thickness"], [f"{s}*(length/2 + root)", "thickness + root"]], "closed": True}),
              ("sketch.finish", {}),
              ("solid.extrude", {"sketch": f"Ramp {n}", "distance": "-width", "operation": "join", "targets": ["Add"], "name": f"Ramp {n} body"})]
    return c


def box(name, lo, hi, op="new", body=None):
    where = {"body_name": body or name} if op == "new" else {"targets": [body]}
    return ("solid.box", {**dict(zip(("length", "width", "height"), (h - l for l, h in zip(lo, hi)))), "corner": list(lo), "operation": op, "name": name, **where})


def insert(p, name="Hinge", **where):
    return ("component.insert_design", {"path": "part.sc", "name": name, "parameters": units(p), **where})


def halves(p, long, high, wide=None):
    """Two blocks lying open on the bed, not yet joined."""
    x, w = p["length"] / 2 + p["root"], wide or p["width"] + 2 * p["root"]
    return [box("A", (-x - long, -w / 2, 0), (-x, w / 2, high)), box("B", (x, -w / 2, 0), (x + long, w / 2, high))], 2 * long * w * high


def bent(p, x0):
    """The strip as a half circle that leaves part A at x0. Only for 180 degrees."""
    r, t, w = p["length"] / pi, p["thickness"], p["width"]
    rod = lambda d, n, op, **where: ("solid.cylinder", {"diameter": d, "height": w, "base": [x0, -w / 2, r + t / 2], "axis": [0, 1, 0], "operation": op, "name": n, **where})
    return [rod(2 * r + t, "Strip", "new", body_name="Strip"), rod(2 * r - t, "Inside of the bend", "cut", targets=["Strip"]),
            box("Other half", (x0 - 2 * r, -w, -1), (x0, w, 2 * r + 2), "cut", "Strip")], pi * r * t * w


def folded(p, long):
    """Closed: A as printed, B turned over on top of it, the strip bent evenly. They only touch."""
    h, x, w = closed_height(p), p["length"] / 2, p["width"] + 2 * p["root"]
    c, v = bent(p, -x)
    a = (-x - p["root"] - long, -x - p["root"])
    half = long * w * h / 2
    return c + [box("A", (a[0], -w / 2, 0), (a[1], w / 2, h / 2)), box("B", (a[0], -w / 2, h / 2), (a[1], w / 2, h))], {"Strip": v, "A": half, "B": half}


def checks(hw, fits):
    d, limit = DEFAULTS, fits["snap_strain"]["along_layers"]["value"]
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    assert strain(d) < limit, "the default size bends past the strain limit"
    for what, p in (("default size", d), ("low end of every range", low), ("high end of every range", high)):
        yield what, [insert(p)], {"Add": (volume(p), size(p))}
    probe = ("solid.box", {"length": "strain_percent*1 mm", "width": "length_needed", "height": "closed_height", "corner": [200, 0, 0], "body_name": "Numbers"})
    for p in (d, {**d, "fold_angle": 90.0, "length": 16.0, "thickness": 0.2}):
        shown = (strain(p), strain(p) / limit * p["length"], closed_height(p))
        yield f"the parameters show {shown[0]:.2f} % strain (limit {limit}) and {shown[2]:.1f} mm closed", commands(hw, fits, p) + [probe], {
            "Add": volume(p), "Numbers": (shown[0] * shown[1] * shown[2], shown)}

    c, v = halves(d, 30.0, 10.0)
    join = lambda *tools: ("solid.combine", {"target": "A", "tools": list(tools), "operation": "join"})
    yield "joins two parts into one body, filling the space exactly", c + [insert(d), join("Add", "B")], {"A": (v + volume(d), (60 + size(d)[0], size(d)[1], 10))}

    # A case with a stiff back: two quarter bends, turned to run along Y.
    q = {**d, "length": 16.0, "fold_angle": 90.0}
    s, w = size(q)[0], size(q)[1]
    c = [box("A", (0, 0, 0), (w, 30, 5)), box("Back", (0, 30 + s, 0), (w, 45 + s, 5)), box("B", (0, 45 + 2 * s, 0), (w, 75 + 2 * s, 5))]
    turned = [insert(q, f"Hinge {i}", matrix=[0, -1, 0, w / 2, 1, 0, 0, y, 0, 0, 1, 0]) for i, y in enumerate((30 + s / 2, 45 + 1.5 * s), 1)]
    yield "two quarter bends with a stiff back, turned a quarter", c + turned + [join("Add", "Add (2)", "Back", "B")], {"A": (75 * w * 5 + 2 * volume(q), (w, 75 + 2 * s, 5))}

    for what, p in [("default", d)] + [(f"test strip {i}", {**d, "thickness": t, "length": ln, "width": TEST_W}) for i, (t, ln) in enumerate(TEST, 1)]:
        c, want = folded(p, 20.0)
        yield f"{what}: folded, the halves meet and clear the bent strip", c + [("inspect.interference", {})], want
    c, want = plate(fits)
    yield "test pieces before their numbers", c, want


def plate(fits, labels=False):
    """Five strips, each with two grips that are just high enough to meet when the strip makes an even half circle."""
    c, want = [], {}
    for i, (t, ln) in enumerate(TEST, 1):
        p = {**DEFAULTS, "thickness": t, "length": ln, "width": TEST_W}
        x, w, h, y = ln / 2 + p["root"], TEST_W + 2 * p["root"], closed_height(p) / 2, (i - 1) * PITCH
        name = f"Strip {i}"
        c += [box(name, (-x - GRIP, y - w / 2, 0), (-x, y + w / 2, h)), box(f"Grip {i}", (x, y - w / 2, 0), (x + GRIP, y + w / 2, h)),
              insert(p, f"Hinge {i}", translate=[0, y, 0]), ("solid.combine", {"target": name, "tools": ["Add", f"Grip {i}"], "operation": "join"})]
        want[name] = (2 * GRIP * w * h + volume(p), (2 * (x + GRIP), w, h))
        if labels:
            n = f"Number {i}"
            c += [("sketch.create", {"plane": "XY", "offset": h, "name": n}),
                  ("sketch.text", {"text": str(i), "at": [-x - GRIP / 2, y], "height": 6.0, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}), ("sketch.finish", {}),
                  ("solid.extrude", {"sketch": n, "distance": -DEEP, "operation": "cut", "targets": [name], "name": f"Engrave {i}"})]
    return c, want


def printable(hw, fits):
    return plate(fits, labels=True)[0], None


SECTION = "y=0,flip"                             # looks into the closed case


def assembled(hw, fits):
    """A closed case of two trays, cut through."""
    p, long, wall = DEFAULTS, 50.0, 2.0
    c, _ = folded(p, long)
    h, x, w = closed_height(p), -p["length"] / 2 - p["root"], p["width"] / 2 + p["root"]
    hollow = lambda n, lo, hi: box(f"Hollow {n}", (x - long + wall, -w + wall, lo), (x - wall, w - wall, hi), "cut", n)
    ramp = lambda n, z, out: [("sketch.create", {"plane": {"origin": [0, -p["width"] / 2, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": f"Root {n}"}),
                              ("sketch.line", {"points": [[x, z], [x + p["root"], z], [x + p["root"], z + out * p["thickness"]], [x, z + out * (p["thickness"] + p["root"])]], "closed": True}),
                              ("sketch.finish", {}), ("solid.extrude", {"sketch": f"Root {n}", "distance": -p["width"], "operation": "join", "targets": [n], "name": f"Root {n} body"})]
    return c + [hollow("A", wall, h / 2), hollow("B", h / 2, h - wall)] + ramp("A", 0, 1) + ramp("B", h, -1)
