# chibi_dialog.py - dua karakter chibi + rig + animasi dialog, untuk Blender 4.5
#
#   blender -b --python chibi_dialog.py                    -> preview_0090.png + chibi_dialog.blend
#   blender -b --python chibi_dialog.py -- --frame 20      -> preview frame lain
#   blender -b --python chibi_dialog.py -- --anim          -> chibi_dialog.mp4
#   tambahkan --cycles bila Eevee gagal (mesin tanpa GPU/display)
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.getcwd()
random.seed(7)

HEAD_C = Vector((0, 0, 1.80))             # pusat kepala
RX, RY, RZ = 0.62, 0.55, 0.60             # radius kepala
MOUTH_Z = -0.25                           # tinggi mulut relatif pusat kepala
SHOULDER = Vector((0.19, 0.0, 1.09))      # sisi +X, sisi lain dicerminkan
ELBOW = Vector((0.43, 0.0, 0.87))
WRIST = Vector((0.59, -0.02, 0.68))


def smooth(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mx(v, s):
    return Vector((v.x * s, v.y, v.z))


def lin(c):
    """Warna sRGB 0-255 -> linear RGBA."""
    f = lambda u: u / 12.92 if u <= 0.04045 else ((u + 0.055) / 1.055) ** 2.4
    return tuple(f(v / 255) for v in c) + (1.0,)


# ---------------------------------------------------------------- material
def material(name, color, rough=0.55, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    return m


def vcol_material(name, rough):
    m = material(name, (255, 255, 255), rough)
    nt = m.node_tree
    a = nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = "col"
    nt.links.new(a.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def shirt_material(name, base, skin, stripe=None):
    """Batas lengan baju dan garis dihitung di shader dari posisi rest, jadi tajam."""
    m = material(name, base, 0.65)
    nt = m.node_tree
    N, L = nt.nodes.new, nt.links.new

    def attr(n):
        a = N("ShaderNodeAttribute")
        a.attribute_name = n
        return a.outputs["Fac"]

    def math_node(op, a, b):
        n = N("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]

    def mix(fac, a, b):
        n = N("ShaderNodeMix")
        n.data_type = "RGBA"
        L(fac, n.inputs[0])
        for sock, v in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, tuple):
                sock.default_value = v
            else:
                L(v, sock)
        return n.outputs[2]

    col = lin(base)
    if stripe:
        wave = math_node("FRACT", math_node("MULTIPLY", attr("restz"), 8.0), 0.0)
        col = mix(math_node("GREATER_THAN", wave, 0.55), col, lin(stripe))
    final = mix(math_node("GREATER_THAN", attr("arm_s"), 0.21), col, lin(skin))
    L(final, nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


# ---------------------------------------------------------------- util mesh
def new_obj(name, verts, faces, mat, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def bridge(faces, a, b):
    n = len(a)
    for i in range(n):
        faces.append((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))


def fan(faces, ring, center):
    n = len(ring)
    for i in range(n):
        faces.append((ring[i], ring[(i + 1) % n], center))


def ellipsoid_data(c, r, seg=32, rings=18, rot=None, flat_bottom=None):
    rot = rot or Matrix.Identity(3)
    verts, faces, loops = [], [], []
    for j in range(1, rings):
        el = -math.pi / 2 + math.pi * j / rings
        loop = []
        for i in range(seg):
            az = 2 * math.pi * i / seg
            p = Vector((r[0] * math.cos(el) * math.cos(az),
                        r[1] * math.cos(el) * math.sin(az),
                        r[2] * math.sin(el)))
            if flat_bottom is not None:
                p.z = max(p.z, flat_bottom)
            loop.append(len(verts))
            verts.append(c + rot @ p)
        loops.append(loop)
    for a, b in zip(loops, loops[1:]):
        bridge(faces, a, b)
    for loop, z in ((loops[0], -r[2]), (loops[-1], r[2])):
        if flat_bottom is not None:
            z = max(z, flat_bottom)
        fan(faces, loop, len(verts))
        verts.append(c + rot @ Vector((0, 0, z)))
    return verts, faces


def ellipsoid(name, c, r, mat, parent=None, **kw):
    v, f = ellipsoid_data(c, r, **kw)
    return new_obj(name, v, f, mat, parent)


def tube_data(pts, radii, seg=24, sub=10):
    """Tabung mulus dengan ujung membulat mengikuti polyline."""
    path, rad = [], []
    for k in range(len(pts) - 1):
        for i in range(sub):
            t = i / sub
            path.append(pts[k].lerp(pts[k + 1], t))
            rad.append(radii[k] * (1 - t) + radii[k + 1] * t)
    path.append(pts[-1].copy())
    rad.append(radii[-1])
    d0 = (path[1] - path[0]).normalized()
    d1 = (path[-1] - path[-2]).normalized()
    head = [(path[0] - d0 * rad[0] * math.sin(a), rad[0] * math.cos(a)) for a in (1.3, 0.9, 0.45)]
    tail = [(path[-1] + d1 * rad[-1] * math.sin(a), rad[-1] * math.cos(a)) for a in (0.45, 0.9, 1.3)]
    full = head + list(zip(path, rad)) + tail
    verts, faces, loops = [], [], []
    u = None
    for i, (p, r) in enumerate(full):
        d = (full[min(i + 1, len(full) - 1)][0] - full[max(i - 1, 0)][0]).normalized()
        if u is None:
            u = d.orthogonal().normalized()
        else:
            u = (u - d * u.dot(d)).normalized()
        w = d.cross(u)
        loop = []
        for s in range(seg):
            a = 2 * math.pi * s / seg
            loop.append(len(verts))
            verts.append(p + (u * math.cos(a) + w * math.sin(a)) * r)
        loops.append(loop)
    for a, b in zip(loops, loops[1:]):
        bridge(faces, a, b)
    for loop, p in ((loops[0], path[0] - d0 * rad[0]), (loops[-1], path[-1] + d1 * rad[-1])):
        fan(faces, loop, len(verts))
        verts.append(p)
    return verts, faces


def remeshed(name, parts, voxel, mat, smooth_iter=4):
    """Lebur beberapa bentuk tertutup menjadi satu permukaan tanpa sambungan."""
    verts, faces = [], []
    for v, f in parts:
        n = len(verts)
        verts += v
        faces += [tuple(i + n for i in q) for q in f]
    ob = new_obj(name, verts, faces, mat)
    r = ob.modifiers.new("remesh", "REMESH")
    r.mode, r.voxel_size = "VOXEL", voxel
    s = ob.modifiers.new("smooth", "SMOOTH")
    s.factor, s.iterations = 0.5, smooth_iter
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return ob


# ---------------------------------------------------------------- permukaan kepala
def puff(dz):
    return 1.0 + 0.055 * math.exp(-((dz + 0.35) / 0.35) ** 2)     # pipi tembam


def head_dir(d, s=1.0):
    k = puff(d.z) * s
    return HEAD_C + Vector((RX * d.x * k, RY * d.y * k, RZ * d.z * s))


def face_pt(x, z, off=0.0):
    """Titik di permukaan wajah (x,z relatif pusat kepala), digeser 'off' ke luar."""
    dz = z / RZ
    k = puff(dz)
    dx = x / (RX * k)
    dy = -math.sqrt(max(0.02, 1 - dx * dx - dz * dz))
    p = HEAD_C + Vector((x, RY * dy * k, z))
    n = Vector((dx / RX, dy / RY, dz / RZ)).normalized()
    return p + n * off


def face_dir(x, z):
    dz = z / RZ
    dx = x / (RX * puff(dz))
    return Vector((dx, -math.sqrt(max(0.02, 1 - dx * dx - dz * dz)), dz)).normalized()


# ---------------------------------------------------------------- kepala + mulut berlubang
def make_head(skin_rgb, parent):
    NP = 128
    axis = face_dir(0, MOUTH_Z)
    e1 = Vector((1, 0, 0))
    e2 = e1.cross(axis).normalized()
    if e2.z < 0:
        e2 = -e2

    def coords(open_):
        a = 0.165 if open_ else 0.14                 # setengah lebar
        up = 0.018 if open_ else 0.005
        dn = 0.155 if open_ else 0.005
        curve = 0.06 if open_ else 0.05              # sudut senyum naik
        phis = [2 * math.pi * i / NP for i in range(NP)]
        lip = []
        for p in phis:
            c, s = math.cos(p), math.sin(p)
            lip.append((a * c, MOUTH_Z + curve * c * c + (up if s >= 0 else dn) * s))
        circ = [(0.27 * math.cos(p), MOUTH_Z + 0.25 * math.sin(p)) for p in phis]
        V = []
        # rongga: dari dasar menuju bibir
        cz = MOUTH_Z + (curve * 0.4 if open_ else curve * 0.5) - (0.05 if open_ else 0)
        for scale, depth in ((0.3, 0.17), (0.6, 0.165), (0.82, 0.14), (0.93, 0.09), (0.98, 0.035)):
            for x, z in lip:
                q = face_pt(x * scale, cz + (z - cz) * scale)
                q.y = face_pt(x, z).y + (depth if open_ else depth * 0.35)
                V.append(q)
        # bibir sampai lingkaran sekitar mulut
        for j in range(13):
            t = (j / 12) ** 1.5
            for (x0, z0), (x1, z1) in zip(lip, circ):
                V.append(face_pt(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
        # sisa kepala sampai kutub belakang
        polar = []
        for x, z in circ:
            d = face_dir(x, z)
            th = math.acos(max(-1, min(1, d.dot(axis))))
            ph = math.atan2(d.dot(e2), d.dot(e1))
            polar.append((th, ph))
        for j in range(1, 56):
            t = j / 56
            for th0, ph in polar:
                th = th0 + (math.pi - th0) * t
                d = axis * math.cos(th) + (e1 * math.cos(ph) + e2 * math.sin(ph)) * math.sin(th)
                V.append(head_dir(d))
        back = head_dir(-axis)
        bottom = Vector((0, 0, 0))
        for v in V[:NP]:
            bottom += v / NP
        bottom.y += 0.004
        return V + [back, bottom]

    closed, opened = coords(False), coords(True)
    nrings = (len(closed) - 2) // NP
    loops = [[r * NP + i for i in range(NP)] for r in range(nrings)]
    faces = []
    for a, b in zip(loops, loops[1:]):
        bridge(faces, a, b)
    n_inner = 5 * NP                       # face dinding rongga
    fan(faces, loops[-1], len(closed) - 2)
    start_bottom = len(faces)
    fan(faces, loops[0], len(closed) - 1)

    skin_m = vcol_material("kulit_wajah", 0.55)
    head = new_obj("kepala", closed, faces, skin_m, parent)
    me = head.data
    me.materials.append(material("rongga_mulut", (70, 16, 22), 0.9))
    for i, p in enumerate(me.polygons):
        if i < n_inner or i >= start_bottom:
            p.material_index = 1

    # blush tipis lewat warna vertex
    col = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    skin, pink = Vector(lin(skin_rgb)), Vector(lin((235, 110, 105)))
    for i, v in enumerate(me.vertices):
        r = v.co - HEAD_C
        w = 0.0
        if r.y < 0:
            for s in (-1, 1):
                w += 0.45 * math.exp(-(((r.x - s * 0.36) / 0.10) ** 2 + ((r.z + 0.17) / 0.07) ** 2))
        col.data[i].color = skin.lerp(pink, min(w, 1.0))

    head.shape_key_add(name="Basis", from_mix=False)
    key = head.shape_key_add(name="MulutBuka", from_mix=False)
    for i, v in enumerate(opened):
        key.data[i].co = v

    # lidah: tersembunyi saat mulut tertutup
    center = face_pt(0, MOUTH_Z - 0.105) + Vector((0, 0.105, 0))
    tongue = ellipsoid("lidah", center, (0.085, 0.055, 0.032),
                       material("lidah", (232, 112, 130), 0.45), parent)
    tongue.shape_key_add(name="Basis", from_mix=False)
    tk = tongue.shape_key_add(name="MulutBuka", from_mix=False)
    hidden = face_pt(0, MOUTH_Z) + Vector((0, 0.20, 0))
    for i, v in enumerate(tongue.data.vertices):
        tk.data[i].co = v.co.copy()
        tongue.data.shape_keys.key_blocks["Basis"].data[i].co = hidden + (v.co - center) * 0.05
        v.co = hidden + (v.co - center) * 0.05
    return head, tongue


# ---------------------------------------------------------------- wajah
def decal(name, cx, cz, a, b, off, mat, parent, lid=None, tilt=0.0, seg=40, rings=6):
    """Elips menempel di permukaan wajah. lid != None -> punya shape key 'Kedip'."""
    def build(blink):
        V = []
        for j in range(rings + 1):
            t = j / rings
            for i in range(seg):
                p = 2 * math.pi * i / seg
                x, z = a * t * math.cos(p), b * t * math.sin(p)
                x, z = (x * math.cos(tilt) - z * math.sin(tilt) + cx,
                        x * math.sin(tilt) + z * math.cos(tilt) + cz)
                o = off + 0.004 * (1 - t * t)
                if blink:
                    z = lid + (z - lid) * 0.04
                    o = -0.03
                V.append(face_pt(x, z, o))
        return V

    V = build(False)
    F = []
    for j in range(rings):
        bridge(F, [j * seg + i for i in range(seg)], [(j + 1) * seg + i for i in range(seg)])
    ob = new_obj(name, V, F, mat, parent)
    if lid is not None:
        ob.shape_key_add(name="Basis", from_mix=False)
        k = ob.shape_key_add(name="Kedip", from_mix=False)
        for i, v in enumerate(build(True)):
            k.data[i].co = v
    return ob


def stroke(name, xz, radius, off, mat, parent):
    pts = [face_pt(x, z, off) for x, z in xz]
    r = [radius * (0.45 if i in (0, len(pts) - 1) else 1.0) for i in range(len(pts))]
    v, f = tube_data(pts, r, seg=12, sub=6)
    return new_obj(name, v, f, mat, parent)


def make_face(parent, M, lashes):
    blinkers = []
    for s in (-1, 1):
        x, z = s * 0.225, 0.015
        lid = z - 0.02
        for args in (
            ("putih", x, z, 0.125, 0.092, 0.004, M["white"]),
            ("iris", x - s * 0.012, z - 0.004, 0.064, 0.074, 0.010, M["iris"]),
            ("pupil", x - s * 0.012, z - 0.006, 0.036, 0.045, 0.016, M["black"]),
            ("kilau", x - s * 0.012 - 0.022, z + 0.027, 0.017, 0.019, 0.022, M["glint"]),
            ("kilau2", x - s * 0.012 + 0.024, z - 0.033, 0.008, 0.008, 0.022, M["glint"]),
        ):
            blinkers.append(decal(*args, parent, lid=lid))
        # garis mata tertutup: tersembunyi di dalam kepala sampai berkedip
        line = [(x - 0.11, lid + 0.012), (x - 0.05, lid - 0.012), (x + 0.05, lid - 0.012),
                (x + 0.11, lid + 0.012)]
        ob = stroke("garis_kedip", line, 0.011, 0.010, M["brow"], parent)
        shown = [v.co.copy() for v in ob.data.vertices]
        for v in ob.data.vertices:
            v.co.y += 0.09
        ob.shape_key_add(name="Basis", from_mix=False)
        k = ob.shape_key_add(name="Kedip", from_mix=False)
        for i, co in enumerate(shown):
            k.data[i].co = co
        blinkers.append(ob)
        if lashes:
            top = [(x - 0.115, z + 0.035), (x - 0.06, z + 0.09), (x + 0.02, z + 0.098),
                   (x + 0.09, z + 0.07), (x + 0.13, z + 0.04)]
            if s < 0:
                top = [(2 * x - px, pz) for px, pz in top]
            ob = stroke("bulu_mata", top, 0.010, 0.014, M["brow"], parent)
            base = [v.co.copy() for v in ob.data.vertices]
            ob.shape_key_add(name="Basis", from_mix=False)
            k = ob.shape_key_add(name="Kedip", from_mix=False)
            for i, co in enumerate(base):
                k.data[i].co = co + Vector((0, 0.09, -0.08))
            blinkers.append(ob)
        stroke("alis", [(s * 0.11, 0.150), (s * 0.20, 0.182), (s * 0.33, 0.160)],
               0.018, 0.010, M["brow"], parent)
    ellipsoid("hidung", face_pt(0, -0.105, 0.012), (0.058, 0.055, 0.050), M["nose"], parent)
    for s in (-1, 1):
        c = HEAD_C + Vector((s * 0.625, 0.03, -0.06))
        ellipsoid("telinga", c, (0.065, 0.055, 0.105), M["skin"], parent)
        ellipsoid("telinga_dalam", c + Vector((s * 0.038, -0.028, 0)), (0.030, 0.032, 0.058),
                  M["nose"], parent)
    return blinkers


# ---------------------------------------------------------------- rambut
def shell(name, grid_fn, nu, nv, closed_u, thick_fn, mat, parent):
    """Cangkang tebal dari dua lapis grid + tepi yang menutup."""
    F, V = [], []
    for layer in (1, 0):
        for j in range(nv + 1):
            for i in range(nu):
                u = i / nu if closed_u else i / (nu - 1)
                V.append(grid_fn(u, j / nv, thick_fn(layer)))
    n = nu * (nv + 1)
    idx = lambda l, j, i: l * n + j * nu + i
    cols = nu if closed_u else nu - 1
    for l in (0, 1):
        for j in range(nv):
            for i in range(cols):
                k = (i + 1) % nu
                F.append((idx(l, j, i), idx(l, j, k), idx(l, j + 1, k), idx(l, j + 1, i)))
    for j in (0, nv):
        for i in range(cols):
            k = (i + 1) % nu
            F.append((idx(0, j, i), idx(0, j, k), idx(1, j, k), idx(1, j, i)))
    if not closed_u:
        for i in (0, nu - 1):
            for j in range(nv):
                F.append((idx(0, j, i), idx(0, j + 1, i), idx(1, j + 1, i), idx(1, j, i)))
    return new_obj(name, V, F, mat, parent)


def make_hair(parent, M, female):
    def hairline(az):
        # az 0 = depan, pi = belakang; hasil = elevasi batas bawah rambut
        a = abs(math.atan2(math.sin(az), math.cos(az)))
        front = 0.50 + 0.10 * math.sin(az) if female else 0.55 + 0.07 * math.sin(2.2 * az)
        side = -0.05 if female else 0.20
        back = -0.55 if female else -0.45
        if a < 1.30:
            return front + (side - front) * smooth(0.55, 1.30, a)
        return side + (back - side) * smooth(1.75, 2.35, a)

    def cap(u, v, s):
        az = 2 * math.pi * u
        lo = hairline(az)
        el = lo + (math.pi / 2 - 0.02 - lo) * v
        d = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
        rim = 0.35 + 0.65 * smooth(0.0, 0.18, v)
        groove = 0.006 * math.sin(az * 26) * math.sin(math.pi * v)
        return head_dir(d, 1.006 + (s - 1.006 + groove) * rim)

    shell("rambut_helm", cap, 160, 32, True,
          lambda l: 1.10 if l else 1.006, M["hair"], parent)
    fan_c = HEAD_C + Vector((0, 0, RZ * 1.075))
    ellipsoid("puncak", fan_c, (0.17, 0.17, 0.045), M["hair"], parent)

    # poni menyapu
    sweep = [(-0.95, 0.55), (-0.45, 0.83), (0.15, 0.82), (0.70, 0.62), (1.10, 0.28)]
    pts = []
    for az, el in sweep:
        d = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
        pts.append(head_dir(d, 1.08))
    v, f = tube_data(pts, [0.03, 0.095, 0.11, 0.085, 0.025], seg=28, sub=12)
    new_obj("poni", v, f, M["hair"], parent)

    if not female:
        return

    def drape(u, v, s):
        az = math.radians(78 + 204 * u)
        flare = 1.02 + 0.10 * math.sin(math.pi * v * 0.8)
        thick = s * (1 - 0.05 * v ** 3)
        wave = 1 + 0.012 * math.sin(u * 60)
        return HEAD_C + Vector((RX * flare * thick * wave * math.sin(az),
                                -RY * flare * thick * wave * math.cos(az),
                                0.08 - 0.72 * v - 0.05 * math.sin(math.pi * u) * v))

    shell("rambut_panjang", drape, 100, 24, False,
          lambda l: 1.14 if l else 1.02, M["hair"], parent)
    # jepit kuning bunga + mutiara
    c = HEAD_C + Vector((-0.60, -0.27, 0.19))
    n = Vector((-0.85, -0.52, 0.10)).normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u)
    for i in range(6):
        a = 2 * math.pi * i / 6
        ellipsoid("jepit", c + (u * math.cos(a) + w * math.sin(a)) * 0.055 + n * 0.035,
                  (0.033, 0.033, 0.033), M["clip"], parent, seg=16, rings=10)
    ellipsoid("mutiara", c + n * 0.07, (0.035, 0.035, 0.035), M["pearl"], parent)


# ---------------------------------------------------------------- rig
BONES = [  # nama, head, tail, parent
    ("root", (0, 0, 0), (0, 0, 0.2), None),
    ("hips", (0, 0, 0.60), (0, 0, 0.85), "root"),
    ("chest", (0, 0, 0.85), (0, 0, 1.18), "hips"),
    ("neck", (0, 0, 1.18), (0, 0, 1.30), "chest"),
    ("head", (0, 0, 1.30), (0, 0, 1.90), "neck"),
]
for s, n in ((1, ".L"), (-1, ".R")):
    BONES += [
        ("upper_arm" + n, mx(SHOULDER, s), mx(ELBOW, s), "chest"),
        ("forearm" + n, mx(ELBOW, s), mx(WRIST, s), "upper_arm" + n),
        ("hand" + n, mx(WRIST, s), mx(WRIST + (WRIST - ELBOW).normalized() * 0.14, s), "forearm" + n),
        ("thigh" + n, (s * 0.14, 0, 0.60), (s * 0.15, -0.01, 0.37), "hips"),
        ("shin" + n, (s * 0.15, -0.01, 0.37), (s * 0.16, 0, 0.13), "thigh" + n),
        ("foot" + n, (s * 0.16, 0, 0.13), (s * 0.16, -0.18, 0.07), "shin" + n),
    ]


def make_armature(name):
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for bn, h, t, p in BONES:
        b = arm.edit_bones.new(bn)
        b.head, b.tail = Vector(h), Vector(t)
        if p:
            b.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def skin_to(ob, rig, weight_fn):
    groups = {}
    for v in ob.data.vertices:
        for bone, w in weight_fn(v.co).items():
            if w > 0.001:
                g = groups.get(bone) or ob.vertex_groups.new(name=bone)
                groups[bone] = g
                g.add([v.index], w, "REPLACE")
    ob.parent = rig
    ob.modifiers.new("armature", "ARMATURE").object = rig


def attach(ob, rig, bone):
    """Objek kaku mengikuti satu tulang (shape key tetap bekerja)."""
    skin_to(ob, rig, lambda co: {bone: 1.0})


def arm_coord(p):
    """(jarak sepanjang lengan, jarak ke sumbu lengan, sisi)"""
    s = 1 if p.x >= 0 else -1
    q = mx(p, s)
    best, base = (0.0, 9.0), 0.0
    for a, b in ((SHOULDER, ELBOW), (ELBOW, WRIST)):
        ab = b - a
        t = min(1.0, max(0.0, (q - a).dot(ab) / ab.length_squared))
        d = (q - a - ab * t).length
        if d < best[1]:
            best = (base + ab.length * t, d)
        base += ab.length
    return best[0], best[1], s


# ---------------------------------------------------------------- badan
def make_body(rig, M, shirt):
    prof = [(0.05, 0.56), (0.20, 0.57), (0.285, 0.66), (0.295, 0.80), (0.265, 0.94),
            (0.245, 1.04), (0.20, 1.12), (0.13, 1.18), (0.06, 1.22)]
    seg = 48
    V, F, loops = [], [], []
    for r, z in prof:
        loops.append([len(V) + i for i in range(seg)])
        V += [Vector((r * math.cos(2 * math.pi * i / seg),
                      r * 0.82 * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)]
    for a, b in zip(loops, loops[1:]):
        bridge(F, a, b)
    for loop, z in ((loops[0], 0.55), (loops[-1], 1.23)):
        fan(F, loop, len(V))
        V.append(Vector((0, 0, z)))
    parts = [(V, F)]
    for s in (-1, 1):
        parts.append(tube_data([mx(p, s) for p in (Vector((0.14, 0, 1.08)), SHOULDER, ELBOW, WRIST)],
                               [0.085, 0.082, 0.062, 0.046]))
    body = remeshed("badan", parts, 0.011, shirt)

    upper_len = (ELBOW - SHOULDER).length

    def arm_weight(co):
        s, d, _ = arm_coord(co)
        return smooth(0.02, 0.14, s) * (1 - smooth(0.085, 0.12, d))

    arm_s = body.data.attributes.new("arm_s", "FLOAT", "POINT")
    restz = body.data.attributes.new("restz", "FLOAT", "POINT")
    for i, v in enumerate(body.data.vertices):
        s, d, _ = arm_coord(v.co)
        arm_s.data[i].value = s if d < 0.11 and abs(v.co.x) > 0.25 else 0.0
        restz.data[i].value = v.co.z

    def weights(co):
        s, _, side = arm_coord(co)
        n = ".L" if side > 0 else ".R"
        a = arm_weight(co)
        f = smooth(upper_len - 0.06, upper_len + 0.06, s)
        c = smooth(0.72, 0.95, co.z)
        return {"upper_arm" + n: a * (1 - f), "forearm" + n: a * f,
                "chest": (1 - a) * c, "hips": (1 - a) * (1 - c)}

    skin_to(body, rig, weights)

    # manset lengan menutup batas baju/kulit
    for s, n in ((1, ".L"), (-1, ".R")):
        d = (ELBOW - SHOULDER).normalized()
        c = SHOULDER + d * 0.21
        u = d.orthogonal().normalized()
        w = d.cross(u)
        ring = [mx(c + (u * math.cos(a) + w * math.sin(a)) * 0.068, s)
                for a in [2 * math.pi * i / 24 for i in range(25)]]
        v, f = tube_data(ring, [0.012] * len(ring), seg=10, sub=2)
        attach(new_obj("manset", v, f, M["trim"]), rig, "upper_arm" + n)
    # kancing
    for z in (0.70, 0.82, 0.94, 1.06):
        r = next(r0 + (r1 - r0) * (z - z0) / (z1 - z0)
                 for (r0, z0), (r1, z1) in zip(prof, prof[1:]) if z0 <= z <= z1)
        attach(ellipsoid("kancing", Vector((0, -r * 0.82 - 0.004, z)), (0.022, 0.012, 0.022),
                         M["button"], seg=16, rings=10), rig, "chest" if z > 0.85 else "hips")


def make_hands(rig, M):
    for s, n in ((1, ".L"), (-1, ".R")):
        d = (WRIST - ELBOW).normalized()                      # arah jari
        side = Vector((0, -1, 0))                             # ke arah ibu jari
        side = (side - d * side.dot(d)).normalized()
        th = d.cross(side).normalized()                       # tebal telapak
        rot = Matrix((side, th, d)).transposed()
        W = WRIST
        parts = [ellipsoid_data(W + d * 0.065, (0.085, 0.043, 0.075), rot=rot)]
        for k, ln in enumerate((0.085, 0.108, 0.100, 0.078)):
            off = 0.063 - 0.043 * k
            a = W + d * 0.095 + side * off
            b = a + (d + side * off * 1.8).normalized() * ln
            parts.append(tube_data([a, b], [0.021, 0.018], seg=14, sub=5))
        a = W + d * 0.035 + side * 0.055
        parts.append(tube_data([a, a + (d * 0.6 + side).normalized() * 0.09],
                               [0.028, 0.021], seg=14, sub=5))
        parts = [([mx(p, s) for p in v], f) for v, f in parts]
        hand = remeshed("tangan" + n, parts, 0.0055, M["skin"], smooth_iter=2)
        attach(hand, rig, "hand" + n)


def make_legs(rig, M):
    parts = [ellipsoid_data(Vector((0, 0, 0.60)), (0.245, 0.20, 0.11))]
    for s in (-1, 1):
        parts.append(tube_data([Vector((s * 0.12, 0, 0.60)), Vector((s * 0.15, -0.01, 0.37)),
                                Vector((s * 0.16, 0, 0.13))], [0.115, 0.09, 0.068]))
    legs = remeshed("celana", parts, 0.012, M["pants"])

    def weights(co):
        n = ".L" if co.x >= 0 else ".R"
        leg = 1 - smooth(0.50, 0.66, co.z)
        low = 1 - smooth(0.31, 0.43, co.z)
        return {"hips": 1 - leg, "thigh" + n: leg * (1 - low), "shin" + n: leg * low}

    skin_to(legs, rig, weights)
    for s, n in ((1, ".L"), (-1, ".R")):
        attach(ellipsoid("sepatu" + n, Vector((s * 0.16, -0.055, 0.075)), (0.115, 0.185, 0.085),
                         M["shoe"], flat_bottom=-0.055), rig, "foot" + n)
        attach(ellipsoid("sol" + n, Vector((s * 0.16, -0.055, 0.022)), (0.12, 0.19, 0.022),
                         M["sole"]), rig, "foot" + n)


# ---------------------------------------------------------------- karakter
def make_character(name, female):
    skin = (232, 171, 128) if female else (204, 138, 94)
    M = {
        "skin": material(name + "_kulit", skin, 0.55),
        "nose": material(name + "_hidung", (222, 146, 112) if female else (188, 116, 80), 0.5),
        "hair": material(name + "_rambut", (30, 19, 24), 0.22),
        "brow": material(name + "_alis", (35, 20, 18), 0.5),
        "white": material(name + "_putihmata", (250, 248, 244), 0.25, 0.12),
        "iris": material(name + "_iris", (112, 62, 30), 0.15),
        "black": material(name + "_pupil", (18, 10, 8), 0.1),
        "glint": material(name + "_kilau", (255, 255, 255), 0.2, 2.0),
        "pants": material(name + "_celana", (48, 42, 70), 0.7),
        "shoe": material(name + "_sepatu", (242, 238, 230), 0.45),
        "sole": material(name + "_sol", (185, 150, 105), 0.6),
        "clip": material(name + "_jepit", (250, 196, 35), 0.3),
        "pearl": material(name + "_mutiara", (245, 242, 235), 0.15),
        "button": material(name + "_kancing", (238, 190, 60), 0.3),
        "trim": material(name + "_manset", (214, 156, 24) if female else (240, 240, 232), 0.6),
    }
    if female:
        shirt = shirt_material(name + "_blus", (226, 166, 28), skin)
    else:
        shirt = shirt_material(name + "_kaos", (34, 132, 82), skin, stripe=(240, 242, 232))
    rig = make_armature(name)

    # bagian kepala dibuat pada ruang karakter lalu diikat ke tulang head
    holder = bpy.data.objects.new(name + "_tmp", None)
    bpy.context.collection.objects.link(holder)
    head, tongue = make_head(skin, holder)
    blinkers = make_face(holder, M, female)
    make_hair(holder, M, female)
    bpy.context.view_layer.update()
    head_parts = [o for o in bpy.context.collection.objects if o.parent == holder]
    for o in head_parts:
        attach(o, rig, "head")
    bpy.data.objects.remove(holder)

    v, f = tube_data([Vector((0, 0, 1.17)), Vector((0, 0, 1.30))], [0.10, 0.10])
    attach(new_obj("leher", v, f, M["skin"]), rig, "neck")
    make_body(rig, M, shirt)
    make_hands(rig, M)
    make_legs(rig, M)
    return {"rig": rig, "mouth": [head, tongue], "eyes": blinkers, "head_parts": head_parts}


# ---------------------------------------------------------------- pose & animasi
def aim(rig, bone, direction):
    """Arahkan tulang ke 'direction' (ruang armature)."""
    pb = rig.pose.bones[bone]
    pb.matrix_basis.identity()
    bpy.context.view_layer.update()
    cur = pb.matrix.copy()
    q = cur.col[1].to_3d().normalized().rotation_difference(direction.normalized())
    M = (q.to_matrix() @ cur.to_3x3()).to_4x4()
    M.translation = cur.translation
    pb.matrix = M
    bpy.context.view_layer.update()


def pose_arm(rig, side, wrist, hand_dir, frame):
    s, n = (1, ".L") if side > 0 else (-1, ".R")
    sh = mx(SHOULDER, s)
    l1, l2 = (ELBOW - SHOULDER).length, (WRIST - ELBOW).length
    to = wrist - sh
    d = min(to.length, (l1 + l2) * 0.995)
    to.normalize()
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    pole = Vector((s * 0.8, 0.1, -0.6))                    # siku ke luar-bawah
    pole = (pole - to * pole.dot(to)).normalized()
    elbow = sh + to * a + pole * h
    aim(rig, "upper_arm" + n, elbow - sh)
    aim(rig, "forearm" + n, sh + to * d - elbow)
    aim(rig, "hand" + n, hand_dir)
    for b in ("upper_arm", "forearm", "hand"):
        pb = rig.pose.bones[b + n]
        pb.rotation_mode = "QUATERNION"
        pb.keyframe_insert("rotation_quaternion", frame=frame)


def key_bone(rig, bone, frame, yaw=0.0, pitch=0.0, roll=0.0):
    pb = rig.pose.bones[bone]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (math.radians(pitch), math.radians(yaw), math.radians(roll))
    pb.keyframe_insert("rotation_euler", frame=frame)


def key_shape(objs, name, frame, value):
    for o in objs:
        k = o.data.shape_keys.key_blocks[name]
        k.value = value
        k.keyframe_insert("value", frame=frame)


def arms(ch, frame, mode):
    for s in (-1, 1):
        if mode == "diam":
            w, h = mx(Vector((0.50, -0.10, 0.70)), s), mx(Vector((0.35, -0.2, -1)), s)
        elif mode == "tawa":                               # di depan dada, jauh dari rambut
            w, h = mx(Vector((0.20, -0.50, 1.10)), s), mx(Vector((-0.3, -0.15, 1)), s)
        else:                                              # "bicara": gestur satu tangan
            if s > 0:
                w, h = Vector((0.45, -0.42, 0.96)), Vector((0.3, -0.8, 0.4))
            else:
                w, h = Vector((-0.50, -0.10, 0.70)), Vector((-0.35, -0.2, -1))
        pose_arm(ch["rig"], s, w, h, frame)


def talk(ch, start, end):
    f = start
    opened = True
    while f < end:
        key_shape(ch["mouth"], "MulutBuka", f, random.uniform(0.55, 1.0) if opened else 0.08)
        opened = not opened
        f += random.choice((3, 3, 4))
    key_shape(ch["mouth"], "MulutBuka", end, 0.0)


def animate(man, woman):
    for ch, sign, speaks in ((man, 1, (8, 52)), (woman, -1, (58, 82))):
        rig = ch["rig"]
        for f, yaw in ((1, 4), (20, 24), (110, 24), (132, 6), (144, 4)):
            key_bone(rig, "head", f, yaw=sign * yaw)
        key_shape(ch["mouth"], "MulutBuka", 1, 0.0)
        talk(ch, *speaks)
        for f in ((28, 70, 130) if sign > 0 else (40, 90, 138)):
            for df, val in ((-3, 0), (0, 1), (1, 1), (4, 0)):
                key_shape(ch["eyes"], "Kedip", f + df, val)
    for f, mode in ((1, "diam"), (10, "diam"), (20, "bicara"), (48, "bicara"), (60, "diam"),
                    (84, "diam"), (94, "tawa"), (120, "tawa"), (134, "diam")):
        arms(man, f, mode)
    for f, mode in ((1, "diam"), (56, "diam"), (66, "bicara"), (80, "bicara"), (92, "tawa"),
                    (122, "tawa"), (136, "diam")):
        arms(woman, f, mode)
    # tertawa: mulut lebar + badan berguncang
    for ch in (man, woman):
        key_shape(ch["mouth"], "MulutBuka", 88, 0.0)
        for i, f in enumerate(range(94, 122, 4)):
            key_shape(ch["mouth"], "MulutBuka", f, 1.0 if i % 2 == 0 else 0.7)
            key_bone(ch["rig"], "chest", f, pitch=-3 if i % 2 == 0 else 1)
        key_shape(ch["mouth"], "MulutBuka", 128, 0.0)
        for f in (1, 88, 128):
            key_bone(ch["rig"], "chest", f)


# ---------------------------------------------------------------- scene
def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def setup_scene():
    sc = bpy.context.scene
    floor = material("lantai", (176, 110, 90), 0.9)
    wall = material("dinding", (150, 60, 62), 0.9)
    new_obj("lantai", [(-8, -8, 0), (8, -8, 0), (8, 3, 0), (-8, 3, 0)], [(0, 1, 2, 3)], floor)
    new_obj("dinding", [(-8, 2.2, 0), (8, 2.2, 0), (8, 2.2, 9), (-8, 2.2, 9)], [(0, 1, 2, 3)], wall)

    cam = bpy.data.cameras.new("kamera")
    cam.lens, cam.sensor_fit, cam.sensor_height = 85, "VERTICAL", 36
    co = bpy.data.objects.new("kamera", cam)
    sc.collection.objects.link(co)
    co.location = (0, -12.2, 2.0)
    look_at(co, (0, 0, 1.32))
    sc.camera = co

    for name, loc, energy, color, angle in (
            ("key", (-3, -5, 6), 2.6, (1.0, 0.93, 0.85), 20),
            ("fill", (4, -4, 2), 0.8, (0.80, 0.86, 1.0), 40),
            ("rim", (2, 1.5, 4), 1.8, (1.0, 0.80, 0.65), 10)):
        li = bpy.data.lights.new(name, "SUN")
        li.energy, li.color, li.angle = energy, color, math.radians(angle)
        o = bpy.data.objects.new(name, li)
        sc.collection.objects.link(o)
        o.location = loc
        look_at(o, (0, 0, 1.2))

    w = bpy.data.worlds.new("dunia")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.75, 0.72, 0.78, 1)
    bg.inputs["Strength"].default_value = 0.45
    sc.world = w

    if "--cycles" in ARGS:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 48
        sc.cycles.use_denoising = True
    else:
        ids = [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items]
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in ids else "BLENDER_EEVEE"
        sc.eevee.taa_render_samples = 48
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, 144
    sc.view_settings.view_transform = "Standard"


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    setup_scene()
    man = make_character("pria", female=False)
    woman = make_character("wanita", female=True)
    for ch, x, yaw in ((man, -0.70, 18), (woman, 0.70, -18)):
        ch["rig"].location.x = x
        ch["rig"].rotation_euler.z = math.radians(yaw)
    animate(man, woman)

    sc = bpy.context.scene
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "chibi_dialog.blend"))
    if "--anim" in ARGS:
        sc.render.image_settings.file_format = "FFMPEG"
        sc.render.ffmpeg.format = "MPEG4"
        sc.render.ffmpeg.codec = "H264"
        sc.render.ffmpeg.constant_rate_factor = "HIGH"
        sc.render.filepath = os.path.join(OUT, "chibi_dialog.mp4")
        bpy.ops.render.render(animation=True)
    else:
        frame = int(ARGS[ARGS.index("--frame") + 1]) if "--frame" in ARGS else 90
        sc.frame_set(frame)
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.join(OUT, "preview_%04d.png" % frame)
        bpy.ops.render.render(write_still=True)
    print("SELESAI:", sc.render.filepath)


main()
