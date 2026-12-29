"""Two-piece clamp around a round pole, closed with two M3 screws and nuts. Bodies `Base`, with the mounting face, and `Cap`.

Origin in the middle of the mounting face, +Z towards the pole, which runs along Y. The screws are at x = +-screw_x and go in
from the cap. The nuts slide into the base from its sides, so they stay reachable once the mounting face is joined to something.
"""
import importlib.util
from math import acos, asin, pi, sin, sqrt
from pathlib import Path

USES = ["screw-hole", "nut-trap", "tripod-mount"]
SCREW = "M3"
SIZE = {"pole_d": 25.0, "pole_tol": 0.3, "length": 20.0, "ear_t": 4.0, "edge": 1.0}
RANGES = {"pole_d": (8.0, 60.0), "pole_tol": (0.0, 1.0), "length": (12.0, 60.0), "wall": (4.0, 16.0), "back": (4.0, 40.0), "ear_t": (4.0, 8.0),
          "edge": (0.4, 1.5), "bore_extra": (0.2, 1.0), "squeeze": (0.4, 2.0)}
OVERHANG = (26.0, "roofs of the screw holes and nut slots, at most 3.6 wide when the pole stands upright")
MIN_GAP = 3.0                                    # between the loose pieces on the bed
COVER, HOLE, FLOOR = 3.0, 9.0, 1.5               # plastic between nut and split; screw hole below the split; least plastic under that hole
BESIDE, RIM = 4.0, 5.0                           # screw's axis to the arch, and to the ear's end. An M3 washer is 7 wide
LEAD = 0.4                                       # chamfer at the bore's ends
SLOT = 10.0                                      # the nut slot, from the screw's axis to well past the ear's end
TRIPOD = {"length": 40.0, "back": 14.5}          # for the combination with tripod-mount
TEST = {"pole_d": 10.0, "length": 12.0, "wall": 5.0, "back": 6.0}   # the test print; wall and back as they follow from pole_d


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def wall_for(pole_d):
    """The cap bends over the pole, so a thicker pole needs a thicker arch. Estimate, checked with the simulation at 10, 25 and 60."""
    return max(5.0, pole_d / 4)


def back_for(pole_d):
    """The base bends in the same way, where the bore is nearest to the mounting face."""
    return max(6.0, pole_d / 5)


FOLLOW = {"wall": "max(5 mm; pole_d/4)", "back": "max(6 mm; pole_d/5)"}


def default(fits):
    return {**SIZE, "wall": wall_for(SIZE["pole_d"]), "back": back_for(SIZE["pole_d"]), "bore_extra": fits["joint_gap"]["peg_sliding"]["value"], "squeeze": fits["pipe_clamp"]["squeeze"]["value"]}


def parts(hw, fits):
    """Presets of the linked nut slot and screw hole."""
    return (next(r for r in other("nut-trap").presets(hw, fits) if r["name"] == f"{SCREW} side"),
            next(r for r in other("screw-hole").presets(hw, fits) if r["name"] == f"{SCREW} surface"))


def shape(p):
    s = {"r": (p["pole_d"] + p["pole_tol"] + p["bore_extra"]) / 2, "gap": 2 * p["pole_tol"] + p["bore_extra"] + p["squeeze"]}
    s["h"] = s["gap"] / 2
    s["outer"] = s["r"] + p["wall"]
    s["centre"] = max(p["back"] + s["r"], HOLE + FLOOR + s["h"])
    s["split"] = s["centre"] - s["h"]
    s["x"] = s["outer"] + BESIDE
    s["wide"] = 2 * (s["x"] + RIM)
    s["ear"] = s["centre"] + s["h"] + p["ear_t"]                       # top of the ears
    s["top"] = max(s["ear"], s["centre"] + s["outer"])
    return s


def segment(r, h):
    """Area of a circle past a line at distance h from its middle."""
    return r * r * acos(h / r) - h * sqrt(r * r - h * h) if h < r else 0.0


def volumes(p, hw, fits):
    s, (n, c) = shape(p), parts(hw, fits)
    L, e = p["length"], p["edge"]
    lead = 2 * sum(segment(s["r"] + (i + 0.5) * LEAD / 2000, s["h"]) - segment(s["r"], s["h"]) for i in range(2000)) * LEAD / 2000
    hole = pi * n["clear_d"] ** 2 / 4
    slot = (sqrt(3) / 4 * n["flats"] ** 2 + n["flats"] * RIM) * n["pocket_h"] + hole * (HOLE - n["pocket_h"])
    base = (s["wide"] * s["split"] - e * e - segment(s["r"], s["h"])) * L - lead - 2 * slot
    cap = (s["wide"] * p["ear_t"] - e * e + segment(s["outer"], s["h"] + p["ear_t"]) - segment(s["r"], s["h"])) * L - lead - 2 * pi * c["clear_d"] ** 2 / 4 * p["ear_t"] - 2 * other("screw-hole").lead_volume(c["clear_d"], c["lead"])
    return {"Base": (base, (s["wide"], L, s["split"])), "Cap": (cap, (s["wide"], L, s["top"] - s["split"] - s["gap"]))}


def commands(hw, fits):
    n, c0 = parts(hw, fits)
    nut = next(q for q in hw["nuts"]["sizes"] if q["thread"] == SCREW)
    notes = {"pole_d": "Pole diameter: MEASURE it in a few places, and use the middle value.", "pole_tol": "How much thicker or thinner than pole_d the pole may be, each way.",
             "length": "Length of the clamp along the pole.", "wall": "Plastic around the pole, in the cap. Follows pole_d unless you set it.", "back": "Plastic between the mounting face and the bore. Follows pole_d unless you set it. A thin pole gets more, to keep the screw holes closed.",
             "ear_t": "Thickness of the cap's ears. The screw must get longer with it: see screw_min.", "edge": "Chamfer along the outside edges of the ears and base.",
             "bore_extra": "Bore wider than the thickest pole by this. From fits.yaml.", "squeeze": "Gap left when the halves touch the thinnest pole, for tightening. From fits.yaml."}
    c = [("parameters.add", {"name": k, "expression": FOLLOW.get(k, f"{v} mm"), "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in default(fits).items()]
    c += [("parameters.add", {"name": k, "expression": e, "comment": "Worked out: " + note}) for k, e, note in [
        ("bore_d", "pole_d + pole_tol + bore_extra", "bore diameter, as drawn"),
        ("gap", "2*pole_tol + bore_extra + squeeze", "gap between the halves as drawn, bore round"),
        ("left_thin", "gap - (bore_d - (pole_d - pole_tol))", "gap still open when the halves touch the thinnest pole. Must be more than 0, or the clamp can't grip"),
        ("left_thick", "gap - (bore_d - (pole_d + pole_tol))", "the same with the thickest pole"),
        ("centre", f"max(back + bore_d/2; {HOLE + FLOOR} mm + gap/2)", "height of the pole's axis above the mounting face"),
        ("split", "centre - gap/2", "top of the base"),
        ("arch_r", "bore_d/2 + wall", "outside radius of the cap"),
        ("screw_x", f"arch_r + {BESIDE} mm", "the screws, from the middle"),
        ("wide", f"2*(screw_x + {RIM} mm)", "width over the ears"),
        ("ear_top", "centre + gap/2 + ear_t", "top of the ears, under the screw heads"),
        ("screw_min", f"ear_t + left_thick + {COVER + nut['h']} mm", "shortest screw that fills the nut once both halves lie on the thickest pole. Add the washer"),
        ("screw_max", f"ear_t + {HOLE} mm", "longest screw that doesn't reach the end of its hole")]]
    o = "0*edge"
    ends = {"origin": ["0 mm", "length/2", "0 mm"], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}          # sketch (x, z), normal -Y

    def prism(name, points, body):
        return [("sketch.create", {"plane": ends, "name": name}), ("sketch.line", {"points": points, "closed": True}), ("sketch.finish", {}),
                ("solid.extrude", {"sketch": name, "distance": "length", "operation": "new", "body_name": body, "name": f"{name} body"})]

    def round_(kind, name, y, high, d1, d2=None, **more):
        return (f"solid.{kind}", {"diameter": d1, **({"top_diameter": d2} if d2 else {}), "height": high, "base": [0, y, "centre"], "axis": [0, 1, 0], "name": name, **more})
    both = {"operation": "cut", "targets": ["Base", "Cap"]}
    c += [round_("cylinder", "Arch", "-length/2", "length", "2*arch_r", operation="new", body_name="Arch"),
          ("solid.box", {"length": "2*arch_r + 2 mm", "width": "length + 2 mm", "height": "arch_r + gap/2 + ear_t/2 + 1 mm", "corner": ["-arch_r - 1 mm", "-length/2 - 1 mm", "centre - arch_r - 1 mm"],
                         "operation": "cut", "targets": ["Arch"], "name": "Upper half"}),
          *prism("Base outline", [["-wide/2", o], ["wide/2", o], ["wide/2", "split - edge"], ["wide/2 - edge", "split"], ["-wide/2 + edge", "split"], ["-wide/2", "split - edge"]], "Base"),
          *prism("Ears", [["-wide/2", "split + gap"], ["wide/2", "split + gap"], ["wide/2", "ear_top - edge"], ["wide/2 - edge", "ear_top"], ["-wide/2 + edge", "ear_top"], ["-wide/2", "ear_top - edge"]], "Cap"),
          ("solid.combine", {"target": "Cap", "tools": ["Arch"], "operation": "join", "name": "Join arch"}),
          round_("cylinder", "Bore", "-length/2", "length", "bore_d", **both),
          round_("cone", "Lead 1", "-length/2", f"{LEAD} mm", f"bore_d + {2 * LEAD} mm", "bore_d", **both),
          round_("cone", "Lead 2", f"length/2 - {LEAD} mm", f"{LEAD} mm", "bore_d", f"bore_d + {2 * LEAD} mm", **both)]
    trap = {"path": "../nut-trap/part.sc", "configuration": n["name"], "parameters": {"cover": f"{COVER} mm", "slot": f"{SLOT} mm", "thickness": f"{HOLE} mm"}}
    hole = {"path": "../screw-hole/part.sc", "configuration": c0["name"], "parameters": {"thickness": "8.5 mm"}}
    c += [("component.insert_design", {**trap, "name": "Nut right", "matrix": [1, 0, 0, "screw_x", 0, 1, 0, 0, 0, 0, 1, "split"]}),
          ("occurrence.ground", {"occurrence": "Nut right:1", "grounded": False}),
          ("component.insert_design", {**trap, "name": "Nut left", "matrix": [-1, 0, 0, "-screw_x", 0, -1, 0, 0, 0, 0, 1, "split"]}),
          ("component.insert_design", {**hole, "name": "Hole right", "matrix": [1, 0, 0, "screw_x", 0, 1, 0, 0, 0, 0, 1, "ear_top"]}),
          ("component.insert_design", {**hole, "name": "Hole left", "matrix": [1, 0, 0, "-screw_x", 0, 1, 0, 0, 0, 0, 1, "ear_top"]}),
          ("solid.combine", {"target": "Base", "tools": ["Cut", "Cut (2)"], "operation": "cut", "name": "Nut slots"}),
          ("solid.combine", {"target": "Cap", "tools": ["Cut (3)", "Cut (4)"], "operation": "cut", "name": "Screw holes"})]
    return c


def insert(s=None, **more):
    return ("component.insert_design", {"path": "part.sc", **({"parameters": {k: f"{v} mm" for k, v in s.items()}} if s else {}), **more})


def disc(d, h):
    return pi * d * d / 4 * h


def rod(d, long, z, name="Pole"):
    return ("solid.cylinder", {"diameter": d, "height": long, "base": [0, -long / 2, z], "axis": [0, 1, 0], "operation": "new", "body_name": name})


def move(bodies, *by):
    return ("solid.move", {"bodies": bodies, "translate": [round(v, 6) for v in by]})


LOOK = ("inspect.interference", {})


def fasteners(p, hw, long, lift=0.0, play=0.0):
    """Two nuts at the top of their slots, and two screws with washers. lift: how far the ears are from where they are drawn, down is negative."""
    s, c = shape(p), []
    nut, screw, ring = (next(q for q in hw[k]["sizes"] if q["thread"] == SCREW) for k in ("nuts", "screws", "washers"))
    d, seat = float(SCREW[1:]), s["ear"] + lift
    for i, x in enumerate((s["x"], -s["x"]), 1):
        z = s["split"] - COVER - nut["h"] - 0.01
        c += [("sketch.create", {"plane": "XY", "offset": z, "name": f"Nut {i}"}),
              ("sketch.polygon.circumscribed", {"center": [x, 0], "diameter": nut["flats"] + play, "sides": 6, "angle": 90}), ("sketch.finish", {}),
              ("solid.extrude", {"sketch": f"Nut {i}", "distance": nut["h"], "operation": "new", "body_name": f"Nut {i}"}),
              ("solid.cylinder", {"diameter": d, "height": nut["h"], "base": [x, 0, z], "operation": "cut", "targets": [f"Nut {i}"]}),
              ("solid.cylinder", {"diameter": ring["od"], "height": ring["h"], "base": [x, 0, seat], "operation": "new", "body_name": f"Washer {i}"}),
              ("solid.cylinder", {"diameter": d, "height": ring["h"], "base": [x, 0, seat], "operation": "cut", "targets": [f"Washer {i}"]}),
              ("solid.cylinder", {"diameter": screw["head_d"], "height": screw["head_h"], "base": [x, 0, seat + ring["h"]], "operation": "new", "body_name": f"Screw {i}"}),
              ("solid.cylinder", {"diameter": d, "height": long, "base": [x, 0, seat + ring["h"] - long], "operation": "join", "targets": [f"Screw {i}"]})]
    nuts = sqrt(3) / 2 * (nut["flats"] + play) ** 2 * nut["h"] - disc(d, nut["h"])
    want = {}
    for i in (1, 2):
        want.update({f"Nut {i}": nuts, f"Washer {i}": disc(ring["od"], ring["h"]) - disc(d, ring["h"]), f"Screw {i}": disc(screw["head_d"], screw["head_h"]) + disc(d, long)})
    return c, want


def checks(hw, fits):
    d = default(fits)
    low, high = ({k: x[i] for k, x in RANGES.items()} for i in (0, 1))
    for what, p in [("default", d), ("low end of every range", low), ("high end of every range", high), ("test size", {**d, **TEST}), ("thin pole, everything else large", {**high, "pole_d": 8.0}),
                    ("thick pole, everything else small", {**low, "pole_d": 60.0})]:
        yield what, [insert(p)], volumes(p, hw, fits)

        # Closed on the thinnest and thickest pole: nothing touches just before contact. Then tightened by all of `squeeze` but 0.02:
        # the halves still don't meet, and the cap is `squeeze` - 0.02 into the pole.
        s, v = shape(p), {k: w[0] for k, w in volumes(p, hw, fits).items()}
        for kind, sign in (("thinnest", -1), ("thickest", 1)):
            r = (p["pole_d"] + sign * p["pole_tol"]) / 2
            on = s["centre"] - s["r"] + r                                       # the pole lies on the base
            near, far = -2 * (s["r"] - r) + 0.01, -(p["squeeze"] - 0.02) - 0.01
            yield (f"{what}: the halves close on the {kind} pole without touching each other", [insert(p), rod(2 * r, 60, on + 0.005), move(["Cap"], 0, 0, near), LOOK,
                   ("solid.remove", {"bodies": ["Pole"]}), move(["Cap"], 0, 0, far), LOOK], v)
            if p["squeeze"] - 0.02 < p["wall"]:
                into, long = p["squeeze"] - 0.02, 8.0
                away = s["r"] - r + into                                         # pole's axis above the cap's
                a, b = acos((away ** 2 + r * r - s["r"] ** 2) / (2 * away * r)), acos((away ** 2 + s["r"] ** 2 - r * r) / (2 * away * s["r"]))
                shared = r * r * (a - sin(2 * a) / 2) + s["r"] ** 2 * (b - sin(2 * b) / 2)
                if (s["r"] ** 2 - r * r + away ** 2) / (2 * away) > s["h"]:       # the circles cross above the cap's lower face
                    yield (f"{what}: tightening reaches {into:g} into the {kind} pole", [insert(p), rod(2 * r, long, on), move(["Cap"], 0, 0, near + far), ("solid.remove", {"bodies": ["Base"]}),
                           ("solid.combine", {"target": "Pole", "tools": ["Cap"], "operation": "intersect"})], {"Pole": (pi * r * r - shared) * long})

    thick = {**d, "pole_d": 60.0, "wall": wall_for(60.0), "back": back_for(60.0)}
    yield "wall and back follow the pole when they aren't set", [insert({"pole_d": 60.0})], volumes(thick, hw, fits)

    # Nuts in from the sides with 0.01 play, then screws and washers, before and after tightening.
    for what, p, long in [("default", d, 12.0), ("test size", {**d, **TEST}, 12.0), ("8 mm ears", {**d, "ear_t": 8.0}, 16.0)]:
        v, s = {k: w[0] for k, w in volumes(p, hw, fits).items()}, shape(p)
        play = fits["nut_flats_extra"][SCREW]["value"] - 0.02
        c, want = fasteners(p, hw, long, play=play)
        path = [insert(p)] + c + [move(["Nut 1"], 8, 0, 0), move(["Nut 2"], -8, 0, 0), move(["Screw 1", "Screw 2"], 0, 0, 14), LOOK]
        for _ in range(4):
            path += [move(["Nut 1"], -2, 0, 0), move(["Nut 2"], 2, 0, 0), LOOK]
        path += [step for _ in range(4) for step in (move(["Screw 1", "Screw 2"], 0, 0, -3.5), LOOK)]
        path += [move(["Cap", "Screw 1", "Screw 2", "Washer 1", "Washer 2"], 0, 0, -s["gap"] + 0.01), LOOK]
        yield f"nuts, washers and {SCREW}x{long:g} go in, up to fully closed: {what}", path, {**v, **want}
        # With both halves on the thickest pole, before tightening, the screw must fill the nut.
        ring = next(q for q in hw["washers"]["sizes"] if q["thread"] == SCREW)["h"]
        if long < p["ear_t"] + ring + s["gap"] - p["bore_extra"] + COVER + next(q for q in hw["nuts"]["sizes"] if q["thread"] == SCREW)["h"]:
            raise SystemExit(f"  FAIL  {what}: {SCREW}x{long:g} doesn't fill the nut")

    # tripod-mount sunk into the mounting face, joined, cut and measured. Its way in opens into the bore.
    m = other("tripod-mount")
    p, t, b = {**d, **TRIPOD}, m.default(fits), m.boss(hw, fits)
    s, v = shape(p), volumes(p, hw, fits)
    mouth = t["height"] - (t["height"] - t["lip"]) + b["len"] + m.EXTRA          # insert hole's mouth above the mounting face
    N, R = 4000, t["shaft_d"] / 2                                               # way in, from the mouth up to the bore
    shaft = sum(2 * sqrt(R * R - x * x) * (s["centre"] - sqrt(s["r"] ** 2 - x * x) - mouth) for x in (-R + (i + 0.5) * 2 * R / N for i in range(N))) * 2 * R / N
    sunk = v["Base"][0] - m.volumes(hw, fits, t)[2] - shaft
    combine = [insert(p), ("component.insert_design", {"path": "../tripod-mount/part.sc", "name": "Mount", "axis": [1, 0, 0], "angle": "180 deg", "translate": [0, 0, t["height"]]}),
               ("solid.combine", {"target": "Base", "tools": ["Add"], "operation": "join"}), ("solid.combine", {"target": "Base", "tools": ["Cut"], "operation": "cut"})]
    yield "with tripod-mount in the mounting face", combine, {"Base": (sunk, v["Base"][1]), "Cap": v["Cap"]}
    hole = b["od"] - b["undersize"]
    yield ("with tripod-mount: insert, pole and a 14 mm screw don't touch", combine
           + [("solid.cylinder", {"diameter": hole - 0.02, "height": b["len"], "base": [0, 0, t["lip"]], "operation": "new", "body_name": "Insert"}),
              ("solid.cylinder", {"diameter": m.BOLT_D, "height": b["len"], "base": [0, 0, t["lip"]], "operation": "cut", "targets": ["Insert"]}),
              ("solid.cylinder", {"diameter": m.BOLT_D, "height": 14, "base": [0, 0, 0], "operation": "new", "body_name": "Tripod screw"}),
              rod(p["pole_d"], 60, s["centre"]), LOOK],
           {"Base": sunk, "Cap": v["Cap"][0], "Insert": disc(hole - 0.02, b["len"]) - disc(m.BOLT_D, b["len"]), "Tripod screw": disc(m.BOLT_D, 14), "Pole": disc(p["pole_d"], 60)})

    # Two bases on one block, one on top and one on its side.
    v, s = volumes(d, hw, fits), shape(d)
    yield ("two on a block, one on its side", [("solid.box", {"length": 80, "width": 30, "height": 80, "corner": [0, 0, 0], "body_name": "Block"}), insert(translate=[40, 15, 80]),
           insert(axis=[0, 1, 0], angle="90 deg", translate=[80, 15, 40]), ("solid.combine", {"target": "Block", "tools": ["Base", "Base (2)"], "operation": "join"})],
           {"Block": (80 * 30 * 80 + 2 * v["Base"][0], (80 + s["split"], 30, 80 + s["split"])), "Cap": v["Cap"][0], "Cap (2)": v["Cap"][0]})


def printable(hw, fits):
    """The clamp for a thin pole, both halves with the pole upright, and a rod of that size to clamp."""
    p = {**default(fits), **TEST}
    v, L, D = volumes(p, hw, fits), p["length"], p["pole_d"]
    tall, e = 40.0, 0.4
    at = shape(p)["wide"] / 2 + 6 + D / 2
    c = [insert(TEST, matrix=[1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, L / 2]), move(["Cap"], 0, -5, 0),
         ("solid.cylinder", {"diameter": D, "height": tall - 2 * e, "base": [at, -10, e], "operation": "new", "body_name": "Rod"}),
         ("solid.cone", {"diameter": D - 2 * e, "top_diameter": D, "height": e, "base": [at, -10, 0], "operation": "join", "targets": ["Rod"]}),
         ("solid.cone", {"diameter": D, "top_diameter": D - 2 * e, "height": e, "base": [at, -10, tall - e], "operation": "join", "targets": ["Rod"]})]
    a, b = D, D - 2 * e
    return c, {"Base": v["Base"][0], "Cap": v["Cap"][0], "Rod": disc(D, tall - 2 * e) + 2 * pi * e * (a * a + a * b + b * b) / 12}


SECTION = "y=0,flip"


def assembled(hw, fits):
    """On a pole, cut through the screws."""
    d = default(fits)
    s = shape(d)
    lift = -(s["r"] * 2 - d["pole_d"])                                           # closed on a pole of exactly pole_d
    c, _ = fasteners(d, hw, 12.0, lift + 0.01)
    return [insert(), move(["Cap"], 0, 0, lift + 0.01), rod(d["pole_d"], 60, s["centre"] - s["r"] + d["pole_d"] / 2 + 0.005)] + c + [LOOK]


def loads(hw, fits):
    """For tools/strength.py: both screws pull together, the pole pushes back on a narrow strip in the middle of each half."""
    p = default(fits)
    s, n = shape(p), parts(hw, fits)[0]
    ring = next(q for q in hw["washers"]["sizes"] if q["thread"] == SCREW)["od"] / 2
    strip = lambda x, y, z, side: (abs(x) < 0.3 * s["r"]) & (abs((x * x + (z - s["centre"]) ** 2) ** 0.5 - s["r"]) < 0.05) & ((z - s["centre"]) * side > 0)
    near = lambda x, y: ((abs(x) - s["x"]) ** 2 + y * y) ** 0.5
    both = {"up": {"pole upright": (0, 1, 0), "pole lying": (0, 0, 1)}, "commands": [insert()], "look": (0.5, -1, 0.45)}
    long = 0.28 * s["wide"]
    note = "The load is that of **both screws together**, half on each. The pole pushes back on a strip in the middle, a third of the pole wide, which is the worst case: a pole that fills the bore spreads it."
    return [{**both, "name": "Screws tightened, cap", "note": note, "remove": ["Base"], "force": (0, 0, -1), "arrow": (s["x"], 0, s["ear"] + long),
             "held": lambda x, y, z, a, b, c: strip(x, y, z, 1), "push": lambda x, y, z, a, b, c: (abs(z - s["ear"]) < 0.01) & (c > 0.9) & (near(x, y) < ring)},
            {**both, "name": "Screws tightened, base", "note": "The same pull, from the nuts on the plastic above their slots.", "remove": ["Cap"], "force": (0, 0, 1), "arrow": (s["x"], 0, s["split"]),
             "held": lambda x, y, z, a, b, c: strip(x, y, z, -1), "cut": ("y", 0.0, "above"), "look": (0.35, -1, 0.35),
             "push": lambda x, y, z, a, b, c: (abs(z - s["split"] + COVER) < 0.01) & (c < -0.9) & (near(x, y) < n["flats"] / 2)}]
