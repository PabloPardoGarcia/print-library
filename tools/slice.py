#!/usr/bin/env python3
"""Slices a model with Bambu Studio, without opening it, and reports time, weight, supports and warnings. Nothing is sent to the printer.

  python3 tools/slice.py lamp.plan.yaml                  a print plan (guides/PRINTING.md section 5): checks it and saves lamp.gcode.3mf, ready to print
  python3 tools/slice.py part.3mf                        the `standard` recipe from printing/print-settings.yaml, in the default filament
  python3 tools/slice.py part.3mf --recipe strong --filament "PLA Basic" --set seam_position=back
  python3 tools/slice.py part.3mf --keep out.3mf         also saves the sliced project, to open in Bambu Studio
  python3 tools/slice.py --show                          the filament presets, as installed now
  python3 tools/slice.py --settings                      the settings worth changing (printing/settings.yaml), as each recipe has them now
  python3 tools/slice.py --profiles                      writes each recipe as a profile to import in Bambu Studio, in printing/bambu-studio/
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
if "SLICE_ENV" not in os.environ:         # start again with PyYAML
    uv = shutil.which("uv") or sys.exit("tools/slice.py needs uv: https://docs.astral.sh/uv/")
    use = ["--no-project", "--with", "pyyaml", "python"]
    cached = subprocess.run([uv, "run", "--offline", *use, "-c", ""], capture_output=True).returncode == 0
    sys.exit(subprocess.run([uv, "run", *["--offline"] * cached, *use, __file__, *sys.argv[1:]], env={**os.environ, "SLICE_ENV": "1"}).returncode)

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build import data
from project import STEP, layer_heights, layers, name_changes, pauses_text, profile_text, rewrite, shapes

APP = pathlib.Path("/Applications/BambuStudio.app/Contents")
# Bambu Studio updates its presets in the first folder. The second is what it was installed with
PRESETS = [pathlib.Path.home() / "Library/Application Support/BambuStudio/system/BBL", APP / "Resources/profiles/BBL"]
PROFILES = ROOT / "printing/bambu-studio"
UNSAID = {"brim_type": "auto_brim"}             # what Bambu Studio uses where its preset says nothing
OURS = ("curved_layers", "pause_at")          # in printing/settings.yaml, but not settings of Bambu Studio: they go into the project itself
SHOW = ["nozzle_temperature_initial_layer", "nozzle_temperature", "textured_plate_temp", "fan_min_speed", "fan_max_speed", "overhang_fan_speed",
        "close_fan_the_first_x_layers", "slow_down_layer_time", "filament_max_volumetric_speed", "filament_dev_chamber_drying_bed_temperature",
        "filament_dev_chamber_drying_time"]


def preset(kind, name):
    """A preset with everything it inherits. Bambu's files hold only the differences."""
    folder = next((p for p in PRESETS if (p / kind / f"{name}.json").exists()), None)
    if not folder:
        sys.exit(f"No {kind} preset called '{name}'")
    own = json.loads((folder / kind / f"{name}.json").read_text())
    full = preset(kind, own["inherits"]) if own.get("inherits") else {}
    for other in own.get("include", []):
        full |= preset(kind, other)
    return full | own


def like(process, asked):
    """The asked settings, written the way the preset writes them: text, or a list with one text per kind of nozzle."""
    unknown = [k for k in asked if k not in process and k not in UNSAID]
    if unknown:
        sys.exit(f"Not a print setting in Bambu Studio's preset: {', '.join(unknown)}")
    return {k: [str(v)] * len(process[k]) if isinstance(process.get(k), list) else str(v) for k, v in asked.items()}


def profile(name, recipe):
    """(file, content) of a recipe as a Bambu Studio user preset. It names Bambu's preset and holds only our changes, so none of Bambu's values are copied."""
    base = recipe["process"]
    title = f"Library {name} {base.split()[0]} @{base.split('@')[1]}"
    return PROFILES / f"{title}.json", {"from": "User", "inherits": base, "name": title, "print_settings_id": title} | like(preset("process", base), recipe.get("set") or {})


def current(file, content):
    """Whether the file holds this profile. The version only says which presets it was made with."""
    return file.exists() and {k: v for k, v in json.loads(file.read_text()).items() if k != "version"} == content


def write_profiles(recipes):
    made = dict(profile(n, r) for n, r in recipes.items())
    version = next(json.loads(p.read_text())["version"] for p in (PRESETS[0].with_suffix(".json"), PRESETS[1].with_suffix(".json")) if p.exists())
    PROFILES.mkdir(exist_ok=True)
    for old in PROFILES.glob("Library *.json"):
        if old not in made:
            old.unlink()
            print(f"  removed    {old.name}")
    for file, content in made.items():
        same = current(file, content)
        if not same:
            file.write_text(json.dumps(content | {"version": version}, indent=4) + "\n")
        print(f"  {'unchanged' if same else 'written':10} {file.name}")


def text(value):
    return str(value[0] if isinstance(value, list) and len(set(map(str, value))) == 1 else value)


def cut(models, settings, printer, filament, plate, arrange=False):
    """Slices and returns (settings used, g-code, facts, the sliced project). Models are never turned: which way a part lies is part of its design."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for kind, d in (("machine", preset("machine", printer)), ("process", settings), ("filament", filament)):
            (tmp / f"{kind}.json").write_text(json.dumps({k: v for k, v in d.items() if k not in ("inherits", "include")} | {"from": "system"}))
        if isinstance(models, bytes):            # a project sliced before
            (tmp / "project.3mf").write_bytes(models)
            models = [tmp / "project.3mf"]
        files = [str(pathlib.Path(m).resolve()) for m in models]
        run = subprocess.run([str(APP / "MacOS/BambuStudio"), "--slice", "0", "--curr-bed-type", plate, "--load-settings", f"{tmp}/machine.json;{tmp}/process.json",
                              "--load-filaments", f"{tmp}/filament.json", "--allow-rotations=0", *(["--arrange", "1"] if arrange else []), "--outputdir", str(tmp), "--export-3mf", "out.3mf", *files],
                             capture_output=True, text=True, timeout=600)
        out = tmp / "out.3mf"
        if run.returncode or not out.exists():
            said = [l for l in (run.stdout + run.stderr).splitlines() if l.strip() and not re.match(r"\[|run found error|Param values in", l)]
            sys.exit(f"Bambu Studio did not slice it (exit {run.returncode}): " + " ".join(said[-6:]))
        with zipfile.ZipFile(out) as z:
            used = json.loads(z.read("Metadata/project_settings.config"))
            info = z.read("Metadata/slice_info.config").decode()
            gcode = "\n".join(z.read(n).decode() for n in z.namelist() if n.endswith(".gcode"))
        return used, gcode, info, out.read_bytes()


def facts(info):
    f = dict(re.findall(r'key="([^"]+)" value="([^"]*)"', info))
    return int(f.get("prediction", 0)), float(f.get("weight", 0))


def clock(seconds):
    return f"{seconds // 3600} h {seconds % 3600 // 60:02} min"


def read_plan(file, known, filaments):
    """A print plan, checked. Its file names are seen from its own folder."""
    import yaml
    plan = yaml.safe_load(file.read_text())
    odd = set(plan) - {"model", "filament", "recipe", "why", "settings", "copies"}
    if odd or not plan.get("model"):
        sys.exit(f"{file.name}: " + (f"unknown: {', '.join(sorted(odd))}" if odd else "model is missing"))
    for key, names in (("filament", filaments), ("recipe", known["recipes"])):
        if key in plan and plan[key] not in names:
            sys.exit(f"{file.name}: no {key} '{plan[key]}'. There is: {', '.join(names)}")
    for name, s in (plan.get("settings") or {}).items():
        if not isinstance(s, dict) or "value" not in s or not s.get("why"):
            sys.exit(f"{file.name}: write {name} with its value and the reason, such as  {name}: {{value: ..., why: ...}}")
    return plan


def numbers(allowed):
    return len(allowed) == 2 and all(re.fullmatch(r"[\d.]+%?", str(a)) for a in allowed)


def fits(value, allowed):
    """Whether the value is one of the allowed words, or between the two allowed numbers."""
    number = lambda v: float(str(v).rstrip("%"))
    if numbers(allowed):
        try:
            return number(allowed[0]) <= number(value) <= number(allowed[1])
        except ValueError:
            return False
    return str(value) in map(str, allowed)


def combine(recipe, chosen, listed, leave):
    """The settings of a recipe with the chosen ones on top, and which of them came along with another."""
    asked, by = dict(recipe.get("set") or {}), {}
    for name, s in chosen.items():
        if name in leave:
            sys.exit(f"{name}: leave it alone. {leave[name]}")
        if name not in listed:
            continue
        rule, extra = listed[name], set(s) - {"value", "why"}
        if odd := extra - set(rule.get("takes") or {}):
            sys.exit(f"{name} doesn't take: {', '.join(sorted(odd))}")
        if rule.get("allowed") and not fits(s["value"], rule["allowed"]):
            sys.exit(f"{name}: {s['value']} is not allowed. printing/settings.yaml has {' to '.join(map(str, rule['allowed'])) if numbers(rule['allowed']) else ', '.join(map(str, rule['allowed']))}")
        for k in rule.get("drops") or []:
            asked.pop(k, None)
        for k, v in ((rule.get("also") or {}) | ((rule.get("also_at") or {}).get(str(s["value"])) or {})).items():
            if k in chosen and str(chosen[k]["value"]) != str(v):
                sys.exit(f"{name} {s['value']} needs {k} {v}, not {chosen[k]['value']}")
            asked[k], by[k] = v, name
    return asked | {n: s["value"] for n, s in chosen.items() if n not in OURS}, by


def make_layers(project, fine, keep, used):
    """Thinner layers where the shape needs them: (changed project, what was wanted per object)."""
    base, first, fine = float(text(used["layer_height"])), float(text(used["initial_layer_print_height"])), float(fine)
    if fine < float(text(used["min_layer_height"])) or fine >= base:
        sys.exit(f"Fine layers of {fine} don't fit this printer or recipe")
    if any(len(k) != 2 or k[0] >= k[1] for k in keep):
        sys.exit("keep takes pairs of heights, lowest first, such as [[0, 6]]")
    done, lines = [], []
    for s in shapes(project):
        want = layer_heights(s, base, first, fine, keep)
        thin = [i * STEP for i, h in enumerate(want) if h < base - 0.005]
        if thin:
            lines.append(profile_text(s["number"], want, s["top"], first))
            done.append(s | {"want": want, "thin": (thin[0], thin[-1])})
    if not done:
        sys.exit("curved_layers: no slope faces up at these heights, so thinner layers would only take time. Leave it out")
    return rewrite(project, {"Metadata/layer_heights_profile.txt": "\n".join(lines) + "\n"}, sliced=False), done


def check_layers(done, own, base, keep):
    """What went wrong with the layers, per object, and a line about each."""
    wrong, said = [], []
    for s in done:
        tops = next((own[i] for i in s["ids"] if i in own), [])
        steps = [(a, b, round(b - a, 4)) for a, b in zip(tops, tops[1:])]
        thick = [(a, b, h) for a, b, h in steps if h > max(s["want"][max(0, int(a / STEP)):int(b / STEP) + 2]) + 0.011]
        moved_ = [(a, b, h) for a, b, h in steps if any(k[0] - 1e-6 <= a and b <= k[1] + 1e-6 for k in keep) and abs(h - base) > 0.011]
        if not steps or thick:
            wrong.append(f"layers of {s['name']}: " + (f"{thick[0][2]} mm at {thick[0][0]:g}, wanted thinner" if thick else "not found"))
        if moved_:
            wrong.append(f"layers of {s['name']}: {moved_[0][2]} mm at {moved_[0][0]:g}, which should have stayed at {base:g}")
        if steps:
            said.append(f"{s['name']}: {len(tops)} layers, thinner from {s['thin'][0]:.1f} to {s['thin'][1]:.1f} mm, down to {min(h for *_, h in steps):.2f} mm")
    return wrong, said


def main():
    known, filaments = data("printing/print-settings"), data("printing/filaments")
    listed, leave = (data("printing/settings")[k] for k in ("settings", "leave"))
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model", nargs="?"); a.add_argument("--recipe", choices=known["recipes"])
    a.add_argument("--filament", choices=filaments["filaments"])
    a.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", help="see printing/settings.yaml, may be repeated"); a.add_argument("--keep"); a.add_argument("--process", help="another Bambu preset than the recipe's")
    a.add_argument("--copies", type=int, help="of a model that is one object"); a.add_argument("--show", action="store_true")
    a.add_argument("--profiles", action="store_true"); a.add_argument("--settings", action="store_true")
    a = a.parse_args()
    printer = known["printer"]
    if a.show:
        rows = {n: preset("filament", printer["filament_preset"].replace("NAME", n)) for n in filaments["filaments"]}
        print(f"{'':46}" + "".join(f"{n:16}" for n in rows))
        for k in SHOW:
            print(f"{k:46}" + "".join(f"{text(f.get(k)):16}" for f in rows.values()))
        return
    if a.settings:
        rows = {n: preset("process", r["process"]) | (r.get("set") or {}) for n, r in known["recipes"].items()}
        print(f"{'':30}" + "".join(f"{n:13}" for n in rows))
        for k in listed:
            print(f"{k:30}" + ("only in a print plan" if k in OURS else "".join(f"{text(v.get(k, UNSAID.get(k))):13}" for v in rows.values())))
        return
    if a.profiles:
        return write_profiles(known["recipes"])
    if not a.model:
        sys.exit("Give a plan or a model, --show or --profiles")
    file, chosen = pathlib.Path(a.model), {n: {"value": v} for n, v in (s.split("=", 1) for s in a.set)}
    if file.suffix in (".yaml", ".yml"):
        if a.set or a.recipe or a.filament or a.process or a.copies:
            sys.exit("A plan holds the recipe, filament and settings. Change them there")
        plan = read_plan(file, known, filaments["filaments"])
        a.recipe, a.filament, a.copies = plan.get("recipe"), plan.get("filament"), plan.get("copies")
        chosen, model = plan.get("settings") or {}, file.parent / plan["model"]
        a.keep = a.keep or str(file.parent / (re.sub(r"\.plan$", "", file.stem) + ".gcode.3mf"))
    else:
        model = file
        if "pause_at" in chosen:
            chosen["pause_at"]["value"] = chosen["pause_at"]["value"].strip("[]").split(",")
    if not model.exists():
        sys.exit(f"No such model: {model}")
    a.recipe, a.filament, a.copies = a.recipe or "standard", a.filament or filaments["default"], int(a.copies or 1)
    recipe = known["recipes"][a.recipe]
    plain, (asked, along) = dict(recipe.get("set") or {}), combine(recipe, chosen, listed, leave)
    name = a.process or recipe["process"]
    bambu, filament = preset("process", name), preset("filament", printer["filament_preset"].replace("NAME", a.filament))
    process = bambu | like(bambu, asked)
    models = [model] * a.copies
    go = lambda what, settings, arrange=False: cut(what, settings, printer["machine"], filament, printer["plate"], arrange)
    with ThreadPoolExecutor(2) as pool:                      # with other settings also the plain recipe, to tell what they cost
        bare = pool.submit(go, models, bambu | like(bambu, plain), a.copies > 1) if chosen else None
        used, gcode, info, project = go(models, process, a.copies > 1)
        bare = facts(bare.result()[2]) if bare else None

    wrong, said, base = [], [], float(text(used["layer_height"]))
    if s := chosen.get("curved_layers"):
        keep = [[float(x) for x in k] for k in s.get("keep") or []]
        project, done = make_layers(project, s["value"], keep, used)
        used, gcode, info, project = go(project, process)
        bad, lines = check_layers(done, layers(gcode)[0], base, keep)
        wrong, said = wrong + bad, said + lines
    if stops := [float(h) for h in (chosen.get("pause_at") or {"value": []})["value"]]:
        tops = sorted({z for own in layers(gcode)[0].values() for z in own})
        for h in stops:
            if not any(abs(h - z) < 0.011 for z in tops[:-1]):
                sys.exit(f"pause_at: no layer ends at {h:g} mm. The nearest end at " + " and ".join(f"{z:g}" for z in sorted(sorted(tops[:-1], key=lambda z: abs(z - h))[:2])))
        after = [min(z for z in tops if z > h + 0.011) for h in stops]
        used, gcode, info, project = go(rewrite(project, {"Metadata/custom_gcode_per_layer.xml": pauses_text(sorted(after))}, sliced=False), process)
        real = layers(gcode)[2]
        if len(real) != len(stops) or any(abs(x - y) > 0.011 for x, y in zip(sorted(stops), real)):
            wrong.append(f"pauses: asked for {sorted(stops)}, sliced with {real}")
        said += [f"pause when {h:g} mm is done, before layer {tops.index(z) + 1}" for h, z in sorted(zip(stops, after))]

    wrong += [f"{k}: asked for {v}, sliced with {text(used.get(k))}" for k, v in asked.items() if text(used.get(k)) != str(v)]
    if used.get("curr_bed_type") != printer["plate"]:
        wrong.append(f"plate: {used.get('curr_bed_type')}")
    solids, ironed = shapes(project), layers(gcode)[3]
    if ironed:
        said.append("ironed: " + ", ".join(s["name"] for s in solids if ironed & set(s["ids"])))
    if text(used.get("enable_support")) == "0":
        said += [f"OVERHANG in {s['name']}: {area / 100:.1f} cm2, {side:.0f} mm across, {f'from {low:.1f} to {high:.1f}' if high - low > 0.05 else f'at {low:.1f}'} mm up, is flatter than 45 degrees and has no "
                 "support. See enable_support in printing/settings.yaml" for s in solids for low, high, area, side in s["roofs"]]
    kinds = set(re.findall(r"^; FEATURE: (.+)$", gcode, re.M))
    for n in chosen:
        rule, value = listed.get(n) or {}, str(chosen[n]["value"])
        if (line := rule.get("line")) and value != str(rule.get("either")) and (line in kinds) == (value == str(rule["without"])):
            wrong.append(f"{n} {value}: there is {'' if line in kinds else 'no '}{line} in the print")
    seconds, weight = facts(info)
    print(f"{model.name}: {a.recipe} ({name}), {a.filament}, {printer['plate']}")
    print(f"  time {clock(seconds)}, {weight:.1f} g" + (f". The plain recipe takes {clock(bare[0])}, {bare[1]:.1f} g" if bare else ""))
    for n, s in chosen.items():
        before = "" if n in OURS else f" instead of {plain.get(n, text(bambu.get(n, UNSAID.get(n))))}"
        came = "".join(f". Along with it {k} {asked[k]}" for k, by in along.items() if by == n)
        print(f"  {n} {s['value']}{before}" + (f": {s['why']}" if s.get("why") else "") + came + ("" if n in listed else ". Not in printing/settings.yaml"))
    for l in said:
        print("  " + l)
    if bare and seconds > 1.5 * bare[0]:
        print("  This adds more than half the time. With curved_layers, name the heights that don't need it in keep: ribs and holes count as slopes too")
    print("  " + ", ".join(f"{k} {text(used.get(k))}" for k in ("layer_height", "wall_loops", "sparse_infill_density", "sparse_infill_pattern", "top_shell_layers",
                                                                "bottom_shell_layers", "enable_support", "brim_type", "nozzle_temperature", "textured_plate_temp")))
    used_by, kind = {}, ""                       # filament length per kind of line. The g-code uses relative distances (M83)
    for line in gcode.splitlines():
        if line.startswith("; FEATURE: "):
            kind = line[11:]
        elif line.startswith(("G1 ", "G2 ", "G3 ")) and (e := re.search(r"[XY].* E(\d*\.?\d+)", line)):
            used_by[kind] = used_by.get(kind, 0) + float(e[1])
    used_by.pop("Custom", None)
    total = sum(used_by.values())
    print("  filament by kind of line: " + ", ".join(f"{k} {v / total:.0%}" for k, v in sorted(used_by.items(), key=lambda x: -x[1])))
    for w in re.findall(r"<warning ([^>]*)/>", info):
        print("  Bambu Studio warns: " + w)
    if not current(*profile(a.recipe, recipe)):
        print("  The profile in printing/bambu-studio/ differs from this recipe. Run: python3 tools/slice.py --profiles")
    new = [f"{n} {chosen[n]['value']}" for n in chosen if str(chosen[n]["value"]) not in map(str, (listed.get(n) or {}).get("proven") or [])] + [f"recipe {a.recipe}"] * (recipe["status"] != "proven")
    if new:
        print("  Not printed yet: " + ", ".join(new))
    for w in wrong:
        print("  NOT AS ASKED: " + w)
    if a.keep and not wrong:
        pathlib.Path(a.keep).write_bytes(name_changes(project, [k for k in like(bambu, asked) if text(used.get(k)) != text(bambu.get(k))]))
        print(f"  saved {a.keep}")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
