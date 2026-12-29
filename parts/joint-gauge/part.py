"""Joint gauge: a plate with a round hole, a flat slot, a dovetail groove and a magnet pocket at five gaps each,
and one loose peg, tab and dovetail key to try in them. Prints without supports.

A gap is the TOTAL play: the opening is that much bigger than the piece, on the diameter, width or thickness. Half of it
is on each side when the piece is centred, measured square to the faces, also on the dovetail's slanted ones.
The loose pieces have the plain size, so the whole gap is in the plate.
"""
from math import cos, pi, radians, tan

GAPS = [0.1, 0.2, 0.3, 0.4, 0.5]                 # one column each, engraved above it

# The dovetail piece without any gap. Its groove is the same shape with every face moved out by gap / 2.
DOVETAIL = {"width": 9.0,                        # across the widest part
            "height": 3.0,                       # from the wide face to where it leaves the groove
            "angle": 30.0,                       # slant of the sides from vertical: prints without supports up to 45
            "corner": 0.6}                       # cut off the piece's two sharp corners, so they can't bind
PEG_D = 5.0
TAB = (10.0, 3.0)                                # width, thickness
THICK = 4.4                                      # plate, and how deep the peg and tab go in
RELIEF = 0.6                                     # 45 degree chamfer where the first layers could spread into a joint
KEY_L, LEAD, LEAD_EXTRA = 14.0, 1.0, 0.3         # dovetail length; its entry is this much freer on each side, over LEAD
STICKS_OUT = 1.0                                 # of the key, when it is in as far as it should go
NECK = 1.0                                       # keeps the key's handle off the plate
GRIP = 4.0                                       # height of the peg's and key's handles
MAGNET_DEEP, PUSH_D = 0.2, 3.0                   # pocket deeper than the magnet, an estimate; hole to push the magnet out again
DEEP, TEXT = 0.6, 3.4                            # labels

PITCH, FIRST = 12.5, 7.2                         # columns
Y_TAB, Y_PEG, Y_MAGNET, Y_TEXT, WIDE, DEPTH = 17.8, 24.6, 32.2, 38.5, 2 * FIRST + 4 * PITCH, 41.5
X_LOOSE, Y_TAB_LOOSE, Y_PEG_LOOSE = WIDE + 13, 17.0, 41.0      # loose pieces, right of the plate

MIN_GAP = 3.0                                    # between the plate and the loose pieces on the bed
# No MIN_WALL: it would report edges that taper to nothing at the lead-ins. The thinnest floor, under the entry of the 0.5 groove, is 0.85

SLANT = tan(radians(DOVETAIL["angle"]))
column = lambda k: FIRST + k * PITCH


def dovetail(out, top, corner=0.0):
    """Outline (x, height above the wide face) with every face moved out by `out`. Above `top` it goes on straight for NECK."""
    half = lambda z: DOVETAIL["width"] / 2 - z * SLANT + out / cos(radians(DOVETAIL["angle"]))
    right = [(half(-out) - corner, -out), (half(corner - out), corner - out)] if corner else [(half(-out), -out)]
    right += [(half(top), top), (half(top), top + NECK)]
    return right + [(-x, z) for x, z in reversed(right)]


def area(points):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]))) / 2


def bar(name, points, y, length, op, body):
    """Extrude an outline of (x, z) points along +Y from y."""
    ids = [f"e{i}" for i in range(len(points))]
    where = {"body_name": body} if op == "new" else {"targets": [body]}
    return [("sketch.create", {"plane": {"origin": [0, y, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}, "name": name}),
            ("sketch.line", {"points": [list(p) for p in points], "closed": True, "ids": ids}),
            ("sketch.constraint.fix", {"entities": ids, "fixed": True}),
            ("sketch.finish", {}),
            ("solid.extrude", {"sketch": name, "distance": -length, "operation": op, "name": name + " body", **where})]


def at(points, x, z, up=1):
    return [(x + px, z + up * pz) for px, pz in points]


def box(name, size, corner, op="new", body=None):
    where = {"body_name": body or name} if op == "new" else {"targets": [body]}
    return ("solid.box", {"length": size[0], "width": size[1], "height": size[2], "corner": corner, "operation": op, "name": name, **where})


def label(text, x, y):
    n = f"Label {text}"
    return [("sketch.create", {"plane": "XY", "offset": THICK, "name": n}),
            ("sketch.text", {"text": text, "at": [x, y], "height": TEXT, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
            ("sketch.finish", {}),
            ("solid.extrude", {"sketch": n, "distance": -DEEP, "operation": "cut", "targets": ["Plate"], "name": "Engrave " + n})]


def plate(hw):
    """The plate without labels, and its calculated volume."""
    m = hw["magnets"][0]
    c = [box("Plate", (WIDE, DEPTH, THICK), [0, 0, 0])]
    v = WIDE * DEPTH * THICK
    floor = THICK - DOVETAIL["height"]            # height of the key's wide face when the groove's gap is shared evenly
    for k, gap in enumerate(GAPS):
        x = column(k)

        def cyl(name, d, h, y, z, top=None):
            return ("solid.cone" if top else "solid.cylinder", {"diameter": d, **({"top_diameter": top} if top else {}), "height": h, "base": [x, y, z],
                                                               "operation": "cut", "targets": ["Plate"], "name": f"{name} {gap}"})
        for what, out, y, length in (("Groove", gap / 2, 0.0, KEY_L), ("Groove entry", gap / 2 + LEAD_EXTRA, 0.0, LEAD)):
            c += bar(f"{what} {gap}", at(dovetail(out, DOVETAIL["height"]), x, floor), y, length, "cut", "Plate")
        w, t = TAB[0] + gap, TAB[1] + gap
        c.append(box(f"Slot {gap}", (w, t, THICK), [x - w / 2, Y_TAB - t / 2, 0], "cut", "Plate"))
        c.append(("solid.chamfer", {"edges": [[x, Y_TAB - t / 2, 0], [x, Y_TAB + t / 2, 0], [x - w / 2, Y_TAB, 0], [x + w / 2, Y_TAB, 0]],
                                    "distance": RELIEF, "body": "Plate", "name": f"Slot relief {gap}"}))
        d, md, mh = PEG_D + gap, m["d"] + gap, m["h"] + MAGNET_DEEP
        c += [cyl("Peg hole", d, THICK, Y_PEG, 0), cyl("Peg relief", d + 2 * RELIEF, RELIEF, Y_PEG, 0, d),
              cyl("Magnet pocket", md, mh, Y_MAGNET, THICK - mh), cyl("Push hole", PUSH_D, THICK, Y_MAGNET, 0)]

        # Groove, by hand: a trapezium from its floor to the plate's top. Each face moved out by `out`, square to itself.
        def groove(out):
            deep, spread = DOVETAIL["height"] + out, out / cos(radians(DOVETAIL["angle"]))
            low, high = DOVETAIL["width"] + 2 * spread + 2 * out * SLANT, DOVETAIL["width"] + 2 * spread - 2 * DOVETAIL["height"] * SLANT
            return deep * (low + high) / 2
        v -= groove(gap / 2) * (KEY_L - LEAD) + groove(gap / 2 + LEAD_EXTRA) * LEAD
        v -= w * t * (THICK - RELIEF) + RELIEF / 6 * (w * t + 4 * (w + RELIEF) * (t + RELIEF) + (w + 2 * RELIEF) * (t + 2 * RELIEF))
        big = d + 2 * RELIEF
        v -= pi / 4 * (d * d * (THICK - RELIEF) + (d * d + d * big + big * big) / 3 * RELIEF + md * md * mh + PUSH_D ** 2 * (THICK - mh))
    return c, v


def pieces():
    """The loose pieces as they print: peg and key standing on their handles, tab lying flat. And {body: (volume, size)}."""
    x = X_LOOSE
    peg = [box("Peg handle", (12, 12, GRIP), [x - 6, Y_PEG_LOOSE - 6, 0], body="Peg"),
           ("solid.cylinder", {"diameter": PEG_D, "height": THICK - RELIEF, "base": [x, Y_PEG_LOOSE, GRIP], "operation": "join", "targets": ["Peg"], "name": "Peg shaft"}),
           ("solid.cone", {"diameter": PEG_D, "top_diameter": PEG_D - 2 * RELIEF, "height": RELIEF, "base": [x, Y_PEG_LOOSE, GRIP + THICK - RELIEF], "operation": "join", "targets": ["Peg"], "name": "Peg tip"})]
    tip = PEG_D - 2 * RELIEF
    v = {"Peg": (12 * 12 * GRIP + pi / 4 * (PEG_D ** 2 * (THICK - RELIEF) + (PEG_D ** 2 + PEG_D * tip + tip ** 2) / 3 * RELIEF), (12, 12, GRIP + THICK))}

    def flat(w):                                 # tab outline, all four long edges chamfered
        a, b, t, r = w / 2, w / 2 - RELIEF, TAB[1], RELIEF
        return at([(b, 0), (a, r), (a, t - r), (b, t), (-b, t), (-a, t - r), (-a, r), (-b, 0)], x, 0)
    y = Y_TAB_LOOSE
    narrow = TAB[0] - 2 * LEAD_EXTRA
    tab = [box("Tab handle", (16, 10, TAB[1]), [x - 8, y, 0], body="Tab"),
           *bar("Tab blade", flat(TAB[0]), y + 10, THICK - LEAD, "join", "Tab"),
           *bar("Tab tip", flat(narrow), y + 10 + THICK - LEAD, LEAD, "join", "Tab")]
    cut = 2 * RELIEF ** 2
    v["Tab"] = (16 * 10 * TAB[1] + (TAB[0] * TAB[1] - cut) * (THICK - LEAD) + (narrow * TAB[1] - cut) * LEAD, (16, 10 + THICK, TAB[1]))

    top = GRIP + NECK + DOVETAIL["height"]         # the wide face is up; the end that goes in first is at y = 0
    outline = lambda out: at(dovetail(out, DOVETAIL["height"], DOVETAIL["corner"]), x, top, -1)
    key = [box("Key handle", (10, KEY_L, GRIP), [x - 5, 0, 0], body="Key"),
           *bar("Key rail", outline(0), LEAD, KEY_L - LEAD, "join", "Key"),
           *bar("Key tip", outline(-LEAD_EXTRA), 0, LEAD, "join", "Key")]

    def rail(out):                               # by hand: trapezium, straight neck, less the two cut corners
        spread, h, r = out / cos(radians(DOVETAIL["angle"])), DOVETAIL["height"], DOVETAIL["corner"]
        neck = DOVETAIL["width"] + 2 * spread - 2 * h * SLANT
        return (h + out) * (neck + (h + out) * SLANT) + neck * NECK - r * r
    v["Key"] = (10 * KEY_L * GRIP + rail(0) * (KEY_L - LEAD) + rail(-LEAD_EXTRA) * LEAD, (10, KEY_L, top))
    return peg, tab, key, v


def commands(hw, fits):
    peg, tab, key, _ = pieces()
    c = plate(hw)[0]
    for k, gap in enumerate(GAPS):
        c += label(f"{gap:g}", column(k), Y_TEXT)
    return c + peg + tab + key


def go_probes(hw, short=0.01):
    """In every opening a solid that much smaller than what its label promises. None may touch the plate.

    An opening smaller than its label hits its probe; one that is bigger changes the plate's calculated volume."""
    m, c = hw["magnets"][0], []
    for k, gap in enumerate(GAPS):
        x, g = column(k), gap - short
        c += bar(f"Probe key {gap}", at(dovetail(g / 2, DOVETAIL["height"]), x, THICK - DOVETAIL["height"]), -1, KEY_L + 1 - short, "new", f"Probe key {gap}")
        c += [box(f"Probe tab {gap}", (TAB[0] + g, TAB[1] + g, THICK), [x - (TAB[0] + g) / 2, Y_TAB - (TAB[1] + g) / 2, 0]),
              ("solid.cylinder", {"diameter": PEG_D + g, "height": THICK, "base": [x, Y_PEG, 0], "operation": "new", "body_name": f"Probe peg {gap}"}),
              ("solid.cylinder", {"diameter": m["d"] + g, "height": m["h"] + MAGNET_DEEP - short, "base": [x, Y_MAGNET, THICK - m["h"] - MAGNET_DEEP + short], "operation": "new", "body_name": f"Probe magnet {gap}"})]
    return c


def seated(body, turn, spots):
    """Turn a loose piece from how it prints to how it is used, then stop at each spot and check it touches nothing."""
    c = [("solid.move", {"bodies": [body], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": f"{turn} deg"})]
    here = (0.0, 0.0, 0.0)
    for spot in spots:
        c += [("solid.move", {"bodies": [body], "translate": [round(b - a, 9) for a, b in zip(here, spot)]}), ("inspect.interference", {})]
        here = spot
    return c


def ways_in():
    """{piece: (turn, stops)}: each stop moves the turned piece to a column, centred in its opening, on its way in and fully in."""
    x = [column(k) - X_LOOSE for k in range(len(GAPS))]
    return {"Peg": (180, [(a, Y_PEG + Y_PEG_LOOSE, THICK + GRIP + up) for a in x for up in (3, 0)]),
            "Tab": (-90, [(a, Y_TAB - TAB[1] / 2, THICK + Y_TAB_LOOSE + 10 + up) for a in x for up in (3, 0)]),
            "Key": (180, [(a, KEY_L - STICKS_OUT - back, THICK + GRIP + NECK) for a in x for back in (KEY_L, 10, 5, 0)])}


def checks(hw, fits):
    c, v = plate(hw)
    peg, tab, key, want = pieces()
    yield "openings match the calculated volume (before labels)", c, {"Plate": (v, (WIDE, DEPTH, THICK))}
    yield "loose pieces match their calculated volume and size", peg + tab + key, want
    yield "no opening is smaller than its label", c + go_probes(hw) + [("inspect.interference", {"bodies": ["Plate"], "against": "*"})], None
    for body, own in (("Peg", peg), ("Tab", tab), ("Key", key)):
        yield f"{body} goes into all five openings", c + own + seated(body, *ways_in()[body]), None


def printable(hw, fits):
    return commands(hw, fits), None


def assembled(hw, fits):
    """How the pieces go in: key half way into its groove, tab and peg fully in, a magnet in its pocket."""
    m = hw["magnets"][0]
    peg, tab, key, _ = pieces()
    c, ways = commands(hw, fits)[:-len(peg + tab + key)] + peg + tab + key, ways_in()
    stop = {"Key": 0 * 4 + 2, "Tab": 2 * 2 + 1, "Peg": 4 * 2 + 1}      # column x stops per column + which stop
    for body, i in stop.items():
        c += seated(body, ways[body][0], [ways[body][1][i]])
    c += [("solid.cylinder", {"diameter": m["d"], "height": m["h"], "base": [column(1), Y_MAGNET, THICK - m["h"] - MAGNET_DEEP], "operation": "new", "body_name": "Magnet"}), ("inspect.interference", {})]
    return c
