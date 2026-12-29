"""Push-in peg: two spring arms with hooks that click behind a round hole.

part.sc: a loose peg with a head, printed lying on its flat side. Origin on the surface the head rests on, on the peg's axis, +Z out of the head: the peg points down.
Bodies: Peg, Cut (the hole through everything it holds).
part-post.sc: a peg that grows out of a part and prints upright, inside a post that the held panel rests on. Origin on the surface it stands on, +Z towards the panel.
Bodies: Add (join it to the part), Cut (the hole in the panel).

Each arm is the outer slice of a round peg. A tongue between the arms stops them before they bend too far; their length follows from that and the strain limit.
"""
from math import asin, pi, radians, sqrt, tan

DEFAULT, POST = "loose", "post"
CREST, POINT, RAMP, LEAD = 0.4, 0.6, 30.0, 0.3
#  flat top of a hook; tip thinner than the peg, each side; slope of the tip; chamfer of the hole
SPARE = 0.1                                      # an arm can bend this much further than its hook needs
SHARE = 1.8                                      # strain = SHARE x thickness x bend / length^2. 1.5 for a plain strip; the outside of a round slice is further from its middle
FLAT = 0.7                                       # the flat sides are this share of the radius from the axis
ROOM, TUBE = 0.6, 1.6                            # post: free space round the arms, and its wall
MARGIN = 0.5                                     # solid peg between the head and the start of the slits
END, ABOVE = 0.5, 1.0                            # room past the tip in a closed hole; what Cut clears beyond the surface
PRESETS = {"removable": 45.0, "fixed": 80.0}
RANGES = {"d": (6.5, 16.0), "arm_t": (1.2, 1.8), "hook": (0.6, 1.0), "grip": (6.0, 40.0), "head_d": (10.0, 30.0), "head_h": (1.6, 5.0), "hold_angle": (35.0, 80.0), "gap": (0.2, 0.6), "slack": (0.0, 0.4)}
POST_RANGES = {**{k: RANGES[k] for k in ("d", "arm_t", "hook", "hold_angle", "gap", "slack")}, "stand": (5.0, 40.0), "panel": (1.2, 6.0)}
OVERHANG = (60.0, "undersides of the hooks and of the panel's hole edges, at the most 1 mm wide, and the round holes' roofs")


def defaults(fits, kind=DEFAULT, preset="removable"):
    d = {"d": 8.0, "arm_t": 1.6, "hook": 0.7, "hold_angle": PRESETS[preset], "gap": fits["joint_gap"]["peg_sliding"]["value"], "slack": fits["snap_fit"]["slack"]["value"]}
    return {**d, **({"grip": 12.0, "head_d": 12.0, "head_h": 2.4} if kind == DEFAULT else {"stand": 14.0, "panel": 3.0})}


def limit(fits, kind):
    return fits["snap_strain"]["along_layers" if kind == DEFAULT else "across_layers"]["value"]


def unit(k):
    return "deg" if k.endswith("angle") else "mm"


def shape(p, fits, kind=DEFAULT):
    s = {"r": p["d"] / 2, "cot": 1 / tan(radians(p["hold_angle"])), "bend": p["hook"] + SPARE}
    s["arm_l"] = sqrt(100 * SHARE * p["arm_t"] * s["bend"] / limit(fits, kind))
    s["in"] = s["r"] - p["arm_t"]                            # inside of an arm
    s["tongue"] = s["in"] - s["bend"]
    least = s["arm_l"] + s["bend"] / 2 + MARGIN - p["slack"] + p["gap"] / 2 * s["cot"]
    s["held"] = max(p["grip"], least) if kind == DEFAULT else max(p["stand"], least - p["panel"]) + p["panel"]
    s["stand"] = s["held"] - p.get("panel", 0.0)
    s["hold"] = s["held"] + p["slack"] - p["gap"] / 2 * s["cot"]    # where the holding faces start, from the origin
    s["root"] = s["hold"] - s["arm_l"]
    s["peak"] = s["hold"] + p["hook"] * s["cot"]
    s["tip"] = s["peak"] + CREST + (p["hook"] + POINT) / tan(radians(RAMP))
    s["flat"] = FLAT * s["r"] if kind == DEFAULT else 1e3
    s["cave"] = s["r"] + ROOM
    s["post_r"] = max(s["cave"] + TUBE, s["r"] + p["gap"] / 2 + LEAD + TUBE)
    return s


# ---- Volumes from the cross-sections, independent of the CAD

def disc(R, f):
    """Area of a circle between two flats at distance f from its middle."""
    return pi * R * R if f >= R else 2 * (f * sqrt(R * R - f * f) + R * R * asin(f / R))


def band(R, f, a):
    """The part of it nearer than a to the plane between the arms."""
    if a >= R:
        return disc(R, f)
    if f < sqrt(R * R - a * a):
        return 4 * a * f
    top = min(f, R)
    F = lambda y: (y * sqrt(max(0.0, R * R - y * y)) + R * R * asin(min(1.0, y / R))) / 2
    e = sqrt(R * R - a * a)
    return 4 * (a * e + F(top) - F(e))


def along(a, b, area, n=600):
    return sum(area(a + (i + 0.5) * (b - a) / n) for i in range(n)) * (b - a) / n


def radius(p, s, z):
    if z <= s["hold"]:
        return s["r"]
    if z <= s["peak"]:
        return s["r"] + (z - s["hold"]) / s["cot"]
    return s["r"] + p["hook"] - max(0.0, z - s["peak"] - CREST) * tan(radians(RAMP))


def shank(p, s, z0):
    """The peg from z0 to its tip, with its slits."""
    f, w = s["flat"], s["bend"]
    v = 0.0
    for a, b in ((z0, s["root"]), (s["root"], s["hold"]), (s["hold"], s["peak"]), (s["peak"], s["peak"] + CREST), (s["peak"] + CREST, s["tip"])):
        def area(z):
            R = radius(p, s, z)
            cut = 0.0 if z < s["root"] else band(R, f, s["in"]) - (band(R, f, s["tongue"]) if z < s["hold"] else 0.0)
            return disc(R, f) - cut
        v += along(a, b, area)
    # round ends of the slits, in strips across
    n, r = 2000, w / 2
    for i in range(n):
        x = s["tongue"] + (i + 0.5) * w / n
        v -= 2 * sqrt(r * r - (x - s["tongue"] - r) ** 2) * 2 * min(f, sqrt(s["r"] ** 2 - x * x)) * w / n
    return v


def hole_volume(p, s, kind):
    r = s["r"] + p["gap"] / 2
    lead = pi * (r * LEAD ** 2 + LEAD ** 3 / 3)
    if kind == POST:
        return pi * r * r * (p["panel"] + 2 * ABOVE) + lead + pi * ((r + LEAD) ** 2 - r * r) * ABOVE
    return pi * r * r * (s["held"] + ABOVE) + lead + pi * (r + p["hook"]) ** 2 * (s["tip"] + END - s["held"])


def volumes(p, fits, kind=DEFAULT):
    s = shape(p, fits, kind)
    if kind == DEFAULT:
        return {"Peg": shank(p, s, 0.0) + disc(p["head_d"] / 2, s["flat"]) * p["head_h"], "Cut": hole_volume(p, s, kind)}
    floor = s["root"] - s["bend"] / 2 - MARGIN / 2           # bottom of the space round the arms
    ring = lambda a, b: pi * (s["post_r"] ** 2 - a * a) * b
    return {"Add": shank(p, s, floor) + pi * s["post_r"] ** 2 * floor + ring(s["cave"], s["stand"] - floor), "Cut": hole_volume(p, s, kind)}


# ---- The CAD

def commands(hw, fits, kind=DEFAULT):
    d, loose, lim = defaults(fits, kind), kind == DEFAULT, limit(fits, kind)
    rng = RANGES if loose else POST_RANGES
    notes = {"d": "Diameter of the peg. The hole is this plus gap.", "arm_t": "Thickness of an arm in the middle.", "hook": "How far the hooks stick out.",
             "hold_angle": "Slope of the holding faces. 45 pulls out again, 80 holds for good. Set by the preset.", "gap": "TOTAL play in the hole, on the diameter. peg_sliding in fits.yaml.",
             "slack": "How loose the held parts are along the peg. snap_fit in fits.yaml.", "grip": "Thickness of everything it holds together. Has a least value: see held.",
             "head_d": "Diameter of the head, before its flat sides.", "head_h": "Height of the head.", "stand": "How high the panel stands above the surface. Has a least value: see post_h.", "panel": "Thickness of the panel."}
    c = [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}", "comment": "{} Range {:g} to {:g}".format(notes[k], *rng[k])}) for k, v in d.items()]
    least = f"arm_l + bend/2 + {MARGIN} mm - slack + gap/2*cot"
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **u}) for n, e, note, u in [
        ("cot", "cos(hold_angle)/sin(hold_angle)", "for the holding faces", {"unit": ""}), ("bend", f"hook + {SPARE} mm", "how far an arm can bend before the tongue stops it", {}),
        ("arm_l", f"sqrt({100 * SHARE / lim:.9f}*arm_t*bend)", f"length of an arm, for at most {lim:g} % strain", {}),
        *([("held", f"max(grip; {least})", "real distance from the head to the end of the hole. If it is more than grip, the peg is loose: make the parts thicker", {})] if loose else
          [("post_h", f"max(stand; {least} - panel)", "real height of the post, under the panel", {}), ("held", "post_h + panel", "from the surface to the far side of the panel", {})]),
        ("hold", "held + slack - gap/2*cot", "where the holding faces start", {}), ("root", "hold - arm_l", "where the slits end", {}), ("peak", "hold + hook*cot", "where the hooks are widest", {}),
        ("tip", f"peak + {CREST} mm + (hook + {POINT} mm)*{1 / tan(radians(RAMP)):.9f}", "end of the peg", {}), ("inside", "d/2 - arm_t", "from the axis to an arm", {}), ("hole_d", "d + gap", "diameter of the hole", {})]]
    if not loose:
        c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
            ("cave_d", f"d + {2 * ROOM} mm", "space round the arms"), ("cave_z", f"root - bend/2 - {MARGIN / 2} mm", "bottom of that space"),
            ("post_d", f"max(cave_d + {2 * TUBE} mm; hole_d + {2 * (LEAD + TUBE)} mm)", "outside of the post")]]
    down = loose

    def round_(name, body, d1, d2, a, b, op="join"):
        """A cylinder or cone from a to b along the peg, d1 wide at a."""
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        size = {"diameter": d1} if d2 is None else {"diameter": d2 if down else d1, "top_diameter": d1 if down else d2}
        return ("solid.cylinder" if d2 is None else "solid.cone", {**size, "height": f"({b}) - ({a})", "base": [0, 0, f"-({b})" if down else a], "operation": op, "name": name, **where})

    def box(name, x, wide, a, b, y="2*d"):
        return ("solid.box", {"length": wide, "width": y, "height": f"({b}) - ({a})", "corner": [x, f"-({y})/2", f"-({b})" if down else a], "operation": "cut", "targets": ["Peg"], "name": name})

    top = f"peak + {CREST} mm"
    c += [round_("Shank", "Peg", "d", None, "0*d" if loose else "cave_z - 0.1 mm", "hold", "new"), round_("Hold", "Peg", "d", "d + 2*hook", "hold", "peak"), round_("Crest", "Peg", "d + 2*hook", None, "peak", top),
          round_("Tip", "Peg", "d + 2*hook", f"d - {2 * POINT} mm", top, "tip")]
    if loose:
        c.append(round_("Head", "Peg", "head_d", None, "-head_h", "0*d"))
        c += [("solid.box", {"length": "2*head_d + 2*d", "width": "head_d + d", "height": "head_h + tip + 2 mm", "corner": ["-head_d - d", y, "-tip - 1 mm"], "operation": "cut", "targets": ["Peg"], "name": n})
              for n, y in (("Flat 1", f"{FLAT}*d/2"), ("Flat 2", f"-{FLAT}*d/2 - head_d - d"))]
    c += [box("Slit 1", "inside - bend", "bend", "root", "tip + 1 mm"), box("Slit 2", "-inside", "bend", "root", "tip + 1 mm"), box("Free end", "-inside", "2*inside", "hold", "tip + 1 mm")]
    c += [("solid.cylinder", {"diameter": "bend", "height": "2*d", "base": [x, "-d", "-root" if down else "root"], "axis": [0, 1, 0], "operation": "cut", "targets": ["Peg"], "name": n})
          for n, x in (("Slit end 1", "inside - bend/2"), ("Slit end 2", "bend/2 - inside"))]
    if loose:
        c += [round_("Hole", "Cut", "hole_d", None, f"-{ABOVE} mm", "held", "new"), round_("Lead", "Cut", f"hole_d + {2 * LEAD} mm", "hole_d", "0*d", f"{LEAD} mm"),
              round_("Room", "Cut", "hole_d + 2*hook", None, "held", f"tip + {END} mm")]
    else:
        c += [round_("Post", "Add", "post_d", None, "0*d", "post_h", "new"), round_("Space", "Add", "cave_d", None, "cave_z", "post_h + 1 mm", "cut"),
              ("solid.combine", {"target": "Add", "tools": ["Peg"], "operation": "join", "name": "Join peg"}),
              round_("Hole", "Cut", "hole_d", None, f"post_h - {ABOVE} mm", f"held + {ABOVE} mm", "new"), round_("Lead", "Cut", f"hole_d + {2 * LEAD} mm", "hole_d", "post_h", f"post_h + {LEAD} mm"),
              round_("Below", "Cut", f"hole_d + {2 * LEAD} mm", None, f"post_h - {ABOVE} mm", "post_h")]
    return c + [("config.column", {"param": "hold_angle"})] + [("config.row", {"name": n, "values": {"param:hold_angle": f"{v} deg"}}) for n, v in PRESETS.items()]


def path(kind):
    return "part.sc" if kind == DEFAULT else f"part-{kind}.sc"


def variants(hw):
    return [DEFAULT, POST]


def insert(p, kind=DEFAULT, name="Peg", **where):
    return ("component.insert_design", {"path": path(kind), "name": name, "parameters": {k: f"{v} {unit(k)}" for k, v in p.items()}, **where})


SPLIT = 0.4                                      # share of the held thickness that the upper part takes in checks and pictures


def joined(p, fits, kind=DEFAULT, side=20.0):
    """The peg in use: through two parts, or a panel on its post. Also the volumes of those parts."""
    s = shape(p, fits, kind)
    r = s["r"] + p["gap"] / 2
    lead = pi * (r * LEAD ** 2 + LEAD ** 3 / 3)
    box = lambda n, z, h: ("solid.box", {"length": side, "width": side, "height": h, "corner": [-side / 2, -side / 2, z], "operation": "new", "body_name": n})
    if kind == DEFAULT:
        t = SPLIT * s["held"]
        return ([box("Upper", -t, t), box("Lower", -s["held"], s["held"] - t), insert(p), ("solid.combine", {"target": "Upper", "tools": ["Cut"], "operation": "cut", "keep_tools": True}),
                 ("solid.combine", {"target": "Lower", "tools": ["Cut"], "operation": "cut"})],
                {"Upper": side ** 2 * t - pi * r * r * t - lead, "Lower": (side ** 2 - pi * r * r) * (s["held"] - t), "Peg": volumes(p, fits)["Peg"]})
    return ([box("Host", -3, 3), box("Panel", s["stand"], p["panel"]), insert(p, POST), ("solid.combine", {"target": "Host", "tools": ["Add"], "operation": "join"}), ("solid.combine", {"target": "Panel", "tools": ["Cut"], "operation": "cut"})],
            {"Host": side ** 2 * 3 + volumes(p, fits, POST)["Add"], "Panel": (side ** 2 - pi * r * r) * p["panel"] - lead})


def bite(p, fits, kind, d):
    """What the hooks and the last part share when that part is pushed d against them, the arms not bending: rings outside the hole, less the gap between the arms."""
    s = shape(p, fits, kind)
    r = s["r"] + p["gap"] / 2

    def area(z):
        R = radius(p, s, z)
        if R <= r:
            return 0.0
        whole = lambda q: disc(q, s["flat"]) - band(q, s["flat"], s["in"])
        return whole(R) - whole(r)
    return along(s["held"], s["held"] + d, area, 4000)


def checks(hw, fits):
    touch = ("inspect.interference", {})
    for kind in (DEFAULT, POST):
        rng = RANGES if kind == DEFAULT else POST_RANGES
        low, high = ({k: v[i] for k, v in rng.items()} for i in (0, 1))
        low = {**low, "hold_angle": 45.0}
        tall = {"grip": 25.0} if kind == DEFAULT else {"stand": 25.0}
        cases = [(n, defaults(fits, kind, n)) for n in PRESETS] + [("low end of every range", low), ("high end of every range", high), ("thinnest peg, thickest arms", {**low, "arm_t": 1.8, "hook": 1.0, "d": 8.0, **tall}),
                                                                  ("thickest peg, thinnest arms", {**high, "arm_t": 1.2, "hook": 0.6, "hold_angle": 60.0})]
        for what, p in cases:
            s = shape(p, fits, kind)
            assert s["tongue"] >= 0.7 and p["hook"] - p["gap"] / 2 >= 0.29 and s["root"] - s["bend"] / 2 >= MARGIN - 1e-9, (what, s)
            v = volumes(p, fits, kind)
            yield f"{kind}, {what}", [insert(p, kind)], v
            held, want = joined(p, fits, kind, 40.0)
            yield f"{kind}, {what}: in use, touching nothing", held + ([touch] if kind == DEFAULT else [("solid.move", {"bodies": ["Panel"], "translate": [0, 0, 0.5 * p["slack"] + 0.001]}), touch]), want
            last, sign = ("Lower", -1) if kind == DEFAULT else ("Panel", 1)
            if p["slack"]:
                yield f"{kind}, {what}: moved by 95 % of its slack", held + [("solid.move", {"bodies": [last], "translate": [0, 0, sign * 0.95 * p["slack"]]}), touch], None
            d, body = p["slack"] + 0.2, "Peg" if kind == DEFAULT else "Host"
            total = bite(p, fits, kind, d)
            # keep only what is shared; the post's own base isn't touched by the panel
            yield (f"{kind}, {what}: pushed further, both hooks hold by the calculated volume", held + [("solid.move", {"bodies": [last], "translate": [0, 0, sign * d]}), *([("solid.remove", {"bodies": ["Upper"]})] if kind == DEFAULT else []),
                   ("solid.combine", {"target": body, "tools": [last], "operation": "intersect"})], {body: total / 2, f"{body} (1)": total / 2})


PLATE = 24.0                                     # side of the test pieces


def printable(hw, fits):
    """A loose peg of each kind and a spare, two plates for them, and a post with its panel. Marks: one = removable, two = fixed."""
    c, want, x = [], {}, 0.0
    p = defaults(fits)
    s = shape(p, fits)
    r = s["r"] + p["gap"] / 2
    t, lead = 5.0, pi * (r * LEAD ** 2 + LEAD ** 3 / 3)
    long = 2 * PLATE
    for body, y, h, z in (("Upper", 0.0, t, t), ("Lower", PLATE + 4, p["grip"] - t, p["grip"])):
        c.append(("solid.box", {"length": long, "width": PLATE, "height": h, "corner": [0, y, 0], "operation": "new", "body_name": body}))
        for i in (0, 1):
            c += [insert(p, name=f"{body} hole {i}", translate=[PLATE * (i + 0.5), y + PLATE / 2, z]), ("solid.remove", {"bodies": ["Peg"]}), ("solid.combine", {"target": body, "tools": ["Cut"], "operation": "cut"})]
        want[body] = long * PLATE * h - 2 * (pi * r * r * h + (lead if body == "Upper" else 0))
    for i, preset in enumerate(("removable", "removable", "fixed")):
        q, body = defaults(fits, preset=preset), f"Peg {i + 1}"
        k = shape(q, fits)
        c += [insert(q, name=body, matrix=[1, 0, 0, 8 + 16 * i, 0, 0, 1, -8, 0, -1, 0, k["flat"]]), ("solid.remove", {"bodies": ["Cut"]}), ("body.rename", {"body": "Peg", "name": body})]
        n = 1 if preset == "removable" else 2
        for m in range(n):                       # engraved in the head's flat side
            c.append(("solid.box", {"length": 0.8, "width": 1.6, "height": 1, "corner": [8 + 16 * i - 0.4 + 1.8 * (m - (n - 1) / 2), -8 + 0.4, 2 * k["flat"] - 0.4], "operation": "cut", "targets": [body]}))
        want[body] = volumes(q, fits)["Peg"] - n * 0.8 * 1.6 * 0.4
    q = defaults(fits, POST)
    k = shape(q, fits, POST)
    x = long + 4 + PLATE / 2
    c += [("solid.box", {"length": PLATE, "width": PLATE, "height": 3, "corner": [x - PLATE / 2, 0, 0], "operation": "new", "body_name": "Post"}), insert(q, POST, "Post", translate=[x, PLATE / 2, 3]),
          ("solid.combine", {"target": "Post", "tools": ["Add"], "operation": "join"}), ("solid.remove", {"bodies": ["Cut"]}),
          ("solid.box", {"length": PLATE, "width": PLATE, "height": q["panel"], "corner": [x - PLATE / 2, PLATE + 4, 0], "operation": "new", "body_name": "Panel"}),
          insert(q, POST, "Panel hole", translate=[x, 1.5 * PLATE + 4, -k["stand"]]), ("solid.combine", {"target": "Panel", "tools": ["Cut"], "operation": "cut"}), ("solid.remove", {"bodies": ["Add"]})]
    want["Post"] = PLATE ** 2 * 3 + volumes(q, fits, POST)["Add"]
    want["Panel"] = (PLATE ** 2 - pi * r * r) * q["panel"] - lead
    return c, want


MIN_GAP = 0.8                                    # the slits beside the tongue


def assembled(hw, fits):
    """Left: a loose peg through two parts. Right: a panel on a post. Cut through the middle."""
    a, b = joined(defaults(fits), fits)[0], joined(defaults(fits, POST), fits, POST)[0]
    s = shape(defaults(fits), fits)
    return a + [("solid.move", {"bodies": ["Upper", "Lower", "Peg"], "translate": [-26, 0, s["held"]]})] + b


SECTION = "y=0,flip"


def loads(hw, fits):
    """For tools/strength.py."""
    a, b = defaults(fits, preset="fixed"), defaults(fits, POST, "fixed")
    s, k = shape(a, fits), shape(b, fits, POST)
    near = lambda x, y: (x * x + y * y) ** 0.5
    note = " **Not simulated:** the hooks slipping off, and the held parts. The removable one lets go much earlier: see How hard it holds."
    return [{"name": "Loose peg pulled by its head, `fixed`", "note": "8 mm peg through 12 mm. The head is held from below, the hooks are pulled away from it." + note,
             "commands": [insert(a)], "remove": ["Cut"], "force": (0, 0, -1), "up": {"lying on its flat": (0, 1, 0), "standing, don't": (0, 0, 1)}, "look": (0.5, -1, 0.3),
             "held": lambda x, y, z, nx, ny, nz: (abs(z) < 0.01) & (nz < -0.9), "push": lambda x, y, z, nx, ny, nz: (z < -s["hold"] + 0.01) & (nz > 0.9) & (near(x, y) > s["r"] + 0.05)},
            {"name": "Panel pulled off its post, `fixed`", "note": "8 mm peg in a post of 14 mm, printed upright, so the layers are pulled apart. The post is held at its foot." + note,
             "commands": [insert(b, POST)], "remove": ["Cut"], "force": (0, 0, 1), "up": {"upright": (0, 0, 1)}, "cut": ("y", 0.0, "above"), "look": (0.5, -1, 0.4),
             "held": lambda x, y, z, nx, ny, nz: z < 0.01, "push": lambda x, y, z, nx, ny, nz: (z > k["hold"] - 0.01) & (nz < -0.9) & (near(x, y) > k["r"] + 0.05)}]
