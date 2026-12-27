"""GARIS TERAKHIR Ep01 "Kereta yang Belum Datang" — animasi episode penuh.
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
]
orang = []
for x, y, seed, pose, peran in data_orang:
    r = kerumunan.buat_orang_kerumunan(lokasi=(0, 0, 0), rotasi_z=0.0,
                                       seed=seed, pose=pose)
    piv = None
    if pose == "memotret" or peran == "warga1":
        lengan = [o for o in r["semua"] if o.type == "MESH" and any(
            k in o.name for k in ("lengan", "hp", "telapak", "jari",
                                  "jempol", "tangan_bawah"))]
        tinggi = r["root"].get("tinggi", 1.7)
        piv = pivot_lengan(r["root"], lengan, (0, 0, 0.79 * tinggi),
                           f"PIVOT_lengan_{seed}")
    orang.append({"root": r["root"], "kepala": r["kepala"], "x": x, "y": y,
                  "seed": seed, "pose": pose, "peran": peran, "pivot": piv,
                  "kepala_x0": r["kepala"].rotation_euler.x})

karakter = [anak["root"].name, pov["root"].name, pantulan["root"].name] + \
           [o["root"].name for o in orang]
duduk = {pov["root"].name}

# isian hangat mengikuti kamera agar wajah anak terbaca
ld = bpy.data.lights.new("IsiWajah", "POINT")
ld.energy = 22
ld.color = (1.0, 0.8, 0.62)
isi = bpy.data.objects.new("IsiWajah", ld)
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
    (13.0, (0.00, 8.70, DEK + 1.60), (0.0, -16, 9.8)),     # kerumunan memotret
    (15.0, (0.05, 8.65, DEK + 1.64), (0.0, -24, 13.0)),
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
    (66.0, (0.25, 8.10, DEK + 1.62), (-0.35, 10.90, DEK + 0.78)), # berbalik: pantulan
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
    anak["root"].location = (ax, ay, DEK + bob)
    anak["root"].rotation_euler = (goyang(t, 1.3) * 0.6,
                                   goyang(t, 2.9) * 0.5, yaw)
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
    pantulan["root"].location = (-0.40, 10.90, DEK + napas(t, 4.0) * 0.4)
    pantulan["root"].rotation_euler = (0, 0, 0.06)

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
            o["root"].location = (o["x"], o["y"], DEK + napas(t, o["seed"] * 1.7))
            o["root"].rotation_euler = (goy, goyang(t, o["seed"] * 2) * 0.6,
                                        goyang(t, o["seed"] * 3) * 0.4)
            dongak = 0.16 * seg(t, 8.5 + i * 0.4, 12.5 + i * 0.4) \
                * (1 - seg(t, 31 + i * 0.3, 36 + i * 0.3))
            o["kepala"].rotation_euler.x = o["kepala_x0"] - dongak \
                + goyang(t, o["seed"] * 5) * 0.4
            if o["pivot"] is not None:
                # HP: rendah -> terangkat memotret -> turun saat lega palsu
                angkat = seg(t, 9.0 + i * 0.55, 12.5 + i * 0.55) \
                    * (1 - seg(t, 31.0 + i * 0.5, 35.5 + i * 0.5))
                o["pivot"].rotation_euler = (0.78 * (1 - angkat), 0, 0)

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
        + 1.1 * seg(t, 46, 54) * (1 - seg(t, 62, 66))
    cam_pos = cam_pos + Vector((
        math.sin(2 * math.pi * 0.47 * t) * 0.012 * gemetar,
        0, math.sin(2 * math.pi * 0.63 * t + 1) * 0.010 * gemetar))
    target = target + Vector((
        math.sin(2 * math.pi * 0.39 * t + 2) * 0.05 * gemetar, 0,
        math.sin(2 * math.pi * 0.53 * t) * 0.04 * gemetar))
    roll = goyang(t, 0.5) * gemetar
    cam.location = cam_pos
    q = (target - cam_pos).to_track_quat("-Z", "Y")
    if roll:
        q = q @ Matrix.Rotation(roll, 4, "Z").to_quaternion()
    cam.rotation_euler = q.to_euler()
    isi.location = cam_pos + Vector((-0.5, -0.4, 0.35))

    # --- cut to black ekor ---
    if t >= CUT_BLACK:
        bidang_hitam.hide_render = False
        bidang_hitam.location = cam_pos + (target - cam_pos).normalized() * 0.5
        bidang_hitam.rotation_euler = cam.rotation_euler
    else:
        bidang_hitam.hide_render = True

# ---------- render setup Eevee (setelan final episode) ----------
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT"
ee = sc.eevee
for _k, _v in (("taa_render_samples", int(arg("--taa", "4"))), ("use_shadow", True),
               ("shadow_ray_count", 1), ("shadow_step_count", 6),
               ("use_raytracing", False)):
    if hasattr(ee, _k):
        try:
            setattr(ee, _k, _v)
        except Exception:
            pass
sc.view_settings.view_transform = "Standard"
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
