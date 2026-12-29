"""Hand knob on a screw. One body, `Knob`, bottom at z = 0, the screw's axis on Z.

The pull of a tightened screw always goes down, to the work. So whatever holds the screw goes in from the top and rests on a
floor: part.sc has a hex pocket for an M3 nut, with room above it for the head of an M3 screw jammed against that nut.
part-insert.sc has a hole for the 1/4-20 heat-set insert.
"""
import importlib.util
from math import acos, cos, pi, radians, sin, sqrt, tan
from pathlib import Path

USES = ["nut-trap", "heatset-boss"]
DEFAULT, INSERT = "M3", "insert"
THREAD = "1/4-20"
SIZE = {DEFAULT: {"grip_d": 24.0, "height": 10.0, "dent": 2.0, "edge": 1.0, "floor_t": 3.0, "lead": 0.4},
        INSERT: {"grip_d": 36.0, "height": 17.0, "dent": 3.0, "edge": 1.2, "floor_t": 2.0}}
LOBES = 5
RANGES = {"grip_d": (18.0, 60.0), "height": (8.0, 40.0), "dent": (1.0, 4.0), "edge": (0.4, 1.2), "floor_t": (2.0, 6.0), "lead": (0.0, 0.8), "lobes": (3, 8, "")}
# No MIN_WALL: it reports the ledge around the hole, 1.05 wide, that the nut rests on. Calculated: at least KEEP beside the pocket
FULL = 0.8                                       # lobe size, as a share of the size at which neighbours touch
JOINED = 1.0                                     # least overlap of lobe and core at the chamfered edges
UP, THROUGH = 50.0, 60.0                         # fixed lengths of the linked pocket and hole: past the top, past the bottom
EXTRA, WAY = 0.5, 2.0                            # above the insert: hole left over, and how much wider the way in is
BOLT = 6.35
KEEP = 3.4                                       # least plastic between the way in and the hollows. Beside the corners of the M3 nut it leaves 3.1


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def held(hw, fits, kind):
    """What the knob holds: the linked part's preset, the depth it takes above the floor, and the hole through the floor and above."""
    if kind == INSERT:
        p = {**next(r for r in other("heatset-boss").presets(hw, fits) if r["name"].startswith(THREAD + "x")), "extra": EXTRA}
        return {"p": p, "seat": p["len"] + EXTRA, "hole": fits["tripod_screw_clearance_d"][THREAD]["value"], "mouth": p["od"] + WAY, "drop": 0.0}
    p = next(r for r in other("nut-trap").presets(hw, fits) if r["name"] == DEFAULT)
    screw = socket_screw(hw)
    return {"p": p, "seat": p["pocket_h"], "hole": p["clear_d"], "mouth": screw["head_d"] + fits["screw_head_extra_d"][DEFAULT]["value"],
            "drop": p["pocket_h"] - nut(hw)["h"]}           # the way in starts at the nut's top, so the whole head has its room


def socket_screw(hw):
    return next(s for s in hw["screws"]["sizes"] if s["thread"] == DEFAULT and s.get("head", "socket") == "socket")


def nut(hw):
    return next(n for n in hw["nuts"]["sizes"] if n["thread"] == DEFAULT)


def lens(r1, r2, d):
    """Area that two circles at distance d share."""
    a, b = (acos((d * d + r * r - q * q) / (2 * d * r)) for r, q in ((r1, r2), (r2, r1)))
    return r1 * r1 * (a - sin(2 * a) / 2) + r2 * r2 * (b - sin(2 * b) / 2)


def shape(s, h):
    n, r = s.get("lobes", LOBES), s["grip_d"] / 2
    k = sin(pi / n)
    lobe = FULL * r * k / (1 + k)
    return {"n": n, "lobe": lobe, "core": max(r - min(s["dent"], 2 * lobe - 2 * s["edge"] - JOINED), h["mouth"] / 2 + KEEP), "at": r - lobe, "tall": max(s["height"], s["floor_t"] + h["seat"])}


def body(s, h):
    """Volume of the grip without its holes: its section, sliced through the chamfers."""
    q, m = shape(s, h), 2000
    area = lambda t: pi * (q["core"] - t) ** 2 + q["n"] * (pi * (q["lobe"] - t) ** 2 - lens(q["core"] - t, q["lobe"] - t, q["at"]))
    return area(0) * (q["tall"] - 2 * s["edge"]) + 2 * sum(area((i + 0.5) * s["edge"] / m) for i in range(m)) * s["edge"] / m


def disc(d, h):
    return pi * d * d / 4 * h


def hex_and_circle(f, d):
    """Area of a hexagon, f across its flats, together with a circle of diameter d between the flats and the corners."""
    r = d / 2
    over = r * r * acos(min(1.0, f / d)) - f / 2 * sqrt(max(0.0, r * r - f * f / 4))      # circle past one flat
    return sqrt(3) / 2 * f * f + 6 * over


def opening(s, h, above, n=2000):
    """What the chamfer takes away around the hexagon and the way in, in thin layers from the top down."""
    f, m, deep, v = h["p"]["flats"], h["mouth"], s["lead"], 0.0
    for i in range(n):
        t = (i + 0.5) * deep / n
        v += hex_and_circle(f + 2 * (deep - t), m + 2 * (deep - t)) - (hex_and_circle(f, m) if t < above else sqrt(3) / 2 * f * f)
    return v * deep / n


def volume(s, h, kind):
    tall = shape(s, h)["tall"]
    above = tall - s["floor_t"] - h["seat"]
    v = body(s, h) - disc(h["hole"], s["floor_t"])
    if kind == INSERT:
        # the lead at the hole's mouth is narrower than the way in, and lies below it
        return v - other("heatset-boss").volumes(h["p"])["Cut"] - disc(h["mouth"], above)
    f = h["p"]["flats"]
    return v - sqrt(3) / 2 * f * f * (h["seat"] - h["drop"]) - hex_and_circle(f, h["mouth"]) * (above + h["drop"]) - opening(s, h, above + h["drop"])


def size(s, h):
    """Outside size along Z only depends on tall; across, the lobes decide."""
    q = shape(s, h)
    at = [2 * pi * i / q["n"] for i in range(q["n"])]
    # core or lobe, whichever reaches further, in each direction
    reach = lambda f: max(q["core"], max(q["at"] * f(a) for a in at) + q["lobe"])
    back = lambda f: max(q["core"], max(-q["at"] * f(a) for a in at) + q["lobe"])
    return reach(cos) + back(cos), reach(sin) + back(sin), q["tall"]


def commands(hw, fits, kind=DEFAULT):
    s, h = SIZE[kind], held(hw, fits, kind)
    notes = {"grip_d": "Diameter over the lobes.", "height": "Height of the knob. Never less than floor_t + seat.", "dent": "How deep the finger hollows between the lobes are. Less where small lobes have no room for it.",
             "edge": "Chamfer around the top and bottom.", "floor_t": "Plastic under the nut or insert, which carries the pull. Takes this much of the screw's length.",
             "lead": "45 degree chamfer where the nut and the screw's head go in. 0 = none."}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in s.items()]
    c += [("parameters.add", {"name": "lobes", "expression": f"{LOBES}", "unit": "", "comment": "Number of lobes, a whole number. Range 3 to 8"})]
    c += [("parameters.add", {"name": n, "expression": e, "comment": note}) for n, e, note in [
        ("seat", f"{h['seat']} mm", "Room for the nut or insert, on top of the floor. From the linked part's preset. Don't edit"),
        ("hole_d", f"{h['hole']} mm", "Hole through the floor. From fits.yaml"),
        ("mouth_d", f"{h['mouth']} mm", "Way in above the seat: the screw's head, or the soldering iron"),
        *([("flats", f"{h['p']['flats']} mm", "Nut pocket across the flats, for the chamfer. From the linked part's preset. Don't edit")] if kind == DEFAULT else []),
        ("lobe_r", f"{FULL}*grip_d/2*sin(180 deg/lobes)/(1 + sin(180 deg/lobes))", "Worked out: radius of a lobe"),
        ("lobe_at", "grip_d/2 - lobe_r", "Worked out: distance of a lobe's middle from the axis"),
        ("core_r", f"max(grip_d/2 - min(dent; 2*lobe_r - 2*edge - {JOINED} mm); mouth_d/2 + {KEEP} mm)", "Worked out: radius between the lobes. Never closer to the way in than {:g}".format(KEEP)),
        ("tall", "max(height; floor_t + seat)", "Worked out: real height")]]

    def turned(name, r, x, op):
        """A chamfered disc of radius r."""
        first = {"operation": "new", "body_name": "Knob"} if op == "new" else {"operation": "join", "targets": ["Knob"]}
        more = {"operation": "join", "targets": ["Knob"]}
        return [("solid.cylinder", {"diameter": f"2*{r}", "height": "tall - 2*edge", "base": [x, 0, "edge"], "name": name, **first}),
                ("solid.cone", {"diameter": f"2*{r} - 2*edge", "top_diameter": f"2*{r}", "height": "edge", "base": [x, 0, 0], "name": f"{name} bottom", **more}),
                ("solid.cone", {"diameter": f"2*{r}", "top_diameter": f"2*{r} - 2*edge", "height": "edge", "base": [x, 0, "tall - edge"], "name": f"{name} top", **more})]

    c += turned("Core", "core_r", 0, "new") + turned("Lobe", "lobe_r", "lobe_at", "join")
    c += [("solid.pattern.circular", {"features": ["Lobe", "Lobe bottom", "Lobe top"], "axis": "Z", "count": "lobes", "name": "Lobes"})]
    if kind == INSERT:
        c += [("component.insert_design", {"path": "../heatset-boss/part.sc", "configuration": h["p"]["name"], "name": "Seat", "parameters": {"extra": f"{EXTRA} mm"},
                                           "matrix": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, "floor_t"]}),
              ("occurrence.ground", {"occurrence": "Seat:1", "grounded": False}),
              ("solid.remove", {"bodies": ["Add"], "name": "No post"})]
    else:
        c += [("component.insert_design", {"path": "../nut-trap/part.sc", "configuration": DEFAULT, "name": "Seat",
                                           "parameters": {"pocket_h": f"{UP} mm", "bridge": "0 mm", "thickness": f"{THROUGH} mm", "lead": "0 mm"},
                                           "matrix": [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, f"floor_t + {UP} mm"]}),
              ("occurrence.ground", {"occurrence": "Seat:1", "grounded": False})]
    # The chamfer is at the knob's top, which the linked pocket reaches past. When off, both parts of it lie above the knob
    lead = [("sketch.create", {"plane": "XY", "offset": "if(gt(lead; 0 mm); tall - lead; tall + 1 mm)", "name": "Lead outline"}),
            ("sketch.polygon.circumscribed", {"center": [0, 0], "diameter": "flats", "sides": 6, "angle": 90}), ("sketch.constraint.horizontal", {"line": "l2"}), ("sketch.finish", {}),
            ("solid.extrude", {"sketch": "Lead outline", "distance": "max(lead; 0.1 mm)", "taper": "45 deg", "operation": "cut", "targets": ["Knob"], "name": "Lead"}),
            ("solid.cone", {"diameter": "mouth_d", "top_diameter": "mouth_d + 2*max(lead; 0.1 mm)", "height": "max(lead; 0.1 mm)", "base": [0, 0, "if(gt(lead; 0 mm); tall - lead; tall + 1 mm)"], "operation": "cut", "targets": ["Knob"], "name": "Lead round"})
            ] if kind == DEFAULT else []
    return c + [("solid.cylinder", {"diameter": "mouth_d", "height": "tall", "base": [0, 0, f"floor_t + seat - {h['drop']:.6g} mm"], "operation": "cut", "targets": ["Knob"], "name": "Way in"}),
                ("solid.combine", {"target": "Knob", "tools": ["Cut"], "operation": "cut", "name": "Cut seat"}),
                ("solid.cylinder", {"diameter": "hole_d", "height": "floor_t", "base": [0, 0, 0], "operation": "cut", "targets": ["Knob"], "name": "Hole"})] + lead


# The M3 nut-trap already cuts the hole through the floor, so there the feature only confirms its size.
WARNINGS = {"Lead": "cuts nothing when lead is 0, by design", "Lead round": "cuts nothing when lead is 0, by design",
            "Hole": "in part.sc the linked nut pocket already has this hole, by design"}


def path(kind):
    return "part.sc" if kind == DEFAULT else f"part-{kind}.sc"


def variants(hw):
    return [DEFAULT, INSERT]


def insert(kind, s=None, **more):
    over = {"parameters": {k: f"{v}" if k == "lobes" else f"{v} mm" for k, v in s.items()}} if s else {}
    return ("component.insert_design", {"path": path(kind), **over, **more})


def stand_in(hw, h, s, kind, play=0.0, lift=0.0, screw=16.0):
    """The nut with its screw, or the insert, resting on the floor. play: how much wider than the real thing it is."""
    z = s["floor_t"] + lift
    if kind == INSERT:
        d = h["p"]["od"] - h["p"]["undersize"] + play
        return [("solid.cylinder", {"diameter": d, "height": h["p"]["len"], "base": [0, 0, z], "operation": "new", "body_name": "Insert"}),
                ("solid.cylinder", {"diameter": BOLT, "height": h["p"]["len"], "base": [0, 0, z], "operation": "cut", "targets": ["Insert"]})]
    n, m, d = nut(hw), socket_screw(hw), float(DEFAULT[1:])
    return [("sketch.create", {"plane": "XY", "offset": z, "name": "Nut"}),
            ("sketch.polygon.circumscribed", {"center": [0, 0], "diameter": n["flats"] + play, "sides": 6, "angle": 90}),
            ("sketch.finish", {}),
            ("solid.extrude", {"sketch": "Nut", "distance": n["h"], "operation": "new", "body_name": "Nut"}),
            ("solid.cylinder", {"diameter": d, "height": n["h"], "base": [0, 0, z], "operation": "cut", "targets": ["Nut"]}),
            ("solid.cylinder", {"diameter": m["head_d"], "height": m["head_h"], "base": [0, 0, z + n["h"]], "operation": "new", "body_name": "Screw"}),
            ("solid.cylinder", {"diameter": d, "height": screw, "base": [0, 0, z + n["h"] - screw], "operation": "join", "targets": ["Screw"]})]


def checks(hw, fits):
    both = [{k: v[i] for k, v in RANGES.items() if k != "lobes"} for i in (0, 1)]
    for kind in (DEFAULT, INSERT):
        h, s = held(hw, fits, kind), SIZE[kind]
        ends = [{k: v for k, v in e.items() if k in s} for e in both]
        small = {**ends[0], "grip_d": 24.0} if kind == INSERT else ends[0]
        for what, q in [("default", s), ("low end of every range", small), ("high end of every range", ends[1]), ("3 lobes", {**s, "lobes": 3}), ("3 lobes on the smallest grip, deepest hollows", {**small, "lobes": 3, "dent": 4.0, "edge": 0.4}), ("8 lobes", {**s, "lobes": 8}), ("lowest knob, thickest floor", {**small, "floor_t": 6.0, **({"lead": 0.8} if "lead" in s else {})}),
                        ("8 lobes on the smallest grip, deepest hollows", {**small, "lobes": 8, "dent": 4.0, "edge": 1.2})]:
            yield f"{kind}: {what}", [insert(kind, q)], {"Knob": (volume(q, h, kind), size(q, h))}

    # Nut and screw: in from above in steps with 0.01 play across the pocket's flats, then 0.1 into the floor.
    h, s, n = held(hw, fits, DEFAULT), SIZE[DEFAULT], nut(hw)
    play, d = h["p"]["flats"] - n["flats"] - 0.02, float(DEFAULT[1:])
    down = [("inspect.interference", {})]
    for _ in range(6):
        down += [("solid.move", {"bodies": ["Nut", "Screw"], "translate": [0, 0, -3]}), ("inspect.interference", {})]
    solid = {"Knob": volume(s, h, DEFAULT), "Nut": sqrt(3) / 2 * (n["flats"] + play) ** 2 * n["h"] - disc(d, n["h"]),
             "Screw": disc(socket_screw(hw)["head_d"], socket_screw(hw)["head_h"]) + disc(d, 16)}
    yield "nut and screw drop in from above and seat", [insert(DEFAULT)] + stand_in(hw, h, s, DEFAULT, play, 18.01) + down, solid
    yield ("the floor stops the nut", [insert(DEFAULT)] + stand_in(hw, h, s, DEFAULT, 0, -0.1) + [("solid.remove", {"bodies": ["Screw"]}), ("solid.combine", {"target": "Nut", "tools": ["Knob"], "operation": "intersect"})],
           {"Nut": 0.1 * (sqrt(3) / 2 * n["flats"] ** 2 - disc(h["hole"], 1))})
    # Turned by 15 degrees, each corner of the nut must stand `past` into the wall: a triangle with 15 and 45 degrees at the wall.
    past = n["flats"] / sqrt(3) * cos(radians(15)) - h["p"]["flats"] / 2
    corner = past * past / 2 * (1 / tan(radians(15)) + 1 / tan(radians(45)))
    yield ("the pocket stops the nut turning", [insert(DEFAULT)] + stand_in(hw, h, s, DEFAULT) + [("solid.remove", {"bodies": ["Screw"]}),
           ("solid.move", {"bodies": ["Nut"], "axis": [0, 0, 1], "origin": [0, 0, 0], "angle": "15 deg"}), ("solid.combine", {"target": "Nut", "tools": ["Knob"], "operation": "intersect"})],
           {"Nut" + (f" ({i})" if i else ""): corner * n["h"] for i in range(6)})

    h, s = held(hw, fits, INSERT), SIZE[INSERT]
    d = h["p"]["od"] - h["p"]["undersize"]
    yield ("insert on its shoulder, with a 30 mm screw", [insert(INSERT)] + stand_in(hw, h, s, INSERT, -0.02)
           + [("solid.cylinder", {"diameter": BOLT, "height": 30, "base": [0, 0, 0], "operation": "new", "body_name": "Screw"}), ("inspect.interference", {})],
           {"Knob": volume(s, h, INSERT), "Insert": disc(d - 0.02, h["p"]["len"]) - disc(BOLT, h["p"]["len"]), "Screw": disc(BOLT, 30)})
    yield ("the shoulder stops the insert", [insert(INSERT)] + stand_in(hw, h, s, INSERT, 0, -0.1) + [("solid.combine", {"target": "Insert", "tools": ["Knob"], "operation": "intersect"})],
           {"Insert": disc(d, 0.1) - disc(h["hole"], 0.1)})


def printable(hw, fits):
    """The M3 knob, on its bottom."""
    return [insert(DEFAULT)], {"Knob": volume(SIZE[DEFAULT], held(hw, fits, DEFAULT), DEFAULT)}


def cutaway(hw, fits):
    return 0.0


SECTION = "y=0,flip"


def assembled(hw, fits):
    """Both knobs in use, cut through the middle: on a screw with its nut, and with the 1/4-20 insert on a stud."""
    a, b, x = SIZE[DEFAULT], SIZE[INSERT], 42.0
    h = held(hw, fits, INSERT)
    c = [insert(DEFAULT)] + stand_in(hw, held(hw, fits, DEFAULT), a, DEFAULT)
    c += [insert(INSERT, translate=[x, 0, 0]), *stand_in(hw, h, b, INSERT), ("solid.cylinder", {"diameter": BOLT, "height": 18, "base": [0, 0, -6], "operation": "new", "body_name": "Stud"}),
          ("solid.move", {"bodies": ["Insert", "Stud"], "translate": [x, 0, 0]}), ("inspect.interference", {})]
    return c


def loads(hw, fits):
    """For tools/strength.py. The pull goes down onto the floor; the work is assumed to touch only outside a wide hole."""
    a, b = held(hw, fits, DEFAULT), held(hw, fits, INSERT)
    s, t = SIZE[DEFAULT], SIZE[INSERT]
    r = (b["p"]["od"] - b["p"]["undersize"]) / 2
    outside = lambda free: lambda x, y, z, nx, ny, nz: (z < 0.01) & (nz < -0.9) & (x * x + y * y > free * free)
    ups = {"bottom on the bed": (0, 0, 1), "on its side": (1, 0, 0)}
    look = {"up": ups, "cut": ("y", 0.0, "above"), "look": (0.35, -1, 0.6), "force": (0, 0, -1)}
    return [{**look, "name": "M3 screw or nut tightened", "note": "The nut pulls the floor down. The worst case: the work only touches the knob outside a circle of 12 mm, as over a wide hole. On flat work, or with a washer, the floor is only squeezed.",
             "commands": [insert(DEFAULT)], "held": outside(6.0),
             "push": lambda x, y, z, nx, ny, nz: (abs(z - s["floor_t"]) < 0.01) & (nz > 0.9)},
            {**look, "name": "1/4-20 insert tightened", "upper": True, "note": "The screw pulls the insert down, on the shoulder and the wall that its ridges are melted into. The work touches the knob outside a circle of 20 mm. **Take this as an upper limit:** the insert tearing loose or turning isn't simulated and may come first.",
             "commands": [insert(INSERT)], "held": outside(10.0),
             "push": lambda x, y, z, nx, ny, nz: (z > t["floor_t"] - 0.01) & (z < t["floor_t"] + b["p"]["len"]) & ((x * x + y * y) ** 0.5 < r + 0.05) & (nz > -0.5)}]
