"""Hex pocket that holds a nut, open at the surface or fed from the side. One Cut body, no Add."""
from math import pi, sqrt

H_GAP, BRIDGE, THICK, COVER, SLOT = 0.2, 0.2, 10.0, 2.0, 10.0      # H_GAP: pocket higher than the nut, an estimate
LEAD = 0.4                                       # chamfer at the opening of an open pocket, an estimate
VIEW = "below"
RANGES = {"cover": (0.0, 6.0), "slot": (0.0, 60.0), "bridge": (0.0, 0.4), "thickness": (4.0, 60.0), "lead": (0.0, 1.0), "lead_out": (0.0, 1.0)}
WARNINGS = {"Lead": "adds nothing when lead is 0 or the pocket has a cover or slot, by design", "Lead out": "adds nothing when lead_out is 0, by design",
            "Slot": "adds nothing when slot is 0, by design", "Bridge 1": "adds nothing when bridge is 0, by design",
            "Bridge 2": "adds nothing when bridge is 0, by design"}
OVERHANG = (80.0, "pocket and slot roofs, bridged over the nut's width")
# No MIN_WALL: it would report the 0.2 bridging steps. The thinnest wall of the test print is the 2 mm cover


def presets(hw, fits):
    for s in hw["nuts"]["sizes"]:
        t = s["thread"]
        base = {"flats": s["flats"] + fits["nut_flats_extra"][t]["value"], "pocket_h": s["h"] + H_GAP, "clear_d": fits["screw_clearance_d"][t]["value"]}
        yield {"name": t, **base, "cover": 0.0, "slot": 0.0, "bridge": BRIDGE, "lead": LEAD}
        yield {"name": f"{t} side", **base, "cover": COVER, "slot": SLOT, "bridge": 0.0, "lead": 0.0}


def lead_volume(f, deep):
    """What a 45 degree chamfer takes away around the opening of a hexagon, f across its flats."""
    return sqrt(3) / 2 * (2 * f * deep ** 2 + 4 / 3 * deep ** 3)


def volume(p, thick=THICK):
    f, c = p["flats"], p["clear_d"]
    hexagon, hole = sqrt(3) / 2 * f * f, pi * c * c / 4
    area = hexagon / 2 + f * (p["slot"] + 0.1) if p["slot"] else hexagon
    v = area * p["pocket_h"] + hole * (thick - p["pocket_h"])
    out = p.get("lead_out", 0.0)
    v += lead_volume(f, 0.0 if p["cover"] or p["slot"] else min(p["lead"], p["pocket_h"])) + pi * (c * out ** 2 / 2 + out ** 3 / 3)
    return v + p["bridge"] * (((2 * f - c) / sqrt(3) * c - hole) + (c * c - hole))


def commands(hw, fits):
    rows = list(presets(hw, fits))
    m3 = next(r for r in rows if r["name"] == "M3")
    rng = lambda k: " Range {:g} to {:g}".format(*RANGES[k]) if k in RANGES else ""
    c = [("parameters.add", {"name": n, "expression": f"{v} mm", "comment": note + rng(n)}) for n, v, note in [
        ("flats", m3["flats"], "Pocket width across the flats. Set by the preset"),
        ("pocket_h", m3["pocket_h"], "Pocket height. Set by the preset"),
        ("clear_d", m3["clear_d"], "Hole the screw passes through. Set by the preset, from fits.yaml"),
        ("cover", 0.0, "Plastic between the surface and the nut. 0 = pocket open at the surface"),
        ("slot", 0.0, "Length of the slot along +X that the nut slides in through, from the hole's axis. 0 = none"),
        ("bridge", BRIDGE, "Two bridging steps under an open pocket, so it prints face down. One layer height; 0 = none"),
        ("thickness", THICK, "How far the hole goes in from the surface"),
        ("lead", LEAD, "45 degree chamfer around an open pocket, to guide the nut in. 0 = none. Ignored with a cover or a slot."),
        ("lead_out", 0.0, "Chamfer at the far end of the screw hole, where the screw comes in. Only with thickness = the real thickness. 0 = none."),
    ]]
    c.append(("parameters.add", {"name": "rim", "expression": "if(gt(cover; 0 mm); 0 mm; if(gt(slot; 0 mm); 0 mm; min(lead; pocket_h)))", "comment": "Worked out: real depth of the chamfer around the pocket"}))
    chord = "(2*flats - clear_d)/sqrt(3)"
    floor = "-cover - pocket_h"
    c += [
        ("sketch.create", {"plane": "XY", "offset": floor, "name": "Hex"}),
        ("sketch.polygon.circumscribed", {"center": [0, 0], "diameter": "flats", "sides": 6, "angle": 90}),
        ("sketch.constraint.horizontal", {"line": "l2"}),
        ("sketch.finish", {}),
        ("solid.extrude", {"sketch": "Hex", "distance": "pocket_h", "operation": "new", "name": "Pocket", "body_name": "Cut"}),
        ("solid.box", {"length": "slot + 0.1 mm", "width": "flats", "height": "pocket_h", "corner": [0, "-flats/2", floor], "operation": "join", "targets": ["Cut"], "name": "Slot"}),
        ("solid.cylinder", {"diameter": "clear_d", "height": "thickness", "base": [0, 0, "-thickness"], "operation": "join", "targets": ["Cut"], "name": "Hole"}),
        ("solid.box", {"length": chord, "width": "clear_d", "height": "bridge + 0.1 mm", "corner": [f"-{chord}/2", "-clear_d/2", f"{floor} - bridge"], "operation": "join", "targets": ["Cut"], "name": "Bridge 1"}),
        ("solid.box", {"length": "clear_d", "width": "clear_d", "height": "2*bridge + 0.1 mm", "corner": ["-clear_d/2", "-clear_d/2", f"{floor} - 2*bridge"], "operation": "join", "targets": ["Cut"], "name": "Bridge 2"}),
        # When off, both hide inside the pocket or hole
        ("sketch.create", {"plane": "XY", "offset": "if(gt(rim; 0 mm); -rim; -cover - pocket_h)", "name": "Lead outline"}),
        ("sketch.polygon.circumscribed", {"center": [0, 0], "diameter": "flats - if(gt(rim; 0 mm); 0 mm; 0.6 mm)", "sides": 6, "angle": 90}),
        ("sketch.constraint.horizontal", {"line": "l2"}),
        ("sketch.finish", {}),
        ("solid.extrude", {"sketch": "Lead outline", "distance": "max(rim; 0.1 mm)", "taper": "45 deg", "operation": "join", "targets": ["Cut"], "name": "Lead"}),
        ("solid.cone", {"diameter": "clear_d + 2*lead_out - if(gt(lead_out; 0 mm); 0 mm; 0.2 mm)", "top_diameter": "clear_d - if(gt(lead_out; 0 mm); 0 mm; 0.4 mm)", "height": "max(lead_out; 0.1 mm)", "base": [0, 0, "-thickness"], "operation": "join", "targets": ["Cut"], "name": "Lead out"}),
    ]
    cols = ["flats", "pocket_h", "clear_d", "cover", "slot", "bridge", "lead"]
    c += [("config.column", {"param": k}) for k in cols]
    c += [("config.row", {"name": r["name"], "values": {f"param:{k}": f"{r[k]} mm" for k in cols}}) for r in rows]
    return c


def checks(hw, fits):
    rows = [r for r in presets(hw, fits) if not r["slot"]]   # the ranges override what the side presets change
    every, want = [], {}
    for i, r in enumerate(presets(hw, fits)):
        every.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], "translate": [i * 25, 0, 0]}))
        want["Cut" + (f" ({i + 1})" if i else "")] = volume(r)
    yield "every preset has the calculated size", every, want
    for name, extra in [("chamfers of 1 at both ends", {}), ("no chamfer", {"lead": 0.0, "lead_out": 0.0}), ("a slot at the surface has no chamfer", {"slot": 8.0})]:
        p = {**rows[0], "lead": 1.0, "lead_out": 1.0, **extra}
        yield name, [("component.insert_design", {"path": "part.sc", "configuration": rows[0]["name"], "parameters": {k: f"{p[k]} mm" for k in ("slot", "lead", "lead_out")}})], {"Cut": volume(p)}
    for r in rows:
        for i, end in enumerate(("low", "high")):
            p = {k: x[i] for k, x in RANGES.items()}
            over = {k: f"{x} mm" for k, x in p.items()}
            corner = r["flats"] / sqrt(3)                    # hexagon's axis to its corner, along X
            size = (corner + max(corner, p["slot"] + 0.1), max(r["flats"], r["clear_d"] + 2 * p["lead_out"]), p["thickness"])
            yield (f"{r['name']}: {end} end of every range",
                   [("component.insert_design", {"path": "part.sc", "configuration": r["name"], "parameters": over})], {"Cut": (volume({**r, **p}, p["thickness"]), size)})


def printable(hw, fits):
    """Test print: open pockets facing the bed along the front, side slots behind them."""
    rows = list(presets(hw, fits))
    R = max(r["flats"] for r in rows) / sqrt(3)              # widest nut pocket, axis to corner
    pitch, edge = 2 * R + 5, R + 2.5
    front, back, deep = edge, 3 * R + 5, 4 * R + 7.5         # the two rows, and the block's depth
    wide, high = pitch * len(rows) / 2, max(COVER + r["pocket_h"] for r in rows) + 3
    c = [("solid.box", {"length": wide, "width": deep, "height": high, "corner": [0, 0, 0], "body_name": "Nut trap test"})]
    v, tools = wide * deep * high, []
    for i, r in enumerate(rows):
        x, side = pitch * (i // 2 + 0.5), r["slot"] > 0
        at = ({"translate": [x, back, high], "axis": [0, 0, 1], "angle": "90 deg", "parameters": {"thickness": f"{high} mm", "slot": f"{edge} mm"}} if side else
              {"translate": [x, front, 0], "axis": [1, 0, 0], "angle": "180 deg", "parameters": {"thickness": f"{high} mm"}})
        c.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], **at}))
        tools.append("Cut" + (f" ({i + 1})" if i else ""))
        # the slot's last 0.1 mm lies outside the block
        v -= volume({**r, "slot": edge - 0.1} if side else r, high)
    c.append(("solid.combine", {"target": "Nut trap test", "tools": tools, "operation": "cut"}))
    return c, {"Nut trap test": v}


def cutaway(hw, fits):
    """Y of the cut through the holes, for the second picture."""
    return max(r["flats"] for r in presets(hw, fits)) / sqrt(3) + 2.5     # the front row


SECTION = "y=0,flip"


def assembled(hw, fits):
    """A nut slid in from the side and a screw from below, cut through the middle."""
    t = "M3"
    p, nut = next(r for r in presets(hw, fits) if r["name"] == f"{t} side"), next(r for r in hw["nuts"]["sizes"] if r["thread"] == t)
    screw, d = next(r for r in hw["screws"]["sizes"] if r["thread"] == t and not r.get("cone_angle")), float(t[1:])
    floor = -p["cover"] - p["pocket_h"]
    return [("solid.box", {"length": 10 + p["slot"], "width": 16, "height": THICK, "corner": [-10, -8, -THICK], "body_name": "Block"}),
            ("component.insert_design", {"path": "part.sc", "name": "Trap", "configuration": p["name"]}),
            ("solid.combine", {"target": "Block", "tools": ["Cut"], "operation": "cut"}),
            ("sketch.create", {"plane": "XY", "offset": floor, "name": "Nut"}),
            ("sketch.polygon.circumscribed", {"center": [0, 0], "diameter": nut["flats"], "sides": 6, "angle": 90}),
            ("sketch.finish", {}),
            ("solid.extrude", {"sketch": "Nut", "distance": nut["h"], "operation": "new", "body_name": "Nut"}),
            ("solid.cylinder", {"diameter": d, "height": nut["h"], "base": [0, 0, floor], "operation": "cut", "targets": ["Nut"]}),
            ("solid.cylinder", {"diameter": d, "height": THICK - 1, "base": [0, 0, -THICK], "operation": "new", "body_name": "Screw"}),
            ("solid.cylinder", {"diameter": screw["head_d"], "height": screw["head_h"], "base": [0, 0, -THICK - screw["head_h"]], "operation": "join", "targets": ["Screw"]}),
            ("inspect.interference", {})]


def loads(hw, fits):
    """For tools/strength.py: the nut pulling on the plastic it bears on, 2 mm thick in both cases."""
    t, half = "M3", 10.0
    rows, f = {r["name"]: r for r in presets(hw, fits)}, next(n for n in hw["nuts"]["sizes"] if n["thread"] == t)["flats"] / 2
    under_nut = lambda x, y: (abs(y) < f) & (abs(y) / 2 + abs(x) * sqrt(3) / 2 < f)
    p, s = rows[t], rows[f"{t} side"]
    thick, floor = p["pocket_h"] + COVER, -p["pocket_h"]
    block = lambda name, x, long, high, over: [("solid.box", {"length": long, "width": 2 * half, "height": high, "corner": [x, -half, -high], "body_name": "Block"}),
                                            ("component.insert_design", {"path": "part.sc", "configuration": name, "parameters": over}),
                                            ("solid.combine", {"target": "Block", "tools": ["Cut"], "operation": "cut"})]
    note = "**Not simulated:** the nut turning in its pocket when the screw is tightened, the force of tightening itself, and the thread. Any of these may be the real limit."
    return [{"name": f"{t} nut in an open pocket", "note": f"The screw pulls the nut against {COVER:g} mm of plastic under the pocket. The block, 20 x 20 mm, is held at its sides. " + note,
             "commands": block(t, -half, 2 * half, thick, {"thickness": f"{thick} mm"}), "force": (0, 0, -1), "pull": False,
             "up": {"flat, pocket up or down": (0, 0, 1), "on its side": (1, 0, 0)}, "cut": ("y", 0.0, "above"), "look": (0.5, -1, 0.7),
             "held": lambda x, y, z, a, b, c: (abs(x) > half - 0.01) | (abs(y) > half - 0.01),
             "push": lambda x, y, z, a, b, c: (abs(z - floor) < 0.01) & (c > 0.9) & under_nut(x, y)},
            {"name": f"{t} nut under the cover of a side slot", "note": f"The screw comes from the side of the surface and pulls the nut against the {COVER:g} mm cover. The block is held at its bottom. " + note,
             "commands": block(s["name"], -half, half + SLOT, THICK, {}), "force": (0, 0, 1), "pull": False,
             "up": {"flat, slot sideways": (0, 0, 1), "on its side": (0, 1, 0)}, "cut": ("y", 0.0, "above"), "look": (0.6, -1, -0.5),
             "held": lambda x, y, z, a, b, c: z < -THICK + 0.01,
             "push": lambda x, y, z, a, b, c: (abs(z + COVER) < 0.01) & (c < -0.9) & under_nut(x, y)}]
