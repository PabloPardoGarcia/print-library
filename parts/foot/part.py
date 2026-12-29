"""Foot for a box: a separate piece that is glued on, plain or with a recess for a stick-on rubber pad. Bodies: Foot, Cut (hole for its peg), CutPad (recess for a pad without a foot).

Origin on the underside of the box, in the middle of the foot. +Z out of it, towards the table. The box prints standing on that same underside, so nothing
may stick out of it: the foot is a separate piece, and the box only gets a small blind hole that a peg on the foot goes into. The peg places it, the glue holds it.
"""
from math import pi

RANGES = {"foot_d": (14.0, 40.0), "height": (3.0, 25.0), "edge": (0.4, 1.0), "peg_d": (4.0, 10.0), "peg_h": (0.6, 3.0), "peg_play": (0.2, 0.8), "glue_room": (0.2, 0.6),
          "pad_d": (6.0, 10.6), "pad_sink": (0.0, 1.5), "pad_extra": (0.2, 1.0)}
TIP, OUT = 0.4, 1.0                              # chamfer on the peg's end; space cleared outside the box and below the foot
EXAMPLE_PAD = {"d": 10.0, "h": 3.0}              # NOT a pad the owner has: an example until it is measured
FLOOR = 2.4                                      # floor of screw-box, for the test print
OVERHANG = (88.3, "roof of the pad's recess, a round bridge of 10.6 mm that the pad then hides. Not printed yet")
WARNINGS = {"Pad recess": "cuts nothing when pad_sink is 0, a plain foot, by design"}
MIN_GAP = 3.0


def defaults(fits):
    return {"foot_d": 16.0, "height": 5.0, "edge": 0.8, "peg_d": 6.0, "peg_h": 1.0, "peg_play": fits["joint_gap"]["peg_sliding"]["value"], "glue_room": 0.3,
            "pad_d": EXAMPLE_PAD["d"], "pad_sink": 1.0, "pad_extra": fits["foot"]["pad_extra"]["value"]}


def presets(fits):
    d = defaults(fits)
    return {"pad": d, "plain": {**d, "pad_sink": 0.0}}


def mm(p):
    return {k: f"{v} mm" for k, v in p.items()}


def disc(d, h):
    return pi / 4 * d * d * h


def cone(a, b, h):
    return pi / 12 * h * (a * a + a * b + b * b)


def volumes(p):
    f, e, g, r = p["foot_d"], p["edge"], p["peg_d"], p["pad_d"] + p["pad_extra"]
    foot = disc(f, p["height"] - e) + cone(f, f - 2 * e, e) + disc(g, p["peg_h"] - TIP) + cone(g, g - 2 * TIP, TIP) - disc(r, p["pad_sink"])
    h, deep = g + p["peg_play"], p["peg_h"] + p["glue_room"]
    return {"Foot": (foot, (f, f, p["height"] + p["peg_h"])), "Cut": (disc(h, deep + OUT), (h, h, deep + OUT)), "CutPad": (disc(r, p["pad_sink"] + OUT), (r, r, p["pad_sink"] + OUT))}


def commands(hw, fits):
    notes = {"foot_d": "Diameter of the foot.", "height": "From the underside of the box to the foot's end.", "edge": "45 degree chamfer around the foot's end.",
             "peg_d": "Peg that places the foot.", "peg_h": "Length of the peg. With glue_room it must leave at least 0.8 of the box's floor.", "peg_play": "Hole wider than the peg, TOTAL. joint_gap in fits.yaml.",
             "glue_room": "Hole deeper than the peg, for glue.", "pad_d": "Diameter of the rubber pad: MEASURE YOURS. 10 is only an example.",
             "pad_sink": "How deep the pad sits in the foot. 0 = plain foot. Must be less than the pad's thickness.", "pad_extra": "Recess wider than the pad, TOTAL. From fits.yaml."}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in defaults(fits).items()]
    c.append(("parameters.add", {"name": "rim_left", "expression": "(foot_d - pad_d - pad_extra)/2 - edge", "comment": "Worked out: flat ring left around the pad. Keep it over 0.8"}))

    def rod(name, body, z, h, d, top=None, op="join"):
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        return ("solid.cone" if top else "solid.cylinder", {"diameter": d, **({"top_diameter": top} if top else {}), "height": h, "base": [0, 0, z], "operation": op, "name": name, **where})
    c += [rod("Foot", "Foot", "0 mm", "height - edge", "foot_d", op="new"), rod("Edge", "Foot", "height - edge", "edge", "foot_d", "foot_d - 2*edge"),
          rod("Peg", "Foot", f"-(peg_h - {TIP} mm)", f"peg_h - {TIP} mm", "peg_d"), rod("Peg tip", "Foot", "-peg_h", f"{TIP} mm", f"peg_d - 2*{TIP} mm", "peg_d"),
          rod("Pad recess", "Foot", "height - pad_sink", f"pad_sink + {OUT} mm", "pad_d + pad_extra", op="cut"),
          rod("Hole for the peg", "Cut", "-(peg_h + glue_room)", f"peg_h + glue_room + {OUT} mm", "peg_d + peg_play", op="new"),
          rod("Recess in the box", "CutPad", "-pad_sink", f"pad_sink + {OUT} mm", "pad_d + pad_extra", op="new")]
    c.append(("config.column", {"param": "pad_sink"}))
    return c + [("config.row", {"name": n, "values": {"param:pad_sink": f"{p['pad_sink']} mm"}}) for n, p in presets(fits).items()]


def block(name, lo, hi):
    return ("solid.box", {"length": hi[0] - lo[0], "width": hi[1] - lo[1], "height": hi[2] - lo[2], "corner": list(lo), "operation": "new", "name": name, "body_name": name})


def insert(p, nth, **where):
    return ("component.insert_design", {"path": "part.sc", "name": f"Foot {nth}", "parameters": mm(p), **where})


def checks(hw, fits):
    d = defaults(fits)
    for name, p in presets(fits).items():
        yield f"{name} has the calculated volumes and sizes", [("component.insert_design", {"path": "part.sc", "configuration": name})], volumes(p)
    for i, end in enumerate(("low", "high")):
        p = {k: v[i] for k, v in RANGES.items()}
        yield f"every range at its {end} end", [insert(p, 1)], volumes(p)
    floor, solid = block("Floor", (-15, -15, -FLOOR), (15, 15, 0)), 900 * FLOOR
    hole = disc(d["peg_d"] + d["peg_play"], d["peg_h"] + d["glue_room"])
    pad = ("solid.cylinder", {"diameter": d["pad_d"], "height": EXAMPLE_PAD["h"], "base": [0, 0, d["height"] - d["pad_sink"]], "operation": "new", "body_name": "Pad"})
    use = [floor, insert(d, 1), ("solid.combine", {"target": "Floor", "tools": ["Cut"], "operation": "cut"}), ("solid.combine", {"target": "Pad", "tools": ["CutPad"], "operation": "cut"})]
    yield ("glued on: peg and pad touch nothing, the floor stays closed", [pad, *use, ("inspect.interference", {})],
           {"Floor": solid - hole, "Foot": volumes(d)["Foot"][0], "Pad": disc(d["pad_d"], EXAMPLE_PAD["h"])})
    yield ("joined to an underside that isn't on the bed: the peg disappears into the floor", [floor, insert({**d, "pad_sink": 0.0}, 1), ("solid.combine", {"target": "Floor", "tools": ["Foot"], "operation": "join"})],
           {"Floor": solid + disc(d["foot_d"], d["height"] - d["edge"]) + cone(d["foot_d"], d["foot_d"] - 2 * d["edge"], d["edge"]), "Cut": volumes(d)["Cut"][0], "CutPad": disc(d["pad_d"] + d["pad_extra"], OUT)})


def printable(hw, fits):
    """Test print: a slice of a box's floor with both recesses in its underside, and one foot of each kind, all as they print."""
    d, plain = presets(fits)["pad"], presets(fits)["plain"]
    c = [block("Floor", (-13, -9, -FLOOR), (13, 9, 0))]
    c += [insert(d, 1, translate=[-7, 0, 0]), ("body.rename", {"body": "Foot", "name": "Foot pad"}), ("solid.combine", {"target": "Floor", "tools": ["Cut"], "operation": "cut"}),
          ("solid.move", {"bodies": ["CutPad"], "translate": [13, 0, 0]}), ("solid.combine", {"target": "Floor", "tools": ["CutPad"], "operation": "cut"}),
          insert(plain, 2, translate=[40, 40, 0]), ("body.rename", {"body": "Foot", "name": "Foot plain"}), ("solid.combine", {"target": "Floor", "tools": ["Cut", "CutPad"], "operation": "cut"}),
          ("solid.move", {"bodies": ["Foot pad"], "translate": [7 - 9, -24, -d["height"]]}), ("solid.move", {"bodies": ["Foot plain"], "translate": [-40 + 11, -40 - 24, -d["height"]]}),
          ("solid.move", {"bodies": ["Floor", "Foot pad", "Foot plain"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg"})]
    floor = 26 * 18 * FLOOR - disc(d["peg_d"] + d["peg_play"], d["peg_h"] + d["glue_room"]) - disc(d["pad_d"] + d["pad_extra"], d["pad_sink"])
    return c, {"Floor": floor, "Foot pad": volumes(d)["Foot"][0], "Foot plain": volumes(plain)["Foot"][0]}


VIEW = "below"
SECTION = "y=0,flip"


def assembled(hw, fits):
    """The corner of a box on one foot, cut through the middle, with the rubber pad under it."""
    d = defaults(fits)
    return [block("Box", (-14, -14, -24), (30, 30, 0)), ("solid.box", {"length": 60, "width": 60, "height": 40, "corner": [-14 + FLOOR, -14 + FLOOR, -FLOOR - 40], "operation": "cut", "targets": ["Box"], "name": "Inside"}),
            insert(d, 1), ("solid.combine", {"target": "Box", "tools": ["Cut"], "operation": "cut"}),
            ("solid.cylinder", {"diameter": d["pad_d"], "height": EXAMPLE_PAD["h"], "base": [0, 0, d["height"] - d["pad_sink"]], "operation": "new", "body_name": "Pad"}),
            ("solid.combine", {"target": "Pad", "tools": ["CutPad"], "operation": "cut"}), ("inspect.interference", {}),
            ("solid.move", {"bodies": ["Box", "Foot", "Pad"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg"})]
