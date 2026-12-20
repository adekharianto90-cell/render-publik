#!/usr/bin/env python3
"""Kenapa Pak Darto Selalu Menyiram Jalan Tanah di Depan Rumahnya
Setiap Sore? (tanpa payoff)
Animasi penuh dari desa_gaya_asalmula.blend gaya Asal Mula, gang tanah
depan rumah_03, sore hangat. Pola sawit-tandan-terakhir/bebek-jalan-
belakang: posisi + fase langkah fungsi waktu absolut kontinu antar-
shot (tidak reset; satu-satunya lompatan = penutup "sejak itu" chunk
14), pose-to-pose referensi rqLAvldtd6A (pose kunci tahan 0,4-1,0 dtk
berpindah tegas, swap ekspresi 1 frame, kamera orbit/pan/dolly lambat
tidak diam total lalu hard cut), lengan menyatu bahu, wajah terbaca
medium, mulut tertawa tanpa gigi (perintah Yang Mulia 20 Des 13:07).
Perbaikan cacat still: tetesan percikan kecil membusur (bukan bola),
PERBAIKAN 20 Des 16:44: ember tidak berkedip (ember_update sesudah
manusia_update; sebelumnya posisi aktor basi frame pertama tiap restart
chunk 25 frame), paruh ayam/pipit ujung ke depan, anti-tembus jalur
karakter/hewan digeser + ayam/pipit hanya tampil di shot-nya, debu
asap tipis pipih transparan, tangan anak IK memegang grip setang.
PERBAIKAN 20 Des 22:01: tangan anak sepeda melayang di atas grip
39,5-43,5 dtk -> IK dihitung di ruang badan (rotasi lengan lokal
sebelumnya memakai arah dunia, padahal badan condong -24 derajat)
+ offset pusat tangan; pusat tangan tepat di pusat grip tiap frame.
PERBAIKAN 20 Des 17:51: Pak Darto duduk menembus bangku (dasar torso
z0,384 memotong papan atas z0,485 + kaki stick memotong papan) ->
papan bangku diturunkan (atas z0,40), pose_duduk permanen dikoreksi
(kontak pantat), Darto duduk di tepi depan bangku x4,03 kaki bebas
papan telapak di tanah. Anak sepeda utuh
dalam frame, ayam tidak menutupi ember, gang diberi rumpun rumput/
bunga/batu/retak tanah agar tidak polos. Anti-tembus semua kecuali
air; genangan di bawah bibir tanah, riak nyata; sepeda roda berjari-
jari berputar sebanding laju, tidak bergeser sendiri; debu hanya di
tanah kering, tanah lembap menggelap. Gerak diikat batas shot bernama
di timeline.json (bobot_detik).
Mode:
  blender -b <blend> --python animasi.py -- slim
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES WIDTH FRAME...
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu ~/workspace/desa-tetap.
"""
import json, math, os, random, sys
import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.expanduser("~/workspace/desa-tetap"))
import gaya_asalmula as G

FPS = 24
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.transparent_max_bounces = 8
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

# ---------- cahaya sore hangat (sama still yang disetujui) ----------
w = scene.world; w.use_nodes = True
# latar langit biru sore polos (HDR desa terbaca kuning membara di gang)
w.node_tree.nodes.clear()
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
BG = [_bg]
SUN = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
for o in SUN:
    o.data.angle = math.radians(4)
    o.rotation_euler = Vector((0.8, -0.25, -0.45)).normalized().to_track_quat("-Z", "Y").to_euler()

def cahaya(tg, total_detik):
    # sore hangat -> senja sedikit lebih dalam, tetap terang terbaca
    u = max(0.0, min(1.0, tg / max(1.0, total_detik)))
    if BG:
        BG[0].inputs[0].default_value = (0.30 - 0.05 * u, 0.50 - 0.07 * u,
                                         0.85 - 0.10 * u, 1)
        BG[0].inputs[1].default_value = 0.55 - 0.07 * u
    for o in SUN:
        o.data.energy = 3.4 - 0.55 * u
        o.data.color = (1.0, 0.72 - 0.08 * u, 0.45 - 0.07 * u)

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam

def mat_simple(nama, warna, rough=0.4, emit=0.0, alpha=None):
    m = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    m.use_nodes = True
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Base Color"].default_value = (*warna, 1)
    bs.inputs["Roughness"].default_value = rough
    if alpha is not None:
        bs.inputs["Alpha"].default_value = alpha
        m.surface_render_method = 'DITHERED'
    if emit:
        bs.inputs["Emission Color"].default_value = (*warna, 1)
        bs.inputs["Emission Strength"].default_value = emit
    return m

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def bump(u, c, w=0.30):
    return _ss((u - (c - w)) / (w * 0.7)) * (1 - _ss((u - (c + w * 0.3)) / (w * 0.7)))

def pose_tahan(tg, periode=0.55):
    """Pose-to-pose rqLAvldtd6A: waktu gestur ditahan 0,4-1,0 dtk lalu
    berpindah tegas (transisi ~0,12 dtk di akhir periode)."""
    k = math.floor(tg / periode); f = tg / periode - k
    return (k + _ss((f - 0.78) / 0.22)) * periode

def buat_obj(kind, nama, loc, scale, material, parent=None, rot=(0, 0, 0)):
    """Objek prosedural via mesh langsung (bpy.ops primitif sangat
    lambat di scene desa 11,5 ribu objek)."""
    return G.add_mesh(nama, kind, parent, loc, scale, rot, material)

# objek prosedural sesi lama dibuang, dibuat baru yang benar
for _o in list(bpy.data.objects):
    if _o.name.startswith(("awan_ds", "daun_jatuh_ds", "kupu_ds",
                           "tetes_kecil", "debu_kecil", "ciprat_kecil",
                           "rumpun_gang", "bunga_gang", "retak_gang",
                           "batu_gang_ds", "burung_jauh_ds", "pot_teras")):
        bpy.data.objects.remove(_o, do_unlink=True)
# percikan bola besar + debu gumpal + ciprat still disembunyikan:
# diganti tetesan kecil membusur animasi di bawah
for _o in bpy.data.objects:
    if ("_aliran" in _o.name or "_tetes" in _o.name
            or _o.name.startswith("DS_debu_gumpal")
            or "_ciprat" in _o.name):
        _o.hide_render = True

rng = random.Random(20)

# ---------- gang tidak polos: rumpun rumput nyata, bunga, batu, retak ----------
RUMPUN_GANG = []
for i in range(12):
    y = -17.4 + i * 0.95 + rng.uniform(-0.15, 0.15)
    barat = i % 2 == 0
    x = 1.98 + rng.uniform(-0.06, 0.06) if barat else 4.62 + rng.uniform(-0.05, 0.05)
    RUMPUN_GANG.append(G.buat_semak_nyata(
        f"rumpun_gang_{i:02d}", (x, y, 0.01),
        rng.uniform(0.10, 0.15) if barat else rng.uniform(0.15, 0.23),
        rng.uniform(0.15, 0.22) if barat else rng.uniform(0.22, 0.34),
        200 + i, daun=64))
m_bunga = [mat_simple("DS_BungaMerah", (0.85, 0.25, 0.30), 0.8),
           mat_simple("DS_BungaKuning", (0.95, 0.75, 0.20), 0.8),
           mat_simple("DS_BungaUngu", (0.60, 0.40, 0.85), 0.8)]
m_batang = mat_simple("DS_BatangBunga", (0.25, 0.50, 0.20), 0.9)
for i in range(26):
    y = rng.uniform(-17.5, -6.5)
    x = rng.choice((2.18, 4.55)) + rng.uniform(-0.08, 0.08)
    buat_obj("sphere", f"bunga_gang_{i:02d}", (x, y, rng.uniform(0.10, 0.19)),
             (0.022, 0.022, 0.018), m_bunga[i % 3])
    buat_obj("sphere", f"bunga_gang_batang_{i:02d}", (x, y, 0.06),
             (0.008, 0.008, 0.06), m_batang)
m_batu = mat_simple("DS_BatuGang", (0.26, 0.25, 0.23), 0.95)
for i in range(18):
    s = rng.uniform(0.04, 0.09)
    buat_obj("sphere", f"batu_gang_ds_{i:02d}",
             (rng.uniform(2.4, 4.3), rng.uniform(-17.5, -6.5), 0.025),
             (s, s * 0.8, s * 0.45), m_batu)
# retak tanah kering (segmen utara + selatan yang belum disiram)
m_retak = mat_simple("DS_RetakTanah", (0.14, 0.09, 0.05), 1.0)
for i in range(22):
    y = rng.choice((rng.uniform(-8.8, -6.4), rng.uniform(-17.8, -14.6)))
    buat_obj("box", f"retak_gang_{i:02d}", (rng.uniform(2.6, 4.1), y, 0.028),
             (rng.uniform(0.14, 0.34), 0.016, 0.006), m_retak,
             rot=(0, 0, rng.uniform(0, math.pi)))
# pot bunga di teras rumah Darto
m_pot = mat_simple("DS_PotTeras", (0.70, 0.35, 0.20), 0.9)
for i, (px, py) in enumerate(((4.62, -11.2), (4.62, -13.8), (4.62, -15.0))):
    G.cone(f"pot_teras_{i}", None, (px, py, 0.13), 0.13, 0.17, 0.26, m_pot)
    RUMPUN_GANG.append(G.buat_semak_nyata(
        f"rumpun_gang_pot_{i}", (px, py, 0.24), 0.16, 0.30, 300 + i, daun=64))

# bangku teras: sumbu panjang utara-selatan (kaki duduk tidak menembus papan)
# digeser ke barat x4,12 agar torso Darto duduk tidak menembus pagar timur
_bangku = bpy.data.objects.get("DS_bangku_teras")
if _bangku:
    _bangku.rotation_euler = (0, 0, math.pi / 2)
    _bangku.location.x = 4.12
    # papan terlalu tinggi untuk rig (atas z0,485 vs dasar torso duduk
    # z0,384 = torso menembus papan, teguran Yang Mulia 20 Des 17:51):
    # turunkan papan+kaki, atas papan z0,40 kontak pantat, kaki bebas
    _papan = bpy.data.objects.get("DS_bangku_papan")
    if _papan:
        _papan.location.z = 0.335
    for _o in bpy.data.objects:
        if _o.name.startswith("DS_bangku_kaki"):
            _o.location.z = 0.15; _o.scale.z = 0.30

# --- perbaikan aset permanen (juga diterapkan ke desa tetap) ---
# paruh cone: ujung cone satuan di +Z; rotasi x negatif membuat ujung
# menghadap +Y (ke belakang/kepala) = paruh terbalik. Balik tandanya
# agar ujung paruh ke depan (-Y lokal) sedikit menunduk.
for _o in bpy.data.objects:
    if "_paruh" in _o.name and _o.type == 'MESH' and _o.rotation_euler.x < -1.2:
        _o.rotation_euler.x = -_o.rotation_euler.x
# bibir ember torus terlalu tebal + permukaan air berhimpit bibir:
# tipiskan bibir, turunkan air sedikit (tidak berkedip/z-fight)
for _n in ("DS_ember_darto", "DS_ember_rina"):
    _bibir = bpy.data.objects.get(_n + "_bibir")
    if _bibir:
        _bibir.scale = (0.205, 0.205, 0.16)
    _air = bpy.data.objects.get(_n + "_air")
    if _air:
        _air.location.z = 0.345
        _air.scale = (0.180, 0.180, 0.02)
# setang sepeda anak swept-back ke arah pengendara (grip y-0,42 -> -0,08)
# supaya tangan anak benar-benar mencapai + memegang grip
def _tube_ulang(nama, a, b):
    _o = bpy.data.objects.get(nama)
    if not _o:
        return
    _a, _b = Vector(a), Vector(b); _d = _b - _a
    _o.location = (_a + _b) / 2
    _o.rotation_mode = 'QUATERNION'
    _o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(_d.normalized())
    _o.scale.z = _d.length / 2
_tube_ulang("DS_sepeda_anak_tiang_stang", (0, -0.38, 0.62), (0, -0.04, 0.84))
_tube_ulang("DS_sepeda_anak_stang", (-0.25, -0.02, 0.85), (0.25, -0.02, 0.85))
for _sx in (-1, 1):
    _grip = None
    for _o in bpy.data.objects:
        if _o.name.startswith("DS_sepeda_anak_grip") and (_o.location.x > 0) == (_sx > 0):
            _grip = _o
    if _grip:
        _grip.location = (0.23 * _sx, -0.02, 0.85)

# ---------- awan jalan, daun jatuh, kupu-kupu, burung jauh ----------
AWAN = []
m_awan = mat_simple("DS_AwanSore", (0.99, 0.90, 0.84), 1.0, 0.10)
for i in range(6):
    root_a = bpy.data.objects.new(f"awan_ds_{i}", None)
    scene.collection.objects.link(root_a)
    root_a.location = (-60 + i * 16, 30 + (i % 3) * 12, 26 + (i % 2) * 5)
    for j in range(4):
        buat_obj("sphere", f"awan_ds_gumpal_{i}_{j}",
                 (j * 1.6 - 2.4, rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.3)),
                 (1.9, 1.1, 0.55), m_awan, parent=root_a)
    AWAN.append((root_a, root_a.location.x))
DAUN = []
m_daun = mat_simple("DS_DaunJatuh", (0.35, 0.58, 0.20), 0.8)
for i in range(7):
    o = buat_obj("sphere", f"daun_jatuh_ds_{i}", (2, -12, 2),
                 (0.035, 0.01, 0.05), m_daun)
    DAUN.append(o)
KUPU = []
for i, warna in enumerate(((0.98, 0.62, 0.12), (0.55, 0.40, 0.95))):
    kr = bpy.data.objects.new(f"kupu_ds_{i}", None)
    scene.collection.objects.link(kr)
    m_sayap = mat_simple(f"DS_KupuSayap{i}", warna, 0.7, 0.05)
    sayap = []
    for sx in (-1, 1):
        o = buat_obj("sphere", f"kupu_ds_sayap_{i}_{sx}", (0.075 * sx, 0, 0),
                     (0.085, 0.06, 0.008), m_sayap, parent=kr)
        sayap.append((o, sx))
    buat_obj("sphere", f"kupu_ds_badan_{i}", (0, 0, 0), (0.018, 0.07, 0.018),
             mat_simple("DS_KupuBadan", (0.15, 0.12, 0.10), 0.8), parent=kr)
    KUPU.append((kr, sayap))
BURUNG_JAUH = []
m_bj = mat_simple("DS_BurungJauh", (0.25, 0.28, 0.35), 0.9)
for i in range(3):
    kr = bpy.data.objects.new(f"burung_jauh_ds_{i}", None)
    scene.collection.objects.link(kr)
    sayap = []
    for sx in (-1, 1):
        o = buat_obj("sphere", f"burung_jauh_ds_sayap_{i}_{sx}",
                     (0.28 * sx, 0, 0), (0.30, 0.09, 0.02), m_bj, parent=kr)
        sayap.append((o, sx))
    BURUNG_JAUH.append((kr, sayap))

# tanaman bergoyang fase beda wilayah gang (batang kokoh tidak ikut:
# hanya rumput/bunga/semak/rumpun; pohon besar tidak dirotasi)
def _dekat_gang(o):
    p = o.matrix_world.translation
    return -6 < p.x < 14 and -26 < p.y < 0
RUMPUT = [(o, tuple(o.rotation_euler), o.matrix_world.translation.x,
           o.matrix_world.translation.y)
          for o in bpy.data.objects
          if (o.name.startswith("grass") or o.name.startswith("flower"))
          and o.type == 'MESH' and _dekat_gang(o)]
SEMAK_GOYANG = [(o, tuple(o.rotation_euler), o.location.x, o.location.y)
                for o in RUMPUN_GANG]
for _n in ("DS_semak_0", "DS_semak_1", "DS_semak_2"):
    _o = bpy.data.objects.get(_n)
    if _o:
        SEMAK_GOYANG.append((_o, tuple(_o.rotation_euler), _o.location.x, _o.location.y))
print("GOYANG rumput/bunga", len(RUMPUT), "semak/rumpun", len(SEMAK_GOYANG), flush=True)

# ---------- aktor & pose ----------
AKTOR = ("darto", "bu_rina", "anak_ngaji1", "anak_ngaji2")
def root(n):
    return bpy.data.objects["AM_" + n]

def _ancestors(o):
    p = o.parent
    while p:
        yield p; p = p.parent

def tampil(root_obj, on=True):
    for o in [root_obj] + list(root_obj.children_recursive):
        if any(a.name.startswith("wajah_") for a in [o] + list(_ancestors(o))):
            if not on:
                o.hide_render = True
            continue
        o.hide_render = not on

def hanya(aktor):
    for o in bpy.data.objects:
        if o.name.startswith("AM_") and o.parent is None:
            tampil(o, o.name[3:] in aktor)
    # aset cerita lain tidak tampil di cerita ini
    for nama in ("bebek_01", "anjing_kampung", "kandang_bebek",
                 "ikan_kecil_saluran", "riak_saluran", "burung_sore_sawah",
                 "kunang_senja_sawah", "musang_kecil"):
        r = bpy.data.objects.get(nama)
        if r:
            for o in [r] + list(r.children_recursive):
                o.hide_render = True
    for i in range(2, 9):
        r = bpy.data.objects.get(f"bebek_{i:02d}")
        if r:
            for o in [r] + list(r.children_recursive):
                o.hide_render = True
    for i in range(1, 13):
        r = bpy.data.objects.get(f"burung_sawit_{i:02d}")
        if r:
            for o in [r] + list(r.children_recursive):
                o.hide_render = True

def aset_tampil(nama, on=True):
    r = bpy.data.objects.get(nama)
    if r:
        for o in [r] + list(r.children_recursive):
            if "_aliran" in o.name or "_tetes" in o.name or "_ciprat" in o.name:
                o.hide_render = True
            else:
                o.hide_render = not on

# wajah ditegaskan agar emosi terbaca shot medium (pola bebek/sawit):
# mata/alis/mulut diperbesar, blush pipi senyum+tertawa; gigi atas-
# bawah perbaikan permanen tidak diubah bentuknya, hanya diskala utuh
def tegaskan_wajah():
    m_blush = mat_simple("DS_BlushPipi", (0.96, 0.55, 0.52), 0.9, 0.05)
    m_putih = mat_simple("DS_TitikCahayaMata", (1, 1, 1), 0.3, 0.35)
    for nama in AKTOR:
        r = bpy.data.objects.get("AM_" + nama)
        if not r or r.get("wajah_ditegaskan_ds"):
            continue
        r["wajah_ditegaskan_ds"] = 1
        for g in r.children_recursive:
            if not g.name.startswith("wajah_"):
                continue
            expr = g.name.split('.')[0][6:]
            for o in list(g.children):
                dasar = o.name.split('.')[0]
                if dasar == "mata":
                    k = 1.75 if expr == "kaget" else 1.45
                    o.scale = (o.scale.x * k, o.scale.y, o.scale.z * (k + 0.12))
                    buat_obj("sphere", "titik_cahaya_mata_ds",
                             (o.location.x - 0.016, o.location.y - 0.030,
                              o.location.z + 0.030),
                             (0.014, 0.008, 0.014), m_putih, parent=g)
                elif dasar == "alis":
                    o.scale = (o.scale.x * 1.35, o.scale.y, o.scale.z * 1.7)
                    if expr == "kaget":
                        o.location.z += 0.040
                        o.rotation_euler.z *= 1.7
                    elif expr == "senyum":
                        o.location.z += 0.018
                    elif expr == "netral":
                        o.location.z -= 0.012
                elif dasar == "mulut_senyum":
                    o.scale = (1.18, 1.0, 1.22); o.data.bevel_depth *= 1.3
                elif dasar == "mulut_o":
                    o.scale = (o.scale.x * 1.55, o.scale.y, o.scale.z * 1.55)
                elif dasar == "mulut_tertawa":
                    o.scale = (o.scale.x * 1.28, o.scale.y, o.scale.z * 1.22)
                elif dasar in ("gigi", "lidah"):
                    o.scale = (o.scale.x * 1.22, o.scale.y, o.scale.z * 1.18)
                elif dasar == "mata_pejam":
                    o.scale = (1.18, 1.0, 1.18); o.data.bevel_depth *= 1.8
                elif dasar in ("mulut_sedih", "mulut_datar"):
                    o.scale = (1.32, 1.0, 1.25); o.data.bevel_depth *= 1.7
                elif dasar == "hidung":
                    o.scale = tuple(v * 1.25 for v in o.scale)
            if expr in ("senyum", "tertawa"):
                for sx in (-1, 1):
                    buat_obj("sphere", "blush_pipi_ds",
                             (0.215 * sx, -0.318, -0.075),
                             (0.075, 0.020, 0.048), m_blush, parent=g)
tegaskan_wajah()
# tanpa gigi (Yang Mulia 20 Des 13:07): sisa objek gigi tersembunyi di
# blend tidak boleh muncul lagi saat set_expr membuka wajah tertawa
GIGI_OBJS = [o for o in bpy.data.objects if "gigi" in o.name.lower()]
for _o in GIGI_OBJS:
    _o.hide_render = True; _o.hide_viewport = True

# ---------- envelope gestur ----------
def kepala(r, tunduk=0, miring=0, toleh=0):
    G._parts(r)["kepala"].rotation_euler = (
        math.radians(tunduk), 0, math.radians(miring + toleh))

def condong(r, derajat):
    G._parts(r)["badan"].rotation_euler.x = math.radians(derajat)

def napas(r, t, amp=1.0):
    d = G._parts(r)
    d["badan"].location.z = 0.55 + math.sin(t * 2.3) * 0.012 * amp
    d["kepala"].rotation_euler.z += math.sin(t * 0.9) * 0.02 * amp

def tangan_dada(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-58 * k), math.radians(-32 * k), 0)

def tangan_mulut(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-128 * k), math.radians(-20 * k), 0)

def garuk_kepala(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-168 * k), math.radians(-40 * k), 0)

def angkat_tangan(r, k=1.0, sisi="kanan"):
    d = G._parts(r); sx = 1 if sisi == "kanan" else -1
    d["lengan_" + sisi].rotation_euler = (math.radians(-152 * k), math.radians(-16 * sx * k), 0)

def angkat_dua_tangan(r, k=1.0):
    d = G._parts(r)
    for sisi, sx in (("kiri", -1), ("kanan", 1)):
        d["lengan_" + sisi].rotation_euler = (
            math.radians(-14 * k), math.radians(-128 * sx * k), 0)

def bahu_angkat(r, k=1.0):
    d = G._parts(r)
    for sisi, sx in (("kiri", -1), ("kanan", 1)):
        d["lengan_" + sisi].rotation_euler = (
            math.radians(-28 * k), math.radians(-58 * sx * k), 0)

def tunjuk(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-88 * k), math.radians(-6 * k), 0)

def lambai(r, t, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (
        math.radians(-14 * k), math.radians(-138 * k) + math.sin(t * 5.2) * 0.30 * k, 0)

def tangan_dahi(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-142 * k), math.radians(-34 * k), 0)

def tertawa_besar(r, t, k=1.0):
    """Tertawa tanpa gigi: mulut terbuka merah gelap + lidah, tangan terangkat,
    kepala goyang, perut bergoyang (pose tahan via t pose_tahan)."""
    G.set_expr(r, "tertawa"); angkat_dua_tangan(r, k)
    kepala(r, tunduk=-9 * k, miring=7 * math.sin(t * 5.0) * k)
    d = G._parts(r)
    g = math.sin(t * 2 * math.pi * 2.6)
    d["badan"].scale = (1 + (0.05 + 0.03 * g) * k, 1 + (0.05 + 0.03 * g) * k,
                        1 - (0.04 + 0.03 * g) * k)
    d["badan"].location.z = 0.55 + abs(g) * 0.018 * k
    condong(r, (-4 + 3 * g) * k)

# ---------- interpolasi monoton (PCHIP) + jalur ----------
def pchip(keys):
    xs = [k[0] for k in keys]; ys = [k[1] for k in keys]
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    delta = [(ys[i + 1] - ys[i]) / h[i] if h[i] > 0 else 0.0
             for i in range(n - 1)]
    m = [0.0] * n
    m[0] = delta[0]; m[-1] = delta[-1]
    for i in range(1, n - 1):
        if delta[i - 1] * delta[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / delta[i - 1] + w2 / delta[i])
    def f(t):
        if t <= xs[0]:
            return ys[0]
        if t >= xs[-1]:
            return ys[-1]
        i = 0
        while i < n - 2 and t > xs[i + 1]:
            i += 1
        hh = h[i]; u = (t - xs[i]) / hh
        u2, u3 = u * u, u * u * u
        return ((2 * u3 - 3 * u2 + 1) * ys[i]
                + (u3 - 2 * u2 + u) * hh * m[i]
                + (-2 * u3 + 3 * u2) * ys[i + 1]
                + (u3 - u2) * hh * m[i + 1])
    return f

class Jalur:
    """Lintasan polyline (x, y, z); pos(s) -> posisi + heading derajat.
    Heading 0 = hadap -Y (selatan), -90 = barat (ke kamera gang)."""
    def __init__(self, titik):
        self.titik = titik
        self.cum = [0.0]
        for i in range(1, len(titik)):
            a, b = titik[i - 1], titik[i]
            self.cum.append(self.cum[-1] + math.dist(a[:2], b[:2]))
        self.total = self.cum[-1]
    def _pos(self, s):
        s = max(0.0, min(self.total, s))
        i = 0
        while i < len(self.cum) - 2 and s > self.cum[i + 1]:
            i += 1
        seg = self.cum[i + 1] - self.cum[i]
        u = (s - self.cum[i]) / seg if seg > 0 else 0.0
        a, b = self.titik[i], self.titik[i + 1]
        return tuple(a[k] + (b[k] - a[k]) * u for k in range(3))
    def pos(self, s):
        p = self._pos(s)
        pa, pb = self._pos(s - 0.25), self._pos(s + 0.25)
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]
        heading = math.degrees(math.atan2(dx, -dy)) if (dx or dy) else 0.0
        return p, heading

# ---------- shot list: (nama, jenis, setup, kamera loc/target/lens) ----------
# Kamera dari barat gang (jalan aspal) memandang timur: rumah krem atap
# terakota + pagar + semak nyata latar, gang tanah tengah frame.
SHOTS = []
def shot(nama, jenis, setup, loc, target, lens=42):
    SHOTS.append((nama, jenis, setup, loc, target, lens))

def _aset(ayam=False, pipit=False, sepeda=False, gayung_d=True, gayung_r=False,
          ember_r=True):
    for n in ("DS_ayam_coklat", "DS_ayam_putih", "DS_ayam_hitam", "DS_cacing"):
        aset_tampil(n, ayam)
    for n in ("DS_pipit_1", "DS_pipit_2", "DS_pipit_3", "DS_pipit_4"):
        aset_tampil(n, pipit)
    aset_tampil("DS_sepeda_anak", sepeda)
    aset_tampil("DS_gayung_darto", gayung_d)
    aset_tampil("DS_gayung_rina", gayung_r)
    aset_tampil("DS_ember_darto", True)
    aset_tampil("DS_ember_rina", ember_r)
    aset_tampil("DS_bangku_teras", True)
    aset_tampil("DS_gang", True)

def s_darto():
    hanya({"darto"}); _aset()
def s_darto_rina():
    hanya({"darto", "bu_rina"}); _aset()
def s_rina():
    hanya({"bu_rina"}); _aset(gayung_d=False)
def s_anak():
    hanya({"darto", "anak_ngaji1", "anak_ngaji2"}); _aset(sepeda=True)
def s_anak_rina():
    hanya({"bu_rina", "anak_ngaji1", "anak_ngaji2"}); _aset(sepeda=True, gayung_d=False)
def s_ayam():
    hanya({"darto"}); _aset(ayam=True, sepeda=True)
def s_pipit():
    hanya({"darto", "bu_rina"}); _aset(ayam=True, pipit=True, sepeda=True)
def s_duduk():
    hanya({"darto", "bu_rina", "anak_ngaji1", "anak_ngaji2"}); _aset(sepeda=True, gayung_d=False)
def s_dua_siram():
    hanya({"darto", "bu_rina", "anak_ngaji1", "anak_ngaji2"})
    _aset(ayam=True, pipit=True, sepeda=True, gayung_d=True, gayung_r=True)

# kamera kata pemicu: objek disebut -> langsung CU, hard cut 2,5-3,5 dtk
shot("01a_atas_desa_zoom_darto", "pembuka_atas", s_darto_rina, (0.6, -15.8, 2.2), (3.9, -11.4, 0.7), 40)
shot("01b_ember_gayung_siram_cu", "siram_cu", s_darto, (1.5, -13.4, 1.35), (3.85, -11.5, 0.65), 46)
shot("02a_rina_heran_tunjuk", "rina_heran", s_rina, (1.3, -18.6, 1.55), (4.05, -16.3, 0.9), 44)
shot("02b_rina_tertawa_buang_air", "rina_tertawa", s_rina, (1.5, -18.3, 1.6), (4.05, -16.3, 0.9), 46)
shot("03a_rina_tertawa_pagar", "rina_tertawa_pagar", s_darto_rina, (0.5, -18.2, 2.0), (4.05, -15.6, 0.8), 40)
shot("03b_darto_senyum_siram", "darto_senyum", s_darto, (1.7, -13.8, 1.5), (4.05, -11.9, 0.85), 48)
shot("04a_rina_curiga", "rina_curiga", s_rina, (1.6, -18.4, 1.55), (4.05, -16.3, 0.9), 46)
shot("04b_rina_rencana_intip", "rina_ide", s_rina, (1.2, -18.8, 1.7), (4.1, -16.1, 0.85), 44)
shot("05a_rina_intip_semak", "rina_intip", s_darto_rina, (1.0, -16.2, 1.6), (4.3, -14.6, 0.8), 40)
shot("05b_percikan_tanah_lembap_cu", "percikan_cu", s_darto, (1.35, -13.9, 1.1), (3.85, -11.8, 0.50), 46)
shot("05c_gang_lembap_lebar", "gang_lebar", s_darto_rina, (-0.6, -17.8, 3.4), (3.7, -11.9, 0.4), 38)
shot("06a_anak_sepeda_datang", "sepeda_datang", s_anak, (0.1, -3.9, 2.0), (3.2, -7.6, 0.6), 38)
shot("06b_sepeda_tanah_lembap", "sepeda_lembap", s_anak, (0.4, -9.2, 1.7), (3.25, -11.2, 0.55), 42)
shot("06c_anak_ngaji_senyum", "anak_senyum", s_anak, (1.0, -9.4, 1.5), (3.85, -10.8, 0.75), 44)
shot("07a_rina_kaget_debu_diam", "rina_kaget", s_rina, (1.7, -16.6, 1.55), (4.45, -14.7, 0.9), 48)
shot("07b_debu_diam_cu", "roda_cu", s_anak_rina, (0.35, -12.2, 1.15), (3.25, -14.3, 0.55), 42)
shot("08a_ayam_datang_melangkah", "ayam_datang", s_ayam, (0.9, -12.6, 1.6), (3.5, -10.7, 0.4), 42)
shot("08b_ayam_patuk_cacing_cu", "ayam_cu", s_ayam, (1.7, -11.9, 0.75), (3.0, -10.55, 0.25), 50)
shot("08c_ayam_ramai_lembap", "ayam_ramai", s_ayam, (0.8, -13.9, 1.8), (3.6, -11.2, 0.45), 42)
shot("09a_pipit_turun_genangan", "pipit_turun", s_pipit, (1.1, -13.6, 1.7), (3.35, -11.2, 0.35), 44)
shot("09b_pipit_mandi_cu", "pipit_cu", s_pipit, (1.9, -12.7, 0.7), (3.1, -11.25, 0.15), 52)
shot("09c_pipit_kepak_muncrat", "pipit_orbit", s_pipit, (1.8, -12.9, 0.9), (3.2, -11.2, 0.2), 48)
shot("10a_rina_sadar", "rina_sadar", s_darto_rina, (0.9, -16.6, 1.6), (4.2, -14.7, 0.85), 42)
shot("10b_rina_tertawa_sadar", "rina_tertawa_sadar", s_darto_rina, (0.8, -16.6, 1.65), (4.05, -13.9, 0.85), 40)
shot("11a_darto_duduk_bangku", "darto_duduk", s_duduk, (1.6, -14.6, 1.4), (4.2, -12.8, 0.75), 46)
shot("11b_gang_adem_ramai", "gang_adem", s_duduk, (-0.4, -17.2, 3.2), (3.7, -11.9, 0.4), 38)
shot("12a_darto_bicara_duduk", "darto_bicara", s_duduk, (1.8, -14.3, 1.45), (4.2, -12.8, 0.8), 48)
shot("12b_rina_dengar_senyum", "rina_dengar", s_duduk, (1.3, -15.9, 1.55), (4.1, -13.7, 0.85), 44)
shot("13a_rina_tertawa_besar", "rina_tertawa_besar", s_duduk, (1.5, -15.7, 1.6), (4.1, -13.9, 0.9), 46)
shot("13b_rina_ambil_ember", "rina_ambil_ember", s_duduk, (1.1, -17.9, 1.8), (3.95, -15.3, 0.6), 42)
shot("14a_dua_ember_rina_siram", "dua_siram", s_dua_siram, (-0.4, -18.6, 2.5), (3.85, -13.6, 0.7), 40)
shot("14b_darto_angguk_tertawa", "darto_angguk", s_dua_siram, (1.2, -15.2, 1.7), (4.0, -12.9, 0.85), 44)
shot("15a_gang_adem_sore", "penutup", s_dua_siram, (-1.0, -19.2, 3.9), (3.7, -13.1, 0.4), 38)
shot("15b_pipit_ayam_senja_cu", "senja_cu", s_dua_siram, (1.8, -12.8, 0.8), (3.15, -11.1, 0.2), 50)
shot("15c_penutup_atas_gang", "penutup_atas", s_dua_siram, (-1.8, -20.5, 5.2), (3.7, -12.0, 0.4), 38)

def timeline():
    tj = os.path.join(BASE, "timeline.json")
    bobot = {}
    if os.path.exists(tj):
        bobot = json.load(open(tj))["bobot_detik"]
    hasil, f = [], 1
    for nama, jenis, setup, loc, target, lens in SHOTS:
        n = max(24, int(round(bobot.get(nama, 3.1) * FPS)))
        hasil.append((nama, jenis, setup, loc, target, lens, f, f + n - 1))
        f += n
    return hasil

TL = {x[0]: (x[6], x[7]) for x in timeline()}
TOTAL_DETIK = timeline()[-1][7] / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# ---------- perjalanan absolut (kontinu antar-shot) ----------
# Bu Rina: pagar rumah (selatan) -> intip semak -> keluar sadar ->
# mendekat dengar Darto -> ambil ember merah -> siram gangnya.
JALUR_RINA = Jalur([  # x <=4,18: rok/kepala tidak menembus pagar x~4,5
    (4.05, -16.4, 0.02), (4.14, -15.5, 0.02), (4.02, -14.60, 0.02),
    (4.10, -14.15, 0.02), (4.02, -13.85, 0.02), (4.02, -15.15, 0.02),
    (4.05, -15.35, 0.02),
])
_RINA_KEYS = [
    (T("01a_atas_desa_zoom_darto"), 0.0),
    (T("04b_rina_rencana_intip", 0.25), 0.0),
    (T("05a_rina_intip_semak", 0.55), JALUR_RINA.cum[2]),
    (T("10a_rina_sadar", 0.35), JALUR_RINA.cum[2]),
    (T("10b_rina_tertawa_sadar", 0.6), JALUR_RINA.cum[3]),
    (T("12b_rina_dengar_senyum"), JALUR_RINA.cum[4]),
    (T("13a_rina_tertawa_besar", 1), JALUR_RINA.cum[4]),
    (T("13b_rina_ambil_ember", 0.75), JALUR_RINA.cum[5]),
    (T("14a_dua_ember_rina_siram", 0.4), JALUR_RINA.total),
    (T("15c_penutup_atas_gang", 1), JALUR_RINA.total),
]
_s_rina = pchip(_RINA_KEYS)
# Anak ngaji 2 jalan kaki utara -> selatan di gang, berhenti menonton
JALUR_ANAK2 = Jalur([  # berhenti barat-selatan bangku, tidak menutupi/
    (3.85, -6.1, 0.02), (3.86, -8.6, 0.02), (3.80, -11.0, 0.02),
    (3.38, -13.90, 0.02),  # menembus Darto duduk (kepala terpisah >0,65 m)
])
_ANAK2_KEYS = [
    (T("01a_atas_desa_zoom_darto"), 0.0),
    (T("06a_anak_sepeda_datang"), 0.0),
    (T("06c_anak_ngaji_senyum", 0.7), JALUR_ANAK2.cum[2]),
    (T("07b_debu_diam_cu", 1), JALUR_ANAK2.total),
    (T("15c_penutup_atas_gang", 1), JALUR_ANAK2.total),
]
_s_anak2 = pchip(_ANAK2_KEYS)
# Sepeda anak1: utara kering (debu) -> lembap (debu diam) -> berhenti
# selatan gang, anak turun berdiri di samping sepeda. Tidak bergeser
# sendiri: diam sebelum 06a (di luar frame utara) dan sesudah berhenti.
JALUR_SEPEDA = Jalur([
    (3.15, -6.9, 0.02), (3.15, -8.8, 0.02), (3.18, -11.6, 0.02),
    (3.20, -14.55, 0.02),
])
_SEPEDA_KEYS = [
    (T("01a_atas_desa_zoom_darto"), 0.0),
    (T("06a_anak_sepeda_datang", 0.08), 0.0),
    (T("06b_sepeda_tanah_lembap", 0.55), JALUR_SEPEDA.cum[2]),
    (T("07b_debu_diam_cu", 0.45), JALUR_SEPEDA.total),
    (T("15c_penutup_atas_gang", 1), JALUR_SEPEDA.total),
]
_s_sepeda = pchip(_SEPEDA_KEYS)
T14 = T("14a_dua_ember_rina_siram")   # "sejak itu": lompatan waktu sah

def _turunan(f, tg):
    return (f(tg + 0.05) - f(tg - 0.05)) / 0.1

def _lerp_pos(keys, tg):
    """Posisi keyframe (t, x, y, heading) interpolasi smoothstep."""
    if tg <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if tg <= b[0]:
            u = _ss((tg - a[0]) / max(0.01, b[0] - a[0]))
            return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return keys[-1][1:]

# Pak Darto: menyiram bergerak pelan ke selatan gang -> menonton ->
# duduk bangku teras -> (sejak itu) menyiram lagi di samping Bu Rina
_DARTO_KEYS = [  # x4,05 siram (torso tidak ke pagar), duduk x4,03 tepi depan bangku
    (T("01a_atas_desa_zoom_darto"), 4.05, -10.85, -98),
    (T("05c_gang_lembap_lebar", 1), 4.05, -12.15, -95),
    (T("06a_anak_sepeda_datang"), 4.08, -12.45, -80),
    (T("10b_rina_tertawa_sadar", 1), 4.10, -12.55, -88),
    (T("11a_darto_duduk_bangku"), 4.03, -12.90, -95),  # tepi depan bangku, kaki bebas papan
    (T("13b_rina_ambil_ember", 1), 4.03, -12.90, -95),
]
_DARTO_KEYS2 = [  # sesudah T14
    (T14, 4.05, -11.85, -98),
    (T("15c_penutup_atas_gang", 1), 4.05, -12.35, -95),
]

# ---------- manusia: jalan santai kontinu, fase dari jarak ----------
def manusia_pose(r, s, v, tg):
    """Pose dasar berdiri/jalan; gestur ditimpa gerak() sesudahnya.
    Cadence = v/stride 0,34 m (~1 langkah/dtk). Lengan menyatu bahu
    berayun berlawanan kaki, badan condong + bob, kepala bergoyang
    jeda; diam pun hidup (napas)."""
    G.pose_berdiri(r); d = G._parts(r)
    for _sisi in ("kiri", "kanan"):
        d["lengan_" + _sisi].scale = (1, 1, 1)
        d["lengan_" + _sisi].rotation_mode = 'XYZ'
    amp = min(1.0, abs(v) / 0.34)
    if amp > 0.03:
        ph = math.pi * s / 0.34
        fase, kos = math.sin(ph), math.cos(ph)
        d["kaki_kiri"].rotation_euler = (math.radians(30 * fase * amp), 0, 0)
        d["kaki_kanan"].rotation_euler = (math.radians(-30 * fase * amp), 0, 0)
        d["lengan_kiri"].rotation_euler = (math.radians(-26 * fase * amp), 0, math.radians(7))
        d["lengan_kanan"].rotation_euler = (math.radians(26 * fase * amp), 0, math.radians(-7))
        d["badan"].location = (0, 0, 0.55 + (0.028 * abs(kos) - 0.010) * amp)
        d["badan"].rotation_euler = (math.radians(6 * amp), 0,
                                     math.radians(3.5 * fase * amp))
        d["kepala"].rotation_euler = (
            math.radians(-3 * amp + 3 * math.sin(ph - 0.7) * amp), 0,
            math.radians(-4.5 * fase * amp))
    else:
        napas_ = math.sin(tg * 2 * math.pi * 0.28)
        d["badan"].location = (0, 0, 0.55 + 0.008 * napas_)
        d["badan"].scale = (1 + 0.012 * napas_, 1 + 0.012 * napas_,
                            1 - 0.010 * napas_)
        d["badan"].rotation_euler = (0, 0, math.radians(1.6 * math.sin(tg * 0.9)))
        d["kepala"].rotation_euler = (
            math.radians(2.5 * math.sin(tg * 0.7 + 1.0)), 0,
            math.radians(4.0 * math.sin(tg * 0.55)))
        ayun = math.sin(tg * 2 * math.pi * 0.28 + 0.6)
        d["lengan_kiri"].rotation_euler = (math.radians(5 * ayun), 0, math.radians(4))
        d["lengan_kanan"].rotation_euler = (math.radians(-5 * ayun), 0, math.radians(-4))
    return amp

def duduk_bangku(r):
    """Duduk bangku teras TIDAK menembus: atas papan z0,40 dunia,
    root z0,03 -> tinggi_dudukan 0,37; pantat kontak papan, root di
    tepi depan bangku (x4,03, papan x3,91-4,33) sehingga kaki stick
    miring -32 derajat bebas di depan papan, telapak menyentuh tanah
    (perbaikan teguran Yang Mulia 20 Des 17:51)."""
    G.pose_duduk(r, 0.37)

DUDUK_JENIS = ("darto_duduk", "gang_adem", "darto_bicara", "rina_dengar",
               "rina_tertawa_besar", "rina_ambil_ember")
def manusia_update(tg, jenis):
    darto, rina = root("darto"), root("bu_rina")
    anak1, anak2 = root("anak_ngaji1"), root("anak_ngaji2")
    # --- Pak Darto
    if tg >= T14:
        x, y, head = _lerp_pos(_DARTO_KEYS2, tg)
    else:
        x, y, head = _lerp_pos(_DARTO_KEYS, tg)
    darto.location = (x, y, 0.03 if jenis in DUDUK_JENIS else 0.02)
    darto.rotation_euler = (0, 0, math.radians(head))
    manusia_pose(darto, 0, 0, tg)
    if jenis in DUDUK_JENIS:
        duduk_bangku(darto)
    # --- Bu Rina jalan kontinu
    s_r, v_r = _s_rina(tg), _turunan(_s_rina, tg)
    (x_r, y_r, z_r), head_r = JALUR_RINA.pos(s_r)
    rina.location = (x_r, y_r, z_r)
    manusia_pose(rina, s_r, v_r, tg + 1.7)
    if v_r > 0.05:
        rina.rotation_euler = (0, 0, math.radians(head_r))
    else:
        rina.rotation_euler = (0, 0, math.radians(
            -55 if jenis in ("rina_intip", "gang_lebar", "rina_kaget",
                             "rina_sadar") else -82))
    # --- anak2 jalan kontinu
    s_a, v_a = _s_anak2(tg), _turunan(_s_anak2, tg)
    (x_a, y_a, z_a), head_a = JALUR_ANAK2.pos(s_a)
    anak2.location = (x_a, y_a, z_a)
    manusia_pose(anak2, s_a, v_a, tg + 3.1)
    anak2.rotation_euler = (0, 0, math.radians(head_a if v_a > 0.05 else -70))
    # --- anak1 di sepeda lalu turun berdiri samping sepeda
    s_s, v_s = _s_sepeda(tg), _turunan(_s_sepeda, tg)
    (x_s, y_s, z_s), _h = JALUR_SEPEDA.pos(s_s)
    turun = _ss((tg - T("07b_debu_diam_cu", 0.5)) / 1.2)
    anak1.location = (x_s + 0.48 * turun, y_s + 0.22 + 0.03 * turun,
                      0.37 - 0.35 * turun)
    anak1.rotation_euler = (0, 0, math.radians(-70 * turun))
    manusia_pose(anak1, s_s, 0, tg + 2.2)
    if turun < 1.0:
        # duduk sadel condong ke depan: kaki mengayuh pedal, tangan
        # MEMEGANG grip setang swept-back (IK: arah + panjang lengan
        # dihitung ke posisi grip persis, bukan kira-kira)
        d = G._parts(anak1)
        # pose alami manusia_pose ditangkap untuk bauran turun:
        # badan/kaki/lengan mengalir ke berdiri, tidak menyentak
        alami = {n: (tuple(d[n].location), tuple(d[n].rotation_euler))
                 for n in ("badan", "kaki_kiri", "kaki_kanan",
                           "lengan_kiri", "lengan_kanan", "kepala")}
        def _baur(nama, loc, rot_deg):
            (al, ar), b = alami[nama], turun
            d[nama].location = tuple(al[i] * b + loc[i] * (1 - b)
                                     for i in range(3))
            d[nama].rotation_euler = tuple(
                ar[i] * b + math.radians(rot_deg[i]) * (1 - b)
                for i in range(3))
        _baur("badan", (0, 0.06, 0.62), (-24, 0, 0))
        ph = s_s / 0.17  # engkol: putaran sebanding jarak
        ayun = 26 * math.sin(ph) * (1 - turun)
        _baur("kaki_kiri", (-0.11, -0.08, 0.52), (-24 + ayun, 0, 0))
        _baur("kaki_kanan", (0.11, -0.08, 0.52), (-24 - ayun, 0, 0))
        # IK tepat grip: pasang sepeda dulu, ambil pusat grip dunia
        # dari objek grip sebenarnya, lalu selesaikan rotasi lengan
        # di ruang BADAN (induk lengan). Cara lama memasang arah
        # dunia sebagai rotasi lokal di bawah badan condong -24
        # derajat -> tangan melayang di atas grip (39,5-43,5 dtk).
        SEPEDA.location = (x_s, y_s, 0.02)
        SEPEDA.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.update()
        badan_inv = d["badan"].matrix_world.inverted()
        grips = [c for c in SEPEDA.children
                 if c.name.startswith("DS_sepeda_anak_grip")]
        for sisi, sx in (("kiri", -1), ("kanan", 1)):
            grip_obj = next(c for c in grips
                            if (c.location.x > 0) == (sx > 0))
            lengan = d["lengan_" + sisi]
            tangan = next(c for c in lengan.children
                          if c.name.startswith("tangan"))
            # vektor pivot bahu -> pusat grip, ruang badan
            v = badan_inv @ grip_obj.matrix_world.translation \
                - lengan.location
            hx, hy, hz = tangan.location  # offset pusat tangan
            k = math.sqrt(max(0.01, v.length ** 2 - hx ** 2
                              - hy ** 2)) / abs(hz)
            h = Vector((hx, hy, hz * k))
            q_ik = h.normalized().rotation_difference(v.normalized())
            # lepas grip mengalir saat turun (turun 0,10->0,60):
            # sebelum itu pusat tangan tepat di pusat grip
            lepas = _ss((turun - 0.10) / 0.50)
            from mathutils import Euler
            q_alami = Euler(alami["lengan_" + sisi][1]).to_quaternion()
            lengan.rotation_mode = 'QUATERNION'
            lengan.rotation_quaternion = q_ik.slerp(q_alami, lepas)
            k = k * (1 - lepas) + lepas
            lengan.scale = (1, 1, k)
            tangan.scale.z = 0.052 / k  # bola tangan tidak memanjang
        _baur("kepala", tuple(alami["kepala"][0]),
              (14, 0, 5 * math.sin(tg * 1.3)))
    else:
        d = G._parts(anak1)
        for sisi in ("kiri", "kanan"):
            d["lengan_" + sisi].scale = (1, 1, 1)
            for c in d["lengan_" + sisi].children:
                if c.name.startswith("tangan"):
                    c.scale.z = 0.052
    return s_s, v_s

# ---------- menyiram: pose tahan + gayung + tetesan kecil membusur ----------
# Tetesan KECIL (jari-jari 0,008-0,014 m) mengikuti busur parabola dari
# mulut gayung ke tanah, menyebar; bukan bola besar still lama.
m_tetes = mat_simple("DS_TetesKecil", (0.30, 0.55, 0.75), 0.05, 0.04, alpha=0.68)
def _buat_tetesan(nama, jumlah):
    hasil = []
    for i in range(jumlah):
        o = buat_obj("sphere", f"{nama}_{i:02d}", (3.5, -11.5, 0.5),
                     (0.01, 0.01, 0.017), m_tetes)
        hasil.append((o, rng.random(), rng.uniform(-1, 1), rng.uniform(0.7, 1.15)))
    return hasil
TETES_DARTO = _buat_tetesan("tetes_kecil_darto", 90)
TETES_RINA = _buat_tetesan("tetes_kecil_rina", 90)
GAYUNG_D = bpy.data.objects["DS_gayung_darto"]
GAYUNG_R = bpy.data.objects["DS_gayung_rina"]
EMBER_D = bpy.data.objects["DS_ember_darto"]
EMBER_R = bpy.data.objects["DS_ember_rina"]

def siram_siklus(tg):
    """Siklus ayun gayung 1,7 dtk pose-to-pose: celup ember (tahan) ->
    angkat -> siram busur (tahan) -> kembali. Mengembalikan
    (fase 0..1, kekuatan siram 0..1, tinggi gayung, jangkau ke depan)."""
    tt = pose_tahan(tg, 0.567)          # 3 pose tahan per siklus
    f = (tt % 1.7) / 1.7
    if f < 0.34:      # celup ke ember
        k = _ss(f / 0.34); return f, 0.0, 0.95 - 0.42 * k, 0.55 - 0.30 * k
    if f < 0.67:      # angkat + mulai siram
        k = _ss((f - 0.34) / 0.33); return f, k, 0.53 + 0.45 * k, 0.25 + 0.35 * k
    k = _ss((f - 0.67) / 0.33)          # siram penuh lalu turun
    return f, 1.0 - 0.35 * k, 0.98 - 0.10 * k, 0.60 + 0.12 * math.sin(k * math.pi)

def pose_siram(r, tg, expr="senyum"):
    """Pose menyiram: badan condong, lengan kanan mengayun gayung
    ritmis pose tahan, lengan kiri ke ember, kepala mengikuti air."""
    f, kuat, tinggi, jangkau = siram_siklus(tg)
    d = G._parts(r)
    ayun = math.sin(f * 2 * math.pi)
    d["lengan_kanan"].rotation_euler = (math.radians(-58 - 26 * kuat + 8 * ayun),
                                        0, math.radians(-16))
    d["lengan_kiri"].rotation_euler = (math.radians(-40 + 10 * (1 - kuat)),
                                       0, math.radians(16))
    d["badan"].rotation_euler = (math.radians(-9 - 5 * kuat), 0,
                                 math.radians(5 * ayun))
    d["badan"].location.z = 0.55 + 0.012 * math.sin(pose_tahan(tg) * 5.0)
    kepala(r, tunduk=13, miring=6 * ayun, toleh=-6)
    G.set_expr(r, expr)
    return f, kuat, tinggi, jangkau

def gayung_update(gayung, tetes, aktor, tg, aktif):
    """Gayung di depan aktor (hadapan barat), miring saat siram;
    tetesan kecil membusur ke tanah lembap di depannya."""
    f, kuat, tinggi, jangkau = siram_siklus(tg)
    ax, ay = aktor.location.x, aktor.location.y
    gx, gy = ax - jangkau, ay + 0.18 * math.sin(f * 2 * math.pi)
    gayung.location = (gx, gy, tinggi)
    gayung.rotation_euler = (0, math.radians(-18 - 38 * kuat),
                             math.radians(90))
    for o, fase, sebar, skala in tetes:
        if not aktif or kuat < 0.25:
            o.hide_render = True; continue
        o.hide_render = False
        t = (tg * 1.55 + fase) % 1.0        # umur tetesan
        # busur parabola: mulut gayung -> tanah 0,85 m ke barat
        x = gx - 0.06 - 0.62 * skala * t
        y = gy + sebar * 0.38 * t + 0.05 * math.sin(fase * 40)
        z = tinggi - 0.04 + 0.16 * t - (tinggi + 0.10) * t * t
        o.location = (x, y, max(0.035, z))
        r = (0.006 + 0.004 * fase) * (0.7 + 0.5 * kuat)
        o.scale = (r, r, r * 1.7)            # memanjang vertikal = tetes
    return kuat

# ember mengikuti di samping penyiram (tidak bergeser sendiri:
# hanya berpindah saat aktor berpindah tempat siram / sejak itu)
def ember_update(tg):
    # WAJIB dipanggil SESUDAH manusia_update: sebelumnya di hidup()
    # sebelum posisi aktor diperbarui, frame pertama tiap restart
    # chunk memakai posisi aktor basi -> ember biru "berkedip" hilang
    # 1 frame tiap 25 frame. Ember di barat-selatan penyiram: tidak
    # menembus pagar timur, tidak menutupi kaki.
    darto, rina = root("darto"), root("bu_rina")
    if tg < T("11a_darto_duduk_bangku"):
        EMBER_D.location = (darto.location.x - 0.04, darto.location.y - 0.55, 0)
    elif tg < T14:
        EMBER_D.location = (3.78, -12.30, 0)
    else:
        EMBER_D.location = (darto.location.x - 0.04, darto.location.y - 0.55, 0)
    if tg < T("13b_rina_ambil_ember", 0.75):
        EMBER_R.location = (4.05, -15.55, 0)
    else:
        EMBER_R.location = (rina.location.x - 0.04, rina.location.y - 0.55, 0)

# ---------- ayam: melangkah + mengais + mematuk cacing ----------
AYAM = []
for nama, titik, hadap_akhir in (
        ("DS_ayam_coklat", (2.78, -10.38), 38),
        ("DS_ayam_putih", (3.48, -10.95), -55),
        ("DS_ayam_hitam", (3.55, -12.15), 60)):
    r = bpy.data.objects[nama]
    kepala_parts, kaki_parts = [], []
    for c in r.children:
        dasar = c.name
        if any(k in dasar for k in ("_kepala", "_leher", "_paruh",
                                    "_jengger", "_mata")):
            kepala_parts.append((c, tuple(c.location)))
        elif "_kaki" in dasar or "_jari" in dasar:
            kaki_parts.append((c, tuple(c.location),
                               1 if c.location.x >= 0 else -1))
    AYAM.append(dict(root=r, titik=titik, hadap=hadap_akhir,
                     kepala=kepala_parts, kaki=kaki_parts,
                     awal=(4.02, titik[1] + 1.05)))  # di dalam gang, bukan menembus pagar
CACING = bpy.data.objects["DS_cacing"]

def ayam_update(tg):
    """Ayam di halaman timur dulu, chunk 8 melangkah masuk gang lembap
    (kaki bergantian fase jarak, badan bobbing), lalu mengais +
    mematuk cacing berkala. Tidak menutupi ember (titik barat ember)."""
    masuk = _ss((tg - T("08a_ayam_datang_melangkah")) /
                max(0.1, T("08a_ayam_datang_melangkah", 0.9) -
                    T("08a_ayam_datang_melangkah")))
    for i, a in enumerate(AYAM):
        r = a["root"]; tx, ty = a["titik"]; ax, ay = a["awal"]
        u = _ss(min(1.0, max(0.0, masuk * 1.25 - i * 0.12)))
        # sesudah masuk: jalan kecil berpindah titik mengais (kontinu)
        geser_x = 0.10 * math.sin(tg * 0.21 + i * 2.1) * u
        geser_y = 0.12 * math.sin(tg * 0.17 + i * 1.4) * u
        x = ax + (tx - ax) * u + geser_x
        y = ay + (ty - ay) * u + geser_y
        jalan = (1 - u) * masuk + u * 0.35
        fase = tg * 5.2 + i * 2.0
        r.location = (x, y, 0.03 + 0.014 * abs(math.sin(fase)) * jalan)
        hadap = -95 + (a["hadap"] + 95) * u + 14 * math.sin(tg * 0.4 + i) * u
        r.rotation_euler = (math.radians(4 * math.sin(fase) * jalan), 0,
                            math.radians(hadap))
        # patuk: kepala menunduk berkala pose tahan sesudah masuk
        patuk = (max(0.0, math.sin(pose_tahan(tg, 0.7) * 2.6 + i * 2.2)) ** 2) * u
        for c, base in a["kepala"]:
            c.location = (base[0], base[1] - 0.05 * patuk,
                          base[2] - 0.13 * patuk)
        for c, base, sisi in a["kaki"]:
            angkat = max(0.0, math.sin(fase + (0 if sisi > 0 else math.pi)))
            c.location = (base[0],
                          base[1] + 0.045 * math.sin(fase + (0 if sisi > 0 else math.pi)) * jalan
                          - 0.03 * patuk,
                          base[2] + 0.022 * angkat * jalan)
    # cacing menggeliat di depan paruh ayam coklat
    CACING.location = (2.50 + 0.03 * math.sin(tg * 2.2),
                       -10.72 + 0.02 * math.cos(tg * 1.8), 0.045)
    CACING.rotation_euler = (0, 0, 0.5 * math.sin(tg * 1.6))
    CACING.hide_render = tg < T("08a_ayam_datang_melangkah")

# ---------- pipit: turun ke genangan, mandi kecipak ----------
PIPIT = []
for nama, titik, hadap in (("DS_pipit_1", (2.95, -11.15), 20),
                           ("DS_pipit_2", (3.25, -11.40), -50),
                           ("DS_pipit_3", (3.85, -9.55), 80),
                           ("DS_pipit_4", (4.35, -10.60), -30)):
    r = bpy.data.objects[nama]
    sayap = [(c, tuple(c.location), tuple(c.rotation_euler))
             for c in r.children if "_sayap" in c.name]
    PIPIT.append(dict(root=r, titik=titik, hadap=hadap, sayap=sayap))
# cipratan kecil mandi (bukan bola still)
CIPRAT = _buat_tetesan("ciprat_kecil", 42)

def pipit_update(tg):
    """Pipit 1-3 di pagar/semak dulu, chunk 9 turun berkepak ke
    genangan lalu mandi: sayap mengepak, badan celup, cipratan kecil
    membusur, riak menyebar. Pipit 4 tetap di pagar melompat-lompat."""
    turun0 = T("09a_pipit_turun_genangan")
    for i, p in enumerate(PIPIT):
        r = p["root"]; tx, ty = p["titik"]
        if i == 3:
            lompat = bump((tg * 0.30) % 1.0, 0.5, 0.12)
            r.location = (tx + 0.10 * math.sin(tg * 0.5), ty, 0.55 + 0.09 * lompat)
            r.rotation_euler = (0, 0, math.radians(p["hadap"] + 24 * math.sin(tg * 0.5)))
            kepak = -0.25 + 1.05 * lompat * math.sin(tg * 21)
        else:
            u = _ss((tg - turun0 - i * 0.45) / 1.5)
            awal = (4.02, ty + 1.1, 0.88)  # terbang dari dalam gang, bukan menembus pagar/pot
            x = awal[0] + (tx - awal[0]) * u
            y = awal[1] + (ty - awal[1]) * u
            z = awal[2] + (0.045 - awal[2]) * u + 0.35 * math.sin(u * math.pi) * (1 - u)
            mandi = u
            celup = (max(0.0, math.sin(pose_tahan(tg, 0.45) * 4.4 + i * 2.0)) ** 2) * mandi
            r.location = (x, y, z + 0.018 * celup)
            r.rotation_euler = (math.radians(16 * celup + 10 * (1 - u)), 0,
                                math.radians(p["hadap"] + 12 * math.sin(tg * 0.8 + i) * mandi))
            kepak = (math.sin(tg * 19 + i * 2.1) * (1 - u)
                     + (-0.35 + 0.85 * celup * math.sin(tg * 23 + i)) * mandi)
        for c, base_loc, base_rot in p["sayap"]:
            sisi = 1 if base_loc[0] >= 0 else -1
            c.rotation_euler = (base_rot[0],
                                math.radians(18 * sisi) + kepak * sisi,
                                base_rot[2])
    # cipratan dari genangan utama saat mandi
    aktif = tg > turun0 + 1.2
    for o, fase, sebar, skala in CIPRAT:
        if not aktif:
            o.hide_render = True; continue
        o.hide_render = False
        t = (tg * 1.9 + fase) % 1.0
        cx, cy = (2.95, -11.15) if fase < 0.55 else (3.25, -11.40)
        o.location = (cx + sebar * 0.20 * t,
                      cy + 0.16 * math.sin(fase * 31) * t,
                      0.06 + 0.20 * skala * t - 0.22 * t * t)
        r = 0.0035 + 0.003 * fase
        o.scale = (r, r, r * 1.6)

# ---------- sepeda: roda berputar sebanding laju, pedal berputar ----------
SEPEDA = bpy.data.objects["DS_sepeda_anak"]
RODA = [c for c in SEPEDA.children if "_roda" in c.name]
PEDAL = [(c, tuple(c.location)) for c in SEPEDA.children
         if "_engkol" in c.name or "_pedal" in c.name]
R_RODA = 0.30
def sepeda_update(s_s, v_s):
    SEPEDA.location = (*JALUR_SEPEDA.pos(s_s)[0][:2], 0.02)
    SEPEDA.rotation_euler = (0, 0, 0)   # depan -Y = selatan gang
    for roda in RODA:
        roda.rotation_euler = (s_s / R_RODA, 0, 0)
    ph = s_s / 0.17
    for c, base in PEDAL:
        # putar mengelilingi gir (y -0,05, z 0,52) sebanding jarak
        dy, dz = base[1] + 0.05, base[2] - 0.52
        c.location = (base[0],
                      -0.05 + dy * math.cos(ph) - dz * math.sin(ph),
                      0.52 + dy * math.sin(ph) + dz * math.cos(ph))

# ---------- debu tanah kering saja: asap tipis ----------
# Bukan bola/gumpal: helai pipih memanjang horizontal, sangat
# transparan, bertumpuk jadi kabut tipis di belakang roda; makin
# tua makin lebar + makin pudar (3 tingkat alpha), naik perlahan.
m_debu = [mat_simple(f"DS_DebuAsapTipis{i}", (0.88, 0.80, 0.66), 1.0,
                     alpha=a) for i, a in enumerate((0.22, 0.14, 0.07))]
DEBU = []
for i in range(46):
    o = buat_obj("sphere", f"debu_kecil_{i:02d}", (3.15, -7, 0.2),
                 (0.2, 0.1, 0.03), m_debu[0])
    DEBU.append((o, rng.random(), rng.uniform(-1, 1)))
def debu_update(tg, s_s, v_s):
    """Debu asap tipis HANYA saat sepeda di tanah kering utara
    (y > -9,4); masuk tanah lembap debu berhenti total."""
    (x_s, y_s, _z), _h = JALUR_SEPEDA.pos(s_s)
    kering = _ss((y_s + 9.9) / 0.7) * min(1.0, abs(v_s) / 0.5)
    for o, fase, sebar in DEBU:
        if kering < 0.04:
            o.hide_render = True; continue
        o.hide_render = False
        t = (tg * 0.62 + fase) % 1.0
        o.location = (x_s + sebar * (0.06 + 0.30 * t)
                      + 0.10 * math.sin(tg * 1.7 + fase * 20) * t,
                      y_s + 0.42 + 1.35 * t,          # tertinggal di belakang (utara)
                      0.07 + 0.34 * t - 0.10 * t * t)
        s = (0.10 + 0.34 * t) * kering
        o.scale = (s * 1.9, s * 0.95, s * 0.26)      # pipih memanjang = helai asap
        o.rotation_euler = (0, 0, sebar * 0.5 + 0.3 * math.sin(fase * 30))
        o.data.materials.clear()
        o.data.materials.append(m_debu[0 if t < 0.35 else 1 if t < 0.7 else 2])

# ---------- tanah lembap menggelap + genangan + riak nyata ----------
LEMBAP = [o for o in bpy.data.objects if o.name.startswith("DS_tanah_lembap")]
LEMBAP_BASE = [(o, tuple(o.scale)) for o in LEMBAP]
GENANGAN = [o for o in bpy.data.objects
            if o.name.startswith("DS_genangan")]
GENANGAN_BASE = [(o, tuple(o.scale)) for o in GENANGAN]
RIAK = [(o, tuple(o.scale), tuple(o.location)) for o in bpy.data.objects
        if o.name.startswith("DS_riak")]
def tanah_update(tg):
    """Petak lembap membesar/menggelap seiring siraman chunk 1-5,
    genangan membesar chunk 5-9 tetap di bawah bibir tanah
    (permukaan air z 0,028 < bibir z ~0,055), riak torus tak
    beraturan membesar-memudar bergantian dari pusat pipit/siraman."""
    basah = 0.72 + 0.28 * _ss((tg - T("01b_ember_gayung_siram_cu")) /
                              max(1.0, T("05c_gang_lembap_lebar", 1) -
                                  T("01b_ember_gayung_siram_cu")))
    for o, base in LEMBAP_BASE:
        o.scale = (base[0] * 1.18 * basah, base[1] * 1.30 * (0.6 + 0.4 * basah), base[2])
    genang = 0.55 + 0.45 * _ss((tg - T("05b_percikan_tanah_lembap_cu")) /
                               max(1.0, T("09b_pipit_mandi_cu") -
                                   T("05b_percikan_tanah_lembap_cu")))
    for o, base in GENANGAN_BASE:
        o.scale = (base[0] * genang, base[1] * genang, base[2])
    for i, (o, base, loc) in enumerate(RIAK):
        umur = (tg * 0.55 + i * 0.37) % 1.0
        k = 0.40 + 0.70 * umur
        o.scale = (base[0] * k * genang, base[1] * k * genang, base[2])
        o.location = (loc[0] + 0.02 * math.sin(tg * 1.3 + i),
                      loc[1] + 0.015 * math.cos(tg * 1.1 + i * 2), 0.045)
        o.hide_render = genang < 0.62 and i % 3 == 2

# ---------- hidup global per frame ----------
def hidup(tg):
    cahaya(tg, TOTAL_DETIK)
    for o, base, x, y in RUMPUT:
        g = math.sin(tg * 2.3 + x * 0.9 + y * 0.7) * 0.030 \
            + math.sin(tg * 4.1 + x * 1.7) * 0.010
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    for o, base, x, y in SEMAK_GOYANG:
        # daun semak sepoi-sepoi, batang/ranting kokoh (rotasi pangkal
        # sangat kecil, fase beda, hembusan pelan berkala)
        hembus = 0.65 + 0.35 * math.sin(tg * 0.45 + x * 0.2 + y * 0.15)
        g = math.sin(tg * 1.8 + x * 1.4 + y) * 0.014 * hembus
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    for r, x0 in AWAN:
        r.location.x = -70 + ((x0 + 70 + tg * 0.55) % 95)
    for i, o in enumerate(DAUN):
        jatuh = (tg * 0.16 + i * 0.31) % 1.0
        o.location = (3.1 + math.sin(tg * 1.8 + i * 2.4) * 1.1,
                      -12.0 + math.cos(tg * 1.2 + i) * 2.2 + jatuh * 1.2,
                      2.9 - jatuh * 2.75)
        o.rotation_euler = (tg * 2.4 + i, tg * 1.9, i * 1.3)
    for i, (kr, sayap) in enumerate(KUPU):
        cx, cy, cz = ((2.4, -10.4, 0.95) if i == 0 else (4.3, -15.2, 1.05))
        kr.location = (cx + math.sin(tg * 0.53 + i * 2.4) * 0.9,
                       cy + math.cos(tg * 0.41 + i * 1.7) * 1.2,
                       cz + math.sin(tg * 1.9 + i) * 0.22)
        kr.rotation_euler = (0, 0, math.sin(tg * 0.53 + i * 2.4) * 0.9)
        kepak = math.sin(tg * 17 + i * 2.0) * 0.85
        for o, sx in sayap:
            o.rotation_euler = (0, kepak * sx, 0)
    for i, (kr, sayap) in enumerate(BURUNG_JAUH):
        ang = tg * 0.11 + i * 2.1
        kr.location = (3.5 + 13 * math.cos(ang), -12 + 13 * math.sin(ang),
                       10.5 + i * 1.6 + 0.5 * math.sin(tg * 0.7 + i))
        kr.rotation_euler = (0, 0, -ang)
        kepak = math.sin(tg * 7.5 + i * 2.0) * 0.55
        for o, sx in sayap:
            o.rotation_euler = (0, kepak * sx, 0)
    tanah_update(tg)
    ayam_update(tg)
    pipit_update(tg)
    # ember_update TIDAK di sini: sesudah manusia_update di render()

# ---------- ekspresi + gestur per shot (pose-to-pose, swap 1 frame) ----------
SIRAM_JENIS = ("pembuka_atas", "siram_cu", "rina_tertawa_pagar",
               "darto_senyum", "percikan_cu", "gang_lebar")
def gerak(jenis, t, u, nama, tg):
    darto, rina = root("darto"), root("bu_rina")
    anak1, anak2 = root("anak_ngaji1"), root("anak_ngaji2")
    tt = pose_tahan(tg)   # gestur ditahan lalu berpindah tegas
    if jenis in ("rina_heran", "rina_tertawa", "rina_tertawa_pagar",
                 "rina_curiga", "rina_ide", "rina_intip", "gang_lebar",
                 "rina_kaget", "rina_sadar", "rina_tertawa_sadar",
                 "rina_dengar", "rina_tertawa_besar", "rina_ambil_ember"):
        rina.rotation_euler = (0, 0, math.radians(
            -55 if jenis in ("rina_intip", "gang_lebar", "rina_kaget",
                             "rina_sadar") else -82))
    if jenis in ("anak_senyum", "gang_adem"):
        anak2.rotation_euler = (0, 0, math.radians(-70))
    G.set_expr(darto, "senyum"); G.set_expr(rina, "senyum")
    G.set_expr(anak1, "senyum"); G.set_expr(anak2, "senyum")
    # gayung + tetesan mengikuti siapa yang menyiram
    siram_d = jenis in SIRAM_JENIS or tg >= T14
    siram_r = tg >= T("14a_dua_ember_rina_siram", 0.35)
    if siram_d and jenis not in DUDUK_JENIS:
        pose_siram(darto, tg, "tertawa" if jenis in ("darto_angguk", "penutup")
                   and bump(u, 0.5, 0.45) > 0.4 else "senyum")
    gayung_update(GAYUNG_D, TETES_DARTO, darto, tg,
                  siram_d and jenis not in DUDUK_JENIS)
    if siram_r:
        pose_siram(rina, tg + 0.85, "tertawa" if bump(u, 0.45, 0.5) > 0.35
                   else "senyum")
    gayung_update(GAYUNG_R, TETES_RINA, rina, tg, siram_r)
    if jenis == "pembuka_atas":
        kepala(rina, tunduk=2, miring=8, toleh=-14); napas(rina, tt, 0.8)
    elif jenis == "rina_heran":
        G.set_expr(rina, "kaget")
        if u < 0.5:
            tunjuk(rina, _ss(u * 3.2))
            kepala(rina, tunduk=2, miring=12, toleh=-18)
        else:
            bahu_angkat(rina, bump(u, 0.72, 0.26))
            kepala(rina, tunduk=4, miring=-11, toleh=-8)
        condong(rina, 7 * bump(u, 0.5)); napas(rina, tt)
    elif jenis in ("rina_tertawa", "rina_tertawa_pagar"):
        if u < 0.76:
            tertawa_besar(rina, tt, 0.35 + 0.65 * bump(u, 0.38, 0.44))
            kepala(rina, tunduk=-9, miring=7 * math.sin(tt * 5.0), toleh=-12)
        else:
            tunjuk(rina, _ss((u - 0.76) * 3.8))
            kepala(rina, tunduk=6, toleh=-22)
    elif jenis == "darto_senyum":
        kepala(darto, tunduk=10, miring=6, toleh=16)  # senyum ke Bu Rina
    elif jenis == "rina_curiga":
        G.set_expr(rina, "kaget" if u < 0.5 else "senyum")
        garuk_kepala(rina, bump(u, 0.45, 0.34))
        kepala(rina, tunduk=4, miring=12, toleh=-14)
        condong(rina, 8 * bump(u, 0.5)); napas(rina, tt)
    elif jenis == "rina_ide":
        if u < 0.45:
            angkat_tangan(rina, _ss(u * 3.2))
            kepala(rina, tunduk=-8, miring=-8, toleh=-10)
        else:
            tangan_dahi(rina, _ss((u - 0.45) * 3.2))
            kepala(rina, tunduk=4, miring=8, toleh=-22)
        condong(rina, 9 * bump(u, 0.6)); napas(rina, tt)
    elif jenis in ("rina_intip", "gang_lebar"):
        # mengintip balik semak: merunduk, tangan dahi, mata ke gang
        G.set_expr(rina, "kaget")
        d = G._parts(rina)
        d["badan"].rotation_euler = (math.radians(-15), 0, 0)
        d["badan"].location.z = 0.48 + math.sin(tt * 2.3) * 0.008
        tangan_dahi(rina, 0.8)
        kepala(rina, tunduk=6, miring=-13, toleh=-24)
    elif jenis in ("sepeda_datang", "sepeda_lembap", "roda_cu"):
        # Darto menonton anak lewat, melambai kecil; anak senyum
        lambai(darto, tt, bump(u, 0.45, 0.35) * 0.8)
        kepala(darto, tunduk=5, miring=5, toleh=14)
        kepala(anak2, tunduk=4, miring=7 * math.sin(tt * 2.0), toleh=-10)
    elif jenis == "anak_senyum":
        lambai(anak2, tt, 0.4 + 0.6 * bump(u, 0.5, 0.45))
        kepala(anak2, tunduk=-5, miring=8 * math.sin(tt * 3.0), toleh=-12)
        lambai(darto, tt, bump(u, 0.55, 0.35) * 0.7)
        kepala(darto, tunduk=5, toleh=12)
    elif jenis == "rina_kaget":
        # kaget mulut O, tangan ke mulut, badan mundur; frame bergetar
        if u < 0.68:
            G.set_expr(rina, "kaget")
            tangan_mulut(rina, _ss(u * 4))
            angkat_tangan(rina, _ss(u * 4) * 0.7, "kiri")
            kepala(rina, tunduk=-10, miring=-8, toleh=-14)
            condong(rina, -9 * _ss(u * 3))
        else:
            tangan_dada(rina, _ss((u - 0.68) * 3))
            kepala(rina, tunduk=4, miring=9, toleh=-12)
    elif jenis in ("ayam_datang", "ayam_cu", "ayam_ramai",
                   "pipit_turun", "pipit_cu", "pipit_orbit"):
        # Rina mengintip kaget dari semak; Darto menonton tersenyum
        G.set_expr(rina, "kaget")
        d = G._parts(rina)
        d["badan"].rotation_euler = (math.radians(-13), 0, 0)
        d["badan"].location.z = 0.49
        tangan_mulut(rina, 0.75 + 0.25 * bump(u, 0.5))
        kepala(rina, tunduk=5, miring=-12, toleh=-22)
        tangan_dada(darto, 0.6)
        kepala(darto, tunduk=11, miring=5, toleh=-8)
        napas(darto, tt, 0.7)
    elif jenis == "rina_sadar":
        if u < 0.45:
            G.set_expr(rina, "kaget")
            tangan_mulut(rina, _ss(u * 3.5))
            kepala(rina, tunduk=-8, miring=-9, toleh=-14)
        else:
            tunjuk(rina, _ss((u - 0.45) * 3.2))
            kepala(rina, tunduk=8, miring=8, toleh=-20)
        condong(rina, 8 * bump(u, 0.6)); napas(rina, tt)
    elif jenis in ("rina_tertawa_sadar", "rina_tertawa_besar"):
        tertawa_besar(rina, tt, 0.35 + 0.65 * bump(u, 0.45, 0.48))
        kepala(rina, tunduk=-9, miring=7 * math.sin(tt * 5.0), toleh=-10)
        if jenis == "rina_tertawa_besar":
            d = G._parts(darto)
            d["lengan_kiri"].rotation_euler = (math.radians(-28), 0, math.radians(16))
            d["lengan_kanan"].rotation_euler = (math.radians(-28), 0, math.radians(-16))
            kepala(darto, tunduk=6 + 7 * bump(u, 0.6), miring=6, toleh=14)
    elif jenis in ("darto_duduk", "gang_adem"):
        d = G._parts(darto)
        d["lengan_kiri"].rotation_euler = (math.radians(-28), 0, math.radians(16))
        d["lengan_kanan"].rotation_euler = (math.radians(-28), 0, math.radians(-16))
        kepala(darto, tunduk=8 + 6 * bump(u, 0.62), miring=6, toleh=-10)
        kepala(rina, tunduk=5, miring=-8, toleh=-14); napas(rina, tt, 0.8)
        lambai(anak2, tt, bump(u, 0.5, 0.4) * 0.6)
    elif jenis == "darto_bicara":
        # bicara dari bangku: gestur lengan, kepala mengangguk pose tahan
        d = G._parts(darto)
        kata = math.sin(tt * 2 * math.pi * 1.7)
        d["lengan_kanan"].rotation_euler = (math.radians(-46 - 14 * kata),
                                            0, math.radians(-18))
        d["lengan_kiri"].rotation_euler = (math.radians(-26), 0, math.radians(16))
        kepala(darto, tunduk=5 + 5 * kata, miring=6, toleh=16)
        kepala(rina, tunduk=4, miring=-8, toleh=-14); napas(rina, tt, 0.8)
    elif jenis == "rina_dengar":
        tangan_dada(rina, 0.5 + 0.5 * bump(u, 0.55))
        kepala(rina, tunduk=5 + 11 * bump(u, 0.68), miring=-8, toleh=-14)
        napas(rina, tt, 0.8)
        d = G._parts(darto)
        d["lengan_kiri"].rotation_euler = (math.radians(-28), 0, math.radians(16))
        d["lengan_kanan"].rotation_euler = (math.radians(-28), 0, math.radians(-16))
        kepala(darto, tunduk=6, miring=6, toleh=14)
    elif jenis == "rina_ambil_ember":
        # membungkuk mengambil ember merah + gayung, lalu tegak berjanji
        if u < 0.55:
            G.gerak_membungkuk(rina, tt, 0.85, "senyum")
            kepala(rina, tunduk=24, miring=5)
        else:
            angkat_tangan(rina, _ss((u - 0.55) * 3.2) * 0.85)
            kepala(rina, tunduk=-6, miring=-7, toleh=-14)
        d = G._parts(darto)
        d["lengan_kiri"].rotation_euler = (math.radians(-28), 0, math.radians(16))
        d["lengan_kanan"].rotation_euler = (math.radians(-28), 0, math.radians(-16))
        kepala(darto, tunduk=7, miring=6, toleh=16)
    elif jenis in ("dua_siram", "darto_angguk", "penutup", "senja_cu",
                   "penutup_atas"):
        # dua orang menyiram; Darto mengangguk-angguk senang pose tahan
        kepala(darto, tunduk=11 + 7 * max(0.0, math.sin(tt * 3.4)),
               miring=5, toleh=10)

# ---------- kamera kata pemicu ----------
GETAR_KAGET = {"07a_rina_kaget_debu_diam": 0.16}
def kamera_anim(jenis, u, loc, target, lens, nama, tg, dur):
    loc, target = Vector(loc), Vector(target)
    if jenis == "pembuka_atas":
        # dari atas desa lalu zoom/menukik halus ke Pak Darto menyiram,
        # berakhir framing rapat (jalur barat di atas jalan aspal)
        e = _ss(min(1.0, u / 0.80))
        pos_awal = Vector((-7.5, -25.0, 13.5))
        tgt_awal = Vector((3.8, -11.8, 0.4))
        pos = pos_awal.lerp(loc, e)
        pos.z = pos_awal.z + (loc.z - pos_awal.z) * e * e \
            + math.sin(e * math.pi) * 1.2
        target = tgt_awal.lerp(target, e)
        cam.location = pos; cam.data.lens = 34 + (lens - 34) * e
        cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
        return
    if jenis in ("sepeda_datang", "sepeda_lembap"):
        # kamera pan/dolly mengikuti sepeda utuh dalam frame
        s_s = _s_sepeda(tg)
        (x_s, y_s, _z), _h = JALUR_SEPEDA.pos(s_s)
        target = Vector((x_s, y_s + 0.15, 0.55))
        pos = target + Vector((-3.30, -0.85, 1.20))
        pos.x += 0.35 * math.sin(u * math.pi)
    elif jenis in ("pipit_orbit", "ayam_cu", "pipit_cu", "percikan_cu",
                   "senja_cu", "roda_cu"):
        ang = (u - 0.5) * math.radians(28)   # prop kecil dikitari aman
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca, rel.z))
        pos = pos.lerp(loc, 0.25)
    elif jenis in ("gang_lebar", "gang_adem", "penutup"):
        e = _ss(u)   # lanskap gang: dolly mundur-naik pelan
        pos = loc + Vector((-0.7 * e, -0.9 * e, 0.8 * e))
    elif jenis == "penutup_atas":
        e = _ss(u)   # zoom out penutup dari atas gang adem
        pos = loc + Vector((-1.6 * e, -2.0 * e, 2.4 * e))
        target = target.lerp(Vector((3.7, -12.3, 0.2)), e)
    elif jenis in ("rina_ide", "rina_sadar"):
        # tak ada objek baru: kamera menyamping pelan lalu berhenti
        ang = (u - 0.5) * math.radians(20) * _ss(min(1.0, u * 1.4))
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca, rel.z))
    else:
        # objek disebut: langsung CU, slide cepat lalu hold; kamera
        # tidak diam total (geser lambat kontinu sepanjang shot)
        arah = target - loc; arah.normalize()
        e = 1 - (1 - min(1.0, u * 1.6)) ** 3
        sisi = Vector((-arah.y, arah.x, 0)) * (0.5 * (1 - e) + 0.22 * u)
        pos = loc - arah * (0.9 * (1 - e)) + sisi \
            + Vector((0, 0, 0.25 * (1 - e) + 0.05 * u))
    if nama in GETAR_KAGET:
        dt = (u - GETAR_KAGET[nama]) * dur
        if abs(dt) < 0.16:
            env = (1 - abs(dt) / 0.16) ** 1.5
            pos = pos + Vector((math.sin(tg * 95) * 0.020 * env, 0,
                                math.cos(tg * 83) * 0.013 * env))
    cam.location = pos; cam.data.lens = lens
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
    if nama in GETAR_KAGET:
        dt = (u - GETAR_KAGET[nama]) * dur
        if abs(dt) < 0.16:
            env = (1 - abs(dt) / 0.16) ** 1.5
            cam.rotation_euler.z += math.sin(tg * 90) * 0.010 * env

# sembunyikan objek jauh per shot (render ringan, seperti still)
_HIDE_AWAL = {o.name: o.hide_render for o in bpy.data.objects}
_KHUSUS = ("AM_", "DS_", "tetes_kecil", "debu_kecil", "ciprat_kecil",
           "rumpun_gang", "bunga_gang", "retak_gang", "batu_gang_ds",
           "pot_teras", "awan_ds", "daun_jatuh_ds", "kupu_ds",
           "burung_jauh_ds", "semak_nyata", "rumpun_nyata")
def culling(loc):
    for o in bpy.data.objects:
        anc, khusus = o, False
        while anc:
            if anc.name.startswith(_KHUSUS):
                khusus = True; break
            anc = anc.parent
        if khusus:
            continue
        if o.type == 'MESH':
            d = (o.matrix_world.translation - Vector(loc)).length
            o.hide_render = _HIDE_AWAL.get(o.name, False) or (
                d > 46 and 'gunung' not in o.name.lower()
                and 'tanah' not in o.name.lower()) or (
                d < 1.15 and o.name.startswith(("pisang", "daun")))

# ---------- slim blend mandiri untuk release GitHub ----------
def slim():
    for o in list(bpy.data.objects):
        if "gigi" in o.name.lower():
            bpy.data.objects.remove(o, do_unlink=True)
    simpan_aktor = tuple("AM_" + n for n in AKTOR)
    buang_prefix = ("bebek_", "anjing_", "kandang_bebek", "ikan_",
                    "riak_saluran", "burung_sore", "kunang_senja",
                    "burung_sawit", "musang_", "parit_", "riak_parit",
                    "gerobak_besi", "semak_nyata", "rumpun_nyata",
                    "busa_parit", "karung_", "egrek_", "tandan_",
                    "brondolan", "tumpukan_tandan", "selokan_",
                    "kebun_singkong", "singkong_", "jalan_belakang",
                    "busa_arus", "cipratan_", "PJ_", "riak_air_asli",
                    "riak_selokan", "riak_cincin", "sawit_kebun")
    for o in list(bpy.data.objects):
        if o.name.startswith(buang_prefix):
            bpy.data.objects.remove(o, do_unlink=True); continue
        if o.name.startswith("AM_"):
            anc, keep = o, False
            while anc:
                if anc.name in simpan_aktor:
                    keep = True; break
                anc = anc.parent
            if not keep:
                bpy.data.objects.remove(o, do_unlink=True); continue
        if o.name == "Kamera_AM" or "gunung" in o.name.lower():
            continue
        # hanya objek wilayah cerita gang + latar jauh gunung/tanah
        d = math.hypot(o.location.x - 3.5, o.location.y + 12)
        if d > 58 and o.type == 'MESH' and not o.name.startswith("tanah"):
            bpy.data.objects.remove(o, do_unlink=True)
    for img in bpy.data.images:
        if img.size[0] > 512 or img.size[1] > 512:
            img.scale(min(512, img.size[0]), min(512, img.size[1]))
    for mesh in list(bpy.data.meshes):
        if len(mesh.polygons) <= 40000:
            continue
        salinan = mesh.copy()
        tmp = bpy.data.objects.new("tmp_decimate", salinan)
        scene.collection.objects.link(tmp)
        mod = tmp.modifiers.new("ramping", "DECIMATE")
        mod.ratio = max(0.05, 40000 / len(mesh.polygons))
        bpy.context.view_layer.objects.active = tmp
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
            for o in bpy.data.objects:
                if o.type == "MESH" and o.data == mesh:
                    o.data = salinan
            print("DECIMATE", mesh.name, len(salinan.polygons), flush=True)
        except Exception as e:
            print("DECIMATE_GAGAL", mesh.name, e, flush=True)
        bpy.data.objects.remove(tmp, do_unlink=True)
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True,
                                       do_recursive=True)
    bpy.ops.file.pack_all()
    tujuan = os.path.join(BASE, "slim_desa_darto.blend")
    bpy.ops.wm.save_as_mainfile(filepath=tujuan, compress=True)
    print("SLIM", tujuan, os.path.getsize(tujuan),
          "objek", len(bpy.data.objects), flush=True)
    for img in bpy.data.images:
        if img.size[0]:
            print("SLIM_IMG", img.name, tuple(img.size),
                  "packed", bool(img.packed_file), flush=True)

# ---------- render ----------
def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = lebar, int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][7]
    print("TOTAL_FRAME", total, flush=True)
    aktif = None
    for f in range(f0, min(f1, total) + 1):
        nama, jenis, setup, loc, target, lens, s0, s1 = next(
            x for x in tl if x[6] <= f <= x[7])
        if nama != aktif:
            aktif = nama; setup(); culling(loc)
            print("SHOT", nama, s0, s1, flush=True)
        u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS
        tg = f / FPS
        hidup(tg)
        s_s, v_s = manusia_update(tg, jenis)
        ember_update(tg)
        gerak(jenis, t, u, nama, tg)
        for _o in GIGI_OBJS:
            _o.hide_render = True
        setup()   # set_expr di gerak tidak boleh memunculkan aktor tersembunyi
        sepeda_update(s_s, v_s)
        debu_update(tg, s_s, v_s)
        kamera_anim(jenis, u, loc, target, lens, nama, tg, (s1 - s0 + 1) / FPS)
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "slim":
    slim()
elif args and args[0] == "render":
    render(int(args[1]), int(args[2]), args[3],
           int(args[4]) if len(args) > 4 else 16,
           int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "qa":
    outdir = args[1]
    for fr in [int(x) for x in args[4:]]:
        render(fr, fr, outdir, int(args[2]), int(args[3]))
elif args and args[0] == "total":
    tl = timeline()
    print("TOTAL_FRAME", tl[-1][7], "SHOT", len(tl))
    for x in tl:
        print("SHOTRANGE", x[0], x[6], x[7])
print("ANIMASI_SELESAI")
