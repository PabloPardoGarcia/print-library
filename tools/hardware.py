#!/usr/bin/env python3
"""Build the CAD models of the hardware: components from hardware/<name>/spec.yaml, fasteners from hardware/fasteners.yaml.

    python3 tools/hardware.py [name ...]              model.sc, keepout.sc, their .step files, card.md and picture ("fasteners" is a name too)
    python3 tools/hardware.py --compare [name ...]    hold each component against its maker's own CAD file (downloaded once)

A component is drawn from the numbers in its spec, so the two can't disagree. --compare is the check from outside:
every point of the maker's model must lie inside model + keepout. guides/HARDWARE.md explains the format of a spec.
"""
import json, math, os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
COMPARE = "--compare" in sys.argv
if __name__ == "__main__" and "HARDWARE_ENV" not in os.environ:      # start again with the packages it needs
    uv = shutil.which("uv") or sys.exit("tools/hardware.py needs uv: https://docs.astral.sh/uv/")
    use = ["--no-project", "--with", "pyyaml"] + (["--python", "3.12", "--with", "build123d==0.13.0"] if COMPARE else []) + ["python"]
    cached = subprocess.run([uv, "run", "--offline", *use, "-c", ""], capture_output=True).returncode == 0
    sys.exit(subprocess.run([uv, "run", *["--offline"] * cached, *use, __file__, *sys.argv[1:]], env={**os.environ, "HARDWARE_ENV": "1"}).returncode)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import JOBS, ROOT, catalog, cli, components, data, digest, run

HW = ROOT / "hardware"
LOCK = ROOT / "tools" / "built-hardware.json"
CACHE = Path.home() / ".cache" / "print-library"
COLORS = {"board": "#2e7d4f", "metal": "#b9bec4", "black": "#26282b", "brass": "#c9a227", "white": "#f2f2f2", "blue": "#3d6fb5",
          "purple": "#6a3fa0", "clear": "#cfd8e6", "glass": "#10151c", "grey": "#8a9097", "keepout": "#e0483e"}
SLACK = 0.15                                     # --compare: how far a maker's model may stick out of ours, in mm


# ---------------------------------------------------------------- shapes
# {x: [a, b], y: [a, b], z: [a, b], r: corner radius seen from above} or {d: 5, at: [x, y], z: [a, b]}; a cylinder may lie
# along x or y instead: {d: 5, at: [y, z], x: [a, b]}. {flats: 14, at: [x, y], z: [a, b]} is a hexagon.
def axis(s):
    return next(a for a in "xyz" if a in s)


def bounds(s):
    if "at" not in s:
        return [s["x"][0], s["y"][0], s["z"][0]], [s["x"][1], s["y"][1], s["z"][1]]
    a, half = axis(s), [s["d"] / 2] * 2 if "d" in s else [s["flats"] / 2, s["flats"] / math.sqrt(3)]
    across = [c for c in "xyz" if c != a]
    lo, hi = {a: s[a][0]}, {a: s[a][1]}
    for c, m, h in zip(across, s["at"], half):
        lo[c], hi[c] = m - h, m + h
    return [lo[c] for c in "xyz"], [hi[c] for c in "xyz"]


def draw(s, body, operation):
    """Commands for one shape. A hexagon is only for new bodies along z."""
    how = {"operation": operation, **({"body_name": body} if operation == "new" else {"targets": [body]})}
    lo, hi = bounds(s)
    if "flats" in s:
        n = f"{body} outline"
        return [("sketch.create", {"plane": {"origin": [0, 0, lo[2]], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}, "name": n}),
                ("sketch.polygon.circumscribed", {"center": s["at"], "diameter": s["flats"], "sides": 6, "angle": 0}),
                ("sketch.finish", {}), ("solid.extrude", {"sketch": n, "distance": hi[2] - lo[2], **how})]
    if "d" in s:
        a = axis(s)
        base = [s[a][0] if c == a else dict(zip([c for c in "xyz" if c != a], s["at"]))[c] for c in "xyz"]
        return [("solid.cylinder", {"diameter": s["d"], "height": s[a][1] - s[a][0], "base": base, "axis": [int(c == a) for c in "xyz"], **how})]
    c = [("solid.box", {"length": hi[0] - lo[0], "width": hi[1] - lo[1], "height": hi[2] - lo[2], "corner": lo, **how})]
    if s.get("r"):
        z = (lo[2] + hi[2]) / 2
        c.append(("solid.fillet", {"edges": [[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1])], "radius": s["r"], "body": body}))
    return c


def cuts(b):
    return [] if "cut" not in b else [b["cut"]] if isinstance(b["cut"], dict) else b["cut"]


def adds(b):
    return b["shape"] if isinstance(b["shape"], list) else [b["shape"]]


# ---------------------------------------------------------------- components
def bodies(spec):
    """The solid things: the board with its holes, then the parts on it."""
    out = []
    if "board" in spec:
        b = spec["board"]
        t = b["shape"]["z"] if isinstance(b["shape"], dict) else b["shape"][0]["z"]
        holes = [{"d": h["d"], "at": at, "z": [t[0] - 1, t[1] + 1]} for h in spec.get("holes", []) for at in h["at"]]
        out.append({"name": "Board", "color": "board", **b, "cut": cuts(b) + holes})
    return out + spec.get("bodies", [])


def plug(port, connectors):
    """The room a plug and its cable's bend need in front of a socket."""
    c, out = connectors[port["connector"]], port["out"]
    a, sign = out[1], 1 if out[0] == "+" else -1
    w, h = (c["plug_h"], c["plug_w"]) if port.get("turned") else (c["plug_w"], c["plug_h"])
    if a == "z":                                 # facing up or down: width along the port's `along`, x unless said
        size = {"x": w, "y": h} if port.get("along", "x") == "x" else {"x": h, "y": w}
    else:
        size = {"y" if a == "x" else "x": w, "z": h}
    m = dict(zip("xyz", port["at"]))
    shape = {k: [m[k] - v / 2, m[k] + v / 2] for k, v in size.items()}
    far = m[a] + sign * (c["plug_l"] + c["bend"])
    shape[a] = sorted([m[a], far])
    return {"name": f"Plug {port['name']}", "shape": shape, "why": f"{port['connector']} plug {c['plug_l']:g} long, then {c['bend']:g} for the cable to bend"}


def keepouts(spec, connectors):
    return [plug(p, connectors) for p in spec.get("ports", []) if p.get("plug", True)] + spec.get("keep_out", [])


def commands(things, color=None):
    c = []
    for b in things:
        first, *rest = adds(b)
        c += draw(first, b["name"], "new")
        for s in rest:
            c += draw(s, b["name"], "join")
        for s in cuts(b):
            c += draw(s, b["name"], "cut")
        c.append(("appearance.assign", {"bodies": [b["name"]], "color": COLORS[color or b.get("color", "black")], "opacity": 0.3 if color else 1}))
    return c


def check(name, things, got):
    """Each body closed, and as large as the numbers in the spec say."""
    bad = [f"{n} is not a closed solid" for n, b in got.items() if not b["closed"]]
    if sorted(b["name"] for b in things) != sorted(got):
        bad.append(f"bodies {sorted(got)}, expected {sorted(b['name'] for b in things)}")
    for b in things:
        lo, hi = zip(*map(bounds, adds(b)))
        want = [min(x) for x in zip(*lo)] + [max(x) for x in zip(*hi)]
        box = got.get(b["name"], {}).get("bbox", {"min": [0] * 3, "max": [0] * 3})
        if any(abs(g - w) > 1e-3 for g, w in zip(box["min"] + box["max"], want)):
            bad.append(f"{b['name']}: {box}, expected {want}")
    if bad:
        sys.exit(f"  FAIL  {name}\n        " + "\n        ".join(bad))


def snapshot(sc, png, *args):
    cli("snapshot", "--in", sc, "--out", png, "--view", "iso", *args, "--width", 1200, "--height", 800, "--no-grid", "--no-axes")


def build(name, connectors):
    folder, spec = HW / name, data(f"hardware/{name}/spec")
    (folder / "assets").mkdir(exist_ok=True)
    solid, free = bodies(spec), keepouts(spec, connectors)
    guard(folder, "model", "keepout")
    got = run(commands(solid) + [("inspect.interference", {})], folder, "--save", folder / "model.sc", "--out", folder / "model.step")
    record(folder, "model")                      # before judging it: the file is saved even if a check then fails
    check(f"{name} model", solid, got)
    if free:
        got = run(commands(free, "keepout"), folder, "--save", folder / "keepout.sc", "--out", folder / "keepout.step")
        record(folder, "keepout")
        check(f"{name} keepout", free, got)
    snapshot(folder / "model.sc", folder / "assets" / "preview.png")
    if free:
        both = folder / "assets" / "both.sc"
        run(commands(solid) + commands(free, "keepout"), folder, "--save", both)
        snapshot(both, folder / "assets" / "keepout.png")
        both.unlink()
    (folder / "card.md").write_text(card(name, spec, solid, free, connectors))
    return f"  ok    {name}: {len(solid)} bodies, {len(free)} keep-out spaces"


def r(v):
    return f"{v:.2f}".rstrip("0").rstrip(".") if v else "0"


def span(s, a):
    lo, hi = bounds(s)
    i = "xyz".index(a)
    return f"{r(lo[i])} to {r(hi[i])}"


def card(name, spec, solid, free, connectors):
    """card.md, all of it from the spec."""
    cell = lambda b: [span(whole(b), a) for a in "xyz"]
    c = ["<!-- Generated by tools/hardware.py from spec.yaml. Don't edit. -->", f"# {spec['name']}", "", spec["summary"], ""]
    c += ["![preview](assets/preview.png)", ""]
    if free:
        c += ["With the space to keep free:", "", "![keep-out](assets/keepout.png)", ""]
    c += ["## Where it sits", spec["frame"], ""]
    if spec.get("tips"):
        c += ["## Designing around it", *(f"- {t}" for t in spec["tips"]), ""]
    if spec.get("unsure"):
        c += ["## Not certain: measure first", *(f"- {t}" for t in spec["unsure"]), ""]
    if spec.get("holes"):
        c += ["## Holes", "| Diameter | Screw | Centres (x, y) | Source |", "|---|---|---|---|"]
        c += [f"| {r(h['d'])} | {h.get('screw', '')} | {', '.join(f'({r(x)}, {r(y)})' for x, y in h['at'])} | {h['source']} |" for h in spec["holes"]] + [""]
    if spec.get("ports"):
        c += ["## Sockets", "| Socket | Type | Middle of its mouth (x, y, z) | Faces |", "|---|---|---|---|"]
        c += [f"| {p['name']} | {p['connector']} | {', '.join(map(r, p['at']))} | {p['out']} |" for p in spec["ports"]] + [""]
    c += ["## Bodies in `model.sc`", "| Body | x | y | z | Source |", "|---|---|---|---|---|"]
    c += [f"| {b['name']} | {' | '.join(cell(b))} | {b['source']} |" for b in solid] + [""]
    if free:
        c += ["## Bodies in `keepout.sc`", "| Body | x | y | z | Why |", "|---|---|---|---|---|"]
        c += [f"| {b['name']} | {' | '.join(cell(b))} | {b['why']} |" for b in free] + [""]
    c += ["## Sources", *(f"- **{k}**: {v}" for k, v in spec["sources"].items())]
    return "\n".join(c) + "\n"


def whole(b):
    lo, hi = zip(*map(bounds, adds(b)))
    return dict(zip("xyz", [[min(l), max(h)] for l, h in zip(zip(*lo), zip(*hi))]))


# ---------------------------------------------------------------- fasteners
def fasteners(hw, fits):
    """{file: (parameters, commands, rows)}: one file per kind, one preset per size in hardware/fasteners.yaml."""
    cyl = lambda d, h, z, op, body, **k: ("solid.cylinder", {"diameter": d, "height": h, "base": [0, 0, z], "operation": op, **({"body_name": body} if op == "new" else {"targets": [body]}), **k})
    dia = lambda t: 6.35 if t == "1/4-20" else float(t[1:])
    size = lambda s: s["thread"] + ("" if s.get("head", "socket") == "socket" else f" {s['head']}")
    out = {}
    flat = {f"{size(s)}x{n}": {"d": dia(s["thread"]), "length": float(n), "head_d": s["head_d"], "head_h": s["head_h"]}
            for s in hw["screws"]["sizes"] if not s.get("cone_angle") for n in s.get("lengths", [])}
    out["screw"] = ("metal", [cyl("d", "length", "-length", "new", "Screw"), cyl("head_d", "head_h", 0, "join", "Screw")], flat, lambda p: (p["head_d"], -p["length"], p["head_h"]))
    sunk = {f"{size(s)}x{n}": {"d": dia(s["thread"]), "length": float(n), "head_d": s["head_d"], "cone_h": (s["head_d"] - dia(s["thread"])) / 2 / math.tan(math.radians(s["cone_angle"] / 2))}
            for s in hw["screws"]["sizes"] if s.get("cone_angle") for n in s.get("lengths", [])}
    if sunk:
        out["screw-countersunk"] = ("metal", [cyl("d", "length", "-length", "new", "Screw"),
            ("solid.cone", {"diameter": "d", "top_diameter": "head_d", "height": "cone_h", "base": [0, 0, "-cone_h"], "operation": "join", "targets": ["Screw"]})], sunk, lambda p: (p["head_d"], -p["length"], 0))
    out["insert"] = ("brass", [cyl("od", "length", "-length", "new", "Insert"), cyl("d", "length + 2 mm", "-length - 1 mm", "cut", "Insert")],
                     {f"{s['thread']}x{n}": {"d": dia(s["thread"]), "od": s["od"], "length": float(n)} for s in hw["heatset_inserts"]["sizes"] for n in s["lengths"]}, lambda p: (p["od"], -p["length"], 0))
    out["nut"] = ("metal", [("sketch.create", {"plane": "XY", "name": "Hexagon"}), ("sketch.polygon.circumscribed", {"center": [0, 0], "diameter": "flats", "sides": 6, "angle": 90}),
                            ("sketch.finish", {}), ("solid.extrude", {"sketch": "Hexagon", "distance": "h", "operation": "new", "body_name": "Nut"}), cyl("d", "h + 2 mm", "-1 mm", "cut", "Nut")],
                  {s["thread"]: {"d": dia(s["thread"]), "flats": s["flats"], "h": s["h"]} for s in hw["nuts"]["sizes"]}, lambda p: (None, 0, p["h"]))
    out["washer"] = ("metal", [cyl("od", "h", 0, "new", "Washer"), cyl("hole", "h + 2 mm", "-1 mm", "cut", "Washer")],
                     {s["thread"]: {"hole": dia(s["thread"]) + 0.2, "od": s["od"], "h": s["h"]} for s in hw["washers"]["sizes"]}, lambda p: (p["od"], 0, p["h"]))
    out["magnet"] = ("metal", [cyl("d", "h", 0, "new", "Magnet")], {f"{m['d']:g}x{m['h']:g}": {"d": m["d"], "h": m["h"]} for m in hw["magnets"]}, lambda p: (p["d"], 0, p["h"]))
    out["wood-insert"] = ("brass", [cyl("od", "length", "-length", "new", "Insert"), cyl("flange_d", "flange_h", "-flange_h", "join", "Insert"), cyl("d", "length + 2 mm", "-length - 1 mm", "cut", "Insert")],
                          {f"{s['thread']}x{s['length']}": {"d": dia(s["thread"]), "od": fits["wood_insert_ribs"][s["thread"]]["hole_d"], "length": float(s["length"]), "flange_d": s["flange_d"], "flange_h": s["flange_h"]}
                           for s in hw["wood_inserts"]}, lambda p: (p["flange_d"], -p["length"], 0))
    return out


ORIGIN = {"screw": "Under the head, thread down to -Z", "screw-countersunk": "Top of the head, thread down to -Z", "insert": "Top of the insert, flush with the surface; it goes down to -Z",
          "nut": "Under the nut, which stands on Z 0", "washer": "Under the washer", "magnet": "Under the magnet", "wood-insert": "Top of the flange; it goes down to -Z"}


def build_fasteners(hw, fits):
    folder = HW / "fasteners"
    (folder / "assets").mkdir(parents=True, exist_ok=True)
    kinds, shown, at, body_count = fasteners(hw, fits), [], 0, {}
    guard(folder, *kinds)
    for file, (color, build_it, rows, _) in kinds.items():
        first = next(iter(rows.values()))
        body = next(p.get("body_name") for _, p in build_it if p.get("body_name"))
        c = [("parameters.add", {"name": k, "expression": f"{v} mm"}) for k, v in first.items()] + build_it
        c += [("appearance.assign", {"bodies": [body], "color": COLORS[color]})] + [("config.column", {"param": k}) for k in first]
        c += [("config.row", {"name": n, "values": {f"param:{k}": f"{v} mm" for k, v in p.items()}}) for n, p in rows.items()]
        run(c, folder, "--save", folder / f"{file}.sc", "--out", folder / f"{file}.step")
    record(folder, *kinds)
    everything, want = [], {}
    for y, (file, (_, build_it, rows, extent)) in enumerate(kinds.items()):
        body, x = next(p.get("body_name") for _, p in build_it if p.get("body_name")), 0
        for n, p in rows.items():
            everything.append(("component.insert_design", {"path": f"{file}.sc", "configuration": n, "name": f"{file} {n}".replace("/", "-"), "translate": [x, -y * 16, 0]}))
            body_count[body] = body_count.get(body, 0) + 1
            want[body + (f" ({body_count[body]})" if body_count[body] > 1 else "")] = (n, extent(p), x)
            x += 12
    got = run(everything, folder, "--save", folder / "assets" / "all.sc")
    for b, (n, (wide, lo, hi), x) in want.items():
        box = got[b]["bbox"]
        seen = (box["max"][0] - box["min"][0], box["min"][2], box["max"][2], (box["max"][0] + box["min"][0]) / 2)
        if not got[b]["closed"] or any(w is not None and abs(s - w) > 1e-3 for s, w in zip(seen, (wide, lo, hi, x))):
            sys.exit(f"  FAIL  fasteners, {b} ({n}): {seen}, expected {(wide, lo, hi, x)}")
    snapshot(folder / "assets" / "all.sc", folder / "assets" / "preview.png")
    (folder / "assets" / "all.sc").unlink()
    c = ["<!-- Generated by tools/hardware.py from hardware/fasteners.yaml. Don't edit. -->", "# Screws, inserts, nuts, washers and magnets", "",
         "One file per kind, one preset per size in `hardware/fasteners.yaml`. A new line there gets its preset at the next `python3 tools/hardware.py`.", "", "![preview](assets/preview.png)", "",
         "| File | Origin | Presets |", "|---|---|---|"]
    c += [f"| `{f}.sc` | {ORIGIN[f]} | {', '.join(f'`{n}`' for n in rows)} |" for f, (_, _, rows, _) in kinds.items()]
    c += ["", "- Threads are plain cylinders of the nominal size, without a hex socket in the head. Sizes are as certain as `hardware/fasteners.yaml` says: mostly standards, not measured.",
          "- **A screw in its insert or nut touches it all along the thread.** `inspect.interference` may call that a contact, not an overlap.",
          "- The outside of the wood insert isn't known: it is drawn as wide as its hole in `wood-insert-hole`.",
          "- Washer holes are the thread plus 0.2 (ISO 7089).", "- The `.step` files hold the first preset only. In another CAD tool, use the numbers in `hardware/fasteners.yaml`."]
    (folder / "card.md").write_text("\n".join(c) + "\n")
    return f"  ok    fasteners: {len(want)} presets in {len(kinds)} files"


# ---------------------------------------------------------------- hand edits
def built():
    return json.loads(LOCK.read_text()) if LOCK.exists() else {}


def guard(folder, *names):
    """Don't overwrite a model somebody changed in SolidCraft."""
    for n in names:
        f = folder / f"{n}.sc"
        if f.exists() and built().get(f"{folder.name}/{f.name}") != digest(f) and "--force" not in sys.argv:
            sys.exit(f"  {folder.name}/{f.name} was edited by hand. Move the change into the spec, or pass --force to overwrite it.")


DONE = {}


def record(folder, *names):
    for n in names:
        f = folder / f"{n}.sc"
        if f.exists():
            DONE[f"{folder.name}/{f.name}"] = digest(f)
        f.with_name(f.name + ".bak").unlink(missing_ok=True)


# ---------------------------------------------------------------- against the maker's model
def fetched(name, m):
    import io, zipfile
    f = CACHE / f"{name}.step"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        print("fetching", m["url"], flush=True)
        p = subprocess.run(["curl", "-sfL", "--max-time", "180", m["url"]], capture_output=True)      # Raspberry Pi's site turns Python's own downloader away
        if p.returncode:
            sys.exit(f"  FAIL  {name}: could not fetch {m['url']}")
        raw = p.stdout
        if m.get("member"):
            z = zipfile.ZipFile(io.BytesIO(raw))
            raw = z.read(next(n for n in z.namelist() if n.endswith(m["member"]) and "MACOSX" not in n))
        f.write_bytes(raw)
    return f


STEP = 0.8                                       # --compare: distance between points on the maker's surfaces


def cloud(name, m):
    """Points all over the maker's surfaces, in the maker's own frame, and which shell each belongs to. Kept, because reading a STEP file is slow."""
    import numpy as np
    kept = CACHE / f"{name}.npz"
    source = fetched(name, m)
    if not kept.exists() or kept.stat().st_mtime < source.stat().st_mtime:
        from OCP.BRep import BRep_Tool
        from OCP.BRepMesh import BRepMesh_IncrementalMesh
        from OCP.STEPControl import STEPControl_Reader
        from OCP.TopAbs import TopAbs_FACE, TopAbs_SHELL
        from OCP.TopExp import TopExp_Explorer
        from OCP.TopLoc import TopLoc_Location
        from OCP.TopoDS import TopoDS
        reader = STEPControl_Reader()
        reader.ReadFile(str(source))
        reader.TransferRoots()
        shape = reader.OneShape()
        BRepMesh_IncrementalMesh(shape, 0.2, False, 0.5, True)
        points, which, bare, n = [], [], 0, 0
        shells = TopExp_Explorer(shape, TopAbs_SHELL)
        while shells.More():                     # shells, not solids: some parts are only surfaces
            faces = TopExp_Explorer(shells.Current(), TopAbs_FACE)
            while faces.More():
                at = TopLoc_Location()
                mesh = BRep_Tool.Triangulation_s(TopoDS.Face(faces.Current()), at)
                faces.Next()
                if mesh is None:
                    bare += 1
                    continue
                move = at.Transformation()
                nodes = [mesh.Node(i).Transformed(move) for i in range(1, mesh.NbNodes() + 1)]
                v = np.array([(q.X(), q.Y(), q.Z()) for q in nodes])
                for i in range(1, mesh.NbTriangles() + 1):
                    a, b, c = (v[k - 1] for k in mesh.Triangle(i).Get())
                    k = max(1, math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / STEP))
                    u, w = np.array([(x, y) for x in range(k + 1) for y in range(k + 1 - x)]).T[:, :, None] / k
                    q = a + u * (b - a) + w * (c - a)
                    points.append(q)
                    which.append(np.full(len(q), n))
            shells.Next()
            n += 1
        if bare:
            print(f"  note  {name}: {bare} faces of the maker's model have no triangles and aren't checked", flush=True)
        np.savez_compressed(kept, points=np.concatenate(points), which=np.concatenate(which))
    z = np.load(kept)
    return z["points"], z["which"]


def inside(s, p, slack):
    """For each row of p, whether that point lies in the shape grown by slack."""
    import numpy as np
    lo, hi = map(np.array, bounds(s))
    ok = ((p >= lo - slack) & (p <= hi + slack)).all(axis=1)
    if "d" in s:
        across = ["xyz".index(c) for c in "xyz" if c != axis(s)]
        ok &= np.hypot(*(p[:, across] - np.array(s["at"])).T) <= s["d"] / 2 + slack
    return ok


def compare(name, connectors):
    """Every point of the maker's solids inside ours, and no body of ours much larger than theirs. Returns lines to print, and whether it is fine."""
    import numpy as np
    spec = data(f"hardware/{name}/spec")
    m = spec.get("maker_model")
    if not m:
        return [f"  --    {name}: no maker's model to compare with"], True
    theirs, which = cloud(name, m)
    p = np.stack([(-1 if a[0] == "-" else 1) * theirs[:, "xyz".index(a[-1])] for a in m.get("axes", ["x", "y", "z"])], axis=1) + np.array(m.get("offset", [0, 0, 0]))
    for s in m.get("skip", []):                  # solids that lie wholly in here don't count
        stay = np.isin(which, np.unique(which[~inside(s, p, 0.05)]))
        p, which = p[stay], which[stay]
    held, reach = np.zeros(len(p), bool), {}
    for b in bodies(spec) + keepouts(spec, connectors):
        mine = np.any([inside(s, p, SLACK) for s in adds(b)], axis=0)
        for gone in cuts(b):                     # what we cut away holds nothing
            mine &= ~inside(gone, p, -SLACK)
        held |= mine
        reach[b["name"]] = p[mine]
    out, loose = [], []
    for i in np.unique(which[~held]):
        q, lost = p[which == i], p[(which == i) & ~held]
        where = ", ".join(f"{a} {r(l)} to {r(h)}" for a, l, h in zip("xyz", q.min(axis=0), q.max(axis=0)))
        out.append(f"        a part at {where}: {len(lost)} of {len(q)} points outside, first {lost[0].round(2).tolist()}")
    for b in bodies(spec):
        near, w = reach[b["name"]], whole(b)
        over = max(max(l - w[a][0], w[a][1] - h) for a, l, h in zip("xyz", near.min(axis=0), near.max(axis=0))) if len(near) else 99
        if over > b.get("larger", 0.4):
            loose.append(f"        {b['name']} is up to {over:.2f} larger than the maker's model")
    return [f"  {'FAIL' if out or loose else 'ok  '}  {name}: {'differs from' if out or loose else 'holds all of'} the maker's model, {len(p)} points"] + out[:25] + loose, not out and not loose


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or [*components(), *["fasteners"] * (not COMPARE)]
    unknown = [n for n in names if n != "fasteners" and n not in components()]
    if unknown:
        sys.exit(f"no hardware/<name>/spec.yaml for: {', '.join(unknown)}")
    connectors = data("hardware/connectors")
    if COMPARE:
        fine = True
        for n in names:
            lines, ok = compare(n, connectors)
            print("\n".join(lines), flush=True)
            fine &= ok
        sys.exit(not fine)
    f = data("printing/fits")
    fits, hw = f["materials"][f["default_material"]], data("hardware/fasteners")
    failed = False
    with ThreadPoolExecutor(JOBS) as pool:
        jobs = [pool.submit(lambda n=n: build_fasteners(hw, fits) if n == "fasteners" else build(n, connectors)) for n in names]
        for j in jobs:
            try:
                print(j.result(), flush=True)
            except SystemExit as e:
                print(e, flush=True)
                failed = True
    LOCK.write_text(json.dumps(dict(sorted({**built(), **DONE}.items())), indent=2) + "\n")
    catalog()
    sys.exit(failed)
