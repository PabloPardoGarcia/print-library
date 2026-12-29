"""Clearance hole for a screw: head sunk, countersunk or on the surface. One Cut body, no Add."""
from math import pi, radians, sqrt, tan

HEAD_GAP, ABOVE, BRIDGE, THICK = 0.2, 1.0, 0.2, 10.0      # HEAD_GAP: head below the surface, an estimate. fit-gauge uses it too
LEAD, SMALL_LEAD = 0.4, 0.2                       # chamfer at the opening: of a head recess, and of a plain hole, where the head rests on that edge. Estimates
VIEW = "below"
RANGES = {"recess": (0.0, 9.0), "bridge": (0.0, 0.4), "thickness": (4.0, 60.0), "above": (0.5, 30.0), "cone_angle": (0.0, 120.0), "lead": (0.0, 1.0), "lead_out": (0.0, 1.0)}
WARNINGS = {"Lead": "adds nothing when lead is 0 or the head is countersunk, by design", "Lead out": "adds nothing when lead_out is 0, by design",
            "Cone": "adds nothing when cone_angle is 0, by design",
            "Bridge 1": "adds nothing when bridge is 0, by design", "Bridge 2": "adds nothing when bridge is 0, by design"}
OVERHANG = (40.0, "recess roof, bridged in two steps: enough for heads up to about M8")
# No MIN_WALL: it would report the 0.2 bridging steps. The thinnest wall of the test print is the 2.4 or more over the M3 steps


def presets(hw, fits):
    """One per screw (`M3`, `M3 countersunk`), and one per thread for a head that stays on the surface."""
    screws = hw["screws"]["sizes"]
    for i, s in enumerate(screws):
        t, head, extra = s["thread"], s.get("head", "socket"), fits["screw_head_extra_d"][s["thread"]]["value"]
        base = {"clear_d": fits["screw_clearance_d"][t]["value"], "recess_d": s["head_d"] + extra}
        cone = s.get("cone_angle", 0.0)
        yield {"name": t if head == "socket" else f"{t} {head}", **base, "recess": 0.0 if cone else s["head_h"] + HEAD_GAP,
               "bridge": 0.0 if cone else BRIDGE, "cone_angle": cone, "lead": LEAD}
        if t not in [x["thread"] for x in screws[:i]]:
            widest = max(x["head_d"] for x in screws if x["thread"] == t) + extra
            yield {"name": f"{t} surface", **base, "recess_d": widest, "recess": 0.0, "bridge": 0.0, "cone_angle": 0.0, "lead": SMALL_LEAD}


def cone_depth(p):
    return (p["recess_d"] - p["clear_d"]) / 2 / tan(radians(p["cone_angle"] / 2)) if p["cone_angle"] else 0.0


def lead_volume(d, deep):
    """What a 45 degree chamfer takes away around the end of a round hole."""
    return pi * (d * deep * deep / 2 + deep ** 3 / 3)


def rim(p):
    """Depth of the chamfer at the surface: none on a cone that starts there, and never deeper than the recess."""
    if p["recess"]:
        return min(p["lead"], p["recess"])
    return 0.0 if p["cone_angle"] else p["lead"]


def volume(p, thick=THICK, above=ABOVE):
    c, h = p["clear_d"], p["recess_d"]
    hole = pi * c * c / 4
    v = hole * (thick - p["recess"]) + pi * h * h / 4 * (p["recess"] + above) + lead_volume(h if p["recess"] else c, rim(p)) + lead_volume(c, p.get("lead_out", 0.0))
    if p["cone_angle"]:                          # the bridging steps are left out
        return v + cone_depth(p) * (pi * (c * c + c * h + h * h) / 12 - hole)
    return v + (p["bridge"] if p["recess"] else 0) * ((sqrt(h * h - c * c) * c - hole) + (c * c - hole))


def unit(name):
    return "deg" if name.endswith("angle") else "mm"


def commands(hw, fits):
    rows = list(presets(hw, fits))
    m3 = next(r for r in rows if r["name"] == "M3")
    rng = lambda k: " Range {:g} to {:g}".format(*RANGES[k]) if k in RANGES and k != "cone_angle" else ""   # its note says 0, or 60 to 120
    c = [("parameters.add", {"name": n, "expression": f"{v} {unit(n)}", "comment": note + rng(n)}) for n, v, note in [
        ("clear_d", m3["clear_d"], "Hole the screw passes through. Set by the preset, from fits.yaml"),
        ("recess_d", m3["recess_d"], "Head recess diameter. Set by the preset, from fits.yaml"),
        ("recess", m3["recess"], "Head recess depth. 0 = the head sits on the surface"),
        ("bridge", BRIDGE, "Two bridging steps under the recess, so it prints face down. One layer height; 0 = none"),
        ("thickness", THICK, "How far the hole goes in from the surface"),
        ("above", ABOVE, "Space cleared above the surface, over the head"),
        ("cone_angle", 0.0, "Countersunk head: full angle of its cone, 90 deg for metric screws. 0 = flat under the head, or 60 to 120 deg."),
        ("lead", LEAD, "45 degree chamfer at the surface, to guide the screw in. Set by the preset. 0 = none. Ignored for a countersunk head level with the surface."),
        ("lead_out", 0.0, "The same at the far end, for a side that lies on the bed. Only with thickness = the real thickness. 0 = none."),
    ]]
    c += [("parameters.add", {"name": n, "expression": e, "comment": note}) for n, e, note in [
        ("cone_h", "if(gt(cone_angle; 0 deg); (recess_d - clear_d)/2/tan(max(cone_angle; 1 deg)/2); 0 mm)", "Worked out: depth of the cone"),
        ("rim", "if(gt(recess; 0 mm); min(lead; recess); if(gt(cone_angle; 0 deg); 0 mm; lead))", "Worked out: real depth of the chamfer at the surface"),
        ("mouth_d", "if(gt(recess; 0 mm); recess_d; clear_d)", "Worked out: what opens at the surface"),
        ("step", "if(gt(cone_angle; 0 deg); 0 mm; if(gt(recess; 0 mm); bridge; 0 mm))", "Worked out: bridge, or 0 where there is no flat recess roof")]]
    slot = "sqrt(recess_d*recess_d - clear_d*clear_d)"
    c += [
        ("solid.cylinder", {"diameter": "clear_d", "height": "thickness", "base": [0, 0, "-thickness"], "operation": "new", "name": "Hole", "body_name": "Cut"}),
        ("solid.cylinder", {"diameter": "recess_d", "height": "recess + above", "base": [0, 0, "-recess"], "operation": "join", "targets": ["Cut"], "name": "Head"}),
        ("solid.cone", {"diameter": "clear_d", "top_diameter": "recess_d", "height": "max(cone_h; 0.1 mm)", "base": [0, 0, "-recess - cone_h"], "operation": "join", "targets": ["Cut"], "name": "Cone"}),
        ("solid.box", {"length": slot, "width": "clear_d", "height": "step + 0.1 mm", "corner": [f"-{slot}/2", "-clear_d/2", "-recess - step"], "operation": "join", "targets": ["Cut"], "name": "Bridge 1"}),
        ("solid.box", {"length": "clear_d", "width": "clear_d", "height": "2*step + 0.1 mm", "corner": ["-clear_d/2", "-clear_d/2", "-recess - 2*step"], "operation": "join", "targets": ["Cut"], "name": "Bridge 2"}),
        # When off, both cones hide inside the hole
        ("solid.cone", {"diameter": "mouth_d - if(gt(rim; 0 mm); 0 mm; 0.4 mm)", "top_diameter": "mouth_d + 2*rim - if(gt(rim; 0 mm); 0 mm; 0.2 mm)", "height": "max(rim; 0.1 mm)", "base": [0, 0, "-rim"], "operation": "join", "targets": ["Cut"], "name": "Lead"}),
        ("solid.cone", {"diameter": "clear_d + 2*lead_out - if(gt(lead_out; 0 mm); 0 mm; 0.2 mm)", "top_diameter": "clear_d - if(gt(lead_out; 0 mm); 0 mm; 0.4 mm)", "height": "max(lead_out; 0.1 mm)", "base": [0, 0, "-thickness"], "operation": "join", "targets": ["Cut"], "name": "Lead out"}),
    ]
    cols = ["clear_d", "recess_d", "recess", "bridge", "cone_angle", "lead"]
    c += [("config.column", {"param": k}) for k in cols]
    c += [("config.row", {"name": r["name"], "values": {f"param:{k}": f"{r[k]} {unit(k)}" for k in cols}}) for r in rows]
    return c


def checks(hw, fits):
    rows = [r for r in presets(hw, fits) if not r["name"].endswith("surface")]
    every, want = [], {}
    for i, r in enumerate(presets(hw, fits)):
        every.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], "translate": [i * 25, 0, 0]}))
        want["Cut" + (f" ({i + 1})" if i else "")] = volume(r)
    yield "every preset has the calculated size", every, want
    for name, extra in [("countersunk", {}), ("countersunk below the surface, bridge ignored", {"recess": 2.0, "bridge": 0.2})]:
        p = {**rows[-1], "recess": 0.0, "bridge": 0.0, "cone_angle": 90.0, **extra}
        yield (f"any screw can be made {name}", [("component.insert_design", {"path": "part.sc", "configuration": rows[-1]["name"],
               "parameters": {k: f"{p[k]} {unit(k)}" for k in ("recess", "bridge", "cone_angle")}})], {"Cut": volume(p)})
    for name, extra in [("a chamfer of 1 at both ends", {}), ("a chamfer never deeper than the recess", {"recess": 0.5}), ("a plain hole with both chamfers", {"recess": 0.0}), ("no chamfer", {"lead": 0.0, "lead_out": 0.0})]:
        p = {**rows[0], "lead": 1.0, "lead_out": 1.0, **extra}
        yield (name, [("component.insert_design", {"path": "part.sc", "configuration": rows[0]["name"], "parameters": {k: f"{p[k]} mm" for k in ("recess", "lead", "lead_out")}})], {"Cut": volume(p)})
    for r in rows:
        for i, end in enumerate(("low", "high")):
            p = {k: x[i] for k, x in RANGES.items()}
            over = {k: f"{x} {unit(k)}" for k, x in p.items()}
            yield (f"{r['name']}: {end} end of every range",
                   [("component.insert_design", {"path": "part.sc", "configuration": r["name"], "parameters": over})], {"Cut": (volume({**r, **p}, p["thickness"], p["above"]), (r["recess_d"] + 2 * rim(p),) * 2 + (p["thickness"] + p["above"],))})


def printable(hw, fits):
    """Test print: the recesses face the bed, which is the hard way round."""
    rows = [r for r in presets(hw, fits) if not r["name"].endswith("surface")]
    pitch, high = max(r["recess_d"] for r in rows) + 6, max(r["recess"] + cone_depth(r) for r in rows) + 2.8
    c = [("solid.box", {"length": pitch * len(rows), "width": pitch, "height": high, "corner": [0, 0, 0], "body_name": "Screw hole test"})]
    v = pitch * len(rows) * pitch * high
    for i, r in enumerate(rows):
        c.append(("component.insert_design", {"path": "part.sc", "configuration": r["name"], "name": r["name"], "parameters": {"thickness": f"{high} mm"},
                                              "translate": [pitch * (i + 0.5), pitch / 2, 0], "axis": [1, 0, 0], "angle": "180 deg"}))
        v -= volume(r, high, 0)
    tools = [f"Cut ({i + 1})" if i else "Cut" for i in range(len(rows))]
    c.append(("solid.combine", {"target": "Screw hole test", "tools": tools, "operation": "cut"}))
    return c, {"Screw hole test": v}


def cutaway(hw, fits):
    """Y of the cut through the holes, for the second picture."""
    return (max(r["recess_d"] for r in presets(hw, fits) if not r["name"].endswith("surface")) + 6) / 2


SECTION = "y=0,flip"


def assembled(hw, fits):
    """A part held on another by two screws, one head sunk and one on the surface, cut through the middle."""
    t, held, base, c, tools = "M3", 6.0, 9.0, [], []
    s = next(r for r in hw["screws"]["sizes"] if r["thread"] == t and not r.get("cone_angle"))
    rows, d = {r["name"]: r for r in presets(hw, fits)}, float(t[1:])
    c += [("solid.box", {"length": 32, "width": 14, "height": held, "corner": [-16, -7, 0], "body_name": "Held part"}),
          ("solid.box", {"length": 32, "width": 14, "height": base, "corner": [-16, -7, -base], "body_name": "Other part"})]
    for i, (name, x) in enumerate(((t, -8), (f"{t} surface", 8))):
        c.append(("component.insert_design", {"path": "part.sc", "configuration": name, "name": name, "translate": [x, 0, held], "parameters": {"thickness": f"{held} mm"}}))
        tools.append("Cut" + (f" ({i + 1})" if i else ""))
    c.append(("solid.combine", {"target": "Held part", "tools": tools, "operation": "cut"}))
    for i, (name, x) in enumerate(((t, -8), (f"{t} surface", 8)), 1):
        seat = held - rows[name]["recess"]           # underside of the head
        long = min(n for n in map(float, s["lengths"]) if n - seat >= 5)
        c += [("solid.cylinder", {"diameter": d, "height": base, "base": [x, 0, -base], "operation": "cut", "targets": ["Other part"]}),
              ("solid.cylinder", {"diameter": d, "height": long, "base": [x, 0, seat - long], "operation": "new", "body_name": f"Screw {i}"}),
              ("solid.cylinder", {"diameter": s["head_d"], "height": s["head_h"], "base": [x, 0, seat], "operation": "join", "targets": [f"Screw {i}"]})]
    return c + [("inspect.interference", {})]


UNDER = 1.5                                      # least plastic under a head, as the card suggests


def loads(hw, fits):
    """For tools/strength.py: the head pulling on the plastic under it, bridging steps included."""
    out = []
    for t, bridge in (("M3", BRIDGE), ("M3", 0.0), ("M2", BRIDGE)):
        r, s = next(r for r in presets(hw, fits) if r["name"] == t), next(s for s in hw["screws"]["sizes"] if s["thread"] == t and not s.get("cone_angle"))
        thick, seat, head = r["recess"] + UNDER, -r["recess"], s["head_d"] / 2
        out.append({"name": f"{t} head pulling on {UNDER} mm of plastic, " + ("with bridging steps" if bridge else "`bridge` 0"),
                    "note": f"The held part is pulled off its screw. It is a block of 20 x 20 mm, {thick:g} mm thick, held at its sides, and {UNDER} mm of it is left under the sunk head. "
                            + ("The steps leave the head little to rest on, and that plastic gives first. " if bridge else "For a recess that faces up on the bed. ") +
                            "**Not simulated:** the screw, what it is screwed into, and the force of tightening it, which comes on top. A thin part can bend before this.",
                    "commands": [("solid.box", {"length": 20, "width": 20, "height": thick, "corner": [-10, -10, -thick], "body_name": "Block"}),
                                 ("component.insert_design", {"path": "part.sc", "configuration": t, "parameters": {"bridge": f"{bridge} mm"}}),
                                 ("solid.combine", {"target": "Block", "tools": ["Cut"], "operation": "cut"})],
                    "force": (0, 0, -1), "up": {"flat, recess up or down": (0, 0, 1), "on its side": (1, 0, 0)}, "cut": ("y", 0.0, "above"), "look": (0.5, -1, 0.7), "pull": False,
                    "held": lambda x, y, z, a, b, c: (abs(x) > 9.99) | (abs(y) > 9.99),
                    "push": lambda x, y, z, a, b, c, seat=seat, head=head: (abs(z - seat) < 0.01) & (c > 0.9) & (x * x + y * y < head * head)})
    return out
