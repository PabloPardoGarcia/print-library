"""Light pipe: carries the light of an LED on a board to the outside of a case. Bodies: Pipe (separate, PLA Translucent), Add (barrier around it), Cut (hole).

Origin on the outside of the wall, on the pipe's axis. +Z out of the wall. The pipe goes in from the outside. Its flange is a 45 degree cone in a matching seat, so it stops
flush with the wall, and both print without supports with the outside on the bed.
"""
from math import pi

RANGES = {"wall": (1.2, 4.0), "setback": (6.0, 30.0), "pipe_d": (2.5, 8.0), "flange_w": (0.6, 2.0), "rim": (0.2, 0.6), "led_gap": (0.2, 2.0), "snug": (0.1, 0.8),
          "grip": (2.0, 8.0), "barrier": (0.8, 2.4), "shade": (-3.0, 3.0)}
ROOT = 0.8                                       # plastic that always stays where the tube meets the wall, beside the flange's seat
RELIEF, LEAD, IN, OUT = 0.4, 0.4, 0.5, 1.0       # hole wider than snug past the grip; chamfer on the pipe's inner end; space cleared past the barrier and outside the wall
TRY, PIPES = (0.2, 0.3, 0.4, 0.5, 0.6), (3.0, 5.0)     # test print: snug, smallest on the left, and one row for each pipe
OVERHANG = (6.9, "the ledge above the flange's rim, a ring 0.1 to 0.3 mm wide")
TEST = {"wall": 2.0, "setback": 8.0}


def defaults(fits):
    f = fits["light_pipe"]
    return {"wall": 2.4, "setback": 10.0, "pipe_d": 4.0, "flange_w": 1.0, "rim": 0.4, "led_gap": f["led_gap"]["value"], "snug": f["snug"]["value"], "grip": 4.0, "barrier": 1.2, "shade": 0.0}


def mm(p):
    return {k: f"{v} mm" for k, v in p.items()}


def disc(d, h):
    return pi / 4 * d * d * h


def cone(a, b, h):
    return pi / 12 * h * (a * a + a * b + b * b)


def shape(p):
    s = {"flange_d": p["pipe_d"] + 2 * p["flange_w"], "bore": p["pipe_d"] + p["snug"], "end": p["setback"] - p["led_gap"], "deep": p["setback"] + p["shade"] + IN}
    s["seat"] = p["rim"] + p["flange_w"] - p["snug"] / 2                # where the seat meets the bore
    s["grip_end"] = min(s["seat"] + p["grip"], s["deep"] - 0.1)
    s["outer"] = max(s["bore"] + RELIEF + 2 * p["barrier"], s["flange_d"] + 2 * (ROOT + p["rim"] - p["wall"]))
    return s


def volumes(p):
    s, d, f = shape(p), p["pipe_d"], shape(p)["flange_d"]
    pipe = disc(f, p["rim"]) + cone(f, d, p["flange_w"]) + disc(d, s["end"] - p["rim"] - p["flange_w"] - LEAD) + cone(d, d - 2 * LEAD, LEAD)
    tall = p["setback"] + p["shade"] - p["wall"]
    return {"Pipe": (pipe, (f, f, s["end"])), "Add": (disc(s["outer"], tall), (s["outer"], s["outer"], tall)), "Cut": (hole(p, s["deep"]) + disc(f + p["snug"], OUT), None)}


def hole(p, deep):
    """Volume of the hole from the wall's outside down to deep."""
    s = shape(p)
    f = s["flange_d"]
    v = disc(f + p["snug"], p["rim"]) + cone(f, s["bore"], s["seat"] - p["rim"]) + disc(s["bore"], min(deep, s["grip_end"]) - s["seat"])
    return v + disc(s["bore"] + RELIEF, max(deep - s["grip_end"], 0))


def expect(p):
    v, s = volumes(p), shape(p)
    w = max(s["flange_d"] + p["snug"], s["bore"] + RELIEF)
    return {**v, "Cut": (v["Cut"][0], (w, w, s["deep"] + OUT))}


def commands(hw, fits):
    notes = {"wall": "Wall thickness.", "setback": "From the outside of the wall in to the top of the LED.", "pipe_d": "Diameter of the pipe.", "flange_w": "Flange wider than the pipe by this on each side.",
             "rim": "Straight edge of the flange, before its 45 degree cone.", "led_gap": "From the end of the pipe to the LED. From fits.yaml.", "snug": "Hole wider than the pipe, TOTAL. From fits.yaml.",
             "grip": "Length of the hole that holds the pipe. Past it the hole is a little wider.", "barrier": "Wall of the tube around the pipe, which keeps light from the LED next to it out.",
             "shade": "How far the tube reaches past the top of the LED, towards the board. Negative: stops short of it."}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in defaults(fits).items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
        ("flange_d", "pipe_d + 2*flange_w", "diameter seen from outside"),
        ("bore", "pipe_d + snug", "hole that holds the pipe"),
        ("pipe_l", "setback - led_gap", "length of the pipe"),
        ("seat", "rim + flange_w - snug/2", "depth where the flange's seat meets the hole"),
        ("deep", f"setback + shade + {IN} mm", "how far in the hole goes"),
        ("grip_end", "min(seat + grip; deep - 0.1 mm)", "depth where the hole gets wider"),
        ("inner_d", f"bore + {RELIEF} mm", "inside of the tube at its end: the LED must fit in it if shade is above 0"),
        ("barrier_d", f"max(inner_d + 2*barrier; flange_d + 2*({ROOT} mm + rim - wall))", f"outside of the tube. Grows where a thin wall and a wide flange would leave less than {ROOT} at its root")]]

    def rod(name, body, z, h, d, top=None, op="join"):
        where = {"body_name": body} if op == "new" else {"targets": [body]}
        return ("solid.cone" if top else "solid.cylinder", {"diameter": d, **({"top_diameter": top} if top else {}), "height": h, "base": [0, 0, z], "operation": op, "name": name, **where})
    lead = f"{LEAD} mm"
    return c + [rod("Flange rim", "Pipe", "-rim", "rim", "flange_d", op="new"),
                rod("Flange", "Pipe", "-rim - flange_w", "flange_w", "pipe_d", "flange_d"),
                rod("Shaft", "Pipe", f"-pipe_l + {lead}", f"pipe_l - {lead} - rim - flange_w", "pipe_d"),
                rod("Inner end", "Pipe", "-pipe_l", lead, f"pipe_d - 2*{lead}", "pipe_d"),
                rod("Barrier", "Add", "-setback - shade", "setback + shade - wall", "barrier_d", op="new"),
                rod("Recess", "Cut", "-rim", f"rim + {OUT} mm", "flange_d + snug", op="new"),
                rod("Seat", "Cut", "-seat", "seat - rim", "bore", "flange_d"),
                rod("Hole", "Cut", "-grip_end", "grip_end - seat", "bore"),
                rod("Wider hole", "Cut", "-deep", "deep - grip_end", "inner_d")]


def block(name, lo, hi):
    return ("solid.box", {"length": hi[0] - lo[0], "width": hi[1] - lo[1], "height": hi[2] - lo[2], "corner": list(lo), "operation": "new", "name": name, "body_name": name})


def in_wall(p, body, nth=1, pipe=True, **where):
    """Insert the light pipe and use its bodies up on a wall. The pipe stays, or is thrown away."""
    c = [("component.insert_design", {"path": "part.sc", "name": f"Light pipe {nth}", "parameters": mm(p), **where}),
         ("solid.combine", {"target": body, "tools": ["Add"], "operation": "join"}), ("solid.combine", {"target": body, "tools": ["Cut"], "operation": "cut"})]
    return c if pipe else c + [("solid.combine", {"target": body, "tools": ["Pipe"], "operation": "cut"})]      # the pipe touches nothing, so this only removes it


def added(p):
    return volumes(p)["Add"][0] - hole(p, p["setback"] + p["shade"])


def checks(hw, fits):
    d = defaults(fits)
    yield "calculated volumes and sizes", [("component.insert_design", {"path": "part.sc"})], expect(d)
    for i, end in enumerate(("low", "high")):
        p = {k: v[i] for k, v in RANGES.items()}
        yield f"every range at its {end} end", [("component.insert_design", {"path": "part.sc", "parameters": mm(p)})], expect(p)
    x, y = 20.0, 12.0
    wall = lambda p: block("Wall", (-x, -y, -p["wall"]), (x, y, 0))
    for what, p in (("default", d), ("thin wall, no room past the grip", {**d, "wall": 1.2, "setback": 6.0, "shade": -1.0}), ("wide pipe", {**d, "pipe_d": 8.0, "setback": 20.0}),
                    ("thin wall, wide flange, thin tube: the tube grows and stays on", {**d, "wall": 1.2, "flange_w": 2.0, "rim": 0.6, "barrier": 0.8})):
        solid = {"Wall": 4 * x * y * p["wall"] + added(p), "Pipe": volumes(p)["Pipe"][0]}
        yield f"in a wall, {what}: flush and touching nothing", [wall(p), *in_wall(p, "Wall"), ("inspect.interference", {})], solid

    # Pushed further in, the flange's cone overlaps its seat. Both slope at 45 degrees, so the pipe's flange is the seat's shape moved down:
    # what overlaps is a disc as wide as the flange less one as wide as the hole, each as thick as the push.
    f, bore, push = shape(d)["flange_d"], shape(d)["bore"], 0.1
    yield "pushed 0.1 past flush the flange meets its seat", [
        wall(d), *in_wall(d, "Wall"), ("solid.move", {"bodies": ["Pipe"], "translate": [0, 0, -push]}), ("solid.combine", {"target": "Pipe", "tools": ["Wall"], "operation": "intersect"})], {"Pipe": disc(f, push) - disc(bore, push)}
    way = [wall(d), *in_wall(d, "Wall"), ("solid.move", {"bodies": ["Pipe"], "translate": [0, 0, 12]})]
    for _ in range(6):
        way += [("solid.move", {"bodies": ["Pipe"], "translate": [0, 0, -2]}), ("inspect.interference", {})]
    yield "the pipe goes in from the outside", way, None


def pitch():
    return max(shape({**TEST_ALL, "pipe_d": max(PIPES), "snug": max(TRY)})[k] for k in ("outer", "flange_d")) + 2.0


TEST_ALL = {**TEST, "flange_w": 1.0, "rim": 0.4, "led_gap": 0.5, "grip": 4.0, "barrier": 1.2, "shade": 0.0}


def printable(hw, fits):
    """Test print: a plate with five gaps for each of two pipes, and the two pipes beside it. Everything lies with its outside on the bed."""
    step, edge = pitch(), 3.0
    long, wide = step * len(TRY) + edge, step * len(PIPES) + 2
    t = TEST["wall"]
    c = [block("Plate PETG", (0, 0, -t), (long, wide, 0))]
    v, n = long * wide * t, 0
    for j, d in enumerate(PIPES):
        for i, gap in enumerate(TRY):
            p, n = {**TEST_ALL, "pipe_d": d, "snug": gap}, n + 1
            c += in_wall(p, "Plate PETG", n, pipe=False, translate=[edge + step * (i + 0.5), 1 + step * (j + 0.5), 0])
            v += added(p)
    for i in range(len(TRY)):                    # one notch in the edge for the smallest gap, five for the largest
        for k in range(i + 1):
            c.append(("solid.box", {"length": 0.8, "width": 1.0, "height": t + 2, "corner": [edge + step * (i + 0.5) + (k - i / 2) * 1.6 - 0.4, -0.2, -t - 1], "operation": "cut", "targets": ["Plate PETG"], "name": f"Notch {i + 1}.{k + 1}"}))
            v -= 0.8 * 0.8 * t
    want = {"Plate PETG": v}
    for j, d in enumerate(PIPES):
        p = {**TEST_ALL, "pipe_d": d, "snug": 0.4}
        c += [("component.insert_design", {"path": "part.sc", "name": f"Loose pipe {d:g}", "parameters": mm(p), "translate": [long + 10, 1 + step * (j + 0.5), 0]}),
              ("body.rename", {"body": "Pipe", "name": f"Pipe {d:g} PLA"}), ("solid.combine", {"target": "Plate PETG", "tools": ["Add", "Cut"], "operation": "cut"})]       # nowhere near the plate: this only removes them
        want[f"Pipe {d:g} PLA"] = volumes(p)["Pipe"][0]
    names = list(want)
    return c + [("solid.move", {"bodies": names, "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg"})], want


SECTION = "y=0,flip"


def assembled(hw, fits):
    """Two pipes over two LEDs, cut through the middle."""
    p, apart = defaults(fits), 10.0
    c = [block("Wall", (-12, -8, -p["wall"]), (12, 8, 0))]
    for i, x in enumerate((-apart / 2, apart / 2)):
        c += in_wall(p, "Wall", i + 1, translate=[x, 0, 0]) + [("body.rename", {"body": "Pipe", "name": f"Pipe {i + 1}"}), block(f"LED {i + 1}", (x - 1.5, -1, -p["setback"] - 1), (x + 1.5, 1, -p["setback"]))]
    return c + [block("Board", (-12, -8, -p["setback"] - 2.6), (12, 8, -p["setback"] - 1)), ("inspect.interference", {})]
