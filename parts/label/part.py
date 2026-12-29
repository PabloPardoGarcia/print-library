"""Label: text that the project sets when it inserts the part, raised, sunk, filled level, or on a plate of its own.

z = 0 is the surface that carries the text, +Z points out of it, and the text is centred on the origin and reads along +X.
The words are a text parameter. Each letter would be a loose body, and their number changes with the words, so a slab joins them:
hidden in the surface for raised text, in the air above it for sunk text. The slab is a bounding box, so it follows the words.
SolidCraft can only box in whole bodies: a first copy of the text, the ruler, is made 10 mm down, boxed in, and cut away again.
"""
from math import pi

# No MIN_WALL: the strokes of letters are thin by nature. The card gives the smallest text that slices well
DEFAULT = "raised"                               # part.sc; the others are part-<name>.sc
FONT = {"font": "Arial", "bold": True}
RANGES = {"cap_h": (3.0, 40.0), "relief": (0.2, 1.2), "base": (0.2, 1.0)}
PLATE = {"margin": (2.0, 10.0), "plate_t": (0.8, 4.0), "corner_r": (0.5, 3.0)}      # ranges of the plate version only
DEFAULTS = {"words": "Label", "cap_h": 6.0, "relief": 0.6, "base": 0.4}
PLATE_DEFAULTS = {"margin": 3.0, "plate_t": 1.6, "corner_r": 1.5}
DOWN, OUT, LAYER = 10.0, 1.0, 0.2                # ruler's depth; how far a cut reaches out of the surface; layer height
WARNINGS = {"Ruler gone": "it is there to be cut away completely"}
# Printed area, left, right, lower and upper edge of words in Arial Bold, for a capital height of 1, seen from the middle of the text.
# From the font file's own outlines and letter widths (read with fontTools), not from SolidCraft: they check what it draws. SolidCraft
# doesn't move pairs such as AV closer together (kerning): with kerning "AV 24:7%" would be 0.10 narrower.
INK = {"Label": (1.526343, -1.717258, 1.728172, -0.516371, 0.5), "Fuse box 3": (2.652315, -3.545703, 3.588677, -0.517053, 0.504093),
       "i": (0.17285, -0.093793, 0.097885, -0.5, 0.5), "Ag": (0.915903, -0.931105, 0.841746, -0.793997, 0.5),
       "AV 24:7%": (2.358955, -3.183492, 3.118008, -0.540246, 0.517053)}
LETTERS = {"Label": 5, "Fuse box 3": 8, "i": 2, "Ag": 2}                            # loose pieces of the level filling
TEST = [3.0, 4.0, 5.0, 6.0]                      # capital heights of the test plate, raised on the left and sunk on the right
BAR = 0.169                                      # width of the level stroke of a capital H, for a capital height of 1


def variants(hw):
    return ["raised", "sunk", "flush", "plate"]


def full(p=None, version="raised"):
    """Only the raised version has the hidden slab, and only the plate a margin."""
    return {k: v for k, v in {**DEFAULTS, **(PLATE_DEFAULTS if version == "plate" else {}), **(p or {})}.items() if k != "base" or version == "raised"}


def units(p):
    return {k: v if k == "words" else f"{v} mm" for k, v in p.items()}


def volumes(p, version="raised"):
    """{body: (volume, size)}. The level filling is one body per loose piece: only their sum is known."""
    area, x0, x1, y0, y1 = (v * (p["cap_h"] ** 2 if i == 0 else p["cap_h"]) for i, v in enumerate(INK[p["words"]]))
    text = area * p["relief"]
    if version == "plate":
        w, h = x1 - x0 + 2 * p["margin"], p["cap_h"] + 2 * p["margin"]
        return {"Label": ((w * h - (4 - pi) * p["corner_r"] ** 2) * p["plate_t"] + text, (w, h, p["plate_t"] + p["relief"]))}
    deep = p["base"] if version == "raised" else OUT
    return {"Add" if version == "raised" else "Cut": ((x1 - x0) * (y1 - y0) * deep + text, (x1 - x0, y1 - y0, deep + p["relief"]))}


def commands(hw, fits, version="raised", sizes=None):
    p = full(sizes, version)
    ranges = {**RANGES, **PLATE}
    notes = {"cap_h": "Height of a capital letter.", "relief": "How far the text stands out, or how deep it is sunk. Whole layers.",
             "base": "Thickness of the hidden slab that joins the letters. The surface must be at least this thick.",
             "margin": "Plate around the text.", "plate_t": "Plate under the text. Whole layers.", "corner_r": "Rounding of the plate's corners. Less than half its height."}
    c = [("parameters.add", {"name": "words", "expression": p["words"], "unit": "text", "comment": "The text. Set it when inserting the part"})]
    c += [("parameters.add", {"name": k, "expression": f"{p[k]} mm", "comment": "{} Range {:g} to {:g}".format(notes[k], *ranges[k])}) for k in p if k != "words"]
    c += [("parameters.add", {"name": "stroke", "expression": f"{BAR}*cap_h", "comment": "Worked out: level stroke of a capital H. Raised text needs 0.65 or more, see the card"})]
    if version == "plate":
        c.append(("parameters.add", {"name": "swap_layer", "expression": f"plate_t/{LAYER} mm + 1", "comment": f"Worked out: first layer in the second colour, with {LAYER} mm layers"}))

    def text(name, z):
        return [("sketch.create", {"plane": "XY", "name": name, **({"offset": z} if z else {})}),
                ("sketch.text", {"text_expression": "words", "at": [0, 0], "height": "cap_h", "align": "center", "vertical_align": "middle", **FONT}), ("sketch.finish", {})]

    def slab(body, low, high, x="0 mm", y="0 mm"):
        """A box from low to high around the ruler, with margins. Then the ruler goes."""
        return [("solid.bounding_solid", {"margins": [x, x, y, y, f"-({low}) - {DOWN} mm", f"({high}) + {DOWN - 1} mm"], "body_name": body, "name": "Slab"}),
                ("solid.box", {"length": 1000, "width": 400, "height": 3, "corner": [-500, -200, -DOWN - 1], "operation": "cut", "name": "Ruler gone"})]
    c += text("Ruler", f"-{DOWN} mm") + [("solid.extrude", {"sketch": "Ruler", "distance": "1 mm", "operation": "new", "body_name": "Ruler", "name": "Ruler body"})]
    if version == "plate":
        # Boxed in too high on purpose, then cut to a height that depends on cap_h only: labels with and without a g are equally high.
        x = [INK[p["words"]][i] * p["cap_h"] + s * p["margin"] for i, s in ((1, -1), (2, 1))]
        y, z = p["cap_h"] / 2 + p["margin"], -p["plate_t"] / 2
        c += [*slab("Label", "-plate_t", "0 mm", "margin", "cap_h + margin"),
              ("solid.box", {"length": 1000, "width": "cap_h + 2*margin", "height": "plate_t", "corner": [-500, "-cap_h/2 - margin", "-plate_t"], "operation": "intersect", "targets": ["Label"], "name": "Plate height"}),
              ("solid.fillet", {"edges": [[a, b, z] for a in x for b in (-y, y)], "radius": "corner_r", "body": "Label", "name": "Corners"})]
    elif version == "raised":
        c += slab("Add", "-base", "0 mm")
    else:
        c += slab("Cut", "0 mm", f"{OUT} mm")
    body = {"raised": "Add", "plate": "Label"}.get(version, "Cut")
    c += text("Text", None) + [("solid.extrude", {"sketch": "Text", "distance": "relief" if version in ("raised", "plate") else "-relief", "operation": "join", "targets": [body], "name": "Text body"})]
    if version == "flush":
        c += text("Filling", None) + [("solid.extrude", {"sketch": "Filling", "distance": "-relief", "operation": "new", "body_name": "Inlay", "name": "Inlay body"})]
    return c


def insert(p, version="raised", name="Label", **where):
    return ("component.insert_design", {"path": "part.sc" if version == DEFAULT else f"part-{version}.sc", "name": name, "parameters": units({k: v for k, v in p.items() if k != "base" or version == "raised"}), **where})


def box(name, lo, hi, op="new", body=None):
    where = {"body_name": body or name} if op == "new" else {"targets": [body]}
    return ("solid.box", {**dict(zip(("length", "width", "height"), (h - l for l, h in zip(lo, hi)))), "corner": list(lo), "operation": op, "name": name, **where})


def combine(target, tool, op):
    return ("solid.combine", {"target": target, "tools": [tool], "operation": op})


def checks(hw, fits):
    for version in ("raised", "sunk", "plate"):
        ranges = {**RANGES, **(PLATE if version == "plate" else {})}
        low, high = ({k: v[i] for k, v in ranges.items()} for i in (0, 1))
        for what, p in [(f'"{w}"', {"words": w}) for w in INK] + [("low end of every range", low), ("high end of every range", high)]:
            p = full(p, version)
            yield f"{version}, {what}: one body, sized by the words", [insert(p, version)], volumes(p, version)

    # Which way round, and where. Of an L, the right half is only its foot, below the middle.
    cap, foot, stem, wide = 1466, 247, 1189, 1251                # from the font's outline of the L, in font units
    k = 20.0 / cap
    want = ((stem - wide / 2) * k, foot * k, 1.0)
    yield "an L stands upright, reads along +X and is centred", [insert({"words": "L", "cap_h": 20.0, "relief": 1.0}), box("Left", (-50, -50, -5), (0, 50, 5), "cut", "Add"),
                                                               box("Slab", (-50, -50, -5), (50, 50, 0), "cut", "Add")], {"Add": (want[0] * want[1] * want[2], want)}

    p = full({"words": "Fuse box 3"})
    area = INK["Fuse box 3"][0] * p["cap_h"] ** 2
    block = box("Block", (-30, -10, -5), (30, 10, 0))
    solid = 60 * 20 * 5
    yield "raised on a block: the slab disappears in it", [block, insert(p), combine("Block", "Add", "join")], {"Block": (solid + area * p["relief"], (60, 20, 5 + p["relief"]))}
    side = [1, 0, 0, 0, 0, 0, -1, -10, 0, 1, 0, -2.5]             # on the wall that faces -Y, reading along X
    small = {**p, "cap_h": 3.0}
    yield "sunk in a wall that stands upright", [block, insert(small, "sunk", matrix=side), combine("Block", "Cut", "cut")], {
        "Block": (solid - area / 4 * p["relief"], (60, 20, 5))}
    yield "the project changes the words afterwards", [block, insert({"words": "i"}, "sunk"), combine("Block", "Cut", "cut"), (
        "component.set_link_parameters", {"component": "Label", "parameters": {"words": "Fuse box 3"}, "merge": True})], {"Block": (solid - area * p["relief"], (60, 20, 5))}
    fill = [f"Inlay ({i})" if i > 1 else "Inlay" for i in range(1, LETTERS["Fuse box 3"] + 1)]
    level = [block, insert(p, "flush"), combine("Block", "Cut", "cut")]
    yield "level: the filling doesn't overlap the block", level + [("inspect.interference", {})], None
    yield "level: with its filling the block is whole again", level + [("solid.combine", {"target": "Block", "tools": fill, "operation": "join"})], {"Block": (solid, (60, 20, 5))}
    yield "two labels in one design", [block, insert(p, name="One", translate=[0, 5, 0]), insert(small, name="Two", translate=[0, -5, 0]),
                                       ("solid.combine", {"target": "Block", "tools": ["Add", "Add (2)"], "operation": "join"})], {"Block": (solid + area * 1.25 * p["relief"], (60, 20, 5 + p["relief"]))}


def printable(hw, fits):
    """Raised on the left, sunk on the right, a row for each capital height."""
    c, y, rows = [], 0.0, []
    for i, cap in enumerate(TEST, 1):
        y += 2.5 + cap / 2
        rows.append((i, cap, y))
        y += 2.5 + cap / 2
    wide = max(TEST) * 4.0 + 4
    c.append(box("Plate", (-wide, 0, 0), (wide, y, 1.6)))
    adds, cuts = [], []
    for i, cap, at in rows:
        words = {"words": f"{cap:g} aeg5", "cap_h": cap}
        c += [insert(words, "raised", f"Raised {i}", translate=[-wide / 2, at, 1.6]), insert(words, "sunk", f"Sunk {i}", translate=[wide / 2, at, 1.6])]
        adds.append("Add" if i == 1 else f"Add ({i})")
        cuts.append("Cut" if i == 1 else f"Cut ({i})")
    return c + [("solid.combine", {"target": "Plate", "tools": adds, "operation": "join"}), ("solid.combine", {"target": "Plate", "tools": cuts, "operation": "cut"})], None


def assembled(hw, fits):
    """A box with sunk text on its front and a raised and a level one on top, and a plate lying before it."""
    front = [1, 0, 0, 35, 0, 0, -1, 0, 0, 1, 0, 12]
    c = [box("Box", (0, 0, 0), (70, 45, 24)), insert({"words": "Fuse box 3", "cap_h": 8.0}, "sunk", "Front", matrix=front), combine("Box", "Cut", "cut"),
         insert({"words": "Label", "cap_h": 10.0, "relief": 1.0}, "raised", "Top", translate=[35, 32, 24]), box("Hidden slab", (0, 0, 20), (70, 45, 24), "cut", "Add"),
         insert({"words": "Level", "cap_h": 10.0}, "flush", "Level", translate=[35, 13, 24]), combine("Box", "Cut", "cut"),
         insert({"words": "On a plate", "cap_h": 7.0}, "plate", "Plate", translate=[35, -22, 1.6])]
    return c
