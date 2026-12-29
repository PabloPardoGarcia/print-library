"""Heat-set insert boss: Add and Cut bodies, with one preset per insert in hardware/fasteners.yaml."""
from math import pi

EXTRA, LEAD, FOOT = 1.5, 0.4, 1.0
RANGES = {"undersize": (0.2, 0.8), "wall": (1.8, 6.0), "extra": (0.5, 4.0), "lead": (0.2, 0.6), "foot": (0.2, 3.0), "height": (4.0, 60.0)}
MIN_WALL = 1.6                                   # at the mouth, where the chamfer thins the wall


def wall_for(od):
    return 2.0 if od < 4 else 2.4 if od < 6.5 else 3.0


def presets(hw, fits):
    for s in hw["heatset_inserts"]["sizes"]:
        for length in s["lengths"]:
            yield {"name": f"{s['thread']}x{length}", "od": s["od"], "len": float(length),
                   "undersize": fits["heatset_undersize"][s["thread"]]["value"], "wall": wall_for(s["od"])}


def volumes(p):
    """Expected volume of Add and Cut, worked out independently of the CAD."""
    d = p["od"] - p["undersize"]
    deep, lead, foot = p["len"] + p.get("extra", EXTRA), p.get("lead", LEAD), p.get("foot", FOOT)
    h = p.get("height", deep)
    b = d + 2 * p["wall"]
    cone = lambda r1, r2, t: pi * t * (r1 * r1 + r1 * r2 + r2 * r2) / 3
    add = pi * b * b / 4 * h + cone(b / 2 + foot, b / 2, foot) - pi * b * b / 4 * foot
    cut = pi * d * d / 4 * deep + cone(d / 2, d / 2 + lead, lead) - pi * d * d / 4 * lead
    return {"Add": add, "Cut": cut}


def commands(hw, fits):
    rows = list(presets(hw, fits))
    first = next(r for r in rows if r["name"] == "M3x5")
    c = []
    rng = lambda k: " Range {:g} to {:g}".format(*RANGES[k]) if k in RANGES else ""
    for name, expr, note in [
        ("insert_od", f"{first['od']} mm", "Insert outer diameter. Set by the preset"),
        ("insert_len", f"{first['len']} mm", "Insert length. Set by the preset"),
        ("undersize", f"{first['undersize']} mm", "How much smaller than the insert the hole is. From fits.yaml"),
        ("wall", f"{first['wall']} mm", "Plastic around the hole"),
        ("extra", f"{EXTRA} mm", "Hole depth below the insert, for melted plastic and the screw tip"),
        ("lead", f"{LEAD} mm", "Chamfer at the mouth, so the insert starts straight"),
        ("foot", f"{FOOT} mm", "45 degree flare where the post meets the part"),
        ("hole_d", "insert_od - undersize", "Worked out: hole diameter"),
        ("depth", "insert_len + extra", "Worked out: hole depth"),
        ("height", "depth", "Post height above the mounting face. May be more or less than depth"),
    ]:
        c.append(("parameters.add", {"name": name, "expression": expr, "comment": note + rng(name)}))
    b = "hole_d + 2*wall"
    c += [
        ("solid.cylinder", {"diameter": b, "height": "height", "base": [0, 0, 0], "operation": "new", "name": "Post", "body_name": "Add"}),
        ("solid.cone", {"diameter": f"{b} + 2*foot", "top_diameter": b, "height": "foot", "base": [0, 0, 0], "operation": "join", "targets": ["Add"], "name": "Foot"}),
        ("solid.cylinder", {"diameter": "hole_d", "height": "depth", "base": [0, 0, "height - depth"], "operation": "new", "name": "Hole", "body_name": "Cut"}),
        ("solid.cone", {"diameter": "hole_d", "top_diameter": "hole_d + 2*lead", "height": "lead", "base": [0, 0, "height - lead"], "operation": "join", "targets": ["Cut"], "name": "Mouth"}),
    ]
    cols = {"insert_od": "od", "insert_len": "len", "undersize": "undersize", "wall": "wall"}
    c += [("config.column", {"param": k}) for k in cols]
    for r in rows:
        c.append(("config.row", {"name": r["name"], "values": {f"param:{k}": f"{r[v]} mm" for k, v in cols.items()}}))
    return c


def checks(hw, fits):
    """(name, commands, expected {body: volume}) run against the saved part.sc."""
    rows = list(presets(hw, fits))
    every, want = [], {}
    for i, r in enumerate(rows):
        every.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], "translate": [i * 25, 0, 0]}))
        tail = f" ({i + 1})" if i else ""
        want.update({k + tail: v for k, v in volumes(r).items()})
    yield "every preset has the calculated size", every, want

    m3 = next(r for r in rows if r["name"] == "M3x5")
    v, h = volumes(m3), m3["len"] + EXTRA
    # Sunk by its own height, the post disappears into the part and only the hole is left.
    flush = [("solid.box", {"length": 30, "width": 30, "height": 12, "corner": [-15, -15, 0], "body_name": "Host"}),
             ("component.insert_design", {"path": "part.sc", "configuration": "M3x5", "translate": [0, 0, 12 - h]}),
             ("solid.combine", {"target": "Host", "tools": ["Add"], "operation": "join"}),
             ("solid.combine", {"target": "Host", "tools": ["Cut"], "operation": "cut"})]
    yield "flush use leaves only a hole", flush, {"Host": 30 * 30 * 12 - v["Cut"]}

    looser = dict(m3, undersize=0.2)
    over = [("component.insert_design", {"path": "part.sc", "configuration": "M3x5", "parameters": {"undersize": "0.2 mm"}})]
    yield "a parameter can be changed on top of a preset", over, volumes(looser)

    small, large = min(rows, key=lambda r: (r["od"], r["len"])), max(rows, key=lambda r: (r["od"], r["len"]))
    for r in (small, m3, large):
        for i, end in enumerate(("low", "high")):
            p = {k: x[i] for k, x in RANGES.items()}
            over = {k: f"{x} mm" for k, x in p.items()}
            p = {**r, **p}
            v, d = volumes(p), p["od"] - p["undersize"]
            post, mouth = d + 2 * p["wall"] + 2 * p["foot"], d + 2 * p["lead"]
            yield (f"{r['name']}: {end} end of every range", [("component.insert_design", {"path": "part.sc", "configuration": r["name"], "parameters": over})],
                   {"Add": (v["Add"], (post, post, p["height"])), "Cut": (v["Cut"], (mouth, mouth, p["len"] + p["extra"]))})


def nominal(thread):
    return float(thread[1:]) if thread[0] == "M" else {"1/4-20": 6.35}[thread]


def insert_for(hw, thread):
    """The insert to use by default for a screw: the length nearest 1.6 x its diameter. None if there is none."""
    for s in hw["heatset_inserts"]["sizes"]:
        if s["thread"] == thread:
            return f"{thread}x{min(s['lengths'], key=lambda n: abs(float(n) - 1.6 * nominal(thread)))}"


def printable(hw, fits):
    """Test print: a small plate with a post for each insert that has matching screws on hand."""
    rows = {r["name"]: r for r in presets(hw, fits)}
    use = [rows[n] for n in (insert_for(hw, s["thread"]) for s in {s["thread"]: s for s in hw["screws"]["sizes"]}.values()) if n]
    pitch = max(r["od"] - r["undersize"] + 2 * r["wall"] + 2 * FOOT for r in use) + 5
    c = [("solid.box", {"length": pitch * len(use), "width": pitch, "height": 3, "corner": [0, 0, 0], "body_name": "Boss test"})]
    total = pitch * len(use) * pitch * 3
    for i, r in enumerate(use):
        c.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], "translate": [pitch * (i + 0.5), pitch / 2, 3]}))
        v = volumes(r)
        total += v["Add"] - v["Cut"]
    names = [f" ({i + 1})" if i else "" for i in range(len(use))]
    c.append(("solid.combine", {"target": "Boss test", "tools": ["Add" + n for n in names], "operation": "join"}))
    c.append(("solid.combine", {"target": "Boss test", "tools": ["Cut" + n for n in names], "operation": "cut"}))
    return c, {"Boss test": total}


def cutaway(hw, fits):
    """Y of the cut through the holes, for the second picture."""
    use = {s["thread"] for s in hw["screws"]["sizes"]}
    return (max(r["od"] - r["undersize"] + 2 * r["wall"] + 2 * FOOT for r in presets(hw, fits) if r["name"] in {insert_for(hw, t) for t in use}) + 5) / 2


SECTION = "y=0,flip"


def assembled(hw, fits):
    """A post with its insert, and a part held on it by a screw, cut through the middle."""
    t, held = "M3", 3.0
    p = next(r for r in presets(hw, fits) if r["name"] == insert_for(hw, t))
    s, d, top = next(r for r in hw["screws"]["sizes"] if r["thread"] == t and not r.get("cone_angle")), nominal(t), p["len"] + EXTRA
    long = max(n for n in map(float, s["lengths"]) if n <= held + p["len"] + EXTRA)
    return [("solid.box", {"length": 24, "width": 16, "height": 3, "corner": [-12, -8, -3], "body_name": "Part"}),
            ("component.insert_design", {"path": "part.sc", "configuration": p["name"], "name": "Boss"}),
            ("solid.combine", {"target": "Part", "tools": ["Add"], "operation": "join"}),
            ("solid.combine", {"target": "Part", "tools": ["Cut"], "operation": "cut"}),
            ("solid.cylinder", {"diameter": p["od"] - p["undersize"], "height": p["len"], "base": [0, 0, top - p["len"]], "operation": "new", "body_name": "Insert"}),
            ("solid.cylinder", {"diameter": d, "height": p["len"], "base": [0, 0, top - p["len"]], "operation": "cut", "targets": ["Insert"]}),
            ("solid.box", {"length": 24, "width": 16, "height": held, "corner": [-12, -8, top], "body_name": "Held"}),
            ("solid.cylinder", {"diameter": fits["screw_clearance_d"][t]["value"], "height": held, "base": [0, 0, top], "operation": "cut", "targets": ["Held"]}),
            ("solid.cylinder", {"diameter": d, "height": long, "base": [0, 0, top + held - long], "operation": "new", "body_name": "Screw"}),
            ("solid.cylinder", {"diameter": s["head_d"], "height": s["head_h"], "base": [0, 0, top + held], "operation": "join", "targets": ["Screw"]}),
            ("inspect.interference", {})]


def loads(hw, fits):
    """For tools/strength.py: a tall post pushed sideways.

    A straight pull is left out on purpose. It gives 105 kg for M3x5, at the hole's wall, just where the insert sits: it would tear loose there in a way
    that isn't simulated, so a "safe limit" would mislead."""
    p, tall, plate = next(r for r in presets(hw, fits) if r["name"] == insert_for(hw, "M3")), 20.0, 3.0
    r = (p["od"] - p["undersize"]) / 2
    post = lambda over: [("solid.box", {"length": 24, "width": 24, "height": plate, "corner": [-12, -12, -plate], "body_name": "Part"}),
                         ("component.insert_design", {"path": "part.sc", "configuration": p["name"], "parameters": over}),
                         ("solid.combine", {"target": "Part", "tools": ["Add"], "operation": "join"}), ("solid.combine", {"target": "Part", "tools": ["Cut"], "operation": "cut"})]
    in_hole = lambda x, y, z, c, top: (z > top - p["len"]) & (z < top - LEAD) & ((x * x + y * y) ** 0.5 < r + 0.05) & (abs(c) < 0.1)
    loose = "**Not simulated: the insert tearing loose or turning,** which may well come first. "
    ways = {"post upright": (0, 0, 1), "post lying down": (0, 1, 0)}
    held = lambda x, y, z, a, b, c: z < -plate + 0.01
    return [{"name": f"Sideways on an {p['name']} post {tall:g} mm high", "note": f"The held part pushes the screw sideways at the top of a post with `height` {tall:g}. The part is held under its {plate:g} mm floor. A post twice as high holds about half. " + loose,
             "commands": post({"height": f"{tall} mm"}), "force": (1, 0, 0), "up": ways, "held": held, "push": lambda x, y, z, a, b, c: in_hole(x, y, z, c, tall) & (a < -0.3), "look": (-0.4, -1, 0.5)}]
