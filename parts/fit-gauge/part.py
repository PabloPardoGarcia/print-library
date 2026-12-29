"""Fit gauge: a plate of screw and head-recess holes. Prints flat, no supports."""
import importlib.util
from math import pi, radians, tan
from pathlib import Path

USES = ["screw-hole"]                            # for the depth of its head recess

# ISO 273 close, normal, loose, where one of them is the value in fits.yaml. A thread not listed gets the fits.yaml value and 0.2 either side.
# The plate printed on 2026-12-29 had 2.7, 2.9 and 3.1 for M2.5
CLEAR = {"M2": [2.2, 2.4, 2.6], "M3": [3.2, 3.4, 3.6], "M8": [8.4, 9.0, 10.0]}
HEAD = [0.2, 0.4, 0.6]                           # head recess = head diameter plus this
DEEP = 0.6                                       # label engraving
LABEL_W, HEADER = 14.0, 6.0
FLOOR = 1.6                                      # plastic under the deepest recess
# No MIN_WALL: it would report the edges of the engraved labels. The thinnest wall is this floor


def head_gap():
    """How far screw-hole sinks a head below the surface."""
    spec = importlib.util.spec_from_file_location("screw_hole", Path(__file__).parent.parent / "screw-hole" / "part.py")
    part = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(part)
    return part.HEAD_GAP


def sunk(s, extra, hole):
    """Depth of the head recess, or of a countersunk head's cone."""
    return (s["head_d"] + extra - hole) / 2 / tan(radians(s["cone_angle"] / 2)) if s.get("cone_angle") else s["head_h"] + head_gap()


def layout(hw, fits):
    """Sizes that follow the screws in hardware/fasteners.yaml. Rows: (screw, hole diameters, y), biggest at the front."""
    screws = sorted(hw["screws"]["sizes"], key=lambda s: -s["head_d"])
    pitch = max(10.5, screws[0]["head_d"] + HEAD[-1] + 4)
    rows, y = [], 1.5
    for s in screws:
        n = fits["screw_clearance_d"][s["thread"]]["value"]
        step = max(7.0, s["head_d"] + HEAD[-1] + 2.0)
        rows.append((s, CLEAR.get(s["thread"], [n - 0.2, n, n + 0.2]), y + step / 2))
        y += step
    return {"rows": rows, "x": [LABEL_W + pitch * (k + 0.5) for k in range(3)], "width": LABEL_W + 3 * pitch + 1,
            "depth": y + HEADER, "t": max(sunk(s, HEAD[-1], rows[i][1][0]) for i, s in enumerate(screws)) + FLOOR}


def label(text, x, y, top, h=3.0):
    n = f"Label {text} {x:g} {y:g}"
    return [("sketch.create", {"plane": "XY", "offset": top, "name": n}),
            ("sketch.text", {"text": text, "at": [x, y], "height": h, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
            ("sketch.finish", {}),
            ("solid.extrude", {"sketch": n, "distance": -DEEP, "operation": "cut", "targets": ["Screws"], "name": "Engrave " + n})]


def geometry(hw, fits):
    """The plate without labels, and its calculated volume."""
    g = layout(hw, fits)
    t = g["t"]
    c = [("solid.box", {"length": g["width"], "width": g["depth"], "height": t, "corner": [0, 0, 0], "body_name": "Screws"})]
    v = g["width"] * g["depth"] * t
    for s, holes, y in g["rows"]:
        for k, (d, x) in enumerate(zip(holes, g["x"])):
            hd, hh, name = s["head_d"] + HEAD[k], sunk(s, HEAD[k], d), f"{s['thread']} {s['head']}" if "head" in s else s["thread"]
            c.append(("solid.cylinder", {"diameter": d, "height": t, "base": [x, y, 0], "operation": "cut", "targets": ["Screws"], "name": f"{name} hole {k + 1}"}))
            low = d if s.get("cone_angle") else hd
            c.append(("solid.cone" if low != hd else "solid.cylinder", {"diameter": low, **({"top_diameter": hd} if low != hd else {}), "height": hh, "base": [x, y, t - hh], "operation": "cut", "targets": ["Screws"], "name": f"{name} head {k + 1}"}))
            v -= pi * d * d / 4 * (t - hh) + pi * (low * low + low * hd + hd * hd) / 12 * hh
    return c, {"Screws": v}


def commands(hw, fits):
    c, _ = geometry(hw, fits)
    g = layout(hw, fits)
    for s, _, y in g["rows"]:
        head = s.get("head", "socket")
        c += label(s["thread"], LABEL_W / 2, y + (1.6 if head != "socket" else 0), g["t"], 3.4)
        if head != "socket":
            c += label("csk" if head == "countersunk" else head[:7], LABEL_W / 2, y - 2.4, g["t"], 2.6)
    for k, x in enumerate(g["x"]):
        c += label(str(k + 1), x, g["depth"] - HEADER / 2, g["t"])
    return c


def checks(hw, fits):
    c, want = geometry(hw, fits)
    yield "holes match the calculated volume (before labels)", c, want


def printable(hw, fits):
    return commands(hw, fits), None
