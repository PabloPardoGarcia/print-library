"""Snap latch for a lid: a sideways arm with a hook on the lid (AddA, CutA) and a pocketed catch on the box (AddB, CutB).

Drawn closed. z = 0 is the front face of lid and box, +Z points out of it. y = 0 is where they meet: the lid is at y > 0
and opens towards +Y. x = 0 is the middle of the hook. The arm runs along X and bends out along Z, so with Y vertical on
the bed (box upright, lid upside down) the layers run along the arm and don't get pulled apart when it bends.
"""
from math import asin, degrees, pi, radians, sqrt, tan

RANGES = {"arm_l": (17.0, 30.0), "arm_t": (1.6, 2.4), "hook": (1.0, 1.6), "hook_w": (6.0, 12.0), "lid_t": (3.0, 8.0), "bar": (2.0, 5.0),
          "pad": (2.0, 4.0), "finger": (6.0, 12.0), "root_w": (6.0, 20.0), "ramp_angle": (25.0, 45.0), "gap": (0.2, 0.5)}
LAND, SIDE, FILLET, FLOOR = 0.8, 2.5, 1.5, 1.5    # hook's flat tip; catch beside and below the pocket; radius at the arm's root
OVERHANG = (13.7, "the hook's holding face, a 1.6 mm ledge at most, and the pocket's roof, a bridge of 8.5 mm. Not printed yet")
MIN_WALL = 0.5                                   # only at the edge where the rounding meets the root block; arm, hook and walls are thicker
MIN_GAP = 3.0                                    # between the loose pieces on the bed
HOOKS = [1.0, 1.3, 1.6]                          # test print: one pair each


def defaults(fits):
    return {"arm_l": 17.0, "arm_t": 2.0, "hook": 1.2, "hook_w": 8.0, "lid_t": 4.0, "bar": 3.0, "pad": 2.0, "finger": 8.0, "root_w": 15.0,
            "ramp_angle": 35.0, "gap": fits["joint_gap"]["tab_sliding"]["value"]}


def shape(p):
    s = {"inner": p["pad"] + p["gap"] / 2, "ramp": p["hook"] / tan(radians(p["ramp_angle"]))}
    s["low"] = p["bar"] + p["gap"] + LAND + s["ramp"]                  # hook's lower end, below the rim
    s["drop"] = s["low"] + 1                                           # arm's lower edge
    s["deep"] = s["low"] + p["gap"]                                    # pocket's lower end
    s["bend_x"] = -p["hook_w"] / 2 - p["arm_l"]
    s["root_x"] = s["bend_x"] - FILLET
    s["catch_w"] = p["hook_w"] + p["gap"] + 2 * SIDE
    s["tab_x"] = s["catch_w"] / 2                                       # past the catch, or a finger hits that first
    s["end_x"] = s["tab_x"] + p["finger"] - s["inner"]
    s["top"] = p["finger"] + p["arm_t"] + 2 * p["hook"] + 1             # the room for the bent arm ends here
    s["tall"] = p["lid_t"] + s["drop"]
    s["overlap"] = p["hook"] - p["gap"] / 2
    return s


def volumes(p):
    s, t = shape(p), p["arm_t"]
    arm = t * (s["tab_x"] - s["root_x"] + sqrt(2) * (s["end_x"] - s["tab_x"]) - t * tan(pi / 8)) + (1 - pi / 4) * FILLET ** 2
    root = p["root_w"] * ((s["inner"] + t) * s["tall"] - p["gap"] / 2 * s["drop"])
    room = s["end_x"] + 1 - (s["root_x"] - p["root_w"] - 1)
    size = (s["end_x"] - s["root_x"] + p["root_w"], s["tall"], p["finger"] + t / sqrt(2))
    return {"AddA": (arm * s["tall"] + root + p["hook_w"] * p["hook"] * (LAND + s["ramp"] / 2), size),
            "CutA": (s["end_x"] - s["bend_x"]) * (p["lid_t"] + 1) * s["inner"],
            "AddB": (s["catch_w"] * p["pad"] * (s["deep"] + FLOOR + p["pad"] / 2), (s["catch_w"], s["deep"] + FLOOR + p["pad"], p["pad"])),
            "CutB": (s["drop"] + 2) * (room * s["top"] - s["catch_w"] * p["pad"]) + (p["hook_w"] + p["gap"]) * (s["deep"] - p["bar"]) * p["hook"]}


def commands(hw, fits, sizes=None):
    limit = fits["snap_strain"]["along_layers"]["value"]
    notes = {"arm_l": "Part of the arm that bends, from the end of the root's rounding to the hook.", "arm_t": "Arm thickness.",
             "hook": "How far the hook sticks out of the arm.", "hook_w": "Hook width, along the arm.",
             "lid_t": "Lid thickness. The arm starts level with the lid's top, so both lie on the bed.", "bar": "Catch above the pocket, which the hook pulls on.",
             "pad": "How far the catch stands out of the box.", "finger": "Room between the box and the tip of the release tab.",
             "root_w": "Block that joins the arm to the lid. It carries the pull on a closed lid: wider holds more.", "ramp_angle": "Slope the hook rides in on. Smaller is easier to close.",
             "gap": "TOTAL play sideways and when pulled open, joint_gap in fits.yaml. Half of it between the arm and the catch."}
    c = [("parameters.add", {"name": k, "expression": f"{v} {'deg' if k.endswith('angle') else 'mm'}", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])})
         for k, v in (sizes or defaults(fits)).items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
        ("bend", "hook", "most the arm bends going in, if it rests against the catch"),
        ("overlap", "hook - gap/2", "hook behind the catch when closed, with the play shared evenly"),
        ("overlap_least", "hook - gap", "the same with all the play used up"),
        ("strain_percent", "100*1.5*arm_t*bend/(arm_l*arm_l)", "strain at the arm's root for that bend, in %"),
        ("strain_limit", f"{limit}", "most strain for frequent use, layers along the arm, in %: snap_strain in fits.yaml"),
        ("bend_limit", "bend*strain_limit/strain_percent", "never pull the hook out further than this"),
        ("inner", "pad + gap/2", "inside face of the arm"),
        ("ramp", "hook/tan(ramp_angle)", "length of the hook's slope"),
        ("low", f"bar + gap + {LAND} mm + ramp", "lower end of the hook, below the rim"),
        ("drop", "low + 1 mm", "lower edge of the arm, below the rim"),
        ("deep", "low + gap", "lower end of the pocket, below the rim"),
        ("root_x", f"hook_w/2 + arm_l + {FILLET} mm", "from the hook's middle to the root block"),
        ("catch_w", f"hook_w + gap + {2 * SIDE} mm", "width of the catch"),
        ("tab_x", "catch_w/2", "where the release tab starts to slope out"),
        ("end_x", "tab_x + finger - inner", "tip of the release tab"),
        ("top", "finger + arm_t + 2*hook + 1 mm", "how far out the room for the bent arm reaches")]]

    def box(name, lo, hi, op, body):
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        size = [f"({h}) - ({l})" for l, h in zip(lo, hi)]
        return ("solid.box", {**dict(zip(("length", "width", "height"), size)), "corner": list(lo), "operation": op, "name": name, **where})

    def prism(name, plane, points, distance, body):
        return [("sketch.create", {"plane": plane, "name": name}), ("sketch.line", {"points": points, "closed": True}), ("sketch.finish", {}),
                ("solid.extrude", {"sketch": name, "distance": distance, "operation": "join", "targets": [body], "name": name + " body"})]
    f, o = f"{FILLET} mm", "0 mm*pad/pad"
    x0, x1 = "-root_x - root_w - 1 mm", "end_x + 1 mm"
    flat = {"origin": ["0 mm", "-drop", "0 mm"], "x_dir": [0, 0, 1], "y_dir": [1, 0, 0]}          # sketch (z, x), normal +Y
    side = lambda x: {"origin": [x, "0 mm", "0 mm"], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}       # sketch (y, z), normal +X
    c += [box("Arm", ("-root_x", "-drop", "inner"), ("tab_x", "lid_t", "inner + arm_t"), "new", "AddA"),
          box("Root block", ("-root_x - root_w", "-drop", "0 mm"), ("-root_x", "lid_t", "inner + arm_t"), "join", "AddA"),
          box("Root clear of the box", ("-root_x - root_w - 1 mm", "-drop - 1 mm", "-1 mm"), ("-root_x + 1 mm", "0 mm", "gap/2"), "cut", "AddA"),
          box("Rounding", ("-root_x", "-drop", f"inner - {f}"), (f"-root_x + {f}", "lid_t", "inner"), "new", "Rounding"),
          ("solid.cylinder", {"diameter": f"2*{f}", "height": "drop + lid_t + 2 mm", "base": [f"-root_x + {f}", "-drop - 1 mm", f"inner - {f}"], "axis": [0, 1, 0],
                              "operation": "cut", "targets": ["Rounding"], "name": "Rounding radius"}),
          ("solid.combine", {"target": "AddA", "tools": ["Rounding"], "operation": "join", "name": "Join rounding"}),
          *prism("Release tab", flat, [["inner", "tab_x"], ["finger", "end_x"], ["finger + arm_t/sqrt(2)", "end_x - arm_t/sqrt(2)"], ["inner + arm_t", "tab_x - arm_t*tan(22.5 deg)"]],
                 "drop + lid_t", "AddA"),
          *prism("Hook", side("-hook_w/2"), [["-bar - gap", "inner + arm_t/2"], ["-bar - gap", "inner - hook"], [f"-bar - gap - {LAND} mm", "inner - hook"], ["-low", "inner"], ["-low", "inner + arm_t/2"]],
                 "hook_w", "AddA"),
          box("CutA", (f"-root_x + {f}", "0 mm", "0 mm"), ("end_x", "lid_t + 1 mm", "inner"), "new", "CutA"),
          box("Catch", ("-catch_w/2", f"-deep - {FLOOR} mm", "0 mm"), ("catch_w/2", "0 mm", "pad"), "new", "AddB"),
          *prism("Underside", side("-catch_w/2"), [[f"-deep - {FLOOR} mm", o], [f"-deep - {FLOOR} mm", "pad"], [f"-deep - {FLOOR} mm - pad", o]], "catch_w", "AddB"),
          box("Room to bend", (x0, "-drop - 1 mm", "pad"), (x1, "1 mm", "top"), "new", "CutB"),
          box("Room at the root", (x0, "-drop - 1 mm", "0 mm"), ("-catch_w/2", "1 mm", "pad"), "join", "CutB"),
          box("Room for a finger", ("catch_w/2", "-drop - 1 mm", "0 mm"), (x1, "1 mm", "pad"), "join", "CutB"),
          box("Pocket", ("-(hook_w + gap)/2", "-deep", "pad - hook"), ("(hook_w + gap)/2", "-bar", "pad"), "join", "CutB")]
    return c


WALL, BACK, LIP, LIP_H, FOOT = 3.0, 14.0, 2.0, 5.0, 2.0     # test pieces: box wall, depth behind the front, lip inside the wall, foot


def units(p):
    return {k: f"{v} {'deg' if k.endswith('angle') else 'mm'}" for k, v in p.items()}


def block(name, lo, hi, op="new", body=None):
    where = {"body_name": body or name} if op == "new" else {"targets": [body]}
    return ("solid.box", {"length": hi[0] - lo[0], "width": hi[1] - lo[1], "height": hi[2] - lo[2], "corner": list(lo), "operation": op, "name": name, **where})


def latch(p, a, b, nth=1, **where):
    """Insert the latch and use its bodies up on a and b, so a next one gets the same body names."""
    return [("component.insert_design", {"path": "part.sc", "name": f"Latch {nth}", "parameters": units(p), **where}),
            *[("solid.combine", {"target": t, "tools": [k + s], "operation": op}) for k, op in (("Add", "join"), ("Cut", "cut")) for s, t in (("A", a), ("B", b))]]


def pair(p, a="Lid", b="Box", nth=1):
    """A slice of a lid and of a box, closed, and their calculated volumes. The lip keeps the lid from sliding forwards."""
    s, v = shape(p), volumes(p)
    x0, x1 = s["root_x"] - p["root_w"], s["end_x"]
    y0, z1 = -(s["deep"] + FLOOR + p["pad"] + 4), -WALL - p["gap"] / 2
    c = [block(a, (x0, 0, -BACK), (x1, p["lid_t"], 0)), block(f"Lip {nth}", (x0, -LIP_H, z1 - LIP), (x1, 0, z1), "join", a),
         block(b, (x0, y0, -WALL), (x1, 0, 0)), block(f"Foot {nth}", (x0, y0, -BACK), (x1, y0 + FOOT, -WALL), "join", b)]
    wide = x1 - x0
    pocket = (p["hook_w"] + p["gap"]) * (s["deep"] - p["bar"]) * p["hook"]
    return c + latch(p, a, b, nth), {a: wide * (p["lid_t"] * BACK + LIP * LIP_H) + v["AddA"][0],
                                     b: wide * (-y0 * WALL + FOOT * (BACK - WALL)) + v["AddB"][0] - pocket}


def move(body, x=0.0, y=0.0, z=0.0):
    return ("solid.move", {"bodies": [body], "translate": [round(x, 6), round(y, 6), round(z, 6)]})


def stops(body, spots):
    """Take a body to each spot, counted from where it started, and check it touches nothing."""
    c, here = [], (0.0, 0.0, 0.0)
    for spot in spots:
        c += [move(body, *(b - a for a, b in zip(here, spot))), ("inspect.interference", {})]
        here = spot
    return c


def shared(p, x=0.0, y=0.0, z=0.0):
    """What lid and box have in common after moving the closed lid."""
    return pair(p)[0] + [move("Lid", x, y, z), ("solid.combine", {"target": "Lid", "tools": ["Box"], "operation": "intersect"})]


def bent(p):
    """The arm without its root, turned about the end of the rounding until the hook's near edge is out by `bend`. It goes
    all the way in, and stays inside CutB when the box is solid in front. Then a finger-sized rod behind the tab."""
    s = shape(p)
    x0, x1, deep = s["root_x"] - p["root_w"] - 5, s["end_x"] + 5, -(s["deep"] + FLOOR + p["pad"] + 4)
    c = [block("Box", (x0, deep, -WALL), (x1, 0, 30)), ("component.insert_design", {"path": "part.sc", "name": "Latch", "parameters": units(p)}),
         ("solid.combine", {"target": "Box", "tools": ["CutB"], "operation": "cut"}),
         block("Without root", (x0, -50, -50), (s["bend_x"], 50, 50), "cut", "AddA")]
    # The box is solid out to z = 30: CutB alone carves the room, and leaves the catch with its pocket standing.
    touch = ("inspect.interference", {"bodies": ["AddA"], "against": ["Box"]})
    c += [("solid.move", {"bodies": ["AddA"], "axis": [0, 1, 0], "origin": [s["bend_x"], 0, s["inner"]], "angle": f"{-degrees(asin(p['hook'] / p['arm_l']))} deg"}), touch]
    for _ in range(int(s["drop"]) + 2):
        c += [move("AddA", y=1), touch]
    return c


def finger_rod(p):
    s, r = shape(p), p["finger"] / 2 - 0.01
    rod = ("solid.cylinder", {"diameter": 2 * r, "height": s["drop"], "base": [s["end_x"] + 0.21 * p["finger"], -s["drop"], p["finger"] / 2], "axis": [0, 1, 0],
                              "operation": "new", "body_name": "Finger"})
    return pair(p)[0] + [rod, ("inspect.interference", {})]


def checks(hw, fits):
    d = defaults(fits)
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    stiff = {**d, "arm_l": RANGES["arm_l"][0], "arm_t": RANGES["arm_t"][1], "hook": RANGES["hook"][1]}
    loose = {**d, "hook": RANGES["hook"][0], "gap": RANGES["gap"][1]}
    limit = fits["snap_strain"]["along_layers"]["value"]
    strain = lambda p: 150 * p["arm_t"] * p["hook"] / p["arm_l"] ** 2
    assert strain(stiff) < limit, "a combination inside RANGES bends the arm past the strain limit"
    assert loose["hook"] - loose["gap"] >= 0.5 - 1e-9, "a combination inside RANGES leaves almost no overlap"

    for what, p in (("calculated size", d), ("low end of every range", low), ("high end of every range", high)):
        yield what, [("component.insert_design", {"path": "part.sc", "parameters": units(p)})], volumes(p)
    short = {**high, "finger": RANGES["finger"][0]}
    yield "shortest release tab", [("component.insert_design", {"path": "part.sc", "parameters": units(short)})], volumes(short)
    probe = ("solid.box", {"length": "bend + overlap", "width": "overlap_least", "height": "strain_percent*1 mm", "corner": [100, 0, 0], "body_name": "Numbers"})
    yield f"the parameters show {strain(d):.2f} % strain, and {strain(stiff):.2f} % at worst (limit {limit})", commands(hw, fits, stiff) + [probe], {
        **volumes(stiff), "Numbers": (2 * stiff["hook"] - stiff["gap"] / 2) * (stiff["hook"] - stiff["gap"]) * strain(stiff)}

    for what, p in (("default", d), ("low end", low), ("high end", high), ("least overlap", loose), ("most strain", stiff), ("shortest tab", short)):
        s, g, e = shape(p), p["gap"], 0.005
        c, want = pair(p)
        yield f"{what}: closed without touching, with the gap on every side", c + [("inspect.interference", {})] + stops("Lid", [
            (g / 2 - e, 0, 0), (e - g / 2, 0, 0), (0, g - e, 0), (0, 0, g / 2 - e), (0, 0, e - g / 2), (0, 0, 0)]), want
        yield f"{what}: pulled open, the hook is held", shared(p, y=g + 0.5), {"Lid": p["hook_w"] * s["overlap"] * 0.5}
        yield f"{what}: still held with all the play used up", shared(p, y=g + 0.5, z=g / 2 - e), {"Lid": p["hook_w"] * (p["hook"] - g + e) * 0.5}
        yield f"{what}: the bent arm goes in and has room", bent(p), None
        yield f"{what}: a finger fits behind the tab", finger_rod(p), None
    s, g = shape(d), d["gap"]
    yield "default: without bending it can't pass", shared(d, y=g + s["low"] - d["bar"] - g + 0.1), {
        "Lid": d["hook_w"] * s["overlap"] * (LAND + s["overlap"] / tan(radians(d["ramp_angle"])) / 2)}
    yield "default: the pocket is no wider than its gap", shared(d, x=g / 2 + 0.1), {
        "Lid": 0.1 * s["overlap"] * (LAND + s["overlap"] / tan(radians(d["ramp_angle"])) / 2)}

    # Two latches on an upright box: X along the front, Y up, Z towards the viewer (-Y).
    v, n, t = volumes(d), 160.0, d["lid_t"]
    c = [block("Lid", (0, 0, 30), (n, 40, 30 + t)), block("Box", (0, 0, 0), (n, 40, 30))]
    for i, x in enumerate((50, 130), 1):
        c += latch(d, "Lid", "Box", i, matrix=[1, 0, 0, x, 0, 0, -1, 0, 0, 1, 0, 30])
    pocket = (d["hook_w"] + g) * (s["deep"] - d["bar"]) * d["hook"]
    yield "two latches on an upright box", c + [("inspect.interference", {})] + stops("Lid", [(0, 0, g - 0.005), (0, 0, 0)]), {
        "Lid": n * 40 * t + 2 * v["AddA"][0], "Box": n * 40 * 30 + 2 * v["AddB"][0] - 2 * pocket}
    c, want = plate(fits)
    yield "test pieces before their labels", c, want


def label(name, body, text, at, face_y, p):
    """Engrave on a face that looks up on the bed. up = +1 for the box piece, -1 for the lid piece."""
    up = 1 if body.startswith("Box") else -1
    return [("sketch.create", {"plane": {"origin": [at[0], face_y, at[1]], "x_dir": [1, 0, 0], "y_dir": [0, 0, -up]}, "name": name}),
            ("sketch.text", {"text": text, "at": [0, 0], "height": 4.0, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
            ("sketch.finish", {}),
            ("solid.extrude", {"sketch": name, "distance": -0.6, "operation": "cut", "targets": [body], "name": "Engrave " + name})]


def plate(fits, labels=False):
    """Three pairs, each lid piece upside down and each box piece upright, as real ones print."""
    c, want = [], {}
    for i, hook in enumerate(HOOKS, 1):
        p = {**defaults(fits), "hook": hook}
        s = shape(p)
        a, b = f"Lid {hook:g}", f"Box {hook:g}"
        own, v = pair(p, a, b, i)
        want.update(v)
        c += own
        floor = -(s["deep"] + FLOOR + p["pad"] + 4)
        if labels:
            c += label(f"Label lid {hook:g}", a, f"{hook:g}", (-8, -10.6), 0, p) + label(f"Label box {hook:g}", b, f"{hook:g}", (-8, -8.5), floor + FOOT, p)
        spin = ("solid.move", {"axis": [1, 1, 1], "origin": [0, 0, 0], "angle": "120 deg"})          # X to Y, Y to Z, Z to X
        x = (i - 1) * 48.0
        c += [(spin[0], {"bodies": [a, b], **spin[1]}), ("solid.move", {"bodies": [a], "axis": [0, 1, 0], "origin": [0, 0, 0], "angle": "180 deg"}),
              move(a, x, 0, p["lid_t"]), move(b, x + 31, 0, -floor)]
    return c, want


def printable(hw, fits):
    return plate(fits, labels=True)[0], None


def cutaway(hw, fits):
    return 0.0


def assembled(hw, fits):
    """A closed box front with its lid."""
    d = defaults(fits)
    return [block("Lid", (0, 0, 25), (60, 22, 25 + d["lid_t"])), block("Box", (0, 0, 0), (60, 22, 25)),
            *latch(d, "Lid", "Box", matrix=[1, 0, 0, 38, 0, 0, -1, 0, 0, 1, 0, 25]), ("inspect.interference", {})]


def loads(hw, fits):
    """For tools/strength.py."""
    p = defaults(fits)
    s = shape(p)
    return [{"name": "Closed lid pulled up", "note": "Pulling the lid without touching the tab, so the catch holds the hook. The lid is held at its back.",
             "commands": pair(p)[0], "remove": ["Box"], "force": (0, -1, 0), "up": {"lid upside down": (0, -1, 0)},
             "held": lambda x, y, z, a, b, c: z < -BACK + 0.01,
             "push": lambda x, y, z, a, b, c: (abs(x) < p["hook_w"] / 2 + 0.01) & (abs(y + p["bar"] + p["gap"]) < 0.01) & (b > 0.9),
             "cut": ("y", 0.3, "below"), "look": (0.35, 1, 0.75), "top": (0, 0, -1)}]
