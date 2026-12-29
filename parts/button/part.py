"""Push button cut into a wall: a tongue on a bending arm, with a post behind it that presses a switch on a board, and two bars that stop it.

Origin on the outside of the wall, in the middle of the cap. +Z out of the wall. The arm runs from the cap towards -Y, so with the wall upright
and +Y up, the tongue grows from its root and only its short end is a bridge.
Bodies: Add1 (cap and post), Add2 (the two stop bars on their rails), Cut (slits, and the wall behind the arm made thinner).
"""
from math import sqrt

RANGES = {"wall": (1.6, 4.0), "setback": (5.5, 30.0), "cap_w": (8.0, 20.0), "cap_l": (12.0, 24.0), "cap_up": (0.0, 2.0), "arm_l": (18.0, 40.0), "arm_t": (0.8, 1.4),
          "rest": (0.1, 1.0), "press": (0.3, 1.0), "slit": (0.4, 1.0), "post": (2.0, 3.4), "bar_w": (2.4, 3.2), "bar_t": (1.6, 3.0), "rail": (2.0, 5.0)}
BURY, OUT = 0.5, 1.0                             # cap's raised part starts this far inside the wall; slits go on this far outside it
OVERHANG = (27.0, "end slit's roof and the undersides of the stop bars: bridges of 11.2 mm, resting on both sides. Not printed yet")
# No MIN_WALL: it trips over the edge of the ledge under the test print's switch, which tapers to nothing. Calculated: arm 1.2, partitions 1.6, bars 2 x 3.

# 6 x 6 mm tactile switch, Omron B3F-1000: 4.3 high from the board, body 3.4 high, plunger 3.5 across, clicks after 0.25 +0.2 -0.1
SWITCH = {"side": 6.0, "high": 4.3, "body": 3.4, "plunger": 3.5, "pins": 6.5, "pretravel": 0.25}
TRY = (0.3, 0.5, 0.7)                            # press in the test print
BACK, SIDE, FLOOR, TOP = 2.4, 1.6, 2.0, 6.0      # test print: back wall that stands for the board, partitions, floor, wall above the button


def defaults(fits):
    f = fits["button"]
    return {"wall": 2.4, "setback": 6.0, "cap_w": 10.0, "cap_l": 12.0, "cap_up": 1.0, "arm_l": 20.0, "arm_t": 1.2, "rest": f["rest"]["value"],
            "press": f["press"]["value"], "slit": f["slit"]["value"], "post": 3.0, "bar_w": 3.0, "bar_t": 2.0, "rail": 2.5}


def mm(p):
    return {k: f"{v} mm" for k, v in p.items()}


def shape(p):
    s = {"g": p["wall"] - p["arm_t"], "travel": p["rest"] + p["press"], "wide": p["cap_w"] + 2 * p["slit"]}
    s["deep"] = p["wall"] + s["travel"]                                # outside of the wall to the bars
    s["bars"] = s["deep"] + p["bar_t"]                                 # and to their back
    s["root"] = -p["cap_l"] / 2 - s["g"] - p["arm_l"]                  # where the thin arm and the slits start
    s["low"] = s["root"] - s["g"]
    s["top"] = p["cap_l"] / 2 + p["slit"]
    s["strain"] = 100 * 3 * p["arm_t"] * s["travel"] / p["arm_l"] ** 2
    return s


def volumes(p):
    s, h = shape(p), shape(p)["travel"] + p["bar_t"]
    g, t, u = s["g"], s["travel"], p["cap_up"]
    pocket = p["arm_l"] * g + g * g + (p["arm_l"] + 2 * g) * t         # seen from the side: behind the arm, with a slope at each end
    slit = (s["top"] - s["root"]) * (OUT + s["deep"])
    out = u * p["cap_l"] - u * u / 2 + BURY ** 2 / 2
    post = p["setback"] - p["rest"] - p["wall"]
    return {"Add1": (p["cap_w"] * (p["cap_l"] * p["wall"] + out) + p["post"] ** 2 * post, (p["cap_w"], p["cap_l"] + BURY, u + p["wall"] + post)),
            "Add2": (2 * p["rail"] * (p["cap_l"] * h + h * h / 2) + 2 * p["bar_w"] * p["bar_t"] * s["wide"], (s["wide"] + 2 * p["rail"], p["cap_l"] + h, h)),
            "Cut": (p["cap_w"] * (pocket + p["slit"] * (OUT + s["deep"])) + 2 * p["slit"] * (slit + g * g / 2 + g * t), (s["wide"], s["top"] - s["low"], OUT + s["deep"]))}


def commands(hw, fits):
    limit = fits["snap_strain"]["across_layers"]["value"]
    notes = {"wall": "Wall thickness. The cap is as thick.", "setback": "From the outside of the wall in to the tip of the switch's plunger, not pressed.",
             "cap_w": "Width of the cap and the arm.", "cap_l": "Length of the cap, along the arm.", "cap_up": "How far the cap stands out of the wall. 0 = flush, for a wall printed with its outside on the bed.",
             "arm_l": "Part of the arm that bends.", "arm_t": "Thickness of the arm.", "rest": "Gap between post and plunger when nobody presses. From fits.yaml.",
             "press": "How far the stop lets the post push the plunger in. From fits.yaml.", "slit": "Gap on each side of the tongue. From fits.yaml.",
             "post": "Side of the square post that presses the switch.", "bar_w": "Width of each stop bar. Two of them must leave room for the post.", "bar_t": "Thickness of the stop bars.", "rail": "Width of the rails that carry the bars."}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in defaults(fits).items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
        ("travel", "rest + press", "how far the cap can move before both bars stop it"),
        ("strain_percent", "100*3*arm_t*travel/(arm_l*arm_l)", "most strain in the arm, in %, with the cap flat against both bars"),
        ("strain_limit", f"{limit}", "most strain for frequent use, bending across the layers, in %: snap_strain in fits.yaml"),
        ("setback_least", f"wall + travel + bar_t + 0.3 mm - {SWITCH['high'] - SWITCH['body']:.1f} mm", "smallest setback at which a B3F-1000's body stays clear of the bars"),
        ("post_room", "cap_l/2 - bar_w - post/sqrt(2)", "between the post's corner and a bar. Keep it over 0.5"),
        ("thinner", "wall - arm_t", "wall taken away behind the arm"),
        ("wide", "cap_w + 2*slit", "width of the opening, and of the bridge the bars make"),
        ("deep", "wall + travel", "from the outside of the wall to the bars"),
        ("cap_low", "-cap_l/2", "lower end of the cap"),
        ("root", "cap_l/2 + thinner + arm_l", "from the cap's middle to the root of the arm")]]

    def box(name, lo, hi, op, body):
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        return ("solid.box", {**{k: f"({h}) - ({l})" for k, l, h in zip(("length", "width", "height"), lo, hi)}, "corner": list(lo), "operation": op, "name": name, **where})

    def side(name, x, points, length, op, body):
        """Outline of (y, z) points, extruded along +X from x."""
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        return [("sketch.create", {"plane": {"origin": [x, "0 mm", "0 mm"], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, "name": name}),
                ("sketch.line", {"points": points, "closed": True}), ("sketch.finish", {}),
                ("solid.extrude", {"sketch": name, "distance": length, "operation": op, "name": name + " body", **where})]
    o, r = "0 mm*post/post", "post/sqrt(2)"
    c += [box("Cap", ("-cap_w/2", "cap_low", "-wall"), ("cap_w/2", "cap_l/2", "0 mm"), "new", "Add1"),
          *side("Raised cap", "-cap_w/2", [[f"cap_low - {BURY} mm*wall/wall", f"-{BURY} mm*wall/wall"], ["cap_low + cap_up", "cap_up"], ["cap_l/2", "cap_up"], ["cap_l/2", f"-{BURY} mm*wall/wall"]], "cap_w", "join", "Add1"),
          ("sketch.create", {"plane": {"origin": ["0 mm", "0 mm", "-(setback - rest)"], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, "name": "Post"}),
          ("sketch.line", {"points": [[r, o], [o, r], [f"-{r}", o], [o, f"-{r}"]], "closed": True}), ("sketch.finish", {}),
          ("solid.extrude", {"sketch": "Post", "distance": "setback - rest - wall", "operation": "join", "targets": ["Add1"], "name": "Post body"})]
    rail = [["cap_low - travel - bar_t", "-wall"], ["cap_l/2", "-wall"], ["cap_l/2", "-deep - bar_t"], ["cap_low", "-deep - bar_t"]]
    c += [*side("Rail left", "-wide/2 - rail", rail, "rail", "new", "Add2"),
          box("Lower bar", ("-wide/2", "cap_low", "-deep - bar_t"), ("wide/2", "cap_low + bar_w", "-deep"), "join", "Add2"),
          box("Upper bar", ("-wide/2", "cap_l/2 - bar_w", "-deep - bar_t"), ("wide/2", "cap_l/2", "-deep"), "join", "Add2"),
          *side("Rail right", "wide/2", rail, "rail", "join", "Add2")]
    hi = f"{OUT} mm"
    c += [box("Slit left", ("-wide/2", "-root", "-deep"), ("-cap_w/2", "cap_l/2 + slit", hi), "new", "Cut"),
          box("Slit end", ("-wide/2", "cap_l/2", "-deep"), ("wide/2", "cap_l/2 + slit", hi), "join", "Cut"),
          box("Slit right", ("cap_w/2", "-root", "-deep"), ("wide/2", "cap_l/2 + slit", hi), "join", "Cut"),
          *side("Behind the arm", "-wide/2", [["-root", "-arm_t"], ["cap_low - thinner", "-arm_t"], ["cap_low", "-wall"], ["cap_low", "-deep"], ["-root - thinner", "-deep"], ["-root - thinner", "-wall"]], "wide", "join", "Cut")]
    return c


def block(name, lo, hi, op="new", body=None):
    where = {"body_name": body or name} if op == "new" else {"targets": [body]}
    return ("solid.box", {"length": hi[0] - lo[0], "width": hi[1] - lo[1], "height": hi[2] - lo[2], "corner": list(lo), "operation": op, "name": name, **where})


def cylinder(name, d, x, y, z0, z1, op="new", body=None):
    where = {"body_name": body or name} if op == "new" else {"targets": [body]}
    return ("solid.cylinder", {"diameter": d, "height": z1 - z0, "base": [x, y, z0], "operation": op, "name": name, **where})


def in_wall(p, body, nth=1, **where):
    """Insert the button and use its bodies up on a wall, so the next one gets the same names."""
    return [("component.insert_design", {"path": "part.sc", "name": f"Button {nth}", "parameters": mm(p), **where}),
            ("solid.combine", {"target": body, "tools": ["Add1", "Add2"], "operation": "join"}), ("solid.combine", {"target": body, "tools": ["Cut"], "operation": "cut"})]


def added(p):
    """What one button adds to a wall it is joined to and cut from, by volume."""
    s, v, u = shape(p), volumes(p), p["cap_up"]
    g = s["g"]
    raised = p["cap_w"] * (u * p["cap_l"] - u * u / 2)
    post = p["post"] ** 2 * (p["setback"] - p["rest"] - p["wall"])
    slits = p["wall"] * (2 * p["slit"] * (s["top"] - s["root"]) + p["slit"] * p["cap_w"]) + 2 * p["slit"] * g * g / 2
    return raised + post + v["Add2"][0] - slits - p["cap_w"] * (p["arm_l"] * g + g * g)


def plate(p, edge=4.0):
    """A bare wall with one button, and its calculated volume."""
    s = shape(p)
    x, y0, y1 = s["wide"] / 2 + p["rail"] + edge, s["low"] - edge, s["top"] + edge
    return [block("Wall", (-x, y0, -p["wall"]), (x, y1, 0)), *in_wall(p, "Wall")], 2 * x * (y1 - y0) * p["wall"] + added(p)


def switch(p, tip=None):
    """A B3F-1000 on a board, plunger towards the wall."""
    w, tip = SWITCH, -p["setback"] if tip is None else tip
    board, half = tip - w["high"], w["side"] / 2
    return [block("Board", (-12, -20, board - 1.6), (12, 10, board)), block("Switch", (-half, -half, board), (half, half, board + w["body"])),
            cylinder("Plunger", w["plunger"], 0, 0, board + w["body"], tip)]


def checks(hw, fits):
    d = defaults(fits)
    yield "calculated volumes and sizes", [("component.insert_design", {"path": "part.sc"})], volumes(d)
    for i, end in enumerate(("low", "high")):
        p = {k: v[i] for k, v in RANGES.items()}
        yield f"every range at its {end} end", [("component.insert_design", {"path": "part.sc", "parameters": mm(p)})], volumes(p)
    limit = fits["snap_strain"]["across_layers"]["value"]
    if shape(d)["strain"] > limit:
        raise SystemExit(f"  FAIL  strain {shape(d)['strain']:.2f} %, limit {limit}")
    for what, p in (("default", d), ("flush cap in a 3 mm wall", {**d, "cap_up": 0.0, "wall": 3.0, "setback": 9.0})):
        c, v = plate(p)
        yield f"in a wall, {what}: one body of the calculated volume", c, {"Wall": v}

    # The moving part alone, pushed in without bending, against the bars.
    s, c, post = shape(d), plate(d)[0], d["post"]
    far = d["setback"] - d["rest"] - d["wall"]
    yield "the post is in the middle of the cap and ends where it should", [("component.insert_design", {"path": "part.sc"}), block("Quarter", (0, 0, -d["setback"] - 5), (9, 9, -d["wall"])),
        ("solid.combine", {"target": "Quarter", "tools": ["Add1"], "operation": "intersect"})], {"Quarter": (post ** 2 / 4 * far, (post / 2 ** 0.5, post / 2 ** 0.5, far)), "Add2": volumes(d)["Add2"][0], "Cut": volumes(d)["Cut"][0]}
    yield "at rest the switch touches nothing", c + switch(d) + [("inspect.interference", {})], None
    for what, push, want in (("0.01 before the stop the cap is free of the bars", s["travel"] - 0.01, 0.0), ("0.2 past the stop the cap runs into both bars", s["travel"] + 0.2, d["bar_w"] * d["cap_w"] * 0.2)):
        move = [("component.insert_design", {"path": "part.sc", "name": "Button", "parameters": mm(d)}), ("solid.move", {"bodies": ["Add1"], "translate": [0, 0, -push]})]
        if want:
            yield what, move + [("solid.combine", {"target": "Add1", "tools": ["Add2"], "operation": "intersect"})], {"Add1": want, "Add1 (1)": want, "Cut": volumes(d)["Cut"][0]}
        else:
            yield what, move + [("inspect.interference", {"bodies": ["Add1"], "against": ["Add2"]})], None


    button = ("component.insert_design", {"path": "part.sc", "name": "Button", "parameters": mm(d)})
    for tilt in (-3, 3):                         # the arm tilts the cap by about 2 degrees before the second bar takes over
        yield f"tilted {tilt} degrees and 0.4 in, the post stays clear of the bars", [button,
            ("solid.move", {"bodies": ["Add1"], "axis": [1, 0, 0], "origin": [0, 0, -d["wall"]], "angle": f"{tilt} deg"}), ("solid.move", {"bodies": ["Add1"], "translate": [0, 0, -0.4]}),
            ("inspect.interference", {"bodies": ["Add1"], "against": ["Add2"]})], None
    c, v, _ = fixture([{**d, "press": t} for t in TRY])
    yield "test print has the calculated volume (before labels)", c, {"Button test": v}
    spot = SIDE + (cell(d)["pitch"] - SIDE) / 2
    for up in (0, 6, 14):                        # the loose switch drops in from above and rests on the ledge
        yield f"test print: the switch fits, {up} above its place", c + switch(d)[1:] + [("solid.move", {"bodies": ["Switch", "Plunger"], "translate": [spot, up, 0]}), ("inspect.interference", {})], None


def cell(p):
    s = shape(p)
    return {"pitch": s["wide"] + 2 * p["rail"] + SIDE + 1.0, "y0": s["low"] - 2 - FLOOR, "y1": s["top"] + TOP, "board": -p["setback"] - SWITCH["high"]}


def fixture(rows):
    """Upright box, open at the top: buttons in front, and behind each a wall that stands for the board, with slots for the switch's pins and a ledge under it."""
    k, w = cell(rows[0]), SWITCH
    n, pitch, wall = len(rows), k["pitch"], rows[0]["wall"]
    long, tall, z0 = n * pitch + SIDE, k["y1"] - k["y0"], k["board"] - BACK
    c = [block("Button test", (0, k["y0"], z0), (long, k["y1"], 0))]
    inner, ledge = -k["board"] - wall, 1.5
    v = long * tall * -z0
    slot = (1.6, 4.0)                            # width, and how far below the switch's middle the slots start
    for i, p in enumerate(rows):
        x = SIDE + i * pitch
        c.append(block(f"Room {i + 1}", (x, k["y0"] + FLOOR, k["board"]), (x + pitch - SIDE, k["y1"] + 1, -wall), "cut", "Button test"))
        v -= (pitch - SIDE) * (tall - FLOOR) * inner
    for i, p in enumerate(rows):
        x = SIDE + i * pitch + (pitch - SIDE) / 2
        half = w["side"] / 2
        # the ledge is a wedge: its underside slopes at 45 degrees
        name = f"Ledge {i + 1}"
        pts = [[-half - 0.2, k["board"]], [-half - 0.2, k["board"] + ledge], [-half - 0.2 - ledge, k["board"]]]
        ids = ["a", "b", "c"]
        c += [("sketch.create", {"plane": {"origin": [x - 2, 0, 0], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}, "name": name}), ("sketch.line", {"points": pts, "closed": True, "ids": ids}),
              ("sketch.constraint.fix", {"entities": ids, "fixed": True}), ("sketch.finish", {}),
              ("solid.extrude", {"sketch": name, "distance": 4, "operation": "join", "targets": ["Button test"], "name": name + " body"})]
        v += 4 * ledge ** 2 / 2
        for sx in (-1, 1):
            at = x + sx * w["pins"] / 2
            c.append(block(f"Pin slot {i + 1} {sx}", (at - slot[0] / 2, -slot[1], z0 - 1), (at + slot[0] / 2, k["y1"] + 1, k["board"]), "cut", "Button test"))
            v -= slot[0] * (k["y1"] + slot[1]) * BACK
        c += in_wall(p, "Button test", i + 1, translate=[x, 0, 0])
        v += added(p)
    return c, v, long


DIGITS = {"3": "abcdg", "5": "acdfg", "7": "abc"}       # segments: a top, b and c right, d bottom, e and f left, g middle


def digit(text, x, y, body, wide=2.4, high=4.0, line=0.8, deep=0.6):
    """An engraved number made of straight strokes, middle at (x, y) of the wall's outside: curved text can't be checked for overhang. And its volume."""
    l, r, t, m, b = x - wide / 2, x + wide / 2, y + high / 2, y, y - high / 2
    h = line / 2
    area = {"a": (l, t - line, r, t), "g": (l, m - h, r, m + h), "d": (l, b, r, b + line), "b": (r - line, m, r, t), "c": (r - line, b, r, m), "f": (l, m, l + line, t), "e": (l, b, l + line, m)}
    parts = [area[k] for k in DIGITS[text]]
    xs, ys = (sorted({v for q in parts for v in (q[i], q[i + 2])}) for i in (0, 1))
    on = sum((x2 - x1) * (y2 - y1) for x1, x2 in zip(xs, xs[1:]) for y1, y2 in zip(ys, ys[1:]) if any(q[0] <= x1 and x2 <= q[2] and q[1] <= y1 and y2 <= q[3] for q in parts))
    return [block(f"Number {text}{k}", (*area[k][:2], -deep), (*area[k][2:], 1), "cut", body) for k in DIGITS[text]], on * deep


def printable(hw, fits):
    """Test print: three buttons that differ in press, each with a place for a loose switch behind it. Marked with press in tenths of a mm."""
    c, v, _ = fixture([{**defaults(fits), "press": t} for t in TRY])
    k = cell(defaults(fits))
    for i, t in enumerate(TRY):
        cut, gone = digit(f"{t * 10:.0f}", SIDE + i * k["pitch"] + (k["pitch"] - SIDE) / 2, k["y1"] - TOP / 2, "Button test")
        c, v = c + cut, v - gone
    return c + [("solid.move", {"bodies": ["Button test"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "90 deg"}), ("solid.move", {"bodies": ["Button test"], "translate": [0, 0, -k["y0"]]})], {"Button test": v}


SECTION = "x=0"


def assembled(hw, fits):
    p = defaults(fits)
    c, _ = plate(p)
    c += switch(p)
    return c + [("solid.move", {"bodies": ["Wall", "Board", "Switch", "Plunger"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "90 deg"})]


def loads(hw, fits):
    """For tools/strength.py."""
    p = defaults(fits)
    s = shape(p)
    x = s["wide"] / 2 + p["rail"] + 4.0
    return [{"name": "Hard press on the stop", "note": "The finger pushes the cap flat against both bars. The wall is held along its two long edges. The bending of the arm is not in this: see its strain.",
             "commands": plate(p)[0], "force": (0, 0, -1), "cut": ("x", 0.0, "below"), "look": (0.9, -0.5, -0.8), "top": (0, 1, 0),
             "held": lambda X, Y, Z, a, b, c: abs(X) > x - 0.01, "push": lambda X, Y, Z, a, b, c: (abs(Z + s["deep"]) < 0.01) & (c > 0.9) & (abs(X) < p["cap_w"] / 2),
             "up": {"wall upright": (0, 1, 0), "outside on the bed": (0, 0, -1)}}]
