"""Rectangular box with a flat lid, four screws into heat-set inserts. Made from heatset-boss and screw-hole.

There is one file per screw size on hand, because a linked part's preset can't follow a parameter:
part.sc is M3, the others are part-<thread>.sc. part-lip-test is a small print that settles the lip's gap.

The lip is four straight ribs under the lid, one along each wall, that stop before the corner columns. So it never
enters a corner, and corner_r can't reach it. Each rib starts halfway up the lid: with lip = 0 it lies inside the
lid and adds nothing.
"""
import importlib.util
from math import pi, sqrt
from pathlib import Path

USES = ["heatset-boss", "screw-hole"]
DEFAULT = "M3"
MIN_WALL = 2.0                                   # beside the insert holes' chamfer
SIZE = {"inner_l": 60.0, "inner_w": 40.0, "inner_h": 25.0, "wall": 2.4, "lid_t": 3.0, "corner_r": 4.0,
        "lip": 2.0, "lip_t": 2.4, "lip_lead": 0.4}                # and lip_gap, from fits.yaml
RANGES = {"inner_l": (25.0, 240.0), "inner_w": (25.0, 240.0), "inner_h": (8.0, 200.0), "wall": (1.8, 3.5), "lid_t": (2.0, 6.0), "corner_r": (3.0, 6.0),
          "lip": (0.0, 5.0), "lip_t": (1.2, 3.5), "lip_gap": (0.05, 0.3), "lip_lead": (0.2, 0.8)}
WARNINGS = {"Lid lip": "with lip = 0 the ribs lie inside the lid and add nothing, which is what 0 means"}   # the volume check sees a lip that is missing otherwise
MERGE = 0.5                                      # how far the corner columns reach into the walls
LIP_END = 0.4                                    # extra gap at the ribs' ends, so the walls position the lid and not the columns
LIP_MIN = 0.2                                    # shortest rib: only wide columns in the smallest box (an M5 screw, say) come to this
TEST, TEST_GAPS = "lip-test", (0.1, 0.15, 0.2)   # one small frame of corners, and a lid for each gap
TEST_SIZE = {"inner_l": 25.0, "inner_w": 25.0, "inner_h": 8.0, "lid_t": 2.0}
TEST_H = 5.0                                     # height of the test's frame, which has no floor


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def defaults(fits):
    return {**SIZE, "lip_gap": fits["lid_lip_gap"]["screw-box"]["value"]}


def variants(hw):
    return threads(hw) + [TEST]


def threads(hw):
    """Threads that have an insert and a screw that is flat under its head: the lid's holes are plain."""
    return [t for t in dict.fromkeys(s["thread"] for s in hw["screws"]["sizes"] if not s.get("cone_angle")) if other("heatset-boss").insert_for(hw, t)]


def screws_that_fit(hw, fits, thread, lid_t):
    """Lengths on hand that grip at least 3/4 of the insert without hitting the bottom of the hole."""
    p, depth, _ = boss(hw, fits, thread)
    on_hand = [(n, s.get("head", "socket")) for s in hw["screws"]["sizes"] if s["thread"] == thread and not s.get("cone_angle") for n in s.get("lengths", [])]
    return [f"{thread}x{n}" + (f" {head}" if head != "socket" else "") for n, head in on_hand if 0.75 * p["len"] <= float(n) - lid_t <= depth]


def boss(hw, fits, thread):
    m = other("heatset-boss")
    p = next(r for r in m.presets(hw, fits) if r["name"] == m.insert_for(hw, thread))
    return p, p["len"] + m.EXTRA, m.volumes(p)["Cut"]


def corners():
    return [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]


def rounded(l, w, r):
    return l * w - (4 - pi) * r * r


def rib(s, p):
    """Cross-section of the lip below the lid, and the length of the ribs across X and across Y."""
    c = min(s["lip"], s["lip_lead"])
    long = [max(s[k] - 2 * (post(p) - MERGE + s["lip_gap"] + LIP_END), LIP_MIN) for k in ("inner_w", "inner_l")]
    return s["lip"] * s["lip_t"] - c * (s["lip_lead"] - c / 2), long


def post(p):
    return p["od"] - p["undersize"] + 2 * p["wall"]


def roomy(s, p):
    """s with an inside at least as long and wide as two corner columns side by side: 25 is too small for M6 and larger."""
    least = 2 * (post(p) - MERGE) + 1
    return {**s, "inner_l": max(s["inner_l"], least), "inner_w": max(s["inner_w"], least)}


def lip_volume(s, p):
    area, long = rib(s, p)
    return 2 * area * sum(long)


def ring(s, p):
    """Outer and inner area of the box in plan, and the area one corner column adds inside the walls."""
    ri = s["corner_r"] - s["wall"]
    R = post(p) / 2
    a, n, column = R - MERGE, 40000, 0.0         # column, in strips
    dy = (a + R) / n
    for i in range(n):
        y = (i + 0.5) * dy
        half = sqrt(max(0.0, R * R - (y - a) ** 2))
        start = ri - sqrt(ri * ri - (ri - y) ** 2) if y < ri else 0.0
        column += (a + half - (start if y < a else max(0.0, a - half))) * dy
    return rounded(s["inner_l"] + 2 * s["wall"], s["inner_w"] + 2 * s["wall"], s["corner_r"]), rounded(s["inner_l"], s["inner_w"], ri), column


def expected(hw, fits, s, thread=DEFAULT):
    """Volumes worked out from plane geometry, independent of the CAD."""
    p, _, hole = boss(hw, fits, thread)
    outer, inner, column = ring(s, p)
    c = next(r for r in other("screw-hole").presets(hw, fits) if r["name"] == f"{thread} surface")
    lead, c = other("screw-hole").lead_volume(c["clear_d"], c["lead"]), c["clear_d"]
    return {"Box": outer * s["wall"] + (outer - inner + 4 * column) * s["inner_h"] - 4 * hole,
            "Lid": (outer - 4 * pi * c * c / 4) * s["lid_t"] - 4 * lead + lip_volume(s, p)}


def sizes(hw, fits, thread, s):
    """The parameters, with s as their values."""
    p = boss(hw, fits, thread)[0]
    fit = ", ".join(screws_that_fit(hw, fits, thread, SIZE["lid_t"])) or "none"
    notes = {"inner_l": "Inside length (X)", "inner_w": "Inside width (Y)", "inner_h": "Inside height",
             "wall": "Wall and floor thickness", "lid_t": f"Lid thickness. Insert: {p['name']}. Screws on hand that fit a {SIZE['lid_t']:g} mm lid: {fit}", "corner_r": "Outside corner radius. Must be more than wall and less than 3.4 x (wall - 0.5)",
             "lip": "How far the lid's lip reaches into the box. 0 = flat lid without a lip", "lip_t": "Lip thickness",
             "lip_gap": "Lip to wall, each side. From fits.yaml. Must be less than the play left at the screws: 0.3 each side as drawn (0.4 for M2.5), less in print", "lip_lead": "Chamfer that guides the lip in"}
    rng = lambda k: " Range {:g} to {:g}".format(*RANGES[k])
    c = [("parameters.add", {"name": k, "expression": f"{s[k]} mm", "comment": notes[k] + "." * (notes[k][-1] != ".") + rng(k)}) for k in notes]
    return c + [("parameters.add", {"name": k, "expression": e, "comment": note}) for k, e, note in [
        ("post_d", f"{post(p)} mm", "Corner column diameter, from the heatset-boss preset"),
        ("inset", f"post_d/2 - {MERGE} mm", "Worked out: screw axis to inside wall"),
        ("outer_l", "inner_l + 2*wall", "Worked out"),
        ("outer_w", "inner_w + 2*wall", "Worked out"),
        ("rim", "wall + inner_h", "Worked out: height of the box without its lid")]]


def outside(s):
    return s["inner_l"] + 2 * s["wall"], s["inner_w"] + 2 * s["wall"], s["wall"] + s["inner_h"]


def box(s):
    """The body Box: walls, floor and corner columns, without the insert holes."""
    L, W, rim = outside(s)
    c = [("solid.box", {"length": "outer_l", "width": "outer_w", "height": "rim", "corner": ["-outer_l/2", "-outer_w/2", 0], "operation": "new", "name": "Body", "body_name": "Box"}),
         ("solid.fillet", {"edges": [[sx * L / 2, sy * W / 2, rim / 2] for sx, sy in corners()], "radius": "corner_r", "body": "Box", "name": "Box corners"}),
         ("solid.shell", {"faces": [[0, 0, rim]], "thickness": "wall", "body": "Box", "name": "Hollow"})]
    for sx, sy in corners():
        x = "inner_l/2 - inset" if sx > 0 else f"-inner_l/2 - {MERGE} mm"
        y = "inner_w/2 - inset" if sy > 0 else f"-inner_w/2 - {MERGE} mm"
        at = [f"{sx}*(inner_l/2 - inset)", f"{sy}*(inner_w/2 - inset)", "wall"]
        c += [("solid.box", {"length": f"inset + {MERGE} mm", "width": f"inset + {MERGE} mm", "height": "inner_h", "corner": [x, y, "wall"], "operation": "join", "targets": ["Box"], "name": f"Fill {sx} {sy}"}),
              ("solid.cylinder", {"diameter": "post_d", "height": "inner_h", "base": at, "operation": "join", "targets": ["Box"], "name": f"Column {sx} {sy}"})]
    return c


def lid(s, name="Lid", gap="lip_gap"):
    """A lid in place on the box, with its lip but without screw holes."""
    L, W, rim = outside(s)
    c = [("solid.box", {"length": "outer_l", "width": "outer_w", "height": "lid_t", "corner": ["-outer_l/2", "-outer_w/2", "rim"], "operation": "new", "name": f"{name} plate", "body_name": name}),
         ("solid.fillet", {"edges": [[sx * L / 2, sy * W / 2, rim + s["lid_t"] / 2] for sx, sy in corners()], "radius": "corner_r", "body": name, "name": f"{name} corners"})]
    ribs = []
    for across, along, axis in (("inner_l", "inner_w", 0), ("inner_w", "inner_l", 1)):
        for side in (-1, 1):
            n = f"{name} lip {'xy'[axis]}{'+' if side > 0 else '-'}"
            long = f"max({along} - 2*(post_d - {MERGE} mm + {gap} + {LIP_END} mm), {LIP_MIN} mm)"
            start = f"{across}/2 - {gap} - lip_t" if side > 0 else f"-{across}/2 + {gap}"
            at, dims = [start, f"-{long}/2"], ["lip_t", long]
            edge = [side * (s[across] / 2 - s["lip_gap"]), 0]
            if axis:
                at, dims, edge = at[::-1], dims[::-1], edge[::-1]
            c += [("solid.box", {"length": dims[0], "width": dims[1], "height": "lip + lid_t/2", "corner": [*at, "rim - lip"], "operation": "new", "name": n, "body_name": n}),
                  ("solid.chamfer", {"edges": [[*edge, rim - s["lip"]]], "distance": "lip_lead", "body": n, "name": f"{n} lead-in"})]
            ribs.append(n)
    return c + [("solid.combine", {"target": name, "tools": ribs, "operation": "join", "name": f"{name} lip"})]


def commands(hw, fits, thread=DEFAULT):
    if thread == TEST:
        return lip_test(hw, fits)
    p, depth, _ = boss(hw, fits, thread)
    s = defaults(fits)
    c = sizes(hw, fits, thread, s) + box(s) + lid(s)
    # All inserts first, so the bodies' numbers are known: Cut to Cut (4) are the bosses, Cut (5) to (8) the lid's holes.
    for path, preset, name, z in [("../heatset-boss/part.sc", p["name"], "Insert hole", f"rim - {depth} mm"),
                                  ("../screw-hole/part.sc", f"{thread} surface", "Lid hole", "rim + lid_t")]:
        for i, (sx, sy) in enumerate(corners()):
            c.append(("component.insert_design", {"path": path, "configuration": preset, "name": f"{name} {i + 1}",
                      "matrix": [1, 0, 0, f"{sx}*(inner_l/2 - inset)", 0, 1, 0, f"{sy}*(inner_w/2 - inset)", 0, 0, 1, z]}))
    # SolidCraft pins the first linked part in place; unpinned, it follows the box's size like the others.
    c.append(("occurrence.ground", {"occurrence": "Insert hole 1:1", "grounded": False}))
    n = lambda b, i: b if i == 1 else f"{b} ({i})"
    c += [("solid.remove", {"bodies": [n("Add", i) for i in range(1, 5)], "name": "Columns replace the posts"}),
          ("solid.combine", {"target": "Box", "tools": [n("Cut", i) for i in range(1, 5)], "operation": "cut", "name": "Insert holes"}),
          ("solid.combine", {"target": "Lid", "tools": [n("Cut", i) for i in range(5, 9)], "operation": "cut", "name": "Lid holes"})]
    return c


def flipped(s, name="Lid", x=0.0, y=0.0):
    """Lay a lid from its place on the box onto the bed, outside face down."""
    rim = outside(s)[2]
    return [("solid.move", {"bodies": [name], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg", "name": f"Turn {name}"}),
            ("solid.move", {"bodies": [name], "translate": [x, y, rim + s["lid_t"]], "name": f"Lay down {name}"})]


def lip_test(hw, fits, labels=True):
    """The corners of the smallest box as a low frame without a floor, and a lid without holes for each gap."""
    s = {**defaults(fits), **TEST_SIZE}
    L, W, rim = outside(s)
    c = sizes(hw, fits, DEFAULT, s) + box(s)
    c += [("solid.box", {"length": 2 * L, "width": 2 * W, "height": rim - TEST_H, "corner": [-L, -W, 0], "operation": "cut", "targets": ["Box"], "name": "Only the rim"}),
          ("solid.move", {"bodies": ["Box"], "translate": [0, 0, TEST_H - rim], "name": "Onto the bed"})]
    for i, gap in enumerate(TEST_GAPS):
        name = f"Lid {gap:g}"
        c += lid({**s, "lip_gap": gap}, name, f"{gap} mm")
        c += flipped(s, name, *[(L + 5, 0), (0, W + 5), (L + 5, W + 5)][i])
        if labels:
            x, y = [(L + 5, 0), (0, W + 5), (L + 5, W + 5)][i]
            c += [("sketch.create", {"plane": "XY", "offset": s["lid_t"], "name": f"Label {gap:g}"}),
                  ("sketch.text", {"text": f"{gap:g}", "at": [x, y], "height": 5, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
                  ("sketch.finish", {}),
                  ("solid.extrude", {"sketch": f"Label {gap:g}", "distance": -0.6, "operation": "cut", "targets": [name], "name": f"Engrave {gap:g}"})]
    return c


def sized(hw, fits, s, t):
    """Expected volumes with the outside sizes."""
    x, y, z = outside(s)
    v = expected(hw, fits, s, t)
    return {"Box": (v["Box"], (x, y, z)), "Lid": (v["Lid"], (x, y, s["lid_t"] + s["lip"]))}


def change(new, old):
    return [("parameters.change", {"name": k, "expression": f"{v} mm"}) for k, v in new.items() if v != old[k]]


def checks(hw, fits):
    d = defaults(fits)
    low, high = ({k: x[i] for k, x in RANGES.items()} for i in (0, 1))
    new = {**d, "inner_l": 95.0, "inner_w": 52.0, "inner_h": 14.0, "wall": 2.0, "lid_t": 2.5, "lip": 3.0, "lip_t": 2.0, "lip_gap": 0.2}
    # The lip's hardest cases: the smallest box with the largest lip and least gap, at both limits of corner_r for its wall.
    big_lip = {**low, "lip": high["lip"], "lip_t": high["lip_t"]}
    cases = {"resizes correctly": new, "low end of every range": low, "high end of every range": high, "lip = 0 is the plain flat lid": {**d, "lip": 0.0},
             "largest lip in the smallest box, thin wall, large corners": {**big_lip, "corner_r": 4.4},
             "largest lip in the smallest box, thick wall, small corners": {**big_lip, "wall": 3.5, "corner_r": 3.55},
             "largest lip and gap in the smallest box": {**big_lip, "lip_gap": high["lip_gap"], "lip_lead": high["lip_lead"]}}
    touch = ("inspect.interference", {})
    for t in threads(hw):
        yield f"{t}: default size (insert {boss(hw, fits, t)[0]['name']}, screws on hand that fit: {', '.join(screws_that_fit(hw, fits, t, SIZE['lid_t'])) or 'none'})", commands(hw, fits, t) + [touch], sized(hw, fits, d, t)
        for what, s in cases.items():
            s = roomy(s, boss(hw, fits, t)[0])
            yield f"{t}: {what}", commands(hw, fits, t) + change(s, d) + [touch], sized(hw, fits, s, t)

        # The lid comes down in steps, then goes sideways: free until just before the gap, and 0.1 past it each rib
        # must bite 0.1 deep into its wall. The overlap is worked out, so a wrong gap on any side shows.
        for what, s in (("default size", d), ("largest lip in the smallest box", cases["largest lip in the smallest box, thin wall, large corners"])):
            s = roomy(s, boss(hw, fits, t)[0])
            built = commands(hw, fits, t) + change(s, d)
            down = [("solid.move", {"bodies": ["Lid"], "translate": [0, 0, s["lip"] + 1]}), touch]
            for step in [1.0] + [s["lip"] / 4] * 4:
                down += [("solid.move", {"bodies": ["Lid"], "translate": [0, 0, -step]}), touch]
            for axis, side in ((0, -1), (0, 1), (1, -1), (1, 1)):
                along = rib(s, boss(hw, fits, t)[0])[1][axis]
                by = lambda d: ("solid.move", {"bodies": ["Lid"], "translate": [side * d * (axis == 0), side * d * (axis == 1), 0]})
                bite = along * (0.1 * (s["lip"] - s["lip_lead"]) + 0.1 ** 2 / 2)
                yield (f"{t}, {what}: lid goes on, and stops after {s['lip_gap']:g} mm towards {'xy'[axis]}{'+' if side > 0 else '-'}",
                       built + (down if (axis, side) == (0, -1) else []) + [by(s["lip_gap"] - 0.01), touch, by(0.11), ("solid.combine", {"target": "Box", "tools": ["Lid"], "operation": "intersect"})], {"Box": bite})

    s, p = {**d, **TEST_SIZE}, boss(hw, fits, DEFAULT)[0]
    outer, inner, column = ring(s, p)
    x, y, _ = outside(s)
    want = {"Box": ((outer - inner + 4 * column) * TEST_H, (x, y, TEST_H))}
    want.update({f"Lid {g:g}": (outer * s["lid_t"] + lip_volume({**s, "lip_gap": g}, p), (x, y, s["lid_t"] + s["lip"])) for g in TEST_GAPS})
    yield "lip test (before labels)", lip_test(hw, fits, labels=False), want


def printable(hw, fits):
    """The whole box, with the lid beside it on its outside face so that the lip points up."""
    s = defaults(fits)
    return commands(hw, fits) + flipped(s, x=outside(s)[0] + 8), expected(hw, fits, s)


def SECTION(hw, fits):
    """Through the front screws."""
    s = defaults(fits)
    return f"y={-(s['inner_w'] / 2 - post(boss(hw, fits, DEFAULT)[0]) / 2 + MERGE)},flip"


def assembled(hw, fits):
    """The closed box, cut through two of its screws, with their inserts."""
    s = defaults(fits)
    p, _, _ = boss(hw, fits, DEFAULT)
    screw = next(r for r in hw["screws"]["sizes"] if r["thread"] == DEFAULT and not r.get("cone_angle"))
    d, rim, long = other("heatset-boss").nominal(DEFAULT), outside(s)[2], s["lid_t"] + p["len"]
    n = max((float(x) for x in screw.get("lengths", []) if float(x) <= long), default=long)
    c = commands(hw, fits)
    for i, (sx, sy) in enumerate(corners(), 1):
        x, y = (side * (s[k] / 2 - post(p) / 2 + MERGE) for side, k in ((sx, "inner_l"), (sy, "inner_w")))
        c += [("solid.cylinder", {"diameter": p["od"] - p["undersize"], "height": p["len"], "base": [x, y, rim - p["len"]], "operation": "new", "body_name": f"Insert {i}"}),
              ("solid.cylinder", {"diameter": d, "height": p["len"], "base": [x, y, rim - p["len"]], "operation": "cut", "targets": [f"Insert {i}"]}),
              ("solid.cylinder", {"diameter": d, "height": n, "base": [x, y, rim + s["lid_t"] - n], "operation": "new", "body_name": f"Screw {i}"}),
              ("solid.cylinder", {"diameter": screw["head_d"], "height": screw["head_h"], "base": [x, y, rim + s["lid_t"]], "operation": "join", "targets": [f"Screw {i}"]})]
    return c + [("inspect.interference", {})]
