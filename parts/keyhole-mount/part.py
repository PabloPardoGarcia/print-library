"""Keyhole that hangs a part on a screw in the wall. One Cut body, no Add.

Origin on the back, where the seated screw's axis goes through it. +Z towards the wall, +Y up when it hangs: the entry hole is at y = -travel.
"""
from math import asin, atan, degrees, pi, radians, sqrt, tan

ABOVE, BEHIND, SIDE = 1.0, 2.0, 4.0              # test blocks: plastic behind the head, and around the channel
VIEW = "below"
RANGES = {"head_d": (5.0, 16.0), "head_h": (1.0, 8.0), "shank_d": (2.5, 8.0), "cone_angle": (0.0, 120.0), "travel": (9.0, 30.0), "lip": (1.2, 5.0),
          "head_extra": (0.5, 2.0), "slot_extra": (0.3, 1.5), "head_room": (0.5, 3.0), "above": (0.5, 30.0)}
OVERHANG = (160.0, "end of the head channel, a bridge as wide as the head + 1 mm when the back lies on the bed")
# No MIN_WALL: the lip runs out to nothing where the entry hole touches the channel wall, by design. Calculated: lip 2, behind the head 2, sides 4.
WARNINGS = {"Slope seat": "adds nothing when cone_angle is 0, by design", "Slope sides": "adds nothing when cone_angle is 0, by design"}

# Examples, not screws the owner is known to have. 4 mm wood screws from the DIN tables at fasten.it (nominal head diameter, greatest head height).
EXAMPLES = [{"name": "example pan 4", "head_d": 8.0, "head_h": 2.8, "shank_d": 4.0, "cone_angle": 0.0},             # DIN 7996
            {"name": "example countersunk 4", "head_d": 7.5, "head_h": 2.2, "shank_d": 4.0, "cone_angle": 90.0}]    # DIN 7997


def presets(hw, fits):
    f = fits["keyhole"]
    for e in EXAMPLES:
        yield {**e, "travel": 10.0, "lip": 2.0, "head_extra": f["head_extra_d"]["value"], "slot_extra": f["slot_extra_d"]["value"],
               "head_room": f["head_room"]["value"], "above": ABOVE}


def unit(name):
    return "deg" if name.endswith("angle") else "mm"


def over(p):
    return {k: f"{p[k]} {unit(k)}" for k in RANGES}


def shape(p):
    wide, slot = p["head_d"] + p["head_extra"], p["shank_d"] + p["slot_extra"]
    cone = (wide - slot) / 2 / tan(radians(p["cone_angle"] / 2)) if p["cone_angle"] else 0.0
    return {"wide": wide, "slot": slot, "cone": cone, "deep": p["lip"] + max(p["head_h"], cone) + p["head_room"]}


def strip(r, w):
    """Area of the upper half of a circle of radius r that lies within w/2 of its vertical axis."""
    h = min(w / 2, r)
    return h * sqrt(r * r - h * h) + r * r * asin(h / r)


def section(p, w):
    """Area of the entry hole and a round-ended slot of width w together."""
    r = shape(p)["wide"] / 2
    return pi * r * r + w * p["travel"] + pi * w * w / 8 - strip(r, w)


def volume(p, outside=None):
    """Volume of the cut, reaching `outside` past the back."""
    s, n = shape(p), 4000
    v = section(p, s["slot"]) * (p["lip"] + (p["above"] if outside is None else outside)) + section(p, s["wide"]) * (s["deep"] - p["lip"] - s["cone"])
    return v + sum(section(p, s["slot"] + (s["wide"] - s["slot"]) * (i + 0.5) / n) for i in range(n)) * s["cone"] / n


def size(p):
    s = shape(p)
    return s["wide"], p["travel"] + s["wide"], s["deep"] + p["above"]


def commands(hw, fits):
    rows = list(presets(hw, fits))
    notes = {"head_d": "Widest part of the screw's head. The default is an EXAMPLE: measure the screw.", "head_h": "Height of the whole head, cone included. EXAMPLE: measure it.",
             "shank_d": "Screw diameter over the thread. EXAMPLE: measure it.", "cone_angle": "Countersunk head: full angle of its cone, 90 deg for metric screws. 0 = flat underneath.",
             "travel": "How far the part drops from the entry hole to its seat. At least head_d + head_extra.", "lip": "Plastic between the wall and the head: what carries the part.",
             "head_extra": "Entry hole and channel wider than the head by this. From fits.yaml.", "slot_extra": "Slot wider than the shank by this. From fits.yaml.",
             "head_room": "Channel deeper than the head by this: how exactly the screw must be driven. From fits.yaml.", "above": "Space cleared outside the back, towards the wall."}
    c = [("parameters.add", {"name": k, "expression": f"{rows[0][k]} {unit(k)}", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k in RANGES]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
        ("wide", "head_d + head_extra", "width of the entry hole and the head channel"),
        ("slot", "shank_d + slot_extra", "width of the narrow slot"),
        ("cone_h", "if(gt(cone_angle; 0 deg); (wide - slot)/2/tan(max(cone_angle; 1 deg)/2); 0 mm)", "depth of the sloped part of the lip"),
        ("deep", "lip + max(head_h; cone_h) + head_room", "depth of the whole cut. The part must be at least 2 mm thicker"),
        ("hold", "(head_d - slot)/2", "how far the lip reaches under the head on each side. Keep it at 1 or more")]]
    slope = "max(cone_h; 0.1 mm)"                # without a cone this lies inside the channel

    def pill(name, width, z, height, op):
        """Round-ended slot from the entry hole to the seat, z being its lowest point."""
        first = {"body_name": "Cut"} if op == "new" else {"targets": ["Cut"]}
        return [("solid.cylinder", {"diameter": width, "height": height, "base": [0, 0, z], "operation": op, "name": f"{name} seat", **first}),
                ("solid.box", {"length": width, "width": "travel", "height": height, "corner": [f"-{width}/2", "-travel", z], "operation": "join", "targets": ["Cut"], "name": name})]

    c += pill("Channel", "wide", "-deep", "deep - lip - cone_h", "new")
    c += pill("Slot", "slot", "-deep", "deep + above", "join")
    c += [
        ("solid.cylinder", {"diameter": "wide", "height": "deep + above", "base": [0, "-travel", "-deep"], "operation": "join", "targets": ["Cut"], "name": "Entry"}),
        ("solid.cone", {"diameter": "wide", "top_diameter": "slot", "height": slope, "base": [0, 0, f"-lip - {slope}"], "operation": "join", "targets": ["Cut"], "name": "Slope seat"}),
        ("sketch.create", {"plane": "XZ", "offset": "-travel", "name": "Slope"}),                         # sketch y is -z
        ("sketch.line", {"points": [["-slot/2", "lip"], ["slot/2", "lip"], ["wide/2", f"lip + {slope}"], ["-wide/2", f"lip + {slope}"]], "closed": True}),
        ("sketch.finish", {}),
        ("solid.extrude", {"sketch": "Slope", "distance": "travel", "operation": "join", "targets": ["Cut"], "name": "Slope sides"}),
    ]
    cols = [k for k in RANGES if k != "above"]
    c += [("config.column", {"param": k}) for k in cols]
    c += [("config.row", {"name": r["name"], "values": {f"param:{k}": f"{r[k]} {unit(k)}" for k in cols}}) for r in rows]
    return c


def screw(p, y, under):
    """Stand-in screw with its axis at y, and the underside of its head (where a cone starts) `under` below the back."""
    t = min((p["head_d"] - p["shank_d"]) / 2 / tan(radians(p["cone_angle"] / 2)), p["head_h"]) if p["cone_angle"] else 0.0
    c = [("solid.cylinder", {"diameter": p["shank_d"], "height": 40, "base": [0, y, -under - 0.01], "operation": "new", "body_name": "Screw"}),
         ("solid.cylinder", {"diameter": p["head_d"], "height": p["head_h"] - t, "base": [0, y, -under - p["head_h"]], "operation": "join", "targets": ["Screw"]})]
    if t:
        c.append(("solid.cone", {"diameter": p["head_d"], "top_diameter": p["shank_d"], "height": t, "base": [0, y, -under - t], "operation": "join", "targets": ["Screw"]}))
    return c


def block(p):
    """A block with one keyhole, back at z = 0, and its calculated volume."""
    s = shape(p)
    x, y, z = s["wide"] + 2 * SIDE, p["travel"] + s["wide"] + 2 * SIDE, s["deep"] + BEHIND
    return [("solid.box", {"length": x, "width": y, "height": z, "corner": [-x / 2, -p["travel"] - s["wide"] / 2 - SIDE, -z], "body_name": "Block"}),
            ("component.insert_design", {"path": "part.sc", "name": "Keyhole", "parameters": over(p)}),
            ("solid.combine", {"target": "Block", "tools": ["Cut"], "operation": "cut"})], x * y * z - volume(p, 0)


def caught(p, past):
    """Volume of head inside the lip when the seated screw is pulled `past` beyond first contact. Slice by slice: head disc minus the opening at that depth."""
    s, n, v = shape(p), 4000, 0.0
    slope = tan(radians(p["cone_angle"] / 2)) if p["cone_angle"] else 0.0
    start = (-(p["slot_extra"] / 2) / slope if slope else 0.0) - past      # underside of the head, below the lip's inner edge
    for lo, hi in ((start, 0.0), (0.0, min(s["cone"], start + p["head_h"]))):   # the straight and the sloped part of the lip
        for i in range(n):
            t = lo + (i + 0.5) * (hi - lo) / n                             # depth below the lip's inner edge
            r = min(p["head_d"] / 2, p["shank_d"] / 2 + (t - start) * slope) if slope else p["head_d"] / 2
            w = s["slot"] + 2 * max(t, 0.0) * slope
            if r > w / 2:
                v += (pi * r * r - pi * w * w / 8 - strip(r, w)) * (hi - lo) / n
    return start, v


def checks(hw, fits):
    rows = list(presets(hw, fits))
    for r in rows:
        yield f"{r['name']} has the calculated size", [("component.insert_design", {"path": "part.sc", "configuration": r["name"]})], {"Cut": (volume(r), size(r))}
    ends = {end: {k: v[i] for k, v in RANGES.items()} for i, end in enumerate(("low end", "high end"))}
    for end, p in [*ends.items(), ("low end, with a cone", {**ends["low end"], "cone_angle": 60.0})]:
        yield f"every range at its {end}", [("component.insert_design", {"path": "part.sc", "parameters": over(p)})], {"Cut": (volume(p), size(p))}

    largest = {"head_d": 16.0, "head_h": 8.0, "shank_d": 8.0, "travel": 30.0, "lip": 5.0}
    for r in rows + [{**rows[0], **largest, "name": "largest flat head"}, {**rows[1], **largest, "name": "largest countersunk"}]:
        cut, v = block(r)
        head = pi / 4 * (r["head_d"] ** 2 * r["head_h"] + r["shank_d"] ** 2 * 40)
        t = (r["head_d"] - r["shank_d"]) / 2 / tan(radians(r["cone_angle"] / 2)) if r["cone_angle"] else 0.0
        head += pi / 12 * t * (r["head_d"] ** 2 + r["head_d"] * r["shank_d"] + r["shank_d"] ** 2) - pi / 4 * t * r["head_d"] ** 2
        head -= pi / 4 * r["shank_d"] ** 2 * 0.01                          # the shank starts just inside the head
        # as deep as it goes, less 0.05: in from outside, along the slot, then out until the lip nearly stops it
        first, _ = caught(r, 0.0)
        deepest = shape(r)["deep"] - r["head_h"] - 0.05
        path = [("inspect.interference", {})]
        far, steps = deepest + 5, 6
        for move, n in (([0, 0, -far / steps], steps), ([0, r["travel"] / 10, 0], 10), ([0, 0, (deepest - r["lip"] - first - 0.05) / 2], 2)):
            for _ in range(n):
                path += [("solid.move", {"bodies": ["Screw"], "translate": move}), ("inspect.interference", {})]
        yield f"{r['name']}: goes in, slides up and seats without touching", cut + screw(r, -r["travel"], -5) + path, {"Block": v, "Screw": head}
        start, stuck = caught(r, 0.5)
        yield (f"{r['name']}: seated, the lip stops it 0.5 past contact", cut + screw(r, 0, r["lip"] + start)
               + [("solid.combine", {"target": "Screw", "tools": ["Block"], "operation": "intersect"})], {"Screw": stuck})

    a, b = rows
    x, y, z = 80.0, 30.0, 12.0
    yield ("two keyholes in the back of an upright panel", [
        ("solid.box", {"length": x, "width": z, "height": y, "corner": [0, 0, 0], "body_name": "Panel"}),
        *[("component.insert_design", {"path": "part.sc", "configuration": a["name"], "name": f"Keyhole {i}", "translate": [at, 0, 22], "axis": [1, 0, 0], "angle": "90 deg"}) for i, at in enumerate((15, 65))],
        ("solid.combine", {"target": "Panel", "tools": ["Cut", "Cut (2)"], "operation": "cut"})], {"Panel": (x * y * z - 2 * volume(a, 0), (x, z, y))})


def printable(hw, fits):
    """Test print: the pan example with its back on the bed, the countersunk one with its back upright and the seat at the top."""
    c, want, cuts, x0 = [], {}, [], 0.0
    for i, r in enumerate(presets(hw, fits)):
        s, name = shape(r), ("Back on the bed", "Back upright")[i]
        x, tall, z = s["wide"] + 2 * SIDE, r["travel"] + s["wide"] + 2 * SIDE, s["deep"] + BEHIND
        low = r["travel"] + s["wide"] / 2 + SIDE                            # block's lower end to the seat
        c.append(("solid.box", {"length": x, "width": z if i else tall, "height": tall if i else z, "corner": [x0, 0, 0], "body_name": name}))
        at = {"matrix": [-1, 0, 0, x0 + x / 2, 0, 0, 1, z, 0, 1, 0, low]} if i else {"translate": [x0 + x / 2, tall - low, 0], "axis": [1, 0, 0], "angle": "180 deg"}
        c.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], **at}))
        cuts.append(("solid.combine", {"target": name, "tools": ["Cut" + (" (2)" if i else "")], "operation": "cut"}))
        want[name], x0 = x * tall * z - volume(r, 0), x0 + x + 6
    return c + cuts, want


SECTION = "x=0"


def assembled(hw, fits):
    """The first example hanging on its screw, cut through the middle: the wall is on the left."""
    p, thick, out = next(iter(presets(hw, fits))), 12.0, 10.0
    y, high = -p["travel"] - shape(p)["wide"], p["travel"] + 2 * shape(p)["wide"]
    return (block(p)[0] + screw(p, 0, p["lip"])
            + [("solid.box", {"length": 40, "width": 40, "height": 60, "corner": [-20, -20, out], "operation": "cut", "targets": ["Screw"]}),
               ("solid.box", {"length": 40, "width": high, "height": thick, "corner": [-20, y, 0], "operation": "new", "body_name": "Wall"}),
               ("solid.cylinder", {"diameter": p["shank_d"], "height": out, "base": [0, 0, 0], "operation": "cut", "targets": ["Wall"]}),
               ("inspect.interference", {}),
               ("solid.move", {"bodies": ["Block", "Screw", "Wall"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "90 deg"})])


def loads(hw, fits):
    """For tools/strength.py."""
    p = next(iter(presets(hw, fits)))
    s = shape(p)
    r, deep = s["slot"] / 2, -s["deep"] - BEHIND
    case = {"commands": block(p)[0], "held": lambda x, y, z, a, b, c: z < deep + 0.01, "cut": ("x", 0.0, "below"), "look": (1, 0.35, 0.8), "top": (0, 1, 0),
            "up": {"back on the bed": (0, 0, 1), "upright": (0, 1, 0)}}
    return [{**case, "name": "Hanging on one screw", "note": "The part's weight pulls it down, so the screw pushes up on the end of the slot.", "force": (0, 1, 0), "pull": False,
             "push": lambda x, y, z, a, b, c: (z > -p["lip"]) & (abs((x * x + y * y) ** 0.5 - r) < 0.1) & (y > 0.6 * r)},
            {**case, "name": "Pulled off the wall", "note": "The screw's head pulls on the lip from behind.", "force": (0, 0, 1),
             "push": lambda x, y, z, a, b, c: (abs(z + p["lip"]) < 0.01) & (c < -0.9) & ((x * x + y * y) ** 0.5 < p["head_d"] / 2)}]
