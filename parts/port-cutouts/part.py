"""Opening in a wall for a connector, sized for the body of the plug. One Cut body, no Add.

Origin on the outside of the wall, on the socket's axis. +Z out of the wall, towards the cable; +X along the socket's width; +Y away from the circuit board.
"""
from math import pi
from pathlib import Path

import yaml

FLAT = 0.1                                       # round ends keep twice this as a flat: SolidCraft can fail on corners that nearly touch
WALL, SETBACK = 2.0, 2.3                         # defaults: a 2 mm wall, the socket's mouth 0.3 behind it
FEET, FOOT, MARGIN = 1.2, 8.0, 4.0               # test plate
TRY = (0.5, 1.0, 1.5)                            # plug_extra in the test print, left to right
DEEP = 0.6                                       # engraved numbers
VIEW = "iso"

# Every connector in hardware/connectors.yaml that has an `opening`: a new one there gets its preset here. Sizes and sources are explained in that file.
CONNECTORS = [{"name": name, "plug_w": c["plug_w"], "plug_h": c["plug_h"], **c["opening"]}
              for name, c in yaml.safe_load((Path(__file__).resolve().parents[2] / "hardware" / "connectors.yaml").read_text()).items() if "opening" in c]
RANGES = {"wall": (1.0, 20.0), "setback": (-3.0, 19.0), "behind": (0.0, 1.0), "corner_r": (1.0, 3.0), "min_web": (0.4, 2.0),
          "plug_w": (8.0, 40.0), "plug_h": (5.0, 20.0), "plug_extra": (0.4, 2.0), "plug_up": (-1.5, 1.5),
          "socket_w": (4.0, 35.0), "socket_h": (2.0, 15.0), "socket_r": (0.5, 8.0), "socket_extra": (0.2, 1.5), "inside": (0.1, 5.0), "above": (0.5, 30.0)}
OVERHANG = (max((c["plug_w"] + max(TRY)) * WALL for c in CONNECTORS), "flat roof of the openings: a bridge as long as the plug is wide, resting on both sides")
# No MIN_WALL: it would measure the points of the engraved digits. The thinnest plastic of the test plate is its foot, FEET, and FEET - DEEP under a digit.


def presets(hw, fits):
    f = fits["port_opening"]
    for c in CONNECTORS:
        yield {"wall": WALL, "setback": SETBACK, "behind": 0.3, "corner_r": 2.0, "min_web": 0.8, "inside": 0.5, "above": 1.0,
               "plug_extra": f["plug_extra"]["value"], "socket_extra": f["socket_extra"]["value"], **c}


def over(p):
    return {k: f"{p[k]} mm" for k in RANGES}


def shape(p):
    pw, ph, sw, sh = p["plug_w"] + p["plug_extra"], p["plug_h"] + p["plug_extra"], p["socket_w"] + p["socket_extra"], p["socket_h"] + p["socket_extra"]
    deep = max(p["setback"] + p["behind"], 0.0)
    through = deep > 0 and p["wall"] - deep < p["min_web"]
    return {"plug": (pw, ph, min(p["corner_r"], ph / 2 - FLAT)), "socket": (sw, sh, min(p["socket_r"], sh / 2 - FLAT)),
            "recess": p["wall"] + p["inside"] if through else deep, "through": through}


def area(w, h, r):
    return w * h - (4 - pi) * r * r


def volume(p):
    s = shape(p)
    return area(*s["plug"]) * (s["recess"] + p["above"]) + area(*s["socket"]) * (p["wall"] + p["inside"] - s["recess"])


def in_wall(p):
    """Volume taken out of a wall of the given thickness."""
    s = shape(p)
    d = min(s["recess"], p["wall"])
    return area(*s["plug"]) * d + area(*s["socket"]) * (p["wall"] - d)


def size(p):
    s = shape(p)
    return s["plug"][0], s["plug"][1], p["wall"] + p["inside"] + p["above"]


def rounded(name, body, w, h, r, y, z, height, new):
    """Rounded rectangle around (0, y), from z up: two boxes and four corners. Sizes are expressions or numbers."""
    box = lambda n, a, b, first: ("solid.box", {"length": a, "width": b, "height": height, "corner": [f"-({a})/2", f"{y} - ({b})/2", z], "name": n,
                                               **({"operation": "new", "body_name": body} if first else {"operation": "join", "targets": [body]})})
    c = [box(f"{name} wide", w, f"{h} - 2*({r})", new), box(f"{name} high", f"{w} - 2*({r})", h, False)]
    for i, (a, b) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        c.append(("solid.cylinder", {"radius": r, "height": height, "base": [f"{a}*(({w})/2 - ({r}))", f"{y} + {b}*(({h})/2 - ({r}))", z],
                                     "operation": "join", "targets": [body], "name": f"{name} corner {i + 1}"}))
    return c


WARNINGS = {f"Socket {n}": "adds nothing when the plug's opening goes right through the wall, by design" for n in ("wide", "high", *(f"corner {i}" for i in range(1, 5)))}


def commands(hw, fits):
    rows = list(presets(hw, fits))
    notes = {"wall": "Wall thickness.", "setback": "From the outside of the wall in to the socket's mouth. Negative: the socket sticks out.",
             "behind": "How far the plug's opening goes on past the socket's mouth.", "corner_r": "Corner radius of the plug's opening.",
             "min_web": "If less wall than this would be left behind the plug's opening, it goes right through.",
             "plug_w": "Width of the plug's body. Set by the preset.", "plug_h": "Height of the plug's body. Set by the preset.",
             "plug_extra": "Opening larger than the plug's body by this. From fits.yaml.", "plug_up": "Middle of the plug's body above the socket's axis. Set by the preset.",
             "socket_w": "Width of the socket's shell, outside. Set by the preset.", "socket_h": "Height of the socket's shell, outside. Set by the preset.",
             "socket_r": "Corner radius of the socket's hole. Large = round ends. Set by the preset.", "socket_extra": "Hole larger than the socket's shell by this. From fits.yaml.",
             "inside": "Space cleared past the inside of the wall.", "above": "Space cleared outside the wall."}
    c = [("parameters.add", {"name": k, "expression": f"{rows[0][k]} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k in RANGES]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note}) for n, e, note in [
        ("open_w", "plug_w + plug_extra", "width of the plug's opening"),
        ("open_h", "plug_h + plug_extra", "height of the plug's opening"),
        ("open_r", f"min(corner_r; open_h/2 - {FLAT} mm)", "its corners"),
        ("hole_w", "socket_w + socket_extra", "width of the socket's hole"),
        ("hole_h", "socket_h + socket_extra", "height of the socket's hole"),
        ("hole_r", f"min(socket_r; hole_h/2 - {FLAT} mm)", "its corners"),
        ("wanted", "max(setback + behind; 0 mm)", "how deep the plug's body has to go into the wall"),
        ("recess", "if(gt(wanted; 0 mm); if(lt(wall - wanted; min_web); wall + inside; wanted); 0 mm)", "depth of the plug's opening")]]
    c += rounded("Plug", "Cut", "open_w", "open_h", "open_r", "plug_up", "-recess", "recess + above", True)
    c += rounded("Socket", "Cut", "hole_w", "hole_h", "hole_r", "0 mm", "-wall - inside", "wall + inside + above/2", False)
    cols = ["plug_w", "plug_h", "plug_up", "plug_extra", "socket_w", "socket_h", "socket_r", "socket_extra"]
    c += [("config.column", {"param": k}) for k in cols]
    c += [("config.row", {"name": r["name"], "values": {f"param:{k}": f"{r[k]} mm" for k in cols}}) for r in rows]
    return c


def checks(hw, fits):
    rows = list(presets(hw, fits))
    for r in rows:
        yield f"{r['name']} has the calculated size", [("component.insert_design", {"path": "part.sc", "configuration": r["name"]})], {"Cut": (volume(r), size(r))}
    for i, end in enumerate(("low", "high")):
        p = {k: v[i] for k, v in RANGES.items()}
        yield f"every range at its {end} end", [("component.insert_design", {"path": "part.sc", "parameters": over(p)})], {"Cut": (volume(p), size(p))}

    for r in rows:
        half, sock = r["plug_h"] / 2 - FLAT, r["socket_h"] / 2 - FLAT
        # wall, setback, how far socket and plug sit off to the side and up, corner radius of the plug's body
        for what, wall, setback, off, corner in [
                ("socket behind a 2 mm wall, plug 0.45 off both ways", 2.0, 2.3, 0.45, half), ("the same, square plug", 2.0, 2.3, 0.0, 0.3),
                ("socket 1.5 deep in a 4 mm wall, 0.2 off both ways", 4.0, 1.5, 0.2, half), ("the same, square plug", 4.0, 1.5, 0.0, 0.3),
                ("socket sticking out 0.5", 2.0, -0.5, 0.2, half), ("20 mm wall", 20.0, 19.0, 0.45, half)]:
            p = {**r, "wall": wall, "setback": setback}
            x, y = p["plug_w"] + 20, p["plug_h"] + 20
            c = [("solid.box", {"length": x, "width": y, "height": wall, "corner": [-x / 2, -y / 2, -wall], "body_name": "Wall"}),
                 ("component.insert_design", {"path": "part.sc", "name": "Port", "configuration": r["name"], "parameters": {"wall": f"{wall} mm", "setback": f"{setback} mm"}}),
                 ("solid.combine", {"target": "Wall", "tools": ["Cut"], "operation": "cut"})]
            plug, sock_size = (p["plug_w"], p["plug_h"], corner), (p["socket_w"], p["socket_h"], sock)
            start, length, steps = 5.0, 30.0, 12
            c += rounded("S", "Socket", *sock_size, 0, -setback - 7, 7, True)
            c += rounded("P", "Plug", *plug, p["plug_up"], max(start, start - setback), length, True)
            c.append(("solid.move", {"bodies": ["Socket", "Plug"], "translate": [off, off, 0]}))
            travel = max(start, start - setback) + setback - p["standoff"]
            for _ in range(steps):
                c += [("solid.move", {"bodies": ["Plug"], "translate": [0, 0, -travel / steps]}), ("inspect.interference", {})]
            solid = {"Wall": x * y * wall - in_wall(p), "Socket": 7 * area(*sock_size), "Plug": length * area(*plug)}
            yield f"{r['name']}: {what}: goes in fully without touching", c, solid

        # 0.5 past the floor of the opening the plug must meet the wall: that floor is where it was calculated
        p = {**r, "wall": 4.0, "setback": 1.5}
        plug, floor = (p["plug_w"], p["plug_h"], half), -shape(p)["recess"]
        yield (f"{r['name']}: the wall stops the plug 0.5 past the floor of its opening", [
            ("solid.box", {"length": 60, "width": 40, "height": 4, "corner": [-30, -20, -4], "body_name": "Wall"}),
            ("component.insert_design", {"path": "part.sc", "name": "Port", "configuration": r["name"], "parameters": {"wall": "4 mm", "setback": "1.5 mm"}}),
            ("solid.combine", {"target": "Wall", "tools": ["Cut"], "operation": "cut"}),
            *rounded("P", "Plug", *plug, p["plug_up"], floor - 0.5, 20, True),
            ("solid.combine", {"target": "Plug", "tools": ["Wall"], "operation": "intersect"})], {"Plug": 0.5 * (area(*plug) - area(*shape(p)["socket"]))})
    yield "test print before the labels", *test(hw, fits, labels=False)


def test(hw, fits, labels=True):
    """Per connector an upright 2 mm plate on a foot, with the plug's opening in three sizes, smallest on the left, and its plug_extra on the foot."""
    c, want, cuts, n, back = [], {}, [], 0, 0.0
    for r in presets(hw, fits):
        name = f"{r['name']} test"
        pitch, tall = r["plug_w"] + max(TRY) + MARGIN, r["plug_h"] + max(TRY) + 2 * MARGIN
        long = pitch * len(TRY) + MARGIN
        c += [("solid.box", {"length": long, "width": WALL, "height": tall, "corner": [0, back, 0], "body_name": name}),
              ("solid.box", {"length": long, "width": FOOT, "height": FEET, "corner": [0, back - FOOT, 0], "operation": "join", "targets": [name]})]
        v, tools = long * WALL * tall + long * FOOT * FEET, []
        for i, extra in enumerate(TRY):
            p = {**r, "wall": WALL, "setback": WALL, "plug_extra": extra}
            # outside of the wall faces -Y, the socket's Y points up
            c.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": f"{r['name']} {extra}", "axis": [1, 0, 0], "angle": "90 deg",
                                                  "translate": [MARGIN / 2 + pitch * (i + 0.5), back, tall / 2 - r["plug_up"]], "parameters": {"wall": f"{WALL} mm", "setback": f"{WALL} mm", "plug_extra": f"{extra} mm"}}))
            tools.append("Cut" + (f" ({n + 1})" if n else ""))
            n, v = n + 1, v - in_wall(p)
        cuts.append(("solid.combine", {"target": name, "tools": tools, "operation": "cut"}))
        for i, extra in enumerate(TRY if labels else ()):
            label = f"Label {r['name']} {extra:g}"
            cuts += [("sketch.create", {"plane": "XY", "offset": FEET, "name": label}),
                     ("sketch.text", {"text": f"{extra:g}", "at": [MARGIN / 2 + pitch * (i + 0.5), back - FOOT / 2], "height": 5, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
                     ("sketch.finish", {}),
                     ("solid.extrude", {"sketch": label, "distance": -DEEP, "operation": "cut", "targets": [name], "name": f"Engrave {label}"})]
        want[name], back = v, back + WALL + FOOT + 6
    return c + cuts, want


def printable(hw, fits):
    return test(hw, fits)[0], None


SECTION = "x=0"


def assembled(hw, fits):
    """A plug pushed fully into a socket behind the wall, cut through the middle. Outside is on the left."""
    p = next(iter(presets(hw, fits)))
    x, y = p["plug_w"] + 20, p["plug_h"] + 14
    return [("solid.box", {"length": x, "width": y, "height": p["wall"], "corner": [-x / 2, -y / 2, -p["wall"]], "body_name": "Wall"}),
            ("component.insert_design", {"path": "part.sc", "name": "Port", "configuration": p["name"]}),
            ("solid.combine", {"target": "Wall", "tools": ["Cut"], "operation": "cut"}),
            *rounded("S", "Socket", p["socket_w"], p["socket_h"], p["socket_h"] / 2 - FLAT, 0, -p["setback"] - 7, 7, True),
            *rounded("P", "Plug", p["plug_w"], p["plug_h"], p["plug_h"] / 2 - FLAT, p["plug_up"], p["standoff"] - p["setback"], 20, True),
            ("inspect.interference", {}),
            ("solid.move", {"bodies": ["Wall", "Socket", "Plug"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "90 deg"})]
