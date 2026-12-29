"""Hinge for thin lids, up to 180 degrees, assembled with a separate pin. AddA and CutA for the box wall, AddB and CutB for the lid.

Origin: closed, the outer face of the wall is x = 0 and the joint between wall and lid is z = 0, y = 0 is the middle of the hinge.
The wall is at x > 0, z < 0; the lid at x > 0, z > 0. All knuckles are at x < 0, the axis at (-axis_x, axis_z).
"""
from math import acos, cos, floor, pi, radians, sin, sqrt

RANGES = {"width": (15.0, 150.0), "knuckle": (5.0, 15.0), "pin_d": (1.75, 5.0), "lid_t": (1.6, 5.0), "open_angle": (90.0, 180.0),
          "wall": (1.0, 3.0), "root": (0.6, 3.0), "end_wall": (0.8, 2.0),
          "pin_snug": (0.0, 0.5), "pin_sliding": (0.2, 0.6), "gap": (0.3, 0.6)}
MIN_GAP = 3.0                                    # between the loose pieces on the bed
SHORT, BEVEL, OVER = 0.5, 0.4, 1.0               # pin ends this far inside; bevel on its ends; how far the cut runs out of the open end
FILAMENT = 1.75
PUSH = 0.75                                      # push-out hole as a share of the pin: 1.75 filament has to pass it at the default size
# No MIN_WALL: knuckles end in thin edges at the stop and the bed. Calculated: `wall` (1.2) at the point of the hole, `end_wall` (1.2) behind the pin
SHIFT = 40.0                                     # sketches are drawn this far from their origin, so no coordinate crosses 0
Q = sqrt(0.5)


def defaults(fits):
    j = fits["joint_gap"]
    snug, sliding = j["peg_snug"]["value"], j["peg_sliding"]["value"]
    # Room round the knuckles: the proven side gap, or more if the loose pin lets the lid shift further than that.
    gap = round(max(fits["print_in_place_hinge"]["side_gap"]["value"], (snug + sliding) / 2 + 0.05), 3)
    return {"width": 30.0, "knuckle": 6.0, "pin_d": 3.0, "lid_t": 2.4, "open_angle": 180.0, "wall": 1.2, "root": 1.0, "end_wall": 1.2,
            "pin_snug": snug, "pin_sliding": sliding, "gap": gap}


def presets(hw, fits):
    """{name: changed parameters}."""
    m3 = next(s for s in hw["screws"]["sizes"] if s["thread"] == "M3" and s.get("head", "socket") == "socket")
    long = max(float(n) for n in m3["lengths"])
    return {"Printed pin 3": {}, f"Filament {FILAMENT}": {"pin_d": FILAMENT},
            f"Screw M3x{long:g}": {"width": long + 2.0, "pin_snug": fits["pin_hinge"]["screw_snug"]["value"]}}


# Expected sizes, worked out without the CAD

def shape(p):
    """Everything measured from the axis: x towards the box, z up, lid closed."""
    hole = p["pin_d"] + p["pin_sliding"]
    r = hole / sqrt(2) + p["wall"]
    c = r + p["gap"]
    n = max(3, 2 * floor((p["width"] / p["knuckle"] - 1) / 2 + 0.5) + 1)
    a = radians(p["open_angle"])
    corner = (c * cos(a) - r * sin(a), c * sin(a) + r * cos(a))
    start = corner if p["open_angle"] > 135 else (-r * Q, -r * Q)
    return {"r": r, "c": c, "n": n, "l": (p["width"] - (n - 1) * p["gap"]) / n, "h": r - p["lid_t"], "corner": corner, "start": start,
            "foot": start[0] + start[1] - c, "stop": [(0, 0), (c * cos(a), c * sin(a)), corner, (-r * sin(a), r * cos(a))]}


def profiles(p):
    """Convex pieces of the two knuckle profiles outside the wall and the lid. A number is a circle round the axis."""
    s = shape(p)
    r, c, h = s["r"], s["c"], s["h"]
    A = [r, s["stop"], [s["start"], (c, s["foot"]), (c, h), (0, h)]]
    k = r * (sqrt(2) - 1)
    B = [r, [(0, h), (c, h), (c, r), (0, r)], [(0, 0), (-r * Q, r * Q), (-k, r), (0, r)]]
    return A, B


def turned(pieces, angle):
    a = radians(angle)
    return [q if isinstance(q, float) else [(x * cos(a) - z * sin(a), x * sin(a) + z * cos(a)) for x, z in q] for q in pieces]


def area(pieces, low=-99.0, high=99.0, left=-99.0, n=40000):
    """Area of the union of convex pieces, within low < z < high and x > left, in thin slices."""
    zs = [z for q in pieces for z in ((-q, q) if isinstance(q, float) else [v[1] for v in q])]
    low, high = max(low, min(zs)), min(high, max(zs))
    if high <= low:
        return 0.0
    dz, total = (high - low) / n, 0.0
    for i in range(n):
        z, spans = low + (i + 0.5) * dz, []
        for q in pieces:
            if isinstance(q, float):
                xs = [-sqrt(q * q - z * z), sqrt(q * q - z * z)] if abs(z) < q else []
            else:
                xs = [a[0] + (z - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(q, q[1:] + q[:1]) if (a[1] - z) * (b[1] - z) < 0]
            if xs and max(xs) > left:
                spans.append((max(min(xs), left), max(xs)))
        end = -1e9
        for a, b in sorted(spans):
            total += max(0.0, b - max(a, end)) * dz
            end = max(end, b)
    return total


def drop(d):
    """Teardrop hole: a circle with a 90 degree point on top."""
    return (d / 2) ** 2 * (3 * pi / 4 + 1)


def pin_volume(p):
    r, length = p["pin_d"] / 2, p["width"] - p["end_wall"] - SHORT
    f, n = r * Q, 4000

    def disc(q):                                 # circle of radius q, cut flat at f below the axis
        if q <= f:
            return pi * q * q
        return pi * q * q - (q * q * acos(f / q) - f * sqrt(q * q - f * f))
    return disc(r) * (length - 2 * BEVEL) + 2 * sum(disc(r - BEVEL + (i + 0.5) * BEVEL / n) for i in range(n)) * BEVEL / n


def volumes(p):
    s, (A, B) = shape(p), profiles(p)
    nb = (s["n"] - 1) // 2
    return {"AddA": area(A) * (nb + 1) * s["l"] + p["root"] * (s["h"] - s["foot"]) * p["width"],
            "CutA": drop(p["pin_d"] + p["pin_snug"]) * (p["width"] - p["end_wall"] + OVER) + drop(p["pin_d"] * PUSH) * (p["end_wall"] + OVER),
            "AddB": area(B) * nb * s["l"] + p["root"] * p["lid_t"] * p["width"],
            "CutB": drop(p["pin_d"] + p["pin_sliding"]) * p["width"], "Pin": pin_volume(p)}


def holes(p):
    """What the holes take out of A and B."""
    s = shape(p)
    nb = (s["n"] - 1) // 2
    return (drop(p["pin_d"] + p["pin_snug"]) * ((nb + 1) * s["l"] - p["end_wall"]) + drop(p["pin_d"] * PUSH) * p["end_wall"],
            drop(p["pin_d"] + p["pin_sliding"]) * nb * s["l"])


def commands(hw, fits):
    d = defaults(fits)
    notes = {"width": "Hinge length along its axis, both ends included.", "knuckle": "Wanted knuckle length. The real one, knuckle_l, fills the width evenly.",
             "pin_d": "Pin diameter.", "lid_t": "Lid thickness. Keep it 1 mm or more under barrel_d.", "open_angle": "Where the lid's edge meets the stop.",
             "wall": "Thinnest plastic round the hole, at its point.", "root": "How far the hinge reaches into wall and lid. Neither may be thinner.",
             "end_wall": "Closed end that keeps the pin in.", "pin_snug": "TOTAL play of the pin in the wall's knuckles, where it stays.",
             "pin_sliding": "TOTAL play of the pin in the lid's knuckles, which turn on it.",
             "gap": "PER SIDE: between the ends of neighbouring knuckles, and between the lid's knuckles and the wall."}
    unit = lambda k: "deg" if k == "open_angle" else "mm"
    c = [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **u}) for n, e, note, u in [
        ("barrel_d", "sqrt(2)*(pin_d + pin_sliding) + 2*wall", "knuckle diameter", {}),
        ("axis_x", "barrel_d/2 + gap", "axis to the wall's outer face. The axis is at x = -axis_x", {}),
        ("axis_z", "lid_t - barrel_d/2", "height of the axis above the joint. Usually negative", {}),
        ("count", "max(3, 2*floor((width/knuckle - 1)/2 + 0.5) + 1)", "number of knuckles, always odd: the wall has both end ones", {"unit": ""}),
        ("knuckle_l", "(width - (count - 1)*gap)/count", "real length of every knuckle", {}),
        ("pitch", "2*(knuckle_l + gap)", "from one knuckle to the next on the same part", {}),
        ("push_d", f"pin_d*{PUSH}", "hole in the closed end, to push the pin out", {}),
        ("pin_l", f"width - end_wall - {SHORT} mm", "pin length", {}),
        ("stop_x", "if(gt(open_angle, 135 deg), axis_x*cos(open_angle) - barrel_d/2*sin(open_angle), -barrel_d/2*sqrt(0.5))", "where the 45 degree underside starts, from the axis", {}),
        ("stop_z", "if(gt(open_angle, 135 deg), axis_x*sin(open_angle) + barrel_d/2*cos(open_angle), -barrel_d/2*sqrt(0.5))", "same, height", {}),
        ("foot", "axis_x - stop_x - stop_z - axis_z", "how far the hinge reaches down the wall. The wall must be at least this high", {})]]

    def poly(name, points, y, length, op, body):
        """Extrude a polygon along +Y. Points are (x, z) from the axis."""
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        s = f"{SHIFT:g} mm"
        return [("sketch.create", {"plane": {"origin": [f"-axis_x - {s}", y, f"axis_z - {s}"], "x_dir": [0, 0, 1], "y_dir": [1, 0, 0]}, "name": name + " outline"}),
                ("sketch.line", {"points": [[f"{s} + ({z})", f"{s} + ({x})"] for x, z in points], "closed": True}),
                ("sketch.finish", {}),
                ("solid.extrude", {"sketch": name + " outline", "distance": length, "operation": op, "name": name, **where})]

    def cyl(name, dia, y, length, op, body):
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        return ("solid.cylinder", {"diameter": dia, "height": length, "base": ["-axis_x", y, "axis_z"], "axis": [0, 1, 0], "operation": op, "name": name, **where})

    def teardrop(name, dia, y, length, op, body, up):
        a, b = f"{up}*({dia})/2*sqrt(0.5)", f"{up}*({dia})/2*sqrt(2)"
        return [cyl(name, dia, y, length, op, body),
                *poly(name + " point", [("0*barrel_d", "0*barrel_d"), (f"({dia})/2*sqrt(0.5)", a), ("0*barrel_d", b), (f"-({dia})/2*sqrt(0.5)", a)], y, length, "join", body)]

    r, end = "barrel_d/2", "-width/2"
    a = "open_angle"
    stop = [("0*barrel_d", "0*barrel_d"), (f"axis_x*cos({a})", f"axis_x*sin({a})"), (f"axis_x*cos({a}) - {r}*sin({a})", f"axis_x*sin({a}) + {r}*cos({a})"), (f"-{r}*sin({a})", f"{r}*cos({a})")]
    c += [("solid.box", {"length": "root", "width": "width", "height": "foot", "corner": [0, end, "-foot"], "operation": "new", "body_name": "AddA", "name": "Root A"}),
          *poly("Underside A", [("stop_x", "stop_z"), ("axis_x", "-foot - axis_z"), ("axis_x", "-axis_z"), ("0*barrel_d", "-axis_z")], end, "width", "join", "AddA"),
          cyl("Barrel A", "barrel_d", end, "width", "join", "AddA"), *poly("Stop", stop, end, "width", "join", "AddA"),
          ("solid.box", {"length": "2*barrel_d + axis_x", "width": "knuckle_l + 2*gap", "height": "foot + 3*barrel_d + axis_x", "corner": ["-2*barrel_d - axis_x", f"{end} + knuckle_l", "-foot - barrel_d"],
                         "operation": "cut", "targets": ["AddA"], "name": "Room for B"}),
          ("solid.pattern.rectangular", {"features": ["Room for B"], "dir1": [0, 1, 0], "count1": "(count - 1)/2", "spacing1": "pitch", "name": "Rooms for B"}),
          *teardrop("Snug hole", "pin_d + pin_snug", f"{end} - {OVER} mm", f"width - end_wall + {OVER} mm", "new", "CutA", 1),
          *teardrop("Push-out hole", "push_d", "width/2 - end_wall", f"end_wall + {OVER} mm", "join", "CutA", 1),
          ("solid.box", {"length": "root", "width": "width", "height": "lid_t", "corner": [0, end, 0], "operation": "new", "body_name": "AddB", "name": "Root B"}),
          ("solid.box", {"length": "axis_x", "width": "width", "height": "lid_t", "corner": ["-axis_x", end, 0], "operation": "join", "targets": ["AddB"], "name": "Arm B"}),
          cyl("Barrel B", "barrel_d", end, "width", "join", "AddB"),
          *poly("Bed edge B", [("0*barrel_d", "0*barrel_d"), (f"-{r}*sqrt(0.5)", f"{r}*sqrt(0.5)"), (f"-{r}*(sqrt(2) - 1)", r), ("0*barrel_d", r)], end, "width", "join", "AddB"),
          ("solid.box", {"length": "2*barrel_d + axis_x", "width": f"knuckle_l + gap + {OVER} mm", "height": "4*barrel_d", "corner": ["-2*barrel_d - axis_x", f"{end} - {OVER} mm", "axis_z - 2*barrel_d"],
                         "operation": "cut", "targets": ["AddB"], "name": "Room for A, first"}),
          ("solid.box", {"length": "2*barrel_d + axis_x", "width": f"knuckle_l + 2*gap", "height": "4*barrel_d", "corner": ["-2*barrel_d - axis_x", f"{end} + pitch - gap", "axis_z - 2*barrel_d"],
                         "operation": "cut", "targets": ["AddB"], "name": "Room for A"}),
          ("solid.pattern.rectangular", {"features": ["Room for A"], "dir1": [0, 1, 0], "count1": "(count - 1)/2", "spacing1": "pitch", "name": "Rooms for A"}),
          *teardrop("Sliding hole", "pin_d + pin_sliding", end, "width", "new", "CutB", -1),
          cyl("Pin body", "pin_d", f"{end} + {SHORT + BEVEL} mm", f"pin_l - {2 * BEVEL} mm", "new", "Pin")]
    for name, y, d1, d2 in (("Pin start", f"{end} + {SHORT} mm", f"pin_d - {2 * BEVEL} mm", "pin_d"), ("Pin tip", f"width/2 - end_wall - {BEVEL} mm", "pin_d", f"pin_d - {2 * BEVEL} mm")):
        c.append(("solid.cone", {"diameter": d1, "top_diameter": d2, "height": f"{BEVEL} mm", "base": ["-axis_x", y, "axis_z"], "axis": [0, 1, 0], "operation": "join", "targets": ["Pin"], "name": name}))
    c.append(("solid.box", {"length": "2*pin_d", "width": "width", "height": "pin_d", "corner": ["-axis_x - pin_d", end, "axis_z - pin_d/2*sqrt(0.5) - pin_d"], "operation": "cut", "targets": ["Pin"], "name": "Flat to print on"}))
    cols = ("width", "pin_d", "pin_snug")
    c += [("config.column", {"param": k}) for k in cols]
    c += [("config.row", {"name": n, "values": {f"param:{k}": f"{ {**d, **over}[k]} mm" for k in cols}}) for n, over in presets(hw, fits).items()]
    return c


LONG, THICK, FLOOR = 20.0, 2.4, 2.0              # test pieces: lid length, box wall, box floor
DEEP, HIGH = 12.0, 18.0


def given(p):
    return {k: f"{v} {'deg' if k == 'open_angle' else 'mm'}" for k, v in p.items()}


def pair(p, extra=0.0, high=HIGH):
    """A piece of box wall (A) and a lid (B), closed, joined by the hinge, with its pin. extra: how much wider they are than the hinge."""
    w, t, s = p["width"] + extra, p["lid_t"], shape(p)
    c = [("solid.box", {"length": THICK, "width": w, "height": high, "corner": [0, -w / 2, -high], "body_name": "A"}),
         ("solid.box", {"length": DEEP, "width": w, "height": FLOOR, "corner": [0, -w / 2, -high], "operation": "join", "targets": ["A"]}),
         ("solid.box", {"length": LONG, "width": w, "height": t, "corner": [0, -w / 2, 0], "body_name": "B"}),
         ("component.insert_design", {"path": "part.sc", "name": "Hinge", "parameters": given(p)})]
    c += [("solid.combine", {"target": n, "tools": [k + n], "operation": op}) for k, op in (("Add", "join"), ("Cut", "cut")) for n in "AB"]
    nb, (A, B), (ha, hb) = (s["n"] - 1) // 2, profiles(p), holes(p)
    return c, {"A": w * (THICK * high + (DEEP - THICK) * FLOOR) + area(A) * (nb + 1) * s["l"] - ha,
               "B": w * LONG * t + area(B) * nb * s["l"] - hb, "Pin": pin_volume(p)}


def axis(p):
    s = shape(p)
    return [-s["c"], 0, -s["h"]]


def swing(p, angle):
    return ("solid.move", {"bodies": ["B"], "axis": [0, 1, 0], "origin": axis(p), "angle": f"{-angle} deg"})


def checks(hw, fits):
    d = defaults(fits)
    look = ("inspect.interference", {})
    yield "calculated size", [("component.insert_design", {"path": "part.sc"})], volumes(d)
    for name, over in presets(hw, fits).items():
        yield f"preset {name}", [("component.insert_design", {"path": "part.sc", "configuration": name})], volumes({**d, **over})
    for i, end in enumerate(("low", "high")):
        p = {k: v[i] for k, v in RANGES.items()}
        yield f"{end} end of every range", [("component.insert_design", {"path": "part.sc", "parameters": given(p)})], volumes(p)
    mixed = {"narrow, long knuckles": {"width": 15.0, "knuckle": 15.0}, "wide, short knuckles": {"width": 150.0, "knuckle": 5.0},
             "stop at 110": {"open_angle": 110.0}, "stop at 150": {"open_angle": 150.0}, "lid thicker than half a knuckle": {"lid_t": 5.0}}
    for what, over in mixed.items():
        p = {**d, **over}
        yield what, [("component.insert_design", {"path": "part.sc", "parameters": given(p)})], volumes(p)

    sizes = {"default": d, "widest": {**d, "width": RANGES["width"][1]}, "stop at 110": {**d, "open_angle": 110.0}, "thick lid": {**d, "lid_t": 5.0}}
    for what, p in sizes.items():
        c, want = pair(p, extra=10.0)
        steps = 12
        yield f"{what}: opens to {p['open_angle']:g} degrees without touching", c + [look] + [x for _ in range(steps) for x in (swing(p, p["open_angle"] / steps), look)], want
        # Just past the stop, the lid's edge must be inside the stops: this overlap, one piece per knuckle
        s, past = shape(p), 3.0
        nb = (s["n"] - 1) // 2
        bite = area(turned(profiles(p)[0], -p["open_angle"] - past), s["h"], s["r"], s["c"]) * s["l"]
        yield (f"{what}: {past:g} degrees further it hits the stop", c + [swing(p, p["open_angle"] + past), ("solid.combine", {"target": "A", "tools": ["B"], "operation": "intersect"})],
               {**{f"A ({i})" if i else "A": bite for i in range(nb + 1)}, "Pin": want["Pin"]})

    c, want = pair(d)
    near = d["gap"] - 0.01
    slide = lambda n, x, y: ("solid.move", {"bodies": [n], "translate": [x, y, 0]})
    yield "gap is there on both sides of the knuckles and to the wall", c + [("solid.move", {"bodies": ["Pin"], "translate": [0, 0, 100]}), slide("B", 0, near), look, slide("B", 0, -2 * near), look, slide("B", near, near), look], want
    c, want = pair(d)
    out = d["width"] + 2
    yield "pin goes in from the open end", c + [slide("Pin", 0, -out), look] + [x for _ in range(16) for x in (slide("Pin", 0, out / 16), look)], want

    # The metal screw as the pin, its head outside the open end
    name, over = next((n, o) for n, o in presets(hw, fits).items() if n.startswith("Screw"))
    p, m3 = {**d, **over}, next(s for s in hw["screws"]["sizes"] if s["thread"] == "M3" and s.get("head", "socket") == "socket")
    c, want = pair(p, extra=10.0)
    long, x, y, z = max(float(n) for n in m3["lengths"]), axis(p)[0], -p["width"] / 2, axis(p)[2]
    c += [("solid.move", {"bodies": ["Pin"], "translate": [0, 0, 100]}),
          ("solid.cylinder", {"diameter": 2.98, "height": long, "base": [x, y, z], "axis": [0, 1, 0], "operation": "new", "body_name": "Screw"}),
          ("solid.cylinder", {"diameter": m3["head_d"], "height": m3["head_h"], "base": [x, y - m3["head_h"], z], "axis": [0, 1, 0], "operation": "join", "targets": ["Screw"]}), look]
    yield f"{name}: fits in, and the lid opens past its head", c + [v for _ in range(6) for v in (swing(p, 30), look)], {**want, "Screw": pi / 4 * (2.98 ** 2 * long + m3["head_d"] ** 2 * m3["head_h"])}

    # Two hinges on one lid, everything lying on its side: (x, y, z) goes to (x, -z, y)
    w, t, (ha, hb), v = 100.0, d["lid_t"], holes(d), volumes(d)
    c = [("solid.box", {"length": THICK, "width": HIGH, "height": w, "corner": [0, 0, 0], "body_name": "A"}),
         ("solid.box", {"length": LONG, "width": t, "height": w, "corner": [0, -t, 0], "body_name": "B"})]
    c += [("component.insert_design", {"path": "part.sc", "name": f"Hinge {i + 1}", "matrix": [1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, at]}) for i, at in enumerate((20, 80))]
    c += [("solid.combine", {"target": n, "tools": [k + n, f"{k}{n} (2)"], "operation": op}) for k, op in (("Add", "join"), ("Cut", "cut")) for n in "AB"] + [look]
    a = axis(d)
    c += [v2 for _ in range(6) for v2 in (("solid.move", {"bodies": ["B"], "axis": [0, 0, 1], "origin": [a[0], -a[2], 0], "angle": "-30 deg"}), look)]
    s, (A, B) = shape(d), profiles(d)
    nb = (s["n"] - 1) // 2
    yield "two hinges on one lid, on their side", c, {"A": THICK * HIGH * w + 2 * (area(A) * (nb + 1) * s["l"] - ha), "B": LONG * t * w + 2 * (area(B) * nb * s["l"] - hb), "Pin": v["Pin"], "Pin (2)": v["Pin"]}


def printable(hw, fits):
    p = defaults(fits)
    c, want = pair(p)
    s = shape(p)
    c += [swing(p, 180), ("solid.move", {"bodies": ["B"], "translate": [-s["c"] - 1.1 * s["r"] - 5, 0, s["h"] + s["r"] - HIGH]}),
          ("solid.move", {"bodies": ["Pin"], "translate": [s["c"] + DEEP + 6, 0, s["h"] + p["pin_d"] / 2 * Q - HIGH]}),
          ("solid.move", {"bodies": ["A", "B", "Pin"], "translate": [0, 0, HIGH]})]
    return c, want


SECTION = "x=0"


def assembled(hw, fits):
    """Left: the test pieces put together, the lid part of the way open. Right: a second one, closed, cut along the middle of its pin."""
    p = defaults(fits)
    a, aside = axis(p), p["width"] / 2 + 8
    rename = [("body.rename", {"body": n, "name": f"{n} 1"}) for n in ("A", "B", "Pin")]
    whole = pair(p)[0] + [swing(p, 60), ("solid.move", {"bodies": ["A", "B", "Pin"], "translate": [-LONG - 5, -aside, 0]}), *rename]
    cut = [(n, {**v, "name": "Hinge 2"} if n == "component.insert_design" else v) for n, v in pair(p)[0]]
    return whole + cut + [("solid.move", {"bodies": ["A", "B", "Pin"], "translate": [-a[0], aside, 0]}),
                          ("solid.move", {"bodies": ["A", "B", "Pin"], "axis": [0, 0, 1], "origin": [0, aside, 0], "angle": "180 deg"})]


def loads(hw, fits):
    """For tools/strength.py. The pin's pull is spread over the side of the holes it presses on."""
    p = defaults(fits)
    s, clear = shape(p), 8.0                     # held this far from the hinge
    on_pin = lambda way: lambda x, y, z, a, b, c: (((x + s["c"]) ** 2 + (z + s["h"]) ** 2) ** 0.5 < (p["pin_d"] + p["pin_sliding"]) / 2 + 0.05) & (c * way < -0.5)
    note = "Pulling a closed lid straight up at the hinge. {} is held 8 mm from the hinge. The pin itself is not simulated."
    return [{"name": "Lid pulled up, the box's half", "note": note.format("The wall"), "commands": pair(p)[0], "remove": ["B", "Pin"], "force": (0, 0, 1), "push": on_pin(1),
             "held": lambda x, y, z, a, b, c: (x > -0.01) & (z < -clear), "up": {"box upright": (0, 0, 1)}, "look": (-1, -0.8, 0.5)},
            {"name": "Lid pulled up, the lid's half", "note": note.format("The lid") + " The lid itself gives before the hinge: a thicker one holds more, and a pull further from the hinge, less.", "commands": pair(p)[0], "remove": ["A", "Pin"], "force": (0, 0, -1), "push": on_pin(-1),
             "held": lambda x, y, z, a, b, c: x > clear, "up": {"lid flat": (0, 0, 1)}, "look": (-1, -0.8, 0.5)}]
