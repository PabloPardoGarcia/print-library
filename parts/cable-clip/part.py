"""Clip that holds one or more cables on a wall or under a desk, with one screw or double-sided tape. One body, Clip.

Origin on the back, on the screw's axis. +Z points away from the wall, the cables run along Y, the slots lie along X.
Every slot has its own two arms. They bend along X, so the part prints on its side, with Y upright: the layers then run along the arms.
"""
import importlib.util
from math import pi, radians, sqrt, tan
from pathlib import Path

USES = ["screw-hole"]
RANGES = {"cable_d": (3.0, 10.0), "cable_gap": (0.2, 1.0), "arm_t": (1.0, 2.4), "width": (8.0, 25.0), "base_t": (2.4, 6.0), "tab": (12.0, 25.0),
          "clear_d": (2.6, 5.7), "head_d": (3.8, 10.0), "cone_angle": (0.0, 120.0), "lead": (0.0, 1.0),
          "mouth_share": (0.6, 0.9, ""), "count": (1, 8, "")}
TESTS = [0.6, 0.7, 0.8, 0.9]                     # mouth_share in the test print
OVERHANG = (15.0, "roof of the screw hole, which lies flat: a quarter of its wall for a 3.6 hole, 3.5 long, is 9.9")
# No MIN_WALL: the engraved numbers trip it. Calculated: arms 1.2, hook tips 0.6, base 3.5
MIN_GAP = 3.0                                    # between the loose clips on the bed
ROOT, LAND, PAST, FREE, BACK = 1.0, 0.6, 1.0, 1.0, 0.4    # rounding at an arm's root; hook's flat tip; base past the last arm; room left between two bent arms; bevel at the back
SHARE = 0.9                                      # part of the strain limit that the arms' length is worked out for
WARNINGS = {"Cone": "cuts nothing when cone_angle is 0, by design",
            **{n: "with one cable the left group lies on the right one and adds nothing, by design" for n in ("Left arm A", "Left arm B", "Left row")}}


def other(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parent.parent / name / "part.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def unit(name):
    return "" if name in ("count", "mouth_share") else " deg" if name.endswith("angle") else " mm"


def defaults(hw, fits):
    m3 = next(r for r in other("screw-hole").presets(hw, fits) if r["name"] == "M3 surface")
    head = next(s["head_d"] for s in hw["screws"]["sizes"] if s["thread"] == "M3" and s.get("head", "socket") == "socket")
    return {"count": 1, "cable_d": 5.0, "mouth_share": fits["cable_clip"]["mouth_share"]["value"], "cable_gap": fits["cable_entry"]["notch_extra"]["value"],
            "arm_t": 1.2, "width": 10.0, "base_t": 3.5, "tab": 13.0, "clear_d": m3["clear_d"], "head_d": head, "cone_angle": 0.0, "lead": m3["lead"]}


def presets(hw, fits):
    return {f"{n} cable{'s' * (n > 1)}": {"count": n} for n in (1, 2, 3, 4)}


def limits(fits):
    """Strain the arms are made for in %, and what a screw head's recess is wider than the head."""
    return SHARE * fits["snap_strain"]["along_layers"]["value"], fits["screw_head_extra_d"]["M3"]["value"]


def shape(p, fits):
    strain, extra = limits(fits)
    r, a, m = p["cable_d"] / 2, (p["cable_d"] + p["cable_gap"]) / 2, p["cable_d"] * p["mouth_share"]
    s = {"a": a, "mouth": m, "hook": a - m / 2, "bend": (p["cable_d"] - m) / 2, "recess_d": p["head_d"] + extra}
    # Height of the hooks above the slot's floor: enough for the cable, and enough for the arms to bend.
    s["fit"] = r + max(sqrt(2) * r - m / 2, sqrt(r * r - m * m / 4)) + p["cable_gap"] / 2
    s["arm"] = max(s["fit"] - ROOT, sqrt(150 * p["arm_t"] * s["bend"] / strain))
    s["strain"] = 150 * p["arm_t"] * s["bend"] / s["arm"] ** 2
    s["tip"] = p["base_t"] + ROOT + s["arm"]
    s["top"] = s["tip"] + LAND + s["hook"]
    s["pitch"] = 2 * a + 2 * p["arm_t"] + s["bend"] + FREE
    s["first"] = p["tab"] / 2 + p["arm_t"] + a
    s["right"] = [s["first"] + i * s["pitch"] for i in range((p["count"] + 1) // 2)]
    s["left"] = [-s["first"] - i * s["pitch"] for i in range(p["count"] // 2)]
    end = a + p["arm_t"] + PAST
    s["x"] = (s["left"][-1] - end if s["left"] else -p["tab"] / 2, s["right"][-1] + end)
    s["cone"] = (s["recess_d"] - p["clear_d"]) / 2 / tan(radians(p["cone_angle"] / 2)) if p["cone_angle"] else 0.0
    return s


def volume(p, fits):
    s = shape(p, fits)
    long, h, c, d = s["x"][1] - s["x"][0], s["hook"], p["clear_d"], s["recess_d"]
    arm = p["arm_t"] * (s["top"] - p["base_t"]) + h * LAND + h * h + (1 - pi / 4) * ROOT ** 2
    hole = (0.0 if p["cone_angle"] else other("screw-hole").lead_volume(c, p["lead"])) + pi * c * c / 4 * p["base_t"] + s["cone"] * (pi * (c * c + c * d + d * d) / 12 - pi * c * c / 4)
    return long * (p["width"] * p["base_t"] - BACK ** 2) + 2 * p["count"] * arm * p["width"] - hole


def size(p, fits):
    s = shape(p, fits)
    return s["x"][1] - s["x"][0], p["width"], s["top"]


def commands(hw, fits):
    d, (strain, extra) = defaults(hw, fits), limits(fits)
    notes = {"count": "Number of cables, 1 to 8. Half of them go on each side of the screw.", "cable_d": "Cable diameter. EXAMPLE: measure it.",
             "mouth_share": "Opening between the hooks = cable_d times this, 0.6 to 0.9. Less holds better and goes in harder. From fits.yaml.",
             "cable_gap": "Slot wider than the cable by this, in total. From fits.yaml.", "arm_t": "Thickness of the arms.", "width": "Width of the clip, along the cable. Must be more than recess_d.",
             "base_t": "Thickness of the base.", "tab": "Room for the screw and the screwdriver, between the arms on both sides.",
             "clear_d": "Hole the screw passes through. Wood screw: its thread + 0.6 up to 3 mm, + 0.7 above. The default is M3 from fits.yaml.", "head_d": "Widest part of the screw's head: measure it.",
             "cone_angle": "Countersunk head: full angle of its cone, 90 deg for metric screws. 0 = flat underneath.",
             "lead": "45 degree chamfer where the screw goes in, under a flat head. The head rests around it, so keep it small. 0 = none. Ignored with cone_angle."}
    rng = lambda k: " Range {:g} to {:g}".format(*RANGES[k]) if k in RANGES and unit(k) else ""
    c = [("parameters.add", {"name": k, "expression": f"{v}{unit(k)}", "comment": notes[k] + rng(k), **({} if unit(k) else {"unit": ""})}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **u}) for n, e, note, u in [
        ("mouth", "cable_d*mouth_share", "opening between the hooks", {}),
        ("half", "(cable_d + cable_gap)/2", "half the slot's width", {}),
        ("hook", "half - mouth/2", "how far each hook sticks out", {}),
        ("bend", "(cable_d - mouth)/2", "how far each arm moves when the cable goes in", {}),
        ("fit_h", "cable_d/2 + max(sqrt(2)*cable_d/2 - mouth/2; sqrt(cable_d*cable_d - mouth*mouth)/2) + cable_gap/2", "from the slot's floor to the hooks, for the cable to fit under them", {}),
        ("arm_l", f"max(fit_h - {ROOT} mm; sqrt({150 / strain:.9f}*arm_t*bend))", f"part of the arm that bends: long enough for the cable, and to stay at {strain:.3g} % strain", {}),
        ("strain_percent", "150*arm_t*bend/(arm_l*arm_l)", f"strain at the arm's root. The limit is {strain / SHARE:g}: snap_strain in fits.yaml", {"unit": ""}),
        ("tip", f"base_t + {ROOT} mm + arm_l", "height of the hooks' underside above the wall", {}),
        ("top", f"tip + {LAND} mm + hook", "height of the clip", {}),
        ("pitch", f"2*half + 2*arm_t + bend + {FREE} mm", "from one cable to the next, on the same side of the screw", {}),
        ("first", "tab/2 + arm_t + half", "from the screw to the nearest cable", {}),
        ("n_right", "ceil(count/2)", "cables to the right of the screw", {"unit": ""}),
        ("n_left", "max(1; floor(count/2))", "cables to the left. With one cable, this group lies on the right one", {"unit": ""}),
        ("left_x", "if(gt(count; 1); -first; first)", "where the left group starts", {}),
        ("end_r", f"first + (n_right - 1)*pitch + half + arm_t + {PAST} mm", "right end of the base", {}),
        ("end_l", f"if(gt(count; 1); first + (n_left - 1)*pitch + half + arm_t + {PAST} mm; tab/2)", "left end of the base", {}),
        ("recess_d", f"head_d + {extra} mm", "cone at the surface, head plus screw_head_extra_d from fits.yaml", {}),
        ("cone_h", "if(gt(cone_angle; 0 deg); (recess_d - clear_d)/2/tan(max(cone_angle; 1 deg)/2); lead)", "depth of the cone, or of the chamfer. Leave 1.5 mm of base_t under it", {}),
        ("mouth_d", "if(gt(cone_angle; 0 deg); recess_d; clear_d + 2*max(lead; 0.05 mm))", "hole at the surface", {})]]
    x0, x1 = shape(d, fits)["x"]
    c += [("solid.box", {"length": "end_l + end_r", "width": "width", "height": "base_t", "corner": ["-end_l", "-width/2", 0], "operation": "new", "name": "Base", "body_name": "Clip"}),
          ("solid.chamfer", {"edges": [[(x0 + x1) / 2, y * d["width"] / 2, 0] for y in (-1, 1)], "distance": f"{BACK} mm", "body": "Clip", "name": "Back edges"})]

    def arm(name, at, sign):
        q = lambda e: e if sign > 0 else f"-({e})"
        pts = [(f"half - {ROOT} mm", "base_t"), (f"half - {ROOT} mm", "base_t/2"), ("half + arm_t", "base_t/2"), ("half + arm_t", "top"), ("half", "top"),
               ("mouth/2", f"tip + {LAND} mm"), ("mouth/2", "tip"), ("half", "tip - hook"), ("half", f"base_t + {ROOT} mm")]
        ends = {"start": "l1.start", "end": "l8.end"} if sign < 0 else {"start": "l8.end", "end": "l1.start"}
        return [("sketch.create", {"plane": {"origin": [at, "-width/2", "0 mm"], "x_dir": [0, 0, 1], "y_dir": [1, 0, 0]}, "name": name + " outline"}),
                ("sketch.line", {"points": [[z, q(x)] for x, z in pts]}),
                ("sketch.arc.center_point", {"center": [f"base_t + {ROOT} mm", q(f"half - {ROOT} mm")], **ends}), ("sketch.finish", {}),
                ("solid.extrude", {"sketch": name + " outline", "distance": "width", "operation": "join", "targets": ["Clip"], "name": name})]

    for side, at, way, n in (("Right", "first", 1, "n_right"), ("Left", "left_x", -1, "n_left")):
        c += arm(f"{side} arm A", at, -1) + arm(f"{side} arm B", at, 1)
        c.append(("solid.pattern.rectangular", {"features": [f"{side} arm A", f"{side} arm B"], "dir1": [way, 0, 0], "count1": n, "spacing1": "pitch", "name": f"{side} row"}))
    c += [("solid.cylinder", {"diameter": "clear_d", "height": "base_t + 2 mm", "base": [0, 0, -1], "operation": "cut", "targets": ["Clip"], "name": "Screw hole"}),
          ("solid.cone", {"diameter": "clear_d", "top_diameter": "mouth_d", "height": "max(cone_h; 0.1 mm)", "base": [0, 0, "base_t - cone_h"], "operation": "cut", "targets": ["Clip"], "name": "Cone"})]
    c.append(("config.column", {"param": "count"}))
    return c + [("config.row", {"name": n, "values": {"param:count": str(r["count"])}}) for n, r in presets(hw, fits).items()]


def over(p):
    return {k: f"{v}{unit(k)}" for k, v in p.items()}


def insert(p, name="Clip", **where):
    return ("component.insert_design", {"path": "part.sc", "name": name, "parameters": over(p), **where})


def cables(p, fits, lift=0.0, short=0.01):
    """A cable in every slot, on its floor, `short` thinner than it really is."""
    s = shape(p, fits)
    return [("solid.cylinder", {"diameter": p["cable_d"] - short, "height": 60, "base": [x, -30, p["base_t"] + p["cable_d"] / 2 + lift], "axis": [0, 1, 0], "operation": "new", "body_name": f"Cable {i}"})
            for i, x in enumerate(s["right"] + s["left"], 1)]


def caught(p, fits, up):
    """Area shared by the hooks and a cable whose axis is `up` above the slot's floor, in thin strips."""
    s, r, n = shape(p, fits), p["cable_d"] / 2, 20000
    lo, z, v = s["mouth"] / 2, p["base_t"] + up, 0.0
    for i in range(n):
        x = lo + (i + 0.5) * (r - lo) / n
        q = sqrt(r * r - x * x)
        v += max(0.0, min(z + q, s["tip"] + LAND + x - lo) - max(z - q, s["tip"] - (x - lo))) * (r - lo) / n
    return 2 * v


def checks(hw, fits):
    d = defaults(hw, fits)
    limit = limits(fits)[0] + 1e-9
    for n, r in presets(hw, fits).items():
        p = {**d, **r}
        yield f"{n}: calculated size", [("component.insert_design", {"path": "part.sc", "configuration": n})], {"Clip": (volume(p, fits), size(p, fits))}
    ends = [{k: v[i] for k, v in RANGES.items()} for i in (0, 1)]
    cases = [("low end of every range", ends[0]), ("high end of every range", ends[1]), ("thin cables, narrow mouth, 7 of them", {**d, "cable_d": 3.0, "mouth_share": 0.6, "count": 7}),
             ("thick cables, narrow mouth, thick arms", {**d, "cable_d": 10.0, "mouth_share": 0.6, "arm_t": 2.4, "count": 2}),
             ("a chamfer of 1 at the screw", {**d, "lead": 1.0}), ("no chamfer at the screw", {**d, "lead": 0.0}),
             ("4 mm countersunk wood screw", {**d, "clear_d": 4.7, "head_d": 7.5, "cone_angle": 90.0})]
    for what, p in cases:
        yield what, [insert(p)], {"Clip": (volume(p, fits), size(p, fits))}
    for what, p in [("default", d), ("three", {**d, "count": 3})] + cases:
        s = shape(p, fits)
        assert s["strain"] <= limit, f"{what}: the arms bend too far"
        hole = pi * p["clear_d"] ** 2 / 4
        tools = cables(p, fits) + [("solid.cylinder", {"diameter": p["clear_d"] - 0.01, "height": 20, "base": [0, 0, -10], "operation": "new", "body_name": "Screw"}),
                                   ("solid.cylinder", {"diameter": min(11.0, p["tab"] - 0.02), "height": 100, "base": [0, 0, p["base_t"] + 0.01], "operation": "new", "body_name": "Driver"})]
        yield f"{what}: cables, screw and an 11 mm bit holder all fit", [insert(p)] + tools + [("inspect.interference", {"bodies": ["Clip", *(f"Cable {i}" for i in range(1, p["count"] + 1))]}),
                                                                                             ("inspect.interference", {"bodies": ["Clip"], "against": ["Screw", "Driver"]})], None
    # The strain in the file is the one calculated here, read off a box made with it.
    yield (f"the file shows {shape(d, fits)['strain']:.3f} % strain", commands(hw, fits) + [("solid.box", {"length": "strain_percent*1 mm", "width": "mouth", "height": "arm_l", "corner": [100, 0, 0], "body_name": "Numbers"})],
           {"Clip": volume(d, fits), "Numbers": shape(d, fits)["strain"] * shape(d, fits)["mouth"] * shape(d, fits)["arm"]})
    for share in RANGES["mouth_share"][:2] + (d["mouth_share"],):
        p = {**d, "mouth_share": share}
        up = shape(p, fits)["arm"] + ROOT        # the cable's axis level with the underside of the hooks: its widest part is in the mouth
        yield (f"mouth {share:g}: the cable can't leave without bending the arms", [insert(p)] + cables(p, fits, up - p["cable_d"] / 2, 0.0)
               + [("solid.combine", {"target": "Cable 1", "tools": ["Clip"], "operation": "intersect"})],
               {n: caught(p, fits, up) / 2 * p["width"] for n in ("Cable 1", "Cable 1 (1)")})
    c, want = plate(hw, fits)
    yield "test pieces before their labels", c, want


def plate(hw, fits, labels=False):
    """A clip for each opening, on its side as it prints, back to the front."""
    c, want, x = [], {}, 0.0
    for i, share in enumerate(TESTS):
        p = {**defaults(hw, fits), "mouth_share": share}
        s, n = shape(p, fits), f"Mouth {share:g}"
        wide = s["x"][1] - s["x"][0]
        c += [insert(p, n, translate=[x - s["x"][0], 0, 0]), ("body.rename", {"body": "Clip", "name": n})]
        if labels:
            c += [("sketch.create", {"plane": {"origin": [x - s["x"][0] + s["first"], 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, -1, 0]}, "name": "Label " + n}),
                  ("sketch.text", {"text": f"{share * 100:.0f}", "at": [0, 0], "height": 4.6, "align": "center", "vertical_align": "middle", "font": "Arial", "bold": True}),
                  ("sketch.finish", {}), ("solid.extrude", {"sketch": "Label " + n, "distance": -0.6, "operation": "cut", "targets": [n], "name": "Engrave " + n})]
        c.append(("solid.move", {"bodies": [n], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "-90 deg"}))
        c.append(("solid.move", {"bodies": [n], "translate": [0, 0, p["width"] / 2]}))
        want[n], x = (volume(p, fits), (wide, s["top"], p["width"])), x + wide + 5
    return c, want


def printable(hw, fits):
    return plate(hw, fits, labels=True)[0], None


def assembled(hw, fits):
    """Three cables on a piece of wall."""
    p = {**defaults(hw, fits), "count": 3}
    s = shape(p, fits)
    x0, x1 = s["x"][0] - 6, s["x"][1] + 6
    return [insert(p)] + cables(p, fits) + [
        ("solid.box", {"length": x1 - x0, "width": 44, "height": 8, "corner": [x0, -22, -8], "operation": "new", "body_name": "Wall"}),
        ("solid.cylinder", {"diameter": 3.0, "height": p["base_t"] + 6, "base": [0, 0, -6], "operation": "new", "body_name": "Screw"}),
        ("solid.cylinder", {"diameter": p["head_d"], "height": 3.0, "base": [0, 0, p["base_t"]], "operation": "join", "targets": ["Screw"]}),
        ("solid.cylinder", {"diameter": 3.0, "height": 6, "base": [0, 0, -6], "operation": "cut", "targets": ["Wall"]}), ("inspect.interference", {})]
