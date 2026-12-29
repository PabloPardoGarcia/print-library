#!/usr/bin/env python3
"""Simulate the loads a part describes in loads() and write the Strength section of its card.

    python3 tools/strength.py [part ...]      parts with loads(); without names, all of them
    python3 tools/strength.py --self-test     compare the solver with textbook answers

A STEP file goes through Gmsh and CalculiX, both inside FreeCAD.app. Python packages come from uv.
Straight-line physics: small movements, solid plastic, no contact, no slow giving way, no wear. It finds weak spots
and compares designs and print directions well. The load at which a real print breaks can easily be a third lower.

How a part is judged. Stresses are turned to the direction of the layers and averaged over a ball of SOFT mm, about one
printed line, because sharp corners give endless peaks otherwise. A spot fails when the plastic yields (von Mises against
X) or when layers part (pull across them against Z, together with shear between them). See guides/DESIGN.md for loads().
"""
import hashlib, importlib.util, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = Path(os.environ.get("FREECAD_BIN", "/Applications/FreeCAD.app/Contents/Resources/bin"))
SOFT, NEAR = 0.4, 0.8                            # mm: averaging radius; not judged this close to a held face
SAFETY, SPREAD = 3.0, 10.0                       # safe limit = first failure / 3; the picture's scale ends at 10 x the weakest spot
SIZE, SMALL = 2.0, 0.35                           # mesh sizes in mm: general, and least on curves
ROUGH, FINE, ROUND = 0.35, 0.22, 1.0             # mesh sizes around the weak spots for the two runs that are compared, and how far around
G = 9.81
START, END = "<!-- strength: written by tools/strength.py -->", "<!-- /strength -->"


def short(x, digits):
    """Rounded, but never written as 1e+02."""
    return f"{float(f'{x:.{digits}g}'):.6g}"


def digest(folder, part, hw, fits):
    """Changes when something changes that the results depend on: the shapes themselves (with the fits in them), the loads, or the filaments."""
    from build import data
    used = [load(ROOT / "parts" / u) for u in getattr(part, "USES", [])]
    values = [p.commands(hw, fits) for p in (part, *used)] + [[{k: v for k, v in c.items() if not callable(v)} for c in part.loads(hw, fits)]]
    values.append({n: {k: v for k, v in f.items() if k not in ("status", "source", "note")} for n, f in data("printing/filaments")["filaments"].items()})
    return hashlib.sha256((folder / "part.py").read_bytes() + Path(__file__).read_bytes() + repr(values).encode()).hexdigest()


def load(folder):
    spec = importlib.util.spec_from_file_location("part", folder / "part.py")
    part = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(part)
    return part


if __name__ == "__main__" and "STRENGTH_ENV" not in os.environ:      # start again with the packages it needs
    uv = shutil.which("uv") or sys.exit("tools/strength.py needs uv: https://docs.astral.sh/uv/")
    use = ["--no-project", "--with", "numpy", "--with", "scipy", "--with", "pyvista", "--with", "pyyaml", "python"]
    cached = subprocess.run([uv, "run", "--offline", *use, "-c", ""], capture_output=True).returncode == 0      # then it also works without a network
    sys.exit(subprocess.run([uv, "run", *["--offline"] * cached, *use, __file__, *sys.argv[1:]],
                            env={**os.environ, "STRENGTH_ENV": "1", "PYTHONDONTWRITEBYTECODE": "1"}).returncode)

if "STRENGTH_ENV" in os.environ:
    import numpy as np
    from scipy.spatial import cKDTree
    sys.path.insert(0, str(Path(__file__).parent))
    from build import cli, data, script


class Model:
    """A meshed STEP file: nodes x, surface triangles tri (6 nodes), tetrahedra tet (10 nodes)."""

    def __init__(self, step, size, work, spots=(), near=FINE):
        self.dir, self.spots, self.near = work, spots, near
        work.mkdir(exist_ok=True)
        for shrink in (1, 0.9, 0.8):              # now and then one element comes out inside out: another size cures it
            self.mesh(step, size * shrink)
            if self.sound():
                break
        else:
            sys.exit(f"  FAIL  no usable mesh for {step}")
        a, b, c = (self.x[self.tri[:, k]] for k in range(3))
        n = np.cross(b - a, c - a)
        self.area, self.mid = np.linalg.norm(n, axis=1) / 2, (a + b + c) / 3
        owner = {tuple(sorted(f)): e for e, t in enumerate(self.tet[:, :4]) for f in (t[[0, 1, 2]], t[[0, 1, 3]], t[[0, 2, 3]], t[[1, 2, 3]])}
        inside = np.array([self.x[self.tet[owner[tuple(sorted(t[:3]))], :4]].mean(0) for t in self.tri])
        n /= np.linalg.norm(n, axis=1)[:, None]
        self.normal = n * np.sign(((self.mid - inside) * n).sum(1))[:, None]

    def mesh(self, step, size):
        geo, out = self.dir / "m.geo", self.dir / "m.msh"
        out.unlink(missing_ok=True)
        geo.write_text(f'Geometry.OCCTargetUnit = "MM";\nMerge "{step}";\nMesh.MeshSizeMax={size};\nMesh.MeshSizeMin={SMALL};\nMesh.MeshSizeFromCurvature=16;\n'
                       + self.balls(size) + "Mesh.ElementOrder=2;\nMesh.HighOrderOptimize=2;\nMesh.SaveAll=1;\nMesh.MshFileVersion=2.2;\nMesh.Algorithm3D=10;\n")
        r = subprocess.run([BIN / "gmsh", geo, "-3", "-nt", "1", "-o", out], capture_output=True, text=True)
        if not out.exists():
            sys.exit("gmsh: " + r.stdout[-1500:] + r.stderr[-1500:])
        lines = out.read_text().split("\n")
        i = lines.index("$Nodes")
        n = int(lines[i + 1])
        raw = np.array([q.split() for q in lines[i + 2:i + 2 + n]], float)
        number = {int(a): k for k, a in enumerate(raw[:, 0])}
        i = lines.index("$Elements")
        tri, tet = [], []
        for q in lines[i + 2:i + 2 + int(lines[i + 1])]:
            w = list(map(int, q.split()))
            if w[1] in (9, 11):
                (tri if w[1] == 9 else tet).append([number[a] for a in w[3 + w[2]:]])
        tet = np.array(tet)[:, [0, 1, 2, 3, 4, 5, 6, 7, 9, 8]]             # Gmsh and CalculiX swap the last two
        used = np.unique(tet)
        new = -np.ones(n, int)
        new[used] = np.arange(len(used))
        self.x, self.tri, self.tet = raw[used, 1:], new[np.array(tri)], new[tet]

    def balls(self, size):
        """A finer mesh around the spots."""
        if not len(self.spots):
            return ""
        t = [f"Field[{i}]=Ball;Field[{i}].Radius={ROUND};Field[{i}].Thickness={3 * size};Field[{i}].VIn={self.near};Field[{i}].VOut={size};"
             f"Field[{i}].XCenter={x:.4f};Field[{i}].YCenter={y:.4f};Field[{i}].ZCenter={z:.4f};" for i, (x, y, z) in enumerate(self.spots, 1)]
        n = len(t) + 1
        return "\n".join(t) + f"\nField[{n}]=Min;Field[{n}].FieldsList={{{','.join(map(str, range(1, n)))}}};Background Field={n};\nMesh.MeshSizeMin={min(SMALL, self.near)};\n"

    def sound(self):
        """Whether every element keeps its right side out at the four points where the solver looks."""
        a, b = 0.58541020, 0.13819660
        side = None
        for k in range(4):
            L = np.full(4, b); L[k] = a
            d = np.zeros((10, 4))                 # derivatives of the 10 shape functions to the four corner coordinates
            for i in range(4):
                d[i, i] = 4 * L[i] - 1
            for m, (i, j) in enumerate(((0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (2, 3))):
                d[4 + m, i], d[4 + m, j] = 4 * L[j], 4 * L[i]
            J = np.einsum("enk,nc->eck", self.x[self.tet].transpose(0, 1, 2), d[:, 1:] - d[:, :1])
            det = np.linalg.det(J)
            side = np.sign(np.median(det)) if side is None else side
            if (det * side <= 0).any():
                return False
        return True

    def nodes(self, where, what):
        """Nodes on the surface that where() picks. By node, not by triangle: a strip can be narrower than a triangle."""
        hit = where(*self.x[self.tri].reshape(-1, 3).T, *np.repeat(self.normal, 6, 0).T)
        if not hit.any():
            sys.exit(f"  FAIL  loads(): no surface matches `{what}`")
        return np.unique(self.tri.ravel()[hit])

    def spread(self, where, what, force, square=False, n=8):
        """An evenly spread load as a force on every node, on exactly the area where() picks, wherever the mesh's own edges fall.
        square: it presses square to the surface, without friction, and its parts along `force` add up to it."""
        force = np.array(force, float)
        i, j = np.array([(i, j) for i in range(n) for j in range(n - i)]).T
        up = np.stack([i + 1 / 3, j + 1 / 3], 1) / n
        k = i + j < n - 1
        L = np.vstack([up, np.stack([i[k] + 2 / 3, j[k] + 2 / 3], 1) / n])
        L = np.c_[1 - L.sum(1), L]                # middles of n x n equal pieces of a triangle
        shape = np.c_[L * (2 * L - 1), 4 * L[:, 0] * L[:, 1], 4 * L[:, 1] * L[:, 2], 4 * L[:, 0] * L[:, 2]]
        load = np.zeros_like(self.x)
        at = np.einsum("qk,tkc->tqc", L, self.x[self.tri[:, :3]])
        normal = np.repeat(self.normal, len(L), 0)
        hit = where(*at.reshape(-1, 3).T, *normal.T).reshape(len(self.tri), len(L))
        if not hit.any():
            sys.exit(f"  FAIL  loads(): no surface matches `{what}`")
        w = hit * self.area[:, None] / len(L)
        way = np.tile(force, (len(self.tri), 1))
        if square:
            along = -self.normal @ force / (force @ force)
            way = -self.normal / ((w.sum(1) * along).sum() / w.sum())
        np.add.at(load, self.tri, (w @ shape)[:, :, None] * way[:, None, :] / w.sum())
        return load, np.einsum("tq,tqc->c", w, at) / w.sum()

    def solve(self, mat, up, held, push, name="job"):
        up = np.array(up, float) / np.linalg.norm(up)
        a = np.cross(np.eye(3)[np.argmin(abs(up))], up)
        a /= np.linalg.norm(a)
        b = np.cross(up, a)
        R, nu = np.array([a, b, up]), mat["nu"]
        row = lambda q: "\n".join(",".join(map(str, q[i:i + 8])) + "," for i in range(0, len(q), 8))
        F, force = push, push.sum(0)
        shear, between = mat["Exy"] / 2 / (1 + nu), mat["Ez"] / 2 / (1 + nu)
        deck = ["*NODE,NSET=ALL", *(f"{i + 1},{p[0]:.7g},{p[1]:.7g},{p[2]:.7g}" for i, p in enumerate(self.x)),
                "*ELEMENT,TYPE=C3D10,ELSET=E", *(f"{i + 1}," + ",".join(str(k + 1) for k in t) for i, t in enumerate(self.tet)),
                "*NSET,NSET=HELD", row(held + 1), "*ORIENTATION,NAME=O,SYSTEM=RECTANGULAR", ",".join(f"{v:.9g}" for v in (*a, *b)),
                "*MATERIAL,NAME=M", "*ELASTIC,TYPE=ENGINEERING CONSTANTS", f"{mat['Exy']},{mat['Exy']},{mat['Ez']},{nu},{nu},{nu},{shear},{between}", f"{between}",
                "*SOLID SECTION,ELSET=E,MATERIAL=M,ORIENTATION=O", "*STEP", "*STATIC", "*BOUNDARY", "HELD,1,3",
                "*CLOAD", *(f"{i + 1},{j + 1},{F[i, j]:.8g}" for i, j in np.argwhere(abs(F) > 1e-14)),
                "*NODE PRINT,NSET=ALL", "U", "*NODE PRINT,NSET=HELD,TOTALS=ONLY", "RF", "*EL PRINT,ELSET=E,GLOBAL=YES", "S", "*END STEP"]
        (self.dir / f"{name}.inp").write_text("\n".join(deck) + "\n")
        r = subprocess.run([BIN / "ccx", name], cwd=self.dir, capture_output=True, text=True, env={"OMP_NUM_THREADS": "3", "PATH": "/usr/bin:/bin"})
        dat = self.dir / f"{name}.dat"
        if r.returncode or not dat.exists() or "ERROR" in r.stdout:
            sys.exit("ccx: " + r.stdout[-1500:])
        got, key = {}, None
        for q in dat.read_text().split("\n"):
            if any(c.isalpha() for c in q.replace("E+", "").replace("E-", "")):
                key = q.split("(")[0].split()[0]
                got.setdefault(key, [])
            elif q.strip():
                got[key].append([float(v) for v in q.split()])
        if abs(np.array(got["total"][0]) + np.array(force)).max() > 0.01 * np.linalg.norm(force):
            sys.exit(f"  FAIL  the held faces carry {got['total'][0]}, not the load {force}: does held() also pick a surface that is loaded?")
        q = np.array(got["stresses"])
        S = np.stack([q[:, [2, 5, 6]], q[:, [5, 3, 7]], q[:, [6, 7, 4]]], 1)
        corner = self.x[self.tet[:, :4]]
        P = np.einsum("ij,ejk->eik", np.full((4, 4), 0.13819660) + np.eye(4) * 0.4472136, corner).reshape(-1, 3)
        V = np.repeat(abs(np.einsum("ei,ei->e", np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]), corner[:, 3] - corner[:, 0])) / 24, 4)
        return {"u": np.array(got["displacements"])[:, 1:], "P": P, "V": V, "S": np.einsum("ij,njk,lk->nil", R, S, R), "tree": cKDTree(P)}

    def smooth(self, r, points):
        near, few = r["tree"].query_ball_point(points, SOFT), r["tree"].query(points, k=4)[1]
        return np.array([np.einsum("n,nij->ij", r["V"][q], r["S"][q]) / r["V"][q].sum() for q in (a if len(a) > 3 else list(b) for a, b in zip(near, few))])

    def judge(self, r, mat, held, spots=False):
        """How many times this load until the first spot fails, how, and where. spots: instead, the weakest places, apart from each other."""
        far = np.where(cKDTree(self.x[held]).query(r["P"])[0] > NEAR)[0]
        top = far[np.argsort(-np.maximum(*used(r["S"][far], mat)))[:3000]]    # averaging only matters at the worst places
        plastic, layers = used(self.smooth(r, r["P"][top]), mat)
        worst = np.maximum(plastic, layers)
        if spots:
            found = []
            for i in np.argsort(-worst):
                if worst[i] < 0.6 * worst.max() or len(found) == 5:
                    break
                if all(np.linalg.norm(r["P"][top[i]] - q) > ROUND for q in found):
                    found.append(r["P"][top[i]])
            return found
        i = worst.argmax()
        return 1 / worst[i], "layers part" if layers[i] > plastic[i] else "plastic yields", r["P"][top[i]]


def used(T, mat):
    """Share of the strength used, in the plastic and between the layers. T is in the directions of the layers."""
    d = T - np.einsum("nii->n", T)[:, None, None] / 3 * np.eye(3)
    return (np.sqrt(1.5 * np.einsum("nij,nij->n", d, d)) / mat["X"],
            np.sqrt((np.maximum(T[:, 2, 2], 0) / mat["Z"]) ** 2 + (T[:, 0, 2] ** 2 + T[:, 1, 2] ** 2) / (0.58 * mat["Z"]) ** 2))


def picture(m, r, mat, case, first, tip, out):
    import pyvista as pv
    pv.OFF_SCREEN = True
    kg = np.clip(1 / G / np.maximum(np.maximum(*used(m.smooth(r, m.x), mat)), 1e-9), 0, 1e6)
    g = pv.UnstructuredGrid(np.c_[np.full(len(m.tet), 10), m.tet].ravel(), np.full(len(m.tet), 24), m.x)
    g["kg"] = kg
    edges = g.extract_surface(algorithm=None).extract_feature_edges(35, boundary_edges=False)
    if "cut" in case:
        axis, at, side = case["cut"]              # keep what is below (or above) `at` along the axis
        normal = np.eye(3)["xyz".index(axis)] * (1 if side == "below" else -1)
        g, edges = (q.clip(normal=normal, origin=at * np.eye(3)["xyz".index(axis)]) for q in (g, edges))
    s = g.extract_surface(algorithm=None)
    p = pv.Plotter(window_size=(1200, 800))
    p.set_background("white")
    p.enable_anti_aliasing("ssaa")
    low = first / G
    p.add_mesh(s, scalars="kg", cmap="turbo_r", log_scale=True, clim=(low, low * SPREAD), ambient=0.45, diffuse=0.6,
               scalar_bar_args=dict(title="Fails here at (kg)", color="black", vertical=True, position_x=0.86, position_y=0.2, height=0.55, width=0.05, fmt="%.4g", n_labels=4,
                                    title_font_size=20, label_font_size=20))
    p.add_mesh(edges, color="black", line_width=1.5)
    f = np.array(case["force"], float)
    long = np.ptp(m.x, axis=0).max() * 0.28
    start = np.array(case.get("arrow", tip if case.get("pull", True) else tip - f / np.linalg.norm(f) * long * 1.02), float)
    # Magenta isn't in the colour scale. A slightly larger white arrow behind it is its outline; both are drawn in front of the part.
    f = f / np.linalg.norm(f)
    for grow, colour, front in ((0.018, "white", -60000), (0.0, "#ff00d4", -66000)):
        a = pv.Arrow(start=start - f * long * grow, direction=f, scale=long * (1 + 2.5 * grow), tip_length=0.38, tip_radius=0.13 + grow, shaft_radius=0.05 + grow, tip_resolution=40, shaft_resolution=40)
        m2 = p.add_mesh(a, color=colour, lighting=False).mapper
        m2.SetResolveCoincidentTopologyToPolygonOffset()
        m2.SetRelativeCoincidentTopologyPolygonOffsetParameters(0, front)
    p.add_text(f"{case['name']}. " + (f"At most {short(low, 3)} kg: something not simulated may give first" if case.get("upper") else f"First failure {short(low, 3)} kg, safe limit {short(low / SAFETY, 2)} kg"), color="black", font_size=12)
    b = np.array(s.bounds).reshape(3, 2)
    middle, look = b.mean(1), np.array(case.get("look", (1, -1, 1)), float)
    p.camera_position = [tuple(middle + look / np.linalg.norm(look) * 500), tuple(middle), case.get("top", (0, 0, 1))]
    p.enable_parallel_projection()
    p.camera.parallel_scale = np.linalg.norm(b[:, 1] - b[:, 0]) / 2 * 1.05
    p.reset_camera_clipping_range()
    p.screenshot(out)


def study(folder, case, filaments, default, picture_to):
    """{filament: {orientation: (N, how)}} at the fine mesh, and a line on how much the mesh matters."""
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        others = case.get("remove", [])
        cli("run", "-", "--out", t / "part.step", stdin=script(case["commands"] + ([("solid.remove", {"bodies": others})] if others else [])), cwd=folder)
        size = SIZE * case.get("mesh", 1)
        first, spots = Model(t / "part.step", size, t / "first"), []
        held, (push, _) = first.nodes(case["held"], "held"), first.spread(case["push"], "push", case["force"], case.get("square"))
        for up in case["up"].values():            # look for the weak spots, then mesh finer around them
            r = first.solve(filaments[default], up, held, push)
            spots += [q for q in first.judge(r, filaments[default], held, spots=True) if all(np.linalg.norm(q - o) > ROUND for o in spots)]
        with ThreadPoolExecutor(2) as pool:
            models = list(pool.map(lambda q: Model(t / "part.step", size, t / q[0], spots, q[1]), (("rough", ROUGH), ("fine", FINE))))
        jobs = [(m, way, name) for m in models for way in case["up"] for name in filaments if m is models[1] or name == default]
        ready = {id(m): (m.nodes(case["held"], "held"), *m.spread(case["push"], "push", case["force"], case.get("square"))) for m in models}

        def run(job):
            m, way, name = job
            held, push, tip = ready[id(m)]
            r = m.solve(filaments[name], case["up"][way], held, push, f"job{jobs.index(job)}")
            n = m.judge(r, filaments[name], held)
            return n, (r, tip) if m is models[1] and name == default and way == list(case["up"])[0] else None
        with ThreadPoolExecutor(2) as pool:
            done = list(pool.map(run, jobs))
        table, seen, at = {f: {} for f in filaments}, {}, None
        for (m, way, name), (n, keep) in zip(jobs, done):
            if name == default:
                seen.setdefault(way, []).append(n[0])
            if m is models[1]:
                table[name][way] = n[:2]
            if keep:
                at = n[2]
                picture(m, keep[0], filaments[name], case, n[0], keep[1], picture_to)
        off = max(abs(a / b - 1) for a, b in seen.values())
        return table, off, at


def section(cases, default, done):
    """The card's text."""
    out = [START, "## Strength", "", "**Simulated, not tested on a real print.** Solid plastic, a steady pull, room temperature. The first number is the load where the weakest spot starts to",
           f"fail, the second the safe limit, a third of it. Strengths are the makers' figures in `printing/filaments.yaml`. Pictures: {default}, first print direction.", ""]
    for case, (table, off, at) in zip(cases, done):
        ways = list(case["up"])
        out += [f"**{case['name']}.** {case['note']}", "", f"![{case['name']}]({case['file']})", "", "| Filament | " + " | ".join(ways) + " |", "|---|" + "---|" * len(ways)]
        for f, row in table.items():
            out.append(f"| {f} | " + " | ".join(f"at most {short(row[w][0] / G, 3)} kg, safe limit **unknown** ({row[w][1]})" if case.get("upper") else
                                                f"{short(row[w][0] / G, 3)} kg, safe **{short(row[w][0] / G / SAFETY, 2)} kg** ({row[w][1]})" for w in ways) + " |")
        out += ["", *([f"The two mesh sizes differ by {off * 100:.0f} %, so take these numbers as rough."] + [""] if off > 0.15 else [])]
    out += ["In the pictures the kg is the load at the arrow at which that spot fails; dark means ten times the weakest spot or more. Only the lowest is the part's limit.",
            "PLA slowly gives way under a constant load, which this doesn't show: don't use it for that.", END]
    return "\n".join(out)


def strength(name):
    folder = ROOT / "parts" / name
    part = load(folder)
    hw = data("hardware/fasteners")
    fits = data("printing/fits")
    fits = fits["materials"][fits["default_material"]]
    known = data("printing/filaments")
    cases = part.loads(hw, fits)
    for i, case in enumerate(cases):
        case["file"] = f"assets/strength{'-' + str(i + 1) if i else ''}.png"
    (folder / "assets").mkdir(exist_ok=True)
    done = [study(folder, c, known["filaments"], known["default"], folder / c["file"]) for c in cases]
    card = (folder / "card.md").read_text()
    text = section(cases, known["default"], done)
    if START in card:
        card = card[:card.index(START)] + text + card[card.index(END) + len(END):]
    elif "\n## Known limits" in card:
        card = card.replace("\n## Known limits", "\n" + text + "\n\n## Known limits", 1)
    else:
        card = card.rstrip("\n") + "\n\n" + text + "\n"
    (folder / "card.md").write_text(card)
    (folder / "assets" / "strength.json").write_text(json.dumps({"digest": digest(folder, part, hw, fits), "cases": {
        c["name"]: {"first_failure_N": {f: {w: round(v[0], 1) for w, v in row.items()} for f, row in t.items()}, "mesh_difference": round(off, 3), "weakest_at": [round(float(v), 1) for v in at]}
        for c, (t, off, at) in zip(cases, done)}}, indent=1) + "\n")
    lines = [name]
    for c, (t, off, at) in zip(cases, done):
        lines.append(f"  {c['name']}: " + "; ".join(f"{w} {v[0]:.0f} N ({v[1]})" for w, v in t[known["default"]].items()) + f". Weakest at {np.round(at, 1)}, meshes differ {off * 100:.0f} %")
    return "\n".join(lines)


def self_test():
    mat = {"Exy": 2000.0, "Ez": 2000.0, "nu": 0.35, "X": 34.0, "Z": 34.0}
    weak = {"Exy": 1810.0, "Ez": 1540.0, "nu": 0.38, "X": 34.0, "Z": 23.0}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        bar = [("solid.box", {"length": 100, "width": 10, "height": 10, "corner": [0, 0, 0], "body_name": "Bar"})]
        plate = [("solid.box", {"length": 80, "width": 3, "height": 40, "corner": [-40, 0, -20], "body_name": "Plate"}),
                 ("solid.cylinder", {"diameter": 8, "height": 5, "base": [0, -1, 0], "axis": [0, 1, 0], "operation": "cut", "targets": ["Plate"]})]
        for n, c in (("bar", bar), ("plate", plate)):
            cli("run", "-", "--out", t / f"{n}.step", stdin=script(c))
        ok = True

        def compare(what, got, want, allowed):
            nonlocal ok
            good = abs(got / want - 1) <= allowed
            ok &= good
            print(f"  {'ok  ' if good else 'FAIL'}  {what}: {got:.4g}, textbook {want:.4g} ({(got / want - 1) * 100:+.1f} %, allowed {allowed * 100:.0f} %)")
        m = Model(t / "bar.step", 4, t / "bar")
        held, end = m.nodes(lambda x, y, z, *n: x < 0.01, "end"), m.nodes(lambda x, y, z, *n: x > 99.99, "tip")
        tip = lambda *f: m.spread(lambda x, y, z, *n: x > 99.99, "tip", f)[0]
        r = m.solve(mat, (0, 0, 1), held, tip(0, 0, -100))
        compare("bent bar, movement of its end in mm", -r["u"][end, 2].mean(), 100 * 100 ** 3 / (3 * 2000 * 10 ** 4 / 12) + 100 * 100 / (5 / 6 * 2000 / 2.7 * 100), 0.02)
        q = abs(r["P"][:, 0] - 50) < 3
        compare("bent bar, stress per mm from the middle", np.polyfit((r["P"][q, 2] - 5) * (100 - r["P"][q, 0]), r["S"][q].trace(axis1=1, axis2=2), 1)[0], 0.12, 0.02)
        for way, up, limit in (("along", (0, 0, 1), 34.0), ("across", (1, 0, 0), 23.0)):
            r = m.solve(weak, up, held, tip(1000, 0, 0))
            q = abs(r["P"][:, 0] - 50) < 20
            compare(f"pulled {way} the layers, times 10 MPa", 1 / np.maximum(*used(r["S"][q], weak)).max(), limit / 10, 0.02)
        m = Model(t / "plate.step", 2, t / "plate")
        r = m.solve(mat, (0, 1, 0), m.nodes(lambda x, y, z, *n: x < -39.99, "end"), m.spread(lambda x, y, z, *n: x > 39.99, "tip", (1200, 0, 0))[0])
        q = np.hypot(r["P"][:, 0], r["P"][:, 2]) < 6
        compare("plate with a hole, highest stress in MPa", used(r["S"][q], mat)[0].max() * 34, 31.4, 0.1)
    return ok


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(0 if self_test() else 1)
    names = sys.argv[1:] or [f.name for f in sorted((ROOT / "parts").iterdir()) if (f / "part.py").exists() and hasattr(load(f), "loads")]
    for name in names:
        if not hasattr(load(ROOT / "parts" / name), "loads"):
            sys.exit(f"{name} has no loads() in its part.py")
    if len(names) == 1:
        print(strength(names[0]))
        sys.exit()
    ok = True
    with ThreadPoolExecutor(2) as pool:           # each part in its own process: drawing doesn't work from a second thread
        for r in pool.map(lambda n: subprocess.run([sys.executable, __file__, n], capture_output=True, text=True), names):
            print(r.stdout.rstrip() + r.stderr[-1500:], flush=True)
            ok &= r.returncode == 0
    sys.exit(0 if ok else 1)
