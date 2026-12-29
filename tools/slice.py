#!/usr/bin/env python3
"""Slices a model with Bambu Studio, without opening it, and reports time, weight, supports and warnings. Nothing is sent to the printer.

  python3 tools/slice.py part.3mf                        the `standard` recipe from printing/print-settings.yaml, in the default filament
  python3 tools/slice.py part.3mf --recipe strong --filament "PLA Basic" --set brim_type=outer_only
  python3 tools/slice.py part.3mf --keep out.3mf         also saves the sliced project, to open in Bambu Studio
  python3 tools/slice.py --show                          the filament presets, as installed now
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, tempfile, zipfile

sys.dont_write_bytecode = True
if "SLICE_ENV" not in os.environ:         # start again with PyYAML
    uv = shutil.which("uv") or sys.exit("tools/slice.py needs uv: https://docs.astral.sh/uv/")
    use = ["--no-project", "--with", "pyyaml", "python"]
    cached = subprocess.run([uv, "run", "--offline", *use, "-c", ""], capture_output=True).returncode == 0
    sys.exit(subprocess.run([uv, "run", *["--offline"] * cached, *use, __file__, *sys.argv[1:]], env={**os.environ, "SLICE_ENV": "1"}).returncode)

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from build import data

APP = pathlib.Path("/Applications/BambuStudio.app/Contents")
# Bambu Studio updates its presets in the first folder. The second is what it was installed with
PRESETS = [pathlib.Path.home() / "Library/Application Support/BambuStudio/system/BBL", APP / "Resources/profiles/BBL"]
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


def text(value):
    return str(value[0] if isinstance(value, list) and len(set(map(str, value))) == 1 else value)


def cut(model, settings, printer, filament, plate, keep=None, copies=1):
    """Slices and returns (settings used, g-code, facts)."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for kind, d in (("machine", preset("machine", printer)), ("process", settings), ("filament", filament)):
            (tmp / f"{kind}.json").write_text(json.dumps({k: v for k, v in d.items() if k not in ("inherits", "include")} | {"from": "system"}))
        run = subprocess.run([str(APP / "MacOS/BambuStudio"), "--slice", "0", "--curr-bed-type", plate, "--load-settings", f"{tmp}/machine.json;{tmp}/process.json",
                              "--load-filaments", f"{tmp}/filament.json", *(["--arrange", "1"] if copies > 1 else []), "--outputdir", str(tmp), "--export-3mf", "out.3mf", *[str(pathlib.Path(model).resolve())] * copies],
                             capture_output=True, text=True, timeout=600)
        out = tmp / "out.3mf"
        if run.returncode or not out.exists():
            said = [l for l in (run.stdout + run.stderr).splitlines() if l.strip() and not re.match(r"\[|run found error|Param values in", l)]
            sys.exit(f"Bambu Studio did not slice it (exit {run.returncode}): " + " ".join(said[-6:]))
        with zipfile.ZipFile(out) as z:
            used = json.loads(z.read("Metadata/project_settings.config"))
            info = z.read("Metadata/slice_info.config").decode()
            gcode = "\n".join(z.read(n).decode() for n in z.namelist() if n.endswith(".gcode"))
        if keep:
            pathlib.Path(keep).write_bytes(out.read_bytes())
    return used, gcode, info


def main():
    known, filaments = data("printing/print-settings"), data("printing/filaments")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("model", nargs="?"); a.add_argument("--recipe", default="standard", choices=known["recipes"])
    a.add_argument("--filament", default=filaments["default"], choices=filaments["filaments"])
    a.add_argument("--set", action="append", default=[], metavar="NAME=VALUE"); a.add_argument("--keep"); a.add_argument("--process", help="another Bambu preset than the recipe's")
    a.add_argument("--copies", type=int, default=1, help="of a model that is one object"); a.add_argument("--show", action="store_true")
    a = a.parse_args()
    printer = known["printer"]
    if a.show:
        rows = {n: preset("filament", printer["filament_preset"].replace("NAME", n)) for n in filaments["filaments"]}
        print(f"{'':46}" + "".join(f"{n:16}" for n in rows))
        for k in SHOW:
            print(f"{k:46}" + "".join(f"{text(f.get(k)):16}" for f in rows.values()))
        return
    if not a.model:
        sys.exit("Give a model, or --show")
    recipe = known["recipes"][a.recipe]
    asked = dict(recipe.get("set") or {}) | dict(s.split("=", 1) for s in a.set)
    name = a.process or recipe["process"]
    process = preset("process", name)
    unknown = [k for k in asked if k not in process and k not in ("brim_type",)]
    if unknown:
        sys.exit(f"Not a print setting in Bambu Studio's preset: {', '.join(unknown)}")
    process |= {k: [str(v)] * len(process[k]) if isinstance(process.get(k), list) else str(v) for k, v in asked.items()}
    used, gcode, info = cut(a.model, process, printer["machine"], preset("filament", printer["filament_preset"].replace("NAME", a.filament)), printer["plate"], a.keep, a.copies)

    wrong = [f"{k}: asked for {v}, sliced with {text(used.get(k))}" for k, v in asked.items() if text(used.get(k)) != str(v)]
    if used.get("curr_bed_type") != printer["plate"]:
        wrong.append(f"plate: {used.get('curr_bed_type')}")
    fact = dict(re.findall(r'key="([^"]+)" value="([^"]*)"', info))
    seconds = int(fact.get("prediction", 0))
    print(f"{pathlib.Path(a.model).name}: {a.recipe} ({name}), {a.filament}, {printer['plate']}")
    print(f"  time {seconds // 3600} h {seconds % 3600 // 60:02} min, {float(fact.get('weight', 0)):.1f} g")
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
    for w in wrong:
        print("  NOT AS ASKED: " + w)
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
