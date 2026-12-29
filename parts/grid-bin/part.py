"""Storage bin that fits Gridfinity baseplates and stacks, and a baseplate to go with it (part-base.sc).

Origin: middle of the bin, on the underside of its feet, which is also the underside of the baseplate. So a bin at the baseplate's origin is in place.
The front is -Y: scoops are at the front of each compartment, label shelves at the back.

Every outline is a rounded rectangle around the same corner centres, so one number describes it: how far it lies inside the bin's outside.
"""
from math import cos, pi, sqrt
from pathlib import Path

# Gridfinity Design Reference v5, see Sources in the card
PITCH, PLAY, UNIT, R = 42.0, 0.5, 7.0, 3.75      # grid; bin smaller than the grid by; height unit; corner radius (diameter 7.5)
FOOT = [(0.8, 0.8), (1.8, 0.0), (2.15, 2.15)]    # (height, outwards) from the bottom up
PLATE = [(0.7, 0.7), (1.8, 0.0), (2.15, 2.15)]   # the same for the baseplate's opening, whose top is the full 42 with radius 4
LIP = [(0.7, 0.7), (1.8, 0.0), (1.9, 1.9)]       # and for the stacking lip, whose top is the bin's outside
MAGNET_IN = 4.8                                  # magnet holes from the edge of the foot's underside
FOOT_H = sum(h for h, _ in FOOT)
LIP_IN = sum(o for _, o in LIP)
CC = PITCH / 2 - PLAY / 2 - R                    # corner centres from the middle of a cell

TIP = 0.4                                        # flat on top of the lip and the baseplate, which are sharp in the drawing: one printed line
BELOW = 0.5                                      # dividers and label shelves end this far below the bin's height, so that a stacked bin rests on the lip only
SHELF = 1.0                                      # front edge of the label shelf
MAGNET_DEEP = 0.2                                # hole deeper than the magnet, as in magnet-pocket
USES = ["magnet-pocket"]                         # for that number

WHOLE = {"units_x": 1, "units_y": 1, "units_h": 3, "across": 1, "along": 1, "lip": 1, "magnets": 0}
SIZE = {"wall": 1.2, "div_t": 1.2, "floor_t": 2.25, "scoop": 0.0, "label": 0.0}
DEFAULTS = {**WHOLE, **SIZE}
RANGES = {"wall": (0.8, 2.4), "div_t": (0.8, 3.0), "floor_t": (1.2, 6.0), "scoop": (0.0, 20.0), "label": (0.0, 20.0),
          "units_x": (1, 6, ""), "units_y": (1, 6, ""), "units_h": (2, 12, ""), "lip": (0, 1, ""), "magnets": (0, 1, "")}
WHOLE_RANGES = {"units_x": (1, 6), "units_y": (1, 6), "units_h": (2, 12), "across": (1, 8), "along": (1, 8), "lip": (0, 1), "magnets": (0, 1)}
PRESETS = {"1x1x3": {}, "2x1x3": {"units_x": 2}, "2x2x6": {"units_x": 2, "units_y": 2, "units_h": 6},
           "screws 2x1x4": {"units_x": 2, "units_h": 4, "across": 4, "scoop": 8.0, "label": 10.0}, "test 1x1x2": {"units_h": 2}}
DEFAULT = "bin"
WARNINGS = {"Magnet holes": "cut nothing when magnets is 0, by design", **{f"Magnet hole {i}": "cuts nothing when magnets is 0, by design" for i in range(1, 5)},
            "Scoop": "lies inside the floor when scoop is 0, by design", "Scoops": "lie inside the floor when scoop is 0, by design",
            "Label shelf": "lies inside the floor when label is 0, by design", "Label shelves": "lie inside the floor when label is 0, by design"}
MIN_GAP = 5.0                                    # between the pieces of the test print


def variants(hw):
    return ["bin", "base"]


def magnet(hw, fits):
    m = hw["magnets"][0]
    return m["d"] + fits["joint_gap"]["magnet_pocket"]["value"], m["h"] + MAGNET_DEEP


# ---- Volumes from plane geometry, independent of the CAD

def area(x, y, r):
    return x * y - (4 - pi) * r * r


def simpson(f, a, b):
    """Exact here: f is quadratic at most."""
    return (b - a) / 6 * (f(a) + 4 * f((a + b) / 2) + f(b))


def half(profile, top, z):
    """Half width at z of an opening or foot, for one cell. top = half width where the profile ends."""
    x, low = top - sum(o for _, o in profile), 0.0
    for h, o in profile:
        if z <= low + h:
            return x + o * (z - low) / h
        x, low = x + o, low + h
    return x


def cell_area(h):
    return area(2 * h, 2 * h, h - CC)


def stack(profile, top, upto=99.0):
    """Volume of one cell's foot or opening, up to a height."""
    v, low = 0.0, 0.0
    for h, _ in profile:
        end = min(low + h, upto)
        if end > low:
            v += simpson(lambda z: cell_area(half(profile, top, z)), low + 1e-12, end)
        low += h
    return v


def shape(p):
    s = {"out_x": PITCH * p["units_x"] - PLAY, "out_y": PITCH * p["units_y"] - PLAY, "top": UNIT * p["units_h"], "z0": FOOT_H + p["floor_t"]}
    s["in_x"], s["in_y"], s["low"], s["r"] = s["out_x"] - 2 * p["wall"], s["out_y"] - 2 * p["wall"], s["top"] - BELOW, R - p["wall"]
    s["cell_x"], s["cell_y"] = ((s[k] - (n - 1) * p["div_t"]) / n for k, n in (("in_x", p["across"]), ("in_y", p["along"])))
    deep = s["low"] - s["z0"]
    s["label"] = min(p["label"], s["cell_y"] / 2, deep - 2) if p["label"] else 0.0
    s["scoop"] = min(p["scoop"], deep - 1, s["cell_y"] - s["label"]) if p["scoop"] else 0.0
    s["nose"] = s["top"] - (LIP_IN - p["wall"])  # where the lip's support starts to lean inwards
    s["high"] = s["top"] + p["lip"] * (sum(h for h, _ in LIP) - TIP)
    return s


def bow(y, r):
    """How far a rounded corner reaches in at distance y from the side it ends on."""
    return r - sqrt(max(0.0, r * r - (r - y) ** 2)) if y < r else 0.0


def free_width(p, s, j, y, z):
    """Open width along X at height z, y from the front of compartment j, between all dividers."""
    lean = max(0.0, z - s["nose"])
    v = j * (s["cell_y"] + p["div_t"]) + y       # from the inside of the front wall
    edge = min(v, s["in_y"] - v) - lean
    if edge <= 0:
        return 0.0
    rim, side = lean + bow(edge, s["r"] - lean), bow(min(y, s["cell_y"] - y), s["r"])
    total = 0.0
    for i in range(p["across"]):
        a = i * (s["cell_x"] + p["div_t"])
        total += max(0.0, min(a + s["cell_x"] - side, s["in_x"] - rim) - max(a + side, rim))
    return total


def room(p, n=1600, slices=40):
    """Volume of the open inside, below the bin's height."""
    s = shape(p)
    m, v, r, l, cy = min(s["nose"], s["low"]), 0.0, s["scoop"], s["label"], s["cell_y"]
    ys = [(cy / 2 * (1 - cos(pi * (k + 0.5) / n)), cy / 2 * (cos(pi * k / n) - cos(pi * (k + 1) / n))) for k in range(n)]
    for y, dy in ys:
        floor = s["z0"] + (r - sqrt(r * r - (r - y) ** 2) if y < r else 0.0)
        roof = s["low"] - SHELF - (y - cy + l) if l and y > cy - l else 99999.0
        v += p["along"] * dy * free_width(p, s, 0, y, s["z0"]) * max(0.0, min(m, roof) - floor)
        if m < s["low"]:
            dz = (s["low"] - m) / slices
            zs = [z for z in (m + (k + 0.5) * dz for k in range(slices)) if floor < z < roof]
            v += dy * dz * sum(free_width(p, s, j, y, z) for j in range(p["along"]) for z in zs)
    inner = lambda z: (lambda o: area(s["in_x"] - 2 * o, s["in_y"] - 2 * o, s["r"] - o))(max(0.0, z - s["nose"]))
    cuts = sorted({s["low"], max(s["low"], min(s["nose"], s["top"])), s["top"]})
    return v + sum(simpson(inner, a, b) for a, b in zip(cuts, cuts[1:]))


def bin_volume(p, hw, fits):
    s, d = shape(p), magnet(hw, fits)
    outer, cells = area(s["out_x"], s["out_y"], R), p["units_x"] * p["units_y"]
    v = cells * stack(FOOT, PITCH / 2 - PLAY / 2) + outer * (s["top"] - FOOT_H) - room(p) - p["magnets"] * cells * 4 * pi * d[0] ** 2 / 4 * d[1]
    low = 0.0
    for h, o in LIP if p["lip"] else []:         # around the opening, up to the flat top
        end = min(low + h, s["high"] - s["top"])
        inside = lambda z: (lambda t: area(s["out_x"] - 2 * t, s["out_y"] - 2 * t, R - t))(R + CC - half(LIP, R + CC, z))
        v += simpson(lambda z: outer - inside(z), low + 1e-12, end)
        low += h
    return v


def sized(p, hw, fits):
    s = shape(p)
    return bin_volume(p, hw, fits), (s["out_x"], s["out_y"], s["high"])


def base_sized(x, y):
    h = sum(a for a, _ in PLATE) - TIP
    return area(PITCH * x, PITCH * y, 4.0) * h - x * y * stack(PLATE, PITCH / 2, h), (PITCH * x, PITCH * y, h)


def clash(lower, lower_top, sink, high, nose=0.0):
    """[lower ring, upper ring]: overlap per cell of a foot sunk by `sink` below its place in an opening that ends at `high`.
    nose: how far below the opening's start its support is, which leans back at 45 degrees."""
    out, n = [], 40000
    wide = lambda z: half(lower, lower_top, z) if z > 0 else half(lower, lower_top, 0.0) - z
    for a, b in ((-nose, 1.5), (1.5, high)):
        dz = (b - a) / n
        zs = (a + (k + 0.5) * dz for k in range(n))
        out.append(sum(max(0.0, cell_area(half(FOOT, PITCH / 2 - PLAY / 2, z + sink)) - cell_area(wide(z))) for z in zs) * dz)
    return out


# ---- The CAD

def rounded(name, z, x, y, r, dist, op, body, taper=0, at=None, feature=None):
    """Extrude a rounded rectangle. x, y: its sides; at: its front left corner, else it is centred."""
    x0, y0 = at or (f"-({x})/2", f"-({y})/2")
    where = {"body_name": body} if op == "new" else {"targets": [body]}
    return [("sketch.create", {"plane": "XY", "offset": z, "name": f"{name} outline"}),
            ("sketch.rectangle.rounded", {"p0": [x0, y0], "p1": [f"{x0} + ({x})", f"{y0} + ({y})"], "radius": r}), ("sketch.finish", {}),
            ("solid.extrude", {"sketch": f"{name} outline", "distance": dist, "operation": op, "name": feature or name, **({"taper": f"{taper} deg"} if taper else {}), **where})]


def steps(name, profile, top, z, op, body, x="cell_x0", y="cell_y0"):
    """The profile for the first cell, step by step. top = half width of its upper edge."""
    c, low, inset = [], 0.0, sum(o for _, o in profile)
    for i, (h, o) in enumerate(profile, 1):
        w = 2 * (top - inset)
        c += rounded(f"{name} {i}", f"{z} + {low:g} mm", f"{w:.6g} mm", f"{w:.6g} mm", f"{top - inset - CC:.6g} mm", f"{h:g} mm", op, body,
                     45 if o else 0, at=(f"{x} - {w / 2:.6g} mm", f"{y} - {w / 2:.6g} mm"))
        low, inset = low + h, inset - o
    return c


def pattern(features, nx, dx, ny, dy, name):
    return ("solid.pattern.rectangular", {"features": features, "dir1": [1, 0, 0], "count1": nx, "spacing1": dx, "dir2": [0, 1, 0], "count2": ny, "spacing2": dy, "name": name})


def number(name, value, note, unit=None):
    return ("parameters.add", {"name": name, "expression": value, "comment": note, **({"unit": unit} if unit is not None else {})})


def cells():
    return [number("cell_x0", f"-(units_x - 1)*{PITCH / 2:g} mm", "Worked out: middle of the first grid cell"), number("cell_y0", f"-(units_y - 1)*{PITCH / 2:g} mm", "Worked out: middle of the first grid cell")]


def base_commands():
    h = sum(a for a, _ in PLATE) - TIP
    c = [number("units_x", "1", "Grid cells along X. Whole number, 1 to 6", ""), number("units_y", "1", "Grid cells along Y. Whole number, 1 to 6", "")] + cells()
    c += rounded("Plate", "0*units_x*1 mm", f"units_x*{PITCH:g} mm", f"units_y*{PITCH:g} mm", "4 mm", f"{h:g} mm", "new", "Base")
    c += steps("Opening", PLATE, PITCH / 2, "0*units_x*1 mm", "cut", "Base")
    return c + [pattern([f"Opening {i}" for i in (1, 2, 3)], "units_x", f"{PITCH:g} mm", "units_y", f"{PITCH:g} mm", "All openings")]


def commands(hw, fits, variant=DEFAULT):
    if variant == "base":
        return base_commands()
    hole_d, hole_h = magnet(hw, fits)
    notes = {"units_x": "Grid cells of 42 mm along X", "units_y": "Grid cells of 42 mm along Y", "units_h": "Height in units of 7 mm, without the lip", "across": "Compartments side by side, along X",
             "along": "Compartments behind each other, along Y", "lip": "1 = lip on top, so another bin can stand on it. 0 = flat top", "magnets": "1 = four holes for 6 x 2 magnets under each cell",
             "wall": "Outside walls", "div_t": "Dividers", "floor_t": "Floor above the feet. 2.25 puts it at 7, one height unit",
             "scoop": "Radius of the curved floor at the front of each compartment. 0 = none. Made smaller where it doesn't fit", "label": "Depth of the label shelf at the back of each compartment. 0 = none. Made smaller where it doesn't fit"}
    c = [number(k, str(v), "{}. Whole number, {} to {}".format(notes[k], *WHOLE_RANGES[k]), "") for k, v in WHOLE.items()]
    c += [number(k, f"{v} mm", "{}. Range {:g} to {:g}".format(notes[k], *RANGES[k][:2])) for k, v in SIZE.items()] + cells()
    lip_h = sum(h for h, _ in LIP)
    c += [number(n, e, "Worked out: " + note) for n, e, note in [
        ("out_x", f"units_x*{PITCH:g} mm - {PLAY} mm", "outside width"), ("out_y", f"units_y*{PITCH:g} mm - {PLAY} mm", "outside depth"),
        ("top", f"units_h*{UNIT:g} mm", "height without the lip"), ("low", f"top - {BELOW} mm", "top of dividers and label shelves"), ("z0", f"{FOOT_H:g} mm + floor_t", "height of the floor"),
        ("in_x", "out_x - 2*wall", "inside width"), ("in_y", "out_y - 2*wall", "inside depth"),
        ("comp_x", "(in_x - (across - 1)*div_t)/across", "width of a compartment"), ("comp_y", "(in_y - (along - 1)*div_t)/along", "depth of a compartment"),
        ("shelf", "if(gt(label; 0 mm); min(label; comp_y/2; low - z0 - 2 mm); 0.5 mm)", "depth of the label shelf used"),
        ("shelf_t", f"if(gt(label; 0 mm); {SHELF} mm; 0.1 mm)", "front edge of the label shelf"),
        ("shelf_z", "if(gt(label; 0 mm); low; z0 - 0.1 mm)", "top of the label shelf. Without one it is hidden in the floor"),
        ("curve", "if(gt(scoop; 0 mm); min(scoop; low - z0 - 1 mm; comp_y - if(gt(label; 0 mm); shelf; 0 mm)); 0.8 mm)", "radius of the scoop used"),
        ("curve_z", "if(gt(scoop; 0 mm); z0; z0 - 0.85 mm)", "bottom of the scoop. Without one it is hidden in the floor"),
        ("lean", f"{LIP_IN:g} mm - wall", "how far the lip reaches in past the wall, and the height of its support"),
        ("high", f"top + lip*{lip_h - TIP:g} mm", "height with the lip"),
        ("magnet_top", f"if(gt(magnets; 0.5); {hole_h:g} mm; -0.5 mm)", "top of the magnet holes. Below the bin if there are none")]]
    grid = lambda f, name: pattern(f, "units_x", f"{PITCH:g} mm", "units_y", f"{PITCH:g} mm", name)
    each = lambda f, name: pattern(f, "across", "comp_x + div_t", "along", "comp_y + div_t", name)
    c += rounded("Body", f"{FOOT_H:g} mm + 0*top", "out_x", "out_y", f"{R} mm", f"top - {FOOT_H:g} mm", "new", "Bin")
    foot = steps("Foot", FOOT, PITCH / 2 - PLAY / 2, "0*top", "join", "Bin")
    each_step = len(foot) // 3
    c += foot[2 * each_step:] + foot[each_step:2 * each_step] + foot[:each_step]      # from the body down, so that each step touches it
    c.append(grid(["Foot 3", "Foot 2", "Foot 1"], "All feet"))
    c += rounded("Above dividers", "low", "in_x", "in_y", f"{R} mm - wall", "top - low", "cut", "Bin")
    c += rounded("Compartment", "z0", "comp_x", "comp_y", f"{R} mm - wall", "low - z0", "cut", "Bin", at=("-in_x/2", "-in_y/2"))
    c.append(each(["Compartment"], "All compartments"))
    y, z, e = "(-in_y/2)", "curve_z", "0.2 mm"
    k = 1 - sqrt(0.5)
    c += [("sketch.create", {"plane": "YZ", "offset": f"-in_x/2 - {e}", "name": "Scoop outline"}),
          ("sketch.line", {"points": [[y, f"{z} + curve"], [f"{y} - {e}", f"{z} + curve"], [f"{y} - {e}", f"{z} - {e}"], [f"{y} + curve", f"{z} - {e}"], [f"{y} + curve", z]]}),
          ("sketch.arc.three_point", {"start": [f"{y} + curve", z], "end": [y, f"{z} + curve"], "through": [f"{y} + curve*{k:.12f}", f"{z} + curve*{k:.12f}"]}),
          ("sketch.finish", {}), ("solid.extrude", {"sketch": "Scoop outline", "distance": f"comp_x + 2*{e}", "operation": "join", "targets": ["Bin"], "name": "Scoop"}), each(["Scoop"], "Scoops")]
    y = "(-in_y/2 + comp_y)"
    c += [("sketch.create", {"plane": "YZ", "offset": f"-in_x/2 - {e}", "name": "Label outline"}),
          ("sketch.line", {"points": [[f"{y} - shelf", "shelf_z"], [f"{y} - shelf", "shelf_z - shelf_t"], [f"{y} + {e}", f"shelf_z - shelf_t - shelf - {e}"], [f"{y} + {e}", "shelf_z"]], "closed": True}),
          ("sketch.finish", {}), ("solid.extrude", {"sketch": "Label outline", "distance": f"comp_x + 2*{e}", "operation": "join", "targets": ["Bin"], "name": "Label shelf"}), each(["Label shelf"], "Label shelves")]
    c += rounded("Outside", "0*top", "out_x", "out_y", f"{R} mm", "top", "intersect", "Bin")        # takes off what sticks out at the rounded corners
    # The lip, with a support that leans inwards at 45 degrees below it.
    c += rounded("Lip", "top - lean", "out_x", "out_y", f"{R} mm", f"lean + {lip_h:g} mm", "new", "Lip")
    c += rounded("Lip support", "top - lean", "in_x", "in_y", f"{R} mm - wall", "lean", "cut", "Lip", -45)
    low, inset = 0.0, LIP_IN
    for i, (h, o) in enumerate(LIP, 1):
        c += rounded(f"Lip opening {i}", f"top + {low:g} mm", f"out_x - {2 * inset:g} mm", f"out_y - {2 * inset:g} mm", f"{R - inset:g} mm", f"{h:g} mm", "cut", "Lip", 45 if o else 0)
        low, inset = low + h, inset - o
    c += [("solid.combine", {"target": "Bin", "tools": ["Lip"], "operation": "join", "name": "Join lip"}),
          ("solid.box", {"length": "out_x + 2 mm", "width": "out_y + 2 mm", "height": "10 mm", "corner": ["-out_x/2 - 1 mm", "-out_y/2 - 1 mm", "high"], "operation": "cut", "targets": ["Bin"], "name": "Flat top"})]
    at = PITCH / 2 - PLAY / 2 - sum(o for _, o in FOOT) - MAGNET_IN
    names = []
    for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)), 1):
        names.append(f"Magnet hole {i}")
        c.append(("solid.cylinder", {"diameter": hole_d, "height": "magnet_top + 1 mm", "base": [f"cell_x0 + {a * at:g} mm", f"cell_y0 + {b * at:g} mm", "-1 mm"], "operation": "cut", "targets": ["Bin"], "name": names[-1]}))
    c.append(grid(names, "Magnet holes"))
    c += [("config.column", {"param": k}) for k in DEFAULTS]
    return c + [("config.row", {"name": n, "values": {f"param:{k}": value(k, {**DEFAULTS, **over}[k]) for k in DEFAULTS}}) for n, over in PRESETS.items()]


def value(k, v):
    return str(v) if k in WHOLE else f"{v} mm"


def insert(over=None, preset="1x1x3", name="Bin", **where):
    return ("component.insert_design", {"path": "part.sc", "configuration": preset, "name": name, "parameters": {k: value(k, v) for k, v in (over or {}).items()}, **where})


def base(x=1, y=1, **where):
    return ("component.insert_design", {"path": "part-base.sc", "name": "Plate", "parameters": {"units_x": str(x), "units_y": str(y)}, **where})


def move(x, y, z, body="Bin"):
    return ("solid.move", {"bodies": [body], "translate": [round(v, 9) for v in (x, y, z)]})


def screw(name, head_d, head_h, d, long, x, y, z):
    """Lying along Y, head to the front, touching z with its head."""
    c = lambda dia, start, l, **how: ("solid.cylinder", {"diameter": dia, "height": l, "base": [x, start, z + head_d / 2], "axis": [0, 1, 0], **how})
    return [c(head_d, y, head_h, operation="new", body_name=name), c(d, y + head_h - 0.1, long + 0.1, operation="join", targets=[name])]


def m3_lying(hw, p, x=0.0, y=0.0, z=0.0):
    """One M3 screw of each length, each in its own compartment."""
    s, m = shape(p), next(v for v in hw["screws"]["sizes"] if v["thread"] == "M3")
    out = []
    for i, long in enumerate(sorted(m["lengths"], key=float)[:p["across"]]):
        middle = -s["in_x"] / 2 + s["cell_x"] / 2 + i * (s["cell_x"] + p["div_t"])
        out += screw(f"Screw {i + 1}", m["head_d"], m["head_h"], 3.0, float(long), x + middle, y - s["in_y"] / 2 + s["scoop"] + 0.5, z + s["z0"] + 0.01)
    return out


def checks(hw, fits):
    full = lambda over: {**DEFAULTS, **over}
    want = lambda p: {"Bin": sized(p, hw, fits)}
    for n, over in PRESETS.items():
        yield f"preset {n}", [insert(preset=n)], want(full(over))
    low, high = ({k: RANGES[k][i] for k in SIZE} for i in (0, 1))
    cases = {"low end of every size, 2 units high": {**low, "units_h": 2}, "high end of every size, 2 units high": {**high, "units_h": 2, "magnets": 1}, "high end of every size, 12 units high": {**high, "units_h": 12, "units_x": 2, "units_y": 2, "magnets": 1},
             "3 x 2 cells, 4 x 3 compartments, scoops and labels": {"units_x": 3, "units_y": 2, "units_h": 6, "across": 4, "along": 3, "scoop": 10.0, "label": 12.0, "magnets": 1},
             "thin walls, thick dividers, scoop only": {"wall": 0.8, "div_t": 3.0, "across": 2, "units_x": 2, "scoop": 12.0}, "label only, flat top": {"label": 12.0, "lip": 0}, "flat top": {"lip": 0},
             "6 x 1, 8 compartments": {"units_x": 6, "across": 8, "units_h": 3}, "1 x 6, 8 behind each other": {"units_y": 6, "along": 8, "units_h": 3}, "largest box": {"units_x": 6, "units_y": 6, "units_h": 12}}
    for n, over in cases.items():
        yield n, [insert(over)], want(full(over))
    for x, y in ((1, 1), (3, 2), (6, 6)):
        yield f"baseplate {x} x {y}", [base(x, y)], {"Base": base_sized(x, y)}

    # The fit. At rest every gap is 0.25 sideways; sunk by 0.35 the slopes touch.
    touch = ("inspect.interference", {})
    both = lambda a, b: ("solid.combine", {"target": a, "tools": [b], "operation": "intersect", "name": "What overlaps"})
    rest, plate_h = 0.35, base_sized(1, 1)[1][2]
    c = [base(), insert(), touch]
    for x, y in ((0.245, 0), (-0.49, 0), (0.245, 0.245), (0, -0.49), (0, 0.245)):
        c += [move(x, y, 0), touch]
    yield "a bin on the baseplate has 0.25 of play to each side", c, {"Base": base_sized(1, 1), **want(DEFAULTS)}
    yield "it could sink 0.345 before its slopes touch", [base(), insert(), move(0, 0, 0.005 - rest), touch], None
    lower, upper = clash(PLATE, PITCH / 2, rest + 0.05, plate_h)
    yield "and touches both slopes all round at 0.40", [base(), insert(), move(0, 0, -rest - 0.05), both("Base", "Bin")], {"Base": lower, "Base (1)": upper}
    over = {"units_x": 3, "units_y": 2, "magnets": 1, "across": 3}
    yield "a 3 x 2 bin on a 3 x 2 baseplate", [base(3, 2), insert(over), touch], {"Base": base_sized(3, 2), **want(full(over))}
    yield "two bins side by side on one baseplate", [base(2, 1), insert(name="A", translate=[-21, 0, 0]), insert(name="B", translate=[21, 0, 0]), touch], None
    # Stacking: the lip is the same shape, so the upper bin comes to rest 0.35 lower than a whole number of units.
    top, d = shape(DEFAULTS)["top"], full(PRESETS["screws 2x1x4"])
    yield "a bin stands on another, 0.345 below its nominal height", [insert(name="A"), insert(name="B", translate=[0, 0, top + 0.005 - rest]), touch], None
    lower, upper = clash(LIP, PITCH / 2 - PLAY / 2, rest + 0.05, sum(h for h, _ in LIP) - TIP, 0.2)
    yield "and rests on the lip all round there", [insert(name="A"), insert(name="B", translate=[0, 0, top - rest - 0.05]), both("Bin", "Bin (2)")], {"Bin": lower, "Bin (1)": upper}
    yield "one that stands on dividers and label shelves doesn't touch them", [insert(preset="screws 2x1x4", name="A"), insert(preset="2x1x3", name="B", translate=[0, 0, shape(d)["top"] + 0.005 - rest]), touch], None
    # Magnets where the drawing has them, and the screws of the preset.
    m, at = hw["magnets"][0], 13.0               # 35.6 / 2 - 4.8
    pins = [("solid.cylinder", {"diameter": magnet(hw, fits)[0] - 0.01, "height": m["h"], "base": [21 * i + a * at, b * at, 0], "operation": "new", "body_name": f"Magnet {i}{a}{b}"}) for i in (-1, 1) for a in (-1, 1) for b in (-1, 1)]
    yield "magnets in all holes of a 2 x 1 bin", [insert({"units_x": 2, "magnets": 1})] + pins + [touch], None
    yield "M3 screws of 8, 12, 16 and 20 lie in the compartments of the screw bin", [insert(preset="screws 2x1x4")] + m3_lying(hw, d) + [touch], None


def printable(hw, fits):
    """A one-cell baseplate and two low bins: one to try on the plate, the other to stack."""
    p = {**DEFAULTS, **PRESETS["test 1x1x2"]}
    c = [base(), insert(preset="test 1x1x2", name="Bin 1", translate=[50, 0, 0]), insert(preset="test 1x1x2", name="Bin 2", translate=[100, 0, 0])]
    return c, {"Base": base_sized(1, 1), "Bin": sized(p, hw, fits), "Bin (2)": sized(p, hw, fits)}


def assembled(hw, fits):
    """The screw bin on a 2 x 2 baseplate, with a pair of stacked bins behind it and one cell free."""
    d = {**DEFAULTS, **PRESETS["screws 2x1x4"]}
    return [base(2, 2), insert(preset="screws 2x1x4", name="Screw bin", translate=[0, -21, 0]), insert(name="Lower", translate=[21, 21, 0]), insert(name="Upper", translate=[21, 21, 21 - 0.34])] + m3_lying(hw, d, 0, -21)


def SECTION(hw, fits):
    """Through the last compartment and the stacked bins."""
    s = shape({**DEFAULTS, **PRESETS["screws 2x1x4"]})
    return f"x={s['in_x'] / 2 - s['cell_x'] / 2:.3f}"
