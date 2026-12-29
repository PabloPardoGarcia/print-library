"""Dovetail slide between two separately printed parts: AddA is a rail on part A, CutB its groove in part B.

The parts' faces meet at z = 0, with A below and B above. A slides into B along +Y. The groove is open at y = 0 and closed at
y = length, where the rail's end stops. The shape and lead-in are joint-gauge's, so its print settles the gap here.
"""
import importlib.util
from math import acos, cos, pi, radians, sqrt, tan
from pathlib import Path

USES = ["joint-gauge", "nut-trap", "screw-hole"]  # the last two only for the check of the locking screw


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


GAUGE = other("joint-gauge")
ANGLE, CORNER = GAUGE.DOVETAIL["angle"], GAUGE.DOVETAIL["corner"]
LEAD, EXTRA = GAUGE.LEAD, GAUGE.LEAD_EXTRA       # over LEAD the entry gets this much freer, on each side and on both pieces
SLANT, SQUARE = tan(radians(ANGLE)), 1 / cos(radians(ANGLE))    # SQUARE: how far a slanted side moves in X per mm square to it
RANGES = {"width": (7.0, 60.0), "height": (2.0, 5.0), "length": (10.0, 200.0), "gap": (0.1, 0.5)}
SIDE, ROOF, STOP, BASE = 5.0, 2.0, 3.0, 3.0      # test blocks: plastic beside, above and behind the groove, and under the rail
# No MIN_WALL: the edges of a dovetail are sharp. Calculated: thinnest above the groove at its entry, 2 - 0.25 - 0.3 = 1.45


def presets(fits):
    return {n: {"width": GAUGE.DOVETAIL["width"], "height": GAUGE.DOVETAIL["height"], "length": 30.0, "gap": fits["joint_gap"][f"dovetail_{n}"]["value"]}
            for n in ("sliding", "snug")}


def half(p, z, out=0.0):
    """Half the joint's width at height z, with its faces moved out by `out`."""
    return p["width"] / 2 - (p["height"] - z) * SLANT + out * SQUARE


def rail_area(p, out=0.0):
    h = p["height"] + out                        # trapezium less its two cut corners, each a triangle CORNER wide and high
    return h * (half(p, 0, out) + half(p, h, out)) - CORNER ** 2


def groove_area(p, out):
    h = p["height"] + out
    return h * (half(p, 0, out) + half(p, h, out))


def taper(area, a, b, long=LEAD):
    """Volume while `out` goes evenly from a to b. The area is quadratic in it, so Simpson's rule is exact."""
    return long / 6 * (area(a) + 4 * area((a + b) / 2) + area(b))


def volumes(p):
    g = p["gap"] / 2
    return {"AddA": rail_area(p) * (p["length"] - LEAD) + taper(lambda o: rail_area(p, o), 0, -EXTRA),
            "CutB": groove_area(p, g) * (p["length"] - LEAD) + taper(lambda o: groove_area(p, o), g + EXTRA, g)}


def sized(p):
    g, v = p["gap"] / 2, volumes(p)
    return {"AddA": (v["AddA"], (2 * half(p, p["height"] - CORNER), p["length"], p["height"])),
            "CutB": (v["CutB"], (2 * half(p, p["height"] + g + EXTRA, g + EXTRA), p["length"], p["height"] + g + EXTRA))}


def outline(kind, out):
    """Outline (x, z) as expressions, right side then left. `out` is an expression: how far the faces are moved out."""
    top = f"(height + {out})"
    at = lambda below: f"width/2 + ({out})*{SQUARE + SLANT:.12f} - {below:g} mm*{SLANT:.12f}"     # at `below` under the wide face
    foot = f"width/2 - height*{SLANT:.12f} + ({out})*{SQUARE:.12f}"
    right = [(foot, "0 mm*height/height")]
    right += [(at(CORNER), f"{top} - {CORNER} mm"), (f"{at(0)} - {CORNER} mm", top)] if kind == "rail" else [(at(0), top)]
    return right + [(f"-({x})", z) for x, z in reversed(right)]


def section(name, y, points):
    """On the XZ plane sketch y is world -Z."""
    return [("sketch.create", {"plane": "XZ", "offset": y, "name": name}),
            ("sketch.line", {"points": [[x, f"-({z})"] for x, z in points], "closed": True}),
            ("sketch.finish", {})]


def commands(hw, fits):
    d = presets(fits)["sliding"]
    notes = {"width": "Widest part of the rail, at its top.", "height": "Rail height above the faces that meet. The grooved part must be at least 2 mm thicker.",
             "length": "Rail length, and how deep the groove goes before it stops.", "gap": "Total play, half on each side, square to the faces. Set by the preset, from fits.yaml."}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    lead, extra = f"{LEAD} mm", f"{EXTRA} mm"
    c += section("Rail", "0 mm", outline("rail", "0 mm")) + [("solid.extrude", {"sketch": "Rail", "distance": f"length - {lead}", "operation": "new", "name": "Rail body", "body_name": "AddA"})]
    c += section("Rail shoulder", f"length - {lead}", outline("rail", "0 mm")) + section("Rail tip", "length", outline("rail", f"-{extra}"))
    c += [("solid.loft", {"sections": [{"sketch": "Rail shoulder"}, {"sketch": "Rail tip"}], "operation": "join", "targets": ["AddA"], "name": "Rail lead-in"})]
    c += section("Groove", lead, outline("groove", "gap/2")) + [("solid.extrude", {"sketch": "Groove", "distance": f"length - {lead}", "operation": "new", "name": "Groove body", "body_name": "CutB"})]
    c += section("Entry", "0 mm", outline("groove", f"gap/2 + {extra}")) + section("Entry end", lead, outline("groove", "gap/2"))
    c += [("solid.loft", {"sections": [{"sketch": "Entry"}, {"sketch": "Entry end"}], "operation": "join", "targets": ["CutB"], "name": "Groove lead-in"})]
    c.append(("config.column", {"param": "gap"}))
    return c + [("config.row", {"name": n, "values": {"param:gap": f"{p['gap']} mm"}}) for n, p in presets(fits).items()]


def insert(p, **where):
    return ("component.insert_design", {"path": "part.sc", "name": "Slide", "parameters": {k: f"{v} mm" for k, v in p.items()}, **where})


def blocks(p, roof=ROOF, base=BASE):
    """Part A with the rail and part B with the groove, slid fully together. And {body: (volume, size)}."""
    wide, long, thick = p["width"] + 2 * SIDE, p["length"] + STOP, p["height"] + roof
    c = [("solid.box", {"length": wide, "width": p["length"], "height": base, "corner": [-wide / 2, 0, -base], "body_name": "A"}),
         ("solid.box", {"length": wide, "width": long, "height": thick, "corner": [-wide / 2, 0, 0], "body_name": "B"}),
         insert(p),
         ("solid.combine", {"target": "A", "tools": ["AddA"], "operation": "join"}),
         ("solid.combine", {"target": "B", "tools": ["CutB"], "operation": "cut"})]
    v = volumes(p)
    return c, {"A": (wide * p["length"] * base + v["AddA"], (wide, p["length"], base + p["height"])), "B": (wide * long * thick - v["CutB"], (wide, long, thick))}


def move(body, *by):
    return ("solid.move", {"bodies": [body], "translate": [round(x, 9) for x in by]})


def travel(p):
    """Pull A out of B until it is clear, checking at every stop. Ends where it started."""
    n = max(12, round(p["length"] / 5))
    stops = sorted({*(p["length"] * k / n for k in range(n + 1)), LEAD / 2, LEAD, p["length"] - LEAD, p["length"] - LEAD / 2, p["length"] + 1})
    c, here = [("inspect.interference", {})], 0.0
    for y in stops[1:]:
        c += [move("A", 0, here - y, 0), ("inspect.interference", {})]
        here = y
    return c + [move("A", 0, here, 0)]


def probe(p, out):
    """The full-length rail section with its faces moved out by `out`, without cut corners: it feels every face of the groove at once."""
    h = p["height"] + out
    right = [(half(p, 0, out), 0.0), (half(p, h, out), h)]
    points = right + [(-x, z) for x, z in reversed(right)]
    return GAUGE.bar("Probe", points, 0, p["length"], "new", "Probe")


def pushed(p, d):
    """Overlap when A is pushed d past the stop: the first d of the rail's tapered tip, seen from its end."""
    return taper(lambda o: rail_area(p, o), -EXTRA, -EXTRA + EXTRA * d / LEAD, d)


def lifted(p, d, n=400, m=2000):
    """Overlap when B is lifted d off A, both sides together. In thin slices along the slide and, in each, in thin strips over the height."""
    def slice_area(rail_out, groove_out):
        top, total = p["height"] + rail_out, 0.0
        dz = (top - d) / m
        for i in range(m):
            z = (i + 0.5) * dz                   # height in the groove; the rail is d lower
            r = min(half(p, z + d, rail_out), half(p, top, rail_out) - CORNER + (top - z - d) * (1 - SLANT))
            total += 2 * max(0.0, r - half(p, z, groove_out)) * dz
        return total
    g = p["gap"] / 2
    ends = sum(slice_area(0, g + EXTRA * (1 - t)) + slice_area(-EXTRA * t, g) for t in ((k + 0.5) / n for k in range(n))) * LEAD / n
    return slice_area(0, g) * (p["length"] - 2 * LEAD) + ends


def overlap():
    return ("solid.combine", {"target": "A", "tools": ["B"], "operation": "intersect", "name": "What overlaps"})


def same_as_gauge(p):
    """The joint's outline must be the one joint-gauge prints, point for point (that one is measured down from the wide face)."""
    for out, corner in ((0.0, CORNER), (p["gap"] / 2, 0.0)):
        top = p["height"] + out
        mine = [(half(p, top, out) - corner, -out), (half(p, top - corner, out), corner - out)][:2 if corner else 1] + [(half(p, 0, out), p["height"])]
        gauge = GAUGE.dovetail(out, GAUGE.DOVETAIL["height"], corner)[:len(mine)]
        if any(abs(a - b) > 1e-9 for m, g in zip(mine, gauge) for a, b in zip(m, g)):
            raise SystemExit(f"  FAIL  outline differs from joint-gauge: {mine} and {gauge}")


def locked(p, back):
    """The locking screw from the card: M2x10 with a nut, half way along. A is then pulled back by `back`."""
    base, y, thick = 5.0, p["length"] / 2, p["height"] + ROOF
    c, _ = blocks(p, base=base)
    return c + [
        ("component.insert_design", {"path": "../screw-hole/part.sc", "configuration": "M2 surface", "name": "Screw hole", "translate": [0, y, thick], "parameters": {"thickness": f"{thick + base} mm"}}),
        ("component.insert_design", {"path": "../nut-trap/part.sc", "configuration": "M2", "name": "Nut", "translate": [0, y, -base], "axis": [1, 0, 0], "angle": "180 deg", "parameters": {"thickness": f"{base} mm"}}),
        ("solid.combine", {"target": "B", "tools": ["Cut"], "operation": "cut", "keep_tools": True}),
        ("solid.combine", {"target": "A", "tools": ["Cut", "Cut (2)"], "operation": "cut"}),
        ("solid.cylinder", {"diameter": 2, "height": 10, "base": [0, y, thick - 10], "operation": "new", "body_name": "Screw"}),
        ("inspect.interference", {}), move("A", 0, -back, 0)]


def checks(hw, fits):
    d = presets(fits)
    same_as_gauge(d["sliding"])
    for n, p in d.items():
        yield f"{n}: calculated size", [("component.insert_design", {"path": "part.sc", "configuration": n})], sized(p)
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    for n, p in (("low end of every range", low), ("high end of every range", high)):
        yield n, [insert(p)], sized(p)
    for n, p in (*d.items(), ("smallest", low), ("largest", high)):
        c, want = blocks(p)
        yield f"{n}: slides in over its whole length", c + travel(p), want
        g, short = p["gap"] / 2, 0.005
        yield f"{n}: the groove is nowhere tighter than {p['gap']:g} in total", c + probe(p, g - short) + [("inspect.interference", {"bodies": ["B"], "against": ["Probe"]})], None
        yield f"{n}: meets the stop just past the end", c + [move("A", 0, 0.05, 0), overlap()], {"A": pushed(p, 0.05)}
        yield f"{n}: lifts by no more than the gap", c + [move("B", 0, 0, p["gap"] - short), ("inspect.interference", {}), move("B", 0, 0, short + 0.2), overlap()], {n: lifted(p, p["gap"] + 0.2) / 2 for n in ("A", "A (1)")}
    p = d["sliding"]
    r, hole, back = 1.0, fits["screw_clearance_d"]["M2"]["value"] / 2, 0.5
    lens = (r * r * acos((back ** 2 + r * r - hole * hole) / (2 * back * r)) + hole ** 2 * acos((back ** 2 + hole * hole - r * r) / (2 * back * hole))
            - 0.5 * sqrt((-back + r + hole) * (back + r - hole) * (back - r + hole) * (back + r + hole)))
    # Only the part of the screw inside the rail: below it are the nut's pocket and bridging steps.
    keep = [("solid.box", {"length": 9, "width": 20, "height": 20, "corner": [-4.5, p["length"] / 2 - 10, -20], "operation": "cut", "targets": ["Screw"]}),
            ("solid.combine", {"target": "A", "tools": ["Screw"], "operation": "intersect"}), ("solid.remove", {"bodies": ["B"]})]
    yield "an M2x10 screw goes through both halves and stops them pulling apart", locked(p, back) + keep, {"A": (pi * r * r - lens) * p["height"]}
    # In use: two grooves in one block, one of them turned on its side.
    v = volumes(p)["CutB"]
    slide = lambda name, **where: ("component.insert_design", {"path": "part.sc", "configuration": "sliding", "name": name, **where})
    host = [("solid.box", {"length": 40, "width": 50, "height": 20, "corner": [0, 0, 0], "body_name": "Host"}),
            slide("Below", translate=[20, 0, 0]), slide("Side", translate=[0, 0, 12], axis=[0, 1, 0], angle="90 deg"),
            ("solid.remove", {"bodies": ["AddA", "AddA (2)"]}), ("solid.combine", {"target": "Host", "tools": ["CutB", "CutB (2)"], "operation": "cut"})]
    yield "two grooves in one block, one on its side", host, {"Host": (40 * 50 * 20 - 2 * v, (40, 50, 20))}


def printable(hw, fits):
    """Test print: the rail on its block, and the grooved block upside down beside it."""
    p = presets(fits)["sliding"]
    c, want = blocks(p)
    return c + [move("A", 0, 0, BASE), ("solid.move", {"bodies": ["B"], "axis": [0, 1, 0], "origin": [0, 0, 0], "angle": "180 deg"}),
                move("B", p["width"] + 2 * SIDE + 6, 0, p["height"] + ROOF)], want


def assembled(hw, fits):
    """The two halves, slid half way together."""
    p = presets(fits)["sliding"]
    return blocks(p)[0] + [move("A", 0, -p["length"] / 2, 0), ("inspect.interference", {})]


def loads(hw, fits):
    """For tools/strength.py. Pulled apart square to the faces that meet: the slanted sides press on each other."""
    p = presets(fits)["sliding"]
    top = p["height"] + ROOF
    note = "The two parts are pulled straight apart, evenly along the whole {:g} mm. {}"
    up = {"faces flat": (0, 0, 1), "slide standing up": (0, 1, 0)}
    return [{"name": "Pulled apart, the rail", "note": note.format(p["length"], "The rail's base is held."), "commands": blocks(p)[0], "remove": ["B"], "force": (0, 0, 1), "square": True, "up": up,
             "held": lambda x, y, z, a, b, c: z < -BASE + 0.01, "push": lambda x, y, z, a, b, c: (z > 0.01) & (c < -0.1) & (abs(a) > 0.5), "look": (0.8, -1, 0.5)},
            {"name": "Pulled apart, the groove", "note": note.format(p["length"], f"The top is held, as in a bigger part; {ROOF:g} mm of plastic above the groove, {SIDE:g} mm beside it."), "commands": blocks(p)[0], "remove": ["A"],
             "force": (0, 0, -1), "square": True, "up": up, "held": lambda x, y, z, a, b, c: z > top - 0.01,
             "push": lambda x, y, z, a, b, c: (z > 0.01) & (c > 0.1) & (abs(a) > 0.5), "look": (0.8, -1, -0.5)}]
