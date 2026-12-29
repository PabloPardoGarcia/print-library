"""Printed bolt with a coarse thread, its nut, and the threaded hole to cut into another part. No metal.

part.sc has a round knob as its head, part-hex.sc a hexagon, part-hole.sc only `Cut`. Origin: on the axis, under the bolt's head, +Z towards its tip.
For the hole: on the surface it opens in, going down. Right-handed, one start.

The thread is a trapezium with 45 degree flanks and flat crests. The bolt has the plain size; the whole gap is in the nut and the hole. All three
follow one helix, so nut and hole mesh with the bolt as inserted. The ridge starts inside the head and runs out through the tip, where a chamfer
deeper than the thread cuts it to a point: that finds its way in.
"""
from math import acos, ceil, cos, floor, pi, radians, sin, sqrt

DEFAULT, HEX, HOLE = "knob", "hex", "hole"
#          d, pitch, length, head_h, grip, nut_h, nut_wall
SIZES = {"16x4": (16.0, 4.0, 40.0, 12.0, 7.0, 14.0, 4.0), "10x3": (10.0, 3.0, 25.0, 8.0, 5.0, 10.0, 3.0), "12x3": (12.0, 3.0, 30.0, 10.0, 6.0, 12.0, 3.5),
         "20x5": (20.0, 5.0, 50.0, 14.0, 9.0, 18.0, 5.0)}
COLUMNS = ["d", "pitch", "length", "head_h", "grip", "nut_h", "nut_wall"]
RANGES = {"d": (10.0, 40.0), "pitch": (3.0, 6.0), "length": (15.0, 150.0), "head_h": (6.0, 30.0), "grip": (3.0, 20.0), "nut_h": (6.0, 40.0),
          "nut_wall": (2.5, 10.0), "gap": (0.2, 0.8)}
CREST = 0.7                                      # width of the bolt's crests, and of the bottom between two
DEEP = 0.4                                       # how much deeper than the thread the chamfers at tip and mouth are
EDGE = 1.0                                       # chamfer of the knob
FLUTE_R, FLUTE_IN, FLUTE_EVERY = 2.0, 1.2, 8.0   # grooves of the knob: radius, depth, distance
ROOT = 0.5                                       # how far the ridge reaches into its core
ABOVE = 1.0                                      # what Cut clears above the surface
LIE = sqrt(0.5)                                  # lying bolt: the flat is this share of the radius from the axis, so the crests start at 45 degrees
WARNINGS = {"Flat side": "cuts nothing when lying is 0, by design"}

TEST = {"length": 22.0, "head_h": 8.0, "nut_h": 8.0}
MIN_GAP = 1.0
TEST_GAPS = [0.3, 0.5, 0.7]
LABEL = 0.6
OVERHANG = (28.0, "narrow strips of the lying bolt's core, between ridges that stand on the bed, and the edges of the engraved numbers")


def defaults(fits, size="16x4"):
    return {**dict(zip(COLUMNS, SIZES[size])), "gap": fits["screw_thread"]["gap"]["value"]}


# ---- Volumes from the thread's section, independent of the CAD. At every height the section has the same area: only its angle changes

def shape(p):
    s = {"r": p["d"] / 2, "depth": p["pitch"] / 2 - CREST}
    s["root"], s["foot"] = s["r"] - s["depth"], p["pitch"] / 4 + s["depth"] / 2
    s["bore"], s["foot2"] = s["root"] + p["gap"] / 2, s["foot"] + p["gap"] * (sqrt(0.5) - 0.5)
    s["head"], s["knob"] = max(p["head_h"], 2 * p["pitch"]), s["r"] + p["grip"]
    s["flats"] = p["d"] + p["gap"] + 2 * p["nut_wall"]
    s["flutes"] = floor(2 * pi * s["knob"] / FLUTE_EVERY + 0.5)
    return s


def bolt_r(s, w):
    """Radius of the thread, w along the axis from the middle of a ridge."""
    return s["root"] + min(s["depth"], max(0.0, s["foot"] - abs(w)))


def nut_r(s, w):
    return s["bore"] + min(s["depth"], max(0.0, s["foot2"] - abs(w)))


def across(p, f, n=2000):
    """Mean of f(w) over one pitch."""
    return sum(f(((i + 0.5) / n - 0.5) * p["pitch"]) for i in range(n)) / n


def along(a, b, f, n=200):
    return sum(f(a + (i + 0.5) * (b - a) / n) for i in range(n)) * (b - a) / n


def shaft(p):
    s = shape(p)
    tip = s["depth"] + DEEP
    cone = lambda t: across(p, lambda w: pi * min(bolt_r(s, w), s["root"] - DEEP + t) ** 2, 400)      # t = distance from the tip
    return across(p, lambda w: pi * bolt_r(s, w) ** 2) * (p["length"] - tip) + along(0, tip, cone)


def mouth(p):
    """What the chamfer at one mouth takes away on top of the thread."""
    s = shape(p)
    deep = s["depth"] + DEEP
    return along(0, deep, lambda t: across(p, lambda w: pi * max(0.0, (s["bore"] + t) ** 2 - nut_r(s, w) ** 2), 400))


def nut_volume(p):
    s = shape(p)
    return (sqrt(3) / 2 * s["flats"] ** 2 - across(p, lambda w: pi * nut_r(s, w) ** 2)) * p["nut_h"] - 2 * mouth(p)


def hole_volume(p):
    s = shape(p)
    return across(p, lambda w: pi * nut_r(s, w) ** 2) * p["length"] + mouth(p) + pi * (s["bore"] + s["depth"] + DEEP) ** 2 * ABOVE


def flute(s, r):
    """Area one groove takes from a disc of radius r."""
    d, q = s["knob"] + FLUTE_R - FLUTE_IN, FLUTE_R
    if r + q <= d:
        return 0.0
    a, b = acos((d * d + r * r - q * q) / (2 * d * r)), acos((d * d + q * q - r * r) / (2 * d * q))
    return r * r * (a - sin(2 * a) / 2) + q * q * (b - sin(2 * b) / 2)


def bolt_volume(p, kind=DEFAULT):
    s = shape(p)
    if kind == HEX:
        return shaft(p) + sqrt(3) / 2 * s["flats"] ** 2 * s["head"]
    area = lambda r: pi * r * r - s["flutes"] * flute(s, r)
    return shaft(p) + area(s["knob"]) * (s["head"] - 2 * EDGE) + 2 * along(0, EDGE, lambda t: area(s["knob"] - t), 2000)


def lying_volume(p, nz=1500, na=360):
    """The hex bolt with its flat side. Here the angle matters, so angle and height are both stepped."""
    s = shape(p)
    c, total = s["r"] * LIE, 0.0
    for i in range(nz):
        z = (i + 0.5) * p["length"] / nz
        tip = s["root"] - DEEP + p["length"] - z
        for k in range(na):
            a = 2 * pi * (k + 0.5) / na
            w = (z - p["pitch"] * a / (2 * pi) + p["pitch"] / 2) % p["pitch"] - p["pitch"] / 2
            r = min(bolt_r(s, w), tip)
            if cos(a) < 0:
                r = min(r, c / -cos(a))
            total += r * r / 2
    # the head: a hexagon with two sides square to X, cut at x = -c
    f = s["flats"] / 2
    slice_ = lambda x: 2 * min(2 * f / sqrt(3) - abs(x) / sqrt(3), 2 * f)
    return total * 2 * pi / na * p["length"] / nz + along(-c, f, slice_, 4000) * s["head"]


def overlap(p, up):
    """Volume nut and bolt share with the nut `up` along the axis from the middle of its play."""
    s = shape(p)
    deep = s["depth"] + DEEP
    ring = lambda t: across(p, lambda w: pi * max(0.0, bolt_r(s, (w + up + p["pitch"] / 2) % p["pitch"] - p["pitch"] / 2) ** 2 - max(nut_r(s, w), s["bore"] + t) ** 2), 1000)
    return ring(0) * (p["nut_h"] - 2 * deep) + 2 * along(0, deep, ring)


# ---- The CAD

NOTES = {"d": "Outside diameter of the bolt's thread.", "pitch": "Distance from one ridge to the next, and what one turn moves.", "length": "From under the head to the tip. In part-hole.sc: depth of the hole.",
         "head_h": "Height of the head. Never less than 2 x pitch: see tall.", "grip": "How far the knob sticks out past the thread.", "nut_h": "Height of the nut.",
         "nut_wall": "Plastic outside the nut's thread, at the middle of a flat side. The hex head has the nut's size.",
         "gap": "TOTAL play on the diameter, half on each side, square to the faces. All of it is in the nut and hole. screw_thread in fits.yaml."}


def parameters(p, kind):
    use = {DEFAULT: COLUMNS + ["gap"], HEX: [k for k in COLUMNS if k != "grip"] + ["gap"], HOLE: ["d", "pitch", "length", "gap"]}[kind]
    c = [("parameters.add", {"name": k, "expression": f"{p[k]} mm", "comment": "{} Range {:g} to {:g}".format(NOTES[k], *RANGES[k])}) for k in use]
    if kind == HEX:
        c.append(("parameters.add", {"name": "lying", "expression": "0", "unit": "", "comment": "1 = a flat along the whole bolt, to print it lying down. 0 = none"}))
    more = [("depth", f"pitch/2 - {CREST} mm", "how far the ridge sticks out"), ("root", "d/2 - depth", "radius between the ridges"), ("foot", "pitch/4 + depth/2", "half the ridge's width at its foot"),
            ("bore", "root + gap/2", "inside radius of nut and hole"), ("foot2", f"foot + gap*{sqrt(0.5) - 0.5:.12f}", "half the width of their groove at its mouth"),
            ("deep", f"depth + {DEEP} mm", "height of the chamfers")]
    if kind != HOLE:
        more += [("tall", "max(head_h; 2*pitch)", "real height of the head"), ("flats", "d + gap + 2*nut_wall", "width of the nut, and of a hex head, across the flats"), ("nut_at", "2*pitch", "where the nut sits on the bolt")]
    if kind == DEFAULT:
        more.append(("knob_r", "d/2 + grip", "radius of the knob"))
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in more]
    if kind == DEFAULT:
        c.append(("parameters.add", {"name": "flutes", "expression": f"floor({2 * pi / FLUTE_EVERY:.12f}*knob_r/(1 mm) + 0.5)", "unit": "", "comment": "Worked out: number of grooves"}))
    return c


def ridge(body, core, foot, z, turns, name):
    """The thread's ridge as a body of its own, the middle of its start at height z on the +X side."""
    points = [(f"{core} - {ROOT} mm", f"-{foot}"), (core, f"-{foot}"), (f"{core} + depth", f"-({foot} - depth)"), (f"{core} + depth", f"{foot} - depth"), (core, foot), (f"{core} - {ROOT} mm", foot)]
    return [("sketch.create", {"plane": "XZ", "name": f"{name} outline"}),                            # sketch y is -z
            ("sketch.line", {"points": [[x, f"-({z} + ({y}))"] for x, y in points], "closed": True}), ("sketch.finish", {}),
            ("solid.coil", {"sketch": f"{name} outline", "axis": "Z", "revolutions": turns, "pitch": "pitch", "operation": "new", "body_name": body, "name": name})]


def hexagon(body, name, z, h, op="new"):
    where = {"body_name": body} if op == "new" else {"targets": [body]}
    return [("sketch.create", {"plane": "XY", "offset": z, "name": f"{name} outline"}), ("sketch.polygon.circumscribed", {"center": [0, 0], "diameter": "flats", "sides": 6, "angle": 0}), ("sketch.constraint.vertical", {"line": "l3"}), ("sketch.finish", {}),
            ("solid.extrude", {"sketch": f"{name} outline", "distance": h, "operation": op, "name": name, **where})]


def cone(name, body, d, top, z, h, op):
    return ("solid.cone", {"diameter": d, "top_diameter": top, "height": h, "base": [0, 0, z], "operation": op, "name": name, **({"body_name": body} if op == "new" else {"targets": [body]})})


def tube(name, body, d, z, h, op):
    return ("solid.cylinder", {"diameter": d, "height": h, "base": [0, 0, z], "operation": op, "name": name, **({"body_name": body} if op == "new" else {"targets": [body]})})


def bolt(kind):
    # Core and ridge, trimmed by a space that ends in the tip's chamfer, then the head
    c = [tube("Core", "Bolt", "2*root", "-pitch", "length + pitch", "new")] + ridge("Ridge", "root", "foot", "-pitch", "length/pitch + 2", "Thread")
    c += [("solid.combine", {"target": "Bolt", "tools": ["Ridge"], "operation": "join", "name": "Join thread"}),
          tube("Room", "Trim", "d + 2 mm", "-pitch", "length + pitch - deep - 1 mm", "new"), cone("Tip", "Trim", "d + 2 mm", f"2*(root - {DEEP} mm)", "length - deep - 1 mm", "deep + 1 mm", "join"),
          ("solid.combine", {"target": "Bolt", "tools": ["Trim"], "operation": "intersect", "name": "Trim ends"})]
    if kind == HEX:
        return c + hexagon("Bolt", "Head", "-tall", "tall", "join") + [
            ("solid.box", {"length": "flats", "width": "2*flats", "height": "tall + length + 2 mm", "corner": [f"-if(gt(lying; 0.5); {LIE:.12f}*d/2; flats) - flats", "-flats", "-tall - 1 mm"],
                           "operation": "cut", "targets": ["Bolt"], "name": "Flat side"})]
    return c + [tube("Knob", "Bolt", "2*knob_r", f"{EDGE} mm - tall", f"tall - {2 * EDGE} mm", "join"),
                cone("Knob bottom", "Bolt", f"2*knob_r - {2 * EDGE} mm", "2*knob_r", "-tall", f"{EDGE} mm", "join"), 
                cone("Knob top", "Bolt", "2*knob_r", f"2*knob_r - {2 * EDGE} mm", f"-{EDGE} mm", f"{EDGE} mm", "join"),
                ("solid.cylinder", {"diameter": 2 * FLUTE_R, "height": "tall", "base": [f"knob_r + {FLUTE_R - FLUTE_IN} mm", 0, "-tall"], "operation": "cut", "targets": ["Bolt"], "name": "Flute"}),
                ("solid.pattern.circular", {"features": ["Flute"], "axis": "Z", "count": "flutes", "name": "Flutes"})]


def nut():
    c = [tube("Nut core", "Tap", "2*bore", "nut_at - 1 mm", "nut_h + 2 mm", "new")] + ridge("Tap ridge", "bore", "foot2", "nut_at - 2*pitch", "nut_h/pitch + 4", "Nut thread")
    c += [("solid.combine", {"target": "Tap", "tools": ["Tap ridge"], "operation": "join", "name": "Join nut thread"}), *hexagon("Nut", "Nut body", "nut_at", "nut_h"),
          ("solid.combine", {"target": "Nut", "tools": ["Tap"], "operation": "cut", "name": "Cut nut thread"})]
    wide = "2*(bore + deep)"
    return c + [cone("Nut bottom chamfer", "Nut", wide, "2*bore", "nut_at", "deep", "cut"), cone("Nut top chamfer", "Nut", "2*bore", wide, "nut_at + nut_h - deep", "deep", "cut")]


def hole():
    c = [tube("Core", "Cut", "2*bore", "-length", "length", "new")] + ridge("Ridge", "bore", "foot2", "-(floor(length/pitch) + 2)*pitch", "floor(length/pitch) + 4", "Thread")
    c += [tube("Room", "Trim", "d + gap + 2 mm", "-length", "length", "new"), ("solid.combine", {"target": "Ridge", "tools": ["Trim"], "operation": "intersect", "name": "Trim ends"}),
          ("solid.combine", {"target": "Cut", "tools": ["Ridge"], "operation": "join", "name": "Join thread"})]
    return c + [cone("Mouth", "Cut", "2*bore", "2*(bore + deep)", "-deep", "deep", "join"), tube("Above", "Cut", "2*(bore + deep)", 0, f"{ABOVE} mm", "join")]


def path(kind):
    return "part.sc" if kind == DEFAULT else f"part-{kind}.sc"


def variants(hw):
    return [DEFAULT, HEX, HOLE]


def commands(hw, fits, kind=DEFAULT):
    c = parameters(defaults(fits), kind) + (hole() if kind == HOLE else bolt(kind) + nut())
    cols = {DEFAULT: COLUMNS, HEX: [k for k in COLUMNS if k != "grip"], HOLE: ["d", "pitch", "length"]}[kind]
    return c + [("config.column", {"param": k}) for k in cols] + [
        ("config.row", {"name": n, "values": {f"param:{k}": f"{v} mm" for k, v in zip(COLUMNS, row) if k in cols}}) for n, row in SIZES.items()]


def insert(kind, size=None, over=None, **more):
    c = {"path": path(kind), **({"configuration": size} if size else {}), **more}
    if over:
        c["parameters"] = {k: f"{v}" if k == "lying" else f"{v} mm" for k, v in over.items()}
    return ("component.insert_design", c)


def play(p):
    """How far the nut can move along the bolt, each way, until the flanks touch."""
    return p["gap"] / 2 * sqrt(2)


def nut_moved(p, turn=0.0, up=None, side=0.0):
    c = [("solid.move", {"bodies": ["Nut"], "axis": [0, 0, 1], "origin": [0, 0, 0], "angle": f"{turn} deg"})] if turn else []
    up = p["pitch"] * turn / 360 if up is None else up
    return c + ([("solid.move", {"bodies": ["Nut"], "translate": [side, 0, round(up, 9)]})] if up or side else [])


def checks(hw, fits):
    touch = ("inspect.interference", {})
    p = defaults(fits)
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    for n in SIZES:
        q = defaults(fits, n)
        s = shape(q)
        yield f"{n}: knob bolt and nut", [insert(DEFAULT, n), touch], {"Bolt": bolt_volume(q), "Nut": (nut_volume(q), (s["flats"], 2 * s["flats"] / sqrt(3), q["nut_h"]))}
        yield f"{n}: hex bolt and nut", [insert(HEX, n), touch], {"Bolt": (bolt_volume(q, HEX), (s["flats"], 2 * s["flats"] / sqrt(3), q["length"] + s["head"])), "Nut": nut_volume(q)}
        yield f"{n}: threaded hole", [insert(HOLE, n)], {"Cut": (hole_volume(q), (2 * (s["bore"] + s["depth"] + DEEP),) * 2 + (q["length"] + ABOVE,))}
    for what, q in (("low", low), ("high", high)):
        yield f"{what} end of every range: bolt and nut", [insert(DEFAULT, over=q), touch], {"Bolt": bolt_volume(q), "Nut": nut_volume(q)}
        yield f"{what} end of every range: hole", [insert(HOLE, over={k: q[k] for k in ("d", "pitch", "length", "gap")})], {"Cut": hole_volume(q)}
    yield "lying hex bolt has the calculated flat side", [insert(HEX, over={"lying": 1}), touch], {"Bolt": lying_volume(p), "Nut": nut_volume(p)}

    # The nut's play, and its way: along the bolt and off the tip, following the thread
    for n in ("16x4", "10x3"):
        q = defaults(fits, n)
        for what, move in (("up", {"up": 0.95 * play(q)}), ("down", {"up": -0.95 * play(q)}), ("sideways", {"up": 0, "side": 0.95 * q["gap"] / 2})):
            yield f"{n}: the nut pushed {what} by 95 % of its play touches nothing", [insert(DEFAULT, n)] + nut_moved(q, **move) + [touch], None
        way = []
        for _ in range(ceil((q["length"] + 1 - 2 * q["pitch"]) / (q["pitch"] * 100 / 360))):
            way += nut_moved(q, 100) + [touch]
        yield f"{n}: the nut screws off the tip without touching", [insert(DEFAULT, n)] + way, None
        yield (f"{n}: pulled without turning, the nut holds by the calculated volume", [insert(DEFAULT, n)] + nut_moved(q, up=2 * play(q)) + [("solid.combine", {"target": "Nut", "tools": ["Bolt"], "operation": "intersect"})],
               {"Nut": overlap(q, 2 * play(q))})

    # In a project: a block with the hole, and the bolt screwed in until its head rests on it
    block = ("solid.box", {"length": 40, "width": 40, "height": 30, "corner": [-20, -20, -30], "body_name": "Block"})
    fitted = [block, insert(HOLE, over={"length": 50}, name="Hole"), ("solid.combine", {"target": "Block", "tools": ["Cut"], "operation": "cut"}),
              insert(DEFAULT, over={"length": 25}, name="Bolt", axis=[1, 0, 0], angle="180 deg"), ("solid.remove", {"bodies": ["Nut"]}), touch]
    s = shape(p)
    yield ("the bolt screwed into a hole in a block, head on the surface, touches nothing", fitted,
           {"Block": 40 * 40 * 30 - across(p, lambda w: pi * nut_r(s, w) ** 2) * 30 - mouth(p), "Bolt": bolt_volume({**p, "length": 25.0})})


def test(hw, fits, labels=True):
    """An upright bolt, a lying one, and three nuts with different gaps that fit both."""
    q = {**defaults(fits), **TEST}
    s = shape(q)
    sizes = {k: v for k, v in TEST.items()}
    c = [insert(DEFAULT, over=sizes, name="Upright", translate=[0, 0, s["head"]]),
         insert(HEX, over={**sizes, "lying": 1}, name="Lying", matrix=[0, 0, 1, -10, 0, -1, 0, 34, 1, 0, 0, s["r"] * LIE])]
    extra = [("solid.remove", {"bodies": ["Nut", "Nut (2)"]})]
    want = {"Bolt": bolt_volume(q), "Bolt (2)": lying_volume(q)}
    for i, gap in enumerate(TEST_GAPS, 3):
        x, y, body = 35.0, 31.0 * (i - 3), f"Nut ({i})"
        c.append(insert(DEFAULT, over={**sizes, "gap": gap}, name=f"Nut {gap:g}", translate=[x, y, -2 * q["pitch"]]))
        extra.append(("solid.remove", {"bodies": [f"Bolt ({i})"]}))
        want[body] = nut_volume({**q, "gap": gap})
        if labels:                               # on the flat side that faces +X
            flat = x + shape({**q, "gap": gap})["flats"] / 2
            extra += [("sketch.create", {"plane": "YZ", "offset": flat, "name": f"Label {gap:g}"}),
                      ("sketch.text", {"text": f"{gap:g}", "at": [y, q["nut_h"] / 2], "height": 5, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}), ("sketch.finish", {}),
                      ("solid.extrude", {"sketch": f"Label {gap:g}", "distance": -LABEL, "operation": "cut", "targets": [body], "name": f"Engrave {gap:g}"})]
    return c + extra, want


def printable(hw, fits):
    return test(hw, fits)[0], None


def cutaway(hw, fits):
    return 0.0


SECTION = "y=0,flip"


def assembled(hw, fits):
    """Left: knob bolt with its nut. Right: a hex bolt in a threaded hole. Cut through the middle."""
    return [insert(DEFAULT), ("solid.box", {"length": 36, "width": 36, "height": 26, "corner": [32, -18, 0], "body_name": "Block"}),
            insert(HOLE, over={"length": 40}, name="Hole", translate=[50, 0, 0], axis=[1, 0, 0], angle="180 deg"), ("solid.combine", {"target": "Block", "tools": ["Cut"], "operation": "cut"}),
            insert(HEX, name="Hex", translate=[50, 0, 0]), ("solid.remove", {"bodies": ["Nut (2)"]}), ("inspect.interference", {})]


def loads(hw, fits):
    """For tools/strength.py."""
    p = {**defaults(fits), "length": 14.0, "head_h": 8.0, "grip": 3.0}       # short: the helix makes a very fine mesh
    s = shape(p)
    ups = {"standing on its head": (0, 0, 1), "lying": (1, 0, 0)}
    flank = lambda c: abs(abs(c) - sqrt(0.5)) < 0.05
    near = lambda x, y: (x * x + y * y) ** 0.5
    size = "16 x 4"
    return [{"name": "Bolt pulled by its nut", "note": f"{size} bolt, only the first 14 mm of it, with a small head. The head is held from below, as by the work it clamps, and a nut of 8 mm pulls towards the tip, square to the flanks.",
             "commands": [insert(DEFAULT, over={k: p[k] for k in ("length", "head_h", "grip")})], "remove": ["Nut"], "force": (0, 0, 1), "square": True, "up": ups, "cut": ("y", 0.0, "above"), "look": (0.5, -1, 0.3),
             "held": lambda x, y, z, a, b, c: (abs(z) < 0.01) & (c > 0.9) & (near(x, y) > s["r"] + 0.8),
             "push": lambda x, y, z, a, b, c: (z > 4) & (z < 12) & (c < 0) & flank(c) & (near(x, y) > s["root"] + 0.02)}]
