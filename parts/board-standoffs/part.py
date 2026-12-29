"""Four posts for a circuit board, from its hole spacing. The insert holes come from heatset-boss.

There is one file per screw size, because a linked part's preset can't follow a parameter:
part.sc is M2.5, part-M2.sc is M2. Each post is a body of its own (Add1 to Add4, Cut1 to Cut4):
SolidCraft splits a body that is in separate pieces when the file is inserted. Board presets are only for boards whose maker's drawing was opened: see the card.
"""
import importlib.util
from math import pi
from pathlib import Path

import yaml

USES = ["heatset-boss"]
DEFAULT = "M2.5"
THREADS = ("M2.5", "M2")
SIZE = {"hole_x": 58.0, "hole_y": 49.0, "height": 6.0, "pad_d": 6.0}
RANGES = {"hole_x": (12.0, 200.0), "hole_y": (12.0, 200.0), "height": (4.0, 40.0), "pad_d": (5.5, 6.6)}
MIN_WALL = 1.8                                   # measured straight across. The bevelled rim at the top is thinner: calculated in the card
BOARD_T = (1.0, 1.6)                             # board thicknesses the screws must suit


def component(name):
    """A board's row, from its model in hardware/. Its first group of holes holds the posts."""
    spec = yaml.safe_load((Path(__file__).resolve().parents[2] / "hardware" / name / "spec.yaml").read_text())
    x, y, holes = spec["board"]["shape"]["x"], spec["board"]["shape"]["y"], spec["holes"][0]
    xs, ys = (sorted({at[i] for at in holes["at"]}) for i in (0, 1))
    return (float(x[1]), float(y[1])), xs[0], holes["d"], (float(xs[-1] - xs[0]), float(ys[-1] - ys[0]))


# Outline, distance from the lower left corner to its hole, hole diameter (None: not in the drawing), hole spacing
BOARDS = {"M2.5": {"Pi 4": ((85.0, 56.0), 3.5, 2.7, (58.0, 49.0)),
                   "Pi 5": component("pi-5"),
                   "Pi Zero 2 W": ((65.0, 30.0), 3.5, None, (58.0, 23.0))}}


def boss_part():
    spec = importlib.util.spec_from_file_location("boss", Path(__file__).parent.parent / "heatset-boss" / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def variants(hw):
    return THREADS


def screws(hw, thread, p, depth, boards=BOARD_T):
    """Lengths on hand that grip at least 3/4 of the insert and stay off the bottom of the hole, for every one of these board thicknesses."""
    lengths = [float(n) for s in hw["screws"]["sizes"] if s["thread"] == thread and not s.get("cone_angle") for n in s.get("lengths", [])]
    return [n for n in lengths if all(0.75 * p["len"] <= n - t <= depth for t in boards)]


def boss(hw, fits, thread):
    """The insert nearest 1.6 x the screw's diameter in length that a screw on hand suits. Returns its preset, hole depth and that hole's volume."""
    m = boss_part()
    rows = sorted((r for r in m.presets(hw, fits) if r["name"].startswith(thread + "x")), key=lambda r: abs(r["len"] - 1.6 * m.nominal(thread)))
    p = next(r for r in rows if screws(hw, thread, r, r["len"] + m.EXTRA))
    return p, p["len"] + m.EXTRA, m.volumes(p)["Cut"]


def corners(s):
    return [(sx * s["hole_x"] / 2, sy * s["hole_y"] / 2) for sx in (-1, 1) for sy in (-1, 1)]


def numbers(hw, fits, thread):
    """Hole, post and foot diameters, and hole depth."""
    p, depth, _ = boss(hw, fits, thread)
    d = p["od"] - p["undersize"]
    post = d + 2 * p["wall"]
    return d, post, post + 2 * boss_part().FOOT, depth


def four(body, copy=1):
    """The names of the four Add or Cut bodies, in the first or a later copy in a design."""
    return [f"{body}{i}" + (f" ({copy})" if copy > 1 else "") for i in range(1, 5)]


def volumes(hw, fits, thread, s):
    """Expected volumes of one Add and one Cut, worked out from plane geometry."""
    _, post, foot_d, _ = numbers(hw, fits, thread)
    foot, bevel = boss_part().FOOT, (post - s["pad_d"]) / 2
    cone = lambda d1, d2, t: pi * t * (d1 * d1 + d1 * d2 + d2 * d2) / 12
    one = cone(foot_d, post, foot) + pi * post * post / 4 * (s["height"] - foot - bevel) + cone(post, s["pad_d"], bevel)
    return {"Add": one, "Cut": boss(hw, fits, thread)[2]}


def commands(hw, fits, thread=DEFAULT):
    p, depth, _ = boss(hw, fits, thread)
    _, post, _, _ = numbers(hw, fits, thread)
    fit = ", ".join(f"{thread}x{n:g}" for n in screws(hw, thread, p, depth))
    notes = {"hole_x": "Hole spacing in X, centre to centre", "hole_y": "Hole spacing in Y, centre to centre",
             "height": f"Underside of the board above the mounting face. Insert: {p['name']}. Screws on hand for a {BOARD_T[0]:g} to {BOARD_T[1]:g} mm board: {fit}",
             "pad_d": "Diameter that touches the board"}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": f"{notes[k]}. Range {RANGES[k][0]:g} to {RANGES[k][1]:g}"}) for k, v in SIZE.items()]
    c += [("parameters.add", {"name": "post_d", "expression": f"{post} mm", "comment": "Post diameter, from the heatset-boss preset. Don't edit"}),
          ("parameters.add", {"name": "foot", "expression": f"{boss_part().FOOT} mm", "comment": "Flare at the bottom, as in heatset-boss"}),
          ("parameters.add", {"name": "bevel", "expression": "(post_d - pad_d)/2", "comment": "Worked out: 45 degree bevel at the top"})]
    signs = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
    for i, (sx, sy) in enumerate(signs, 1):
        at = lambda z: [f"{sx}*hole_x/2", f"{sy}*hole_y/2", z]
        body = four("Add")[i - 1]
        joined = {"operation": "join", "targets": [body]}
        c += [("solid.cylinder", {"diameter": "post_d", "height": "height - bevel", "base": at(0), "name": f"Post {i}", "operation": "new", "body_name": body}),
              ("solid.cone", {"diameter": "post_d + 2*foot", "top_diameter": "post_d", "height": "foot", "base": at(0), "name": f"Foot {i}", **joined}),
              ("solid.cone", {"diameter": "post_d", "top_diameter": "pad_d", "height": "bevel", "base": at("height - bevel"), "name": f"Bevel {i}", **joined})]
    for i, (sx, sy) in enumerate(signs, 1):
        c.append(("component.insert_design", {"path": "../heatset-boss/part.sc", "configuration": p["name"], "name": f"Insert hole {i}",
                  "matrix": [1, 0, 0, f"{sx}*hole_x/2", 0, 1, 0, f"{sy}*hole_y/2", 0, 0, 1, f"height - {depth} mm"]}))
    # SolidCraft pins the first linked part in place; unpinned, it follows the spacing like the others.
    c.append(("occurrence.ground", {"occurrence": "Insert hole 1:1", "grounded": False}))
    linked = lambda body: [body] + [f"{body} ({i})" for i in range(2, 5)]
    c.append(("solid.remove", {"bodies": linked("Add"), "name": "Own posts replace the linked ones"}))
    c += [("body.rename", {"body": a, "name": b}) for a, b in zip(linked("Cut"), four("Cut"))]
    rows = BOARDS.get(thread, {})
    if rows:
        c += [("config.column", {"param": k}) for k in ("hole_x", "hole_y")]
        c += [("config.row", {"name": n, "values": {"param:hole_x": f"{b[3][0]} mm", "param:hole_y": f"{b[3][1]} mm"}}) for n, b in rows.items()]
    return c


def insert(thread, s=None, **more):
    over = {"parameters": {k: f"{v} mm" for k, v in s.items()}} if s else {}
    return ("component.insert_design", {"path": "part.sc" if thread == DEFAULT else f"part-{thread}.sc", **over, **more})


def drill():
    """Cut each post with its own hole."""
    return [("solid.combine", {"target": a, "tools": [b], "operation": "cut"}) for a, b in zip(four("Add"), four("Cut"))]


def gauge(hw, fits, thread, s, step):
    """Posts with their holes cut, a plate with four holes that only just clear them, and four pins that only just
    fit in the holes, all at positions calculated here. Any post or hole out of place by more than 0.01 overlaps."""
    d, _, foot_d, depth = numbers(hw, fits, thread)
    h, low = s["height"], max(0.0, s["height"] - depth) + 0.01
    L, W, big, pin = s["hole_x"] + 20, s["hole_y"] + 20, foot_d + 0.02, d - 0.02
    c = [step, *drill(),
         ("solid.box", {"length": L, "width": W, "height": h, "corner": [-L / 2, -W / 2, 0], "operation": "new", "body_name": "Gauge"})]
    v = volumes(hw, fits, thread, s)
    want = {**dict.fromkeys(four("Add"), v["Add"] - (v["Cut"] - pi * d * d / 4 * max(0.0, depth - h))), "Gauge": (L * W - pi * big * big) * h}
    for i, (x, y) in enumerate(corners(s), 1):
        c += [("solid.cylinder", {"diameter": big, "height": h, "base": [x, y, 0], "operation": "cut", "targets": ["Gauge"]}),
              ("solid.cylinder", {"diameter": pin, "height": h - low, "base": [x, y, low], "operation": "new", "body_name": f"Pin {i}"})]
        want[f"Pin {i}"] = pi * pin * pin / 4 * (h - low)
    return c + [("inspect.interference", {})], want


def with_board(hw, fits, thread, name):
    """A mock board, placed by its outline as in the card, lies on the posts with its screws in."""
    (l, w), edge, hole, (x, y) = BOARDS[thread][name]
    s, t, hole = {**SIZE, "hole_x": x, "hole_y": y}, BOARD_T[1], hole or 2.7
    p, depth, _ = boss(hw, fits, thread)
    n, h, m = screws(hw, thread, p, depth)[0], s["height"], boss_part().nominal(thread)
    screw = next(r for r in hw["screws"]["sizes"] if r["thread"] == thread)
    v = volumes(hw, fits, thread, s)
    c = [insert(thread, configuration=name), *drill(),
         ("solid.box", {"length": l, "width": w, "height": t, "corner": [-x / 2 - edge, -y / 2 - edge, h], "operation": "new", "body_name": "Board"})]
    want = {**dict.fromkeys(four("Add"), v["Add"] - v["Cut"]), "Board": (l * w - pi * hole * hole) * t}
    for i, (px, py) in enumerate(corners(s), 1):
        c += [("solid.cylinder", {"diameter": hole, "height": t, "base": [px, py, h], "operation": "cut", "targets": ["Board"]}),
              ("solid.cylinder", {"diameter": m, "height": n, "base": [px, py, h + t - n], "operation": "new", "body_name": f"Screw {i}"}),
              ("solid.cylinder", {"diameter": screw["head_d"], "height": screw["head_h"], "base": [px, py, h + t], "operation": "join", "targets": [f"Screw {i}"]})]
        want[f"Screw {i}"] = pi * m * m / 4 * n + pi * screw["head_d"] ** 2 / 4 * screw["head_h"]
    return c + [("inspect.interference", {})], want


def checks(hw, fits):
    low, high = ({k: x[i] for k, x in RANGES.items()} for i in (0, 1))
    for t in THREADS:
        p, depth, _ = boss(hw, fits, t)
        d, post, foot_d, _ = numbers(hw, fits, t)
        per = ", ".join(f"{b:g} mm board: " + "/".join(f"{t}x{n:g}" for n in screws(hw, t, p, depth, [b])) for b in BOARD_T)
        for what, s in [(f"default (insert {p['name']}; {per})", SIZE), ("low end of every range", low), ("high end of every range", high),
                        ("narrow and long, tall", {**high, "hole_x": 12.0, "pad_d": 5.5}), ("wide and short, low", {**low, "hole_x": 200.0, "pad_d": 6.6})]:
            v, mouth = volumes(hw, fits, t, s), d + 2 * boss_part().LEAD
            yield f"{t}: {what}", [insert(t, s)], {**dict.fromkeys(four("Add"), (v["Add"], (foot_d, foot_d, s["height"]))), **dict.fromkeys(four("Cut"), (v["Cut"], (mouth, mouth, depth)))}
            c, want = gauge(hw, fits, t, s, insert(t, s))
            yield f"{t}: posts and holes in place, {what.split(' (')[0]}", c, want
        for name in BOARDS.get(t, {}):
            yield f"{t}: {name} lies on its posts with its screws in", *with_board(hw, fits, t, name)

    # In use: twice on one floor, the second turned 90 degrees, joined and cut. The posts are lower than the hole is deep.
    s, floor = {**SIZE, "hole_y": 23.0, "height": 4.0}, 2.4
    d, _, _, depth = numbers(hw, fits, DEFAULT)
    v = volumes(hw, fits, DEFAULT, s)
    use = [("solid.box", {"length": 130, "width": 80, "height": floor, "corner": [0, 0, 0], "body_name": "Floor"}),
           insert(DEFAULT, s, name="A", translate=[40, 40, floor]), insert(DEFAULT, s, name="B", translate=[100, 40, floor], axis=[0, 0, 1], angle="90 deg"),
           ("solid.combine", {"target": "Floor", "tools": four("Add") + four("Add", 2), "operation": "join"}),
           ("solid.combine", {"target": "Floor", "tools": four("Cut") + four("Cut", 2), "operation": "cut"})]
    yield "twice on a 2.4 floor, once turned", use, {"Floor": (130 * 80 * floor + 8 * v["Add"] - 8 * v["Cut"], (130, 80, floor + 4))}
    side = [("solid.box", {"length": 10, "width": 80, "height": 80, "corner": [-10, -40, -40], "body_name": "Wall"}),
            insert(DEFAULT, axis=[0, 1, 0], angle="90 deg"),
            ("solid.combine", {"target": "Wall", "tools": four("Add"), "operation": "join"}), ("solid.combine", {"target": "Wall", "tools": four("Cut"), "operation": "cut"})]
    v = volumes(hw, fits, DEFAULT, SIZE)
    yield "on a wall", side, {"Wall": (10 * 80 * 80 + 4 * v["Add"] - 4 * v["Cut"], (16, 80, 80))}


def printable(hw, fits):
    """The default posts on a floor the size of the board."""
    v, t = volumes(hw, fits, DEFAULT, SIZE), 2.0
    (l, w), edge, _, (x, y) = BOARDS[DEFAULT]["Pi 4"]
    grow = 2.0                                   # so the feet stay on the floor
    c = [("solid.box", {"length": l + 2 * grow, "width": w + 2 * grow, "height": t, "corner": [-x / 2 - edge - grow, -y / 2 - edge - grow, 0], "body_name": "Floor"}),
         insert(DEFAULT, translate=[0, 0, t]),
         ("solid.combine", {"target": "Floor", "tools": four("Add"), "operation": "join"}),
         ("solid.combine", {"target": "Floor", "tools": four("Cut"), "operation": "cut"})]
    return c, {"Floor": (l + 2 * grow) * (w + 2 * grow) * t + 4 * v["Add"] - 4 * v["Cut"]}


def assembled(hw, fits):
    """The Pi 4 of the test print on its posts, with a floor under them."""
    (l, w), edge, _, (x, y) = BOARDS[DEFAULT]["Pi 4"]
    return with_board(hw, fits, DEFAULT, "Pi 4")[0] + [("solid.box", {"length": l + 10, "width": w + 10, "height": 2, "corner": [-x / 2 - edge - 5, -y / 2 - edge - 5, -2], "operation": "new", "body_name": "Floor"})]
