"""Loose double-ended snap clip that joins two parts, with the slot for each. The clip prints flat, so its layers run along its arms.

Origin: in the plane where the parts meet, in the middle of the clip. Part A is below (z < 0), part B above. The arms bend along X, Y is the clip's thickness.
Bodies: Clip, CutA, CutB. The two ends of the clip are the same.

The arms of one end touch each other before they bend too far, and their length follows from that and the strain limit: they can't be overstrained going in.
"""
from math import cos, pi, radians, sin, sqrt, tan

WEB, CREST, POINT, RAMP, END, LEAD = 4.0, 0.4, 0.6, 30.0, 0.5, 0.4
#  middle piece; flat top of a hook; tip narrower than the clip by this, each side; slope of the tip; room past the tip; chamfer of the slots
SPARE = 0.2                                      # an arm can bend this much further than its hook needs
PRESETS = {"removable": 45.0, "fixed": 80.0}
DEFAULT_PRESET = "removable"
RANGES = {"arm_t": (1.2, 2.4), "hook": (0.6, 1.4), "thick": (3.0, 10.0), "hold_angle": (35.0, 80.0), "gap": (0.2, 0.6), "slack": (0.0, 0.4)}
OVERHANG = (12.0, "ledges the hooks hold on, at the most 1 mm wide")
# No MIN_WALL: it reports the hooks' flat tops, 0.4 wide. Calculated: arm_t for the arms, SKIN round the slots of the test pieces


def defaults(fits, preset=DEFAULT_PRESET):
    return {"arm_t": 1.6, "hook": 0.8, "thick": 4.0, "hold_angle": PRESETS[preset], "gap": fits["joint_gap"]["tab_sliding"]["value"], "slack": fits["snap_fit"]["slack"]["value"]}


def limit(fits):
    return fits["snap_strain"]["along_layers"]["value"]


def unit(k):
    return "deg" if k.endswith("angle") else "mm"


def shape(p, fits):
    s = {"cot": 1 / tan(radians(p["hold_angle"])), "inner": 2 * (p["hook"] + SPARE)}
    s["half"] = s["inner"] / 2 + p["arm_t"]
    s["bend"] = p["hook"] + SPARE
    s["arm_l"] = sqrt(150 * p["arm_t"] * s["bend"] / limit(fits))
    s["root"] = WEB / 2 + s["inner"] / 2
    s["hold"] = s["root"] + s["arm_l"]                       # where the hook's holding face starts
    s["peak"] = s["hold"] + p["hook"] * s["cot"]
    s["tip"] = s["peak"] + CREST + (p["hook"] + POINT) / tan(radians(RAMP))
    s["slot"] = s["half"] + p["gap"] / 2
    s["ledge"] = s["hold"] + p["gap"] / 2 * s["cot"] - p["slack"]
    return s


def clip_volume(p, fits):
    s, h = shape(p, fits), p["hook"]
    side = s["half"] * s["hold"] + (s["half"] + h / 2) * h * s["cot"] + (s["half"] + h) * CREST + (s["half"] + (h - POINT) / 2) * (s["tip"] - s["peak"] - CREST)
    return 4 * p["thick"] * (side - s["inner"] / 2 * (s["tip"] - s["root"]) - pi * (s["inner"] / 2) ** 2 / 4)


def slot_volume(p, fits):
    s, h = shape(p, fits), p["hook"]
    side = (s["slot"] + LEAD) * OUT + s["slot"] * s["ledge"] + LEAD ** 2 / 2 + (s["slot"] + h / 2) * h * s["cot"] + (s["slot"] + h) * (s["tip"] + END - s["ledge"] - h * s["cot"])
    return 2 * side * (p["thick"] + p["gap"])


OUT = 0.5                                        # how far a slot reaches past the meeting plane


def commands(hw, fits):
    d = defaults(fits)
    notes = {"arm_t": "Thickness of an arm, across its bend.", "hook": "How far a hook sticks out.", "thick": "Thickness of the clip, which is its height on the bed. More holds more.",
             "hold_angle": "Slope of the holding faces. 45 pulls out again, 80 holds for good. Set by the preset.", "gap": "TOTAL play of the clip in its slots, across. tab_sliding in fits.yaml.",
             "slack": "How far the parts can move apart before the hooks touch, on each side. snap_fit in fits.yaml."}
    c = [("parameters.add", {"name": k, "expression": f"{v} {unit(k)}", "comment": "{} Range {:g} to {:g}".format(notes[k], *RANGES[k])}) for k, v in d.items()]
    c += [("parameters.add", {"name": n, "expression": e, "comment": "Worked out: " + note, **u}) for n, e, note, u in [
        ("cot", "cos(hold_angle)/sin(hold_angle)", "for the holding faces", {"unit": ""}),
        ("inner", f"2*(hook + {SPARE} mm)", "between the arms. They touch before they bend too far", {}),
        ("half", "inner/2 + arm_t", "half the clip's width, without hooks", {}),
        ("arm_l", f"sqrt({150 / limit(fits):.9f}*arm_t*inner/2)", f"part of an arm that bends, for at most {limit(fits):g} % strain", {}),
        ("root", f"{WEB / 2} mm + inner/2", "where the arms start", {}), ("hold", "root + arm_l", "where the holding faces start", {}),
        ("peak", "hold + hook*cot", "where the hooks are widest", {}), ("tip", f"peak + {CREST} mm + (hook + {POINT} mm)*{1 / tan(radians(RAMP)):.9f}", "half the clip's length", {}),
        ("slot", "half + gap/2", "half the slot's width", {}), ("ledge", "hold + gap/2*cot - slack", "where the slot widens for the hooks", {}),
        ("slot_deep", f"tip + {END} mm", "depth of each slot. The parts need about 1.5 more", {}), ("slot_wide", "2*(slot + hook)", "widest part of a slot", {})]]

    def outline(name, points, thick, body):
        """Extrude a shape, given as (x, z) on its right side, both sides of the XZ plane."""
        pts = [(x, z) for x, z in points] + [(f"-({x})", z) for x, z in reversed(points)]
        return [("sketch.create", {"plane": "XZ", "offset": f"-({thick})/2", "name": f"{name} outline"}), ("sketch.line", {"points": [[x, f"-({z})"] for x, z in pts], "closed": True}), ("sketch.finish", {}),
                ("solid.extrude", {"sketch": f"{name} outline", "distance": thick, "operation": "new", "body_name": body, "name": name})]

    end = [("half", "hold"), ("half + hook", "peak"), ("half + hook", f"peak + {CREST} mm"), (f"half - {POINT} mm", "tip")]
    c += outline("Body", [(x, f"-({z})") for x, z in reversed(end)] + end, "thick", "Clip")
    for n, z, axis in (("top", "root", 1), ("bottom", "-tip - 1 mm", -1)):
        c += [("solid.box", {"length": "inner", "width": "thick + 2 mm", "height": "tip + 1 mm - root", "corner": ["-inner/2", "-thick/2 - 1 mm", z], "operation": "cut", "targets": ["Clip"], "name": f"Between {n}"}),
              ("solid.cylinder", {"diameter": "inner", "height": "thick + 2 mm", "base": [0, "-thick/2 - 1 mm", "root" if axis > 0 else "-root"], "axis": [0, 1, 0], "operation": "cut", "targets": ["Clip"], "name": f"Round {n}"})]
    slot = [(f"slot + {LEAD} mm", f"0*slot - {OUT} mm"), (f"slot + {LEAD} mm", "0*slot"), ("slot", f"0*slot + {LEAD} mm"), ("slot", "ledge"), ("slot + hook", "ledge + hook*cot"), ("slot + hook", "slot_deep")]
    c += outline("Slot A", [(x, f"-({z})") for x, z in slot], "thick + gap", "CutA") + outline("Slot B", slot, "thick + gap", "CutB")
    return c + [("config.column", {"param": "hold_angle"})] + [("config.row", {"name": n, "values": {"param:hold_angle": f"{v} deg"}}) for n, v in PRESETS.items()]


def over(p):
    return {k: f"{v} {unit(k)}" for k, v in p.items()}


def insert(p, name="Clip", **where):
    return ("component.insert_design", {"path": "part.sc", "name": name, "parameters": over(p), **where})


def blocks(p, fits, wide=None, y=None):
    """Two parts joined by a clip."""
    s = shape(p, fits)
    w, y, h = wide or 2 * (s["slot"] + p["hook"] + SKIN), y or p["thick"] + p["gap"] + 2 * SKIN, s["tip"] + END + SKIN
    box = lambda n, z: ("solid.box", {"length": w, "width": y, "height": h, "corner": [-w / 2, -y / 2, z], "operation": "new", "body_name": n})
    solid = w * y * h - slot_volume(p, fits) + 2 * (s["slot"] + LEAD) * OUT * (p["thick"] + p["gap"])
    return [box("Part A", -h), box("Part B", 0), insert(p), ("solid.combine", {"target": "Part A", "tools": ["CutA"], "operation": "cut"}),
            ("solid.combine", {"target": "Part B", "tools": ["CutB"], "operation": "cut"})], solid, (w, y, h)


SKIN = 2.0                                       # plastic round the slots of the test pieces


def bite(p, fits, d, n=20000):
    """What a clip end and its slot share when the part is pulled d away without the arms bending: 2 x area over the holding face, in strips along x."""
    s = shape(p, fits)
    lo, hi = s["slot"], s["half"] + p["hook"]
    v = sum(max(0.0, (s["ledge"] + (x - s["slot"]) * s["cot"] + d) - (s["hold"] + (x - s["half"]) * s["cot"])) for x in (lo + (i + 0.5) * (hi - lo) / n for i in range(n)))
    return 2 * v * (hi - lo) / n * p["thick"]


def checks(hw, fits):
    touch = ("inspect.interference", {})
    low, high = ({k: v[i] for k, v in RANGES.items()} for i in (0, 1))
    cases = [(n, defaults(fits, n)) for n in PRESETS] + [("low end of every range", low), ("high end of every range", high), ("thick arms, small hooks", {**low, "arm_t": 2.4, "hold_angle": 60.0}),
                                                        ("thin arms, big hooks", {**high, "arm_t": 1.2, "hold_angle": 45.0})]
    for what, p in cases:
        s = shape(p, fits)
        assert 150 * p["arm_t"] * s["bend"] / s["arm_l"] ** 2 <= limit(fits) + 1e-9 and p["hook"] - p["gap"] / 2 >= 0.29, what
        cut = (slot_volume(p, fits), (2 * (s["slot"] + max(p["hook"], LEAD)), p["thick"] + p["gap"], s["tip"] + END + OUT))
        yield what, [insert(p)], {"Clip": (clip_volume(p, fits), (2 * (s["half"] + p["hook"]), p["thick"], 2 * s["tip"])), "CutA": cut, "CutB": cut}
        joined, solid, _ = blocks(p, fits)
        yield f"{what}: clip in two parts, touching nothing", joined + [touch], {"Part A": solid, "Part B": solid, "Clip": clip_volume(p, fits)}
        if p["slack"]:
            yield f"{what}: part B pulled by 95 % of its slack", joined + [("solid.move", {"bodies": ["Part B"], "translate": [0, 0, 0.95 * p["slack"]]}), touch], None
        yield (f"{what}: pulled further, both hooks hold by the calculated volume", joined + [("solid.move", {"bodies": ["Part B"], "translate": [0, 0, p["slack"] + 0.2]}),
               ("solid.remove", {"bodies": ["Part A"]}), ("solid.combine", {"target": "Clip", "tools": ["Part B"], "operation": "intersect"})], {n: bite(p, fits, p["slack"] + 0.2) / 2 for n in ("Clip", "Clip (1)")})
        # An arm bent as far as its hook needs: the tip then still fits the slot's entry with the other arm bent as well
        assert s["half"] - POINT < s["slot"] and 2 * (s["half"] + p["hook"] - s["bend"]) < 2 * s["slot"], f"{what}: can't go in"


def printable(hw, fits):
    """Two joints: removable (one mark) and fixed (two marks). Every part has its slot facing up; the clips lie flat, with a spare."""
    c, want, x = [], {}, 0.0
    names = lambda b, i: b + (f" ({i})" if i > 1 else "")
    n = 0
    for k, preset in enumerate(PRESETS):
        p = defaults(fits, preset)
        s = shape(p, fits)
        _, solid, (w, y, h) = blocks(p, fits)
        for side in (0, 1):
            n += 1
            at, body = [(w + 4) * k, (y + 4) * side, h], f"{preset} {side + 1}"
            c += [("solid.box", {"length": w, "width": y, "height": h, "corner": [at[0] - w / 2, at[1] - y / 2, 0], "operation": "new", "body_name": body}), insert(p, f"Slot {n}", translate=at),
                  ("solid.combine", {"target": body, "tools": ["CutA"], "operation": "cut"}), ("solid.remove", {"bodies": ["Clip", "CutB"]})]
            v = solid
            for m in range(k + 1):
                c.append(("solid.box", {"length": 1, "width": 1.6, "height": 4, "corner": [at[0] - 2 + 3 * m, at[1] + (y / 2 - 0.6 if side else -y / 2 - 1), h - 6], "operation": "cut", "targets": [body]}))
                v -= 1 * 0.6 * 4
            want[body] = v
    for i, preset in enumerate(("removable", "removable", "fixed")):
        p = defaults(fits, preset)
        s = shape(p, fits)
        body = f"Clip {i + 1}"
        c += [insert(p, body, matrix=[1, 0, 0, 30 + 12 * i, 0, 0, -1, 6, 0, 1, 0, p["thick"] / 2]), ("solid.remove", {"bodies": ["CutA", "CutB"]}), ("body.rename", {"body": "Clip", "name": body})]
        v = clip_volume(p, fits)
        for m in range(1 if preset == "removable" else 2):
            c.append(("solid.box", {"length": 0.8, "width": 2, "height": 1, "corner": [30 + 12 * i - 1.6 + 1.6 * m, 5, p["thick"] - 0.4], "operation": "cut", "targets": [body]}))
            v -= 0.8 * 2 * 0.4
        want[body] = v
    return c, want


MIN_GAP = 1.0


def assembled(hw, fits):
    """Two parts joined, cut through the middle, and a clip beside them."""
    p = defaults(fits)
    return blocks(p, fits, 24.0, 12.0)[0] + [insert(p, "Loose", translate=[24, 0, 0]), ("solid.remove", {"bodies": ["CutA", "CutB"]}), ("inspect.interference", {})]


SECTION = "y=0,flip"


def loads(hw, fits):
    """For tools/strength.py."""
    p = defaults(fits, "fixed")
    s = shape(p, fits)
    hook = lambda x, z, c, side: (abs(x) > s["half"] + 0.01) & (z * side > 0) & (c * side < -0.9)
    return [{"name": "Two parts pulled apart, fixed clip", "note": "The default clip with `hold_angle` 80, 4 mm thick. One part holds the hooks of one end, the other pulls at the other end. **Not simulated:** the hooks slipping off, and the parts themselves. "
             "The removable clip lets go much earlier: see How hard it holds.",
             "commands": [insert(p)], "remove": ["CutA", "CutB"], "force": (0, 0, 1), "up": {"lying flat": (0, 1, 0), "standing, don't": (0, 0, 1)}, "look": (0.5, -1, 0.3),
             "held": lambda x, y, z, a, b, c: hook(x, z, c, -1), "push": lambda x, y, z, a, b, c: hook(x, z, c, 1)}]
