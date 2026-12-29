"""Base with a 1/4-20 heat-set insert for a tripod screw. The insert goes in from inside the object and rests on a
shoulder, so the screw pulls it into the plastic. Post and insert hole come from heatset-boss, upside down.
"""
import importlib.util
from math import pi
from pathlib import Path

USES = ["heatset-boss"]
THREAD = "1/4-20"
SIZE = {"base_d": 40.0, "height": 5.0, "lip": 1.0, "edge": 0.6, "shaft_d": 10.0, "shaft": 20.0}
RANGES = {"base_d": (25.0, 100.0), "height": (3.0, 13.0), "lip": (0.6, 1.5), "edge": (0.4, 1.5), "shaft_d": (9.0, 16.0), "shaft": (1.0, 200.0), "screw_d": (6.6, 7.2)}
# No MIN_WALL: it reports the 0.2 step of the shoulder. Calculated: shoulder = lip, 3.0 around the insert, 2.6 at the mouth
EXTRA = 0.5                                      # insert's top below the mouth once it rests on the shoulder
BOLT_D = 6.35                                    # ISO 1222, table 2


def boss_part():
    spec = importlib.util.spec_from_file_location("boss", Path(__file__).parent.parent / "heatset-boss" / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def boss(hw, fits):
    """The insert's preset, with the hole only as deep as this part needs."""
    p = next(r for r in boss_part().presets(hw, fits) if r["name"].startswith(THREAD + "x"))
    return {**p, "extra": EXTRA}


def default(fits):
    return {**SIZE, "screw_d": fits["tripod_screw_clearance_d"][THREAD]["value"]}


def disc(d, h):
    return pi * d * d / 4 * h


def volumes(hw, fits, s):
    """Expected volumes, from plane geometry: (base, post beyond the mounting face, screw and insert hole, shaft)."""
    p = boss(hw, fits)
    a, b = s["base_d"], s["base_d"] - 2 * s["edge"]
    base = disc(a, s["height"] - s["edge"]) + pi * s["edge"] * (a * a + a * b + b * b) / 12
    beyond = p["len"] + EXTRA + s["lip"] - s["height"]
    return base, disc(p["od"] - p["undersize"] + 2 * p["wall"], beyond), disc(s["screw_d"], s["lip"]) + boss_part().volumes(p)["Cut"], disc(s["shaft_d"], s["shaft"])


def commands(hw, fits):
    p, s = boss(hw, fits), default(fits)
    notes = {"base_d": "Diameter of the face on the tripod plate", "height": "Mounting face to tripod face",
             "lip": "Plastic between insert and tripod face: the shoulder that the insert is pulled against. Thicker is stronger, but takes thread from the screw",
             "edge": "Chamfer around the tripod face", "shaft_d": "Way in for the insert and soldering iron, above the post",
             "shaft": "Length of that way in. Must reach open air", "screw_d": "Hole for the tripod screw. From fits.yaml"}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{}. Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in s.items()]
    c += [("parameters.add", {"name": "hole_depth", "expression": f"{p['len'] + EXTRA} mm", "comment": "Depth of the insert's hole, from the heatset-boss preset. Don't edit"}),
          ("parameters.add", {"name": "mouth", "expression": "height - lip - hole_depth", "comment": "Worked out: z of the insert hole's mouth"}),
          ("component.insert_design", {"path": "../heatset-boss/part.sc", "configuration": p["name"], "name": "Insert post", "parameters": {"extra": f"{EXTRA} mm"},
                                       "matrix": [1, 0, 0, 0, 0, -1, 0, 0, 0, 0, -1, "height - lip"]}),
          # SolidCraft pins the first linked part in place; unpinned, it follows height and lip.
          ("occurrence.ground", {"occurrence": "Insert post:1", "grounded": False}),
          ("solid.cylinder", {"diameter": "base_d", "height": "height - edge", "base": [0, 0, 0], "operation": "join", "targets": ["Add"], "name": "Base"}),
          ("solid.cone", {"diameter": "base_d", "top_diameter": "base_d - 2*edge", "height": "edge", "base": [0, 0, "height - edge"], "operation": "join", "targets": ["Add"], "name": "Edge"}),
          ("solid.cylinder", {"diameter": "screw_d", "height": "lip", "base": [0, 0, "height - lip"], "operation": "join", "targets": ["Cut"], "name": "Screw hole"}),
          ("solid.cylinder", {"diameter": "shaft_d", "height": "shaft", "base": [0, 0, "mouth - shaft"], "operation": "join", "targets": ["Cut"], "name": "Way in"})]
    return c


def insert(s=None, **more):
    over = {"parameters": {k: f"{v} mm" for k, v in s.items()}} if s else {}
    return ("component.insert_design", {"path": "part.sc", **over, **more})


def boolean(target, tools, operation):
    return ("solid.combine", {"target": target, "tools": tools, "operation": operation})


DOWN = {"axis": [1, 0, 0], "angle": "180 deg"}   # the tripod face points down


def checks(hw, fits):
    s, p = default(fits), boss(hw, fits)
    d, stack = p["od"] - p["undersize"], p["len"] + EXTRA
    low, high = ({k: x[i] for k, x in RANGES.items()} for i in (0, 1))
    for what, q in [("default", s), ("low end of every range", low), ("high end of every range", high),
                    ("thin base, thick shoulder", {**s, "height": 3.0, "lip": 1.5, "edge": 1.5}), ("thick base, thin shoulder", {**s, "height": 13.0, "lip": 0.6})]:
        base, post, hole, shaft = volumes(hw, fits, q)
        yield what, [insert(q)], {"Add": (base + post, (q["base_d"], q["base_d"], q["lip"] + stack)), "Cut": (hole + shaft, (q["shaft_d"], q["shaft_d"], q["lip"] + stack + q["shaft"]))}

        # Insert on its shoulder, tripod plate against the face, and a screw far longer than ISO's: nothing may touch.
        # The insert is modelled as wide as its hole, less 0.01 all round, so a hole out of line would overlap it.
        top, seat = q["height"], q["height"] - q["lip"]
        fit = [insert(q), boolean("Add", ["Cut"], "cut"),
               ("solid.cylinder", {"diameter": d - 0.02, "height": p["len"], "base": [0, 0, seat - p["len"]], "operation": "new", "body_name": "Insert"}),
               ("solid.cylinder", {"diameter": BOLT_D, "height": p["len"], "base": [0, 0, seat - p["len"]], "operation": "cut", "targets": ["Insert"]}),
               ("solid.cylinder", {"diameter": 60, "height": 8, "base": [0, 0, top], "operation": "new", "body_name": "Tripod"}),
               ("solid.cylinder", {"diameter": BOLT_D, "height": 30, "base": [0, 0, top - 30], "operation": "join", "targets": ["Tripod"]}),
               ("inspect.interference", {})]
        yield f"insert and a 30 mm screw fit, {what}", fit, {"Add": base + post - hole, "Insert": disc(d - 0.02, p["len"]) - disc(BOLT_D, p["len"]), "Tripod": disc(60, 8) + disc(BOLT_D, 30)}

        # Pulled 0.1 towards the tripod, the insert must run into the shoulder all round.
        pull = [insert(q), boolean("Add", ["Cut"], "cut"),
                ("solid.cylinder", {"diameter": d, "height": p["len"], "base": [0, 0, seat - p["len"] + 0.1], "operation": "new", "body_name": "Insert"}),
                boolean("Insert", ["Add"], "intersect")]
        yield f"the shoulder stops the insert, {what}", pull, {"Insert": disc(d, 0.1) - disc(q["screw_d"], 0.1)}

    base, post, hole, shaft = volumes(hw, fits, s)
    # Flush: the tripod face level with the underside of a box with a 2.4 floor. The chamfer disappears into the floor.
    box, inside = 70 * 60 * 30, 65.2 * 55.2 * 27.6
    hollow = [("solid.box", {"length": 70, "width": 60, "height": 30, "corner": [-35, -30, 0], "body_name": "Box"}),
              ("solid.box", {"length": 65.2, "width": 55.2, "height": 27.6, "corner": [-32.6, -27.6, 2.4], "operation": "cut", "targets": ["Box"]})]
    fuse = [boolean("Box", ["Add"], "join"), boolean("Box", ["Cut"], "cut")]
    yield "flush in the floor of a box", hollow + [insert(**DOWN, translate=[0, 0, s["height"]])] + fuse, {"Box": (box - inside + disc(s["base_d"], s["height"] - 2.4) + post - hole, (70, 60, 30))}
    wide = p["od"] - p["undersize"] + 2 * p["wall"]
    yield "standing out below a box", hollow + [insert(**DOWN)] + fuse, {"Box": (box - inside + base + post - disc(wide, 2.4) - hole, (70, 60, 30 + s["height"]))}

    # Twice in a solid block, once from below and once on its side, each way in reaching the far side.
    long = {**s, "shaft": 60.0}
    through = 50 - (s["lip"] + stack - s["height"])
    block = [("solid.box", {"length": 50, "width": 150, "height": 50, "corner": [0, 0, 0], "body_name": "Block"}),
             insert(long, **DOWN, translate=[25, 30, 0]), insert(long, axis=[0, 1, 0], angle="90 deg", translate=[50, 110, 25]),
             boolean("Block", ["Add", "Add (2)"], "join"), boolean("Block", ["Cut", "Cut (2)"], "cut")]
    yield "twice in a solid block, once on its side", block, {"Block": (50 * 150 * 50 + 2 * (base - hole - disc(s["shaft_d"], through)), (50 + s["height"], 150, 50 + s["height"]))}


def printable(hw, fits):
    """The mount alone, on its tripod face."""
    base, post, hole, _ = volumes(hw, fits, default(fits))
    return [insert(**DOWN, translate=[0, 0, SIZE["height"]]), boolean("Add", ["Cut"], "cut")], {"Add": base + post - hole}


def cutaway(hw, fits):
    """Y of the cut through the middle, for the second picture: it shows the shoulder."""
    return 0.0


SECTION = "x=0"


def assembled(hw, fits):
    """The mount on a tripod plate with its insert and the tripod's screw, cut through the middle."""
    s, p = default(fits), boss(hw, fits)
    d, top = p["od"] - p["undersize"], s["height"]
    seat = top - s["lip"]
    return [insert(), boolean("Add", ["Cut"], "cut"),
            ("solid.cylinder", {"diameter": d, "height": p["len"], "base": [0, 0, seat - p["len"]], "operation": "new", "body_name": "Insert"}),
            ("solid.cylinder", {"diameter": BOLT_D, "height": p["len"], "base": [0, 0, seat - p["len"]], "operation": "cut", "targets": ["Insert"]}),
            ("solid.cylinder", {"diameter": 50, "height": 5, "base": [0, 0, top], "operation": "new", "body_name": "Tripod"}),
            ("solid.cylinder", {"diameter": BOLT_D, "height": s["lip"] + 5, "base": [0, 0, seat - 5], "operation": "join", "targets": ["Tripod"]}),
            ("inspect.interference", {}),
            ("solid.move", {"bodies": ["Add", "Insert", "Tripod"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "180 deg"})]


def loads(hw, fits):
    """For tools/strength.py. The insert's ridges are melted into the wall, so its pull is spread over the whole hole and the shoulder."""
    s, p = default(fits), boss(hw, fits)
    r, seat = (p["od"] - p["undersize"]) / 2, s["height"] - s["lip"]
    return [{"name": "Pulled off the tripod", "upper": True, "note": "The tripod's screw pulls on the insert. The object is held around the base. **Take this as an upper limit:** the insert tearing loose isn't simulated and may come first. A load that tilts the object pulls much harder than its own weight.",
             "commands": [insert(), boolean("Add", ["Cut"], "cut")], "force": (0, 0, 1), "up": {"tripod face on the bed": (0, 0, 1), "on its side": (1, 0, 0)},
             "held": lambda x, y, z, a, b, c: (z < 0.01) & (c < -0.9) & (x * x + y * y > 225), "cut": ("x", 0.0, "below"), "look": (1, 0.3, 0.5),
             "push": lambda x, y, z, a, b, c: (z < seat + 0.01) & (z > seat - p["len"]) & ((x * x + y * y) ** 0.5 < r + 0.05) & (c < 0.5)}]
