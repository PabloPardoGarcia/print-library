"""Round jar with a screw-on lid and a coarse printed thread. No hardware.

Origin: middle of the jar's underside. The lid is in place: its top lies on the jar's rim. The thread is right-handed with two starts, so one turn
moves the lid by 2 x pitch.

Each ridge is three quarters of a turn long, a trapezium with 45 degree flanks and a flat crest. The lid's ridges lie half a pitch below the jar's:
their upper flanks pull on the undersides of the jar's when the lid is tight. The jar has the plain size; the whole gap is in the lid.
"""
from math import acos, cos, pi, radians, sin, sqrt

TURN = 270.0                                     # length of a ridge, in degrees. Fixed: the cuts at its ends lie on the X and Y axes
CREST = 0.8                                      # least width of a ridge's crest, and of the bottom between two ridges
ABOVE, BELOW = 1.2, 1.0                          # room from the jar's ridges to its rim, and from the lid's ridges to its lower end
RIM, ENTRY, SOFTEN = 0.6, 0.6, 0.3               # chamfers: outside of the rim, inside and outside of the lid's lower end
LOW, SLOPE = 0.4, 0.75                           # a ridge ends this high, and grows from there by SLOPE mm per mm
ROOT = 0.5                                       # how far a ridge reaches into its wall
FLUTE_R, FLUTE_EVERY = 2.0, 8.0                  # grip: radius of a groove, distance between grooves

RANGES = {"inner_d": (20.0, 120.0), "inner_h": (20.0, 200.0), "wall": (1.6, 4.0), "floor_t": (1.2, 5.0), "pitch": (4.0, 8.0), "thread_h": (0.8, 2.4),
          "gap": (0.2, 1.0), "edge": (0.4, 1.0), "grip": (0.0, 1.2)}
WARNINGS = {"Flute": "cuts nothing when grip is 0, by design", "Flutes": "cuts nothing when grip is 0, by design"}

OVERHANG = (0.5, "none by design: the flanks are 45 degrees. Some of the flat triangles that stand for them in test.3mf reach 46.2")
TEST_SIZE = {"inner_d": 24.0, "inner_h": 30.0, "wall": 1.6, "floor_t": 1.2}
TEST_GAPS = [0.3, 0.5, 0.7]
LABEL = 0.6                                      # depth of the numbers, in a lid of 1.2
MIN_WALL = 0.5                                   # measured slantwise through the corner of a ridge's low end. Calculated: walls 1.6, under a number 0.6


def defaults(fits):
    return {"inner_d": 50.0, "inner_h": 40.0, "wall": 2.0, "floor_t": 2.0, "pitch": 4.5, "thread_h": 1.2,
            "gap": fits["screw_thread"]["gap"]["value"], "edge": 0.6, "grip": 0.8}


# ---- Sizes and volumes from plane geometry, independent of the CAD

def shape(p):
    s = {"neck": p["inner_d"] / 2 + p["wall"], "depth": min(p["thread_h"], p["pitch"] / 2 - CREST), "top": p["floor_t"] + p["inner_h"], "lead": 2 * p["pitch"]}
    s["foot"], s["crest"] = p["pitch"] / 4 + s["depth"] / 2, p["pitch"] / 4 - s["depth"] / 2          # half widths of the jar's ridge
    s["tip"] = s["crest"] + p["gap"] / 2 - p["gap"] / sqrt(2)                                        # and of the crest of the lid's ridge
    s["first"] = s["top"] - ABOVE - s["foot"] - s["lead"] * TURN / 360                               # height where the jar's ridges start
    s["skirt"] = s["first"] - p["pitch"] / 2 - s["foot"] - BELOW                                     # lower end of the lid
    s["bore"] = s["neck"] + s["depth"] + p["gap"] / 2                                                # inside radius of the lid
    s["outer"] = s["bore"] + p["wall"] + p["grip"]
    s["flutes"] = int(2 * pi * s["outer"] / FLUTE_EVERY + 0.5)
    return s


def tapered(angle, start, inward):
    """Radius at which the slanted cut at the end of a ridge is met, `angle` radians from that end."""
    down = cos(angle) + (SLOPE if inward else -SLOPE) * sin(angle)
    return start / down if down > 0 else float("inf")


def jar_ridge(p, s, angle, r):
    """Half the width of the jar's ridge at radius r, `angle` degrees from its start. 0 = no plastic."""
    if not 0 <= angle <= TURN or not s["neck"] < r < s["neck"] + s["depth"]:
        return 0.0
    near = radians(min(angle, TURN - angle))
    return s["foot"] - (r - s["neck"]) if near > 0.6 or r < tapered(near, s["neck"] + LOW, False) else 0.0


def lid_ridge(p, s, angle, r):
    if not 0 <= angle <= TURN or not s["bore"] - s["depth"] < r < s["bore"]:
        return 0.0
    near = radians(min(angle, TURN - angle))
    return s["tip"] + r - (s["bore"] - s["depth"]) if near > 0.6 or r > tapered(near, s["bore"] - LOW, True) else 0.0


def steps(a, b, n):
    return ((a + (i + 0.5) * (b - a) / n, (b - a) / n) for i in range(n))


def ridge_volume(p, lid):
    """One ridge, outside the wall it stands on. The tapered ends in thin slices, the rest exact (Pappus)."""
    s = shape(p)
    a, b = (s["bore"] - s["depth"], s["bore"]) if lid else (s["neck"], s["neck"] + s["depth"])
    k, c = (1, s["tip"] - a) if lid else (-1, s["foot"] + a)                                         # half width = c + k r
    area = lambda lo, hi: c * (hi * hi - lo * lo) + 2 * k * (hi ** 3 - lo ** 3) / 3 if hi > lo else 0.0   # integral of 2 x half width x r
    end = 0.6                                    # radians, well past the taper
    slices = sum((area(max(a, tapered(t, b - LOW, True)), b) if lid else area(a, min(b, tapered(t, a + LOW, False)))) * dt for t, dt in steps(0, end, 4000))
    return 2 * slices + area(a, b) * (radians(TURN) - 2 * end)


def cone(r1, r2, h):
    return pi * h / 3 * (r1 * r1 + r1 * r2 + r2 * r2)


def flute(p, s, r):
    """Area one groove takes from a disc of radius r."""
    d, q = s["outer"] + FLUTE_R - p["grip"], FLUTE_R
    if r + q <= d:
        return 0.0
    a, b = acos((d * d + r * r - q * q) / (2 * d * r)), acos((d * d + q * q - r * r) / (2 * d * q))
    return r * r * (a - sin(2 * a) / 2) + q * q * (b - sin(2 * b) / 2)


def volumes(p):
    s, e = shape(p), p["edge"]
    n, o, b = s["neck"], s["outer"], s["bore"]
    jar = pi * n * n * (s["top"] - e - RIM) + cone(n - e, n, e) + cone(n - RIM, n, RIM) - pi * p["inner_d"] ** 2 / 4 * p["inner_h"]
    end = s["top"] + p["floor_t"]
    lid = pi * o * o * (end - s["skirt"] - e - SOFTEN) + cone(o - e, o, e) + cone(o - SOFTEN, o, SOFTEN)
    lid -= pi * b * b * (s["top"] - s["skirt"] - ENTRY) + cone(b, b + ENTRY, ENTRY)
    cut = flute(p, s, o) * (end - s["skirt"] - e - SOFTEN) + sum(flute(p, s, o - t) * dt for size in (e, SOFTEN) for t, dt in steps(0, size, 2000))
    return {"Jar": jar + 2 * ridge_volume(p, False), "Lid": lid - s["flutes"] * cut + 2 * ridge_volume(p, True)}


def overlap(p, turned, up, n=2700, m=240):
    """Volume one of the lid's ridges shares with the jar's, the lid turned open by `turned` degrees and lifted by `up` from closed."""
    s, total = shape(p), 0.0
    rise = lambda angle: s["lead"] * angle / 360
    a, b = s["bore"] - s["depth"], s["neck"] + s["depth"]
    for u, du in steps(0, TURN, n):
        zl = rise(u) - p["pitch"] / 2 + up
        for other in (0, 180):
            for k in (-2, -1, 0, 1, 2):
                v = u + turned - other + 360 * k
                if not 0 <= v <= TURN or abs(zl - rise(v)) >= 2 * s["foot"]:
                    continue
                apart = abs(zl - rise(v))
                for r, dr in steps(a, b, m):
                    wl, wj = lid_ridge(p, s, u, r), jar_ridge(p, s, v, r)
                    if wl and wj:
                        total += max(0.0, min(wl + wj - apart, 2 * wl, 2 * wj)) * r * dr * radians(du)
    return total


# ---- The CAD

def parameters(p):
    notes = {"inner_d": "Inside diameter of the jar.", "inner_h": "Inside height of the jar.", "wall": "Wall of the jar, and of the lid behind its grooves.",
             "floor_t": "Floor of the jar and top of the lid.", "pitch": "Height from one ridge to the next. One turn moves the lid by twice this.",
             "thread_h": f"How far the ridges stick out. Limited to pitch/2 - {CREST}: see depth.",
             "gap": "TOTAL play of the thread on the diameter, half on each side, square to the faces. All of it is in the lid. screw_thread in fits.yaml.",
             "edge": "Chamfer around the jar's underside and the lid's top.", "grip": "Depth of the grooves around the lid. 0 = smooth."}
    c = [("parameters.add", {"name": k, "expression": f"{p[k]} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k in RANGES]
    c += [("parameters.add", {"name": k, "expression": e, "comment": "Worked out: " + note}) for k, e, note in [
        ("neck", "inner_d/2 + wall", "outside radius of the jar"),
        ("depth", f"min(thread_h, pitch/2 - {CREST} mm)", "how far the ridges really stick out"),
        ("foot", "pitch/4 + depth/2", "half the width of the jar's ridges at the wall"),
        ("crest", "pitch/4 - depth/2", "half the width of their crests"),
        ("tip", f"crest + gap*{0.5 - sqrt(0.5):.12f}", "half the width of the crests of the lid's ridges"),
        ("top", "floor_t + inner_h", "height of the open jar"),
        ("first", f"top - {ABOVE} mm - foot - {2 * TURN / 360}*pitch", "height where the jar's ridges start"),
        ("skirt", f"first - pitch/2 - foot - {BELOW} mm", "height of the closed lid's lower end above the table. Below 0 the lid would hit the table"),
        ("bore", "neck + depth + gap/2", "inside radius of the lid"),
        ("outer", "bore + wall + grip", "outside radius of the lid")]]
    return c + [("parameters.add", {"name": "flutes", "expression": f"floor({2 * pi / FLUTE_EVERY:.12f}*outer/(1 mm) + 0.5)", "unit": "", "comment": "Worked out: number of grooves"})]


def round_(kind, name, body, op, d, z, h, top=None):
    where = {"body_name": body} if op == "new" else {"targets": [body]}
    return (f"solid.{kind}", {"diameter": d, **({"top_diameter": top} if top else {}), "height": h, "base": [0, 0, z], "operation": op, "name": name, **where})


def ridges(body, points, z, wall, lid):
    """Two ridges on `body`. points: outline as (radius, height above the middle line); wall: radius of the surface they stand on."""
    r = f"{body} ridge"
    c = [("sketch.create", {"plane": "XZ", "name": f"{r} outline"}),                                 # sketch y is -z
         ("sketch.line", {"points": [[x, f"-({z} + ({y}))"] for x, y in points], "closed": True}), ("sketch.finish", {}),
         ("solid.coil", {"sketch": f"{r} outline", "axis": "Z", "revolutions": TURN / 360, "pitch": "2*pitch", "operation": "new", "body_name": r, "name": r})]
    # Both ends slope down to LOW: a triangle seen from above, given as (radius, distance along the ridge from its end)
    sign, reach = ("-", "+") if lid else ("+", "-")
    far, long = f"{wall} {sign} (depth + 1 mm)", f"(depth + {1 - LOW} mm)/{SLOPE}"
    triangle = [(f"{wall} {sign} {LOW} mm {reach} {SLOPE} mm", "0*depth - 1 mm"), (far, long), (far, "0*depth - 1 mm")]
    for end, at in (("start", lambda q, t: [q, t]), ("end", lambda q, t: [f"-({t})", f"-({q})"])):
        c += [("sketch.create", {"plane": "XY", "offset": f"{z} - 2*pitch", "name": f"{r} {end}"}),
              ("sketch.line", {"points": [at(q, t) for q, t in triangle], "closed": True}), ("sketch.finish", {}),
              ("solid.extrude", {"sketch": f"{r} {end}", "distance": "6*pitch", "operation": "cut", "targets": [r], "name": f"{r} {end} slope"})]
    return c + [("solid.pattern.circular", {"bodies": [r], "axis": "Z", "count": 2, "name": f"{r}s"}),
                ("solid.combine", {"target": body, "tools": [r, f"{r} (2)"], "operation": "join", "name": f"Join {r}s"})]


def jar():
    c = [round_("cone", "Jar edge", "Jar", "new", "2*(neck - edge)", 0, "edge", "2*neck"),
         round_("cylinder", "Jar outside", "Jar", "join", "2*neck", "edge", f"top - edge - {RIM} mm"),
         round_("cone", "Rim", "Jar", "join", "2*neck", f"top - {RIM} mm", f"{RIM} mm", f"2*(neck - {RIM} mm)")]
    points = [(f"neck - {ROOT} mm", "-foot"), ("neck", "-foot"), ("neck + depth", "-crest"), ("neck + depth", "crest"), ("neck", "foot"), (f"neck - {ROOT} mm", "foot")]
    return c + ridges("Jar", points, "first", "neck", False) + [round_("cylinder", "Inside", "Jar", "cut", "inner_d", "floor_t", "inner_h + 1 mm")]


def lid():
    c = [round_("cone", "Lid lower edge", "Lid", "new", f"2*(outer - {SOFTEN} mm)", "skirt", f"{SOFTEN} mm", "2*outer"),
         round_("cylinder", "Lid outside", "Lid", "join", "2*outer", f"skirt + {SOFTEN} mm", f"top + floor_t - edge - skirt - {SOFTEN} mm"),
         round_("cone", "Lid edge", "Lid", "join", "2*outer", "top + floor_t - edge", "edge", "2*(outer - edge)"),
         round_("cylinder", "Bore", "Lid", "cut", "2*bore", "skirt - 1 mm", "top - skirt + 1 mm"),
         round_("cone", "Lid entry", "Lid", "cut", f"2*(bore + {ENTRY} mm)", "skirt", f"{ENTRY} mm", "2*bore")]
    points = [(f"bore + {ROOT} mm", "-(tip + depth)"), ("bore", "-(tip + depth)"), ("bore - depth", "-tip"), ("bore - depth", "tip"), ("bore", "tip + depth"), (f"bore + {ROOT} mm", "tip + depth")]
    c += ridges("Lid", points, "first - pitch/2", "bore", True)
    return c + [("solid.cylinder", {"diameter": 2 * FLUTE_R, "height": "top + floor_t - skirt + 2 mm", "base": [f"outer + {FLUTE_R} mm - grip", 0, "skirt - 1 mm"],
                                    "operation": "cut", "targets": ["Lid"], "name": "Flute"}),
                ("solid.pattern.circular", {"features": ["Flute"], "axis": "Z", "count": "flutes", "name": "Flutes"})]


def commands(hw, fits):
    return parameters(defaults(fits)) + jar() + lid()


def change(new, old):
    return [("parameters.change", {"name": k, "expression": f"{v} mm"}) for k, v in new.items() if v != old[k]]


def moved(turn=0.0, up=0.0, side=0.0):
    """Turn the lid open by `turn` degrees (counterclockwise from above), lift it and push it sideways. Adds to what was done before."""
    c = [("solid.move", {"bodies": ["Lid"], "axis": [0, 0, 1], "origin": [0, 0, 0], "angle": f"{turn} deg"})] if turn else []
    return c + ([("solid.move", {"bodies": ["Lid"], "translate": [side, 0, round(up, 9)]})] if up or side else [])


def play(p):
    """How far the lid can rise from the middle of its play until the flanks touch."""
    return p["gap"] / sqrt(2)


def opening(p, up=0.0):
    """The whole way: screw open in steps of 15 degrees, matching rise, from `up` above closed. Then straight off."""
    s, touch = shape(p), ("inspect.interference", {})
    c = moved(up=up) + [touch]
    for _ in range(19):                          # to 285: the ridges let go at TURN
        c += moved(15, s["lead"] * 15 / 360) + [touch]
    far = s["top"] - s["skirt"] - s["lead"] * 285 / 360 - up + 1
    for _ in range(6):
        c += moved(up=far / 6) + [touch]
    return c


def checks(hw, fits):
    p = defaults(fits)
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    small, ordinary = {**low, "inner_h": 25.0, "gap": 0.3}, {**p, "inner_d": 100.0, "thread_h": 2.0}   # depth limited, wide jar
    sized = lambda q: {"Jar": (volumes(q)["Jar"], (2 * (shape(q)["neck"] + shape(q)["depth"]),) * 2 + (shape(q)["top"],)), "Lid": volumes(q)["Lid"]}
    touch = ("inspect.interference", {})
    base = commands(hw, fits)
    yield "jar and closed lid have the calculated size, lid on the rim", base + [touch], sized(p)
    yield "every range at its low end", base + change(low, p) + [touch], sized(low)
    yield "every range at its high end", base + change(high, p) + [touch], sized(high)
    yield "a wide jar whose ridges are limited to pitch / 2 - 0.8", base + change(ordinary, p) + [touch], sized(ordinary)

    yield "default size: unscrews and lifts off without touching", base + opening(p), None
    for name, q in (("default size", p), ("smallest jar", small), ("largest jar, coarsest thread", high)):
        yield f"{name}: the same with the lid lifted by 95 % of its play", base + change(q, p) + opening(q, 0.95 * play(q)), None
    yield "pushed sideways by 95 % of the gap on one side, nothing touches", base + moved(side=0.95 * p["gap"] / 2) + [touch], None
    yield "tightened by 95 % of the play after the lid meets the rim, nothing touches", base + moved(-0.95 * play(p) / shape(p)["lead"] * 360) + [touch], None

    # The thread holds: each of the lid's two ridges must share the calculated volume with the jar's
    for name, q in (("default size", p), ("largest jar", high)):
        for what, turn, up in (("pulled straight up", 0, 1.5 * play(q)), ("pulled up when half open", 135, shape(q)["lead"] * 135 / 360 + 1.5 * play(q)), ("turned 60 degrees without rising", 60, 0)):
            v = overlap(q, turn, up)
            yield (f"{name}, {what}: the ridges collide by the calculated volume", base + change(q, p) + moved(turn, up)
                   + [("solid.combine", {"target": "Lid", "tools": ["Jar"], "operation": "intersect"})], {"Lid": v, "Lid (1)": v})

    # In a project, with other sizes and a hole in the lid
    q = {**p, "inner_d": 35.0, "gap": 0.7}
    yield ("inserted in a project with its own sizes, and a 6 mm hole through the lid", [
        ("component.insert_design", {"path": "part.sc", "name": "My jar", "translate": [20, 0, 0], "parameters": {k: f"{q[k]} mm" for k in ("inner_d", "gap")}}),
        ("solid.cylinder", {"diameter": 6, "height": 20, "base": [20, 0, shape(q)["top"] - 5], "operation": "cut", "targets": ["Lid"]}), touch],
        {"Jar": volumes(q)["Jar"], "Lid": volumes(q)["Lid"] - 9 * pi * q["floor_t"]})
    yield "test print before the labels", *test(hw, fits, labels=False)


def test(hw, fits, labels=True):
    """One small jar, and a lid for each gap lying on its top."""
    q = {**defaults(fits), **TEST_SIZE}
    s = shape(q)
    far = 2 * shape({**q, "gap": max(TEST_GAPS)})["outer"] + 4
    sizes = lambda gap: {"path": "part.sc", "parameters": {k: f"{v} mm" for k, v in {**TEST_SIZE, "gap": gap}.items()}}
    c, extra, want = [("component.insert_design", {**sizes(q["gap"]), "name": "Test jar"})], [("solid.remove", {"bodies": ["Lid"]})], {"Jar": volumes(q)["Jar"]}
    for i, gap in enumerate(TEST_GAPS, 1):
        x, y, body = far * (i % 2), far * (i // 2), f"Lid ({i + 1})"
        c.append(("component.insert_design", {**sizes(gap), "name": f"Lid {gap:g}", "translate": [x, y, s["top"] + q["floor_t"]], "axis": [1, 0, 0], "angle": "180 deg"}))
        extra.append(("solid.remove", {"bodies": [f"Jar ({i + 1})"]}))
        want[body] = volumes({**q, "gap": gap})["Lid"]
        if labels:
            extra += [("sketch.create", {"plane": "XY", "offset": q["floor_t"], "name": f"Label {gap:g}"}),
                      ("sketch.text", {"text": f"{gap:g}", "at": [x, y], "height": 9, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
                      ("sketch.finish", {}),
                      ("solid.extrude", {"sketch": f"Label {gap:g}", "distance": -LABEL, "operation": "cut", "targets": [body], "name": f"Engrave {gap:g}"})]
    return c + extra, want


def printable(hw, fits):
    return test(hw, fits)[0], None


def cutaway(hw, fits):
    return 0.0


SECTION = "y=0,flip"


def assembled(hw, fits):
    """The default jar, closed, cut through the middle."""
    return commands(hw, fits) + [("inspect.interference", {})]


def loads(hw, fits):
    """For tools/strength.py."""
    p = defaults(fits)
    s = shape(p)
    size = f"Jar {p['inner_d']:g} mm wide inside, closed"
    flank = lambda c: abs(abs(c) - sqrt(0.5)) < 0.05                       # 45 degrees, unlike the ends and the chamfers next to it
    case = {"commands": commands(hw, fits), "force": (0, 0, 1), "square": True, "cut": ("y", 0.0, "above"), "mesh": 1.0}
    # Only the lid. For the jar, the weakest spot was always at the edge of where it was held (its underside, or its lower outside), and
    # the jar's own thread held more than the lid's
    return [{**case, "name": "Lid pulled straight off: the lid", "note": f"{size}. The jar's ridges press down on the lid's, square to the flanks, while the lid's top is held. The jar isn't shown: its thread held more.",
             "remove": ["Jar"], "force": (0, 0, -1), "up": {"top on the bed": (0, 0, -1)}, "look": (0.5, -1, 0.3),
             "held": lambda x, y, z, a, b, c: z > s["top"] + p["floor_t"] - 0.01,
             "push": lambda x, y, z, a, b, c: (c > 0) & flank(c) & (z < s["top"] - 0.5) & ((x * x + y * y) ** 0.5 < s["bore"] - 0.02)}]
