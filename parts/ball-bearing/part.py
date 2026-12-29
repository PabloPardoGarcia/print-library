"""Ball bearing with printed rings and bought balls. The outer ring is two equal halves, screwed together round the inner ring and the balls.

Bodies: Inner, Outer (lower half) and Outer 2 (the same half, turned over). The balls are not in part.sc. Axis Z, from z = 0 up to `total_h`.
Both races are V-grooves with 45 degree slopes, so nothing needs supports and a ball touches four points: it carries loads from the side, from above and tilting ones.
The halves meet at the bottom of the V, where no ball touches, so the joint can't be felt.
Screw 1 is at +X. Half way between the screws are pegs and holes in turn: they line the halves up, the screws only hold.
"""
from math import asin, cos, floor, pi, radians, sin, sqrt

W = sqrt(2)
RIM_AT, OUTSIDE = 3.8, 3.4                       # race to screw circle; screw circle to the outside
PAST = 0.8                                       # race goes on past the touching points, along the axis
SPARE = 0.05                                     # room for each ball, for bad roundness
PEG, PEG_H, DEEPER = 4.0, 1.6, 0.4               # locating pegs: diameter, height, how much deeper the hole is
EDGE, LEAD = 0.4, 0.4                            # chamfers: outside edges and bore; pegs and their holes
RANGES = {"bore": (8.0, 120.0), "ball_d": (4.0, 12.0), "wall": (1.6, 6.0), "rim": (1.2, 5.0), "pairs": (2, 6, ""), "gap": (0.0, 0.3)}
UNITS = {"pairs": ""}


def defaults(fits):
    return {"bore": 20.0, "ball_d": 6.0, "wall": 2.4, "rim": 1.6, "pairs": 2, "gap": fits["bearing"]["ball_gap"]["value"]}


def fit(fits):
    return {"screw": fits["screw_clearance_d"]["M3"]["value"], "peg": fits["joint_gap"]["peg_snug"]["value"]}


def shape(p):
    r = p["ball_d"] / 2
    s = {"r": r, "R": p["bore"] / 2 + p["wall"] + r * W, "off": (r + p["gap"]) * W, "hv": r / W + PAST}
    s["a"], s["b"] = s["R"] - s["off"], s["R"] + s["off"]        # bottom of the inner and the outer V
    s["h"] = s["hv"] + p["rim"]                                  # of one half
    s["screws"] = s["R"] + r * W + RIM_AT
    s["o"] = s["screws"] + OUTSIDE
    s["n"] = floor(pi / asin((r + SPARE / 2) / s["R"]))
    s["spare"] = 2 * s["R"] * (pi - s["n"] * asin(r / s["R"]))   # free length of the circle, all balls pushed together
    s["beside"] = 2 * s["screws"] * sin(pi / 4 / p["pairs"])     # screw to the peg next to it
    return s


def cone(a, b, h):
    return pi * h / 3 * (a * a + a * b + b * b)


def volumes(p, fits):
    s, f = shape(p), fit(fits)
    k = p["bore"] / 2
    inner = 2 * (pi * (s["a"] + s["hv"]) ** 2 * p["rim"] + cone(s["a"] + s["hv"], s["a"], s["hv"])) - pi * k * k * 2 * s["h"] - 2 * (cone(k, k + EDGE, EDGE) - pi * k * k * EDGE)
    q, m = PEG / 2, (PEG + f["peg"]) / 2
    half = pi * s["o"] ** 2 * (s["h"] - EDGE) + cone(s["o"] - EDGE, s["o"], EDGE) - pi * (s["b"] - s["hv"]) ** 2 * p["rim"] - cone(s["b"] - s["hv"], s["b"], s["hv"])
    half -= 2 * p["pairs"] * pi * f["screw"] ** 2 / 4 * s["h"]
    half += p["pairs"] * (pi * q * q * (PEG_H - LEAD) + cone(q - LEAD, q, LEAD) - pi * m * m * (PEG_H + DEEPER) - cone(m, m + LEAD, LEAD) + pi * m * m * LEAD)
    return {"Inner": inner, "Outer": half, "Outer 2": half}


def sized(p, fits):
    s, v = shape(p), volumes(p, fits)
    d, o = 2 * (s["a"] + s["hv"]), 2 * s["o"]
    return {"Inner": (v["Inner"], (d, d, 2 * s["h"])), "Outer": (v["Outer"], (o, o, s["h"] + PEG_H)), "Outer 2": (v["Outer 2"], (o, o, s["h"] + PEG_H))}


def commands(hw, fits):
    d, f = defaults(fits), fit(fits)
    notes = {"bore": "Hole in the inner ring, as drawn. For a snug shaft add joint_gap peg_snug from fits.yaml to its diameter.", "ball_d": "Diameter of the balls. Measure them.", "wall": "Plastic between the hole and the bottom of the inner race.",
             "rim": "Plastic above and below the races.", "pairs": "Half the number of M3 screws. Fewer on a small ring: keep beside above 5.2.", "gap": "From a ball to each slope of the races, as drawn. ball_gap in fits.yaml."}
    c = [("parameters.add", {"name": k, "expression": f"{v} {UNITS.get(k, 'mm')}".strip(), "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k][:2]), **({"unit": ""} if k in UNITS else {})}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **u}) for n, e, note, u in [
        ("ball_r", f"bore/2 + wall + ball_d/2*{W:.12f}", "circle the balls run on, radius", {}), ("off", f"(ball_d/2 + gap)*{W:.12f}", "from there to the bottom of either race", {}),
        ("race_h", f"ball_d/{2 * W:.12f} + {PAST} mm", "half the height of a race", {}), ("half_h", "race_h + rim", "height of one half", {}), ("total_h", "2*half_h", "height of the bearing", {}),
        ("inner_d", "2*(ball_r - off + race_h)", "outside of the inner ring", {}), ("mouth_d", "2*(ball_r + off - race_h)", "opening of the outer ring", {}),
        ("screw_r", f"ball_r + ball_d/2*{W:.12f} + {RIM_AT} mm", "circle of the screws, radius", {}), ("od", f"2*screw_r + {2 * OUTSIDE} mm", "outside of the bearing", {}),
        ("beside", "2*screw_r*sin(45 deg/pairs)", "screw to the peg next to it. Keep above 5.2", {}),
        ("balls", f"floor(180 deg/asin((ball_d + {SPARE} mm)/(2*ball_r)))", "how many balls go in", {"unit": ""})]]

    def round_(body, name, d1, z, h, op="join", d2=None, at=None):
        return (f"solid.{'cone' if d2 else 'cylinder'}", {"diameter": d1, **({"top_diameter": d2} if d2 else {}), "height": h, "base": [*(at or [0, 0]), z], "operation": op, "name": name, **({"body_name": body} if op == "new" else {"targets": [body]})})

    e, twice = f"{EDGE} mm", f"{2 * EDGE} mm"
    waist = "2*(ball_r - off)"
    c += [round_("Inner", "Inner ring", "inner_d", 0, "rim", "new"), round_("Inner", "Inner race below", "inner_d", "rim", "race_h", d2=waist), round_("Inner", "Inner race above", waist, "half_h", "race_h", d2="inner_d"),
          round_("Inner", "Inner ring above", "inner_d", "half_h + race_h", "rim"), round_("Inner", "Hole", "bore", "-1 mm", "total_h + 2 mm", "cut"),
          round_("Inner", "Hole edge below", f"bore + {twice}", 0, e, "cut", d2="bore"), round_("Inner", "Hole edge above", "bore", f"total_h - {e}", e, "cut", d2=f"bore + {twice}"),
          round_("Outer", "Outer edge", f"od - {twice}", 0, e, "new", d2="od"), round_("Outer", "Outer ring", "od", e, f"half_h - {e}"),
          round_("Outer", "Opening", "mouth_d", "-1 mm", "half_h", "cut"), round_("Outer", "Outer race", "mouth_d", "rim", "race_h", "cut", d2="2*(ball_r + off)")]
    turned = lambda a: [f"screw_r*cos({a})", f"screw_r*sin({a})"]
    hole = f"{PEG + f['peg']} mm"
    c += [round_("Outer", "Screw", f"{f['screw']} mm", "-1 mm", "half_h + 2 mm", "cut", at=["screw_r", 0]),
          ("solid.pattern.circular", {"features": ["Screw"], "axis": "Z", "count": "2*pairs", "name": "Screws"}),
          round_("Outer", "Peg", f"{PEG} mm", "half_h - 0.5 mm", f"{PEG_H - LEAD + 0.5} mm", at=turned("90 deg/pairs")),
          round_("Outer", "Peg end", f"{PEG} mm", f"half_h + {PEG_H - LEAD} mm", f"{LEAD} mm", d2=f"{PEG - 2 * LEAD} mm", at=turned("90 deg/pairs")),
          ("solid.pattern.circular", {"features": ["Peg", "Peg end"], "axis": "Z", "count": "pairs", "name": "Pegs"}),
          round_("Outer", "Peg hole", hole, f"half_h - {PEG_H + DEEPER} mm", f"{PEG_H + DEEPER + 1} mm", "cut", at=turned("270 deg/pairs")),
          round_("Outer", "Peg hole lead", hole, f"half_h - {LEAD} mm", f"{LEAD} mm", "cut", d2=f"{PEG + f['peg'] + 2 * LEAD} mm", at=turned("270 deg/pairs")),
          ("solid.pattern.circular", {"features": ["Peg hole", "Peg hole lead"], "axis": "Z", "count": "pairs", "name": "Peg holes"}),
          ("solid.move", {"bodies": ["Outer"], "copy": True, "axis": [1, 0, 0], "origin": [0, 0, "half_h"], "angle": "180 deg", "body_name": "Outer 2", "name": "Same half, turned over"})]
    return c


def insert(p, name="Bearing", **where):
    return ("component.insert_design", {"path": "part.sc", "name": name, "parameters": {k: f"{v} {UNITS.get(k, 'mm')}".strip() for k, v in p.items()}, **where})


def balls(p, r=None):
    s = shape(p)
    return [("solid.sphere", {"radius": r or s["r"], "center": [s["R"] * cos(2 * pi * i / s["n"]), s["R"] * sin(2 * pi * i / s["n"]), s["h"]], "operation": "new", "body_name": f"Ball {i + 1}"}) for i in range(s["n"])]


def checks(hw, fits):
    touch = ("inspect.interference", {})
    d, f = defaults(fits), fit(fits)
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    cases = [("default", d), ("4 mm balls", {**d, "bore": 10.0, "ball_d": 4.0}), ("large turntable", {**d, "bore": 120.0, "pairs": 4}), ("low end of every range", low), ("high end of every range", high)]
    for what, p in cases:
        s = shape(p)
        assert s["beside"] >= 5.2 and 0 <= s["spare"] < p["ball_d"] + 1 and s["h"] - PEG_H - DEEPER > 1, what
        yield what, [insert(p)], sized(p, fits)
        # A ball as large as its room touches nothing; the halves fit together with their pegs, and screws with 0.01 play go through both
        pins = [("solid.cylinder", {"diameter": f["screw"] - 0.01, "height": 2 * s["h"] + 2, "base": [s["screws"] * cos(pi * i / p["pairs"]), s["screws"] * sin(pi * i / p["pairs"]), -1], "operation": "new", "body_name": f"Pin {i}"}) for i in range(2 * p["pairs"])]
        yield f"{what}: {s['n']} balls, pegs and screws in place, touching nothing", [insert(p)] + pins + ([] if p["gap"] == 0 else balls({**p}, s["r"])) + [touch], None
        one = ("solid.sphere", {"radius": s["r"] + p["gap"] - 0.005, "center": [s["R"], 0, s["h"]], "operation": "new", "body_name": "Ball"})
        yield f"{what}: the room for a ball is as calculated", [insert(p), one, touch], None
        # Filling: with the upper half off, a ball comes in between the edge of the inner ring and the edge of the lower half
        edge, rim = (s["a"] + s["hv"], s["h"] + s["hv"]), (s["b"], s["h"])
        assert sqrt((edge[0] - rim[0]) ** 2 + (edge[1] - rim[1]) ** 2) > p["ball_d"] + 0.05, f"{what}: balls can't go in"
        mid = [(e + r) / 2 for e, r in zip(edge, rim)]
        free = [mid[0] - s["R"], mid[1] - s["h"]]
        way = [("solid.remove", {"bodies": ["Outer 2"]}), ("solid.sphere", {"radius": s["r"], "center": [s["R"], 0, s["h"]], "operation": "new", "body_name": "Ball"})]
        if p["gap"]:
            way += [x for _ in range(8) for x in (("solid.move", {"bodies": ["Ball"], "translate": [free[0] / 4, 0, free[1] / 4]}), touch)]
            yield f"{what}: a ball goes in", [insert(p)] + way, None


TEST = {"bore": 13.0}
TOTALS = (0.0, 0.1, 0.2)                         # one, two, three dots
DOT, DOT_H = 1.6, 0.6


def printable(hw, fits):
    """Two halves of the outer ring and three inner rings that give three different gaps in it."""
    p = {**defaults(fits), **TEST}
    s, v = shape(p), volumes(p, fits)
    c, want = [insert(p), ("solid.remove", {"bodies": ["Inner"]}), ("solid.move", {"bodies": ["Outer 2"], "axis": [1, 0, 0], "origin": [0, 0, s["h"]], "angle": "180 deg"}),
               ("solid.move", {"bodies": ["Outer 2"], "translate": [2 * s["o"] + 4, 0, 0]})], {"Outer": v["Outer"], "Outer 2": v["Outer 2"]}
    for i, g in enumerate(TOTALS):
        q = {**p, "gap": round(2 * g - p["gap"], 4)}             # the outer ring keeps its own gap, the inner one makes up the difference
        x, y = i * 36.0 - 8, -s["o"] - 20
        n, t = f"Inner {i + 1}", shape(q)
        c += [insert(q, f"B{i}", translate=[x, y, 0])]
        found = "Inner" if i == 0 else f"Inner ({i + 1})"
        extra = ["Outer (2)", "Outer 2 (2)"]
        c += [("solid.remove", {"bodies": extra}), ("body.rename", {"body": "Inner", "name": n})]
        at = (p["bore"] / 2 + EDGE + t["a"] + t["hv"]) / 2
        for k in range(i + 1):
            w = radians(90 + 25 * k)
            c.append(("solid.cylinder", {"diameter": DOT, "height": DOT_H + 1, "base": [x + at * cos(w), y + at * sin(w), 2 * t["h"] - DOT_H], "operation": "cut", "targets": [n], "name": f"Dot {i}{k}"}))
        want[n] = volumes(q, fits)["Inner"] - (i + 1) * pi * DOT ** 2 / 4 * DOT_H
    return c, want


def assembled(hw, fits):
    p = defaults(fits)
    return [insert(p)] + balls(p) + [("inspect.interference", {})]


SECTION = "y=0,flip"
