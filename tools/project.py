"""Reads and changes a Bambu Studio project (.3mf) for tools/slice.py: the shapes in it, layer heights that follow the shape, pauses, and which settings differ
from Bambu's preset. Checked against Bambu Studio's source, src/libslic3r/Format/bbs_3mf.cpp."""
import io, json, math, re, zipfile

STEP = 0.05                 # heights are worked out every so many mm
CHANGE = 0.15               # how fast layers may get thicker or thinner, in mm per mm of height, so the side stays even
HANG = math.sin(math.radians(46))    # downwards part of a face's direction from which it hangs over too much: 45 degrees, and a little for flat triangles
WIDE = 10.0                 # an overhang narrower than this, in mm, is left to bridging. A judgement: the library's own parts bridge up to that
LEVEL = 0.99999             # upwards part of a face's direction from which it is flat. Thin layers don't help a flat top
NUMBER = r'"([-+\d.eE]+)"'


def rewrite(project, files, sliced=True):
    """The project with these files added or replaced. sliced=False leaves its g-code out."""
    out = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(project)) as old, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as new:
        for n in old.namelist():
            if n not in files and (sliced or not n.endswith((".gcode", ".gcode.md5"))):
                new.writestr(n, old.read(n))
        for n, t in files.items():
            new.writestr(n, t)
    return out.getvalue()


def moved(points, by):
    m = [float(x) for x in by.split()] if by else [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]
    return [tuple(x * m[i] + y * m[3 + i] + z * m[6 + i] + m[9 + i] for i in range(3)) for x, y, z in points]


def patches(hanging):
    """Joins hanging triangles that touch. Returns the patches that are wide both ways: (lowest, highest, area, narrowest side)."""
    parent = {}
    def root(p):
        while parent.setdefault(p, p) != p:
            parent[p] = p = parent[parent[p]]
        return p
    key = lambda p: tuple(round(x, 3) for x in p)
    for t, _ in hanging:
        a, b, c = map(key, t)
        parent[root(a)] = root(b)
        parent[root(b)] = root(c)
    groups = {}
    for t, area in hanging:
        groups.setdefault(root(key(t[0])), []).append((t, area))
    found = []
    for g in groups.values():
        x, y, z = zip(*(p for t, _ in g for p in t))
        area, side = sum(a for _, a in g), min(max(x) - min(x), max(y) - min(y))
        if side > WIDE and area > WIDE * WIDE:
            found.append((min(z), max(z), area, side))
    return found


def shapes(project):
    """Each object as {number, name, ids, faces, top}. number counts from 1, ids are its names in the g-code, faces are (lowest, highest, upwards), from the bed.
    roofs are the wide overhangs: (lowest, highest, area, narrowest side)."""
    z = zipfile.ZipFile(io.BytesIO(project))
    main, config = z.read("3D/3dmodel.model").decode(), z.read("Metadata/model_settings.config").decode()
    attr = lambda tag, name: (re.search(rf'\b{name}="([^"]*)"', tag) or [None, None])[1]
    places, meshes, found = {}, {}, []
    for tag in re.findall(r"<item [^>]*>", main):
        places.setdefault(attr(tag, "objectid"), attr(tag, "transform"))
    ids = {}
    for o, i in re.findall(r'<model_instance>.*?key="object_id" value="(\d+)".*?key="identify_id" value="(\d+)"', config, re.S):
        ids.setdefault(o, []).append(i)
    # Holes and modifiers are volumes too, but not outside faces
    solid = {(o, p) for o, body in re.findall(r'<object id="(\d+)">(.*?)</object>', config, re.S) for p in re.findall(r'<part id="(\d+)" subtype="normal_part"', body)}
    for number, (oid, body) in enumerate(re.findall(r'<object id="(\d+)"[^>]*>(.*?)</object>', main, re.S), 1):
        faces, roofs = [], []
        for tag in re.findall(r"<component [^>]*>", body):
            path, part = attr(tag, "p:path").lstrip("/"), attr(tag, "objectid")
            if (oid, part) not in solid:
                continue
            if path not in meshes:
                meshes[path] = dict(re.findall(r'<object id="(\d+)"[^>]*>(.*?)</object>', z.read(path).decode(), re.S))
            mesh = meshes[path][part]
            v = [tuple(map(float, p)) for p in re.findall(rf"<vertex x={NUMBER} y={NUMBER} z={NUMBER}", mesh)]
            v = moved(moved(v, attr(tag, "transform")), places.get(oid))
            hanging = []
            for t in re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', mesh):
                a, b, c = (v[int(i)] for i in t)
                p, q = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
                n = (p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0])
                if size := math.hypot(*n):
                    faces.append((min(a[2], b[2], c[2]), max(a[2], b[2], c[2]), n[2] / size))
                    if n[2] / size < -HANG and faces[-1][1] > 0.01:
                        hanging.append(((a, b, c), size / 2))
            roofs += patches(hanging)
        name = re.search(rf'<object id="{oid}">\s*<metadata key="name" value="([^"]*)"', config)
        if not faces:
            raise SystemExit(f"Found no shape in object {number} of the project")
        found.append({"number": number, "name": name[1] if name else str(number), "ids": ids.get(oid, []), "faces": faces, "roofs": roofs, "top": max(f[1] for f in faces)})
    return found


def layer_heights(shape, base, first, fine, keep):
    """The wanted layer height every STEP mm. On a slope a layer of height h leaves a step of h x upwards: where that would be over `fine`, layers get thinner."""
    count = math.ceil(shape["top"] / STEP)
    want = [base] * (count + 1)
    for low, high, up in shape["faces"]:
        if 0 < up < LEVEL and (h := max(fine, fine / up)) < base:
            for i in range(max(0, math.floor(low / STEP)), min(count, math.ceil(high / STEP)) + 1):
                want[i] = min(want[i], h)
    for way in (range(1, count + 1), range(count - 1, -1, -1)):      # thinner a little before and after, so that it changes gradually
        for i in way:
            near = i - 1 if way.step > 0 else i + 1
            want[i] = min(want[i], want[near] + CHANGE * STEP)
    for i in range(count + 1):
        if i * STEP < first or any(a - 1e-6 <= i * STEP <= b + 1e-6 for a, b in keep):
            want[i] = base
    return want


def profile_text(number, want, top, first):
    """A line of Metadata/layer_heights_profile.txt: height above the bed and layer height, in turn. It must end at the top of the object, or Bambu Studio ignores it."""
    points = [(0, first), (first, first)] + [(i * STEP, h) for i, h in enumerate(want) if first < i * STEP < top - 1e-6] + [(top, want[-1])]
    kept = [p for i, p in enumerate(points) if i in (0, len(points) - 1) or not (points[i - 1][1] == p[1] == points[i + 1][1])]
    return f"object_id={number}|" + ";".join(f"{x:.6g}" for p in kept for x in p)


def pauses_text(tops):
    """Metadata/custom_gcode_per_layer.xml. A pause comes before the layer whose top is given."""
    layers = "".join(f'<layer top_z="{z:.6g}" type="1" extruder="1" color="" extra="" gcode="M400 U1"/>' for z in tops)
    return ('<?xml version="1.0" encoding="utf-8"?>\n<custom_gcodes_per_layer><plate><plate_info id="1"/>' + layers
            + '<mode value="SingleExtruder"/></plate></custom_gcodes_per_layer>\n')


def name_changes(project, changed):
    """Lists the changed print settings in the project. Bambu Studio puts every setting that is not listed back to its preset when it opens the file."""
    name = "Metadata/project_settings.config"
    with zipfile.ZipFile(io.BytesIO(project)) as z:
        d = json.loads(z.read(name))
    lists = d.get("different_settings_to_system") or ["", "", ""]
    lists[0] = ";".join(sorted({k for k in lists[0].split(";") if k} | set(changed)))
    return rewrite(project, {name: json.dumps(d | {"different_settings_to_system": lists}, indent=4)})


def layers(gcode):
    """({object id: tops of its layers}, tops of all layers, [last finished height at each pause], ids of ironed objects). Supports have layers of their own, which don't count
    as the object's."""
    own, every, stops, ironed, top, now = {}, [], [], set(), 0.0, None
    for m in re.finditer(r"^; (?:Z_HEIGHT: ([\d.]+)|OBJECT_ID: (\d+)|(PAUSE_PRINTING)|FEATURE: (.+))", gcode, re.M):
        if m[1]:
            top = float(m[1])
            every.append(top)
        elif m[2]:
            now = m[2]
        elif m[4]:
            if now and not m[4].startswith(("Support", "Custom", "Brim", "Skirt", "Prime")) and (not own.setdefault(now, []) or own[now][-1] != top):
                own[now].append(top)
            if m[4] == "Ironing":
                ironed.add(now)
        else:                                   # a pause is written in the layer that comes after it
            stops.append(every[-2] if len(every) > 1 else 0.0)
    return own, every, stops, ironed
