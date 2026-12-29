"""L-bracket with a rib along each side, for a shelf on a wall or two panels at a right angle. One body, Bracket.

Drawn holding a shelf: the wall is the plane x = 0, the shelf's underside is z = 0, y = 0 is the middle. The bracket is at x > 0, z < 0.
"""
import importlib.util
from math import atan2, hypot, pi, radians, tan
from pathlib import Path

USES = ["screw-hole"]
RANGES = {"wall_l": (40.0, 120.0), "shelf_l": (40.0, 120.0), "width": (20.0, 60.0), "leg_t": (3.0, 8.0), "rib_t": (2.0, 6.0), "corner": (2.0, 6.0),
          "hole_in": (17.0, 30.0), "hole_end": (7.0, 12.0), "clear_d": (2.6, 6.8), "head_d": (3.8, 12.0), "cone_angle": (0.0, 120.0),
          "relief": (0.5, 2.0), "edge": (0.4, 1.5), "lead": (0.0, 1.0), "lead_out": (0.0, 1.0)}
OVERHANG = (18.5, "roof of a round 4.7 hole in the shelf leg, which lies flat when the wall leg is on the bed: a quarter of its wall")
MIN_WALL = 1.0                                   # at the ribs' thin ends, between the edge chamfer and the inside
EXAMPLE = {"thread": 4.0, "head_d": 8.0, "sunk_d": 7.5}     # 4 mm wood screws, DIN 7996 and 7997, the examples of keyhole-mount
DRIVER, OVER = 11.0, 1.0                         # bit holder that must reach every screw (estimate); how far the hole tools run out
PLACES = ["Wall 1", "Wall 2", "Shelf 1", "Shelf 2"]
WARNINGS = {**{f"{n} cone": "cuts nothing when cone_angle and lead are 0, by design" for n in PLACES}, **{f"{n} back": "cuts nothing when lead_out is 0, by design" for n in PLACES}}


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def unit(name):
    return "deg" if name.endswith("angle") else "mm"


def defaults(fits):
    return {"wall_l": 50.0, "shelf_l": 50.0, "width": 24.0, "leg_t": 5.0, "rib_t": 3.0, "corner": 4.0, "hole_in": 18.0, "hole_end": 10.0,
            "clear_d": fits["screw_clearance_d"]["M4"]["value"], "head_d": EXAMPLE["head_d"], "cone_angle": 0.0, "relief": 1.0, "edge": 1.0,
            "lead": other("screw-hole").SMALL_LEAD, "lead_out": other("screw-hole").LEAD}


def presets(hw, fits):
    """{name: changed parameters}."""
    m3 = next(r for r in other("screw-hole").presets(hw, fits) if r["name"] == "M3 surface")
    head = next(s["head_d"] for s in hw["screws"]["sizes"] if s["thread"] == "M3" and s.get("head", "socket") == "socket")
    return {"M4": {}, "M3": {"clear_d": m3["clear_d"], "head_d": head}, "example countersunk 4": {"head_d": EXAMPLE["sunk_d"], "cone_angle": 90.0}}


def shape(p, extra):
    recess = p["head_d"] + extra
    return {"recess_d": recess, "room": p["width"] - 2 * p["rib_t"], "driver": min(p["width"] - 2 * p["rib_t"], 2 * (p["hole_in"] - p["leg_t"] - p["corner"])),
            "cone": (recess - p["clear_d"]) / 2 / tan(radians(p["cone_angle"] / 2)) if p["cone_angle"] else 0.0}


def extra_of(fits):
    return fits["screw_head_extra_d"]["M4"]["value"]


def volume(p, extra):
    w, s, t, W = p["wall_l"], p["shelf_l"], p["leg_t"], p["width"]
    legs = ((w + s - t) * t + p["corner"] ** 2 / 2 - p["relief"] ** 2 / 2) * W
    a, b = s - t, w - t                          # the ribs' triangle, inside the legs
    ribs = 2 * p["rib_t"] * (a * b - p["corner"] ** 2) / 2
    # Edge chamfer along both leg ends and the ribs' slope: strips that get narrower towards the inside, and overlap at the two corners.
    slope = atan2(b, a)
    cot = sum(1 / tan((pi / 2 + q) / 2) for q in (slope, pi / 2 - slope))
    e = p["edge"]
    edges = 2 * (e * e / 2 * (2 * t + hypot(a, b)) - e ** 3 / 3 * cot)
    c, h, deep = p["clear_d"], p["head_d"] + extra, shape(p, extra)["cone"]
    lead = other("screw-hole").lead_volume
    hole = lead(c, p["lead_out"]) + (0.0 if p["cone_angle"] else lead(c, p["lead"])) + pi * c * c / 4 * t + deep * (pi * (c * c + c * h + h * h) / 12 - pi * c * c / 4)
    return legs + ribs - edges - 4 * hole


def size(p):
    return p["shelf_l"], p["width"], p["wall_l"]


def commands(hw, fits):
    d = defaults(fits)
    notes = {"wall_l": "Length of the leg on the wall.", "shelf_l": "Length of the leg under the shelf.", "width": "Width of the bracket.", "leg_t": "Thickness of both legs.",
             "rib_t": "Thickness of each of the two ribs.", "corner": "45 degree filling in the inside corner.", "hole_in": "From the corner to the first hole in each leg.",
             "hole_end": "From the end of each leg to its second hole.", "clear_d": "Hole the screw passes through. Wood screw: its thread + 0.7. The default is M4 from fits.yaml.",
             "head_d": "Widest part of the screw's head, or of its washer. EXAMPLE: measure it.", "cone_angle": "Countersunk head: full angle of its cone, 90 deg for metric screws. 0 = flat underneath.",
             "relief": "Bevel on the outside corner, for paint or filler where the wall meets the shelf.", "edge": "Bevel on the outside edges a hand touches.",
             "lead": "45 degree chamfer where the screw goes in, under a flat head. The head rests around it, so keep it small. 0 = none. Ignored with cone_angle.",
             "lead_out": "The same on the side of the wall and shelf, which can lie on the bed. 0 = none."}
    c = [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
        ("recess_d", f"head_d + {extra_of(fits)} mm", "cone at the surface, head plus screw_head_extra_d from fits.yaml"),
        ("cone_h", "if(gt(cone_angle; 0 deg); (recess_d - clear_d)/2/tan(max(cone_angle; 1 deg)/2); lead)", "depth of the cone, or of the chamfer. Leave 1.5 mm of leg_t under it"),
        ("mouth_d", "if(gt(cone_angle; 0 deg); recess_d; clear_d + 2*max(lead; 0.05 mm))", "hole at the surface"),
        ("room", "width - 2*rib_t", "space between the ribs. Must be more than recess_d"),
        ("driver_max", "min(room; 2*(hole_in - leg_t - corner))", "thickest screwdriver or bit holder that reaches every screw")]]
    zero = "0 mm*width/width"                    # an expression, so the point stays fixed

    def prism(name, points, y, long, op):
        """Extrude (x, z) points along +Y."""
        where = {"body_name": "Bracket"} if op == "new" else {"targets": ["Bracket"]}
        return [("sketch.create", {"plane": {"origin": ["0 mm", y, "0 mm"], "x_dir": [0, 0, 1], "y_dir": [1, 0, 0]}, "name": name + " outline"}),
                ("sketch.line", {"points": [[z, x] for x, z in points], "closed": True}), ("sketch.finish", {}),
                ("solid.extrude", {"sketch": name + " outline", "distance": long, "operation": op, "name": name, **where})]

    c += prism("Legs", [("relief", zero), ("shelf_l", zero), ("shelf_l", "-leg_t"), ("leg_t + corner", "-leg_t"), ("leg_t", "-leg_t - corner"), ("leg_t", "-wall_l"),
                        (zero, "-wall_l"), (zero, "-relief")], "-width/2", "width", "new")
    # The ribs start inside the legs, so there is no seam to miss.
    rib = [("leg_t/2", "-leg_t/2"), ("shelf_l", "-leg_t/2"), ("shelf_l", "-leg_t"), ("leg_t", "-wall_l"), ("leg_t/2", "-wall_l")]
    c += prism("Rib 1", rib, "-width/2", "rib_t", "join") + prism("Rib 2", rib, "width/2 - rib_t", "rib_t", "join")
    w, s, t = d["wall_l"], d["shelf_l"], d["leg_t"]
    edges = [[x, y * d["width"] / 2, z] for y in (-1, 1) for x, z in ((s, -t / 2), ((s + t) / 2, -(w + t) / 2), (t / 2, -w))]
    c.append(("solid.chamfer", {"edges": edges, "distance": "edge", "body": "Bracket", "name": "Outside edges"}))
    far = {"Wall 1": "hole_in", "Wall 2": "(wall_l - hole_end)", "Shelf 1": "hole_in", "Shelf 2": "(shelf_l - hole_end)"}
    for n in PLACES:
        at = (lambda deep, q=far[n]: [deep, 0, f"-{q}"]) if n.startswith("Wall") else (lambda deep, q=far[n]: [q, 0, f"-({deep})"])
        axis = [1, 0, 0] if n.startswith("Wall") else [0, 0, -1]
        c += [("solid.cylinder", {"diameter": "clear_d", "height": f"leg_t + {2 * OVER} mm", "base": at(f"0*leg_t - {OVER} mm"), "axis": axis, "operation": "cut", "targets": ["Bracket"], "name": f"{n} hole"}),
              ("solid.cone", {"diameter": "clear_d", "top_diameter": "mouth_d", "height": "max(cone_h; 0.1 mm)", "base": at("leg_t - cone_h"), "axis": axis, "operation": "cut",
                              "targets": ["Bracket"], "name": f"{n} cone"}),
              ("solid.cone", {"diameter": "clear_d + 2*max(lead_out; 0.05 mm)", "top_diameter": "clear_d", "height": "max(lead_out; 0.1 mm)", "base": at("if(gt(lead_out; 0 mm); 0 mm; -0.5 mm)"), "axis": axis, "operation": "cut",
                              "targets": ["Bracket"], "name": f"{n} back"})]
    cols = ["clear_d", "head_d", "cone_angle"]
    c += [("config.column", {"param": k}) for k in cols]
    c += [("config.row", {"name": n, "values": {f"param:{k}": f"{ {**d, **r}[k]} {unit(k)}" for k in cols}}) for n, r in presets(hw, fits).items()]
    return c


def over(p):
    return {k: f"{v} {unit(k)}" for k, v in p.items()}


def insert(p, **where):
    return ("component.insert_design", {"path": "part.sc", "name": "Bracket", "parameters": over(p), **where})


def axes(p):
    """(name, a point on the leg's back where the screw goes through, direction to the screwdriver) for each hole."""
    return [("Wall 1", (0, 0, -p["hole_in"]), (1, 0, 0)), ("Wall 2", (0, 0, p["hole_end"] - p["wall_l"]), (1, 0, 0)),
            ("Shelf 1", (p["hole_in"], 0, 0), (0, 0, -1)), ("Shelf 2", (p["shelf_l"] - p["hole_end"], 0, 0), (0, 0, -1))]


def rod(name, d, long, at, way, start, op="new", **k):
    """A cylinder along `way`, starting `start` from the leg's back."""
    return ("solid.cylinder", {"diameter": d, "height": long, "base": [a + start * w for a, w in zip(at, way)], "axis": list(way), "operation": op,
                               **({"body_name": name} if op == "new" else {}), **k})


def screws(p, head_h, tail):
    """Stand-in screws, their heads against the legs. Under a countersunk head the cone is left out."""
    c = []
    for i, (_, at, way) in enumerate(axes(p), 1):
        c += [rod(f"Screw {i}", p["clear_d"] - 0.7, tail + p["leg_t"] + 0.005, at, way, -tail), rod("", p["head_d"], head_h, at, way, p["leg_t"] + 0.005, "join", targets=[f"Screw {i}"])]
    return c


def checks(hw, fits):
    d, extra = defaults(fits), extra_of(fits)
    ends = [{k: v[i] for k, v in RANGES.items()} for i in (0, 1)]
    for n, r in presets(hw, fits).items():
        p = {**d, **r}
        yield f"{n} has the calculated size", [("component.insert_design", {"path": "part.sc", "configuration": n})], {"Bracket": (volume(p, extra), size(p))}
    # At the high end a cone of 120 degrees with the widest head. The low end has no cone; one more with the steepest.
    mixed = [("high end, with flat heads", {**ends[1], "cone_angle": 0.0}), ("low end, with a cone", {**ends[0], "cone_angle": 90.0}), ("short wall leg, long shelf leg, thick ribs", {**ends[0], "shelf_l": 120.0, "width": 60.0, "rib_t": 6.0})]
    for what, p in [("low end of every range", ends[0]), ("high end of every range", ends[1]), *mixed]:
        yield what, [insert(p)], {"Bracket": (volume(p, extra), size(p))}
    for what, p in (("default", d), ("low end", ends[0]), ("high end", {**ends[1], "cone_angle": 0.0}), ("legs of 60 and 90, the first holes stay", {**d, "wall_l": 60.0, "shelf_l": 90.0})):
        s, t = shape(p, extra), p["leg_t"]
        assert s["room"] > s["recess_d"] and s["driver"] >= DRIVER, f"{what}: no room for the head or the screwdriver"
        pins = [rod(f"Pin {i}", p["clear_d"] - 0.01, t + 10, at, way, -5) for i, (_, at, way) in enumerate(axes(p), 1)]
        yield f"{what}: the holes are where they should be", [insert(p)] + pins + [("inspect.interference", {})], None
        # Every screw in, and then the thickest straight screwdriver that should fit on each, one at a time, from its head to 100 mm out.
        c, against = [insert(p)] + screws(p, 4.0, 10.0), ["Bracket"] + [f"Screw {i}" for i in range(1, 5)]
        for i, (_, at, way) in enumerate(axes(p), 1):
            c += [rod(f"Driver {i}", DRIVER, 100, at, way, t + 4.01), rod(f"Socket {i}", s["driver"] - 0.02, 100, at, way, t + 0.01),
                  ("inspect.interference", {"bodies": [f"Driver {i}"], "against": against}), ("inspect.interference", {"bodies": [f"Socket {i}"], "against": ["Bracket"]})]
        yield f"{what}: an {DRIVER:g} mm bit holder reaches every screw with the others in, and {s['driver']:g} mm fits", c, None
    # The check can fail: a tool 1 mm too wide cuts into both ribs, at the first wall hole, over the ribs' whole length there.
    wide = shape(d, extra)["room"] + 1.0
    n, v, far = 4000, 0.0, d["wall_l"]
    for i in range(n):                           # strips along z: how deep the tool is in a rib, times how far the rib reaches there
        z = -d["hole_in"] - wide / 2 + (i + 0.5) * wide / n
        half = max(0.0, (wide / 2) ** 2 - (z + d["hole_in"]) ** 2) ** 0.5
        reach = d["leg_t"] + (d["shelf_l"] - d["leg_t"]) * (far + z) / (far - d["leg_t"])
        v += 2 * max(0.0, half - (d["width"] / 2 - d["rib_t"])) * (reach - 10.0) * wide / n
    _, at, way = axes(d)[0]
    yield (f"default: a {wide:g} mm tool does hit both ribs", [insert(d), rod("Tool", wide, 100, at, way, 10.0), ("solid.combine", {"target": "Tool", "tools": ["Bracket"], "operation": "intersect"})],
           {"Tool": v / 2, "Tool (1)": v / 2})
    # On two printed panels with the M4 wood inserts, turned so the shelf leg lies on the floor.
    hole = "../wood-insert-hole/part.sc"
    turn = lambda x, y, z: [1, 0, 0, x, 0, -1, 0, y, 0, 0, -1, z]
    c = [("solid.box", {"length": 80, "width": 40, "height": 15, "corner": [-15, -20, -15], "body_name": "Floor"}),
         ("solid.box", {"length": 15, "width": 40, "height": 65, "corner": [-15, -20, 0], "operation": "new", "body_name": "Upright"})]
    for i, (_, (x, _y, z), way) in enumerate(axes(d)):
        c.append(("component.insert_design", {"path": hole, "configuration": "M4x10", "name": f"Insert {i + 1}", **({"matrix": [0, 0, 1, 0, 0, 1, 0, 0, -1, 0, 0, -z]} if way[0] else {"translate": [x, 0, 0]})}))
    names = ["Cut"] + [f"Cut ({i})" for i in (2, 3, 4)]
    c += [("solid.combine", {"target": "Upright", "tools": names[:2], "operation": "cut"}), ("solid.combine", {"target": "Floor", "tools": names[2:], "operation": "cut"}), insert(d, matrix=turn(0, 0, 0))]
    c += [("solid.cylinder", {"diameter": 4.0, "height": 16.4, "base": [x if not w[0] else -11.4, 0, -z if w[0] else -11.4], "axis": [1, 0, 0] if w[0] else [0, 0, 1], "operation": "new", "body_name": f"Screw {i}"})
          for i, (_, (x, _y, z), w) in enumerate(axes(d), 1)]
    yield "on two panels with four M4 wood inserts, screws reaching 11.4 into the holes", c + [("inspect.interference", {})], None


def printable(hw, fits):
    """One bracket, with its wall leg on the bed."""
    p = defaults(fits)
    return [insert(p, matrix=[0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0])], {"Bracket": (volume(p, extra_of(fits)), (p["wall_l"], p["width"], p["shelf_l"]))}


def assembled(hw, fits):
    """Two panels at a right angle, with the bracket in their corner."""
    p = defaults(fits)
    c = [insert(p)] + screws(p, 3.0, 12.0) + [
        ("solid.box", {"length": 78, "width": 50, "height": 15, "corner": [-15, -25, 0], "operation": "new", "body_name": "Shelf"}),
        ("solid.box", {"length": 15, "width": 50, "height": 65, "corner": [-15, -25, -65], "operation": "new", "body_name": "Panel"})]
    for (n, at, way) in axes(p):
        c.append(rod("", p["clear_d"] - 0.7, 12, at, way, -12, "cut", targets=["Panel" if n.startswith("Wall") else "Shelf"]))
    bodies = ["Bracket", "Shelf", "Panel"] + [f"Screw {i}" for i in range(1, 5)]
    return c + [("inspect.interference", {}), ("solid.move", {"bodies": bodies, "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg"})]


def loads(hw, fits):
    """For tools/strength.py."""
    p = defaults(fits)
    t, half, Q = p["leg_t"], p["head_d"] / 2, 0.5 ** 0.5
    heads = [-at[2] for n, at, _ in axes(p) if n.startswith("Wall")]
    last = p["shelf_l"] - p["hole_end"]
    case = {"commands": [insert(p)], "look": (1, 1.1, -0.7), "up": {"wall leg on the bed": (1, 0, 0), "shelf leg on the bed": (0, 0, -1), "on the ribs' slope": (-Q, 0, Q)},
            "held": lambda x, y, z, a, b, c: (abs(x - t) < 0.01) & (sum((y * y + (z + q) ** 2) ** 0.5 < half for q in heads) > 0)}
    return [{**case, "name": "Shelf on top, weight at its end", "note": "The weight presses on the last 10 mm of the shelf leg. The wall leg is held under the heads of its two screws.",
             "force": (0, 0, -1), "pull": False, "push": lambda x, y, z, a, b, c: (abs(z) < 0.01) & (x > p["shelf_l"] - 10)},
            {**case, "name": "Bracket above the shelf", "note": "Turned over, with its ribs above the shelf: the weight hangs on the outer shelf screw and opens the corner. Held the same way. The picture is upside down.",
             "force": (0, 0, 1), "pull": False, "push": lambda x, y, z, a, b, c: (abs(z + t) < 0.01) & (((x - last) ** 2 + y * y) ** 0.5 < half)}]
