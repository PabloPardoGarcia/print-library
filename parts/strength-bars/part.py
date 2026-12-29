"""Bars that bend until they give, to measure how strong prints are along and across the layers. Two lie flat, two stand upright.

A bar's foot is clamped to a table, a weight hangs from its hole. It gives where the straight arm starts, LEVER from the hole.
"""
FOOT_L, FOOT_W = 20.0, 10.0                      # clamped block: length, and both other sides
TAPER, LEVER = 8.0, 35.0                         # from the foot's width to the arm's; from there to the hole
ARM_H, ARM_B = 4.0, 5.0                          # arm: height in the direction it bends, and width
PAD, HOLE = 4.0, 3.5                             # half size of the pad with the hole; the hole
END = TAPER + LEVER + PAD
OVERHANG = (15.0, "roof of the 3.5 mm hole in the upright bars")
MIN_WALL = 2.2                                   # beside the hole in the pad
MIN_GAP = 5.0                                    # room for a brim
G = 9.81
NAMES = ("Flat 1", "Flat 2", "Upright 1", "Upright 2")


def outline():
    """(along the bar from the foot, half height)."""
    neck = TAPER + LEVER - PAD - (PAD - ARM_H / 2)
    return [(0, FOOT_W / 2), (TAPER, ARM_H / 2), (neck, ARM_H / 2), (TAPER + LEVER - PAD, PAD), (END, PAD)]


def volume():
    q = outline()
    area = sum((b[0] - a[0]) * (a[1] + b[1]) for a, b in zip(q, q[1:]))
    return FOOT_L * FOOT_W ** 2 + ARM_B * (area - 3.141592653589793 * HOLE ** 2 / 4)


def kilos(stress):
    """Weight that gives this bending stress (MPa) where the arm starts."""
    return stress * ARM_B * ARM_H ** 2 / 6 / LEVER / G


def bar(name, x, y):
    """Lying on the bed, foot at x < 0 of its own origin."""
    q = outline()
    points = q + [(a, -b) for a, b in reversed(q)]
    ids = [f"e{i}" for i in range(len(points))]
    return [("solid.box", {"length": FOOT_L, "width": FOOT_W, "height": FOOT_W, "corner": [x - FOOT_L, y - FOOT_W / 2, 0], "operation": "new", "body_name": name, "name": f"{name} foot"}),
            ("sketch.create", {"plane": "XY", "name": f"{name} outline"}),
            ("sketch.line", {"points": [[x + a, y + b] for a, b in points], "closed": True, "ids": ids}),
            ("sketch.constraint.fix", {"entities": ids, "fixed": True}),
            ("sketch.finish", {}),
            ("solid.extrude", {"sketch": f"{name} outline", "distance": ARM_B, "operation": "join", "targets": [name], "name": f"{name} arm"}),
            ("solid.cylinder", {"diameter": HOLE, "height": ARM_B + 2, "base": [x + TAPER + LEVER, y, -1], "axis": [0, 0, 1], "operation": "cut", "targets": [name], "name": f"{name} hole"})]


def commands(hw, fits):
    c = bar(NAMES[0], 0, 0) + bar(NAMES[1], 0, 18)
    for i, name in enumerate(NAMES[2:]):
        c += bar(name, 0, 40) + [("solid.move", {"bodies": [name], "axis": [0, 1, 0], "origin": [0, 40, 0], "angle": "-90 deg", "translate": [0, 0, 0]}),
                                 ("solid.move", {"bodies": [name], "translate": [30.0 * i, 0, FOOT_L]})]
    return c


def checks(hw, fits):
    long = FOOT_L + END
    yield "sizes of the four bars", commands(hw, fits), {n: (volume(), (long, FOOT_W, FOOT_W) if n.startswith("Flat") else (FOOT_W, FOOT_W, long)) for n in NAMES}


def printable(hw, fits):
    return commands(hw, fits), {n: volume() for n in NAMES}


def loads(hw, fits):
    """For tools/strength.py: whether a bar gives at the start of its arm, and at the load the formula in the card gives."""
    return [{"name": "Weight on the end of a bar", "note": "The foot is clamped. The weight hangs from the hole, square to the bar.", "commands": bar("Bar", 0, 0), "force": (0, -1, 0),
             "up": {"flat": (0, 0, 1), "upright": (1, 0, 0)}, "held": lambda x, y, z, a, b, c: x < -0.01,
             "push": lambda x, y, z, a, b, c: (((x - TAPER - LEVER) ** 2 + y * y) ** 0.5 < HOLE / 2 + 0.05) & (abs(c) < 0.1) & (b > 0.3), "look": (0.6, -1, 1.2)}]
