"""kampung_toolkit.py - Blender 4.5. QA tembus/melayang/framing + helper animasi.

Konvensi scene:
  Collection "CHAR_<nama>" : semua part satu karakter (kepala: nama objek mengandung "kepala"/"head")
  Collection "GROUND"      : tanah, aspal, lantai
  Objek lain yang dirender : lingkungan dan prop
  Objek bernama "*outline*": diabaikan
  Marker timeline + kamera : satu marker per shot (Bind Camera to Markers)
  cam["shot"]              : "WS" | "MS" | "CU" | "INSERT"
  cam["subjects"]          : mis. "CHAR_pria,CHAR_wanita" (INSERT: nama objek)

Pakai:  import kampung_toolkit as kt; kt.audit()
Atau :  blender -b file.blend -P kampung_toolkit.py
"""
import bpy, bmesh, csv, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

TOL_TEMBUS = 0.008   # m, untuk karakter tinggi 1,1 m
TOL_TANAH = 0.006    # m
# (awalan nama A, awalan nama B) yang BOLEH bersentuhan sampai TOL_TEMBUS
BOLEH_SENTUH = [("CHAR_", "jok"), ("CHAR_", "kursi"), ("CHAR_", "gelas")]
DUDUK = set()        # nama actor yang tidak dicek "menapak", mis. {"CHAR_supir"}
# Safe zone dalam koordinat kamera (0..1, y dari BAWAH)
SAFE_X = (0.06, 0.88)
SAFE_Y = (0.33, 0.90)   # di bawah 0.33 untuk subtitle dan UI platform


# ---------------------------------------------------------------- geometri
def actor_of(obj):
    for c in obj.users_collection:
        if c.name.startswith("CHAR_"):
            return c.name
    return None

def is_ground(obj):
    return any(c.name == "GROUND" for c in obj.users_collection)

def renderable(scene):
    return [o for o in scene.objects
            if o.type in {"MESH", "CURVE", "FONT"} and not o.hide_render
            and "outline" not in o.name.lower()]

class Geo:
    def __init__(self, obj, dg):
        ev = obj.evaluated_get(dg)
        me = ev.to_mesh()
        mw = ev.matrix_world
        self.name = obj.name
        self.verts = [mw @ v.co for v in me.vertices]
        me.calc_loop_triangles()
        tris = [tuple(t.vertices) for t in me.loop_triangles]
        bm = bmesh.new()
        bm.from_mesh(me)
        self.closed = bool(bm.edges) and all(len(e.link_faces) == 2 for e in bm.edges)
        bm.free()
        ev.to_mesh_clear()
        self.bvh = BVHTree.FromPolygons(self.verts, tris) if tris else None
        if self.verts:
            self.lo = Vector([min(v[i] for v in self.verts) for i in range(3)])
            self.hi = Vector([max(v[i] for v in self.verts) for i in range(3)])

def box_hit(a, b):
    return all(a.lo[i] <= b.hi[i] and b.lo[i] <= a.hi[i] for i in range(3))

def inside(point, geo):
    """Uji paritas sinar, 3 arah, suara terbanyak. Hanya untuk mesh tertutup."""
    if not geo.closed:
        return False
    votes = 0
    for d in (Vector((1, .013, .007)), Vector((.011, 1, .017)), Vector((.019, .005, 1))):
        d.normalize()
        o, n = point.copy(), 0
        while n < 64:
            hit = geo.bvh.ray_cast(o, d)[0]
            if hit is None:
                break
            n += 1
            o = hit + d * 1e-5
        votes += n % 2
    return votes >= 2

def depth(a, b):
    """Kedalaman tembus maksimum vertex a di dalam b (meter)."""
    worst = 0.0
    for v in a.verts:
        if all(b.lo[i] <= v[i] <= b.hi[i] for i in range(3)) and inside(v, b):
            worst = max(worst, b.bvh.find_nearest(v)[3])
    return worst

def allowed(actor, other):
    return any(actor.startswith(p) and other.lower().startswith(q.lower())
               for p, q in BOLEH_SENTUH)

def check_pair(actor, a, name_b, b):
    if not (a.bvh and b.bvh and box_hit(a, b)):
        return None
    cross = bool(a.bvh.overlap(b.bvh))
    d = max(depth(a, b), depth(b, a))
    contained = d > TOL_TEMBUS
    if allowed(actor, name_b):
        return f"tembus {d*1000:.0f} mm: {a.name} x {b.name}" if contained else None
    if cross or contained:
        return f"tembus {d*1000:.0f} mm: {a.name} x {b.name}"
    return None


# ---------------------------------------------------------------- audit
def shot_camera(scene, f):
    ms = [m for m in scene.timeline_markers if m.camera and m.frame <= f]
    return max(ms, key=lambda m: m.frame).camera if ms else scene.camera

def check_frame(scene, dg, cam):
    errs, actors, others, ground = [], {}, [], []
    for o in renderable(scene):
        g = Geo(o, dg)
        if not g.verts:
            continue
        a = actor_of(o)
        if a:
            actors.setdefault(a, []).append(g)
        elif is_ground(o):
            ground.append(g)
        else:
            others.append(g)

    names = sorted(actors)
    for i, an in enumerate(names):
        parts = actors[an]
        # 1) tembus lingkungan/prop
        for a in parts:
            for b in others:
                e = check_pair(an, a, b.name, b)
                if e:
                    errs.append((an, e))
        # 2) tembus karakter lain
        for bn in names[i + 1:]:
            for a in parts:
                for b in actors[bn]:
                    e = check_pair(an, a, bn, b)
                    if e:
                        errs.append((an, e))
        # 3) melayang / tenggelam
        if an not in DUDUK:
            low = min((v for p in parts for v in p.verts), key=lambda v: v.z)
            hits = [g.bvh.ray_cast(Vector((low.x, low.y, low.z + .5)),
                                   Vector((0, 0, -1)))[0] for g in ground if g.bvh]
            zs = [h.z for h in hits if h]
            if not zs:
                errs.append((an, "tidak ada tanah di bawah kaki"))
            else:
                gap = low.z - max(zs)
                if abs(gap) > TOL_TANAH:
                    kind = "melayang" if gap > 0 else "tenggelam"
                    errs.append((an, f"{kind} {abs(gap)*1000:.0f} mm"))

    # 4) framing dan wajah terhalang
    shot = cam.get("shot", "MS")
    for s in [x.strip() for x in cam.get("subjects", "").split(",") if x.strip()]:
        if s in actors:
            parts = actors[s]
            if shot != "WS":
                parts = [p for p in parts
                         if "kepala" in p.name.lower() or "head" in p.name.lower()]
        else:
            parts = [p for p in others if p.name == s]
        if not parts:
            errs.append((s, "subjek/kepala tidak ditemukan"))
            continue
        pts = [world_to_camera_view(scene, cam, v) for p in parts for v in p.verts]
        xs, ys = [p.x for p in pts], [p.y for p in pts]
        if min(p.z for p in pts) <= 0:
            errs.append((s, "di belakang kamera"))
        y_min = 0.12 if shot == "WS" else SAFE_Y[0]   # WS: kaki boleh di area bawah
        if min(xs) < SAFE_X[0] or max(xs) > SAFE_X[1] or min(ys) < y_min or max(ys) > SAFE_Y[1]:
            errs.append((s, f"keluar safe zone x {min(xs):.2f}-{max(xs):.2f} "
                            f"y {min(ys):.2f}-{max(ys):.2f}"))
        own = {p.name for p in parts} | {p.name for p in actors.get(s, [])}
        center = sum((v for p in parts for v in p.verts), Vector()) / sum(len(p.verts) for p in parts)
        origin = cam.matrix_world.translation
        vec = center - origin
        hit, _, _, _, obj, _ = scene.ray_cast(dg, origin, vec.normalized(), distance=vec.length)
        if hit and obj.name not in own:
            errs.append((s, f"terhalang {obj.name}"))
    return errs

def audit(path="//qa_report.csv", step=1):
    scene = bpy.context.scene
    # matikan outline inverted-hull selama audit
    off = []
    for o in scene.objects:
        for m in o.modifiers:
            if m.type == "SOLIDIFY" and m.use_flip_normals and m.show_viewport:
                m.show_viewport = False
                off.append(m)
    rows = []
    try:
        for f in range(scene.frame_start, scene.frame_end + 1, step):
            scene.frame_set(f)
            cam = shot_camera(scene, f)
            scene.camera = cam
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            rows += [(f, cam.name, who, msg) for who, msg in check_frame(scene, dg, cam)]
    finally:
        for m in off:
            m.show_viewport = True
    with open(bpy.path.abspath(path), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["frame", "kamera", "subjek", "masalah"])
        w.writerows(rows)
    print(f"QA: {len(rows)} temuan di {len({r[0] for r in rows})} frame -> {path}")
    return rows


# ---------------------------------------------------------------- kamera
def frame_subject(cam, center, width, height, fill=0.5, at=(0.5, 0.62),
                  lens=50, azim=0.0, elev=5.0):
    """Letakkan kamera: subjek setinggi `fill` frame, pusatnya di `at` (y dari bawah).
    azim 0 = kamera di sisi -Y menghadap +Y. Resolusi portrait."""
    r = bpy.context.scene.render
    aspect = r.resolution_x / r.resolution_y
    c = cam.data
    c.lens, c.sensor_fit, c.sensor_height = lens, "VERTICAL", 32
    view_h = max(height / fill, width / (0.80 * aspect))
    dist = view_h * lens / c.sensor_height
    a, e = math.radians(azim), math.radians(elev)
    offset = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(center) + offset * dist
    cam.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
    c.shift_x = (0.5 - at[0]) * aspect
    c.shift_y = 0.5 - at[1]


# ---------------------------------------------------------------- animasi
def two_bone_ik(shoulder, target, l1, l2, pole):
    """Return (siku, pergelangan). Panjang lengan tetap, siku selalu tersambung."""
    S, T, P = Vector(shoulder), Vector(target), Vector(pole)
    d = T - S
    dist = max(abs(l1 - l2) + 1e-4, min(d.length, l1 + l2 - 1e-4))
    u = d.normalized()
    side = (P - S) - u * (P - S).dot(u)
    side.normalize()
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - x * x, 0.0))
    return S + u * x + side * h, S + u * dist

def aim(obj, a, b):
    """Segmen lengan: origin di pangkal, mesh memanjang ke +Z lokal."""
    obj.location = a
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = (Vector(b) - Vector(a)).to_track_quat("Z", "Y")

def key(obj, frame, loc=None, rot=None, scale=None):
    for attr, val in (("location", loc), ("rotation_euler", rot), ("scale", scale)):
        if val is not None:
            setattr(obj, attr, val)
            obj.keyframe_insert(attr, frame=frame)

def snappy(obj, f0, a, b, attr="location", antic=0.12, over=0.08):
    """Pose ke pose: tahan, antisipasi 3f, gerak 4f, overshoot, settle 3f."""
    a, b = Vector(a), Vector(b)
    d = b - a
    for df, v in ((0, a), (3, a - d * antic), (7, b + d * over), (10, b)):
        setattr(obj, attr, v)
        obj.keyframe_insert(attr, frame=f0 + df)

def walk(root, foot_l, foot_r, start, end, f0, step_len=0.18, frames_per_step=7,
         lift=0.045, bob=0.015, stance=0.08):
    """Jalan tanpa kaki meluncur. root dan kedua kaki TIDAK saling parent.
    Origin kaki di telapak. Return frame terakhir."""
    start, end = Vector(start), Vector(end)
    path = end - start
    total = path.length
    fwd = path.normalized()
    right = fwd.cross(Vector((0, 0, 1)))
    n = max(1, math.ceil(total / step_len))
    s = total / n
    feet, sides = [foot_l, foot_r], [-stance, stance]
    pos = [0.0, 0.0]
    frame = f0
    for i in range(n + 1):            # +1 = langkah merapatkan kaki
        k = i % 2
        r0, r1 = min(i * s, total), min((i + 1) * s, total)
        p0, p1 = pos[k], min(r1 + s / 2, total)
        for j in range(frames_per_step + 1):
            t = j / frames_per_step
            ease = t * t * (3 - 2 * t)
            up = Vector((0, 0, math.sin(math.pi * t)))
            base = start + fwd * (r0 + (r1 - r0) * t)
            key(root, frame + j, loc=base + up * (bob if r1 > r0 else 0))
            for m in (0, 1):
                along = p0 + (p1 - p0) * ease if m == k else pos[m]
                z = up * lift if m == k and p1 > p0 else Vector()
                key(feet[m], frame + j, loc=start + fwd * along + right * sides[m] + z)
        pos[k] = p1
        frame += frames_per_step
    return frame

def hold_in_hand(prop, hand_grip, prop_grip, f0, f1):
    """Bake prop mengikuti tangan. prop_grip = Empty anak prop di titik pegangan.
    Prop tidak boleh punya parent."""
    scene = bpy.context.scene
    prop.rotation_mode = "XYZ"
    local = prop_grip.matrix_parent_inverse @ prop_grip.matrix_basis
    for f in range(f0, f1 + 1):
        scene.frame_set(f)
        m = hand_grip.matrix_world @ local.inverted()
        loc, rot, _ = m.decompose()
        key(prop, f, loc=loc, rot=rot.to_euler("XYZ", prop.rotation_euler))


if __name__ == "__main__":
    audit()
