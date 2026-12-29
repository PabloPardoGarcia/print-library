"""Involute gears that run on parallel shafts: spur, helical and herringbone, a ring with its teeth inside, and a rack.

part.sc: a gear with a hole for its shaft, round or D-shaped. Body `Gear`. Axis Z, from z = 0 up to `width`. Tooth 1 is at +X, half way up.
part-ring.sc: a ring gear, body `Ring`, placed the same way. A SPACE between two teeth is at +X.
part-rack.sc: a straight toothed bar, body `Rack`. It runs along +X from x = 0, teeth towards +Y, pitch line at y = 0. Tooth 1 is at x = half a pitch, half way up.

Every tooth is swept from the middle of the width, up and down, turning as it goes. `double` = 0 goes on turning the same way (helical), 1 turns back (herringbone). helix_angle = 0 is a spur gear.
Module and pressure angle are measured on the end face, so distances between shafts don't depend on the helix.
"""
from math import acos, atan, cos, degrees, pi, radians, sin, sqrt, tan

DEFAULT = "gear"
ADD, DED = 1.0, 1.25                             # height of a tooth above and below the pitch circle, in modules
ROOT = 0.15                                      # height and width of the slope at the foot of a tooth, in modules. Inside the clearance, so the other gear never reaches it
FINE = 0.002                                     # how far the drawn curves may stray from true involutes
PRESETS = {"spur": (0.0, 0), "helical": (20.0, 0), "herringbone": (30.0, 1)}
TEETH = {"module": (1.0, 5.0), "width": (3.0, 40.0), "helix_angle": (-35.0, 35.0), "double": (0, 1, ""), "press_angle": (20.0, 25.0), "backlash": (0.0, 1.0)}
RANGES = {**TEETH, "teeth": (10, 120, ""), "shift": (-0.5, 0.5, ""), "shaft": (2.0, 30.0), "gap": (0.1, 0.6), "flat": (0.0, 2.0)}
RING_RANGES = {**TEETH, "teeth": (34, 120, ""), "rim": (3.0, 20.0)}
RACK_RANGES = {**TEETH, "teeth": (2, 60, ""), "back": (2.0, 20.0)}
NOTES = {"module": "Size of the teeth. Both gears of a pair need the same", "width": "Width of the gear, along its shaft", "helix_angle": "Slope of the teeth. Positive is right-hand. Gears side by side need opposite signs",
         "double": "1 = herringbone: the teeth turn back at the middle. 0 = helical", "press_angle": "Pressure angle. Both gears need the same", "backlash": "Play between the teeth of the pair. This gear gives half of it. gear_teeth in fits.yaml.",
         "teeth": "Number of teeth", "shift": "Moves the teeth outwards, for few teeth: see shift_min. Give the other gear the same with a minus", "shaft": "Diameter of the shaft", "gap": "Play of the shaft in the hole. peg_snug in fits.yaml.",
         "flat": "Taken off one side of a D-shaped shaft. 0 = round", "rim": "Plastic outside the tooth spaces", "back": "Plastic below the tooth spaces"}


def defaults(fits, kind=DEFAULT):
    d = {"module": 2.0, "teeth": {"gear": 20, "ring": 60, "rack": 12}[kind], "width": 8.0, "helix_angle": 0.0, "double": 0, "press_angle": 20.0, "backlash": fits["gear_teeth"]["backlash"]["value"]}
    return {**d, **{"gear": {"shift": 0.0, "shaft": 5.0, "gap": fits["joint_gap"]["peg_snug"]["value"], "flat": 0.0}, "ring": {"rim": 5.0}, "rack": {"back": 4.0}}[kind]}


def unit(k):
    return "" if k in ("teeth", "double", "shift") else "deg" if k.endswith("angle") else "mm"


# ---- Volumes from plane geometry, independent of the CAD. Turning a section as it rises doesn't change the volume

def tooth(p, inside=False):
    """Radii and angles of a tooth, or of the space between two teeth of a ring."""
    m, z, al, x = p["module"], p["teeth"], radians(p["press_angle"]), p.get("shift", 0.0)
    r = m * z / 2
    s = {"r": r, "base": r * cos(al), "tip": r + ((DED if inside else ADD) + x) * m, "root": r - ((ADD if inside else DED) - x) * m}
    s["half"] = (pi / 2 + 2 * x * tan(al)) / z + (1 if inside else -1) * p["backlash"] / 4 / r + tan(al) - al
    s["low"] = s["root"] + ROOT * m
    s["start"] = max(s["base"], s["low"] + 0.02 * m)
    s["in"] = s["root"] - 0.3 * m
    roll = lambda R: sqrt(max(0.0, (R / s["base"]) ** 2 - 1))
    s["angle"] = lambda R: s["half"] - (roll(R) - atan(roll(R)))
    s["low_a"] = s["angle"](s["start"])
    s["in_a"] = s["low_a"] + (ROOT + 0.3) * m / s["low"]
    return s


def half_angle(s, R):
    """Half the angle a tooth takes up at radius R."""
    if R >= s["start"]:
        return s["angle"](R)
    if R >= s["low"]:
        return s["low_a"]
    a, b = ((s[k] * cos(s[k + "_a"]), s[k] * sin(s[k + "_a"])) for k in ("in", "low"))      # the slope at the foot, a straight line
    lo, hi = 0.0, 1.0
    for _ in range(50):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if sqrt((a[0] + t * (b[0] - a[0])) ** 2 + (a[1] + t * (b[1] - a[1])) ** 2) < R else (lo, t)
    return atan((a[1] + lo * (b[1] - a[1])) / (a[0] + lo * (b[0] - a[0])))


def tooth_area(s, n=1500):
    """Of one tooth, outside the root circle."""
    area = 0.0
    for a, b in ((s["root"], s["low"]), (s["low"], s["start"]), (s["start"], s["tip"])):
        area += sum(2 * half_angle(s, a + (i + 0.5) * (b - a) / n) * (a + (i + 0.5) * (b - a) / n) for i in range(n)) * (b - a) / n
    assert half_angle(s, s["root"]) < pi / (2 * s["r"] / s["m"]), "the feet of two teeth run into each other"
    return area


def section(p, kind=DEFAULT):
    """Area of a cut across the shaft; for a rack, times its length it is the volume of one unit of width."""
    m = p["module"]
    if kind == "rack":
        pitch, t = pi * m, tan(radians(p["press_angle"]))
        middle = pitch / 4 - p["backlash"] / 4 + (DED - ADD) / 2 * m * t
        return p["teeth"] * (2 * (ADD + DED) * m * middle + (ROOT * m) ** 2 * (1 - t) + pitch * p["back"])
    s = {**tooth(p, kind == "ring"), "m": m}
    if kind == "ring":
        return pi * ((s["tip"] + p["rim"]) ** 2 - s["root"] ** 2) - p["teeth"] * tooth_area(s)
    R, f = (p["shaft"] + p["gap"]) / 2, p["flat"]
    return pi * s["root"] ** 2 + p["teeth"] * tooth_area(s) - pi * R * R + R * R * acos((R - f) / R) - (R - f) * sqrt(R * R - (R - f) ** 2)


def volume(p, kind=DEFAULT):
    return section(p, kind) * p["width"]


# ---- CAD

def parameters(d, ranges):
    return [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}".strip(), "unit": unit(k), "comment": "{}. Range {:g} to {:g}".format(NOTES[k].rstrip("."), *ranges[k][:2])}) for k, v in d.items()]


def worked(rows):
    return [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **({"unit": ""} if plain else {})}) for n, e, note, plain in rows]


def angles(inside=False, shift="shift"):
    """Worked-out parameters of an involute tooth (or of a ring's tooth space)."""
    up, down, sign = (DED, ADD, "+") if inside else (ADD, DED, "-")
    x = "0" if inside else shift
    return worked([
        ("pitch_r", "module*teeth/2", "radius of the pitch circle. The distance between two shafts is the sum of both", False), ("base_r", "pitch_r*cos(press_angle)", "radius the involutes unroll from", False),
        ("tip_r", f"pitch_r + ({up} + {x})*module", "outer end of the drawn shape", False), ("root_r", f"pitch_r - ({down} - {x})*module", "inner end of the drawn shape", False),
        ("half", f"((pi/2 + 2*{x}*tan(press_angle))/teeth {sign} backlash/4/pitch_r + tan(press_angle))*1 rad - press_angle", "half the angle of a tooth at the base circle", False),
        ("low_r", f"root_r + {ROOT}*module", "top of the slope at the foot", False), ("start_r", "max(base_r; low_r + 0.02*module)", "where the involute starts", False), ("in_r", "root_r - 0.3*module", "inside the body", False),
        ("roll_0", "sqrt(max(0; (start_r/base_r)^2 - 1))", "start of the involute", True), ("roll_1", "sqrt((tip_r/base_r)^2 - 1)", "end of the involute", True),
        ("low_a", "half - (roll_0*1 rad - atan(roll_0))", "half the angle at the foot", False), ("in_a", f"low_a + {ROOT + 0.3}*module/low_r*1 rad", "and inside the body", False),
        ("tip_a", "half - (roll_1*1 rad - atan(roll_1))", "and at the tip", False), ("tip_w", "2*tip_r*tip_a/1 rad", "width of a tooth at its tip. Keep it above 0.8", False),
        ("twist", "width*tan(helix_angle)/pitch_r*1 rad", "how far the teeth turn over the full width", False)])


def outline(name, plane):
    """The sketch of one tooth, on +X."""
    a, q = "(half - t*1 rad)", lambda r, a, s: [f"{r}*cos({a})", f"{s}{r}*sin({a})"]
    c = [("sketch.create", {"plane": plane, "name": name})]
    c += [("sketch.equation_curve", {"x": f"base_r*(cos{a} - t*sin{a})", "y": f"{s}base_r*(sin{a} + t*cos{a})", "start": "roll_0", "end": "roll_1", "tolerance": FINE}) for s in ("", "-")]
    c.append(("sketch.equation_curve", {"x": "tip_r*cos(t*tip_a)", "y": "tip_r*sin(t*tip_a)", "start": "-1", "end": "1", "tolerance": FINE}))
    c.append(("sketch.line", {"points": [q("start_r", "low_a", ""), q("low_r", "low_a", ""), q("in_r", "in_a", ""), q("in_r", "in_a", "-"), q("low_r", "low_a", "-"), q("start_r", "low_a", "-")]}))
    return c + [("sketch.finish", {})]


MIDDLE = {"origin": [0, 0, "width/2"], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}


def halves(operation, body, across=None, x0="0*width"):
    """Sweep the tooth down and up from the middle. `across`: how far a rack's tooth moves along X in half the width."""
    c = []
    for n, z, sign in (("Lower", "0*width", "-1"), ("Upper", "-width", "(1 - 2*double)")):
        end = f"{x0} + ({across})*{sign}" if across else x0
        c += [("sketch.create", {"plane": "XZ", "name": f"{n} path"}), ("sketch.line", {"points": [[x0, "-width/2"], [end, z]]}), ("sketch.finish", {})]
    # A twist is about the direction of the path, so the same sign below the middle and above it goes on turning the same way
    for n, turn in (("Lower", "twist/2"), ("Upper", "twist/2*(1 - 2*double)")):
        c.append(("solid.sweep", {"sketch": "Tooth", "path_sketch": f"{n} path", "path": ["l1"], **({"orientation": "parallel"} if across else {"twist": turn}), "operation": operation, "targets": [body], "name": f"{n} half"}))
    return c


def commands(hw, fits, kind=DEFAULT):
    d = defaults(fits, kind)
    c = parameters(d, {"gear": RANGES, "ring": RING_RANGES, "rack": RACK_RANGES}[kind])
    disc = lambda name, dia, z, h, op, body: ("solid.cylinder", {"diameter": dia, "height": h, "base": [0, 0, z], "operation": op, "name": name, **({"body_name": body} if op == "new" else {"targets": [body]})})
    around = ("solid.pattern.circular", {"features": ["Lower half", "Upper half"], "axis": "Z", "count": "teeth", "name": "All teeth"})
    if kind == "rack":
        c += worked([("pitch", "pi*module", "from one tooth to the next", False), ("rack_l", "teeth*pitch", "length of the rack", False), ("half", "pitch/4 - backlash/4", "half the width of a tooth on the pitch line", False), ("lean", "tan(press_angle)", "slope of the sides", True),
                     ("extra", "ceil(width/2*abs(tan(helix_angle))/pitch) + 1", "teeth added at each end before trimming", True), ("first", "(0.5 - extra)*pitch", "middle of the first of them", False), ("low", f"{DED - ROOT}*module", "top of the slope at the foot, below the pitch line", False),
                     ("foot", "half + low*lean", "half the width there", False), ("bottom", f"{DED}*module + back", "from the pitch line to the back", False)])
        side = lambda s: [[f"first {s} (half - {ADD}*module*lean)", f"{ADD}*module"], [f"first {s} foot", "-low"], [f"first {s} (foot + {ROOT + 0.3}*module)", f"-low - {ROOT + 0.3}*module"]]
        box = lambda n, x, l, op: ("solid.box", {"length": l, "width": f"bottom - {DED}*module" if op == "new" else "bottom + 4*module", "height": "width" if op == "new" else "width + 2 mm", "corner": [x, "-bottom" if op == "new" else "-bottom - module", 0 if op == "new" else "-1 mm"],
                                                 "operation": op, "name": n, **({"body_name": "Rack"} if op == "new" else {"targets": ["Rack"]})})
        c += [("sketch.create", {"plane": MIDDLE, "name": "Tooth"}), ("sketch.line", {"points": side("-") + side("+")[::-1], "closed": True}), ("sketch.finish", {}),
              box("Bar", "-extra*pitch", "rack_l + 2*extra*pitch", "new"), *halves("join", "Rack", "-width/2*tan(helix_angle)", "first"),
              ("solid.pattern.rectangular", {"features": ["Lower half", "Upper half"], "dir1": [1, 0, 0], "count1": "teeth + 2*extra", "spacing1": "pitch", "name": "All teeth"}),
              box("Trim start", "-(extra + 2)*pitch", "(extra + 2)*pitch", "cut"), box("Trim end", "rack_l", "(extra + 2)*pitch", "cut")]
    elif kind == "ring":
        c += angles(inside=True) + outline("Tooth", MIDDLE)
        c += worked([("ring_d", "2*(tip_r + rim)", "outside of the ring", False)])
        c += [disc("Disc", "ring_d", 0, "width", "new", "Ring"), disc("Opening", "2*root_r", "-1 mm", "width + 2 mm", "cut", "Ring"), *halves("cut", "Ring"), around]
    else:
        c += angles() + worked([("shift_min", "max(0; 1 - teeth*sin(press_angle)^2/2)", "least shift for few teeth, so that they don't rub at the foot", True), ("hub_wall", "root_r - (shaft + gap)/2", "plastic between the hole and the teeth. Keep it above 2", False)])
        c += outline("Tooth", MIDDLE) + [disc("Disc", "2*root_r", 0, "width", "new", "Gear"), *halves("join", "Gear"), around, disc("Hole", "shaft + gap", "-1 mm", "width + 2 mm", "cut", "Gear"),
              ("solid.box", {"length": "flat + 1 mm", "width": "shaft + gap", "height": "width", "corner": ["(shaft + gap)/2 - flat", "-(shaft + gap)/2", 0], "operation": "join", "targets": ["Gear"], "name": "Flat of a D"})]
    c += [("config.column", {"param": "helix_angle"}), ("config.column", {"param": "double"})]
    return c + [("config.row", {"name": n, "values": {"param:helix_angle": f"{h} deg", "param:double": str(b)}}) for n, (h, b) in PRESETS.items()]


def path(kind):
    return "part.sc" if kind == DEFAULT else f"part-{kind}.sc"


def variants(hw):
    return [DEFAULT, "ring", "rack"]


def insert(p, kind=DEFAULT, name="Gear", folder="", **where):
    return ("component.insert_design", {"path": folder + path(kind), "name": name, "parameters": {k: f"{v} {unit(k)}".strip() for k, v in p.items()}, **where})


def turn(body, angle, at=(0, 0)):
    return ("solid.move", {"bodies": [body], "axis": [0, 0, 1], "origin": [*at, 0], "angle": f"{angle:.9f} deg"})


TOUCH = ("inspect.interference", {})


def rolling(p, q, steps=3, play=0.9):
    """Gear p at the origin, its mate q on +X. Both turn by one tooth in steps; at each, q also turns to almost the end of its play both ways."""
    a = p["module"] * (p["teeth"] + q["teeth"]) / 2
    c = [insert(p, name="A"), insert(q, name="B", translate=[a, 0, 0]), turn("Gear (2)", 180 + 180 / q["teeth"], (a, 0))]
    loose = play * degrees((p["backlash"] + q["backlash"]) / 4 / (q["module"] * q["teeth"] / 2))
    for _ in range(steps):
        c += [TOUCH, turn("Gear (2)", loose, (a, 0)), TOUCH, turn("Gear (2)", -2 * loose, (a, 0)), TOUCH, turn("Gear (2)", loose, (a, 0)), turn("Gear", 360 / p["teeth"] / steps), turn("Gear (2)", -360 / q["teeth"] / steps, (a, 0))]
    return c


def planetary(fits, over, sun=24, planet=18):
    """A sun, three planets and a ring, all touching nothing."""
    d, ring = {**defaults(fits), **over}, sun + 2 * planet
    a = d["module"] * (sun + planet) / 2
    mate = {"helix_angle": -d["helix_angle"]}
    c = [insert({**defaults(fits, "ring"), **over, **mate, "teeth": ring}, "ring", "Ring"), insert({**d, "teeth": sun}, name="Sun"), turn("Gear", 180 / sun)]
    for i in range(3):
        n, w = f"Gear ({i + 2})", 120 * i
        c += [insert({**d, **mate, "teeth": planet}, name=f"Planet {i + 1}", translate=[a, 0, 0]), turn(n, w), turn(n, -w * ring / planet, (a * cos(radians(w)), a * sin(radians(w))))]
    return c


def on_rack(fits, over, steps=3):
    """A gear that rolls along a rack."""
    p, k = {**defaults(fits), **over}, {**defaults(fits, "rack"), **over, "helix_angle": -over.get("helix_angle", 0.0)}
    r, pitch = p["module"] * p["teeth"] / 2, pi * p["module"]
    x = 5.5 * pitch
    c = [insert(k, "rack", "Rack"), insert(p, name="Gear", translate=[x, r, 0]), turn("Gear", 90 + 180 / p["teeth"] * (p["teeth"] % 4 == 0), (x, r))]
    for _ in range(steps):
        c += [TOUCH, ("solid.move", {"bodies": ["Gear"], "translate": [pitch / steps, 0, 0]}), turn("Gear", -360 / p["teeth"] / steps, (x + pitch / steps, r))]
        x += pitch / steps
    return c + [TOUCH]


def checks(hw, fits):
    d, helical, double = defaults(fits), {"helix_angle": 20.0}, {"helix_angle": 30.0, "double": 1}
    low = {k: v[0] for k, v in RANGES.items()}
    cases = [("spur", d), ("helical", {**d, **helical}), ("herringbone", {**d, **double}), ("small teeth, D shaft", {**d, "module": 1.0, "teeth": 40, "flat": 0.5, "helix_angle": -20.0}), ("12 teeth, shifted", {**d, "teeth": 12, "shift": 0.3}),
             ("low end of every range", {**low, "shift": 0.45}), ("large", {**d, "module": 5.0, "teeth": 45, "width": 40.0, "helix_angle": 35.0, "double": 1, "press_angle": 25.0, "shaft": 30.0, "gap": 0.6, "flat": 2.0, "shift": -0.5, "backlash": 1.0}), ("120 teeth", {**d, "teeth": 120, "module": 1.0})]
    for what, p in cases:
        yield what, [insert(p)], {"Gear": volume(p)}
    for kind, rows in (("ring", [("default", {}), ("herringbone", double), ("fewest teeth", {"teeth": 34, "rim": 3.0, "module": 1.0}), ("large", {"module": 3.0, "press_angle": 25.0, "helix_angle": 35.0, "width": 30.0, "rim": 20.0, "backlash": 1.0})]),
                       ("rack", [("default", {}), ("helical", helical), ("herringbone", double), ("low end", {k: v[0] for k, v in RACK_RANGES.items()}), ("large", {"module": 5.0, "teeth": 14, "width": 40.0, "helix_angle": 35.0, "double": 1, "press_angle": 25.0, "back": 20.0, "backlash": 1.0})])):
        for what, over in rows:
            p = {**defaults(fits, kind), **over}
            yield f"{kind}: {what}", [insert(p, kind)], {"Ring" if kind == "ring" else "Rack": volume(p, kind)}
    pairs = [("spur 20 and 33", {}, {"teeth": 33}), ("helical 20 and 31", helical, {"teeth": 31, "helix_angle": -20.0}), ("herringbone 18 and 40", {**double, "teeth": 18}, {"teeth": 40, "double": 1, "helix_angle": -30.0}),
             ("12 shifted and 36", {"teeth": 12, "shift": 0.3}, {"teeth": 36, "shift": -0.3}), ("pressure angle 25, 12 and 12", {"teeth": 12, "press_angle": 25.0}, {"teeth": 12, "press_angle": 25.0}), ("module 1, 20 and 60", {"module": 1.0}, {"module": 1.0, "teeth": 60})]
    for what, a, b in pairs:
        yield f"pair {what}: rolls through a tooth, and through its play, touching nothing", rolling({**d, **a}, {**d, **b}), None
    # The rack's teeth are swept along straight lines, not twisted: this is what shows that a gear turns the right way in both halves
    for what, over in (("spur", {}), ("helical", helical), ("left-hand helical", {"helix_angle": -20.0}), ("herringbone", double)):
        yield f"gear on a rack, {what}: rolls through a tooth, touching nothing", on_rack(fits, over), None
    for what, over in (("spur", {}), ("herringbone", double)):
        yield f"planetary set, {what}: sun, three planets and ring touch nothing", planetary(fits, over) + [TOUCH], None


TEST = {"module": 1.5, "teeth": 18, "width": 6.0, "shaft": 6.0}
PLAY = (0.1, 0.3, 0.5)
BASE, STAND = 2.4, 0.6                           # plate, and the washer that keeps a gear off it


def base(fits):
    """Three arms with a peg at the middle and at each end."""
    a, tall = TEST["module"] * TEST["teeth"], STAND + TEST["width"] + 1
    c = [("solid.cylinder", {"diameter": 12, "height": BASE, "base": [0, 0, 0], "operation": "new", "body_name": "Base"})]
    pegs = [(0, 0)] + [(a * cos(radians(w)), a * sin(radians(w))) for w in (0, 120, 240)]
    for i, w in enumerate((0, 120, 240)):
        c += [("solid.box", {"length": a, "width": 12, "height": BASE, "corner": [0, -6, 0], "operation": "new", "body_name": f"Arm{i}"}), turn(f"Arm{i}", w), ("solid.combine", {"target": "Base", "tools": [f"Arm{i}"], "operation": "join"})]
    for x, y in pegs:
        c += [("solid.cylinder", {"diameter": dia, "height": h, "base": [x, y, z], "operation": "join", "targets": ["Base"]}) for dia, h, z in ((12, BASE, 0), (10, STAND, BASE), (TEST["shaft"], tall, BASE))]
    return c


def star_area(a, w=12.0, n=60000):
    """Area of the base: three arms w wide and four discs, by strips."""
    R, area, step = w / 2, 0.0, (2 * a + 2 * w) / n
    dirs = [(cos(radians(t)), sin(radians(t))) for t in (0, 120, 240)]
    for i in range(n):
        y = -a - w + (i + 0.5) * step
        spans = []
        for dx, dy in dirs:
            lo, hi = -1e9, 1e9                   # 0 <= along <= a and |across| <= R
            for k, m0, least, most in ((dx, y * dy, 0.0, a), (-dy, y * dx, -R, R)):
                if abs(k) < 1e-12:
                    lo, hi = (lo, hi) if least <= m0 <= most else (1.0, 0.0)
                else:
                    e = sorted(((least - m0) / k, (most - m0) / k))
                    lo, hi = max(lo, e[0]), min(hi, e[1])
            spans.append((lo, hi))
        for cx, cy in [(0.0, 0.0)] + [(a * dx, a * dy) for dx, dy in dirs]:
            h = R * R - (y - cy) ** 2
            if h > 0:
                spans.append((cx - sqrt(h), cx + sqrt(h)))
        end = -1e9
        for lo, hi in sorted(s for s in spans if s[1] > s[0]):
            area += max(0.0, hi - max(lo, end)) * step
            end = max(end, hi)
    return area


def printable(hw, fits):
    """A base with four pegs, a gear for the middle, and three gears around it with one, two and three dots: 0.1, 0.3 and 0.5 play."""
    d = {**defaults(fits), **TEST, "gap": fits["joint_gap"]["peg_sliding"]["value"]}
    a, tall = TEST["module"] * TEST["teeth"], STAND + TEST["width"] + 1
    c = base(fits)
    want = {"Base": star_area(a) * BASE + 4 * pi * (25 * STAND + 9 * (tall - STAND))}
    for i, play in enumerate((0.0, *PLAY)):       # the middle one has none, so each pair has the play of the outer gear
        p = {**d, "backlash": 2 * play}
        x, y = 48 + 32 * (i % 2), -16 + 32 * (i // 2)
        c.append(insert(p, name=f"G{i}", translate=[x, y, 0]))
        n = "Gear" if i == 0 else f"Gear ({i + 1})"
        for k in range(i):
            w = radians(30 * (k - (i - 1) / 2))
            c.append(("solid.cylinder", {"diameter": 2, "height": 1, "base": [x + 7 * cos(w), y + 7 * sin(w), TEST["width"] - 0.6], "operation": "cut", "targets": [n]}))
        want[n] = volume(p) - i * pi * 0.6
    return c, want


OVERHANG = (0.0, "none expected")
WARNINGS = {"Flat of a D": "a round shaft has no flat, so it adds nothing there"}
MIN_GAP = 0.8


def assembled(hw, fits):
    """Left: a planetary set with herringbone teeth. Right: a helical pair, and a gear on a rack."""
    d = defaults(fits)
    c = planetary(fits, {"helix_angle": 30.0, "double": 1})
    h = {**d, "helix_angle": 20.0}
    at = 115
    c += [insert({**h, "teeth": 18}, name="Helical 1", translate=[at, 30, 0]), insert({**h, "helix_angle": -20.0, "teeth": 30}, name="Helical 2", translate=[at + 48, 30, 0]), turn("Gear (6)", 180 / 30, (at + 48, 30))]
    x = at - 10 + 5.5 * 2 * pi
    c += [insert(defaults(fits, "rack"), "rack", "Rack", translate=[at - 10, -50, 0]), insert(d, name="On rack", translate=[x, -30, 0]), turn("Gear (7)", 90 + 9, (x, -30))]
    return c + [TOUCH]


def loads(hw, fits):
    """For tools/strength.py."""
    p = defaults(fits)
    r = p["module"] * p["teeth"] / 2
    return [{"name": "One tooth pushed at its tip", "note": "The default spur gear: module 2, 8 wide. The whole force on the outer third of a single tooth, the worst moment of the turn; the gear is held in its hole. Gears with more teeth are a little stronger. **Not simulated:** the grip on the shaft, wear and heat.",
             "commands": [insert(p)], "force": (0, -1, 0), "up": {"flat, as it prints": (0, 0, 1), "standing on its rim": (1, 0, 0)}, "pull": False, "look": (0.5, 0.9, 1.1),
             "held": lambda x, y, z, a, b, c: x * x + y * y < (p["shaft"] / 2 + 0.5) ** 2, "push": lambda x, y, z, a, b, c: (x > r + 0.5) & (y > 0) & (y < 2.5) & (b > 0.5) & (abs(c) < 0.1)}]
