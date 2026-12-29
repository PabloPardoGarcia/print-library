"""Grille and four screw holes for a square axial fan, for an upright wall or a floor. One Cut body, no Add.

The origin is in the middle of the fan, on the outside face. +Z points out; +Y is up when the grille is in a wall.
The slots are vent's (same widths, points and rows), but vent fills a rectangle. Here every slot has its own length, to follow the round opening.
"""
import importlib.util
from math import acos, ceil, floor, pi, sqrt
from pathlib import Path

USES = ["vent", "screw-hole"]                    # for their slot sizes and chamfer


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


VENT = other("vent")
# Sunon catalogue 240-E, "External dimensions", printed page numbers. inlet = diameter of the fan's opening, cut off by the frame where it is wider.
FANS = {40: {"spacing": 32.0, "inlet_d": 40.4, "page": 29}, 60: {"spacing": 50.0, "inlet_d": 63.5, "page": 44}, 80: {"spacing": 71.5, "inlet_d": 77.2, "page": 56},
        92: {"spacing": 82.5, "inlet_d": 91.3, "page": 67}, 120: {"spacing": 105.0, "inlet_d": 123.6, "page": 75}}
EDGE = 1.0                                       # the grille's circle stays this far inside the frame
SCREW = "M3"
SIDE = 16                                        # slots drawn on each side of the middle one: enough at both ends of the ranges
RANGES = {"frame": (30.0, 140.0), "spacing": (24.0, 125.0), "open_d": (28.0, 120.0), "inlet_d": (28.0, 140.0), "screw_d": (2.6, 5.7), "slot_w": (2.5, 6.0), "bar_w": (1.2, 4.0),
          "slot_l": (30.0, 60.0), "thickness": (1.0, 20.0), "above": (0.2, 5.0), "lead": (0.0, 1.0)}
assert (RANGES["open_d"][1] / 2 - RANGES["slot_w"][0] / 2) / (RANGES["slot_w"][0] + RANGES["bar_w"][0]) < SIDE + 1
WARNINGS = {**{f"Screw lead {i}": "adds nothing when lead is 0, by design" for i in range(1, 5)}, **{f"Slots {k}": "repeats the outermost slots when fewer fit, by design" for k in range(1, SIDE + 1)},
            "Cross pieces": "lie outside the grille when there is one row, by design", "Cross piece": "lies outside the grille when there is one row, by design"}
MIN_WALL = 1.6                                   # the bars of the test print


def defaults(fits, size=40):
    f, v = FANS[size], VENT.DEFAULTS
    return {"frame": float(size), "spacing": f["spacing"], "open_d": size - 2 * EDGE, "inlet_d": f["inlet_d"], "screw_d": fits["screw_clearance_d"][SCREW]["value"],
            **{k: v[k] for k in ("slot_w", "bar_w", "slot_l", "thickness", "above")}, "lead": other("screw-hole").SMALL_LEAD}


def rows_of(p):
    return min(3, ceil(p["open_d"] / p["slot_l"] - 1e-9))


# ---- Sizes from plane geometry, slot by slot, independent of the CAD

def openings(p, pointed):
    """Every hole of the grille as (middle x, lowest y, y of its tip). Its top falls away at 45 degrees from the tip, or is flat."""
    w, b, r, tip = p["slot_w"], p["bar_w"], p["open_d"] / 2, p["slot_w"] / 2 * pointed
    rows, third = rows_of(p), p["open_d"] / 6
    cross = {1: [], 2: [0.0], 3: [-third, third]}[rows]
    out, k = [], 0
    while k * (w + b) + w / 2 <= sqrt(r * r - (w + b) ** 2) + 1e-9:
        x, far = k * (w + b), k * (w + b) + w / 2
        side = sqrt(r * r - far * far)
        top, low = min(sqrt(r * r - x * x), side + tip) if pointed else side, -side
        ends = [low] + [e for c in cross for e in (c - b / 2, c + b / 2)] + [top]
        holes = list(zip(ends[::2], ends[1::2]))
        if rows == 3:                            # no slivers beyond a cross piece
            holes = [h for i, h in enumerate(holes) if i == 1 or h[1] - h[0] >= 2 * w]
            if top - (third + b / 2) < 2 * w:
                holes = [(a, min(e, top)) for a, e in holes]
            if low + third + b / 2 > -2 * w:
                holes = [(max(a, low), e) for a, e in holes]
        out += [(s * x, a, e) for s in ((1, -1) if k else (1,)) for a, e in holes]
        k += 1
    return out


def open_area(p, pointed):
    return sum(p["slot_w"] * (top - low - pointed * p["slot_w"] / 4) for _, low, top in openings(p, pointed))


def fan_area(p):
    """The fan's own opening: a circle, cut off by the sides of the frame."""
    r, a = p["inlet_d"] / 2, p["frame"] / 2
    return pi * r * r - (4 * (r * r * acos(a / r) - a * sqrt(r * r - a * a)) if r > a else 0.0)


def hole_area(p, pointed):
    r = p["screw_d"] / 2
    return pi * r * r + pointed * (r * r - pi * r * r / 4)


def leads(p, pointed, n=200, m=400):
    """What the chamfers add at the surface around all four screw holes, in thin layers. The tip of a pointed hole reaches past them."""
    r, v = p["screw_d"] / 2, 0.0
    for i in range(n):
        R = r + (i + 0.5) * p["lead"] / n
        low, tip = R / sqrt(2), r * sqrt(2)      # strips across the tip, from below where it leaves the circle
        past = sum(max(0.0, tip - y - sqrt(max(0.0, R * R - y * y))) for y in (low + (k + 0.5) * (tip - low) / m for k in range(m))) * (tip - low) / m if pointed and tip > low else 0.0
        v += pi * R * R + 2 * past - hole_area(p, pointed)
    return 4 * v * p["lead"] / n


def slab(p):
    return max(p["frame"], p["open_d"] + 2, p["spacing"] + p["screw_d"] + 2)


def removed(p, pointed):
    """From the wall, per mm of its thickness."""
    return open_area(p, pointed) + 4 * hole_area(p, pointed)


def expected(p, pointed):
    s = slab(p)
    return removed(p, pointed) * p["thickness"] + leads(p, pointed) + s * s * p["above"], (s, s, p["thickness"] + p["above"])


# ---- The CAD

def commands(hw, fits, over=None, pointed=1):
    d = {**defaults(fits), **(over or {})}
    notes = {"frame": "Side of the fan's square frame. Set by the preset", "spacing": "Between the fan's screw holes, middle to middle. Set by the preset",
             "open_d": "Circle the grille fills. Set by the preset", "inlet_d": "Opening of the fan itself, only to work out open_share. Set by the preset",
             "screw_d": f"Screw holes. Default {SCREW}, from fits.yaml", "slot_w": "Width of a slot", "bar_w": "Plastic between slots, both ways",
             "slot_l": "Longest slot wanted. A wider grille gets 2 or 3 rows", "thickness": "How far everything goes in from the surface", "above": "Space cleared outside the surface. It joins the holes into one body",
             "lead": "45 degree chamfer where the screws go in. Their heads rest around it, so keep it small. 0 = none"}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{}. Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c.append(("parameters.add", {"name": "pointed", "expression": str(pointed), "unit": "", "comment": "1 = holes end in a 45 degree point at +Y, for a wall. 0 = square slots and round holes, for a floor. Set by the preset"}))
    work = [("pitch", "slot_w + bar_w", None, "from slot to slot"), ("r", "open_d/2", None, "radius of the grille"), ("tip", "pointed*slot_w/2", None, "height of a point"),
            ("side_slots", "max(0; floor((sqrt(r*r - pitch*pitch) - slot_w/2)/pitch + 0.000001))", "", "slots on each side of the middle one"),
            ("rows", "min(3; ceil(open_d/slot_l - 0.000001))", "", "rows of slots"),
            ("cross_y", "if(gt(rows; 2.5); open_d/6; 0 mm)", None, "height of the cross pieces, above and below the middle"),
            ("past", "cross_y + bar_w/2 + 2*slot_w", None, "with three rows, a slot that ends below this stops at the cross piece"),
            ("slab", "max(frame; open_d + 2 mm; spacing + screw_d + 2 mm)", None, "side of the space cleared outside")]
    for k in range(SIDE + 1):
        x = f"min({k}; side_slots)*pitch"
        side = f"sqrt(r*r - (x{k} + slot_w/2)*(x{k} + slot_w/2))"
        work += [(f"x{k}", x, None, f"middle of slot {k}"), (f"side{k}", side, None, f"half the height of slot {k}, at its outer edge"),
                 (f"full{k}", f"if(gt(pointed; 0.5); min(sqrt(r*r - x{k}*x{k}); side{k} + tip); side{k})", None, f"top of slot {k} at the circle"),
                 (f"top{k}", f"if(gt(rows; 2.5); if(lt(full{k}; past); min(full{k}; cross_y - bar_w/2); full{k}); full{k})", None, f"top of slot {k}"),
                 (f"low{k}", f"if(gt(rows; 2.5); if(lt(side{k}; past); min(side{k}; cross_y - bar_w/2); side{k}); side{k})", None, f"bottom of slot {k}, below the middle")]
    # Areas of the holes. Cross pieces take bar_w out of each slot that passes them, and the point below each adds tip*slot_w/2 of plastic.
    crossing = lambda k: f"(if(gt(rows; 2.5); if(gt(top{k}; cross_y); 1; 0) + if(gt(low{k}; cross_y); 1; 0); rows - 1))"
    each = lambda k: f"slot_w*(top{k} + low{k} - tip/2 - {crossing(k)}*(bar_w + tip/2))"
    work += [(f"area{k}", f"{each(k)}*{'1' if not k else f'if(gt(side_slots; {k - 0.5}); 2; 0)'}", "mm²", f"open area of slot {k}, both sides") for k in range(SIDE + 1)]
    work += [("open_area", " + ".join(f"area{k}" for k in range(SIDE + 1)), "mm²", "open area of the grille"),
             ("flat", "min(1; frame/inlet_d)", "", "where the frame cuts off the fan's opening"),
             ("fan_area", "inlet_d*inlet_d*(pi/4 - acos(flat)/(1 rad) + flat*sqrt(1 - flat*flat))", "mm²", "the fan's own opening"),
             ("open_share", "100*open_area/fan_area", "", "open area in % of the fan's opening")]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **({"unit": u} if u is not None else {})}) for n, e, u, note in work]

    c += [("solid.box", {"length": "slab", "width": "slab", "height": "above", "corner": ["-slab/2", "-slab/2", 0], "operation": "new", "name": "Outside", "body_name": "Cut"})]
    for k in range(SIDE + 1):
        c.append(("sketch.create", {"plane": "XY", "name": f"Outline {k}"}))
        for s in ("", "-") if k else ("",):
            x = f"{s}x{k}"
            c.append(("sketch.line", {"points": [[f"{x} - slot_w/2", f"-low{k}"], [f"{x} + slot_w/2", f"-low{k}"], [f"{x} + slot_w/2", f"top{k} - tip"], [x, f"top{k}"], [f"{x} - slot_w/2", f"top{k} - tip"]], "closed": True}))
        c += [("sketch.finish", {}), ("solid.extrude", {"sketch": f"Outline {k}", "distance": "-thickness", "operation": "join", "targets": ["Cut"], "name": f"Slots {k}" if k else "Middle slot"})]
    x, y = "-side_slots*pitch", "if(lt(rows; 1.5); r + 10 mm; -cross_y)"
    c += [("sketch.create", {"plane": "XY", "name": "Cross outline"}),
          ("sketch.line", {"points": [[f"{x} - slot_w/2", f"{y} + bar_w/2"], [f"{x} - slot_w/2", f"{y} - bar_w/2 - tip"], [x, f"{y} - bar_w/2"], [f"{x} + slot_w/2", f"{y} - bar_w/2 - tip"], [f"{x} + slot_w/2", f"{y} + bar_w/2"]], "closed": True}),
          ("sketch.finish", {}),
          ("solid.extrude", {"sketch": "Cross outline", "distance": "-thickness", "operation": "cut", "targets": ["Cut"], "name": "Cross piece"}),
          ("solid.pattern.rectangular", {"features": ["Cross piece"], "dir1": [1, 0, 0], "count1": "2*side_slots + 1", "spacing1": "pitch", "dir2": [0, 1, 0], "count2": "max(1; rows - 1)", "spacing2": "max(2*cross_y; 1 mm)", "name": "Cross pieces"})]
    half = "screw_d/2*(0.5 + pointed*0.207106781)"
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)), 1):
        x, y = f"{a}*spacing/2", f"{b}*spacing/2"
        c += [("solid.cylinder", {"diameter": "screw_d", "height": "thickness + above/2", "base": [x, y, "-thickness"], "operation": "join", "targets": ["Cut"], "name": f"Screw hole {i}"}),
              ("solid.cone", {"diameter": "screw_d", "top_diameter": "screw_d + 2*max(lead; 0.05 mm)", "height": "max(lead; 0.1 mm)", "base": [x, y, "-lead"], "operation": "join", "targets": ["Cut"], "name": f"Screw lead {i}"}),
              ("sketch.create", {"plane": "XY", "name": f"Roof {i}"}),
              ("sketch.line", {"points": [[x, y], [f"{x} + {half}", f"{y} + {half}"], [x, f"{y} + {half}*(1.8 + pointed*0.2)"], [f"{x} - {half}", f"{y} + {half}"]], "closed": True}),
              ("sketch.finish", {}), ("solid.extrude", {"sketch": f"Roof {i}", "distance": "-thickness", "operation": "join", "targets": ["Cut"], "name": f"Screw hole roof {i}"})]
    cols = ["frame", "spacing", "open_d", "inlet_d"]
    c += [("config.column", {"param": k}) for k in [*cols, "pointed"]]
    for kind, v in reversed(VENT.PRESETS.items()) if not pointed else VENT.PRESETS.items():
        for size in FANS:
            f = defaults(fits, size)
            c.append(("config.row", {"name": f"{size} {kind}", "values": {**{f"param:{k}": f"{f[k]} mm" for k in cols}, "param:pointed": str(v)}}))
    return c


def insert(preset, over=None, **where):
    return ("component.insert_design", {"path": "part.sc", "configuration": preset, "name": f"Fan {preset}", "parameters": {k: f"{v} mm" for k, v in (over or {}).items()}, **where})


def pins(p, z=-40.0, high=60.0, play=0.01):
    """Straight pins where the drawing has the fan's holes."""
    s, d = p["spacing"] / 2, p["screw_d"] - play
    return [("solid.cylinder", {"diameter": d, "height": high, "base": [a * s, b * s, z], "operation": "new", "body_name": f"Pin {i}"}) for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)), 1)]


def checks(hw, fits):
    head = next(s for s in hw["screws"]["sizes"] if s["thread"] == SCREW)
    for size in FANS:
        p = defaults(fits, size)
        room = p["spacing"] * sqrt(2) - p["open_d"]
        if room < head["head_d"] + 1:
            raise SystemExit(f"  FAIL  {size}: only {room:.2f} across for a screw head beside the grille")
        for kind, v in VENT.PRESETS.items():
            yield (f"{size} {kind}: {len(openings(p, v))} openings, {open_area(p, v):.0f} mm2, {100 * open_area(p, v) / fan_area(p):.0f} % of the fan's opening", [insert(f"{size} {kind}")], {"Cut": expected(p, v)})
    d, big = defaults(fits), defaults(fits, 120)
    low, high = ({k: x[i] for k, x in RANGES.items()} for i in (0, 1))
    cases = [("low end of every range", low), ("high end of every range", high), ("widest grille, thinnest slots, longest rows", {**high, "slot_w": 2.5, "bar_w": 1.2, "slot_l": 60.0}),
             ("small grille, widest slots", {**low, "slot_w": 6.0, "bar_w": 4.0}), ("two rows", {**d, "slot_l": 30.0}), ("120 with an M4 hole", {**big, "screw_d": fits["screw_clearance_d"]["M4"]["value"]})]
    for what, p in cases:
        for kind, v in VENT.PRESETS.items():
            yield f"{kind}, {what}", [insert(f"40 {kind}", p)], {"Cut": expected(p, v)}
    # open_area and open_share are read back by building bars as long as their values.
    for what, p in [(f"{s}", defaults(fits, s)) for s in FANS] + cases:
        for kind, v in VENT.PRESETS.items():
            c = commands(hw, fits, p, v) + [("solid.box", {"length": "open_area/(1 mm)", "width": 1, "height": 1, "corner": [0, 0, 50], "body_name": "Area"}),
                                          ("solid.box", {"length": "open_share*1 mm", "width": 1, "height": 1, "corner": [0, 5, 50], "body_name": "Share"})]
            yield f"{kind}, {what}: open_area and open_share", c, {"Cut": expected(p, v), "Area": open_area(p, v), "Share": 100 * open_area(p, v) / fan_area(p)}
    for size in FANS:
        p = defaults(fits, size)
        s = size + 10.0
        plate = [("solid.box", {"length": s, "width": s, "height": 3, "corner": [-s / 2, -s / 2, -3], "body_name": "Wall"}), insert(f"{size} wall"), ("solid.combine", {"target": "Wall", "tools": ["Cut"], "operation": "cut"})]
        yield (f"{size}: pins at the drawing's hole positions pass through the wall", plate + pins(p) + [("inspect.interference", {})],
               {"Wall": s * s * 3 - 3 * removed(p, 1) - leads(p, 1), **{f"Pin {i}": pi * (p["screw_d"] - 0.01) ** 2 / 4 * 60 for i in range(1, 5)}})


def corner_box(fits, t, size):
    """A corner of a box: a grille in the floor and one in the back wall, each cut from its outside."""
    p = {"thickness": t}
    return [("solid.box", {"length": size, "width": size, "height": t, "corner": [0, 0, 0], "body_name": "Fan mount test"}),
            ("solid.box", {"length": size, "width": t, "height": size, "corner": [0, size - t, 0], "operation": "join", "targets": ["Fan mount test"], "name": "Wall"}),
            insert("40 floor", p, translate=[size / 2, (size - t) / 2, 0], axis=[1, 0, 0], angle="180 deg"),
            insert("40 wall", p, matrix=[-1, 0, 0, size / 2, 0, 0, 1, size, 0, 1, 0, (size + t) / 2]),
            ("solid.combine", {"target": "Fan mount test", "tools": ["Cut", "Cut (2)"], "operation": "cut"})]


def printable(hw, fits):
    t, size, p = 2.4, 48.0, defaults(fits)
    return corner_box(fits, t, size), {"Fan mount test": (size * size * t + size * (size - t) * t - t * (removed(p, 0) + removed(p, 1)) - leads(p, 0) - leads(p, 1), (size, size, size))}


def assembled(hw, fits):
    """A 40 x 10 fan behind a wall, pulled back a little, with M3x16 screws, washers and nuts. The fan is a simple stand-in with the drawing's outside sizes."""
    t, size, p, gap = 2.4, 48.0, defaults(fits), 14.0
    s = p["spacing"] / 2
    head = next(x for x in hw["screws"]["sizes"] if x["thread"] == SCREW)
    nut, ring = (next(x for x in hw[k]["sizes"] if x["thread"] == SCREW) for k in ("nuts", "washers"))
    along = lambda name, d, y, long, x=0.0, z=0.0, op="new", target=None: ("solid.cylinder", {"diameter": d, "height": long, "base": [x, y, z], "axis": [0, 1, 0], "operation": op, **({"body_name": name} if op == "new" else {"targets": [target]})})
    y = t + gap                                  # the wall's outside is at Y = 0 and faces -Y
    c = [("solid.box", {"length": size, "width": t, "height": size, "corner": [-size / 2, 0, -size / 2], "body_name": "Wall"}),
         insert("40 wall", {"thickness": t}, matrix=[1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0]), ("solid.combine", {"target": "Wall", "tools": ["Cut"], "operation": "cut"}),
         ("solid.box", {"length": 40, "width": 10, "height": 40, "corner": [-20, y, -20], "body_name": "Fan"}), along("", 37.0, y - 1, 12, op="cut", target="Fan"),
         along("Hub", 22.0, y, 10)]
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)), 1):
        c += [along("", 4.3, y - 1, 12, a * s, b * s, "cut", "Fan"),
              along(f"Screw {i}", head["head_d"], -head["head_h"] - gap, head["head_h"], a * s, b * s), along("", 3.0, -gap - 0.1, 16.1, a * s, b * s, "join", f"Screw {i}"),
              along(f"Nut {i}", nut["flats"], y + 10 + 6, nut["h"], a * s, b * s), along("", 3.0, y + 15, 5, a * s, b * s, "cut", f"Nut {i}"),
              along(f"Washer {i}", ring["od"], y + 10 + 3, ring["h"], a * s, b * s), along("", 3.2, y + 12, 3, a * s, b * s, "cut", f"Washer {i}")]
    return c
