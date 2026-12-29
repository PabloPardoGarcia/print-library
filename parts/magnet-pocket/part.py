"""Round pocket for a disc magnet, open at the surface or closed under a few layers. One Cut body, no Add."""
import copy
import importlib.util
from math import asin, ceil, pi, sqrt
from pathlib import Path

USES = ["joint-gauge"]                           # tries this pocket at five gaps


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


GAUGE = other("joint-gauge")
DEEP, PUSH_D = GAUGE.MAGNET_DEEP, GAUGE.PUSH_D   # pocket deeper than the magnet; hole to push it out again
LAYER, COVER, PUSH, NOTCH = 0.2, 0.6, 10.0, 1.5  # NOTCH: width of the polarity mark
RANGES = {"cover": (0.0, 2.0), "push": (0.0, 60.0), "mark": (0.0, 2.0)}
WARNINGS = {"Push hole": "adds nothing when push is 0, by design", "Mark": "adds nothing when mark is 0, by design"}
MIN_WALL = COVER
OVERHANG = (120.0, "roof of the closed pocket, laid over the magnet after the pause: enough for magnets up to 12 across")


def layers(x):
    """Rounded up to whole layers."""
    return round(ceil(x / LAYER - 1e-6) * LAYER, 6)


def presets(hw, fits):
    for m in hw["magnets"]:
        base = {"pocket_d": m["d"] + fits["joint_gap"]["magnet_pocket"]["value"], "mark": 0.0}
        name = f"{m['d']:g}x{m['h']:g}"
        yield {"name": f"{name} open", **base, "pocket_h": m["h"] + DEEP, "cover": 0.0, "push": PUSH}
        yield {"name": f"{name} closed", **base, "pocket_h": layers(m["h"] + DEEP), "cover": COVER, "push": 0.0}


def volume(p):
    r, w = p["pocket_d"] / 2, NOTCH
    notch = 0.0                                  # strip from the axis to the notch's end, less what the pocket already takes
    if p["mark"]:
        notch = w * (r + p["mark"]) - (w / 2 * sqrt(r * r - w * w / 4) + r * r * asin(w / 2 / r))
    return (pi * r * r + notch) * p["pocket_h"] + pi * PUSH_D ** 2 / 4 * p["push"]


def sized(p):
    return volume(p), (p["pocket_d"] + p["mark"], p["pocket_d"], p["pocket_h"] + p["push"])


def commands(hw, fits):
    rows = list(presets(hw, fits))
    first = rows[0]
    rng = lambda k: " Range {:g} to {:g}".format(*RANGES[k]) if k in RANGES else ""
    c = [("parameters.add", {"name": n, "expression": f"{first[n]} mm", "comment": note + rng(n)}) for n, note in [
        ("pocket_d", "Pocket diameter: magnet + the gap in fits.yaml. Set by the preset"),
        ("pocket_h", "Pocket depth: magnet + 0.2. Whole layers if the pocket is closed. Set by the preset"),
        ("cover", "Plastic between the surface and the magnet, in whole layers. 0 = pocket open at the surface"),
        ("push", "How far the hole to push the magnet out goes on past the pocket. 0 = none"),
        ("mark", "Notch in the pocket's edge along +X, for polarity: how far it reaches out. 0 = none"),
    ]]
    c.append(("parameters.add", {"name": "pause_z", "expression": "cover + pocket_h", "comment": "Worked out: height above the bed to pause at, if the surface lies on the bed"}))
    floor = "-cover - pocket_h"
    c += [("solid.cylinder", {"diameter": "pocket_d", "height": "pocket_h", "base": [0, 0, floor], "operation": "new", "name": "Pocket", "body_name": "Cut"}),
          ("solid.cylinder", {"diameter": PUSH_D, "height": "push + 0.1 mm", "base": [0, 0, f"{floor} - push"], "operation": "join", "targets": ["Cut"], "name": "Push hole"}),
          ("solid.box", {"length": "pocket_d/2 + if(gt(mark; 0 mm); mark; -0.2 mm)", "width": NOTCH, "height": "pocket_h", "corner": [0, -NOTCH / 2, floor], "operation": "join", "targets": ["Cut"], "name": "Mark"})]
    cols = ["pocket_d", "pocket_h", "cover", "push"]
    c += [("config.column", {"param": k}) for k in cols]
    c += [("config.row", {"name": r["name"], "values": {f"param:{k}": f"{r[k]} mm" for k in cols}}) for r in rows]
    return c


def insert(p, name=None, **where):
    over = {k: f"{p[k]} mm" for k in ("cover", "push", "mark")}
    return ("component.insert_design", {"path": "part.sc", "configuration": p["name"], "name": name or p["name"], "parameters": over, **where})


def checks(hw, fits):
    rows = list(presets(hw, fits))
    for r in rows:
        steps = (r["cover"] / LAYER, (r["cover"] + r["pocket_h"]) / LAYER)
        if r["cover"] and any(abs(s - round(s)) > 1e-6 for s in steps):
            raise SystemExit(f"  FAIL  {r['name']}: cover or pause is not on a whole layer")
    every, want = [], {}
    for i, r in enumerate(rows):
        every.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], "translate": [i * 25, 0, 0]}))
        want["Cut" + (f" ({i + 1})" if i else "")] = sized(r)
    yield "every preset has the calculated size", every, want
    for r in rows:
        for i, end in enumerate(("low", "high")):
            p = {**r, **{k: x[i] for k, x in RANGES.items()}}
            yield f"{r['name']}: {end} end of every range", [insert(p)], {"Cut": sized(p)}

    bigger = copy.deepcopy(hw)                   # an example, not a magnet on hand
    bigger["magnets"] = [{"d": 10, "h": 2.7}]
    p = list(presets(bigger, fits))
    yield "another magnet in hardware/fasteners.yaml changes the pocket", commands(bigger, fits), {"Cut": sized(p[0])}
    assert abs(p[1]["pocket_h"] - 3.0) < 1e-9    # 2.7 + 0.2, up to whole layers

    for m, shut in zip(hw["magnets"], rows[1::2]):
        is_open, high = rows[rows.index(shut) - 1], 8.0
        host = lambda *cut: [("solid.box", {"length": 30, "width": 30, "height": high, "corner": [-15, -15, -high], "body_name": "Host"}), *cut, ("solid.combine", {"target": "Host", "tools": ["Cut"], "operation": "cut"})]
        d = shut["pocket_d"] - 0.01
        magnet = lambda top: ("solid.cylinder", {"diameter": d, "height": m["h"], "base": [0, 0, top - m["h"]], "operation": "new", "body_name": "Magnet"})
        rod = ("solid.cylinder", {"diameter": PUSH_D - 0.05, "height": high - is_open["pocket_h"], "base": [0, 0, -high], "operation": "new", "body_name": "Rod"})
        yield (f"{is_open['name']}: magnet lies {DEEP:g} below the surface, and a rod from behind reaches it",
               host(insert(is_open)) + [magnet(-DEEP), rod, ("inspect.interference", {})],
               {"Host": 30 * 30 * high - volume({**is_open, "push": high - is_open["pocket_h"]}), "Magnet": pi * d * d / 4 * m["h"], "Rod": pi * (PUSH_D - 0.05) ** 2 / 4 * (high - is_open["pocket_h"])})
        top = -shut["cover"]
        yield (f"{shut['name']}: magnet lies on the cover, below the top of the last layer before the pause",
               host(insert(shut)) + [magnet(top), ("inspect.interference", {})], {"Host": 30 * 30 * high - volume(shut), "Magnet": pi * d * d / 4 * m["h"]})
        slab = ("solid.box", {"length": 40, "width": 40, "height": shut["cover"], "corner": [-20, -20, top], "body_name": "Slab"})
        yield f"{shut['name']}: the cover is whole", host(insert({**shut, "mark": 1.0})) + [slab, ("solid.combine", {"target": "Host", "tools": ["Slab"], "operation": "intersect"})], {"Host": 30 * 30 * shut["cover"]}

    p = rows[0]
    two = [("solid.box", {"length": 40, "width": 30, "height": 20, "corner": [0, 0, 0], "body_name": "Host"}),
           insert({**p, "push": 6.0, "mark": 1.0}, "Top", translate=[28, 15, 20]), insert({**p, "push": 6.0}, "Side", translate=[0, 15, 10], axis=[0, 1, 0], angle="-90 deg"),
           ("solid.combine", {"target": "Host", "tools": ["Cut", "Cut (2)"], "operation": "cut"})]
    yield "two in one block, one on its side", two, {"Host": 40 * 30 * 20 - volume({**p, "push": 6.0, "mark": 1.0}) - volume({**p, "push": 6.0})}


def printable(hw, fits):
    """Test print: per magnet an open pocket facing up, with a mark, and a closed one whose cover lies on the bed."""
    rows = list(presets(hw, fits))
    pitch = max(r["pocket_d"] for r in rows) + 6
    high = layers(max(r["cover"] + r["pocket_h"] for r in rows) + 2)
    wide = pitch * 2
    c, v, tools = [("solid.box", {"length": wide, "width": pitch * len(hw["magnets"]), "height": high, "corner": [0, 0, 0], "body_name": "Magnet pocket test"})], wide * pitch * len(hw["magnets"]) * high, []
    for i, r in enumerate(rows):
        x, y = pitch * (i % 2 + 0.5), pitch * (i // 2 + 0.5)
        if r["cover"]:
            c.append(insert(r, translate=[x, y, 0], axis=[1, 0, 0], angle="180 deg"))
            v -= volume(r)
        else:
            c.append(insert({**r, "mark": 1.0}, translate=[x, y, high]))
            v -= volume({**r, "mark": 1.0, "push": high - r["pocket_h"]})
        tools.append("Cut" + (f" ({i + 1})" if i else ""))
    c.append(("solid.combine", {"target": "Magnet pocket test", "tools": tools, "operation": "cut"}))
    return c, {"Magnet pocket test": (v, (wide, pitch * len(hw["magnets"]), high))}


SECTION = "y=0,flip"


def assembled(hw, fits):
    """Two parts just before they meet, each with its magnet, cut through the middle: below an open pocket, above a closed one."""
    m, (is_open, shut) = hw["magnets"][0], list(presets(hw, fits))[:2]
    wide, high, apart = is_open["pocket_d"] + 12, 6.0, 4.0
    c = [("solid.box", {"length": wide, "width": wide, "height": high, "corner": [-wide / 2, -wide / 2, z], "body_name": n}) for n, z in (("Below", -high), ("Above", apart))]
    c += [insert({**is_open, "mark": 1.0}), insert({**shut, "mark": 1.0}, translate=[0, 0, apart], axis=[1, 0, 0], angle="180 deg"),
          ("solid.combine", {"target": "Below", "tools": ["Cut"], "operation": "cut"}), ("solid.combine", {"target": "Above", "tools": ["Cut (2)"], "operation": "cut"})]
    c += [("solid.cylinder", {"diameter": m["d"], "height": m["h"], "base": [0, 0, z], "operation": "new", "body_name": f"Magnet {i}"})
          for i, z in enumerate((-is_open["pocket_h"], apart + shut["cover"]), 1)]
    return c + [("inspect.interference", {})]


def cutaway(hw, fits):
    """Y of the cut through the first magnet's two pockets."""
    return (max(r["pocket_d"] for r in presets(hw, fits)) + 6) / 2
