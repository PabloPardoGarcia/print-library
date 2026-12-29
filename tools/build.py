#!/usr/bin/env python3
"""Build the library: part.sc, part.step, test.3mf and pictures for each part, then CATALOG.md, hardware/README.md and, from owned.yaml, INVENTORY.md.

    python3 tools/build.py [part ...] [--force]

Sizes come from hardware/fasteners.yaml and printing/fits.yaml. Every part is checked against volumes calculated in its
part.py, then for overhangs, thin walls, gaps and its parameter ranges: see guides/DESIGN.md for what a part
declares. A part.sc edited by hand is never overwritten unless you pass --force. Only one build runs at
a time; a second one waits.
"""
import fcntl, hashlib, importlib.util, json, math, os, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from xml.etree import ElementTree

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
CLI = os.environ.get("SOLIDCRAFT_CLI") or shutil.which("solidcraft-cli") or "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"
LOCK = ROOT / "tools" / "built.json"
BED = 256
COLORS = ["#8fa3b8", "#e0a458", "#7fb08a", "#c27a7a", "#a58bc0"]      # bodies in the assembled picture
JOBS = 4                                         # SolidCraft runs at the same time

if __name__ == "__main__" and "BUILD_ENV" not in os.environ:         # start again with PyYAML
    uv = shutil.which("uv") or sys.exit("tools/build.py needs uv: https://docs.astral.sh/uv/")
    use = ["--no-project", "--with", "pyyaml", "python"]
    cached = subprocess.run([uv, "run", "--offline", *use, "-c", ""], capture_output=True).returncode == 0      # then it also works without a network
    sys.exit(subprocess.run([uv, "run", *["--offline"] * cached, *use, __file__, *sys.argv[1:]], env={**os.environ, "BUILD_ENV": "1"}).returncode)


def data(name):
    """A YAML file of the library by its path, such as "printing/fits" or "hardware/fasteners". All names become text, so a length may be written as 12 or "12"."""
    import yaml
    text = lambda v: {str(k): text(x) for k, x in v.items()} if isinstance(v, dict) else [text(x) for x in v] if isinstance(v, list) else v
    return text(yaml.safe_load((ROOT / f"{name}.yaml").read_text()))


def cli(*args, stdin=None, cwd=None):
    p = subprocess.run([CLI, *map(str, args)], input=stdin, capture_output=True, text=True, cwd=cwd)
    if p.returncode:
        sys.exit(f"solidcraft-cli {args[0]} failed:\n{p.stderr[-2500:] or p.stdout[-2500:]}")
    return p.stdout


def script(commands):
    return json.dumps({"commands": [{"command": c, "params": p} for c, p in commands]})


def run(commands, cwd, *args, judge=None):
    """Run commands in a new design. Returns {body: measurements}. An inspect.interference step must find nothing."""
    with tempfile.TemporaryDirectory() as t:
        out = Path(t) / "r.json"
        cli("run", "-", "--param-check", "strict", "--results", "--json-out", out, *args,
            stdin=script(commands + [("inspect.measure", {})]), cwd=cwd)
        results = json.loads(out.read_text())
    for r in results:
        if isinstance(r, dict) and "interferences" in r:
            if r["count"] or r["unchecked"] or r["truncated"] or r["budget_exceeded"]:
                sys.exit(f"  FAIL  bodies overlap: {json.dumps(r['interferences'])[:600]} unchecked: {r['unchecked']}")
    if judge:
        judge(results)
    return {b["name"]: b for b in results[-1]["bodies"]}


def print_checks(part):
    """Commands that look at the test print as it lies on the bed, and the judge of their answers."""
    allowed, why = getattr(part, "OVERHANG", (0.0, "none expected"))
    wall, gap = getattr(part, "MIN_WALL", None), getattr(part, "MIN_GAP", None)
    commands = [("inspect.overhang.report", {"angle": 45, "angle_tolerance_deg": 0.5})]
    if wall:
        commands.append(("inspect.thickness", {"min": f"{wall} mm"}))
    if gap:
        commands.append(("inspect.clearance", {"clearance": gap - 0.005}))

    def judge(results):
        results = [r for r in results if isinstance(r, dict)]
        over = next(r for r in results if "plate_level_mm" in r)
        worst = max((f["area_mm2"] for f in over["faces"]), default=0.0)
        if not over["complete"] or over["unchecked"]:    # helical faces, for example: build() then looks at the exported triangles
            part.unmeasured = len(over["unchecked"]) or 1
        if worst > allowed + 1e-6:
            sys.exit(f"  FAIL  overhang of {worst:.1f} mm2 on one face, allowed {allowed} ({why}). Worst: {json.dumps(max(over['faces'], key=lambda f: f['area_mm2'], default=None))}")
        print(f"  ok    overhangs past 45 degrees{', on the faces SolidCraft can measure' if over['unchecked'] else ''}: {'none' if not worst else f'largest face {worst:.1f} mm2, allowed {allowed:g}: {why}'}")
        if wall:
            thin = next(r for r in results if r.get("method") == "ray")["thinnest"]
            if thin["thickness"] < wall - 1e-3:
                sys.exit(f"  FAIL  wall of {thin['thickness']:.2f} mm at {thin['point']}, minimum {wall}")
            print(f"  ok    thinnest wall {thin['thickness']:.2f} mm, minimum {wall:g}")
        if gap:
            near = next(r for r in results if "near" in r)
            if near["near"] or near["overlaps"] or near["unchecked"] or not near["pairs_checked"] + near["pairs_pruned"]:   # pruned = clearly further apart
                sys.exit(f"  FAIL  gap under {gap} mm: {json.dumps(near)[:500]}")
            print(f"  ok    gaps between bodies at least {gap:g} mm")
    return commands, judge


def mesh_overhang(path, tolerance=1.0):
    """Area in the triangles of a 3MF that hang over more than 45 degrees (+ tolerance, for the flat triangles) and don't lie on the bed. All of it together: stricter than per face."""
    ns, total, steepest = "{http://schemas.microsoft.com/3dmanufacturing/core/2015/02}", 0.0, 0.0
    root = ElementTree.fromstring(zipfile.ZipFile(path).read("3D/3dmodel.model"))
    limit = math.sin(math.radians(45 + tolerance))
    for item in root.iter(ns + "item"):
        t = [float(x) for x in item.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0").split()]
        mesh = next(o for o in root.iter(ns + "object") if o.get("id") == item.get("objectid")).find(ns + "mesh")
        if mesh is None or t[:9] != [1, 0, 0, 0, 1, 0, 0, 0, 1]:
            sys.exit(f"  FAIL  can't read the overhangs from {path.name}: object {item.get('objectid')} is turned or made of others")
        v = [tuple(float(p.get(a)) + t[9 + i] for i, a in enumerate("xyz")) for p in mesh.iter(ns + "vertex")]
        for f in mesh.iter(ns + "triangle"):
            a, b, c = (v[int(f.get(k))] for k in ("v1", "v2", "v3"))
            p, q = [y - x for x, y in zip(a, b)], [y - x for x, y in zip(a, c)]
            n = p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]
            size = math.hypot(*n)
            if size < 1e-9 or max(a[2], b[2], c[2]) < 1e-3:
                continue
            steepest = max(steepest, -n[2] / size)
            total += size / 2 * (-n[2] / size > limit)
    return total, math.degrees(math.asin(min(1.0, steepest)))


def unit(name, ends):
    return ends[2] if len(ends) > 2 else "deg" if name.endswith("angle") else "mm"


def sweep(folder, part):
    """Take each parameter in RANGES to both ends on its own, on the saved part.sc."""
    steps = [("inspect.parameter_sweep", {"parameter": k, "values": [f"{v} {unit(k, ends)}".strip() for v in ends[:2]]}) for k, ends in part.RANGES.items()]
    bad = []

    def judge(results):
        for (_, p), r in zip(steps, results):
            values = next(v for v in r.values() if isinstance(v, list) and v and isinstance(v[0], dict) and "ok" in v[0])
            bad.extend(f"{p['parameter']} = {end}: {json.dumps(v)[:300]}" for end, v in zip(p["values"], values) if not v["ok"] or any(w["name"] not in getattr(part, "WARNINGS", {}) for w in v["warned"]))
            if len(values) != len(p["values"]):
                bad.append(f"{p['parameter']}: only {len(values)} values tried")
    run(steps, folder, "--in", folder / "part.sc", judge=judge)
    if bad:
        sys.exit("  FAIL  parameter ranges\n        " + "\n        ".join(bad))
    print(f"  ok    each of {len(steps)} parameters rebuilds at both ends of its range")


def healthy(part):
    """Judge of a saved part's timeline: no failing feature, no unexplained warning, every sketch fully constrained."""
    known = getattr(part, "WARNINGS", {})

    def judge(results):
        design = next(r for r in results if isinstance(r, dict) and "timeline" in r)
        bad = [f"{f['name']}: {f['error']}" for f in design["timeline"] if f.get("error")]
        bad += [f"{f['name']}: {f['warning']}" for f in design["timeline"] if f.get("warning") and f["name"] not in known]
        bad += [f"sketch {s['name']} is not fully constrained ({s['dof']} free)" for s in design["sketches"] if s["dof"]]
        if bad:
            sys.exit("  FAIL  timeline\n        " + "\n        ".join(bad))
    return judge


def view(part, lo, hi):
    """The preview's camera. VIEW = "below" for a part whose features face the bed."""
    if getattr(part, "VIEW", "iso") == "iso":
        return ["--view", "iso"]
    size = math.dist(lo, hi)
    return ["--camera", json.dumps({"target": [(l + h) / 2 for l, h in zip(lo, hi)], "yaw": -2.2, "pitch": -0.75, "distance": size * 1.9})]


def verify(what, bodies, want):
    """want is {body: volume} or {body: (volume, (x, y, z) outside size)}."""
    sizes = {n: w[1] for n, w in (want or {}).items() if isinstance(w, tuple)}
    want = {n: w[0] if isinstance(w, tuple) else w for n, w in (want or {}).items()}
    bad = [f"{n} is not a closed solid" for n, b in bodies.items() if not b["closed"]]
    for n, size in sizes.items():
        box = bodies[n]["bbox"] if n in bodies else {"min": (0, 0, 0), "max": (0, 0, 0)}
        got = [h - l for l, h in zip(box["min"], box["max"])]
        if any(abs(g - s) > 1e-3 for g, s in zip(got, size)):
            bad.append(f"{n}: outside size {[round(g, 3) for g in got]}, expected {[round(s, 3) for s in size]}")
    for n, v in want.items():
        got = bodies[n]["volume_mm3"] if n in bodies else 0
        if abs(got - v) > 1e-4 * v:
            bad.append(f"{n}: {got:.2f} mm3, expected {v:.2f}")
    if want and set(want) != set(bodies):
        bad.append(f"bodies {sorted(bodies)}, expected {sorted(want)}")
    if bad:
        sys.exit(f"  FAIL  {what}\n        " + "\n        ".join(bad))
    print(f"  ok    {what}")


def wrong_screws(hw):
    """Mistakes in the screw list of hardware/fasteners.yaml."""
    bad, seen = [], set()
    for s in hw["screws"]["sizes"]:
        name = f"{s.get('thread', '?')} {s.get('head', 'socket')}"
        need = ["thread", "head_d"] + ([] if s.get("cone_angle") else ["head_h"])
        bad += [f"{name}: no {k}" for k in need if k not in s]
        if "countersunk" in name and not s.get("cone_angle"):
            bad.append(f"{name}: no cone_angle (90 for metric screws)")
        if s.get("head") == "surface" or name in seen:
            bad.append(f"{name}: " + ("listed twice: put all lengths in one entry" if name in seen else "'surface' is not a head type"))
        seen.add(name)
    return bad


def missing(hw, fits):
    """Sizes in hardware/fasteners.yaml that have no clearance in printing/fits.yaml."""
    need = {"heatset_undersize": "heatset_inserts", "screw_clearance_d": "screws", "screw_head_extra_d": "screws", "nut_flats_extra": "nuts"}
    return list(dict.fromkeys(f"{fit}: {s['thread']}" for fit, kind in need.items() for s in hw[kind]["sizes"] if s["thread"] not in fits[fit]))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def card(folder):
    """The key: value lines at the top of card.md."""
    head = (folder / "card.md").read_text().split("---")[1]
    return dict(l.split(": ", 1) for l in head.strip().splitlines())


def load(folder):
    spec = importlib.util.spec_from_file_location("part", folder / "part.py")
    part = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(part)
    return part


def in_order(names=()):
    """Part folders (all, or those named), each after the parts it is made from (USES in part.py)."""
    done = []

    def add(folder):
        for name in getattr(load(folder), "USES", []):
            add(ROOT / "parts" / name)
        if folder not in done:
            done.append(folder)
    for folder in [ROOT / "parts" / n for n in names] or sorted(f.parent for f in (ROOT / "parts").glob("*/part.py")):
        add(folder)
    return done


def build(folder, hw, fits, lock, force):
    print(folder.name, flush=True)
    (folder / "assets").mkdir(exist_ok=True)
    part = load(folder)
    files = {"part": part.commands(hw, fits)}
    if hasattr(part, "variants"):
        files.update({f"part-{v}": part.commands(hw, fits, v) for v in part.variants(hw) if v != part.DEFAULT})
    for name in files:
        sc = folder / f"{name}.sc"
        if sc.exists() and lock.get(f"{folder.name}/{sc.name}") != digest(sc) and not force:
            sys.exit(f"  {sc.name} was edited by hand. Move the change into part.py, or pass --force to overwrite it.")
    # SolidCraft backs up a file it overwrites. Keep that only when it may hold someone's edit.
    backups = [] if force else [b for b in (folder / f"{n}.sc.bak" for n in files) if not b.exists()]
    pool = ThreadPoolExecutor(JOBS)
    built = {n: pool.submit(run, c + [("document.inspect", {"measure": False})], folder, "--save", folder / f"{n}.sc", "--out", folder / f"{n}.step", judge=healthy(part)) for n, c in files.items()}
    for name, job in built.items():              # record all files first: SolidCraft may have saved them even if a check then failed
        job.exception()
        if (folder / f"{name}.sc").exists():
            lock[f"{folder.name}/{name}.sc"] = digest(folder / f"{name}.sc")
    LOCK.write_text(json.dumps(lock, indent=2) + "\n")
    for name, job in built.items():
        verify(f"{name}.sc builds", job.result(), None)
    for b in backups:
        b.unlink(missing_ok=True)
    checks = [(what, pool.submit(run, commands, folder), want) for what, commands, want in part.checks(hw, fits)]

    commands, want = part.printable(hw, fits)
    with tempfile.TemporaryDirectory() as t:
        plate = Path(t) / "plate.sc"
        looks, judge = print_checks(part)
        job = pool.submit(run, commands, folder, "--save", plate, "--out", folder / "test.3mf")
        looked = pool.submit(run, commands + looks, folder, judge=judge)
        bodies = job.result()
        for what, job, expected in checks:
            verify(what, job.result(), expected)
        verify("test print", bodies, want)
        looked.result()
        if getattr(part, "unmeasured", 0):
            allowed, why = getattr(part, "OVERHANG", (0.0, "none expected"))
            area, steepest = mesh_overhang(folder / "test.3mf")
            if area > allowed + 0.01:
                sys.exit(f"  FAIL  overhang of {area:.2f} mm2 in the exported triangles, steepest {steepest:.1f} degrees, allowed {allowed} ({why})")
            print(f"  ok    overhangs on {part.unmeasured} faces SolidCraft can't measure, from the exported triangles: steepest {steepest:.1f} degrees, {area:.2f} mm2 past the limit")
        if hasattr(part, "RANGES"):
            sweep(folder, part)
        lo = [min(b["bbox"]["min"][i] for b in bodies.values()) for i in range(3)]
        hi = [max(b["bbox"]["max"][i] for b in bodies.values()) for i in range(3)]
        size = [h - l for l, h in zip(lo, hi)]
        if max(size) > BED or abs(lo[2]) > 1e-6:
            sys.exit(f"  FAIL  test print is {size} mm and starts at z = {lo[2]}")
        print("  ok    test print fits the bed: " + " x ".join(f"{s:.1f}" for s in size) + " mm")
        cli("snapshot", "--in", plate, "--out", folder / "assets" / "preview.png", *view(part, lo, hi), "--width", 1200, "--height", 800, "--no-grid", "--no-axes")
        show(part, folder, hw, fits)
        if hasattr(part, "loads"):
            from strength import digest as inputs     # only here: strength.py imports this file too
            old = folder / "assets" / "strength.json"
            if not old.exists() or json.loads(old.read_text())["digest"] != inputs(folder, part, hw, fits):
                print(f"  note  the Strength section is out of date: run python3 tools/strength.py {folder.name}")
        if hasattr(part, "cutaway"):
            y = part.cutaway(hw, fits)
            if not lo[1] < y < hi[1]:
                sys.exit(f"  FAIL  cutaway at y = {y} misses the test print")
            cli("snapshot", "--in", plate, "--out", folder / "assets" / "cutaway.png", "--section", f"y={y},flip", "--view", "front", "--width", 1200, "--height", 500, "--no-grid", "--no-axes")


def show(part, folder, hw, fits):
    """assembled.png: the part in use, each body in its own colour."""
    if not hasattr(part, "assembled"):
        return
    with tempfile.TemporaryDirectory() as t:
        design = Path(t) / "assembled.sc"
        bodies = run(part.assembled(hw, fits), folder, "--save", design)
        kind = lambda n: n.rstrip(" 0123456789()")       # Screw 1 and Screw 2 get one colour
        kinds = sorted({kind(n) for n in bodies})
        paint = [x for n in bodies for x in ("--body", f"{n}:color={COLORS[kinds.index(kind(n)) % len(COLORS)]}")]
        if hasattr(part, "SECTION"):
            paint += ["--section", part.SECTION if isinstance(part.SECTION, str) else part.SECTION(hw, fits)]
        cli("snapshot", "--in", design, "--out", folder / "assets" / "assembled.png", "--view", "iso", *paint, "--width", 1200, "--height", 800, "--no-grid", "--no-axes")


def components():
    """Names of the folders in hardware/ that hold a component."""
    return sorted(f.parent.name for f in (ROOT / "hardware").glob("*/spec.yaml"))


def catalog():
    lines = ["# Catalog", "", "Generated by `tools/build.py`. Don't edit.", "", "| Part | What it is | Kind | Status |", "|---|---|---|---|"]
    for f in sorted((ROOT / "parts").iterdir()):
        if (f / "card.md").exists():
            c = card(f)
            lines.append(f"| [{f.name}](parts/{f.name}/card.md) | {c['summary']} | {c['kind']} | {c['status']} |")
    (ROOT / "CATALOG.md").write_text("\n".join(lines) + "\n")
    hardware_list()
    inventory()


def hardware_list():
    """hardware/README.md: every component that has a model."""
    lines = ["# Hardware models", "", "Generated by `tools/build.py` and `tools/hardware.py`. Don't edit. Every one has a CAD model and the space to leave free around it: see [`guides/HARDWARE.md`](../guides/HARDWARE.md).",
             "", "| Component | What it is |", "|---|---|"]
    lines += [f"| [{s['name']}]({n}/card.md) | {s['summary'].rstrip('.')} |" for n, s in ((n, data(f"hardware/{n}/spec")) for n in components())]
    lines += ["| [Screws, inserts, nuts, washers and magnets](fasteners/card.md) | One model per size in [`fasteners.yaml`](fasteners.yaml) |"]
    (ROOT / "hardware" / "README.md").write_text("\n".join(lines) + "\n")


def inventory():
    """INVENTORY.md: everything the owner has. Only where there is an owned.yaml: both stay out of the repository."""
    if not (ROOT / "owned.yaml").exists():
        return
    hw, filaments, owned = data("hardware/fasteners"), data("printing/filaments"), data("owned")
    counts = owned.get("counts", {})
    lines = ["# Inventory", "", "What the user has to build with. Generated by `tools/build.py` and `tools/hardware.py`. Don't edit: each section names the file to change.",
             "The parts we design are in `CATALOG.md`.", "",
             "## Electronics", "", "From `owned.yaml`. Every one has a CAD model and the space to leave free around it: see `guides/HARDWARE.md`.",
              "Something used in a project may be built into it: ask whether it is free.", ""]
    groups = {"have": "On hand", "planned": "Planned, not here yet", "ask": "Ask the user whether they have it"}
    mine = {n: {"status": "ask", **owned["components"].get(n, {})} for n in components()}
    for status, title in groups.items():
        rows = [f"| [{s['name']}](hardware/{n}/card.md) | {s['summary'].rstrip('.')} | {', '.join(mine[n].get('used_in', []))} |"
                for n, s in ((n, data(f"hardware/{n}/spec")) for n in mine if mine[n]["status"] == status)]
        if rows:
            lines += [f"**{title}**", "", "| Component | What it is | Used in |", "|---|---|---|", *rows, ""]

    lines += ["## Fasteners and magnets", "", "From `hardware/fasteners.yaml`, which also has the head and nut sizes and their sources. Lengths in mm. Models: [fasteners](hardware/fasteners/card.md).",
              "Numbers in brackets are how many came in the set, not how many are left.", "", "| Kind | Size | Lengths |", "|---|---|---|"]
    kinds = {"heatset_inserts": "Heat-set insert", "screws": "Screw", "nuts": "Nut", "washers": "Washer", "magnets": "Magnet", "wood_inserts": "Wood insert"}
    for key, group in hw.items():
        for i in group["sizes"] if isinstance(group, dict) else group:
            kind = kinds.get(key, key) + (f", {i.get('head', 'socket')} head" if key == "screws" else "")
            size = i.get("thread") or f"{i['d']} x {i['h']}"
            many, came = i.get("lengths") or ([i["length"]] if "length" in i else []), counts.get(key, {}).get(i.get("thread"), {})
            came = {str(k): v for k, v in came.items()} if isinstance(came, dict) else came
            lengths = ", ".join(f"{n} ({came[str(n)]})" if str(n) in came else str(n) for n in many) if many else f"({came})" if came else ""
            lines.append(f"| {kind} | {size} | {lengths} |")
    lines += [""] + [g["note"].strip() + "\n" for g in hw.values() if isinstance(g, dict) and "note" in g] + [n + "\n" for n in owned.get("notes", [])]

    lines += ["## Filaments", "", "From `printing/filaments.yaml`, which has their strengths. How to print them: `guides/PRINTING.md`.", "", "| Filament | Material | |", "|---|---|---|"]
    lines += [f"| {n} | {f['material']} | {'default' if n == filaments['default'] else ''} |" for n, f in filaments["filaments"].items()]
    (ROOT / "INVENTORY.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    turn = open(ROOT / "tools" / ".lock", "w")
    fcntl.flock(turn, fcntl.LOCK_EX)
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    hw = data("hardware/fasteners")
    f = data("printing/fits")
    fits = f["materials"][f["default_material"]]
    if wrong_screws(hw):
        sys.exit("hardware/fasteners.yaml, screws: " + "; ".join(wrong_screws(hw)))
    if missing(hw, fits):
        sys.exit("printing/fits.yaml has no value for: " + ", ".join(missing(hw, fits)))
    lock = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    for folder in in_order(names):
        if not names or folder.name in names:
            build(folder, hw, fits, lock, "--force" in sys.argv)
    catalog()
