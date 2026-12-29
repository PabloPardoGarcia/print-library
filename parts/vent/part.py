"""Grille of parallel slots, for a floor or an upright wall. One Cut body, no Add.

The origin is in the middle of the grille, on the outside face. +Z points out; +Y is up when the grille is in a wall.
"""
RANGES = {"width": (10.0, 200.0), "height": (10.0, 200.0), "slot_w": (1.5, 6.0), "bar_w": (1.0, 5.0), "slot_l": (15.0, 60.0), "thickness": (1.0, 20.0), "above": (0.2, 5.0)}
DEFAULTS = {"width": 40.0, "height": 40.0, "slot_w": 2.5, "bar_w": 1.6, "slot_l": 40.0, "thickness": 5.0, "above": 0.5}
PRESETS = {"wall": 1, "floor": 0}                # pointed ends, or square
NOZZLE = 0.4
assert RANGES["bar_w"][0] >= 2 * NOZZLE          # a bar is never thinner than two printed lines
MIN_WALL = 1.6                                   # the bars of the test print


def slots(p, pointed):
    """Every slot as a list of corners, placed one by one. Doesn't use the part's own formulas."""
    w, bar = p["slot_w"], p["bar_w"]
    xs, x = [], 0.0
    while x + w <= p["width"] + 1e-9:            # as many as fit
        xs.append(x)
        x += w + bar
    spare = p["width"] - (xs[-1] + w)
    rows = 1                                     # as few rows as keep every slot short enough
    while (p["height"] - (rows - 1) * bar) / rows > p["slot_l"] + 1e-9:
        rows += 1
    long, tip = (p["height"] - (rows - 1) * bar) / rows, w / 2 if pointed else 0.0
    out = []
    for x in xs:
        for j in range(rows):
            x0, y0 = x + spare / 2 - p["width"] / 2, j * (long + bar) - p["height"] / 2
            out.append([(x0, y0), (x0 + w, y0), (x0 + w, y0 + long - tip), (x0 + w / 2, y0 + long), (x0, y0 + long - tip)])
    return out


def area(corners):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(corners, corners[1:] + corners[:1]))) / 2


def open_area(p, pointed):
    return sum(area(s) for s in slots(p, pointed))


def expected(p, pointed):
    """Volume and outside size of Cut."""
    xs, ys = zip(*(c for s in slots(p, pointed) for c in s))
    wide, high = max(xs) - min(xs), max(ys) - min(ys)
    return open_area(p, pointed) * p["thickness"] + wide * high * p["above"], (wide, high, p["thickness"] + p["above"])


def commands(hw, fits, over=None, pointed=1):
    d = {**DEFAULTS, **(over or {})}
    notes = {"width": "Room for the grille, across the slots. The slots are centred in it", "height": "Height of the grille, along the slots", "slot_w": "Width of a slot",
             "bar_w": "Plastic between slots, both ways. At least two printed lines", "slot_l": "Longest slot allowed. A higher grille gets more rows, with a bar_w between them",
             "thickness": "How far the slots go in from the surface", "above": "Space cleared outside the surface. It joins the slots into one body"}
    c = [("parameters.add", {"name": k, "expression": f"{v} mm", "comment": "{}. Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c.append(("parameters.add", {"name": "pointed", "expression": str(pointed), "unit": "", "comment": "1 = slots end in a 45 degree point at +Y, for a wall. 0 = square ends, for a floor. Set by the preset"}))
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **({"unit": u} if u is not None else {})}) for n, e, u, note in [
        ("count", "max(1; floor((width + bar_w)/(slot_w + bar_w) + 0.000001))", "", "slots side by side"),
        ("rows", "max(1; ceil((height + bar_w)/(slot_l + bar_w) - 0.000001))", "", "rows of slots"),
        ("long", "(height - (rows - 1)*bar_w)/rows", None, "length of each slot, with its point"),
        ("across", "count*slot_w + (count - 1)*bar_w", None, "width the slots really take up"),
        ("tip", "pointed*slot_w/2", None, "height of the point"),
        ("open_area", "count*rows*slot_w*(long - tip/2)", "mm²", "open area of the grille")]]
    x, y = "across/2", "height/2"
    c += [("solid.box", {"length": "across", "width": "height", "height": "above", "corner": [f"-{x}", f"-{y}", 0], "operation": "new", "name": "Outside", "body_name": "Cut"}),
          ("sketch.create", {"plane": "XY", "name": "First slot"}),
          ("sketch.line", {"points": [[f"-{x}", f"-{y}"], [f"-{x} + slot_w", f"-{y}"], [f"-{x} + slot_w", f"-{y} + long - tip"], [f"-{x} + slot_w/2", f"-{y} + long"], [f"-{x}", f"-{y} + long - tip"]], "closed": True}),
          ("sketch.finish", {}),
          ("solid.extrude", {"sketch": "First slot", "distance": "-thickness", "operation": "join", "targets": ["Cut"], "name": "Slot"}),
          ("solid.pattern.rectangular", {"features": ["Slot"], "dir1": [1, 0, 0], "count1": "count", "spacing1": "slot_w + bar_w", "dir2": [0, 1, 0], "count2": "rows", "spacing2": "long + bar_w", "name": "All slots"}),
          ("config.column", {"param": "pointed"})]
    return c + [("config.row", {"name": n, "values": {"param:pointed": str(v)}}) for n, v in PRESETS.items()]


def insert(p, preset, **where):
    return ("component.insert_design", {"path": "part.sc", "configuration": preset, "name": f"Vent {preset}", "parameters": {k: f"{v} mm" for k, v in p.items()}, **where})


def checks(hw, fits):
    d = DEFAULTS
    low, high = ({k: x[i] for k, x in RANGES.items()} for i in (0, 1))
    cases = [("default", d), ("low end of every range", low), ("high end of every range", high),
             ("exactly filled", {**d, "width": 10 * 2.5 + 9 * 1.6}), ("just too narrow for one more", {**d, "width": 10 * 2.5 + 9 * 1.6 - 0.01}),
             ("one slot", {**d, "width": 10.0, "slot_w": 6.0, "bar_w": 5.0}), ("three rows", {**d, "height": 100.0}),
             ("shortest slots for their width", {**d, "height": 15.1, "slot_l": 15.0, "slot_w": 6.0, "bar_w": 5.0}), ("thin bars, wide slots", {**low, "slot_w": 6.0, "width": 60.0, "height": 60.0})]
    for what, p in cases:
        for preset, pointed in PRESETS.items():
            yield f"{preset}, {what}: {len(slots(p, pointed))} slots", [insert(p, preset)], {"Cut": expected(p, pointed)}
    # open_area is read back by building a bar with it: 1 x 1 mm across, as many mm long as the area has mm2.
    for what, p in cases:
        for preset, pointed in PRESETS.items():
            c = commands(hw, fits, p, pointed) + [("solid.box", {"length": "open_area/(1 mm)", "width": 1, "height": 1, "corner": [0, 0, 50], "body_name": "Area"})]
            yield f"{preset}, {what}: open_area is {open_area(p, pointed):.1f} mm2", c, {"Cut": expected(p, pointed), "Area": open_area(p, pointed)}


def printable(hw, fits):
    """A corner of a box: one grille in the floor and one in the wall, each cut from its outside."""
    t, size = 2.4, 50.0
    p = {**DEFAULTS, "width": 38.0, "height": 38.0, "slot_l": 20.0, "thickness": t}
    c = [("solid.box", {"length": size, "width": size, "height": t, "corner": [0, 0, 0], "body_name": "Vent test"}),
         ("solid.box", {"length": size, "width": t, "height": size, "corner": [0, size - t, 0], "operation": "join", "targets": ["Vent test"], "name": "Wall"}),
         insert(p, "floor", translate=[size / 2, (size - t) / 2, 0], axis=[1, 0, 0], angle="180 deg"),
         insert(p, "wall", matrix=[-1, 0, 0, size / 2, 0, 0, 1, size, 0, 1, 0, (size + t) / 2]),
         ("solid.combine", {"target": "Vent test", "tools": ["Cut", "Cut (2)"], "operation": "cut"})]
    return c, {"Vent test": (size * size * t + size * (size - t) * t - t * (open_area(p, 0) + open_area(p, 1)), (size, size, size))}
