"""Bevel gears for shafts that cross at 90 degrees, with straight or spiral teeth. Body `Gear`.

Origin: where the two shafts cross. The gear sits on +Z, its small end towards the origin and its flat back, the big end of the teeth, at z = `far`. It prints on that back. Tooth 1 is at +X on the big end of the teeth.
Insert it twice with `teeth` and `mate` swapped, and turn the second one by 90 degrees.

Every line of a bevel gear runs to the origin, so a tooth is one outline that shrinks evenly towards it. The outline is an involute drawn on the cone that stands square to the teeth
(Tredgold's method), moved along the lines to the origin onto the flat big end.
"""
from math import acos, atan, cos, degrees, pi, radians, sin, sqrt, tan

ADD, DED = 1.0, 1.25
FINE = 0.002
SLICES = 5                                       # exact outlines a tooth is blended through, from its big end to its small one
RANGES = {"module": (1.5, 5.0), "teeth": (12, 60, ""), "mate": (12, 60, ""), "face": (4.0, 20.0), "spiral_angle": (-35.0, 35.0), "press_angle": (20.0, 25.0), "shift": (-0.4, 0.4, ""), "backlash": (0.0, 1.0),
          "hub": (0.5, 10.0), "shaft": (2.0, 20.0), "gap": (0.1, 0.6), "flat": (0.0, 2.0)}
NOTES = {"module": "Size of the teeth at their big end. Both gears need the same", "teeth": "Number of teeth of this gear", "mate": "Number of teeth of the other gear", "face": "Length of the teeth. At most a third of cone_l",
         "spiral_angle": "Slope of the teeth at the big end. 0 = straight. The other gear needs the opposite sign", "press_angle": "Pressure angle. Both gears need the same", "shift": "Moves the teeth outwards, for few teeth. The other gear needs the same with a minus",
         "backlash": "Play between the teeth of the pair at the big end. This gear gives half. gear_teeth in fits.yaml.", "hub": "Plastic added on the inside, towards the crossing point, for a longer hole", "shaft": "Diameter of the shaft", "gap": "Play of the shaft in the hole. peg_snug in fits.yaml.",
         "flat": "Taken off one side of a D-shaped shaft. 0 = round"}


def defaults(fits):
    return {"module": 2.0, "teeth": 20, "mate": 20, "face": 8.0, "spiral_angle": 0.0, "press_angle": 20.0, "shift": 0.0, "backlash": fits["gear_teeth"]["backlash"]["value"], "hub": 3.0, "shaft": 5.0,
            "gap": fits["joint_gap"]["peg_snug"]["value"], "flat": 0.0}


def unit(k):
    return "" if k in ("teeth", "mate", "shift") else "deg" if k.endswith("angle") else "mm"


# ---- Volumes, independent of the CAD

def shape(p):
    m, z, al, x = p["module"], p["teeth"], radians(p["press_angle"]), p["shift"]
    cone = atan(z / p["mate"])                   # angle between the shaft and the pitch line
    r = m * z / 2
    rv = r / cos(cone)                           # radius of the flattened cone square to the teeth: a gear with this radius has the same teeth
    s = {"r": r, "cone": cone, "rv": rv, "far": r / tan(cone), "long": r / sin(cone), "base": rv * cos(al), "tip": rv + (ADD + x) * m, "root": rv - (DED - x) * m}
    s["half"] = (pi / 2 + 2 * x * tan(al)) * m / 2 / rv - p["backlash"] / 4 / rv + tan(al) - al
    s["start"] = max(s["base"], s["root"] + 0.02 * m)
    s["small"] = 1 - p["face"] / s["long"]
    s["deep"] = p["face"] * cos(cone)
    return s


def flat_point(s, R, a):
    """A point of the flattened cone (radius R, angle a) on the big end: (radius, angle)."""
    h = R - s["rv"]
    return (s["r"] + h * cos(s["cone"])) * s["far"] / (s["far"] - h * sin(s["cone"])), a / cos(s["cone"])


def profile(s, n=1200):
    """Upper side of a tooth on the big end, from foot to tip: (radius, angle)."""
    out = [flat_point(s, s["root"] + (s["start"] - s["root"]) * i / n, 0) for i in range(n)]
    roll = lambda R: sqrt(max(0.0, (R / s["base"]) ** 2 - 1))
    low = s["half"] - (roll(s["start"]) - atan(roll(s["start"])))
    out = [(r, low / cos(s["cone"])) for r, _ in out]
    for i in range(n + 1):
        t = roll(s["start"]) + (roll(s["tip"]) - roll(s["start"])) * i / n
        out.append(flat_point(s, s["base"] * sqrt(1 + t * t), s["half"] - (t - atan(t))))
    return out


def volume(p):
    s = shape(p)
    q = profile(s)
    foot, area = q[0][0], sum((a[1] + b[1]) / 2 * (b[0] ** 2 - a[0] ** 2) for a, b in zip(q, q[1:]))
    end = pi * foot ** 2 + p["teeth"] * area
    k, k2, R, f = s["small"], s["small"] - p["hub"] / s["far"], (p["shaft"] + p["gap"]) / 2, p["flat"]
    hole = pi * R * R - (R * R * acos((R - f) / R) - (R - f) * sqrt(R * R - (R - f) ** 2))
    return end * s["deep"] * (1 + k + k * k) / 3 + pi * foot ** 2 * p["hub"] * (k * k + k * k2 + k2 * k2) / 3 - hole * (s["deep"] + p["hub"])


# ---- CAD

def commands(hw, fits):
    c = [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}".strip(), "unit": unit(k), "comment": "{}. Range {:g} to {:g}".format(NOTES[k].rstrip("."), *RANGES[k][:2])}) for k, v in defaults(fits).items()]
    flat = lambda R: f"(pitch_r + (({R}) - flat_r)*cos(cone_angle))*far/(far - (({R}) - flat_r)*sin(cone_angle))"
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **({"unit": ""} if plain else {})}) for n, e, note, plain in [
        ("cone_angle", "atan(teeth/mate)", "between the shaft and the pitch line", False), ("pitch_r", "module*teeth/2", "pitch radius at the big end", False), ("cone_l", "pitch_r/sin(cone_angle)", "from the origin to the big end along a tooth", False),
        ("far", "pitch_r/tan(cone_angle)", "height of the big end of the teeth above the origin", False), ("small", "1 - face/cone_l", "size of the small end, as a share of the big one", True),
        ("deep", "face*cos(cone_angle)", "height of the teeth along the shaft", False), ("inner_z", "far - deep - hub", "height of the inner end. Keep it above 0", False), ("flat_r", "pitch_r/cos(cone_angle)", "radius of the flattened cone", False), ("base_r", "flat_r*cos(press_angle)", "radius the involutes unroll from", False),
        ("tip_f", f"flat_r + ({ADD} + shift)*module", "tip on the flattened cone", False), ("root_f", f"flat_r - ({DED} - shift)*module", "foot on the flattened cone", False),
        ("half", "((pi/2 + 2*shift*tan(press_angle))*module/2/flat_r - backlash/4/flat_r + tan(press_angle))*1 rad - press_angle", "half the angle of a tooth at the base circle", False),
        ("start_f", "max(base_r; root_f + 0.02*module)", "where the involute starts", False), ("roll_0", "sqrt(max(0; (start_f/base_r)^2 - 1))", "start of the involute", True), ("roll_1", "sqrt((tip_f/base_r)^2 - 1)", "end of the involute", True),
        ("low_a", "(half - (roll_0*1 rad - atan(roll_0)))/cos(cone_angle)", "half the angle at the foot, on the big end", False), ("tip_a", "(half - (roll_1*1 rad - atan(roll_1)))/cos(cone_angle)", "and at the tip", False),
        ("tip_r", flat("tip_f"), "outside radius at the big end", False), ("root_r", flat("root_f"), "radius at the foot of the teeth, big end", False), ("start_r", flat("start_f"), "where the involute starts, big end", False),
        ("shift_min", "max(0; 1 - teeth/cos(cone_angle)*sin(press_angle)^2/2)", "least shift for few teeth", True), ("hub_wall", "root_r*inner_z/far - (shaft + gap)/2", "plastic between the hole and the slope of the hub, at its inner end. Keep it above 1.5", False)]]
    R, a = "base_r*sqrt(1 + t^2)", "(half - (t*1 rad - atan(t)))/cos(cone_angle)"
    for i in range(SLICES):
        k = f"(1 - {i / (SLICES - 1):g}*(1 - small))"
        # each point turns by its own distance from the origin, not by its height: only then do the slopes of the two gears fit each other
        lean = lambda r: f"tan(spiral_angle)*({k}*sqrt(far^2 + ({r})^2) - cone_l)/pitch_r*1 rad"
        q = lambda r, a, s: [f"{k}*{r}*cos({s}{a} + {lean(r)})", f"{k}*{r}*sin({s}{a} + {lean(r)})"]
        c.append(("sketch.create", {"plane": {"origin": [0, 0, f"far*{k}"], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, "name": f"Tooth {i + 1}"}))
        c += [("sketch.equation_curve", {"x": q(flat(R), a, sign)[0], "y": q(flat(R), a, sign)[1], "start": "roll_0", "end": "roll_1", "tolerance": FINE}) for sign in ("", "-")]
        c += [("sketch.equation_curve", {"x": f"{k}*tip_r*cos(t*tip_a + {lean('tip_r')})", "y": f"{k}*tip_r*sin(t*tip_a + {lean('tip_r')})", "start": "-1", "end": "1", "tolerance": FINE}),
              ("sketch.line", {"points": [q("start_r", "low_a", ""), q("(root_r - 0.3*module)", "low_a", ""), q("(root_r - 0.3*module)", "low_a", "-"), q("start_r", "low_a", "-")]}), ("sketch.finish", {})]
    c += [
          ("solid.cone", {"diameter": "2*root_r*small", "top_diameter": "2*root_r", "height": "deep", "base": [0, 0, "far - deep"], "operation": "new", "body_name": "Gear", "name": "Core"}),
          ("solid.loft", {"sections": [{"sketch": f"Tooth {i + 1}"} for i in range(SLICES)], "operation": "join", "targets": ["Gear"], "name": "One tooth"}),
          ("solid.pattern.circular", {"features": ["One tooth"], "axis": "Z", "count": "teeth", "name": "All teeth"}),
          ("solid.cone", {"diameter": "2*root_r*inner_z/far", "top_diameter": "2*root_r*small", "height": "hub", "base": [0, 0, "inner_z"], "operation": "join", "targets": ["Gear"], "name": "Hub"}),
          ("solid.cylinder", {"diameter": "shaft + gap", "height": "deep + hub + 2 mm", "base": [0, 0, "inner_z - 1 mm"], "operation": "cut", "targets": ["Gear"], "name": "Hole"}),
          ("solid.box", {"length": "flat + 0.5 mm", "width": "shaft + gap", "height": "deep + hub", "corner": ["(shaft + gap)/2 - flat", "-(shaft + gap)/2", "inner_z"], "operation": "join", "targets": ["Gear"], "name": "Flat of a D"}),
          ("browser.visibility", {"folder": "sketches", "visible": False})]
    return c


WARNINGS = {"Flat of a D": "a round shaft has no flat, so it adds nothing there"}
TOUCH = ("inspect.interference", {})


def insert(p, name="Gear"):
    return ("component.insert_design", {"path": "part.sc", "name": name, "parameters": {k: f"{v} {unit(k)}".strip() for k, v in p.items()}})


def turn(body, angle, axis=(0, 0, 1)):
    return ("solid.move", {"bodies": [body], "axis": list(axis), "origin": [0, 0, 0], "angle": f"{angle:.9f} deg"})


def pair(p):
    """This gear on +Z and its mate on +X, in mesh. Between them, tooth 1 of this gear points at the mate, which has a space there."""
    q = {**p, "teeth": p["mate"], "mate": p["teeth"], "spiral_angle": -p["spiral_angle"], "shift": -p["shift"]}
    # turning by 90 degrees about Y takes the mate's axis from +Z to +X and its -X side to +Z
    return [insert(p, "This"), insert(q, "Mate"), turn("Gear (2)", 180 + 180 / p["mate"]), turn("Gear (2)", 90, (0, 1, 0))]


def rolling(p, steps=3, play=0.85):
    c, loose = pair(p), play * degrees(p["backlash"] / 2 / (p["module"] * p["mate"] / 2))
    x = (1, 0, 0)
    for _ in range(steps):
        # seen from outside, along both shafts, they turn opposite ways
        c += [TOUCH, turn("Gear (2)", loose, x), TOUCH, turn("Gear (2)", -2 * loose, x), TOUCH, turn("Gear (2)", loose, x), turn("Gear", 360 / p["teeth"] / steps), turn("Gear (2)", -360 / p["mate"] / steps, x)]
    return c


def checks(hw, fits):
    d = defaults(fits)
    cases = [("default", d), ("spiral, 20 to 40", {**d, "mate": 40, "spiral_angle": 30.0}), ("its mate", {**d, "teeth": 40, "mate": 20, "spiral_angle": -30.0}), ("D shaft, module 1.5", {**d, "module": 1.5, "teeth": 24, "mate": 24, "flat": 0.5}),
             ("large", {**d, "module": 5.0, "teeth": 30, "mate": 45, "face": 20.0, "spiral_angle": 35.0, "press_angle": 25.0, "backlash": 1.0, "hub": 10.0, "shaft": 20.0, "gap": 0.6, "flat": 2.0, "shift": 0.2}), ("12 teeth, shifted", {**d, "teeth": 12, "mate": 36, "shift": 0.3, "shaft": 4.0})]
    for what, p in cases:
        assert p["face"] <= shape(p)["long"] / 3 + 1.5, f"{what}: teeth too long"
        yield what, [insert(p)], {"Gear": volume(p)}
    for what, over in (("20 and 20", {}), ("20 and 40", {"mate": 40}), ("16 and 24, spiral", {"teeth": 16, "mate": 24, "spiral_angle": 30.0, "face": 7.0}), ("12 shifted and 36", {"teeth": 12, "mate": 36, "shift": 0.3, "shaft": 4.0}), ("pressure angle 25", {"press_angle": 25.0, "module": 3.0})):
        yield f"pair {what}: rolls through a tooth, and through its play, touching nothing", rolling({**d, **over}), None


TEST = {"teeth": 16, "mate": 24, "face": 7.0, "shaft": 6.0}


def test_pair(fits):
    p = {**defaults(fits), **TEST, "spiral_angle": 30.0, "gap": fits["joint_gap"]["peg_sliding"]["value"]}
    return p, {**p, "teeth": p["mate"], "mate": p["teeth"], "spiral_angle": -30.0}


WALL, WIDE, PLAY, CUT = 5.0, 20.0, 0.4, 0.8      # corner: thickness, width, and room between a gear's back and its wall. CUT: taken off a pin so that it prints lying down


def walls(p, q):
    """How far from the origin the walls behind p and q stand: clear of the other gear's tips."""
    return [max(shape(g)["far"] + PLAY, profile(shape(o))[-1][0] + 0.6) for g, o in ((p, q), (q, p))]


def corner(p, q, fits):
    """Two walls that hold both gears in mesh. Drawn in place, shafts +Z (p) and +X (q). Prints lying on its side."""
    (a, b), backs = walls(p, q), [shape(g)["far"] + PLAY for g in (p, q)]
    reach, dia = 10.0, p["shaft"] + fits["joint_gap"]["peg_snug"]["value"]
    box = lambda n, l, h, x, z, op: ("solid.box", {"length": l, "width": WIDE, "height": h, "corner": [x, -WIDE / 2, z], "operation": op, "name": n, **({"body_name": "Corner"} if op == "new" else {"targets": ["Corner"]})})
    hole = lambda n, at, axis: ("solid.cylinder", {"diameter": dia, "height": 30, "base": at, "axis": axis, "operation": "cut", "targets": ["Corner"], "name": n})
    return ([box("Wall 1", b + WALL + reach, WALL, -reach, a, "new"), box("Wall 2", WALL, a + reach + WALL, b, -reach, "join"), box("Block 1", 10, a - backs[0], -5, backs[0], "join"), box("Block 2", b - backs[1], 10, backs[1], -5, "join"),
             hole("Hole 1", [0, 0, backs[0] - 1], [0, 0, 1]), hole("Hole 2", [backs[1] - 1, 0, 0], [1, 0, 0])],
            WIDE * WALL * (a + b + 2 * reach + WALL) + WIDE * 10 * (a + b - sum(backs)) - pi * dia ** 2 / 4 * (2 * WALL + a + b - sum(backs)))


def pin(name, g, wall, turned=False):
    """A pin for one gear, from its inner end through the wall, along +Z or +X, with one side cut flat."""
    s, r = shape(g), g["shaft"] / 2
    z0 = s["far"] - s["deep"] - g["hub"] - 1
    long = wall + WALL - z0
    at, axis = ([z0, 0, 0], [1, 0, 0]) if turned else ([0, 0, z0], [0, 0, 1])
    flat = [z0 - 1, -r - 1, -r - 1] if turned else [-r - 1, -r - 1, z0 - 1]
    size = (long + 2, 2 * r + 2, CUT + 1) if turned else (CUT + 1, 2 * r + 2, long + 2)
    return ([("solid.cylinder", {"diameter": 2 * r, "height": long, "base": at, "axis": axis, "operation": "new", "body_name": name}), ("solid.box", {**dict(zip(("length", "width", "height"), size)), "corner": flat, "operation": "cut", "targets": [name]})],
            (pi * r * r - r * r * acos((r - CUT) / r) + (r - CUT) * sqrt(r * r - (r - CUT) ** 2)) * long)


def printable(hw, fits):
    """A pair with spiral teeth on their backs, a corner that holds them, and a pin for each."""
    p, q = test_pair(fits)
    c, want, x = [], {}, 22.0
    for i, g in enumerate((p, q)):
        n = ("Gear", "Gear (2)")[i]
        c += [insert(g, n), turn(n, 180, (1, 0, 0)), ("solid.move", {"bodies": [n], "translate": [x, 0, shape(g)["far"]]})]
        want[n] = volume(g)
        x += 48
    made, want["Corner"] = corner(p, q, fits)
    c += made + [turn("Corner", 90, (1, 0, 0)), ("solid.move", {"bodies": ["Corner"], "translate": [20, -32, WIDE / 2]})]
    for i, g in enumerate((p, q)):
        n = f"Pin {i + 1}"
        made, want[n] = pin(n, g, walls(p, q)[i], turned=True)
        c += made + [("solid.move", {"bodies": [n], "translate": [0, 34 + 10 * i, g["shaft"] / 2 - CUT]})]
    return c, want


OVERHANG = (90.0, "all together: round roofs of the two 6.4 mm holes of the corner, which lies on its side")
MIN_GAP = 0.8


def assembled(hw, fits):
    """The test pair in its corner."""
    p, q = test_pair(fits)
    return pair(p) + corner(p, q, fits)[0] + pin("Pin 1", p, walls(p, q)[0])[0] + pin("Pin 2", q, walls(p, q)[1], turned=True)[0] + [TOUCH]
