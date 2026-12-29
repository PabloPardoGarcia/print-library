"""Worm: a screw that drives a gear on a shaft at 90 degrees, with a large reduction. Body `Worm`. Its wheel is a helical gear from `gear`.

part.sc is the whole worm, for models. part-half.sc is the one to print: half of it, cut along the axis. A right-hand screw turned half round about X is the same screw, so the same half
printed twice makes a whole. Its body is `Half`, the side y > 0. Turn the second by 180 degrees about X.

Origin: on the worm's axis, in the middle of its length. The axis is Z; the thread is right-handed. A thread is at +X there.
The wheel: `gear` with the same module, helix_angle = `lead_angle` (read it back), double 0. Distance between the shafts: `worm_r` + module x wheel teeth / 2.

In a cut along the axis the sides of the thread are straight, at the pressure angle, like a rack: turning the worm moves that rack along.
"""
import importlib.util
from math import acos, atan, degrees, pi, radians, sqrt, tan
from pathlib import Path

USES = ["gear"]
ADD, DED = 1.0, 1.25
DEFAULT = "worm"
PIN_DEEP, PIN_PLAY = 4.0, 0.3                     # holes for pins of 1.75 mm filament that line up the halves: depth, and play
RANGES = {"module": (1.5, 5.0), "starts": (1, 4, ""), "worm_d": (12.0, 60.0), "length": (12.0, 80.0), "press_angle": (20.0, 25.0), "backlash": (0.0, 1.0), "shaft": (2.0, 20.0), "gap": (0.1, 0.6), "flat": (0.0, 2.0)}
NOTES = {"module": "Size of the teeth, the same as the wheel's", "starts": "Number of threads. The wheel moves on by this many teeth per turn. Give a whole number", "worm_d": "Pitch diameter. Larger is stiffer, with a flatter thread and more friction", "length": "Length of the thread, 4 times the pitch or more",
         "press_angle": "Pressure angle, the same as the wheel's", "backlash": "Play between the teeth of the pair. The worm gives half. gear_teeth in fits.yaml.", "shaft": "Diameter of the shaft", "gap": "Play of the shaft in the hole. peg_snug in fits.yaml.", "flat": "Taken off one side of a D-shaped shaft. 0 = round"}


def library(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), Path(__file__).parent.parent / name / "part.py")
    part = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(part)
    return part


def defaults(fits):
    return {"module": 2.0, "starts": 1, "worm_d": 20.0, "length": 30.0, "press_angle": 20.0, "backlash": fits["gear_teeth"]["backlash"]["value"], "shaft": 5.0, "gap": fits["joint_gap"]["peg_snug"]["value"], "flat": 0.0}


def unit(k):
    return "" if k == "starts" else "deg" if k.endswith("angle") else "mm"


def lead_angle(p):
    return degrees(atan(p["module"] * p["starts"] / p["worm_d"]))


def volume(p, n=4000):
    """Area of a cut across, by rings, times the length."""
    m, r, t = p["module"], p["worm_d"] / 2, tan(radians(p["press_angle"]))
    root, tip, pitch = r - DED * m, r + ADD * m, pi * m
    R, f, area = (p["shaft"] + p["gap"]) / 2, p["flat"], pi * root * root
    for i in range(n):
        x = root + (i + 0.5) * (tip - root) / n
        area += 2 * pi * x * (pitch / 2 - p["backlash"] / 2 - 2 * (x - r) * t) / pitch * (tip - root) / n
    return (area - pi * R * R + R * R * acos((R - f) / R) - (R - f) * sqrt(R * R - (R - f) ** 2)) * p["length"]


def commands(hw, fits, kind=DEFAULT):
    c = [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}".strip(), "unit": unit(k), "comment": "{}. Range {:g} to {:g}".format(NOTES[k].rstrip("."), *RANGES[k][:2])}) for k, v in defaults(fits).items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **({"unit": ""} if plain else {})}) for n, e, note, plain in [
        ("worm_r", "worm_d/2", "pitch radius", False), ("pitch", "pi*module", "from one thread to the next, along the axis", False), ("lead", "pitch*starts", "how far the thread climbs in one turn", False), ("lead_angle", "atan(lead/(pi*worm_d))", "helix_angle for the wheel", False),
        ("tip_r", f"worm_r + {ADD}*module", "outside radius", False), ("root_r", f"worm_r - {DED}*module", "radius between the threads", False), ("hub_wall", "root_r - (shaft + gap)/2", "plastic between the hole and the thread. Keep it above 2", False),
        ("lean", "tan(press_angle)", "slope of the thread's sides", True), ("half", "pitch/4 - backlash/4", "half the thickness of the thread at the pitch radius", False), ("in_r", "root_r - 0.3*module", "inside the core", False),
        ("turns", "ceil(length/2/lead) + 1", "turns drawn on each side of the middle, before trimming", True), ("pin_x", "((shaft + gap)/2 + root_r)/2", "from the axis to the holes for the pins", False)]]
    # The outline of the thread in a cut along the axis: on XZ, sketch y is -Z. Whole turns below the middle, so that the thread is at +X there; then trimmed
    at = lambda r, z: [r, f"turns*lead {z}"]
    c += [("sketch.create", {"plane": "XZ", "name": "Thread"}),
          ("sketch.line", {"points": [at("in_r", f"- (half + {DED + 0.3}*module*lean)"), at("tip_r", f"- (half - {ADD}*module*lean)"), at("tip_r", f"+ (half - {ADD}*module*lean)"), at("in_r", f"+ (half + {DED + 0.3}*module*lean)")], "closed": True}), ("sketch.finish", {}),
          ("solid.cylinder", {"diameter": "2*root_r", "height": "2*(turns + 1)*lead", "base": [0, 0, "-(turns + 1)*lead"], "operation": "new", "body_name": "Worm", "name": "Core"}),
          ("solid.coil", {"sketch": "Thread", "axis": "Z", "revolutions": "2*turns", "pitch": "lead", "operation": "join", "targets": ["Worm"], "name": "One thread"}),
          ("solid.pattern.circular", {"features": ["One thread"], "axis": "Z", "count": "starts", "name": "All threads"})]
    c += [("solid.box", {"length": "4*tip_r", "width": "4*tip_r", "height": "3*lead + length", "corner": ["-2*tip_r", "-2*tip_r", z], "operation": "cut", "targets": ["Worm"], "name": f"Trim {n}"}) for n, z in (("top", "length/2"), ("bottom", "-length/2 - (3*lead + length)"))]
    c += [
          ("solid.cylinder", {"diameter": "shaft + gap", "height": "length + 2 mm", "base": [0, 0, "-length/2 - 1 mm"], "operation": "cut", "targets": ["Worm"], "name": "Hole"}),
          ("solid.box", {"length": "flat + 1 mm", "width": "shaft + gap", "height": "length", "corner": ["(shaft + gap)/2 - flat", "-(shaft + gap)/2", "-length/2"], "operation": "join", "targets": ["Worm"], "name": "Flat of a D"})]
    if kind == "half":
        c += [("solid.box", {"length": "4*tip_r", "width": "2*tip_r", "height": "length + 2 mm", "corner": ["-2*tip_r", "-2*tip_r", "-length/2 - 1 mm"], "operation": "cut", "targets": ["Worm"], "name": "Cut in half"})]
        c += [("solid.cylinder", {"diameter": f"{1.75 + PIN_PLAY} mm", "height": f"{PIN_DEEP + 1} mm", "base": [f"{x}pin_x", "-1 mm", f"{z}length/4"], "axis": [0, 1, 0], "operation": "cut", "targets": ["Worm"], "name": f"Pin hole {i}"}) for i, (x, z) in enumerate((("", ""), ("", "-"), ("-", ""), ("-", "-")), 1)]
        c += [("body.rename", {"body": "Worm", "name": "Half"})]
    return c


WARNINGS = {"Flat of a D": "a round shaft has no flat, so it adds nothing there"}
TOUCH = ("inspect.interference", {})


def variants(hw):
    return [DEFAULT, "half"]


def half_volume(p):
    return volume(p) / 2 - 4 * pi * ((1.75 + PIN_PLAY) / 2) ** 2 * PIN_DEEP


def insert(p, kind=DEFAULT, name="Worm", **where):
    return ("component.insert_design", {"path": "part.sc" if kind == DEFAULT else f"part-{kind}.sc", "name": name, "parameters": {k: f"{v} {unit(k)}".strip() for k, v in p.items()}, **where})


def turn(body, angle, axis=(0, 0, 1), at=(0, 0, 0)):
    return ("solid.move", {"bodies": [body], "axis": list(axis), "origin": list(at), "angle": f"{angle:.9f} deg"})


def wheel(p, teeth, width, fits, **more):
    """Settings of the wheel for this worm, and the distance between the shafts."""
    g = {**library("gear").defaults(fits), "module": p["module"], "press_angle": p["press_angle"], "backlash": p["backlash"], "teeth": teeth, "width": width, "helix_angle": lead_angle(p), **more}
    return g, p["worm_d"] / 2 + p["module"] * teeth / 2


def meshed(p, teeth, width, fits, **more):
    """Worm on Z, and its wheel on +X with its shaft along Y, in mesh."""
    g, a = wheel(p, teeth, width, fits, **more)
    return [insert(p), library("gear").insert(g, name="Wheel", folder="../gear/"), turn("Gear", 180 + 180 / teeth), ("solid.move", {"bodies": ["Gear"], "translate": [0, 0, -width / 2]}), turn("Gear", -90, (1, 0, 0)), ("solid.move", {"bodies": ["Gear"], "translate": [a, 0, 0]})], a


def rolling(p, teeth, width, fits, steps=4, play=0.8):
    """The worm turns once in steps; at each, the wheel also turns to almost the end of its play both ways."""
    c, a = meshed(p, teeth, width, fits)
    loose, y = play * degrees(p["backlash"] / 2 / (p["module"] * teeth / 2)), ((0, 1, 0), (a, 0, 0))
    for _ in range(steps):
        c += [TOUCH, turn("Gear", loose, *y), TOUCH, turn("Gear", -2 * loose, *y), TOUCH, turn("Gear", loose, *y), turn("Worm", 360 / steps), turn("Gear", -360 * p["starts"] / teeth / steps, *y)]
    return c


def checks(hw, fits):
    d = defaults(fits)
    cases = [("default", d), ("two threads, D shaft", {**d, "starts": 2, "flat": 0.5}), ("four threads", {**d, "starts": 4, "worm_d": 30.0}), ("small", {**d, "module": 1.5, "worm_d": 14.0, "length": 20.0, "shaft": 4.0, "backlash": 0.0}),
             ("large", {**d, "module": 5.0, "worm_d": 60.0, "length": 80.0, "press_angle": 25.0, "backlash": 1.0, "shaft": 20.0, "gap": 0.6, "flat": 2.0})]
    for what, p in cases:
        yield what, [insert(p)], {"Worm": volume(p)}
    for what, p in cases[:3]:
        yield f"{what}: half", [insert(p, "half")], {"Half": half_volume(p)}
    whole = [insert(d, "half", "A"), insert(d, "half", "B"), turn("Half (2)", 180, (1, 0, 0))]
    yield "two halves, one turned, don't overlap", whole + [TOUCH], None
    yield "and together are the whole worm", whole + [insert(d), ("solid.combine", {"target": "Worm", "tools": ["Half", "Half (2)"], "operation": "intersect"})], {"Worm": 2 * half_volume(d)}
    for what, over, teeth, width in (("one thread, 20 teeth", {}, 20, 10.0), ("one thread, 40 teeth", {}, 40, 10.0), ("two threads, 30 teeth", {"starts": 2}, 30, 10.0), ("four threads, 30 teeth", {"starts": 4, "worm_d": 30.0}, 30, 10.0), ("module 3, pressure angle 25", {"module": 3.0, "worm_d": 30.0, "length": 40.0, "press_angle": 25.0}, 20, 14.0)):
        yield f"with its wheel, {what}: rolls through a turn, and through its play, touching nothing", rolling({**d, **over}, teeth, width, fits), None


TEST = {"length": 25.0, "shaft": 6.0, "flat": 1.0}
TEETH, WIDTH = 20, 8.0                           # of the test wheel
PLATE, SIDE, FREE, LOW = 3.0, 5.0, 0.5, 1.0      # frame: plate, side walls, play beside the worm, worm to plate
KNOB = 25.0                                      # axle past the wall, to turn it by


def frame(p, fits):
    """Holds worm and wheel in mesh. Drawn in place; +Y is up when it prints."""
    g, a = wheel(p, TEETH, WIDTH, fits)
    slide = fits["joint_gap"]["peg_sliding"]["value"]
    floor, z = -(p["worm_d"] / 2 + ADD * p["module"] + LOW), p["length"] / 2 + FREE
    box = lambda n, l, w, h, corner, op: ("solid.box", {"length": l, "width": w, "height": h, "corner": corner, "operation": op, "name": n, **({"body_name": "Frame"} if op == "new" else {"targets": ["Frame"]})})
    rod = lambda n, d, h, base, axis, op: ("solid.cylinder", {"diameter": d, "height": h, "base": base, "axis": axis, "operation": op, "targets": ["Frame"], "name": n})
    top, wide, half = 8.0, 16.0, z + SIDE
    under = -WIDTH / 2 - floor - 0.5
    c = [box("Plate", wide / 2 + a + 8, PLATE, 2 * half, [-wide / 2, floor - PLATE, -half], "new"), box("Side 1", wide, top - floor, SIDE, [-wide / 2, floor, z], "join"), box("Side 2", wide, top - floor, SIDE, [-wide / 2, floor, -half], "join"),
         rod("Step", 11, under, [a, floor, 0], [0, 1, 0], "join"), rod("Peg", 6, under + WIDTH + 1.5, [a, floor, 0], [0, 1, 0], "join"), rod("Bearings", p["shaft"] + slide, 2 * half + 2, [0, 0, -half - 1], [0, 0, 1], "cut")]
    v = (wide / 2 + a + 8) * PLATE * 2 * half + 2 * wide * (top - floor) * SIDE + pi * 5.5 ** 2 * under + pi * 9 * (WIDTH + 1.5) - 2 * pi * (p["shaft"] + slide) ** 2 / 4 * SIDE
    return c, v, floor - PLATE


def axle(p):
    """D-shaped, its flat towards +X, as in the worm."""
    r, f = p["shaft"] / 2, p["flat"]
    z0, long = -(p["length"] / 2 + FREE + SIDE + 2), p["length"] + 2 * (FREE + SIDE) + 2 + KNOB
    return ([("solid.cylinder", {"diameter": 2 * r, "height": long, "base": [0, 0, z0], "operation": "new", "body_name": "Axle"}), ("solid.box", {"length": f + 1, "width": 2 * r + 2, "height": long + 2, "corner": [r - f, -r - 1, z0 - 1], "operation": "cut", "targets": ["Axle"]})],
            (pi * r * r - r * r * acos((r - f) / r) + (r - f) * sqrt(r * r - (r - f) ** 2)) * long, z0)


def printable(hw, fits):
    """Two halves of the worm, the wheel, an axle and a frame."""
    p = {**defaults(fits), **TEST}
    g, a = wheel(p, TEETH, WIDTH, fits, shaft=6.0, gap=fits["joint_gap"]["peg_sliding"]["value"])
    c, want = [], {}
    for i, n in enumerate(("Half", "Half (2)")):
        c += [insert(p, "half", f"Half {i + 1}"), turn(n, 90, (1, 0, 0)), ("solid.move", {"bodies": [n], "translate": [32 * i, 60, 0]})]
        want[n] = half_volume(p)
    c.append(library("gear").insert(g, name="Wheel", folder="../gear/", translate=[75, 60, 0]))
    want["Gear"] = library("gear").volume(g)
    made, want["Frame"], low = frame(p, fits)
    c += made + [turn("Frame", 90, (1, 0, 0)), ("solid.move", {"bodies": ["Frame"], "translate": [0, 10, -low]})]
    made, want["Axle"], z0 = axle(p)
    return c + made + [turn("Axle", 90, (0, 1, 0)), ("solid.move", {"bodies": ["Axle"], "translate": [-10 - z0, -20, p["shaft"] / 2 - p["flat"]]})], want


OVERHANG = (330.0, "all together: round roof of the shaft groove in each half, 6.4 wide, and of the two 6.5 bearings of the frame")
MIN_GAP = 0.8


def assembled(hw, fits):
    """The test print put together, standing on its plate."""
    p = {**defaults(fits), **TEST}
    return meshed(p, TEETH, WIDTH, fits, shaft=6.0, gap=fits["joint_gap"]["peg_sliding"]["value"])[0] + frame(p, fits)[0] + axle(p)[0] + [TOUCH, ("solid.move", {"bodies": ["Worm", "Gear", "Frame", "Axle"], "axis": [1, 0, 0], "origin": [0, 0, 0], "angle": "90 deg"})]
