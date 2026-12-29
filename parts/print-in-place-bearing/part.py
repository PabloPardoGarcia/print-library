"""Bearing printed in one piece: two rings with a full row of rollers between them. Nothing to buy or put together.

Bodies: Inner, Outer, Roller, Roller (2) and so on. Axis Z, from z = 0 on the bed up to `height`. Roller 1 is at +X.
A roller is a cylinder with a waist. Both rings have a ridge that reaches into the waists, so nothing can fall out; the ends of the rollers carry the load.
All slopes are 45 degrees, and in every layer the gap on each side of a roller is the same: `gap`.
"""
from math import asin, floor, pi, sin, sqrt

FLAT, GRIP = 1.0, 0.2                            # height of the ridge's top; how far it reaches in beyond all the play
FOOT, EDGE = 0.3, 0.4                            # chamfers on the bed: beside the gaps, so the first layers can't fuse them; hole and outside
RANGES = {"shaft": (3.0, 80.0), "fit": (0.0, 0.6), "roller_d": (3.4, 14.0), "height": (6.0, 25.0), "wall": (1.4, 6.0), "gap": (0.2, 0.35)}
MIN_GAP = 0.14                                   # the smallest of the three in the test print, 0.2 within a layer, measured square to a slope


def defaults(fits):
    return {"shaft": 8.0, "fit": fits["joint_gap"]["peg_snug"]["value"], "roller_d": 3.4, "height": 7.0, "wall": 1.4, "gap": fits["bearing"]["roller_gap"]["value"]}


def shape(p):
    s = {"k": (p["shaft"] + p["fit"]) / 2, "q": p["roller_d"] / 2, "e": 2 * p["gap"] + GRIP}
    s["a"] = s["k"] + p["wall"]                                  # races
    s["R"] = s["a"] + p["gap"] + s["q"]
    s["b"] = s["R"] + s["q"] + p["gap"]
    s["o"] = s["b"] + p["wall"]
    s["end"] = (p["height"] - FLAT - 2 * s["e"]) / 2             # straight end of a roller, which carries the load
    s["n"] = floor(pi / asin((s["q"] + p["gap"] / 2) / s["R"]))
    s["between"] = 2 * s["R"] * sin(pi / s["n"]) - p["roller_d"]
    return s


def cone(a, b, h):
    return pi * h / 3 * (a * a + a * b + b * b)


def volumes(p):
    s, h = shape(p), p["height"]
    def turned(r, ridge):                                        # a solid of radius r whose middle is `ridge` larger
        return pi * r * r * 2 * s["end"] + 2 * cone(r, r + ridge, s["e"]) + pi * (r + ridge) ** 2 * FLAT
    ring = lambda r, c: pi * abs(r * r * c - ((r + c) ** 3 - r ** 3) / 3)
    foot = lambda r: pi * r * r * FOOT - cone(r - FOOT, r, FOOT)
    v = {"Inner": turned(s["a"], s["e"]) - foot(s["a"]) - pi * s["k"] ** 2 * h - (cone(s["k"], s["k"] + EDGE, EDGE) - pi * s["k"] ** 2 * EDGE),
         "Outer": pi * s["o"] ** 2 * (h - EDGE) + cone(s["o"] - EDGE, s["o"], EDGE) - turned(s["b"], -s["e"]) - (cone(s["b"], s["b"] + FOOT, FOOT) - pi * s["b"] ** 2 * FOOT)}
    roller = turned(s["q"], -s["e"]) - foot(s["q"])
    return {**v, **{f"Roller ({i})" if i > 1 else "Roller": roller for i in range(1, s["n"] + 1)}}


def commands(hw, fits):
    d = defaults(fits)
    notes = {"shaft": "Diameter of the shaft.", "fit": "Hole wider than the shaft by this, in total. joint_gap in fits.yaml: peg_snug.", "roller_d": "Diameter of the rollers. For a wanted outside diameter: (outside - shaft - fit)/2 - 2*wall - 2*gap.",
             "height": "Along the shaft.", "wall": "Thinnest place of both rings.", "gap": "On each side of a roller. roller_gap in fits.yaml."}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **u}) for n, e, note, u in [
        ("bore", "shaft + fit", "hole in the inner ring", {}), ("ridge", f"2*gap + {GRIP} mm", "how far the ridges stand out, and the depth of the waists", {}), ("waist_d", "roller_d - 2*ridge", "thinnest place of a roller. Keep above 1.5", {}),
        ("end_h", f"(height - {FLAT} mm - 2*ridge)/2", "straight end of a roller, which carries the load", {}), ("inner_d", "bore + 2*wall", "inner race", {}),
        ("roll_r", "inner_d/2 + gap + roller_d/2", "circle of the rollers, radius", {}), ("outer_d", "2*roll_r + roller_d + 2*gap", "outer race", {}), ("od", "outer_d + 2*wall", "outside of the bearing", {}),
        ("rollers", "floor(180 deg/asin((roller_d + gap)/(2*roll_r)))", "how many rollers fit", {"unit": ""})]]

    def round_(body, name, d1, z, h, op="join", d2=None, x=0):
        return (f"solid.{'cone' if d2 else 'cylinder'}", {"diameter": d1, **({"top_diameter": d2} if d2 else {}), "height": h, "base": [x, 0, z], "operation": op, "name": name, **({"body_name": body} if op == "new" else {"targets": [body]})})

    def turned(body, name, dia, way, x=0):
        """Straight ends and a middle that is `ridge` larger or smaller all round."""
        mid = f"{dia} {way} 2*ridge"
        return [round_(body, f"{name} lower end", dia, 0, "end_h", "new", x=x), round_(body, f"{name} slope", dia, "end_h", "ridge", d2=mid, x=x), round_(body, f"{name} middle", mid, "end_h + ridge", f"{FLAT} mm", x=x),
                round_(body, f"{name} slope back", mid, f"end_h + ridge + {FLAT} mm", "ridge", d2=dia, x=x), round_(body, f"{name} upper end", dia, "height - end_h", "end_h", x=x)]

    def foot(body, name, dia, x=0):
        """Take the bottom edge off a round body."""
        n = f"{name} foot"
        return [round_(n, n, f"{dia} + 2 mm", 0, f"{FOOT} mm", "new", x=x), round_(n, f"{n} keep", f"{dia} - {2 * FOOT} mm", 0, f"{FOOT} mm", "cut", d2=dia, x=x), ("solid.combine", {"target": body, "tools": [n], "operation": "cut", "name": f"{n} off"})]

    c += turned("Inner", "Inner", "inner_d", "+") + foot("Inner", "Inner", "inner_d")
    c += [round_("Inner", "Hole", "bore", "-1 mm", "height + 2 mm", "cut"), round_("Inner", "Hole edge", f"bore + {2 * EDGE} mm", 0, f"{EDGE} mm", "cut", d2="bore"),
          round_("Outer", "Outer edge", f"od - {2 * EDGE} mm", 0, f"{EDGE} mm", "new", d2="od"), round_("Outer", "Outer ring", "od", f"{EDGE} mm", f"height - {EDGE} mm")]
    c += turned("Room", "Room", "outer_d", "-") + [("solid.combine", {"target": "Outer", "tools": ["Room"], "operation": "cut", "name": "Outer race"}), round_("Outer", "Race edge", f"outer_d + {2 * FOOT} mm", 0, f"{FOOT} mm", "cut", d2="outer_d")]
    c += turned("Roller", "Roller", "roller_d", "-", "roll_r") + foot("Roller", "Roller", "roller_d", "roll_r")
    return c + [("solid.pattern.circular", {"bodies": ["Roller"], "axis": "Z", "count": "rollers", "name": "All rollers"})]


def insert(p, name="Bearing", **where):
    return ("component.insert_design", {"path": "part.sc", "name": name, "parameters": {k: f"{v} mm" for k, v in p.items()}, **where})


def rollers(p):
    return [n for n in volumes(p) if n.startswith("Roller")]


def checks(hw, fits):
    touch = ("inspect.interference", {})
    d = defaults(fits)
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    up = lambda names, z: ("solid.move", {"bodies": names, "translate": [0, 0, z]})
    for what, p in [("default, the size of a 608", d), ("large ring", {**d, "shaft": 60.0, "roller_d": 8.0, "height": 10.0}), ("low end of every range", low), ("high end of every range", high), ("thinnest rollers", {**d, "gap": 0.35})]:
        s, v, g = shape(p), volumes(p), p["gap"]
        assert p["roller_d"] - 2 * s["e"] >= 1.5 and s["end"] >= 1.0 and s["between"] >= g - 1e-9, what
        # Even with every gap on one side, the thick ends of a roller are wider than the way out between the two ridges
        assert p["roller_d"] > s["b"] - s["a"] - 2 * s["e"] + 2 * g, f"{what}: a roller can fall out"
        size = lambda r: (2 * r, 2 * r, p["height"])
        yield what, [insert(p)], {**v, "Inner": (v["Inner"], size(s["a"] + s["e"])), "Outer": (v["Outer"], size(s["o"]))}
        yield f"{what}: {s['n']} rollers, free all round, also with the inner ring lifted by 95 % of its play", [insert(p), touch, up(["Inner"], 1.9 * g), up(rollers(p), 0.95 * g), touch], None


GAPS = (0.2, 0.25, 0.3)                          # one, two, three notches
NOTCH, NOTCH_H, APART = 0.8, 0.6, 26.0


def printable(hw, fits):
    """Three bearings of 8 x 22 x 7 that differ in their gap."""
    d = defaults(fits)
    c, want = [], {}
    for i, g in enumerate(GAPS):
        p = {**d, "gap": g, "roller_d": round(11 - (d["shaft"] + d["fit"]) / 2 - 2 * d["wall"] - 2 * g, 4)}
        s, v, x = shape(p), volumes(p), i * APART
        assert abs(s["o"] - 11) < 1e-9
        c.append(insert(p, f"Bearing {i + 1}", translate=[x, 0, 0]))
        c += [("body.rename", {"body": n, "name": f"{n.split(' (')[0]} {chr(65 + i)}{n[len('Roller'):] if n.startswith('Roller') else ''}"}) for n in v]
        want.update({f"{n.split(' (')[0]} {chr(65 + i)}{n[len('Roller'):] if n.startswith('Roller') else ''}": w for n, w in v.items()})
        m = 400
        ys = [(-0.5 + (k + 0.5) / m) * NOTCH for k in range(m)]
        cut = sum(sqrt(s["o"] ** 2 - y * y) - sqrt(s["b"] ** 2 - y * y) for y in ys) * NOTCH / m * NOTCH_H
        for k in range(i + 1):                                   # notches side by side on the +Y side
            n = f"Notch {i}{k}"
            c += [("solid.box", {"length": 3.0, "width": NOTCH, "height": NOTCH_H + 1, "corner": [x + s["b"] - 0.8, -NOTCH / 2, p["height"] - NOTCH_H], "operation": "new", "body_name": n, "name": n}),
                  ("solid.move", {"bodies": [n], "axis": [0, 0, 1], "origin": [x, 0, 0], "angle": f"{-90 + 15 * k} deg"}), ("solid.combine", {"target": f"Outer {chr(65 + i)}", "tools": [n], "operation": "cut"})]
        want[f"Outer {chr(65 + i)}"] -= (i + 1) * cut
    return c, want


def cutaway(hw, fits):
    """Through the axes: rollers with their waists, and the ridges in them."""
    return 0.0


def assembled(hw, fits):
    return [insert(defaults(fits)), ("inspect.interference", {})]
