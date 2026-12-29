"""Twist lock (bayonet) for round parts: push in, turn about 36 degrees, and it clicks.

Origin: on the axis, in the plane where the two parts meet. The plug (A) goes down into the socket (B), +Z points out of the socket. Drawn locked.
Bodies: AddA (tube with three lugs and three spring fingers, joins to the lid above), AddB (collar round the socket, stands on part B), CutB (everything to remove from B).
It locks clockwise, seen from the lid. Lug 1 is at +X when locked, finger 1 at -X.

Lugs and the ledge above them slope at 45 degrees, so both sides print without supports. A finger is a strip of the plug's wall between two slits. It prints standing, so
its length follows from the strain limit ACROSS the layers. It can't bend further than its bump is high, because the socket is round it.
"""
from math import acos, asin, cos, degrees, pi, radians, sin, sqrt

LUGS = 3
CREST, ROOM = 1.5, 0.4                           # flat outside of a lug; free space below it
SINK, OUT, FLOOR = 1.0, 0.5, 0.5                 # plug into the lid; cut above the socket; space below the plug
PAST = 5.0                                       # degrees a locked lug is past the way in
SLIT, TOP = 1.0, 1.0                             # width of the slits; whole tube above them
BUMP, FLAT, CONE, DENT, TALL = 1.5, 1.0, 1.0, 0.25, 0.5     # bump: radius, straight part, cone at each end. Dimple: wider all round, taller at each end
END, CHAMFER, LEAD = 1.0, 0.4, 0.4               # tube past the bump; chamfer at its end; chamfer of the socket's mouth
TURN = 180 / pi
CURVE = 5.5                                      # a finger is curved, so its inside corners are further from its middle than half the wall: strain as if thicker by width^2 / (CURVE x radius)
NARROW = 0.9                                     # a finger is at most this share of the tube's inside radius, to stay clear of the lugs
RANGES = {"d": (20.0, 120.0), "wall": (1.2, 2.4), "lug": (1.2, 2.5), "lug_angle": (15.0, 40.0), "cover": (1.5, 5.0), "finger": (4.5, 8.0), "click": (0.2, 0.5), "collar": (1.6, 5.0),
          "gap": (0.3, 0.6), "slack": (0.0, 0.4)}
OVERHANG = (12.0, "ends of the spring slits, 1 wide, and roofs of the dimples, 0.6 deep")


def defaults(fits):
    return {"d": 40.0, "wall": 1.6, "lug": 1.6, "lug_angle": 30.0, "cover": 2.0, "finger": 6.0, "click": 0.3, "collar": 2.0,
            "gap": fits["joint_gap"]["peg_sliding"]["value"], "slack": fits["snap_fit"]["slack"]["value"]}


def unit(k):
    return "deg" if k.endswith("angle") else "mm"


def limit(fits):
    return fits["snap_strain"]["across_layers"]["value"]


def shape(p, fits):
    r, g = p["d"] / 2, p["gap"]
    s = {"r": r, "ri": r - p["wall"], "rb": r + g / 2, "side": g / p["d"] * TURN}
    s["wide"] = min(p["finger"], NARROW * s["ri"])
    s["turn"] = p["lug_angle"] + 2 * s["side"] + PAST
    s["low"] = p["cover"] + 2 * p["lug"] + CREST                 # lower end of a lug
    s["pit"] = s["low"] + ROOM
    s["roof"] = p["cover"] + g / 2 - p["slack"]                  # where the ledge starts at the bore
    s["bend"] = p["click"] + g / 2
    s["arm_l"] = sqrt(150 * (p["wall"] + s["wide"] ** 2 / (CURVE * s["ri"])) * s["bend"] / limit(fits))
    s["root"] = TOP + SLIT / 2
    s["bump"] = max(s["root"] + s["arm_l"], s["pit"] + 0.5 + BUMP_H / 2 + TALL)
    s["h"] = s["bump"] + BUMP_H / 2 + END
    s["deep"] = s["h"] + FLOOR
    s["axis"] = r - BUMP + s["bend"]                             # of a bump, from the middle
    s["outer"] = s["rb"] + p["lug"] + p["collar"]
    return s


BUMP_H = FLAT + 2 * CONE


# ---- Volumes from plane geometry, independent of the CAD

def turned(a, b, high, angle, n=2000):
    """A shape turned through `angle` degrees: from radius a to b, high(radius) tall."""
    return radians(angle) * sum((a + (i + 0.5) * (b - a) / n) * high(a + (i + 0.5) * (b - a) / n) for i in range(n)) * (b - a) / n


def stick_out(rb, at, r, n=600):
    """Area of a circle of radius rb, its middle at distance `at`, that lies outside a circle of radius r. In strips between the points where they cross."""
    if at + rb <= r:
        return 0.0
    cross = (r * r + at * at - rb * rb) / (2 * at)
    assert cross >= at, "more than half of the bump would stick out"
    top = sqrt(r * r - cross * cross)
    return sum(at + sqrt(rb * rb - y * y) - sqrt(r * r - y * y) for y in (-top + (i + 0.5) * 2 * top / n for i in range(n))) * 2 * top / n


def bump_volume(s, r):
    """One bump, as far as it is outside radius r."""
    n = 200
    return stick_out(BUMP, s["axis"], r) * FLAT + 2 * sum(stick_out(BUMP - (i + 0.5) * CONE / n, s["axis"], r) for i in range(n)) * CONE / n


def lug_high(p, s, x):
    return CREST + 2 * (p["lug"] - (x - s["r"]))


def volumes(p, fits):
    s = shape(p, fits)
    r, ri, rb, l = s["r"], s["ri"], s["rb"], p["lug"]
    tube = pi * (r * r - ri * ri) * (s["h"] + SINK) - pi * (r * CHAMFER ** 2 - CHAMFER ** 3 / 3)
    lugs = LUGS * turned(r, r + l, lambda x: lug_high(p, s, x), p["lug_angle"])
    n, y0, slits = 400, s["wide"] / 2, 0.0
    for i in range(n):
        y = y0 + (i + 0.5) * SLIT / n
        long = lambda R: sqrt(R * R - y * y) - sqrt(ri * ri - y * y)
        end = sum(max(0.0, long(r - (k + 0.5) * CHAMFER / 20)) for k in range(20)) * CHAMFER / 20
        slits += (long(r) * (s["h"] - CHAMFER - s["root"] + sqrt(max(0.0, SLIT ** 2 / 4 - (y - y0 - SLIT / 2) ** 2))) + end) * SLIT / n
    a = tube + lugs - 2 * LUGS * slits + LUGS * bump_volume(s, r)
    room, way = s["turn"] + p["lug_angle"] + 2 * s["side"], p["lug_angle"] + 2 * s["side"]
    b = pi * rb * rb * (s["deep"] + OUT) + pi * (rb * LEAD ** 2 + LEAD ** 3 / 3) * (1 - LUGS * way / 360)
    b += LUGS * (turned(rb, rb + l, lambda x: s["pit"] - s["roof"] - (x - rb), room) + turned(rb, rb + l, lambda x: s["roof"] + (x - rb) + OUT, way))
    b += LUGS * stick_out(BUMP + DENT, s["axis"], rb) * (BUMP_H + 2 * TALL)
    return {"AddA": a, "AddB": pi * s["outer"] ** 2 * s["deep"], "CutB": b}


def commands(hw, fits):
    d, lim = defaults(fits), limit(fits)
    notes = {"d": "Outside diameter of the plug's tube, without lugs.", "wall": "Wall of the plug's tube, and so the thickness of its fingers.", "lug": "How far the lugs stick out.", "lug_angle": "Width of a lug.",
             "cover": "Plastic above the ledge at the bore, which carries the pull.", "finger": "Width of a spring finger. Less on a small plug: see finger_w.", "click": "How far a finger is pressed in while turning. More clicks harder and makes the plug longer.",
             "collar": "Wall of the collar outside the lugs.", "gap": "TOTAL play of the plug in the socket, on the diameter. peg_sliding in fits.yaml.", "slack": "How far the locked parts can move apart. snap_fit in fits.yaml."}
    c = [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **u}) for n, e, note, u in [
        ("bore_r", "d/2 + gap/2", "radius of the socket", {}), ("side_angle", f"gap/d*{TURN:.10f} deg", "play beside a lug", {}), ("turn_angle", f"lug_angle + 2*side_angle + {PAST} deg", "how far it turns to lock", {}),
        ("low", f"cover + 2*lug + {CREST} mm", "lower end of the lugs", {}), ("pit", f"low + {ROOM} mm", "floor of the groove they turn in", {}), ("roof", "cover + gap/2 - slack", "where the ledge starts, at the bore", {}),
        ("bend", "click + gap/2", "most a finger bends: the bump pressed in level with the tube", {}),
        ("finger_w", f"min(finger; {NARROW}*(d/2 - wall))", "real width of a finger: less on a small plug", {}),
        ("arm_l", f"sqrt({150 / lim:.9f}*(wall + finger_w*finger_w/({CURVE}*(d/2 - wall)))*bend)", f"length of a finger, for at most {lim:g} % strain across the layers", {}),
        ("bump_z", f"max({TOP + SLIT / 2} mm + arm_l; pit + {0.5 + BUMP_H / 2 + TALL} mm)", "middle of the bumps, below the mouth", {}), ("plug_h", f"bump_z + {BUMP_H / 2 + END} mm", "how far the plug goes in", {}),
        ("socket_h", f"plug_h + {FLOOR} mm", "depth of the socket, and height of the collar", {}), ("bump_at", f"d/2 - {BUMP} mm + bend", "axis of a bump, from the middle", {}),
        ("collar_d", "2*(bore_r + lug + collar)", "outside of the collar", {})]]

    def sector(name, points, start, angle):
        """Three equal pieces: a shape of (radius, height) points turned through `angle`, from `start`."""
        return [("sketch.create", {"plane": "XZ", "name": f"{name} outline"}), ("sketch.line", {"points": [[x, f"-({z})"] for x, z in points], "closed": True}), ("sketch.finish", {}),
                ("solid.revolve", {"sketch": f"{name} outline", "axis": "Z", "angle": angle, "operation": "new", "body_name": name, "name": name}),
                ("solid.move", {"bodies": [name], "axis": [0, 0, 1], "origin": [0, 0, 0], "angle": start, "name": f"Turn {name}"})] + three(name)

    def three(name):
        return [("solid.pattern.circular", {"bodies": [name], "axis": "Z", "count": LUGS, "name": f"Three {name}"})]

    def all_(name):
        return [name] + [f"{name} ({i})" for i in range(2, LUGS + 1)]

    def round_(kind, body, name, d1, z, h, op="join", d2=None, x=0):
        return (f"solid.{kind}", {"diameter": d1, **({"top_diameter": d2} if d2 else {}), "height": h, "base": [x, 0, z], "operation": op, "name": name, **({"body_name": body} if op == "new" else {"targets": [body]})})

    # The plug: solid first, then bored
    c += [round_("cylinder", "AddA", "Tube", "d", f"{CHAMFER} mm - plug_h", f"plug_h + {SINK - CHAMFER} mm", "new"), round_("cone", "AddA", "Tube end", f"d - {2 * CHAMFER} mm", "-plug_h", f"{CHAMFER} mm", d2="d")]
    c += sector("Lug", [("d/2 - 0.5 mm", "-cover"), ("d/2", "-cover"), ("d/2 + lug", "-cover - lug"), ("d/2 + lug", f"-cover - lug - {CREST} mm"), ("d/2", "-low"), ("d/2 - 0.5 mm", "-low")], "-lug_angle/2", "lug_angle")
    c += [round_("cylinder", "Bump", "Bump", f"{2 * BUMP} mm", f"-bump_z - {FLAT / 2} mm", f"{FLAT} mm", "new", x="-bump_at"),
          round_("cone", "Bump", "Bump below", f"{2 * (BUMP - CONE)} mm", f"-bump_z - {BUMP_H / 2} mm", f"{CONE} mm", d2=f"{2 * BUMP} mm", x="-bump_at"),
          round_("cone", "Bump", "Bump above", f"{2 * BUMP} mm", f"-bump_z + {FLAT / 2} mm", f"{CONE} mm", d2=f"{2 * (BUMP - CONE)} mm", x="-bump_at"), *three("Bump"),
          ("solid.combine", {"target": "AddA", "tools": all_("Lug") + all_("Bump"), "operation": "join", "name": "Join lugs and bumps"}),
          round_("cylinder", "AddA", "Inside", "d - 2*wall", "-plug_h - 1 mm", f"plug_h + {SINK + 1} mm", "cut")]
    for i, y in enumerate(("finger_w/2", f"-finger_w/2 - {SLIT} mm"), 1):
        n = f"Slit {i} "
        c += [("solid.box", {"length": "wall + bend + 3 mm", "width": f"{SLIT} mm", "height": f"plug_h + 1 mm - {TOP + SLIT / 2} mm", "corner": ["-d/2 - bend - 1 mm", y, "-plug_h - 1 mm"], "operation": "new", "body_name": n.strip(), "name": n.strip()}),
              ("solid.cylinder", {"diameter": SLIT, "height": "wall + bend + 3 mm", "base": ["-d/2 - bend - 1 mm", f"{y} + {SLIT / 2} mm", f"-{TOP + SLIT / 2} mm"], "axis": [1, 0, 0], "operation": "join", "targets": [n.strip()], "name": f"{n}end"}), *three(n.strip())]
    c.append(("solid.combine", {"target": "AddA", "tools": all_("Slit 1") + all_("Slit 2"), "operation": "cut", "name": "Cut slits"}))
    # The socket
    c += [round_("cylinder", "AddB", "Collar", "collar_d", "-socket_h", "socket_h", "new"), round_("cylinder", "CutB", "Bore", "2*bore_r", "-socket_h", f"socket_h + {OUT} mm", "new"),
          round_("cone", "CutB", "Mouth", "2*bore_r", f"-{LEAD} mm", f"{LEAD} mm", d2=f"2*bore_r + {2 * LEAD} mm")]
    c += sector("Groove", [("bore_r - 0.5 mm", "-roof"), ("bore_r", "-roof"), ("bore_r + lug", "-roof - lug"), ("bore_r + lug", "-pit"), ("bore_r - 0.5 mm", "-pit")], "-lug_angle/2 - side_angle", "turn_angle + lug_angle + 2*side_angle")
    c += sector("Way in", [("bore_r - 0.5 mm", f"0*roof + {OUT} mm"), ("bore_r + lug", f"0*roof + {OUT} mm"), ("bore_r + lug", "-pit"), ("bore_r - 0.5 mm", "-pit")], "turn_angle - lug_angle/2 - side_angle", "lug_angle + 2*side_angle")
    c += [round_("cylinder", "Dimple", "Dimple", f"{2 * (BUMP + DENT)} mm", f"-bump_z - {BUMP_H / 2 + TALL} mm", f"{BUMP_H + 2 * TALL} mm", "new", x="-bump_at"), *three("Dimple"),
          ("solid.combine", {"target": "CutB", "tools": all_("Groove") + all_("Way in") + all_("Dimple"), "operation": "join", "name": "Join grooves"})]
    return c


def insert(p, name="Lock", **where):
    return ("component.insert_design", {"path": "part.sc", "name": name, "parameters": {k: f"{v} {unit(k)}" for k, v in p.items()}, **where})


def socket(p, fits):
    """Plug and finished socket, locked. Also the socket's volume."""
    v, s = volumes(p, fits), shape(p, fits)
    above = pi * s["rb"] ** 2 * OUT + LUGS * turned(s["rb"], s["rb"] + p["lug"], lambda x: OUT, p["lug_angle"] + 2 * s["side"])
    return [insert(p), ("solid.combine", {"target": "AddB", "tools": ["CutB"], "operation": "cut"})], v["AddB"] - v["CutB"] + above


def checks(hw, fits):
    touch = ("inspect.interference", {})
    d = defaults(fits)
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    cases = [("default", d), ("20 mm", {**d, "d": 20.0}), ("100 mm", {**d, "d": 100.0}), ("low end of every range", low), ("high end of every range", high), ("smallest, everything else large", {**high, "d": 20.0}), ("largest, everything else small", {**low, "d": 120.0})]
    turn = lambda a: ("solid.move", {"bodies": ["AddA"], "axis": [0, 0, 1], "origin": [0, 0, 0], "angle": f"{a} deg"})
    up = lambda z: ("solid.move", {"bodies": ["AddA"], "translate": [0, 0, z]})
    for what, p in cases:
        s, v = shape(p, fits), volumes(p, fits)
        assert 120 - s["turn"] - p["lug_angle"] - 2 * s["side"] >= 15, f"{what}: too little plastic between the grooves"
        assert p["lug_angle"] / 2 + degrees(asin((s["wide"] / 2 + SLIT) / s["ri"])) < 58, f"{what}: a slit cuts into a lug"
        assert degrees(asin((BUMP + DENT) / s["rb"])) < s["turn"] - 5, f"{what}: unlocked, the bump is still in its dimple"
        yield what, [insert(p)], v
        both, solid = socket(p, fits)
        yield f"{what}: locked, touching nothing", both + [touch], {"AddA": v["AddA"], "AddB": solid}
        # The bumps are elastic: without them the plug must turn and lift out freely
        smooth = [("solid.cylinder", {"diameter": 4 * s["r"], "height": BUMP_H + 0.4, "base": [0, 0, -s["bump"] - BUMP_H / 2 - 0.2], "operation": "new", "body_name": "Ring"}),
                  ("solid.cylinder", {"diameter": 2 * s["r"], "height": BUMP_H + 2, "base": [0, 0, -s["bump"] - BUMP_H / 2 - 1], "operation": "cut", "targets": ["Ring"]}), ("solid.combine", {"target": "AddA", "tools": ["Ring"], "operation": "cut"})]
        way = []
        for _ in range(4):
            way += [turn(s["turn"] / 4), touch]
        for _ in range(4):
            way += [up(s["low"] / 4 + 0.1), touch]
        yield f"{what}: turns {s['turn']:.1f} degrees and lifts out, touching nothing", both + smooth + ([up(0.001)] if p["slack"] else []) + [touch] + way, None
        if p["slack"]:
            yield f"{what}: locked, lifted by 95 % of its slack", both + smooth + [up(0.95 * p["slack"]), touch], None
        share = lambda move: both + smooth + move + [("solid.combine", {"target": "AddA", "tools": ["AddB"], "operation": "intersect"})]
        pieces = lambda total: {("AddA" if i == 0 else f"AddA ({i})"): total / LUGS for i in range(LUGS)}
        yield f"{what}: pulled further, the lugs hold by the calculated volume", share([up(p["slack"] + 0.2)]), pieces(LUGS * turned(s["rb"], s["r"] + p["lug"], lambda x: 0.2, p["lug_angle"]))
        yield (f"{what}: turned too far, the lugs stop by the calculated volume", share([turn(-s["side"] - 3)]),
               pieces(LUGS * turned(s["rb"], s["r"] + p["lug"], lambda x: lug_high(p, s, x), 3.0)))
        yield (f"{what}: turned open, the bumps press on the bore by the calculated volume", both + [turn(s["turn"]), ("solid.combine", {"target": "AddA", "tools": ["AddB"], "operation": "intersect"})], pieces(LUGS * bump_volume(s, s["rb"])))


TEST = {"d": 30.0}
BASE = 2.4


def pair(p, fits):
    """A plug under a square lid and a socket on a square base, in place and locked. The squares line up when it is locked."""
    s, (c, solid) = shape(p, fits), socket(p, fits)
    a = 2 * s["outer"] + 2
    c = c + [("solid.box", {"length": a, "width": a, "height": BASE, "corner": [-a / 2, -a / 2, 0], "operation": "new", "body_name": "Lid"}), ("solid.combine", {"target": "Lid", "tools": ["AddA"], "operation": "join"}),
             ("solid.box", {"length": a, "width": a, "height": BASE, "corner": [-a / 2, -a / 2, -s["deep"] - BASE], "operation": "new", "body_name": "Socket"}), ("solid.combine", {"target": "Socket", "tools": ["AddB"], "operation": "join"})]
    v = volumes(p, fits)["AddA"] - pi * (s["r"] ** 2 - s["ri"] ** 2) * SINK
    return c, {"Lid": a * a * BASE + v, "Socket": a * a * BASE + solid}, a


def printable(hw, fits):
    p = {**defaults(fits), **TEST}
    s = shape(p, fits)
    c, want, a = pair(p, fits)
    return c + [("solid.move", {"bodies": ["Socket"], "translate": [0, 0, s["deep"] + BASE]}), ("solid.move", {"bodies": ["Lid"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg"}),
                ("solid.move", {"bodies": ["Lid"], "translate": [a + 5, 0, BASE]})], want


def assembled(hw, fits):
    """Locked, cut through a lug (right) and a spring finger (left)."""
    return pair({**defaults(fits), **TEST}, fits)[0] + [("inspect.interference", {})]


SECTION = "y=0,flip"


def loads(hw, fits):
    """For tools/strength.py."""
    p = defaults(fits)
    s = shape(p, fits)
    far = lambda x, y: (x * x + y * y) ** 0.5
    third = lambda x, y: sum((x * cos(q) + y * sin(q) > far(x, y) * cos(radians(p["lug_angle"] / 2))) for q in (0, 2 * pi / 3, 4 * pi / 3)) > 0
    ups = {"standing, as it prints": (0, 0, 1)}
    note = " 40 mm, all three lugs carrying alike: a crooked pull puts more on one. **Not simulated:** twisting it hard, and the parts it is joined to."
    return [{"name": "Lid pulled straight off, the plug", "note": "The plug is held at its top and the ledge pushes on the lugs, square to their slope." + note, "commands": [insert(p)], "remove": ["AddB", "CutB"],
             "force": (0, 0, -1), "square": True, "up": ups, "look": (1, -0.6, 0.5), "held": lambda x, y, z, a, b, c: z > SINK - 0.01,
             "push": lambda x, y, z, a, b, c: (c > 0.6) & (c < 0.8) & (far(x, y) > s["rb"]) & (z > -s["low"]) & (z < 0)},
            {"name": "Lid pulled straight off, the socket", "note": "The collar is held at its foot and the lugs push up on the ledge." + note, "commands": socket(p, fits)[0], "remove": ["AddA"],
             "force": (0, 0, 1), "square": True, "up": ups, "cut": ("y", 0.0, "above"), "look": (0.4, -1, 0.5), "held": lambda x, y, z, a, b, c: z < -s["deep"] + 0.01,
             "push": lambda x, y, z, a, b, c: (c < -0.6) & (c > -0.8) & (far(x, y) > s["rb"]) & (far(x, y) < s["r"] + p["lug"]) & (z > -s["pit"]) & third(x, y)}]
