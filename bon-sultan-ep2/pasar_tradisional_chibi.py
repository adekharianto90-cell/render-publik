"""
PASAR TRADISIONAL CHIBI - prosedural penuh, Blender 4.5 LTS, Eevee, 720x1280.

Contoh (argumen skrip ditulis SETELAH tanda --):
  blender -b -P pasar_tradisional_chibi.py -- --mode pagi  --render pagi.png
  blender -b -P pasar_tradisional_chibi.py -- --mode subuh --render subuh.png --kamera CAM_PEDAGANG
  blender -b -P pasar_tradisional_chibi.py -- --mode subuh --animasi frames/f_ --blend pasar.blend
  opsi lain: --cek (periksa melayang/tembus)  --dummy (tampilkan boneka 1,1 m)  --sample 32
"""
import bpy, bmesh, math, random, sys, argparse
from math import sin, cos, pi, radians, sqrt
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--mode", choices=["pagi", "subuh"], default="pagi")
ap.add_argument("--kamera", default="CAM_DIALOG")
ap.add_argument("--render")
ap.add_argument("--animasi")
ap.add_argument("--blend")
ap.add_argument("--cek", action="store_true")
ap.add_argument("--dummy", action="store_true")
ap.add_argument("--sample", type=int, default=32)
ARG = ap.parse_args(argv)
random.seed(12)

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene

# ---------------------------------------------------------------- material
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)

_MATS = {}
def mat(warna, rough=0.75, emis=0.0, metal=0.0):
    key = (warna, rough, emis, metal)
    if key not in _MATS:
        m = bpy.data.materials.new(f"M_{warna[1:]}_{len(_MATS)}")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = srgb(warna)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emis:
            b.inputs["Emission Color"].default_value = srgb(warna)
            b.inputs["Emission Strength"].default_value = emis
        _MATS[key] = m
    return _MATS[key]

SUBUH = ARG.mode == "subuh"
KAYU, KAYU_T, KAYU_M = "#B9804A", "#8A5A32", "#D6A56B"
LAMPU = mat("#FFC56E", 0.4, 9.0 if SUBUH else 0.0)

# ---------------------------------------------------------------- koleksi
def koleksi(nama):
    c = bpy.data.collections.new(nama)
    SC.collection.children.link(c)
    return c
K_LINGK, K_KIOS, K_DAGANG, K_PERABOT, K_LAMPU, K_TITIK = [koleksi(n) for n in
    ("Lingkungan", "Kios", "Dagangan", "Perabot", "Lampu", "Titik_Karakter")]

# ---------------------------------------------------------------- pembangun mesh
class M:
    def __init__(s):
        s.v, s.f, s.m, s.s, s.mats = [], [], [], [], []

    def _add(s, verts, faces, m, smooth=False):
        if m not in s.mats:
            s.mats.append(m)
        k, n = s.mats.index(m), len(s.v)
        s.v.extend(Vector(p) for p in verts)
        for f in faces:
            s.f.append([i + n for i in f]); s.m.append(k); s.s.append(smooth)

    def box(s, c, size, m, rot=(0, 0, 0)):
        R = Euler(rot).to_matrix(); c = Vector(c); hx, hy, hz = [d / 2 for d in size]
        v = [c + R @ Vector((x, y, z)) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
        s._add(v, [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], m)

    def tube(s, pts, radii, m, seg=8, cap=True, smooth=True):
        """pipa mengikuti titik-titik; radius per titik"""
        pts = [Vector(p) for p in pts]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(pts)
        v, f, ref = [], [], None
        for i, p in enumerate(pts):
            t = (pts[min(i+1, len(pts)-1)] - pts[max(i-1, 0)]).normalized()
            if ref is None:
                ref = t.orthogonal().normalized()
            ref = (ref - t * ref.dot(t)).normalized()
            b = t.cross(ref)
            for j in range(seg):
                a = 2 * pi * j / seg
                v.append(p + (ref * cos(a) + b * sin(a)) * radii[i])
        for i in range(len(pts) - 1):
            for j in range(seg):
                a, b2 = i*seg + j, i*seg + (j+1) % seg
                f.append((a, b2, b2 + seg, a + seg))
        s._add(v, f, m, smooth)
        if cap:
            s._add(v[:seg], [tuple(range(seg))[::-1]], m)
            s._add(v[-seg:], [tuple(range(seg))], m)

    def cyl(s, p1, p2, r1, m, r2=None, seg=10, smooth=True):
        s.tube([p1, p2], [r1, r1 if r2 is None else r2], m, seg, True, smooth)

    def lathe(s, profile, m, seg=14, at=(0, 0, 0), sc=(1, 1, 1), rot=(0, 0, 0), smooth=True):
        """profile = [(radius, z), ...] dari bawah ke atas"""
        R = Euler(rot).to_matrix(); at = Vector(at)
        v, f = [], []
        for r, z in profile:
            for j in range(seg):
                a = 2 * pi * j / seg
                v.append(at + R @ Vector((r*cos(a)*sc[0], r*sin(a)*sc[1], z*sc[2])))
        for i in range(len(profile) - 1):
            for j in range(seg):
                a, b = i*seg + j, i*seg + (j+1) % seg
                f.append((a, b, b + seg, a + seg))
        s._add(v, f, m, smooth)

    def ball(s, c, r, m, sc=(1, 1, 1), seg=14, ring=8, rot=(0, 0, 0)):
        prof = [(max(sin(pi*i/ring), 0.02) * r, -cos(pi*i/ring) * r) for i in range(ring+1)]
        s.lathe(prof, m, seg, c, sc, rot)

    def leaf(s, p, q, lebar, m, naik=(0, 0, 1)):
        p, q = Vector(p), Vector(q); d = q - p
        side = d.cross(Vector(naik)).normalized() * lebar / 2
        n = side.cross(d).normalized() * 0.002
        base = [p, p + d*0.45 + side, q, p + d*0.45 - side]
        v = [x + n for x in base] + [x - n for x in base]
        s._add(v, [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)], m)

    def torus(s, c, R, r, m, n=24, seg=8, sc=(1, 1, 1)):
        c = Vector(c)
        pts = [c + Vector((R*cos(2*pi*i/n)*sc[0], R*sin(2*pi*i/n)*sc[1], 0)) for i in range(n+1)]
        s.tube(pts, r, m, seg, False)

    def text(s, teks, tinggi, pos, m, rot=(pi/2, 0, 0), lebar_maks=None, tebal=0.0015):
        """tulisan 3D memakai font bawaan Blender (tanpa file luar)"""
        cu = bpy.data.curves.new("t", "FONT")
        cu.body, cu.size, cu.extrude = teks, tinggi, tebal
        cu.align_x, cu.align_y = "CENTER", "CENTER"
        ob = bpy.data.objects.new("t", cu)
        SC.collection.objects.link(ob)
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        w = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices)
        k = min(1.0, lebar_maks / w) if lebar_maks else 1.0
        R = Euler(rot).to_matrix()
        s._add([Vector(pos) + R @ Vector((v.co.x*k, v.co.y*k, v.co.z)) for v in me.vertices],
               [list(p.vertices) for p in me.polygons], m)
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)

    def mesh(s, nama, alas=False):
        if alas:   # pusat XY di titik asal, bagian terbawah di z=0
            lo = [min(p[i] for p in s.v) for i in range(3)]
            hi = [max(p[i] for p in s.v) for i in range(3)]
            off = Vector(((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2]))
            s.v = [p - off for p in s.v]
        me = bpy.data.meshes.new(nama)
        me.from_pydata(s.v, [], s.f)
        for m in s.mats:
            me.materials.append(m)
        for p, k, sm in zip(me.polygons, s.m, s.s):
            p.material_index, p.use_smooth = k, sm
        me.update()
        return me

def objek(nama, me, col, loc=(0, 0, 0), rz=0.0):
    if isinstance(me, M):
        me = me.mesh(nama)
    o = bpy.data.objects.new(nama, me)
    o.location, o.rotation_euler = loc, (0, 0, rz)
    col.objects.link(o)
    return o

# ---------------------------------------------------------------- "gravitasi": letakkan benda
def bvh_dunia(o, mw=None):
    mw = mw or Matrix.LocRotScale(o.location, o.rotation_euler, o.scale)
    v = [mw @ p.co for p in o.data.vertices]
    return BVHTree.FromPolygons(v, [list(p.vertices) for p in o.data.polygons]), v

def aabb(v):
    return ([min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)])

def jatuhkan(nama, me, x, y, z_lantai, penopang, rz=0.0, col=None):
    """Turunkan benda sampai menyentuh penopang (tanpa menembus). penopang = daftar (bvh, lo, hi)."""
    o = objek(nama, me, col or K_DAGANG, (x, y, 0), rz)
    _, v = bvh_dunia(o)
    lo, hi = aabb(v)
    dekat = [s for s in penopang if all(s[1][i] < hi[i] and s[2][i] > lo[i] for i in (0, 1))]
    faces = [list(p.vertices) for p in me.polygons]
    def kena(z):
        t = BVHTree.FromPolygons([p + Vector((0, 0, z)) for p in v], faces)
        return any(t.overlap(s[0]) for s in dekat)
    z = min(max([s[2][2] for s in dekat] + [z_lantai]), z_lantai + .45) - lo[2] + 0.004   # di bawah atap
    bawah = z_lantai - lo[2] + 0.001
    while z - 0.006 > bawah and not kena(z - 0.006):
        z -= 0.006
    a, b = max(z - 0.006, bawah), z
    if not kena(a):
        z = a
    else:
        for _ in range(5):
            c = (a + b) / 2
            a, b = (c, b) if kena(c) else (a, c)
        z = b
    o.location.z = z
    t, v2 = bvh_dunia(o)
    l2, h2 = aabb(v2)
    penopang.append((t, l2, h2))
    return o

def penopang_dari(*objs):
    out = []
    for o in objs:
        t, v = bvh_dunia(o)
        out.append((t, *aabb(v)))
    return out

# ================================================================ DAGANGAN
def p_cabai():
    b = M(); pts = [(t*0.13, 0.022*t*t, 0.0) for t in (0, .25, .5, .75, 1)]
    b.tube(pts, [0.017, 0.018, 0.014, 0.009, 0.002], mat("#D62718", .35), 8)
    b.lathe([(0.019, -0.006), (0.012, 0.005), (0.004, 0.009)], mat("#3E8E2F"), 8, (-0.001, 0, 0), rot=(0, -pi/2, 0))
    b.tube([(-0.006, 0, 0), (-0.028, 0, 0.004), (-0.038, 0, 0.012)], 0.0035, mat("#3E8E2F"), 6)
    return b.mesh("cabai_merah", True)

def p_tomat():
    b = M()
    b.ball((0, 0, 0), 0.05, mat("#E8402A", .3), (1, 1, .82), 16, 10)
    for i in range(5):
        a = i*2*pi/5
        b.leaf((0, 0, 0.042), (0.03*cos(a), 0.03*sin(a), 0.038), 0.012, mat("#3C8A2E"))
    b.cyl((0, 0, 0.040), (0.004, 0, 0.057), 0.004, mat("#3C8A2E"))
    return b.mesh("tomat", True)

def p_wortel():
    b = M()
    b.tube([(0,0,0), (.02,0,0), (.07,0,0), (.14,0,0), (.19,0,0)], [.018, .028, .023, .014, .004], mat("#F57F17", .55), 10)
    for x in (.05, .09, .13):
        r = .028 - (x-.02)*.11
        b.tube([(x, -r*.7, r*.72), (x, 0, r*1.0), (x, r*.7, r*.72)], 0.0015, mat("#C9620A"), 4)
    for dy, dz in ((-.028, .016), (0, .026), (.03, .012)):
        b.tube([(0.003, 0, 0), (-.035, dy*.6, dz*.6), (-.075, dy, dz)], [.005, .004, .002], mat("#4C9A34"), 6)
        for t in (.5, .75, .97):
            p = Vector((-.075*t, dy*t, dz*t))
            b.leaf(p, p + Vector((-.022, .018, .006)), .012, mat("#5DAF3C"))
            b.leaf(p, p + Vector((-.022, -.018, .004)), .012, mat("#5DAF3C"))
    return b.mesh("wortel", True)

def p_kangkung():
    b = M(); batang, daun = mat("#9CCB62"), mat("#2F8B36")
    for i in range(11):
        y, z = random.uniform(-.022, .022), random.uniform(-.015, .018)
        ujung = Vector((.20 + random.uniform(-.02, .03), y*3.6, z*1.8 + .01))
        b.tube([(-.09, y, z), (.02, y*.8, z*.8), ujung], 0.005, batang, 6)
        for p, q in ((ujung - Vector((.01, 0, 0)), ujung + Vector((.085, y*.8, .008))),
                     (ujung - Vector((.07, y, 0)), ujung - Vector((.01, -.04 if y < 0 else .04, -.012)))):
            b.leaf(p, q, 0.032, daun)
    b.tube([(.0, .032*cos(a*pi/8), .028*sin(a*pi/8)) for a in range(17)], 0.006, mat("#E8D44D"), 6, False)
    return b.mesh("ikat_kangkung", True)

def p_bawang(warna, nama, r):
    b = M()
    b.lathe([(.15*r, -.8*r), (.7*r, -.65*r), (r, -.1*r), (.85*r, .45*r), (.42*r, .85*r), (.14*r, 1.2*r), (.03*r, 1.5*r)],
            mat(warna, .45), 14)
    for i in range(6):
        a = i*pi/3
        b.tube([(0, 0, -.8*r), (.22*r*cos(a), .22*r*sin(a), -.98*r)], 0.0016, mat("#CDB78A"), 4)
    return b.mesh(nama, True)

def p_pisang():
    b = M(); kulit, tua = mat("#FFD23A", .45), mat("#6B4A1F")
    for i in range(5):
        a = (i - 2) * 0.27
        d = Vector((cos(a), sin(a), 0))
        pts = [d*.015 + Vector((0, 0, .05)), d*.07 + Vector((0, 0, .018)), d*.13 + Vector((0, 0, .016)),
               d*.18 + Vector((0, 0, .045)), d*.20 + Vector((0, 0, .075))]
        b.tube(pts, [.012, .022, .023, .015, .006], kulit, 6, True, False)
        b.ball(pts[-1], .008, tua, seg=8, ring=5)
    b.tube([(.02, 0, .052), (-.012, 0, .066), (-.028, 0, .088)], [.022, .017, .013], mat("#8FA83A"), 8)
    return b.mesh("sisir_pisang", True)

def p_jeruk():
    b = M()
    b.ball((0, 0, 0), .052, mat("#FF9514", .5), (1, 1, .93), 16, 10)
    b.cyl((0, 0, .046), (0, 0, .057), .006, mat("#5A7D2A"))
    b.leaf((0, 0, .053), (.032, .012, .056), .022, mat("#3E8E2F"))
    return b.mesh("jeruk", True)

def p_mangga():
    b = M()
    b.lathe([(.006, -.075), (.038, -.058), (.055, -.02), (.052, .02), (.038, .055), (.018, .072), (.004, .076)],
            mat("#8FBF2F", .45), 14, rot=(0, pi/2, 0), sc=(.82, 1, 1))
    b.ball((-.01, 0, .016), .033, mat("#F6B324", .45), (1.35, 1.1, .75))
    b.cyl((-.072, 0, 0), (-.09, 0, .008), .005, mat("#6B4A1F"))
    return b.mesh("mangga", True)

def p_semangka():
    b = M(); R = (.15, .115, .115)
    seg, ring = 24, 12
    for j in range(seg):                      # juring belang hijau tua / muda
        m = mat("#1F6B2C", .4) if j % 3 == 0 else mat("#62A83F", .4)
        v = []
        for i in range(ring+1):
            t = pi*i/ring
            for jj in (j, j+1):
                a = 2*pi*jj/seg; s = max(sin(t), .02)
                v.append((-cos(t)*R[0], s*cos(a)*R[1], s*sin(a)*R[2]))
        b._add(v, [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(ring)], m, True)
    b.cyl((R[0]-.002, 0, 0), (R[0]+.022, 0, .006), .006, mat("#8A7A3A"))
    return b.mesh("semangka", True)

def p_irisan_semangka():
    b = M(); n = 12
    def lapis(r0, r1, m, th):
        v = []
        for i in range(n+1):
            a = pi + pi*i/n
            for r in (r0, r1):
                for y in (-th, th):
                    v.append((r*cos(a), y, r*sin(a)))
        f = []
        for i in range(n):
            k = 4*i
            f += [(k, k+4, k+6, k+2), (k+1, k+3, k+7, k+5), (k+2, k+6, k+7, k+3), (k, k+1, k+5, k+4)]
        f += [(0, 2, 3, 1), (4*n, 4*n+1, 4*n+3, 4*n+2)]
        b._add(v, f, m)
    lapis(.005, .105, mat("#F0323C", .4), .028)
    lapis(.105, .119, mat("#EAF3C8"), .028)
    lapis(.119, .132, mat("#1F6B2C"), .028)
    for r, a in ((.06, 1.25), (.075, 1.45), (.055, 1.6), (.078, 1.75), (.07, 1.32), (.04, 1.45)):
        for y in (-.029, .029):
            b.ball((r*cos(a*pi), y, r*sin(a*pi)), .006, mat("#2B1712"), (.7, .35, 1.3), 6, 4)
    return b.mesh("irisan_semangka", True)

def p_ayam():
    b = M(); kulit = mat("#F3CFA0", .45); ujung = mat("#E3AD7C", .5)
    b.ball((0, 0, 0), .072, kulit, (1.45, 1, .82), 18, 10)
    b.ball((.055, 0, .022), .052, kulit, (1.2, 1.15, .8))                   # dada
    for s in (-1, 1):
        b.tube([(-.055, s*.045, -.005), (-.095, s*.062, .028), (-.14, s*.035, .05)], [.036, .027, .009], kulit, 10)
        b.ball((-.145, s*.032, .053), .012, mat("#F6E7D2"), seg=8, ring=5)  # tulang paha
        b.tube([(.045, s*.062, .012), (.005, s*.092, .002), (-.045, s*.078, -.01)], [.022, .017, .008], ujung, 8)
    b.ball((.108, 0, .0), .022, ujung, (1.1, 1, .9), 10, 6)                  # pangkal leher
    return b.mesh("ayam_potong", True)

def p_ikan(badan, punggung, nama):
    b = M(); mb, mp = mat(badan, .25, metal=.35), mat(punggung, .3, metal=.25)
    prof = [(.006, -.11), (.018, -.085), (.038, -.035), (.042, .02), (.034, .065), (.018, .098), (.003, .112)]
    b.lathe(prof, mb, 14, rot=(0, pi/2, 0), sc=(.48, 1, 1))           # badan pipih, rebah di lapak
    b.tube([(-.07, .018, .012), (0, .029, .015), (.07, .02, .012)], [.004, .009, .004], mp, 6)
    for s in (-1, 1):
        b.leaf((-.10, 0, 0), (-.165, s*.042, 0), .032, mp)            # ekor bercabang
    b.leaf((-.01, .036, 0), (-.06, .068, 0), .030, mp)                 # sirip punggung
    b.leaf((.02, -.032, 0), (-.02, -.058, 0), .022, mp)
    b.ball((.075, .009, .017), .010, mat("#F2F2EA", .2), seg=10, ring=6)
    b.ball((.075, .009, .026), .0055, mat("#14161A", .1), seg=8, ring=5)
    b.tube([(.052, -.026, .014), (.043, 0, .021), (.052, .024, .014)], .0022, mp, 5)   # insang
    return b.mesh(nama, True)

# ---------------- kemasan (bentuk & warna khas kategorinya, merek fiktif)
def p_mie():
    # referensi Google kita (produk-referensi/): bungkus bantal merah-putih,
    # pita hijau, tulisan kuning besar MI GORENG, foto mie + telur ceplok
    b = M(); merah, kuning, putih, hijau = mat("#D9231E", .3), mat("#FFD400", .3), mat("#FFFFFF", .4), mat("#1F9D4D", .35)
    b.box((0, 0, 0), (.15, .11, .035), merah)
    for s in (-1, 1):                                   # segel press atas-bawah
        for i in range(9):
            b.box((s*.0815, -.048 + i*.012, 0), (.015, .0095, .006), mat("#C8CCD2", .25, metal=.6))
    b.box((-.038, 0, .0185), (.07, .104, .002), putih)  # panel putih kiri
    b.box((.045, .038, .0185), (.052, .026, .002), hijau)  # pita hijau
    b.text("MI INSTAN", .009, (.045, .038, .021), putih, (0, 0, 0), .046)
    b.ball((.038, -.012, .0185), .03, kuning, (1.25, .95, .12), 16, 6)   # foto mie
    for i in range(5):
        b.tube([(.012 + i*.011, -.032, .0235), (.02 + i*.011, -.012, .0245), (.012 + i*.011, .008, .0235)], .0022, mat("#E8A317"), 5)
    b.ball((.058, -.038, .021), .013, putih, (1, 1, .25), 12, 6)         # telur ceplok
    b.ball((.058, -.038, .024), .006, mat("#F59E0B"), (1, 1, .3), 10, 5)
    b.text("MI", .026, (-.038, .026, .021), kuning, (0, 0, 0), .055)
    b.text("GORENG", .02, (-.038, -.014, .021), kuning, (0, 0, 0), .062)
    return b.mesh("kemasan_mie_goreng", True)

def p_mie_kuah():
    # referensi Google kita: hijau-kuning, pita merah atas, MI KUAH merah
    b = M(); hijau, kuning, merah, putih = mat("#1F9D4D", .3), mat("#FFD400", .3), mat("#D9231E", .3), mat("#FFFFFF", .4)
    b.box((0, 0, 0), (.15, .11, .035), hijau)
    for s in (-1, 1):
        for i in range(9):
            b.box((s*.0815, -.048 + i*.012, 0), (.015, .0095, .006), mat("#C8CCD2", .25, metal=.6))
    b.box((0, .04, .0185), (.146, .026, .002), merah)   # pita merah atas
    b.box((-.038, -.012, .0185), (.07, .076, .002), kuning)  # panel kuning
    b.ball((.04, -.014, .0185), .03, putih, (1.25, .95, .12), 16, 6)     # mangkuk kuah
    b.ball((.04, -.014, .021), .024, mat("#F2C14E"), (1.25, .95, .1), 16, 6)
    b.ball((.062, -.04, .021), .011, mat("#8ED94F"), (1, 1, .25), 10, 5) # jeruk nipis
    b.text("MI", .026, (-.038, .008, .021), merah, (0, 0, 0), .055)
    b.text("KUAH", .02, (-.038, -.03, .021), merah, (0, 0, 0), .062)
    return b.mesh("kemasan_mie_kuah", True)

def p_sabun():
    b = M(); hijau, putih = mat("#12A37A", .35), mat("#FFFFFF", .35)
    b.box((0, 0, 0), (.095, .06, .034), hijau)
    b.box((0, 0, .0175), (.085, .048, .001), putih)
    b.cyl((.032, .038, .012), (.032, .038, .03), .009, mat("#FFD400", .35))  # tutup pouch kuning
    b.ball((.026, 0, .018), .012, mat("#8ED8F0", .2), (1, 1, .15), 10, 5)
    b.text("SABUN\nMANDI", .012, (-.012, 0, .0195), mat("#0B6E54"), (0, 0, 0), .05)
    b.text("SABUN MANDI", .013, (0, -.0312, 0), putih, (pi/2, 0, 0), .085)
    return b.mesh("kotak_sabun", True)

def p_kecap():
    b = M(); isi = mat("#1C0D08", .12)
    b.lathe([(.002, 0), (.032, 0), (.034, .01), (.034, .125), (.028, .15), (.014, .172), (.013, .205), (.015, .209)], isi, 18)
    b.lathe([(.0345, .035), (.0345, .112)], mat("#F4C20D", .5), 18)
    b.lathe([(.0348, .035), (.0348, .048)], mat("#1F7A3A", .5), 18)
    b.lathe([(.016, .206), (.016, .228), (.001, .229)], mat("#D8211B", .35), 14)
    b.text("KECAP\nMANIS", .0135, (0, -.0368, .083), mat("#8B1A10"), lebar_maks=.043)
    return b.mesh("botol_kecap_manis", True)

def p_renteng(n=7, susu=False):
    """renteng kopi sachet; titik asal di gantungan atas, menjuntai ke -Z.
    Referensi Google kita: kopi hitam foil hitam-merah pita krem KOPI putih;
    kopi susu cokelat tua + emas atas-bawah, KOPI/SUSU kuning, foto cangkir."""
    b = M()
    b.tube([(0, 0, 0), (0, 0, -.03)], .003, mat("#444444"), 6)
    for i in range(n):
        z = -.03 - .047 - i*.096
        if susu:
            b.box((0, 0, z), (.066, .008, .09), mat("#4A2414", .25))
            b.box((0, 0, z + .041), (.066, .009, .008), mat("#C9A35A", .25, metal=.6))
            b.box((0, 0, z - .041), (.066, .009, .008), mat("#C9A35A", .25, metal=.6))
            b.text("KOPI", .016, (0, -.0062, z + .018), mat("#FFD400"), lebar_maks=.052)
            b.text("SUSU", .016, (0, -.0062, z - .002), mat("#FFFFFF"), lebar_maks=.052)
        else:
            b.box((0, 0, z), (.066, .008, .09), mat("#17110E", .25))
            b.box((0, 0, z + .0465), (.066, .002, .004), mat("#C62821", .3))   # segel merah
            b.box((0, -.0047, z + .026), (.064, .001, .02), mat("#F3E5C3", .4))  # pita krem
            b.text("KOPI", .017, (0, -.0062, z + .002), mat("#FFFFFF"), lebar_maks=.052)
            b.text("HITAM", .009, (0, -.0062, z - .016), mat("#F1C75B"), lebar_maks=.05)
        b.ball((0, -.0045, z - .032), .012, mat("#F5EBDD"), (1, .15, .7), 10, 6)  # cangkir
    return b.mesh("renteng_kopi_susu" if susu else "renteng_kopi_sachet")

# ================================================================ PERABOT
def wadah(nama, w, d, h=0.05, warna=KAYU_M):
    b = M(); m, t = mat(warna), 0.012
    b.box((0, 0, t/2), (w, d, t), mat(KAYU))
    for s in (-1, 1):
        b.box((s*(w/2 - t/2), 0, t + h/2), (t, d, h), m)
        b.box((0, s*(d/2 - t/2), t + h/2), (w - 2*t, t, h), m)
    return b.mesh(nama)

def p_keranjang(isi=None, r=.17, h=.2):
    b = M(); rotan, tua = mat("#C9974F"), mat("#9A6B33")
    b.lathe([(.001, 0), (r*.72, 0), (r*.72, .012), (.001, .012)], tua, 24, smooth=False)
    for i in range(7):                                   # anyaman melingkar
        z = .012 + i*(h-.02)/7
        b.torus((0, 0, z + .01), r*(.74 + .26*i/7), .012, rotan if i % 2 else tua, 28, 6)
    for i in range(16):
        a = 2*pi*i/16
        b.tube([(r*.73*cos(a), r*.73*sin(a), .006), (r*cos(a), r*sin(a), h)], .007, tua, 6)
    b.torus((0, 0, h), r, .017, tua, 28, 8)
    for s in (-1, 1):
        b.tube([(s*r, -.06, h), (s*(r+.045), 0, h+.055), (s*r, .06, h)], .011, tua, 8)
    return b.mesh("keranjang")

def p_karung(isi="#F7F3E6", label=True):
    b = M(); goni = mat("#E9DFC3", .9)
    b.lathe([(.001, 0), (.15, 0), (.175, .08), (.17, .22), (.145, .3), (.15, .34)], goni, 18)
    b.torus((0, 0, .34), .147, .022, mat("#D5C79F"), 24, 8)
    b.lathe([(.145, .315), (.11, .345), (.05, .362), (.001, .368)], mat(isi), 18)
    for i in range(60):
        a, rr = random.random()*2*pi, sqrt(random.random())*.115
        b.ball((rr*cos(a), rr*sin(a), .368 - rr*.2), .008, mat(isi), (1.6, .8, .7), 6, 4, (0, 0, random.random()*3))
    if label:
        b.box((0, -.176, .15), (.15, .006, .09), mat("#D9372B"))
        b.text("BERAS\n5 kg", .03, (0, -.181, .15), mat("#FFFFFF"), lebar_maks=.13)
    return b.mesh("karung_beras")

def p_payung(warna1="#E8473B", warna2="#FFF1D0"):
    b = M(); n, R = 10, 1.05
    b.lathe([(.001, 0), (.24, 0), (.22, .09), (.06, .1), (.001, .1)], mat("#8E9096"), 16, smooth=False)
    b.cyl((0, 0, .09), (0, 0, 2.2), .028, mat("#B8BCC2", .3, metal=.6))
    for i in range(n):
        a0, a1 = 2*pi*i/n, 2*pi*(i+1)/n
        p = [(0, 0, 2.2), (R*cos(a0), R*sin(a0), 1.82), (R*cos(a1), R*sin(a1), 1.82)]
        m = mat(warna1 if i % 2 else warna2)
        b._add(p + [(x, y, z - .012) for x, y, z in p],
               [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2), (0, 3, 4, 1), (2, 5, 3, 0)], m)
        b.tube([(0, 0, 2.17), (R*cos(a0), R*sin(a0), 1.805)], .007, mat("#777A80"), 5)
    b.ball((0, 0, 2.22), .04, mat(warna1))
    return b.mesh("payung_lapak")

def p_gerobak():
    """gerobak dorong: 2 roda + 2 kaki penyangga menapak di z=0"""
    b = M(); kay, tua, besi = mat(KAYU), mat(KAYU_T), mat("#3A3D42", .4, metal=.6)
    b.box((0, 0, .40), (1.0, .60, .045), kay)
    for s in (-1, 1):
        b.box((0, s*.285, .51), (1.0, .03, .18), mat("#2F9C95"))
        b.box((s*.485, 0, .51), (.03, .54, .18), mat("#2F9C95"))
        y, c = s*.35, Vector((.14, s*.35, .24))
        ring = [c + Vector((.215*cos(a*pi/12), 0, .215*sin(a*pi/12))) for a in range(25)]
        b.tube(ring, .025, mat("#26272B", .8), 8, False)
        for k in range(4):
            a = k*pi/4; d = Vector((cos(a), 0, sin(a)))*.21
            b.cyl(c - d, c + d, .008, besi)
        b.cyl((.14, s*.36, .24), (.14, s*.29, .24), .025, besi)
        b.cyl((.14, s*.30, .24), (.14, s*.27, .39), .018, besi)
        b.cyl((-.38, s*.24, .006), (-.38, s*.24, .39), .024, tua, seg=8)
        b.tube([(-.49, s*.22, .42), (-.66, s*.22, .52), (-.80, s*.22, .53)], .022, tua, 8)
    b.cyl((-.79, -.25, .53), (-.79, .25, .53), .022, besi)
    return b.mesh("gerobak_dorong")

# ================================================================ KIOS
DEPAN_X, ATAP_Z0, KEMIRINGAN, MEJA_Z = 1.0, 2.10, 0.244, 0.55
def atap_bawah(u):   # tinggi sisi bawah atap pada jarak u=|x|
    return ATAP_Z0 + KEMIRINGAN*(u - DEPAN_X)

def lembaran(b, s, yc, fz_atas, fz_bawah, u0, u1, w, nu, nv, m):
    atas, bawah = [], []
    for i in range(nu+1):
        u = u0 + (u1-u0)*i/nu
        for j in range(nv+1):
            y = yc - w/2 + w*j/nv
            atas.append((s*u, y, fz_atas(u, j))); bawah.append((s*u, y, fz_bawah(u)))
    n = (nu+1)*(nv+1); v = atas + bawah; f = []
    for i in range(nu):
        for j in range(nv):
            a = i*(nv+1) + j
            q = (a, a+nv+1, a+nv+2, a+1)
            f += [q, tuple(k+n for k in q[::-1])]
    tepi = ([j for j in range(nv+1)] + [i*(nv+1)+nv for i in range(1, nu+1)]
            + [nu*(nv+1)+j for j in range(nv-1, -1, -1)] + [i*(nv+1) for i in range(nu-1, 0, -1)])
    for a, c in zip(tepi, tepi[1:] + tepi[:1]):
        f.append((a, c, c+n, a+n))
    b._add(v, f, m)

def kios(nama, s, yc, atap="genteng", terpal="#E94F37"):
    """s = -1 (kiri) / +1 (kanan). Satu objek: tiang, balok, atap, meja, dinding belakang."""
    b = M(); kay, tua = mat(KAYU), mat(KAYU_T)
    for u in (1.38, 3.10):
        for dy in (-.95, .95):
            b.box((s*u, yc+dy, (atap_bawah(u-.04)-.002)/2), (.08, .08, atap_bawah(u-.04)-.002), tua)
        atas = atap_bawah(u-.04) - .003
        b.box((s*u, yc, atas-.04), (.08, 1.98, .08), tua)
    w = 2.16
    if atap == "genteng":
        lembaran(b, s, yc, lambda u, j: atap_bawah(u)+.025, atap_bawah, DEPAN_X, 3.3, w, 1, 1, mat("#A8492F"))
        warna = ["#C9603C", "#B8502F", "#D36E45"]
        baris, kolom = 11, 15
        for i in range(baris):
            u0 = DEPAN_X + (3.3-DEPAN_X)*i/baris; u1 = u0 + (3.3-DEPAN_X)/baris + .03
            for j in range(kolom):
                y = yc - w/2 + w*(j+.5)/kolom
                b.tube([(s*u0, y, atap_bawah(u0)+.050), (s*u1, y, atap_bawah(u1)+.034)],
                       w/kolom*.48, mat(random.choice(warna), .6), 8)
    else:
        lembaran(b, s, yc, lambda u, j: atap_bawah(u) + .030 + .018*sin(j*pi/2), atap_bawah,
                 DEPAN_X, 3.3, w, 4, 64, mat("#A9B4BD", .4, metal=.55))
    # lisplang terpal bergaris di bibir atap
    for j in range(12):
        y = yc - w/2 + w*(j+.5)/12
        m = mat(terpal if j % 2 else "#FFF4DC")
        b.box((s*(DEPAN_X-.012), y, ATAP_Z0-.05), (.02, w/12, .14), m)
        b.cyl((s*(DEPAN_X-.022), y, ATAP_Z0-.12), (s*(DEPAN_X-.002), y, ATAP_Z0-.12), w/24, m, seg=14)
    # meja lapak
    for k in range(5):
        b.box((s*(1.25 + .085 + k*.171), yc, MEJA_Z-.025), (.166, 1.8, .05), kay if k % 2 else mat(KAYU_M))
    for u in (1.30, 2.05):
        for dy in (-.85, .85):
            b.box((s*u, yc+dy, (MEJA_Z-.05)/2), (.07, .07, MEJA_Z-.05), tua)
    b.box((s*1.27, yc, MEJA_Z-.12), (.03, 1.77, .14), tua)
    # dinding papan belakang
    for k in range(10):
        b.box((s*3.17, yc - .9 + k*.2, .65), (.035, .192, 1.3), mat(KAYU_M if k % 3 else KAYU))
    return objek(nama, b, K_KIOS)

def lampu(nama, x, y, z_gantung, panjang=.22):
    b = M()
    b.tube([(x, y, z_gantung), (x, y, z_gantung - panjang)], .004, mat("#222222"), 6)
    z = z_gantung - panjang
    b.lathe([(.11, -.07), (.085, -.03), (.03, .005), (.012, .012)], mat("#2F6B5E", .4), 16, (x, y, z))
    b.ball((x, y, z - .07), .045, LAMPU, seg=12, ring=7)
    objek(nama, b, K_LAMPU)
    if SUBUH:
        li = bpy.data.lights.new(nama+"_cahaya", "POINT")
        li.color, li.energy, li.shadow_soft_size = (1.0, .58, .24), 28, .07
        li.use_shadow = False
        objek(nama+"_cahaya", li, K_LAMPU, (x, y, z - .16))

# ================================================================ ISI LAPAK
P = {}
def siapkan_prototipe():
    P.update(cabai=p_cabai(), tomat=p_tomat(), wortel=p_wortel(), kangkung=p_kangkung(),
             bawang_merah=p_bawang("#A8386B", "bawang_merah", .032), bawang_putih=p_bawang("#F4EBDD", "bawang_putih", .037),
             pisang=p_pisang(), jeruk=p_jeruk(), mangga=p_mangga(), semangka=p_semangka(), iris=p_irisan_semangka(),
             ayam=p_ayam(), ikan=p_ikan("#C9D5DD", "#5B7C92", "ikan_bandeng"), nila=p_ikan("#C77B5A", "#8E4634", "ikan_nila_merah"),
             mie=p_mie(), mie_kuah=p_mie_kuah(), sabun=p_sabun(), kecap=p_kecap(),
             renteng=p_renteng(), renteng_susu=p_renteng(susu=True))

def baki(nama, s, u, y, w, d, meja, h=.05):
    o = objek(f"baki_{nama}", wadah(f"baki_{nama}", w, d, h), K_PERABOT, (s*u, y, MEJA_Z + .001))
    return o, penopang_dari(meja, o)

def tumpuk(nama, proto, s, u, y, z, sup, nx, ny, dx, dy, lapis=1, rz=0.0, acak=.25):
    """grid benda; lapisan berikutnya diletakkan di sela lapisan bawah"""
    k = 0
    for l in range(lapis):
        for i in range(nx - l):
            for j in range(ny - l):
                k += 1
                jatuhkan(f"{nama}_{k:02d}", P[proto], s*u + (i-(nx-l-1)/2)*dx, y + (j-(ny-l-1)/2)*dy,
                         z, sup, rz + random.uniform(-acak, acak))

def lapak_sayur(tag, s, yc, meja):
    z = MEJA_Z
    for nama, u, dy, args in (
        ("cabai_merah", 1.47, -.57, ("cabai", 2, 6, .17, .08, 2)),
        ("tomat",       1.47,  .00, ("tomat", 3, 4, .11, .115, 2)),
        ("bawang_merah",1.47,  .57, ("bawang_merah", 4, 6, .08, .076, 3)),
        ("wortel",      1.90, -.57, ("wortel", 1, 6, .3, .082, 1)),
        ("kangkung",    1.90,  .03, ("kangkung", 1, 3, .4, .185, 1)),
        ("bawang_putih",1.90,  .62, ("bawang_putih", 4, 4, .085, .09, 2))):
        _, sup = baki(f"{tag}_{nama}", s, u, yc+dy, .41, .55 if nama != "kangkung" else .62, meja)
        proto, nx, ny, dx, ddy, lapis = args
        rz = 0.0 if s > 0 else pi
        tumpuk(f"{tag}_{nama}", proto, s, u, yc+dy, z, sup, nx, ny, dx, ddy, lapis, rz, .08 if proto in ("wortel", "kangkung") else .3)

def lapak_buah(tag, s, yc, meja):
    z = MEJA_Z
    _, sup = baki(f"{tag}_jeruk", s, 1.50, yc-.55, .45, .6, meja, .07)
    tumpuk(f"{tag}_jeruk", "jeruk", s, 1.50, yc-.55, z, sup, 4, 5, .108, .112, 3)
    _, sup = baki(f"{tag}_mangga", s, 1.50, yc+.08, .45, .58, meja)
    tumpuk(f"{tag}_mangga", "mangga", s, 1.50, yc+.08, z, sup, 2, 5, .2, .108, 1)
    sup = penopang_dari(meja)
    tumpuk(f"{tag}_irisan", "iris", s, 1.43, yc+.62, z, sup, 1, 3, .1, .11, 1, 0, .06)
    tumpuk(f"{tag}_semangka", "semangka", s, 1.82, yc+.6, z, sup, 1, 2, .3, .28, 1, 0, .2)
    _, sup = baki(f"{tag}_pisang", s, 1.89, yc-.28, .32, 1.05, meja, .03)
    tumpuk(f"{tag}_pisang", "pisang", s, 1.89, yc-.28, z, sup, 1, 4, .3, .25, 1, 0 if s > 0 else pi, .08)

def lapak_daging(tag, s, yc, meja):
    z = MEJA_Z
    _, sup = baki(f"{tag}_ayam", s, 1.66, yc-.45, .72, .82, meja, .035)
    tumpuk(f"{tag}_ayam_potong", "ayam", s, 1.66, yc-.45, z, sup, 2, 3, .34, .25, 1, 0, .2)
    _, sup = baki(f"{tag}_ikan", s, 1.66, yc+.45, .72, .82, meja, .035)
    tumpuk(f"{tag}_bandeng", "ikan", s, 1.50, yc+.45, z, sup, 1, 5, .3, .15, 1, 0, .08)
    tumpuk(f"{tag}_nila", "nila", s, 1.84, yc+.45, z, sup, 1, 5, .3, .15, 1, pi, .08)

def lapak_sembako(tag, s, yc, meja):
    z = MEJA_Z
    sup = penopang_dari(meja)
    hadap = -s*pi/2                      # label menghadap lorong
    for i, dy in enumerate((-.66, -.46)):
        for k in range(5):
            jatuhkan(f"{tag}_mie_{i}_{k}", P["mie" if i == 0 else "mie_kuah"], s*1.45, yc+dy, z, sup, hadap)
    for i, dy in enumerate((-.2, -.09, .02)):
        for k in range(3):
            jatuhkan(f"{tag}_sabun_{i}_{k}", P["sabun"], s*1.40, yc+dy, z, sup, hadap)
    for i in range(2):
        for j in range(5):
            jatuhkan(f"{tag}_kecap_{i}_{j}", P["kecap"], s*(1.42+i*.12), yc+.24+j*.1, z, sup, hadap)
    for j in range(3):
        jatuhkan(f"{tag}_karung_meja_{j}", p_karung(), s*1.90, yc-.5+j*.45, z, sup, hadap, K_PERABOT)
    atas = atap_bawah(1.34) - .083 - .002
    for j, dy in enumerate((-.55, -.42, -.29)):
        objek(f"{tag}_renteng_kopi_{j}", P["renteng" if j != 1 else "renteng_susu"], K_DAGANG, (s*1.38, yc+dy, atas), hadap)

# ---------------- timbangan gantung (bergoyang)
def timbangan(s, y):
    z = atap_bawah(1.34) - .083 - .002
    piv = bpy.data.objects.new("TIMBANGAN_PIVOT", None)
    piv.location = (s*1.38, y, z - .007); K_PERABOT.objects.link(piv)
    b = M(); besi, muda = mat("#70757D", .35, metal=.8), mat("#D7DAE0", .3, metal=.7)
    b.tube([(0, .014*sin(a*pi/8), -.014 + .014*cos(a*pi/8)) for a in range(17)], .004, besi, 6, False)
    b.cyl((0, 0, -.028), (0, 0, -.09), .006, besi)
    c = Vector((0, 0, -.19))
    b.lathe([(.001, -.028), (.105, -.028), (.105, .028), (.001, .028)], mat("#D5342B", .35), 28, c, rot=(0, pi/2, 0), smooth=False)
    muka = -s                              # muka jarum menghadap lorong
    b.lathe([(.001, 0), (.088, 0), (.088, .004), (.001, .004)], mat("#FBF7EC"), 28, c + Vector((muka*.028, 0, 0)), rot=(0, muka*pi/2, 0), smooth=False)
    for i in range(12):
        a = i*pi/6
        b.ball(c + Vector((muka*.033, .072*sin(a), .072*cos(a))), .005, mat("#222222"), seg=6, ring=4)
    b.cyl(c + Vector((muka*.035, 0, 0)), c + Vector((muka*.035, .045, .045)), .003, mat("#111111"))
    b.cyl((0, 0, -.29), (0, 0, -.36), .006, besi)
    for i in range(3):
        a = i*2*pi/3 + .5
        b.tube([(0, 0, -.355), (.13*cos(a), .13*sin(a), -.65)], .003, besi, 5)
    b.lathe([(.001, -.695), (.09, -.69), (.14, -.655), (.15, -.645), (.135, -.655), (.085, -.678), (.001, -.682)], muda, 24)
    o = objek("timbangan_gantung", b, K_PERABOT)
    o.parent = piv
    for f in range(1, 242, 6):
        piv.rotation_euler.x = radians(4.0) * sin(2*pi*(f-1)/48)
        piv.keyframe_insert("rotation_euler", frame=f)
    return o

# ================================================================ LINGKUNGAN
def rumah(atap, dinding):
    b = M()
    b.box((0, 0, .7), (2.4, 1.9, 1.4), mat(dinding))
    w, d, z0, z1 = 1.35, 1.1, 1.4, 2.15
    v = [(-w,-d,z0), (w,-d,z0), (w,d,z0), (-w,d,z0), (-.55,0,z1), (.55,0,z1)]
    b._add(v, [(0,1,5,4), (1,2,5), (2,3,4,5), (3,0,4), (0,3,2,1)], mat(atap))
    b.box((0, -.965, .45), (.45, .03, .9), mat(KAYU_T))
    for x in (-.75, .75):
        b.box((x, -.965, .8), (.45, .03, .45), mat("#6FA8C9", .2))
    return b.mesh("rumah")

def pohon():
    b = M()
    b.cyl((0, 0, 0), (0, 0, 1.4), .12, mat("#80603F"), r2=.08)
    for c, r in (((0, 0, 1.8), .65), ((.4, .1, 1.55), .42), ((-.38, -.1, 1.6), .45)):
        b.ball(c, r, mat("#2F9B45"), seg=14, ring=9)
    return b.mesh("pohon")

def lingkungan():
    for nama, c, size, warna in (
        ("tanah_rumput", (0, 30, -.13), (240, 240, .2), "#62AA5E"),
        ("lantai_pasar", (0, .5, -.015), (8.6, 19.0, .03), "#B7A58F"),
        ("trotoar",      (0, -9.75, -.015), (60, 1.5, .03), "#8C8D8E"),
        ("jalan_aspal",  (0, -12.2, -.015), (60, 3.4, .03), "#19191B")):  # hukum 6: jalan raya hitam
        b = M(); b.box(c, size, mat(warna, .9)); objek(nama, b, K_LINGK)
    for i in range(-14, 15):   # marka tengah putus-putus di atas aspal hitam
        b = M(); b.box((i*2.0, -12.2, .002), (1.1, .12, .004), mat("#F5F5F0", .6))
        objek(f"marka_jalan_{i+14}", b, K_LINGK)
    R = [rumah(a, w) for a in ("#B5432E", "#D4683A", "#777F98", "#BF8A45") for w in ("#F1E6D2", "#E3EEF2")]
    T = pohon()
    n = 0
    for gy in range(17):
        for gx in range(-10, 11):
            x, y = gx*4.6 + random.uniform(-.5, .5), 15 + gy*5.2 + random.uniform(-.6, .6)
            n += 1
            if random.random() < .72:
                objek(f"rumah_{n}", random.choice(R), K_LINGK, (x, y, -.029))
            elif random.random() < .6:
                objek(f"pohon_{n}", T, K_LINGK, (x, y, -.029))
    for i, (x, y) in enumerate([(sx*xx, yy) for sx in (-1, 1) for xx in (7.5, 12.5) for yy in (-6, -1, 4, 9)]):
        objek(f"rumah_samping_{i}", random.choice(R), K_LINGK, (x, y, -.029), pi/2 if x < 0 else -pi/2)
    for i, (x, y) in enumerate([(-5.5, -7.5), (5.6, -7.2), (-5.4, 11), (5.5, 11.5), (3.2, 13)]):
        objek(f"pohon_dekat_{i}", T, K_LINGK, (x, y, -.029))

def gapura():
    b = M(); y = -6.75
    for s in (-1, 1):
        b.box((s*1.85, y, 1.45), (.2, .2, 2.9), mat("#2F8F6B"))
        b.box((s*1.85, y, .1), (.3, .3, .2), mat("#8C8D8E"))
        b.ball((s*1.85, y, 2.99), .11, mat("#F2B233"))
    b.box((0, y, 2.5), (3.5, .1, .62), mat("#FFF0C9"))
    for z in (2.17, 2.83):
        b.box((0, y, z), (3.5, .14, .05), mat("#D8432F"))
    b.text("PASAR TRADISIONAL", .27, (0, y-.056, 2.59), mat("#B3261E"), lebar_maks=3.2, tebal=.006)
    b.text("sayur  •  buah  •  sembako", .15, (0, y-.056, 2.31), mat("#1E6B50"), lebar_maks=2.8, tebal=.004)
    objek("PAPAN_NAMA_PASAR", b, K_KIOS)

# ================================================================ SUSUN ADEGAN
def bangun():
    siapkan_prototipe()
    lingkungan()
    gapura()
    rencana = [  # y, isi kiri, isi kanan
        (-4.6, lapak_buah, lapak_sayur), (-2.3, lapak_sembako, lapak_buah), (0.0, lapak_sayur, lapak_buah),
        (2.3, lapak_daging, lapak_sembako), (4.6, lapak_buah, lapak_daging), (6.9, lapak_sembako, lapak_sayur)]
    warna = ["#E94F37", "#2E86AB", "#3A9D5D", "#F2A72E"]
    for i, (y, kiri, kanan) in enumerate(rencana):
        for s, isi, sisi in ((-1, kiri, "KIRI"), (1, kanan, "KANAN")):
            tag = f"{sisi}{i}"
            meja = kios(f"KIOS_{tag}", s, y, "genteng" if (i + (s > 0)) % 2 == 0 else "seng", warna[(i*2 + (s > 0)) % 4])
            isi(tag, s, y, meja)
            atas = atap_bawah(1.34) - .083 - .002
            lampu(f"LAMPU_{tag}", s*1.38, y + (.1 if isi is lapak_sembako else -.62), atas)
    timbangan(-1, .55)
    # kabel lampu melintang lorong, terikat di tiang
    for i, y in enumerate((-1.35, 3.25, 5.55)):
        b = M()
        def zk(x): return 1.90 - .06*(1 - (x/1.336)**2)
        b.tube([(x, y, zk(x)) for x in [-1.336 + 2.672*k/20 for k in range(21)]], .005, mat("#222222"), 6)
        for x in (-.7, 0, .7):
            b.cyl((x, y, zk(x)), (x, y, zk(x)-.05), .016, mat("#333333"))
            b.ball((x, y, zk(x)-.085), .04, LAMPU, seg=10, ring=6)
        objek(f"LAMPU_GANTUNG_LORONG_{i}", b, K_LAMPU)
        if SUBUH:
            li = bpy.data.lights.new("l", "POINT"); li.color, li.energy, li.use_shadow = (1.0, .6, .27), 35, False
            objek(f"cahaya_lorong_{i}", li, K_LAMPU, (0, y, 1.66))
    # barang di tepi lorong (di luar area dialog)
    for i, (x, y) in enumerate([(-1.02, 3.25), (-1.0, 3.66), (1.02, 5.6), (-1.02, 7.9), (-2.5, -2.55), (2.6, 2.3)]):
        objek(f"karung_beras_{i}", p_karung("#F7F3E6"), K_PERABOT, (x, y, .001), -pi/2 if x > 0 else pi/2)
    kr = p_keranjang()
    for i, (x, y) in enumerate([(1.0, 3.35), (1.02, 3.75), (-1.0, 5.6), (2.55, -4.6), (-2.6, 2.3)]):
        k = objek(f"keranjang_belanja_{i}", kr, K_PERABOT, (x, y, .001))
        if i < 3:
            sup = penopang_dari(k)
            proto = ("tomat", "jeruk", "bawang_putih")[i]
            for a in range(6):   # dua lapis, masing-masing 3 buah
                sdt = a*2*pi/3 + (pi/3 if a >= 3 else 0)
                jatuhkan(f"isi_keranjang_{i}_{a}", P[proto], x + .062*cos(sdt), y + .062*sin(sdt), .013, sup)
    # gerobak + payung besar
    gr = p_gerobak()
    for i, (x, y, rz) in enumerate([(2.45,8.95,pi/2),(-3.4,-8.1,.2)]):
        g = objek(f"gerobak_dorong_{i}", gr, K_PERABOT, (x, y, .001 if i == 0 else -.029), rz)
        sup = penopang_dari(g)
        for k, dx in enumerate((-.14, .12)):
            jatuhkan(f"muatan_gerobak_{i}_{k}", p_karung("#F7F3E6", False), x + dx*2.0*cos(rz), y + dx*2.0*sin(rz), .38, sup, rz, K_PERABOT)
    pa, pb = p_payung(), p_payung("#2E86AB", "#FFE08A")
    for i, (x, y, me) in enumerate([(-3.2, -6.7, pa), (3.3, -7.2, pb), (-1.9, 9.3, pb), (2.2, 9.6, pa)]):
        objek(f"payung_lapak_{i}", me, K_PERABOT, (x, y, .001 if y > -9 and abs(x) < 4.3 else -.029))

# ---------------- titik karakter
TITIK = {"TITIK_KARAKTER_A": ((-.48, 0, 0), pi/2), "TITIK_KARAKTER_B": ((.48, 0, 0), -pi/2),
         "TITIK_PEDAGANG": ((-2.55, 0, 0), pi/2)}
def titik_karakter():
    for nama, (p, rz) in TITIK.items():
        e = bpy.data.objects.new(nama, None)     # hadap = sumbu -Y lokal
        e.location, e.rotation_euler, e.empty_display_type, e.empty_display_size = p, (0, 0, rz), "ARROWS", .3
        K_TITIK.objects.link(e)
        b = M()
        b.lathe([(.001, .001), (.14, .001), (.19, .2), (.15, .48), (.001, .5)], mat("#8D6FD1"), 16)
        b.ball((0, 0, .79), .31, mat("#F1C7A0"), seg=20, ring=14)
        for sx in (-.1, .1):
            b.ball((sx, -.29, .8), .035, mat("#222222"), seg=8, ring=6)
        d = objek("DUMMY_" + nama[6:], b, K_TITIK, p, rz)
        d.hide_render = d.hide_viewport = not ARG.dummy

# ---------------- kamera & cahaya
def kamera(nama, pos, target, lensa):
    c = bpy.data.cameras.new(nama); c.lens, c.sensor_fit, c.sensor_height = lensa, "VERTICAL", 36
    o = objek(nama, c, SC.collection, pos)
    o.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()

def cahaya_dunia():
    w = bpy.data.worlds.new("Langit"); SC.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = srgb("#35456F" if SUBUH else "#A9C4DA")
    bg.inputs["Strength"].default_value = .55 if SUBUH else .85
    sun = bpy.data.lights.new("Matahari", "SUN")
    sun.energy, sun.angle = (.35 if SUBUH else 3.0), radians(8)
    sun.color = (.45, .55, 1.0) if SUBUH else (1.0, .93, .8)
    objek("Matahari", sun, SC.collection).rotation_euler = (radians(38), radians(22), radians(-12))
    if not SUBUH:   # cahaya isi lembut di bawah atap
        for y in (-2.3, 1.2, 4.6):
            a = bpy.data.lights.new("isi", "AREA"); a.energy, a.size, a.use_shadow = 18, 2.0, False
            objek("cahaya_isi", a, SC.collection, (0, y, 2.4))

def atur_render():
    SC.render.engine = "BLENDER_EEVEE_NEXT"
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = 720, 1280, 100
    SC.eevee.taa_render_samples = ARG.sample
    SC.view_settings.view_transform = "Standard"
    SC.render.fps, SC.frame_start, SC.frame_end = 24, 1, 240
    SC.render.image_settings.file_format = "PNG"

# ================================================================ PEMERIKSAAN
def periksa(toleransi=.006):
    """1) tidak ada dua objek saling menembus  2) semua objek tersambung ke tanah  3) titik karakter kosong"""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    data = []
    for o in SC.objects:
        if o.type != "MESH" or o.name.startswith("DUMMY"):
            continue
        t, v = bvh_dunia(o, o.matrix_world.copy())
        data.append((o.name, t, v, *aabb(v)))
    dasar = {"tanah_rumput", "lantai_pasar", "trotoar", "jalan_aspal"}
    tetangga = [[] for _ in data]; tembus = []
    urut = sorted(range(len(data)), key=lambda i: data[i][3][0])
    def dekat(a, c):
        return any(c[1].find_nearest(p, toleransi)[0] is not None for p in a[2]
                   if all(c[3][k]-toleransi <= p[k] <= c[4][k]+toleransi for k in range(3)))
    for n, i in enumerate(urut):
        a = data[i]
        for j in urut[n+1:]:
            c = data[j]
            if c[3][0] > a[4][0] + toleransi:
                break
            if any(a[3][k] > c[4][k]+toleransi or c[3][k] > a[4][k]+toleransi for k in (1, 2)):
                continue
            if a[0] in dasar and c[0] in dasar:
                tetangga[i].append(j); tetangga[j].append(i); continue
            if a[1].overlap(c[1]):
                if not (a[0] in dasar or c[0] in dasar):
                    tembus.append((a[0], c[0]))
                tetangga[i].append(j); tetangga[j].append(i)
            elif dekat(a, c) or dekat(c, a):
                tetangga[i].append(j); tetangga[j].append(i)
    lihat = {i for i, d in enumerate(data) if d[0] in dasar}
    antre = list(lihat)
    while antre:
        for j in tetangga[antre.pop()]:
            if j not in lihat:
                lihat.add(j); antre.append(j)
    melayang = [d[0] for i, d in enumerate(data) if i not in lihat]
    terisi = []
    for nama, (p, _) in TITIK.items():
        for d in data:
            if d[0] not in dasar and d[3][2] < 1.15 and d[4][2] > .02:
                if any((q.x-p[0])**2 + (q.y-p[1])**2 < .32**2 and .02 < q.z < 1.15 for q in d[2]):
                    terisi.append((nama, d[0]))
    print(f"[CEK] objek diperiksa : {len(data)}")
    print(f"[CEK] saling menembus : {len(tembus)} {tembus[:15]}")
    print(f"[CEK] melayang        : {len(melayang)} {melayang[:15]}")
    print(f"[CEK] titik terhalang : {len(terisi)} {terisi[:10]}")

# ================================================================ MAIN
bangun()
titik_karakter()
cahaya_dunia()
atur_render()
kamera("CAM_DIALOG", (0, -4.7, 1.62), (0, 0, .98), 32)
kamera("CAM_PEDAGANG", (-.2, -.9, 1.62), (-2.2, .08, .74), 22)
kamera("CAM_DEPAN", (0, -15.0, 2.9), (0, -3, 1.55), 36)
SC.camera = bpy.data.objects[ARG.kamera]
bpy.context.view_layer.update()
print(f"[PASAR] mode={ARG.mode} objek={len(SC.objects)} kamera={SC.camera.name}")

if ARG.cek:
    periksa()
if ARG.blend:
    bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(ARG.blend))
if ARG.render:
    SC.frame_set(1)
    SC.render.filepath = ARG.render if ARG.render.startswith("/") else "//" + ARG.render
    if not ARG.render.startswith("/"):
        import os; SC.render.filepath = os.path.abspath(ARG.render)
    bpy.ops.render.render(write_still=True)
if ARG.animasi:
    import os
    SC.render.filepath = os.path.abspath(ARG.animasi)
    bpy.ops.render.render(animation=True)
