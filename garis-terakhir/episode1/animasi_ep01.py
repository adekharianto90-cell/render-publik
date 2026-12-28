"""V3 terkunci skill episode-pov-fajar-blender (28 Des). GARIS TERAKHIR Ep01 "Kereta yang Belum Datang" — animasi episode penuh.
74 dtk, 24 fps, 1776 frame (0..1775), 720x1280, Eevee TAA4.
Frame 0..1679 (0-70 dtk) adegan; 1680..1775 cut-to-black (bisikan ekor).
Bentuk karakter/objek dari modul Claude apa adanya; file ini hanya menata
scene + menganimasikan transform root/kamera/material pantulan per frame.

Satu lokasi kontinu: dek jembatan penyeberangan (jembatan_barat) menghadap
stasiun + gedung kaca (stasiun_timur diputar 180 derajat + digeser ke ujung
barat dek). Kereta pantulan RATA menempel permukaan fasad kaca (skala Y
dipipihkan 0,16x) + semi-transparan beremisi dingin, jadi terbaca sebagai
pantulan di kaca, bukan kereta melayang bebas; langit asli di atas gedung
kosong. Anak pantulan berdiri di kerumunan belakang ayah sejak frame 0
(tidak pop), baru terungkap saat kamera berbalik di twist.

Jalan (InstaBox / chunk paralel GitHub):
  blender -b --factory-startup -P animasi_ep01.py -- --frame 0 239 --outdir /tmp/ep01
  blender -b --factory-startup -P animasi_ep01.py -- --still 7.0 /tmp/still-a.png
  blender -b --factory-startup -P animasi_ep01.py -- --bench 480
  blender -b --factory-startup -P animasi_ep01.py -- --audit 168 480 720 960 1272 1584
Opsi: --resx 360 (uji separuh), --taa 4.
"""
import bpy, math, os, sys, time
from mathutils import Vector, Matrix

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "kode"))
sys.path.insert(0, os.path.expanduser("~/workspace/audit-anti-tembus"))
import anak_sekolah, anak_pantulan, jembatan_barat, kereta_pantulan
import kerumunan, stasiun_timur, tangan_pov

DEK = 4.2
FPS = 24
DURASI = 74.0
TOTAL_FRAME = int(DURASI * FPS)          # 1776
CUT_BLACK = 70.0
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(nama, default=None):
    return argv[argv.index(nama) + 1] if nama in argv else default
OUTDIR = arg("--outdir", "/tmp/ep01")
RES_X = int(arg("--resx", "720"))

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)

# ---------- util gerak ----------
def clamp01(u):
    return max(0.0, min(1.0, u))

def smoother(u):
    u = clamp01(u)
    return u * u * u * (u * (u * 6 - 15) + 10)

def lerp(a, b, u):
    return a + (b - a) * u

def seg(t, t0, t1):
    """0 sebelum t0, 1 sesudah t1, smootherstep di antaranya."""
    return smoother((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t0)

def trek(t, kunci):
    """Interpolasi smootherstep antar keyframe [(t, nilai), ...] skalar/vektor."""
    if t <= kunci[0][0]:
        v = kunci[0][1]
        return Vector(v) if isinstance(v, (tuple, list)) else v
    for (ta, va), (tb, vb) in zip(kunci, kunci[1:]):
        if t <= tb:
            u = smoother((t - ta) / (tb - ta))
            if isinstance(va, (tuple, list, Vector)):
                return Vector(tuple(lerp(a, b, u) for a, b in zip(va, vb)))
            return lerp(va, vb, u)
    v = kunci[-1][1]
    return Vector(v) if isinstance(v, (tuple, list)) else v

def goyang(t, fase=0.0):
    return (math.sin(2 * math.pi * 0.31 * t + fase) * 0.006
            + math.sin(2 * math.pi * 0.83 * t + fase * 2) * 0.003)

def napas(t, fase=0.0):
    return math.sin(2 * math.pi * 0.22 * t + fase) * 0.004

def denyut(t, t0, dur):
    """Envelope gestur: naik smootherstep, tahan sebentar, turun. 0..1."""
    if t < t0 or t > t0 + dur:
        return 0.0
    u = (t - t0) / dur
    return smoother(u / 0.32) if u < 0.32 else (1.0 if u < 0.62 else 1 - smoother((u - 0.62) / 0.38))

def pegas(t, t0, dur=1.1):
    """Overshoot teredam sesudah t0: lewat target lalu settle (follow-through)."""
    if t < t0:
        return 0.0
    u = (t - t0) / dur
    if u >= 1:
        return 1.0
    return 1 - math.exp(-4.2 * u) * math.cos(2 * math.pi * 1.35 * u)

def ayun(t, freq, fase, amp):
    return math.sin(2 * math.pi * freq * t + fase) * amp

# ---------- tekstur/backdrop (sama seperti gerak.py) ----------
def tekstur_mat(nama, berkas, emisi=1.0, skala_uv=(1, 1), geser_uv=(0, 0)):
    img = bpy.data.images.load(os.path.join(BASE, "tekstur-jpg", berkas))
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = emisi
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (skala_uv[0], skala_uv[1], 1)
    mp.inputs["Location"].default_value = (geser_uv[0], geser_uv[1], 0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m

def bidang_langit(nama, berkas, y, lebar, z0, z1, hadap, skala_v=0.55):
    v = [(-lebar/2, y, z0), (lebar/2, y, z0), (lebar/2, y, z1), (-lebar/2, y, z1)]
    f = [(0, 1, 2, 3)] if hadap > 0 else [(3, 2, 1, 0)]
    me = bpy.data.meshes.new(nama)
    me.from_pydata(v, [], f)
    me.update()
    uv = me.uv_layers.new(name="UVMap")
    for loop, c in zip(me.loops, [(0, 0), (1, 0), (1, 1), (0, 1)] if hadap > 0
                       else [(0, 1), (1, 1), (1, 0), (0, 0)]):
        uv.data[loop.index].uv = c
    me.materials.append(tekstur_mat(nama + "_mat", berkas, emisi=1.05,
                                    skala_uv=(1, skala_v)))
    o = bpy.data.objects.new(nama, me)
    bpy.context.scene.collection.objects.link(o)
    o.visible_shadow = False
    return o

def pivot_lengan(root, objek, titik, nama):
    """Empty pivot di bahu (koordinat lokal root, root masih di origin);
    objek lengan di-reparent tanpa mengubah bentuk/posisi istirahat."""
    p = bpy.data.objects.new(nama, None)
    bpy.context.scene.collection.objects.link(p)
    p.parent = root
    p.location = titik
    bpy.context.view_layer.update()
    for o in objek:
        mw = o.matrix_world.copy()
        o.parent = p
        o.matrix_parent_inverse = p.matrix_world.inverted()
        o.matrix_world = mw
    bpy.context.view_layer.update()
    return p

# ============================================================ SCENE
# --- jembatan (dek, railing, jalan hitam + mobil di bawah) ---
jembatan_barat.buat_jembatan_barat()
dek = bpy.data.objects.get("JBT_Dek")
if dek:
    dek.name = "JBT_Dek_lantai"
for o in list(bpy.data.objects):
    # gedung/masjid/billboard barat diganti stasiun+gedung kaca di ujung dek
    if o.name.startswith(("JBT_Gedung", "JBT_Masjid", "JBT_Billboard")):
        o.hide_render = True
        o.hide_viewport = True
jendela = bpy.data.materials.get("JBT_JendelaNyala")
if jendela and jendela.use_nodes:
    for n in jendela.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Emission Strength"].default_value = 0.55
bidang_langit("LangitBaratPainterly", "langit-barat.jpg",
              y=-95, lebar=320, z0=-6, z1=100, hadap=+1, skala_v=0.42)
bidang_langit("SiluetKotaPainterly", "siluet-kota.jpg",
              y=-68, lebar=230, z0=-6, z1=36, hadap=+1, skala_v=0.58)
bidang_langit("LangitTimurPainterly", "langit-timur.jpg",
              y=70, lebar=260, z0=-6, z1=80, hadap=-1, skala_v=0.45)
bidang_langit("SiluetKotaTimur", "siluet-kota.jpg",
              y=48, lebar=190, z0=-6, z1=30, hadap=-1, skala_v=0.58)

# --- stasiun + gedung kaca: tekstur kaca dulu (UV lokal), lalu putar+geser ---
stasiun_timur.buat_stasiun_timur()
mat_kaca = tekstur_mat("GedungKacaPainterly", "gedung-kaca.jpg",
                       emisi=0.98, skala_uv=(0.92, 0.58), geser_uv=(-0.10, 0.0))
for o in list(bpy.data.objects):
    if o.name.startswith("STN_kaca_"):
        uv = o.data.uv_layers.new(name="UVMap")
        for poly in o.data.polygons:
            for li in poly.loop_indices:
                co = o.data.vertices[o.data.loops[li].vertex_index].co
                uv.data[li].uv = ((co.x + 12) / 24.0, co.z / 22.95)
        o.data.materials.clear()
        o.data.materials.append(mat_kaca)
    elif o.name in ("STN_matahari", "STN_halo") or o.name.startswith("STN_siluet_"):
        o.hide_render = True
# ensemble STN: fasad asli menghadap -Y di y=0, kaca y=10.
# Putar 180 + geser y-20 -> fasad y=-20 menghadap dek (+Y), kaca y=-30.
M_STN = Matrix.Translation((0, -20, 0)) @ Matrix.Rotation(math.pi, 4, "Z")
for o in list(bpy.data.objects):
    if o.name.startswith("STN_"):
        if o.name.startswith(("STN_tanah", "STN_nat")):
            o.hide_render = True       # pelataran tanah menimpa jalan di bawah dek
            o.hide_viewport = True
            continue
        o.matrix_world = M_STN @ o.matrix_world
KACA_Y = -29.99                        # permukaan fasad kaca sesudah geser

# --- kereta pantulan: rata menempel fasad kaca ---
kereta = kereta_pantulan.buat_kereta_pantulan(
    lokasi=(4.5, KACA_Y + 0.19, 14.2), rotasi_z=math.pi, skala=0.92, emisi=1.0)
kereta["root"].scale = (0.92, 0.92 * 0.16, 0.92)   # pipih = pantulan di kaca
# hanya 2 gerbong tengah yang terpantul di lebar kaca 24 m; gerbong ujung
# disembunyikan agar pantulan terpotong tepi gedung, tidak meluber ke langit
for ob in kereta["semua"]:
    if ob.name.startswith(("KRT_gerbong1_", "KRT_gerbong4_")):
        ob.hide_render = True
        ob["sembunyi_selalu"] = True
mat_kereta = []                        # (node emisi, kekuatan dasar, node campur, alfa dasar)
for m in bpy.data.materials:
    if m.name.startswith("KRT_mat_") and m.use_nodes:
        em = next((n for n in m.node_tree.nodes if n.type == "EMISSION"), None)
        mx = next((n for n in m.node_tree.nodes if n.type == "MIX_SHADER"), None)
        if em and mx:
            mat_kereta.append((em, em.inputs["Strength"].default_value,
                               mx, mx.inputs["Fac"].default_value))

# --- anak yang digenggam (di origin dulu: ukur grip + pivot lengan kiri) ---
anak = anak_sekolah.buat_anak_sekolah(lokasi=(0, 0, 0), rotasi_z=0.0)
bpy.context.view_layer.update()
def bbox_center(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(cs, Vector()) / len(cs)
grip_lokal = bbox_center(anak["tangan_kanan"])
kepala_anak = anak["kepala"]
kepala_x0 = kepala_anak.rotation_euler.x
lengan_kiri = [o for o in anak["semua"]
               if any(k in o.name for k in ("lengan_kiri", "manset_kiri",
                                            "pergelangan_kiri", "tangan_kiri"))]
pivot_anak = pivot_lengan(anak["root"], lengan_kiri, (0.108, 0, 0.952),
                          "PIVOT_lengan_anak")

kepang_anak = [(o, o.location.copy()) for o in anak["semua"]
               if any(k in o.name for k in ("kepang", "pita"))]

# --- tangan POV ayah: root tepat di titik genggam ---
pov = tangan_pov.buat_tangan_pov(titik_genggam=(0, 0, DEK + 0.72),
                                 arah_lengan=(-0.35, 1.0, -0.55))

# --- anak pantulan: skala 0,95 menyamai tinggi anak biasa (1,23 -> 1,17 m),
#     berdiri di kerumunan belakang ayah sejak frame 0 ---
pantulan = anak_pantulan.buat_anak_pantulan(
    lokasi=(-0.40, 10.90, DEK), rotasi_z=0.0, skala=0.95)

# --- kerumunan dek: depan (menghadap gedung kaca -Y) + belakang ayah ---
# (x, y, seed, pose, peran)
data_orang = [
    (-0.95, 3.2, 11, "menatap", "warga1"),
    (0.95, 3.6, 12, "memotret", "warga2"),
    (0.05, 4.7, 13, "memotret", "hp"),
    (0.42, 4.9, 14, "menatap", "biasa"),
    (-1.05, 1.9, 15, "memotret", "hp"),
    (0.12, 2.2, 16, "menatap", "biasa"),
    (1.05, 1.5, 17, "memotret", "hp"),
    (-0.55, 0.2, 18, "menatap", "biasa"),
    (-1.00, 11.7, 19, "menatap", "belakang"),
    (0.95, 11.9, 20, "berdiri", "belakang"),
    # v2: dek dipadatkan (depan, samping, belakang kamera)
    (-1.20, 5.6, 21, "memotret", "hp"), (1.20, 5.2, 22, "menatap", "biasa"),
    (-0.60, 6.1, 23, "menatap", "biasa"), (0.78, 6.35, 24, "memotret", "hp"),
    (-1.25, 2.8, 25, "menatap", "biasa"), (1.25, 0.6, 26, "memotret", "hp"),
    (-0.38, 1.15, 27, "berdiri", "biasa"), (0.58, -0.05, 28, "menatap", "biasa"),
    (-1.15, -0.85, 29, "memotret", "hp"), (0.18, -1.25, 30, "menatap", "biasa"),
    (1.10, -1.65, 31, "berdiri", "biasa"), (-0.72, -2.25, 32, "menatap", "biasa"),
    (-1.15, 12.85, 33, "memotret", "belakang"), (0.32, 12.65, 34, "menatap", "belakang"),
    (1.15, 12.70, 35, "berdiri", "belakang"), (-0.62, 12.55, 36, "menatap", "belakang"),
    (0.70, 12.45, 37, "memotret", "belakang"),
    # v3 skill: lapisan jauh depan dek (y -3..-6,5) + tambah belakang
    (-1.00, -3.1, 51, "menatap", "biasa"), (-0.45, -3.4, 52, "memotret", "hp"),
    (0.35, -3.0, 53, "menatap", "biasa"), (1.15, -3.5, 54, "berdiri", "biasa"),
    (-0.95, -4.4, 55, "memotret", "hp"), (-0.10, -4.7, 56, "menatap", "biasa"),
    (0.75, -4.3, 57, "menatap", "biasa"), (1.02, -4.8, 58, "memotret", "hp"),
    (-0.60, -5.7, 59, "menatap", "biasa"), (0.25, -6.0, 60, "berdiri", "biasa"),
    (1.00, -5.6, 61, "menatap", "biasa"), (-1.30, -6.4, 62, "memotret", "hp"),
    (-0.30, 11.90, 63, "menatap", "belakang"), (0.30, 12.10, 64, "memotret", "belakang"),
    (-1.25, 12.20, 65, "menatap", "belakang"), (1.25, 12.25, 66, "berdiri", "belakang"),
]
orang = []
for x, y, seed, pose, peran in data_orang:
    r = kerumunan.buat_orang_kerumunan(lokasi=(0, 0, 0), rotasi_z=0.0,
                                       seed=seed, pose=pose)
    piv = None
    if True:  # v2: semua orang punya pivot lengan untuk gestur menunjuk/HP
        lengan = [o for o in r["semua"] if o.type == "MESH" and any(
            k in o.name for k in ("lengan", "hp", "telapak", "jari",
                                  "jempol", "tangan_bawah"))]
        tinggi = r["root"].get("tinggi", 1.7)
        piv = pivot_lengan(r["root"], lengan, (0, 0, 0.79 * tinggi),
                           f"PIVOT_lengan_{seed}")
    orang.append({"root": r["root"], "kepala": r["kepala"], "x": x, "y": y,
                  "seed": seed, "pose": pose, "peran": peran, "pivot": piv,
                  "kepala_x0": r["kepala"].rotation_euler.x})

penyeberang = []
for j, (sx, sy, arah, seed) in enumerate([
        (-18, -15.3, 1, 41), (17, -15.9, -1, 42), (-12, -15.9, 1, 43),
        (21, -15.3, -1, 44), (-23, -15.3, 1, 45), (10, -15.3, -1, 46),
        (-15, -15.9, 1, 47), (14, -15.9, -1, 48)]):
    r = kerumunan.buat_orang_kerumunan(lokasi=(0, 0, 0), rotasi_z=0.0,
                                       seed=seed, pose="berdiri")
    penyeberang.append({"root": r["root"], "kepala": r["kepala"], "x0": sx,
                        "y": sy, "arah": arah, "seed": seed,
                        "kepala_x0": r["kepala"].rotation_euler.x})

pelintas = []
for j, seed in enumerate([71, 72, 73]):
    r = kerumunan.buat_orang_kerumunan(lokasi=(0, 0, 0), rotasi_z=0.0,
                                       seed=seed, pose="berdiri")
    pelintas.append({"root": r["root"], "kepala": r["kepala"], "seed": seed,
                     "kepala_x0": r["kepala"].rotation_euler.x})
# v3: 12 varian = 6 jenis modul x 2 palet (tint material separuh orang)
for o in orang + penyeberang + pelintas:
    if o["seed"] % 2 == 0:
        for ob in o["root"].children_recursive:
            if ob.type == "MESH":
                for slot in ob.material_slots:
                    if slot.material and slot.material.use_nodes:
                        m = slot.material.copy()
                        for n in m.node_tree.nodes:
                            if n.type == "BSDF_PRINCIPLED":
                                c = n.inputs["Base Color"].default_value
                                n.inputs["Base Color"].default_value = (
                                    min(1, c[0] * 0.72 + 0.10), min(1, c[1] * 0.85),
                                    min(1, c[2] * 1.18 + 0.05), 1)
                        slot.material = m

karakter = [anak["root"].name, pov["root"].name, pantulan["root"].name] + \
           [o["root"].name for o in orang] + [o["root"].name for o in penyeberang]
# pelintas disembunyikan saat tidak aktif -> di luar daftar audit (di dek saat aktif)
duduk = {pov["root"].name}

# isian hangat mengikuti kamera agar wajah anak terbaca
ld = bpy.data.lights.new("IsiWajah", "POINT")
ld.energy = 22
ld.use_shadow = False
ld.color = (1.0, 0.8, 0.62)
isi = bpy.data.objects.new("IsiWajah", ld)
ld2 = bpy.data.lights.new("SapuanPantulan", "POINT")
ld2.energy = 0
ld2.use_shadow = False
ld2.color = (0.75, 0.88, 1.0)
sapuan = bpy.data.objects.new("SapuanPantulan", ld2)
bpy.context.scene.collection.objects.link(sapuan)
bpy.context.scene.collection.objects.link(isi)

# bidang hitam untuk cut-to-black ekor
me_hitam = bpy.data.meshes.new("BidangHitam")
me_hitam.from_pydata([(-2, 0, -2), (2, 0, -2), (2, 0, 2), (-2, 0, 2)], [],
                     [(0, 1, 2, 3)])
me_hitam.update()
mat_hitam = bpy.data.materials.new("HitamPekat")
mat_hitam.use_nodes = True
nt = mat_hitam.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (0, 0, 0, 1)
em.inputs["Strength"].default_value = 0.0
nt.links.new(em.outputs[0], out.inputs["Surface"])
me_hitam.materials.append(mat_hitam)
bidang_hitam = bpy.data.objects.new("BidangHitam", me_hitam)
bpy.context.scene.collection.objects.link(bidang_hitam)
bidang_hitam.hide_render = True

cam_data = bpy.data.cameras.new("KameraEp01")
cam_data.lens = 25
cam_data.clip_end = 400
cam = bpy.data.objects.new("KameraEp01", cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
bpy.context.scene.view_settings.exposure = 0.55

# ============================================================ ANIMASI
# trek kamera POV ayah: (t, posisi, target) — posisi kontinu antar-shot
TREK_KAMERA = [
    (0.0,  (-0.10, 9.35, DEK + 1.62), (0.0, -6, 5.65)),
    (3.0,  (-0.05, 9.10, DEK + 1.60), (-0.7, -6, 5.9)),    # ayah mencari
    (6.0,  (0.00, 8.95, DEK + 1.60), (0.6, -6, 6.1)),
    (9.0,  (0.00, 8.80, DEK + 1.62), (0.2, -24, 12.6)),    # mendongak ke kaca
    (12.5, (0.00, 8.42, DEK + 1.66), (0.1, -24, 13.2)),    # v2 push-in dramatis
    (13.5, (0.00, 8.55, DEK + 1.60), (0.0, -16, 9.8)),     # kerumunan memotret
    (15.0, (0.05, 8.50, DEK + 1.64), (0.0, -24, 13.0)),
    (18.0, (-0.10, 8.60, DEK + 1.58), (0.08, 7.80, DEK + 0.95)),  # ke anak/grip
    (21.0, (0.00, 8.55, DEK + 1.64), (0.0, -24, 12.9)),    # kereta berhenti
    (27.0, (-0.18, 8.55, DEK + 1.52), (0.08, 7.80, DEK + 1.08)),  # wajah anak
    (30.0, (0.00, 8.50, DEK + 1.64), (0.0, -24, 12.7)),
    (36.0, (0.00, 8.50, DEK + 1.58), (0.0, -10, 8.0)),     # lega palsu HP turun
    (42.0, (-0.12, 8.35, DEK + 1.52), (0.08, 7.45, DEK + 1.02)),
    (46.0, (0.35, 8.25, DEK + 1.60), (-0.95, 3.2, DEK + 1.40)),   # Warga1
    (49.0, (0.35, 8.20, DEK + 1.60), (-0.95, 3.2, DEK + 1.40)),
    (51.0, (0.05, 8.35, DEK + 1.50), (0.06, 7.55, DEK + 0.70)),   # menunduk grip
    (56.0, (-0.10, 8.30, DEK + 1.48), (0.08, 7.40, DEK + 1.10)),  # wajah bisik
    (62.0, (-0.08, 8.25, DEK + 1.46), (0.08, 7.40, DEK + 1.08)),
    (62.4, (-0.02, 8.22, DEK + 1.50), (0.08, 7.40, DEK + 1.08)),
    (63.0, (0.18, 8.14, DEK + 1.60), (-0.9, 10.2, DEK + 0.95)),  # whip 14 frame
    (64.2, (0.25, 8.10, DEK + 1.62), (-0.35, 10.90, DEK + 0.78)), # berbalik: pantulan
    (66.0, (0.25, 8.10, DEK + 1.62), (-0.35, 10.90, DEK + 0.78)),
    (70.0, (0.23, 8.18, DEK + 1.60), (-0.35, 10.90, DEK + 0.80)),
]
# anak digenggam: (t, x, y, yaw)
TREK_ANAK = [
    (0.0, 0.02, 7.95, -0.55), (6.0, 0.08, 7.80, -0.55),
    (36.0, 0.08, 7.80, -0.55), (46.0, 0.08, 7.40, -0.45),   # jalan pelan lega
    (62.0, 0.08, 7.40, -0.35),
    (66.0, 0.42, 9.20, math.pi - 0.30),                      # memutar ikut ayah
    (70.0, 0.42, 9.20, math.pi - 0.30),
]
# lengan kiri anak menunjuk: antisipasi turun kecil, naik overshoot, settle
TREK_TUNJUK = [(0.0, 0.10), (1.1, 0.22), (2.0, -1.98), (2.7, -1.80),
               (12.0, -1.80), (14.0, -0.55), (36.0, -0.55), (39.0, -0.05),
               (70.0, -0.05)]
# kereta pantulan: (t, x, visibilitas) — meluncur sejajar fasad, berhenti,
# emisi+alfa naik saat muncul, turun hilang saat lega palsu
TREK_KERETA_X = [(0.0, 4.5), (7.5, 4.5), (12.0, 2.2), (18.0, 0.4),
                 (20.5, -0.18), (22.0, 0.0), (30.0, 0.0), (36.0, -1.6),
                 (70.0, 1.6)]
TREK_KERETA_VIS = [(0.0, 0.0), (7.5, 0.0), (11.0, 0.55), (14.0, 0.85), (17.0, 1.0),
                   (30.0, 1.0), (35.5, 0.0), (70.0, 0.0)]

def atur_frame(t):
    # --- anak digenggam ---
    ax = trek(t, [(k[0], k[1]) for k in TREK_ANAK])
    ay = trek(t, [(k[0], k[2]) for k in TREK_ANAK])
    yaw = trek(t, [(k[0], k[3]) for k in TREK_ANAK])
    jalan = seg(t, 36, 46) * (1 - seg(t, 44, 46)) + seg(t, 62, 66) * (1 - seg(t, 65, 66))
    bob = napas(t, 0.7) + abs(math.sin(math.pi * 1.9 * t)) * 0.010 * jalan
    # v2: anak menarik tangan ayah (denyut pendek, tempo anak) + condong badan
    tarik = denyut(t, 1.2, 1.6) + 0.8 * denyut(t, 8.6, 1.4) + 0.7 * denyut(t, 38.5, 1.5)
    ay = ay - 0.045 * tarik
    anak["root"].location = (ax + ayun(t, 0.42, 1.1, 0.008), ay, DEK + bob)
    anak["root"].rotation_euler = (-0.10 * tarik + goyang(t, 1.3) * 0.6,
                                   0.05 * tarik + goyang(t, 2.9) * 0.5, yaw)
    for ob, loc0 in kepang_anak:   # kepang/pita menyusul gerak kepala (delay)
        ob.location = loc0 + Vector((ayun(t - 0.18, 0.9, 2.0, 0.012),
                                     ayun(t - 0.18, 1.3, 0.5, 0.010),
                                     abs(ayun(t - 0.22, 1.9, 0.0, 0.012)) * jalan))
    _tunjuk = trek(t, TREK_TUNJUK)
    pivot_anak.rotation_euler = (_tunjuk, 0, -_tunjuk * 0.30)  # lengan miring keluar agar terbaca menunjuk dari belakang
    # kepala anak: ke ayah saat hook/dialog, ke kaca saat fenomena,
    # miring pelan tidak wajar sesudah 51 (bisikan dingin)
    kepala_yaw = (1.00 * seg(t, 0.5, 2.0) * (1 - seg(t, 6, 8))
                  + 0.65 * seg(t, 24, 27) * (1 - seg(t, 30, 33))
                  + 0.75 * seg(t, 38, 42) * (1 - seg(t, 46, 49))
                  + 0.85 * seg(t, 51, 56))
    kepala_miring = 0.16 * seg(t, 54, 60)
    kepala_anak.rotation_euler = (kepala_x0 + goyang(t, 2.1) * 0.4,
                                  kepala_miring, kepala_yaw)

    # --- tangan POV mengikuti titik genggam persis tiap frame ---
    grip = Vector((ax, ay, DEK + bob)) + Matrix.Rotation(yaw, 4, "Z") @ grip_lokal
    remas = 0.012 * seg(t, 15, 16) * (1 - seg(t, 18, 19)) \
        + 0.015 * seg(t, 51, 53)
    pov["root"].location = grip + Vector((0, remas, 0))
    pov["root"].rotation_euler = (0, 0, yaw * 0.45)

    # --- anak pantulan: diam menatap, hanya napas sangat kecil ---
    pantulan["root"].location = (-0.40 + ayun(t, 0.13, 3.1, 0.010), 10.90,
                                 DEK + napas(t, 4.0) * 0.4)
    pantulan["root"].rotation_euler = (ayun(t, 0.11, 0.7, 0.015), 0, 0.06)
    pantulan["kepala"].rotation_euler = (
        ayun(t, 0.09, 1.9, 0.03), 0.30 * seg(t, 58, 66) + ayun(t, 0.07, 4.2, 0.02),
        ayun(t, 0.10, 2.6, 0.05))

    # --- kerumunan ---
    for i, o in enumerate(orang):
        goy = goyang(t, o["seed"]) * 0.5
        if o["peran"] == "warga1":
            # berbalik menghadap ayah + menunjuk ke belakang ayah 46-51
            putar = seg(t, 46.5, 49.5)
            yaw_o = math.pi * putar + math.sin(putar * math.pi) * 0.06 * (1 - putar)
            o["root"].location = (o["x"], o["y"], DEK + napas(t, o["seed"]))
            o["root"].rotation_euler = (goy, goyang(t, o["seed"] * 2) * 0.5, yaw_o)
            o["pivot"].rotation_euler = (-1.78 * seg(t, 47.5, 50.0), 0, 0)
            o["kepala"].rotation_euler.x = o["kepala_x0"] \
                - 0.12 * seg(t, 9, 13) * (1 - seg(t, 31, 36)) \
                + goyang(t, o["seed"] * 5) * 0.4
        else:
            sd = o["seed"]
            tempo = 0.30 + (sd % 5) * 0.045          # tempo tiap orang beda
            fase = sd * 1.37
            # bisik ke tetangga: condong + kepala menoleh, bergantian tidak serempak
            bisik = denyut(t, 13.0 + (sd % 7) * 1.9, 2.6) \
                + denyut(t, 33.0 + (sd % 5) * 2.3, 2.4)
            arah_bisik = 1 if sd % 2 else -1
            geser = ayun(t, tempo, fase, 0.016)      # pindah berat badan
            o["root"].location = (o["x"] + geser, o["y"] + ayun(t, tempo * 0.7, fase, 0.010),
                                  DEK + napas(t, sd * 1.7) + abs(ayun(t, tempo, fase, 0.006)))
            _np = 1 + 0.012 * math.sin(2 * math.pi * t / (2.5 + (sd % 5) * 0.3) + fase)
            o["root"].scale = (_np, _np, 1.0)
            o["root"].rotation_euler = (
                goy + ayun(t, tempo * 0.8, fase + 1, 0.020),
                arah_bisik * 0.07 * bisik + ayun(t, tempo, fase, 0.026),
                ayun(t, tempo * 0.6, fase + 2, 0.030))
            tunda = 0.1 * abs(o["y"] - 8.0) + (sd % 7) * 0.09  # gelombang 0,1 dtk/m
            dongak = 0.20 * seg(t, 8.5 + tunda, 10.0 + tunda) \
                * (1 - seg(t, 31 + tunda * 0.5, 34 + tunda * 0.5))
            o["kepala"].rotation_euler.x = o["kepala_x0"] - dongak \
                + ayun(t, tempo * 1.15, fase + 0.6, 0.035)
            o["kepala"].rotation_euler.z = arah_bisik * 0.55 * bisik \
                + ayun(t, tempo * 0.9, fase + 3, 0.060)
            o["kepala"].rotation_euler.y = ayun(t, tempo * 0.75, fase + 4, 0.030)
            if o["pivot"] is not None:
                if o["pose"] == "memotret":
                    # HP terangkat bergelombang + overshoot pegas, turun lega palsu
                    t_angkat = 8.8 + 0.1 * abs(o["y"] - 8.0) + (sd % 7) * 0.09
                    angkat = pegas(t, t_angkat, 1.15) \
                        * (1 - seg(t, 30.5 + (i % 8) * 0.55, 34.5 + (i % 8) * 0.55))
                    bidik = ayun(t, 0.55 + (sd % 4) * 0.09, fase, 0.045) * angkat
                    o["pivot"].rotation_euler = (0.78 * (1 - angkat) + bidik, 0,
                                                 ayun(t, 0.48, fase + 1, 0.05) * angkat)
                else:
                    # menunjuk ke kaca / melambai kecil, denyut bergantian
                    tunjuk = denyut(t, 10.5 + 0.1 * abs(o["y"] - 8.0) + (sd % 8) * 0.8, 3.0) \
                        + 0.8 * denyut(t, 20.0 + (sd % 6) * 1.9, 2.8) \
                        + 0.6 * denyut(t, 47.0 + (sd % 5) * 2.1, 2.6)
                    o["pivot"].rotation_euler = (
                        -1.55 * min(1.0, tunjuk) + ayun(t, tempo * 1.2, fase, 0.03),
                        0, arah_bisik * 0.22 * min(1.0, tunjuk))

    # --- penyeberang jalan bawah: jalan menyamping, bob langkah, menoleh ---
    for o in penyeberang:
        sd = o["seed"]
        berhenti = seg(t, 11 + (sd % 5), 14 + (sd % 5)) * (1 - seg(t, 32, 37))
        laju = 0.85 * (1 - 0.92 * berhenti)
        x = o["x0"] + o["arah"] * (0.85 * t - 0.78 * max(0.0, min(t, 35.0) - 12.0)
                                   * seg(t, 12, 16))
        langkah = abs(math.sin(math.pi * 1.7 * t + sd)) * 0.007 * (laju / 0.85)
        o["root"].location = (x, o["y"], -0.05 + langkah)  # tanah seberang trotoar
        o["root"].rotation_euler = (ayun(t, 1.7, sd, 0.03) * (laju / 0.85), 0,
                                    o["arah"] * math.pi / 2
                                    + ayun(t, 0.5, sd * 2, 0.04))
        o["kepala"].rotation_euler.x = o["kepala_x0"] - 0.22 * berhenti
        o["kepala"].rotation_euler.z = ayun(t, 0.4, sd * 3, 0.18) * (1 - berhenti)

    # --- pelintas lensa: memotong foreground tiap ~5 dtk, bergantian arah ---
    for j, o in enumerate(pelintas):
        sd = o["seed"]
        siklus = 15.0
        u = ((t + j * 5.0) % siklus) / siklus       # 0..1, aktif u<0,22 (3,3 dtk)
        arah = 1 if (int((t + j * 5.0) // siklus) + j) % 2 == 0 else -1
        if u < 0.22:
            px = arah * (-2.6 + 5.2 * (u / 0.22))
            py = 6.55 + 0.35 * math.sin(u / 0.22 * math.pi) + j * 0.22
            langkah = abs(math.sin(math.pi * 2.0 * t + sd)) * 0.012
            o["root"].location = (px, py, DEK + langkah)
            o["root"].rotation_euler = (ayun(t, 2.0, sd, 0.035), 0,
                                        arah * math.pi / 2 + ayun(t, 0.6, sd, 0.05))
            o["kepala"].rotation_euler.z = -arah * 0.35 * seg(t, 9, 14) * (1 - seg(t, 31, 36))
            o["kepala"].rotation_euler.x = o["kepala_x0"] - 0.18 * seg(t, 9, 14) * (1 - seg(t, 31, 36))
            for ob in o["root"].children_recursive:
                ob.hide_render = False
        else:
            for ob in o["root"].children_recursive:
                ob.hide_render = True
            o["root"].location = (arah * 3.2, 6.6 + j * 0.22, DEK)

    # --- kereta pantulan di permukaan fasad kaca ---
    vis = trek(t, TREK_KERETA_VIS)
    kx = trek(t, TREK_KERETA_X)
    kereta["root"].location = (kx, KACA_Y + 0.19, 14.2)
    for ob in kereta["semua"]:
        ob.hide_render = vis < 0.02 or bool(ob.get("sembunyi_selalu"))
    for em_n, kuat0, mx_n, alfa0 in mat_kereta:
        em_n.inputs["Strength"].default_value = kuat0 * (0.12 + 0.88 * vis)
        mx_n.inputs["Fac"].default_value = alfa0 * vis

    # --- kamera POV handheld ---
    cam_pos = trek(t, [(k[0], k[1]) for k in TREK_KAMERA])
    target = trek(t, [(k[0], k[2]) for k in TREK_KAMERA])
    gemetar = 0.35 + 1.5 * seg(t, 12, 18) * (1 - seg(t, 30, 37)) \
        + 1.1 * seg(t, 46, 54) * (1 - seg(t, 62, 66)) \
        + 3.2 * denyut(t, 51.0, 0.9) + 3.6 * denyut(t, 62.2, 1.0)  # hentak twist
    cam_pos = cam_pos + Vector((
        math.sin(2 * math.pi * 0.47 * t) * 0.012 * gemetar,
        0, math.sin(2 * math.pi * 0.63 * t + 1) * 0.010 * gemetar))
    target = target + Vector((
        math.sin(2 * math.pi * 0.39 * t + 2) * 0.05 * gemetar, 0,
        math.sin(2 * math.pi * 0.53 * t) * 0.04 * gemetar))
    roll = goyang(t, 0.5) * gemetar
    cam_data.lens = 25 * (1 + 0.62 * seg(t, 9.0, 12.5) * (1 - seg(t, 13.5, 16.0))
                          + 0.45 * seg(t, 37.0, 40.0) * (1 - seg(t, 43.0, 46.0)))
    bpy.context.scene.view_settings.exposure = trek(t, [
        (0.0, 0.32), (29.0, 0.40), (37.0, 0.58), (47.0, 0.66), (54.0, 0.78), (70.0, 0.62)])
    cam.location = cam_pos
    q = (target - cam_pos).to_track_quat("-Z", "Y")
    if roll:
        q = q @ Matrix.Rotation(roll, 4, "Z").to_quaternion()
    cam.rotation_euler = q.to_euler()
    isi.location = cam_pos + Vector((-0.5, -0.4, 0.35))
    # v2: cahaya pantulan kereta menyapu dek + lampu berkedip halus saat reveal
    sapuan.location = (kx * 0.55, -6.5, 10.5)
    ld2.energy = 260 * vis
    kedip = 1 - 0.35 * denyut(t, 12.2, 1.6) * (0.5 + 0.5 * math.sin(2 * math.pi * 7 * t)) \
        - 0.30 * denyut(t, 62.4, 1.4) * (0.5 + 0.5 * math.sin(2 * math.pi * 6 * t))
    ld.energy = 22 * kedip

    # --- kedip mata sebelum lompatan emosi + cut to black ekor ---
    kedip_mata = (50.90 <= t < 51.20) or (62.05 <= t < 62.35)
    if kedip_mata or t >= CUT_BLACK:
        bidang_hitam.hide_render = False
        bidang_hitam.location = cam_pos + (target - cam_pos).normalized() * 0.5
        bidang_hitam.rotation_euler = cam.rotation_euler
    else:
        bidang_hitam.hide_render = True

# ---------- render setup Eevee (setelan final episode) ----------
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH" if "--workbench" in argv else "BLENDER_EEVEE_NEXT"
ee = sc.eevee
for _k, _v in (("taa_render_samples", int(arg("--taa", "4"))), ("use_shadow", "--noshadow" not in argv),
               ("shadow_ray_count", 1), ("shadow_step_count", 6),
               ("use_raytracing", False)):
    if hasattr(ee, _k):
        try:
            setattr(ee, _k, _v)
        except Exception:
            pass
sc.view_settings.view_transform = "Standard"
if "--workbench" in argv:
    sc.display.shading.light = "FLAT"
    sc.display.shading.color_type = "TEXTURE"
sc.render.resolution_x = RES_X
sc.render.resolution_y = int(RES_X * 1280 / 720)
sc.render.resolution_percentage = 100
sc.render.film_transparent = False

def render_satu(i, path, fmt="JPEG"):
    atur_frame(i / FPS)
    bpy.context.view_layer.update()
    sc.render.image_settings.file_format = fmt
    if fmt == "JPEG":
        sc.render.image_settings.quality = 90
    sc.render.filepath = path
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    return time.time() - t0

if "--audit" in argv:
    import audit_anti_tembus as AAT
    idx = argv.index("--audit")
    frames = [int(v) for v in argv[idx + 1:] if v.isdigit()]
    for i in frames:
        atur_frame(i / FPS)
        bpy.context.view_layer.update()
        _cam = sc.camera
        sc.camera = None
        temuan = AAT.audit_shot(karakter=karakter, kamera=None, duduk=duduk,
                                label=f"ep01-f{i}")
        sc.camera = _cam
        print(f"AUDIT frame={i} t={i/FPS:.2f} temuan={len(temuan)}", flush=True)
        for x in temuan:
            print("  AUDIT:", x, flush=True)
    sys.exit(0)

if "--still" in argv:
    idx = argv.index("--still")
    t_still, path = float(argv[idx + 1]), argv[idx + 2]
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    dt = render_satu(round(t_still * FPS), path, fmt="PNG")
    print(f"STILL t={t_still} -> {path} ({dt:.1f} dtk)", flush=True)
    sys.exit(0)

if "--stills" in argv:
    idx = argv.index("--stills")
    ts = [float(v) for v in argv[idx + 1].split(",")]
    outd = argv[idx + 2]
    os.makedirs(outd, exist_ok=True)
    for t_still in ts:
        dt = render_satu(round(t_still * FPS),
                         os.path.join(outd, f"still-{t_still:g}.png"), fmt="PNG")
        print(f"STILL t={t_still} ({dt:.1f} dtk)", flush=True)
    sys.exit(0)

if "--bench" in argv:
    i = int(arg("--bench"))
    os.makedirs(OUTDIR, exist_ok=True)
    dt = render_satu(i, os.path.join(OUTDIR, f"bench{i:04d}.jpg"))
    print(f"BENCH frame={i} t={i/FPS:.2f} render={dt:.2f} dtk/frame "
          f"res={RES_X}x{sc.render.resolution_y} taa={arg('--taa', '4')}",
          flush=True)
    sys.exit(0)

idx = argv.index("--frame")
f0, f1 = int(argv[idx + 1]), int(argv[idx + 2])
assert 0 <= f0 <= f1 < TOTAL_FRAME, f"frame di luar 0..{TOTAL_FRAME - 1}"
os.makedirs(OUTDIR, exist_ok=True)
t0 = time.time()
for n, i in enumerate(range(f0, f1 + 1)):
    render_satu(i, os.path.join(OUTDIR, f"f{i:04d}.jpg"))
    if n % 24 == 0 or n == f1 - f0:
        print(f"FRAME {i} selesai {n+1}/{f1-f0+1} ({time.time()-t0:.1f} dtk)",
              flush=True)
print(f"RENDER_SELESAI frame={f0}..{f1} jumlah={f1-f0+1} "
      f"total={time.time()-t0:.1f} dtk", flush=True)
