"""Ribbed hole for a screw-in wood insert. One Cut body, no Add. Chosen from a test print."""
from math import acos, cos, pi, radians, sin, sqrt

RIBS, RIB_R, EXTRA = 6, 1.0, 1.5
VIEW = "below"
OVERHANG = (60.0, "end of the hole, printed that way in the original test")
RANGES = {"hole_d": (8.0, 8.8), "rib_d": (6.0, 7.2), "depth": (10.5, 20.0)}         # depth: the insert is 10 long
# No MIN_WALL: it would report the edges of the ribs, which taper to nothing. The thinnest wall of the test block is 2.5, over the hole


def presets(hw, fits):
    for s in hw["wood_inserts"]:
        f = fits["wood_insert_ribs"][s["thread"]]
        yield {"name": f"{s['thread']}x{s['length']}", "hole_d": f["hole_d"], "rib_d": f["rib_d"], "depth": s["length"] + EXTRA,
               "flange_d": s["flange_d"], "flange_h": s["flange_h"]}


def volume(p):
    R, r, d = p["hole_d"] / 2, RIB_R, p["rib_d"] / 2 + RIB_R      # hole, rib, rib centre's distance from the axis
    lens = (r * r * acos((d * d + r * r - R * R) / (2 * d * r)) + R * R * acos((d * d + R * R - r * r) / (2 * d * R))
            - sqrt((-d + r + R) * (d + r - R) * (d - r + R) * (d + r + R)) / 2)
    return (pi * R * R - RIBS * lens) * (p["depth"] - p["flange_h"]) + pi * p["flange_d"] ** 2 / 4 * p["flange_h"]


def commands(hw, fits):
    rows = list(presets(hw, fits))
    p = rows[0]
    rng = lambda k: " Range {:g} to {:g}".format(*RANGES[k]) if k in RANGES else ""
    c = [("parameters.add", {"name": n, "expression": f"{p[n]} mm", "comment": note + rng(n)}) for n, note in [
        ("hole_d", "Hole between the ribs: wider than the insert's thread."),
        ("rib_d", "Across the rib tips: what the thread cuts into. Smaller grips harder."),
        ("depth", "Hole depth, insert length + 1.5."),
        ("flange_d", "Recess for the insert's flange"),
        ("flange_h", "Depth of that recess")]]
    c.append(("solid.cylinder", {"diameter": "hole_d", "height": "depth", "base": [0, 0, "-depth"], "operation": "new", "name": "Hole", "body_name": "Cut"}))
    for k in range(RIBS):
        a = radians(360 / RIBS * k)
        at = [f"(rib_d/2 + {RIB_R} mm)*({f(a):.12f})" for f in (cos, sin)]
        c.append(("solid.cylinder", {"radius": RIB_R, "height": "depth", "base": at + ["-depth"], "operation": "cut", "targets": ["Cut"], "name": f"Rib {k + 1}"}))
    c.append(("solid.cylinder", {"diameter": "flange_d", "height": "flange_h", "base": [0, 0, "-flange_h"], "operation": "join", "targets": ["Cut"], "name": "Flange"}))
    cols = [k for k in p if k != "name"]
    c += [("config.column", {"param": k}) for k in cols]
    c += [("config.row", {"name": r["name"], "values": {f"param:{k}": f"{r[k]} mm" for k in cols}}) for r in rows]
    return c


def checks(hw, fits):
    for r in presets(hw, fits):
        put = lambda extra: [("component.insert_design", {"path": "part.sc", "configuration": r["name"], **extra})]
        yield f"{r['name']} has the calculated size", put({}), {"Cut": (volume(r), (r["flange_d"], r["flange_d"], r["depth"]))}
        for i, end in enumerate(("low", "high")):
            v = {k: x[i] for k, x in RANGES.items()}
            yield f"{end} end of every range", put({"parameters": {k: f"{x} mm" for k, x in v.items()}}), {"Cut": (volume({**r, **v}), (r["flange_d"], r["flange_d"], v["depth"]))}


def printable(hw, fits):
    """Test print: the hole opens on the bed, as in the block that was printed."""
    rows = list(presets(hw, fits))
    c, want, cuts = [], {}, []
    for i, r in enumerate(rows):
        c.append(("solid.box", {"length": 16, "width": 16, "height": r["depth"] + 2.5, "corner": [20 * i, 0, 0], "body_name": f"Block {r['name']}"}))
        want[f"Block {r['name']}"] = 256 * (r["depth"] + 2.5) - volume(r)
    for i, r in enumerate(rows):
        c.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], "translate": [20 * i + 8, 8, 0], "axis": [1, 0, 0], "angle": "180 deg"}))
        cuts.append(("solid.combine", {"target": f"Block {r['name']}", "tools": ["Cut" + (f" ({i + 1})" if i else "")], "operation": "cut"}))
    return c + cuts, want


def cutaway(hw, fits):
    """Y of the cut through the holes."""
    return 8.0
