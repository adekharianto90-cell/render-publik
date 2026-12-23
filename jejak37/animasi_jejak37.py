#!/usr/bin/env python3
"""Animasi produksi penuh '37 Jejak Pocong' gaya @BUKAN.GUFFRO,
Desa Sei Rotan. 10 shot, 107 detik, 24 fps = 2568 frame.
Casting dunia asli desa_gaya_asalmula.blend (koordinat/prop persis
still_jejak37.py yang sudah terbukti), TIDAK menyimpan blend.

Teknik Guffro: kamera TIDAK pernah diam — pembuka diorama high-angle
turun mendekat, menyusuri bantaran mengikuti jejak, close-up dolly
objek kata kunci memenuhi frame, malam biru gelap + sorot senter
oval + mata merah menyala. Karakter cekatan pose-to-pose, pergantian
beat dibaur smootherstep 0,45 dtk (campur_pose), jalan ~1 langkah/
detik kaki bergantian maju sebanding (kecepatan root = langkah x
0,55 m), dialog mulut bergerak (lipsync amp; ganti amp_dialog()
dengan envelope VO asli saat VO dialog jadi), tertawa mulut
berlubang + lidah TANPA gigi tangan ke atas (gerak_tertawa),
elemen hidup: ikan melompat parabola kepala dulu + cipratan riak,
air beriak, daun bergoyang, burung mengepak, ekor kucing mengibas,
mata merah berdenyut/berkedip. Senter TERGENGGAM: posisi dihitung
dari objek tangan kanan Wiryo tiap frame, bukan melayang.
Geografi terkunci naskah: jejak lapangan -> tanah/bantaran (bukan
aspal) -> bantaran barat sungai -> berhenti tepi air dekat bubu;
tiang listrik dunia asli tetap di tepi jalan (tidak dipindah).

Cara jalan (dari ~/workspace/desa-tetap):
  blender -b desa_gaya_asalmula.blend --python \
    jejak-pocong-37/animasi_jejak37.py -- audit
  ... -- contoh [outdir] [samples]     # 10 dtk shot pilihan
  ... -- cek [outdir] [samples]        # 1 frame tengah tiap shot
  ... -- render F0 F1 outdir [samples] # chunk render penuh
Env: DESA_BASE, RES=720x1280|1080x1920, SAMPLES.
Subtitle karaoke dibakar sesudah render (bakar_subtitle_karaoke.py).
"""
import math, os, sys, random
import bpy
from mathutils import Vector
BASE = os.environ.get("DESA_BASE") or os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import gaya_asalmula as G
import anti_tembus as AT

# cache _parts: rig tidak berubah struktur selama animasi; tanpa ini
# tiap gerak_* memindai children_recursive (audit 2568 frame >6 mnt)
_parts_asli = G._parts
_parts_cache = {}
def _parts_cache_fn(root):
    kunci = root.name
    if kunci not in _parts_cache:
        _parts_cache[kunci] = _parts_asli(root)
    return _parts_cache[kunci]
G._parts = _parts_cache_fn

# set_expr/set_lipsync versi cache: aslinya memindai children_recursive
# + menulis hide_render ratusan objek TIAP frame (~1 dtk/frame di rig
# desa). Semantik sama, hanya menulis saat status benar-benar berubah.
_wajah_cache = {}
def _wajah(root):
    if root.name not in _wajah_cache:
        grup_wajah, statis, mulut, lidah = {}, [], None, None
        for c in root.children_recursive:
            nm = c.name.split('.')[0]
            if nm.startswith("wajah_"):
                grup_wajah.setdefault(nm[6:], []).append(c)
                grup_wajah[nm[6:]].extend(c.children_recursive)
            elif nm == "mulut_lipsync":
                mulut = c
            elif nm == "lidah_lipsync":
                lidah = c
            elif nm.startswith("mulut_"):
                statis.append((c, c.parent.name.split('.')[0]
                               if c.parent else ""))
        _wajah_cache[root.name] = {"grup": grup_wajah, "statis": statis,
                                   "mulut": mulut, "lidah": lidah,
                                   "expr": None, "aktif": None}
    return _wajah_cache[root.name]
def _set_expr_cepat(root, expr):
    wc = _wajah(root)
    if wc["expr"] == expr:
        return
    wc["expr"] = expr
    for nama, objs in wc["grup"].items():
        for o in objs:
            o.hide_render = o.hide_viewport = nama != expr
    wc["aktif"] = None      # mulut statis perlu dinilai ulang
def _set_lipsync_cepat(root, amp):
    wc = _wajah(root)
    if wc["mulut"] is None:
        G.pastikan_lipsync(root)
        del _wajah_cache[root.name]
        wc = _wajah(root)
        if wc["mulut"] is None:
            return 0.0
    amp = max(0.0, min(1.0, float(amp or 0.0)))
    if wc["expr"] in ("tertawa", "menangis"):
        amp = 0.0
    aktif = amp > 0.07
    mulut, lidah = wc["mulut"], wc["lidah"]
    if wc["aktif"] != aktif:
        wc["aktif"] = aktif
        mulut.hide_render = mulut.hide_viewport = not aktif
        for c, grup in wc["statis"]:
            tampil_statis = (not aktif) and grup == "wajah_" + str(wc["expr"])
            c.hide_render = c.hide_viewport = not tampil_statis
    if aktif:
        mulut.scale = (0.078 - 0.018 * amp, 0.085, 0.012 + 0.058 * amp)
        mulut.location = (0, -0.305, -0.145 - 0.010 * amp)
    if lidah is not None:
        lidah.hide_render = lidah.hide_viewport = not (aktif and amp > 0.35)
        if aktif:
            lidah.scale = (0.040 + 0.012 * amp, 0.040, 0.008 + 0.014 * amp)
            lidah.location = (0, -0.345, -0.168 - 0.018 * amp)
    return amp if aktif else 0.0
G.set_expr = _set_expr_cepat
G.set_lipsync = _set_lipsync_cepat
# pose_berdiri selalu set_expr('senyum') lalu gerak_* menimpa expr
# akhir: tahan yang pertama supaya wajah tidak ditulis 2x/frame
_tahan = {"expr": False}
_set_expr_bungkus = _set_expr_cepat
def _set_expr_tahan(root, expr):
    if not _tahan["expr"]:
        _set_expr_bungkus(root, expr)
G.set_expr = _set_expr_tahan
_pose_berdiri_asli = G.pose_berdiri
def _pose_berdiri_cepat(root):
    _tahan["expr"] = True
    try:
        _pose_berdiri_asli(root)
    finally:
        _tahan["expr"] = False
G.pose_berdiri = _pose_berdiri_cepat

FPS = 24
DURASI = [11, 10, 11, 11, 10, 10, 12, 11, 11, 10]      # detik, naskah
SHOT_FRAMES = [d * FPS for d in DURASI]
TOTAL = sum(SHOT_FRAMES)                                # 2568 = 107 dtk
TRANSISI = 0.45                                         # detik, terkunci

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = int(os.environ.get("SAMPLES", "12"))
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = float(os.environ.get("ADAPT", "0.04"))
scene.cycles.use_light_tree = False
scene.cycles.max_bounces = 2
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.cycles.use_denoising = True
_res = os.environ.get("RES", "720x1280").lower().split("x")
scene.render.resolution_x, scene.render.resolution_y = int(_res[0]), int(_res[1])
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.use_persistent_data = True
scene.render.use_simplify = True
scene.render.simplify_subdivision = 0
if os.environ.get("THREADS"):
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = int(os.environ["THREADS"])
scene.view_settings.view_transform = 'Standard'

# ---------- rampingkan dunia (persis still_jejak37.py) ----------
AKTOR = {"AM_wiryo", "AM_darto", "AM_lastri", "AM_anak_bima", "AM_pak_mahmud"}
_lindung = set()
for _o in bpy.data.objects:
    if _o.parent is None and (_o.name in AKTOR or _o.name.startswith("HANTU_")):
        _lindung.add(_o.name)
        _lindung.update(c.name for c in _o.children_recursive)
_hapus = []
for o in list(bpy.data.objects):
    if o.parent is None and o.name.startswith("AM_") and o.name not in AKTOR:
        _hapus += [o] + list(o.children_recursive)
    elif o.type == 'MESH' and o.name not in _lindung and not o.name.startswith(
            ("AM_", "HANTU_", "tanah", "jalan", "aspal", "marka",
             "garis", "pohon", "semak")):
        q = o.matrix_world.translation
        if (q.x - 8) ** 2 + (q.y + 16) ** 2 > 58 ** 2:
            _hapus.append(o)
for x in _hapus:
    try:
        bpy.data.objects.remove(x, do_unlink=True)
    except ReferenceError:
        pass
print("DIRAMPINGKAN", len(_hapus), flush=True)
for _o in list(bpy.data.objects):
    if _o.parent is None and _o.name.startswith(
            ("HE_", "HE2_", "HE3_", "HE4_", "HE5_", "RM_", "bebek_", "kucing",
             "Kucing", "DS_", "WL_", "BL_", "BL2_")):
        for x in [_o] + list(_o.children_recursive):
            x.hide_render = True
_tanah = bpy.data.objects.get("tanah_desa")
if _tanah and _tanah.data.materials:
    _tanah.data.materials[0] = G.mat_grass()
for _m in bpy.data.materials:
    if not _m.use_nodes:
        continue
    _bs = [n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    if not _bs:
        continue
    for _n in list(_m.node_tree.nodes):
        if _n.type == 'TEX_IMAGE' and _n.image and not _n.image.packed_file:
            if not os.path.exists(bpy.path.abspath(_n.image.filepath)):
                for _l in list(_m.node_tree.links):
                    if _l.from_node == _n:
                        _m.node_tree.links.remove(_l)
                _bs[0].inputs["Base Color"].default_value = \
                    (*G.C((0.46, 0.32, 0.20)), 1)
for _m in bpy.data.materials:   # air pekat biru-teal, tidak pucat
    if "air" in _m.name.lower() and _m.use_nodes:
        for _n in _m.node_tree.nodes:
            if _n.type == 'BSDF_PRINCIPLED':
                _n.inputs["Base Color"].default_value = (0.008, 0.16, 0.28, 1)
                _n.inputs["Roughness"].default_value = 0.10

w = scene.world; w.use_nodes = True
def dunia_gradasi(atas, bawah, kuat):
    w.node_tree.nodes.clear()
    tc = w.node_tree.nodes.new('ShaderNodeTexCoord')
    sep = w.node_tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = w.node_tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (*bawah, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*atas, 1)
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[1].default_value = kuat
    out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(tc.outputs["Normal"], sep.inputs[0])
    w.node_tree.links.new(sep.outputs["Z"], ramp.inputs[0])
    w.node_tree.links.new(ramp.outputs[0], bg.inputs[0])
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])
matahari = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        matahari = o
    elif o.type == 'LIGHT':
        o.hide_render = True
def _matahari(energi, warna, arah):
    if matahari:
        matahari.data.energy = energi; matahari.data.color = warna
        matahari.rotation_euler = Vector(arah).normalized(
            ).to_track_quat("-Z", "Y").to_euler()
def siang():
    dunia_gradasi((0.16, 0.42, 1.0), (0.75, 0.86, 1.0), 0.95)
    _matahari(3.4, (1.0, 0.90, 0.72), (-0.55, 0.30, -0.85))
def magrib():
    dunia_gradasi((0.08, 0.14, 0.40), (0.95, 0.42, 0.16), 1.05)
    _matahari(2.0, (1.0, 0.55, 0.28), (-0.9, -0.25, -0.28))
def subuh():
    dunia_gradasi((0.10, 0.18, 0.45), (0.85, 0.45, 0.28), 0.9)
    _matahari(1.5, (1.0, 0.62, 0.40), (0.85, -0.2, -0.30))
def malam():
    dunia_gradasi((0.004, 0.010, 0.045), (0.020, 0.030, 0.075), 1.1)
    _matahari(0.55, (0.45, 0.60, 1.0), (0.6, -0.3, -0.7))
def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
lampu_adegan = cahaya("J37_lampu_adegan", (0, -10, 4), 0)
isi_biru = cahaya("J37_isi_biru", (26, -23, 3.5), 0, (0.45, 0.60, 1.0))
lampu_kepala = cahaya("J37_senter_kepala_mahmud", (34.05, -19.7, 1.85), 0,
                      (1.0, 0.88, 0.66))

# ---------- jejak: jari terpisah + lumpur tak beraturan (still) ----------
MAT_JEJAK = G.mat("J37_JejakBasah", (0.13, 0.09, 0.055), 0.30)
MAT_LUMPUR = G.mat("J37_Lumpur", (0.30, 0.20, 0.12), 0.55)
MAT_LUMPUR2 = G.mat("J37_LumpurGelap", (0.20, 0.13, 0.08), 0.5)
jejak_roots = []
_rng = random.Random(37)
def jejak(x, y, arah_deg, skala=1.0, z=0.03, lumpur=False):
    root = G.empty("J37_jejak", None, (x, y, z))
    root.rotation_euler = (0, 0, math.radians(arah_deg))
    root.scale = (skala, skala, 1)
    if lumpur:
        for i in range(14):
            a = i / 14 * math.tau + _rng.uniform(-0.18, 0.18)
            rx, ry = 0.50 + _rng.uniform(-0.06, 0.10), 0.74 + _rng.uniform(-0.07, 0.12)
            s = _rng.uniform(0.055, 0.11)
            G.sphere("J37_gumpal_lumpur", root,
                     (math.cos(a) * rx, math.sin(a) * ry - 0.05, 0.004),
                     (s, s * _rng.uniform(0.7, 1.25), 0.016),
                     MAT_LUMPUR if i % 2 else MAT_LUMPUR2, 12)
    G.sphere("J37_telapak", root, (0, -0.08, 0.012), (0.165, 0.29, 0.020),
             MAT_JEJAK, 24)
    G.sphere("J37_tumit", root, (0, 0.31, 0.012), (0.125, 0.145, 0.020),
             MAT_JEJAK, 20)
    for i, (tx, tr) in enumerate(((-0.26, 0.056), (-0.135, 0.050),
                                  (0.0, 0.046), (0.135, 0.041),
                                  (0.26, 0.035))):
        G.sphere("J37_jari", root,
                 (tx, -0.52 - 0.045 * (2 - abs(i - 2)), 0.012),
                 (tr, tr * 1.35, 0.018), MAT_JEJAK, 14)
    jejak_roots.append(root)
    return root
def bersih_jejak():
    for r in jejak_roots:
        for x in [r] + list(r.children_recursive):
            x.hide_render = True
    jejak_roots.clear()
def deret_jejak(x0, y0, x1, y1, n, skala=1.0, z=0.03):
    arah = math.degrees(math.atan2(x1 - x0, -(y1 - y0)))
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy); px, py = -dy / L, dx / L
    for i in range(n):
        t = i / max(n - 1, 1)
        s = 0.36 if i % 2 else -0.36
        jejak(x0 + dx * t + px * s, y0 + dy * t + py * s, arah, skala, z)

def ambil(nama):
    o = bpy.data.objects.get("AM_" + nama)
    assert o, "penduduk tidak ada: " + nama
    return o
wiryo = ambil("wiryo"); darto = ambil("darto"); lastri = ambil("lastri")
bima = ambil("anak_bima"); mahmud = ambil("pak_mahmud")
SEMUA_AM = [o for o in bpy.data.objects
            if o.name.startswith("AM_") and o.parent is None]
pocong = bpy.data.objects.get("HANTU_pocong")
kunti = bpy.data.objects.get("HANTU_kuntilanak")
def tampil_root(root, on):
    if root is None:
        return
    for x in [root] + list(root.children_recursive):
        if x.name.startswith("wajah_"):
            continue
        x.hide_render = not on
def tampil(daftar):
    for o in daftar:      # wajah mungkin disembunyikan tampil_root
        _wajah(o)["expr"] = None
    for i, o in enumerate(SEMUA_AM):
        tampil_root(o, o in daftar)
        if o not in daftar:
            o.location = (-30 + i * 3.0, -70, 0)
    tampil_root(pocong, False); tampil_root(kunti, False)
    if pocong: pocong.location = (-40, -75, 0)
    if kunti: kunti.location = (-36, -75, 0)
def taruh(root, x, y, rotdeg, z=0.02):
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, math.radians(rotdeg))
def hadap_deg(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))

# ---------- prop (persis still; ikan/ekor dipisah untuk animasi) ----------
def grup(nama, loc=(0, -90, -5)):
    return G.empty(nama, None, loc)
def tampil_grup(root, on):
    for x in [root] + list(root.children_recursive):
        x.hide_render = not on
MAT_BAMBU = G.mat("J37_BambuAnyam", (0.78, 0.62, 0.34), 0.8)
MAT_BAMBU2 = G.mat("J37_BambuGelap", (0.58, 0.42, 0.20), 0.8)
MAT_PAPAN = G.mat("J37_Papan", (0.52, 0.36, 0.20), 0.75)
MAT_RAFIA = G.mat("J37_RafiaMerah", (0.85, 0.08, 0.10), 0.6)
MAT_ROTAN = G.mat("J37_RotanBubu", (0.45, 0.33, 0.16), 0.85)
MAT_IKAN = G.mat("J37_IkanPerak", (0.75, 0.82, 0.85), 0.35)
MAT_KUCING = G.mat("J37_KucingHitam", (0.03, 0.03, 0.045), 0.9)

tampah = grup("J37_tampah")
G.cyl("J37_tampah_piring", tampah, (0, 0, 0.03), 0.50, 0.035, MAT_BAMBU)
G.cyl("J37_tampah_ring1", tampah, (0, 0, 0.055), 0.38, 0.02, MAT_BAMBU2)
G.cyl("J37_tampah_ring2", tampah, (0, 0, 0.065), 0.25, 0.02, MAT_BAMBU)
G.cyl("J37_tampah_ring3", tampah, (0, 0, 0.075), 0.13, 0.02, MAT_BAMBU2)
for i in range(12):
    a = i / 12 * math.tau
    G.box("J37_tampah_jeruji", tampah,
          (math.cos(a) * 0.31, math.sin(a) * 0.31, 0.06),
          (0.035, 0.36, 0.012), MAT_BAMBU2, rot=(0, 0, a + math.pi / 2))

def cetakan_kaki(nama):
    r = grup(nama)
    G.sphere("J37_cetakan_telapak", r, (0, -0.08, 0.05), (0.30, 0.52, 0.05),
             MAT_PAPAN, 24)
    G.sphere("J37_cetakan_tumit", r, (0, 0.55, 0.05), (0.23, 0.26, 0.05),
             MAT_PAPAN, 20)
    for i, (tx, tr) in enumerate(((-0.47, 0.10), (-0.24, 0.09), (0.0, 0.083),
                                  (0.24, 0.074), (0.47, 0.063))):
        G.sphere("J37_cetakan_jari", r,
                 (tx, -0.94 - 0.08 * (2 - abs(i - 2)), 0.05),
                 (tr, tr * 1.35, 0.045), MAT_PAPAN, 14)
    for yy in (-0.25, 0.30):
        G.box("J37_rafia", r, (0, yy, 0.115), (0.52, 0.055, 0.02), MAT_RAFIA)
    G.box("J37_rafia_juntai", r, (0.34, 0.62, 0.10), (0.05, 0.55, 0.018),
          MAT_RAFIA, rot=(0, 0, math.radians(24)))
    return r
cetakan = cetakan_kaki("J37_cetakan")
cetakan2 = cetakan_kaki("J37_cetakan2")
sandal = grup("J37_sandal")
G.box("J37_sandal_alas", sandal, (0, 0, 0.03), (0.13, 0.34, 0.03),
      G.mat("J37_SandalBiru", (0.10, 0.25, 0.75), 0.7))
G.box("J37_sandal_tali", sandal, (0, -0.05, 0.09), (0.11, 0.05, 0.03),
      MAT_RAFIA, rot=(math.radians(-25), 0, 0))

def buat_bubu(nama):
    r = grup(nama)
    G.cone("J37_bubu_badan", r, (0, 0, 0.42), 0.46, 0.20, 0.85, MAT_ROTAN)
    for i, zz in enumerate((0.08, 0.30, 0.52, 0.72)):
        G.cyl("J37_bubu_ring", r, (0, 0, zz), 0.47 - i * 0.075, 0.035,
              MAT_BAMBU2)
    for i in range(10):
        a = i / 10 * math.tau
        G.box("J37_bubu_jeruji", r,
              (math.cos(a) * 0.34, math.sin(a) * 0.34, 0.42),
              (0.03, 0.03, 0.82), MAT_ROTAN,
              rot=(math.sin(a) * 0.30, -math.cos(a) * 0.30, 0))
    return r
bubu = buat_bubu("J37_bubu")
bubu2 = buat_bubu("J37_bubu_seberang")

# ikan: root per ekor supaya lompatan parabola kepala-dulu terbaca
# (bukan telur melayang: badan memanjang searah lintasan, ekor di
# belakang, mendarat masuk bubu/air dengan riak cipratan)
ikan_grp = grup("J37_ikan_melompat")
ikan_list = []
for i in range(3):
    f = G.empty("J37_ikan", ikan_grp, (0, 0, 1.0))
    G.sphere("J37_ikan_badan", f, (0, 0, 0), (0.07, 0.24, 0.09), MAT_IKAN, 16)
    G.cone("J37_ikan_ekor", f, (0, 0.30, 0), 0.11, 0.01, 0.16,
           G.mat("J37_SiripOranye", (0.95, 0.55, 0.15), 0.6),
           rot=(math.pi / 2, 0, 0), scale=(1, 0.25, 1))
    for sx in (-1, 1):
        G.sphere("J37_ikan_mata", f, (0.055 * sx, -0.16, 0.03),
                 (0.018, 0.018, 0.018), G.BLACK, 8)
    ikan_list.append(f)

# kucing hitam; ekor segmen berantai supaya bisa mengibas dari pangkal
kucing = grup("J37_kucing")
G.sphere("J37_kucing_badan", kucing, (0, 0.05, 0.26), (0.20, 0.24, 0.30),
         MAT_KUCING, 20)
G.sphere("J37_kucing_kepala", kucing, (0, -0.10, 0.62), (0.19, 0.18, 0.18),
         MAT_KUCING, 20)
for sx in (-1, 1):
    G.cone("J37_kucing_telinga", kucing, (0.11 * sx, -0.08, 0.82),
           0.07, 0.01, 0.16, MAT_KUCING, rot=(0, math.radians(-12 * sx), 0))
    G.cyl("J37_kucing_kaki", kucing, (0.11 * sx, -0.20, 0.16), 0.045, 0.32,
          MAT_KUCING)
ekor_pangkal = G.empty("J37_ekor_pangkal", kucing, (0.20, 0.22, 0.10))
_ekor_induk = ekor_pangkal
for i in range(4):
    seg = G.empty("J37_ekor_seg", _ekor_induk, (0.05, 0.0, 0.11) if i else (0, 0, 0))
    G.cyl("J37_kucing_ekor", seg, (0.025, 0, 0.055), 0.035, 0.20, MAT_KUCING,
          rot=(0, math.radians(-25), 0))
    _ekor_induk = seg
mat_mata = G.mat("J37_MataMerah", (0.6, 0.02, 0.02), 0.4)
_bs_mata = [n for n in mat_mata.node_tree.nodes
            if n.type == 'BSDF_PRINCIPLED'][0]
_bs_mata.inputs["Emission Color"].default_value = (1.0, 0.05, 0.03, 1)
_bs_mata.inputs["Emission Strength"].default_value = 12.0
mata_kucing = []
for sx in (-1, 1):
    mata_kucing.append(G.sphere("J37_mata_merah", kucing,
                                (0.075 * sx, -0.265, 0.65),
                                (0.038, 0.02, 0.05), mat_mata, 12))

joran = grup("J37_joran")
G.cyl("J37_joran_batang", joran, (0, -0.9, 0.55), 0.018, 2.4,
      G.mat("J37_Joran", (0.25, 0.18, 0.10), 0.7),
      rot=(math.radians(62), 0, 0))
G.cyl("J37_senar", joran, (0, -1.95, 0.45), 0.004, 1.1,
      G.mat("J37_Senar", (0.9, 0.9, 0.9), 0.5))

senter = grup("J37_senter")
G.cyl("J37_badan_senter", senter, (0, 0, 0), 0.095, 0.42,
      G.mat("J37_SenterMerah", (0.82, 0.08, 0.06), 0.35),
      rot=(math.radians(90), 0, 0))
G.cone("J37_kepala_senter", senter, (0, -0.26, 0), 0.13, 0.075, 0.14,
       G.mat("J37_SenterKepala", (0.90, 0.90, 0.92), 0.25),
       rot=(math.radians(-90), 0, 0))
mat_lensa = G.mat("J37_LensaSenter", (1.0, 0.95, 0.80), 0.3)
_bsl = [n for n in mat_lensa.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
_bsl.inputs["Emission Color"].default_value = (1.0, 0.93, 0.75, 1)
_bsl.inputs["Emission Strength"].default_value = 7.0
G.cyl("J37_lensa", senter, (0, -0.335, 0), 0.115, 0.02, mat_lensa,
      rot=(math.radians(90), 0, 0))
ld = bpy.data.lights.new("J37_spot_senter", 'SPOT')
ld.energy = 0; ld.color = (1.0, 0.92, 0.78)
ld.spot_size = math.radians(30); ld.spot_blend = 0.5
ld.shadow_soft_size = 0.05
spot = bpy.data.objects.new("J37_spot_senter", ld)
spot.location = (0, -90, -5); scene.collection.objects.link(spot)
oval = grup("J37_oval_sorot")
for i, (sx, sy, alfa) in enumerate(((1.05, 1.85, 0.028), (0.78, 1.38, 0.045),
                                    (0.48, 0.88, 0.075))):
    m = G.mat("J37_SorotAir%d" % i, (1.0, 0.92, 0.70), 0.2)
    b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs["Emission Color"].default_value = (1.0, 0.90, 0.66, 1)
    b.inputs["Emission Strength"].default_value = 0.38
    b.inputs["Alpha"].default_value = alfa
    m.blend_method = 'BLEND'
    G.sphere("J37_oval", oval, (0, 0, 0.012 * i), (sx, sy, 0.015), m, 28)
paw_roots = []
def jejak_kucing(x, y, arah):
    r = G.empty("J37_paw", None, (x, y, 0.035))
    r.rotation_euler = (0, 0, math.radians(arah))
    G.sphere("J37_paw_telapak", r, (0, 0, 0), (0.055, 0.065, 0.012),
             MAT_JEJAK, 12)
    for tx in (-0.07, -0.025, 0.025, 0.07):
        G.sphere("J37_paw_jari", r, (tx, -0.10, 0), (0.022, 0.03, 0.01),
                 MAT_JEJAK, 8)
    paw_roots.append(r)

# riak air: cincin pipih membesar + memudar (bubu, senar, cipratan)
riak_list = []
for i in range(6):
    m = G.mat("J37_Riak%d" % i, (0.85, 0.95, 1.0), 0.15)
    b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs["Alpha"].default_value = 0.0
    m.blend_method = 'BLEND'
    r = G.cyl("J37_riak", None, (0, -90, -5), 0.5, 0.012, m)
    riak_list.append((r, b))
def gerak_riak(t, pusat_list, periode=1.8):
    for i, (r, b) in enumerate(riak_list):
        if i >= len(pusat_list) * 2:
            r.location = (0, -90, -5); continue
        cx, cy, cz = pusat_list[i // 2]
        u = ((t / periode) + (i % 2) * 0.5 + (i // 2) * 0.23) % 1.0
        s = 0.35 + 1.5 * u
        r.location = (cx, cy, cz)
        r.scale = (s, s, 1)
        b.inputs["Alpha"].default_value = 0.34 * (1 - u) ** 1.5

# daun bergoyang: rumpun daun bantaran/lapangan (pohon dunia asli
# tidak diputar — origin-nya tidak aman untuk animasi)
MAT_DAUN = G.mat("J37_DaunHidup", (0.16, 0.52, 0.20), 0.8)
MAT_DAUN2 = G.mat("J37_DaunMuda", (0.34, 0.68, 0.26), 0.8)
daun_list = []
for i in range(5):
    r = grup("J37_rumpun_daun")
    for j in range(7):
        a = j / 7 * math.tau + i
        daun = G.sphere("J37_daun", r,
                        (math.cos(a) * 0.22, math.sin(a) * 0.22, 0.30 + 0.08 * (j % 3)),
                        (0.20, 0.09, 0.05), MAT_DAUN if j % 2 else MAT_DAUN2, 10)
        daun.rotation_euler = (math.radians(-35), 0, a)
    daun_list.append(r)
def gerak_daun(t, posisi_list):
    for i, r in enumerate(daun_list):
        if i >= len(posisi_list):
            tampil_grup(r, False); r.location = (0, -90, -5); continue
        tampil_grup(r, True)
        r.location = posisi_list[i]
        r.rotation_euler = (math.radians(2.6 * math.sin(t * 1.7 + i * 1.9)),
                            math.radians(3.2 * math.sin(t * 1.3 + i * 2.6)),
                            math.radians(2.0 * math.sin(t * 0.9 + i)))

# burung hidup (pola animasi_guffro)
MAT_BURUNG = G.mat("J37_Burung", (0.12, 0.12, 0.16), 0.8)
burung = []
for i in range(3):
    r = G.empty("J37_burung", None, (0, -90, -5))
    G.sphere("J37_badan_burung", r, (0, 0, 0), (0.07, 0.20, 0.07), MAT_BURUNG, 12)
    sayap = []
    for sx in (-1, 1):
        wroot = G.empty("J37_sayap", r, (0.05 * sx, 0, 0.03))
        G.sphere("J37_sayap_mesh", wroot, (0.26 * sx, 0, 0),
                 (0.28, 0.10, 0.02), MAT_BURUNG, 10)
        sayap.append((wroot, sx))
    burung.append((r, sayap))
def gerak_burung(t, x0, y0, z0, vx, vy):
    for i, (r, sayap) in enumerate(burung):
        r.location = (x0 + vx * t + i * 1.3, y0 + vy * t - i * 0.9,
                      z0 + 0.3 * math.sin(t * 1.7 + i * 2.0) + i * 0.35)
        r.rotation_euler = (0, 0, math.atan2(vx, -vy))
        kepak = math.radians(38 * math.sin(t * 2 * math.pi * 2.6 + i))
        for wroot, sx in sayap:
            wroot.rotation_euler = (0, -sx * kepak, 0)
def sembunyi_burung():
    for r, _ in burung:
        r.location = (0, -90, -5)

SEMUA_PROP = [tampah, cetakan, cetakan2, sandal, bubu, bubu2, ikan_grp,
              kucing, joran, senter, oval]
def reset_prop():
    bersih_jejak()
    for r in paw_roots:
        for x in [r] + list(r.children_recursive):
            x.hide_render = True
    paw_roots.clear()
    for p in SEMUA_PROP:
        tampil_grup(p, False); p.location = (0, -90, -5)
        p.rotation_euler = (0, 0, 0); p.scale = (1, 1, 1)
    spot.location = (0, -90, -5); ld.energy = 0
    isi_biru.data.energy = 0; lampu_kepala.data.energy = 0
    sembunyi_burung(); gerak_daun(0, []); gerak_riak(0, [])

# kaki/lengan_stick = bagian rig karakter sendiri (collider-nya root);
# tanpa ini audit menandai Wiryo menembus stick-nya sendiri di bantaran
at = AT.AntiTembus(abaikan=("J37_", "HE_", "HE2_", "HE3_", "HE4_", "HE5_",
                            "kaki_stick", "lengan_stick"))
for root in (wiryo, darto, lastri, bima, mahmud):
    at.daftar(root, radius=0.40, tinggi=1.65, nama=root.name)
cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
def bidik(pos, target, lens=35, energi=0):
    cam.location = pos; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat(
        "-Z", "Y").to_euler()
    lampu_adegan.location = (pos[0] * 0.55 + target[0] * 0.45,
                             pos[1] * 0.55 + target[1] * 0.45,
                             max(pos[2], target[2]) + 1.5)
    lampu_adegan.data.energy = energi

# ---------- mesin gerak: baur pose 0,45 dtk + dialog + jalan ----------
def lerp(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))
def halus(k):
    k = max(0.0, min(1.0, k)); return k * k * k * (k * (k * 6 - 15) + 10)
def goyang_kam(t, amp=0.03):
    """Handheld halus: kamera tidak pernah beku walau dolly pelan."""
    return (amp * math.sin(t * 0.9), amp * math.sin(t * 0.7 + 1.3),
            amp * 0.6 * math.sin(t * 1.1 + 0.5))

_BAGIAN = ("badan", "kepala", "lengan_kiri", "lengan_kanan",
           "siku_kiri", "siku_kanan", "kaki_kiri", "kaki_kanan",
           "lutut_kiri", "lutut_kanan",
           "sarung_grup", "rok_grup", "celana_grup")
def _potret(root):
    d = G._parts(root)
    expr = _wajah(root)["expr"] or "senyum"
    return expr, {k: (tuple(d[k].location), tuple(d[k].rotation_euler),
                      tuple(d[k].scale)) for k in _BAGIAN if k in d}
def campur_pose(root, t, batas, fn_a, fn_b):
    """Pose-to-pose cekatan tapi mengalir: fn_a -> fn_b dibaur
    smootherstep selama TRANSISI (0,45 dtk) berpusat di `batas`;
    ekspresi berganti di tengah bauran. fn menerima t."""
    if t <= batas - TRANSISI / 2:
        fn_a(t); return
    if t >= batas + TRANSISI / 2:
        fn_b(t); return
    k = halus((t - (batas - TRANSISI / 2)) / TRANSISI)
    fn_a(t); expr_a, pot_a = _potret(root)
    fn_b(t); expr_b, pot_b = _potret(root)
    d = G._parts(root)
    for kunci in pot_a:
        if kunci not in pot_b or kunci not in d:
            continue
        la, ra, sa = pot_a[kunci]; lb, rb, sb = pot_b[kunci]
        d[kunci].location = lerp(la, lb, k)
        d[kunci].rotation_euler = lerp(ra, rb, k)
        d[kunci].scale = lerp(sa, sb, k)
    G.set_expr(root, expr_b if k >= 0.5 else expr_a)
    G.kunci_siku(root)

def amp_dialog(t, mulai, selesai):
    """Amplitudo mulut dialog. SEMENTARA sintetis (denyut suku kata
    ~4,2/dtk + jeda antar-kata) karena VO dialog belum ada; saat VO
    jadi ganti dengan G.envelope_dari_wav(chunk dialog) per frame.
    Di luar jendela dialog = 0 (mulut tertutup saat narasi Bodi)."""
    if t < mulai or t > selesai:
        return 0.0
    u = t - mulai
    suku = abs(math.sin(u * 2 * math.pi * 2.1)) ** 0.7
    jeda = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(u * 2 * math.pi * 0.55 + 1.0))
    tepi = min(1.0, u / 0.15, (selesai - t) / 0.15)
    return max(0.0, min(1.0, suku * jeda * tepi * 1.15))
def bicara(root, t, mulai, selesai, semangat=1.0):
    G.gerak_bicara(root, t, semangat=semangat,
                   amp=amp_dialog(t, mulai, selesai))
def diam(root, t, expr="senyum"):
    G.gerak_diam_hidup(root, t, expr); G.set_lipsync(root, 0.0)

LANGKAH_M = 0.55   # panjang langkah rig; kecepatan root = lpd x ini
def jalan_ke(root, t, x0, y0, x1, y1, lpd=1.3, expr="kaget", fase=0.0):
    """Jalan lurus (x0,y0)->(x1,y1) selama shot: kaki bergantian
    gerak_jalan, maju root sebanding langkah (tanpa selip), posisi
    kontinu. Pemanggil memastikan durasi x lpd x 0,55 ~= jarak."""
    dx, dy = x1 - x0, y1 - y0
    jarak = math.hypot(dx, dy)
    s = min(jarak, lpd * LANGKAH_M * t)
    x = x0 + dx / jarak * s; y = y0 + dy / jarak * s
    taruh(root, x, y, hadap_deg(x, y, x1, y1))
    G.gerak_jalan(root, t + fase, langkah_per_detik=lpd, expr=expr)
    G.set_lipsync(root, 0.0)
    return x, y

def tangan_kanan_world(root):
    """Posisi dunia bola tangan kanan (anak siku_kanan)."""
    d = G._parts(root)
    siku = d.get("siku_kanan")
    if siku:
        for c in siku.children:
            if c.name.split('.')[0] == "tangan":
                bpy.context.view_layer.update()
                return c.matrix_world.translation.copy()
    bpy.context.view_layer.update()
    return root.matrix_world.translation + Vector((0.3, -0.3, 1.1))
def genggam_senter(t, target, energi=1400):
    """Senter di genggaman tangan kanan Wiryo (ikut pose menunjuk),
    lensa menghadap target; spot + oval mengikuti sapuan sorot."""
    tangan = tangan_kanan_world(wiryo)
    arah = (Vector(target) - tangan); arah.z = 0
    arah.normalize()
    pusat = tangan + arah * 0.16 + Vector((0, 0, 0.02))
    senter.location = pusat
    senter.rotation_euler = (0, 0, math.atan2(arah.x, -arah.y))
    spot.location = pusat + arah * 0.30
    ld.energy = energi
    spot.rotation_euler = (Vector(target) -
                           Vector(spot.location)).to_track_quat(
                               "-Z", "Y").to_euler()
    return pusat

def gerak_ikan(t, pusat, tinggi=0.55):
    """Ikan melompat parabola dari mulut bubu: naik kepala dulu,
    berbalik di puncak, menukik masuk lagi; ekor mengibas."""
    for i, f in enumerate(ikan_list):
        u = ((t / 1.7) + i * 0.37) % 1.0
        lompat = math.sin(u * math.pi)          # 0..1..0
        miring = math.cos(u * math.pi)          # + naik, - turun
        f.location = (pusat[0] + (i - 1) * 0.30 + 0.22 * (u - 0.5) * (i - 1),
                      pusat[1] + (0.18 if i == 1 else -0.10),
                      pusat[2] + tinggi * lompat)
        f.rotation_euler = (math.radians(-58 * miring), 0,
                            math.radians(24 * (i - 1) + 9 * math.sin(t * 9 + i * 2)))
def gerak_kucing(t, mata_kuat=12.0):
    """Ekor mengibas dari pangkal, kepala menoleh pelan, mata merah
    berdenyut + berkedip (skala z menyipit sesaat tiap ~3,4 dtk)."""
    kibas = math.sin(t * 2 * math.pi * 0.85)
    ekor_pangkal.rotation_euler = (0, math.radians(10 * kibas),
                                   math.radians(16 * kibas))
    seg = ekor_pangkal
    for i in range(4):
        anak = [c for c in seg.children if c.name.startswith("J37_ekor_seg")]
        if not anak:
            break
        seg = anak[0]
        seg.rotation_euler = (0, math.radians(7 * math.sin(
            t * 2 * math.pi * 0.85 - 0.55 * (i + 1))), 0)
    kedip = 0.12 if (t % 3.4) > 3.26 else 1.0
    for m in mata_kucing:
        m.scale = (0.038, 0.02, 0.05 * kedip)
    _bs_mata.inputs["Emission Strength"].default_value = \
        mata_kuat + 3.0 * math.sin(t * 2 * math.pi * 1.3)

# ---------- panggung per shot (koordinat still terbukti) ----------
def siapkan_shot(n):
    reset_prop()
    if n == 1:
        siang(); tampil([wiryo, darto, lastri, bima])
        deret_jejak(-12, -59, 5, -49, 9, skala=1.55)
    elif n == 2:
        siang(); tampil([wiryo, lastri])
        jejak(-3.0, -54.3, hadap_deg(-3.0, -54.3, -1.2, -52.5), skala=2.1,
              z=0.05, lumpur=True)
        tampil_grup(tampah, True); tampah.location = (-1.75, -55.5, 0.06)
    elif n == 3:
        magrib(); tampil([wiryo, darto])
        deret_jejak(19.5, -17.8, 25.8, -19.6, 7, skala=1.5)
    elif n == 4:
        magrib(); tampil([wiryo, darto, lastri, bima])
        deret_jejak(24.6, -26, 24.6, -14.5, 9, skala=1.5)
    elif n == 5:
        siang(); tampil([wiryo, darto, lastri, bima])
        deret_jejak(24.4, -27, 25.6, -20.2, 5, skala=1.55)
        tampil_grup(bubu, True); bubu.location = (26.8, -18.7, 0.02)
    elif n == 6:
        siang(); tampil([bima, wiryo, darto])
        tampil_grup(cetakan, True)
        cetakan.location = (23.9, -20.9, 0.06)
        cetakan.rotation_euler = (0, 0, math.radians(150))
        cetakan.scale = (1.5, 1.5, 1.5)
        tampil_grup(sandal, True); sandal.location = (25.0, -21.4, 0.05)
        sandal.rotation_euler = (0, 0, math.radians(140))
    elif n == 7:
        subuh(); tampil([wiryo])
        deret_jejak(-9, -58.5, -4.8, -55.8, 4, skala=2.0)
        for grp in (cetakan, cetakan2):
            tampil_grup(grp, True); grp.scale = (0.88, 0.88, 0.88)
    elif n == 8:
        siang(); tampil([wiryo, lastri, bima, darto])
        tampil_grup(bubu, True); bubu.location = (25.9, -19.6, 0.35)
        tampil_grup(ikan_grp, True); ikan_grp.location = (0, 0, 0)
    elif n in (9, 10):
        malam(); tampil([wiryo] if n == 9 else [wiryo, mahmud, darto])
        isi_biru.data.energy = 16 if n == 9 else 22
        tampil_grup(senter, True); senter.scale = (1.4, 1.4, 1.4)
        tampil_grup(oval, True); oval.location = (29.8, -18.9, 0.07)
        oval.rotation_euler = (0, 0, math.radians(68))
        tampil_grup(bubu2, True); bubu2.location = (33.6, -17.6, 0.02)
        tampil_grup(kucing, True); kucing.scale = (1.5, 1.5, 1.5)
        kucing.location = (33.6, -17.6, 0.88)
        kucing.rotation_euler = (0, 0, math.radians(
            hadap_deg(33.6, -17.6, 21.5, -25.5)))
        if n == 10:
            tampil_grup(joran, True); joran.location = (34.0, -19.65, 0.75)
            joran.rotation_euler = (0, 0, math.radians(
                hadap_deg(34.35, -19.4, 28.5, -19.5)))
            lampu_kepala.data.energy = 30
            for i in range(4):
                jejak_kucing(24.2 + i * 0.55, -22.6 + i * 0.42, 125)

DAUN_BANTARAN = [(22.6, -17.6, 0.02), (26.4, -22.8, 0.02),
                 (22.2, -24.6, 0.02), (27.0, -16.4, 0.02),
                 (21.8, -20.2, 0.02)]
DAUN_LAPANGAN = [(-6.5, -60.5, 0.02), (3.5, -61.0, 0.02),
                 (-8.0, -52.0, 0.02), (4.5, -53.5, 0.02),
                 (-1.0, -62.5, 0.02)]

_tahap7 = {"siang": False}
def pose_shot(n, t, dur):
    """t detik lokal shot. Kamera bergerak terus di semua shot."""
    k = halus(t / dur)
    g = goyang_kam(t)
    if n == 1:   # diorama turun mendekat, warga kaget, Bima dialog
        taruh(wiryo, -1.2, -57.8, hadap_deg(-1.2, -57.8, 7, -67))
        campur_pose(wiryo, t, 3.2,
                    lambda tt: (G.gerak_kaget(wiryo, tt + 0.3),
                                G.set_lipsync(wiryo, 0)),
                    lambda tt: (G.gerak_menunjuk(wiryo, tt, "kaget"),
                                G.set_lipsync(wiryo, 0)))
        taruh(lastri, 0.5, -58.8, hadap_deg(0.5, -58.8, 7, -67))
        G.gerak_kaget(lastri, t * 0.8 + 0.42); G.set_lipsync(lastri, 0)
        taruh(darto, -3.0, -59.0, hadap_deg(-3.0, -59.0, 7, -67))
        G.gerak_kaget(darto, t * 0.8 + 0.30); G.set_lipsync(darto, 0)
        taruh(bima, 2.0, -57.4, hadap_deg(2.0, -57.4, 7, -67))
        campur_pose(bima, t, 7.5,
                    lambda tt: (G.gerak_menunjuk(bima, tt + 0.4, "kaget"),
                                G.set_lipsync(bima, 0)),
                    lambda tt: bicara(bima, tt, 7.5, 10.5, semangat=1.25))
        gerak_burung(t, -14, -46, 9.5, 2.2, -0.9)
        gerak_daun(t, DAUN_LAPANGAN)
        pos = lerp((11.0, -70.0, 15.0), (7.5, -66.5, 11.5), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              lerp((-4.5, -52.5, 0), (-2.0, -55.0, 0), k), lens=32)
    elif n == 2:   # close-up dolly jejak tampah memenuhi frame
        taruh(wiryo, -4.7, -55.9, hadap_deg(-4.7, -55.9, -0.4, -50.0))
        campur_pose(wiryo, t, 4.0,
                    lambda tt: (G.gerak_menunjuk(wiryo, tt, "kaget"),
                                G.set_lipsync(wiryo, 0)),
                    lambda tt: (G.gerak_membungkuk(wiryo, tt, dalam=0.75,
                                                   expr="kaget"),
                                G.set_lipsync(wiryo, 0)))
        taruh(lastri, -2.3, -56.6, hadap_deg(-2.3, -56.6, -0.4, -50.0))
        campur_pose(lastri, t, 6.0,
                    lambda tt: (G.gerak_menunjuk(lastri, tt, "kaget"),
                                G.set_lipsync(lastri, 0)),
                    lambda tt: bicara(lastri, tt, 6.0, 9.5))
        tampah.rotation_euler = (0, 0, math.radians(4 * math.sin(t * 0.8)))
        gerak_daun(t, DAUN_LAPANGAN)
        pos = lerp((0.8, -47.6, 4.7), (-0.6, -50.1, 3.1), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              (-3.0, -54.7, 0.1), lens=30, energi=16)
    elif n == 3:   # menyusuri bantaran sore, kamera tracking rapat
        wx, wy = jalan_ke(wiryo, t, 20.8, -22.6, 25.2, -19.4,
                          lpd=0.9, expr="kaget")
        jalan_ke(darto, t, 19.9, -23.9, 24.3, -20.7,
                 lpd=0.9, expr="kaget", fase=0.45)
        if t >= 6.5:   # Darto dialog sambil tetap berjalan
            G.set_lipsync(darto, amp_dialog(t, 6.5, 10.5))
            d = G._parts(darto)
            d["kepala"].rotation_euler = (
                math.radians(6 * math.sin(t * 2 * math.pi * 1.7)), 0,
                math.radians(-9))
        gerak_burung(t, 16, -32, 8.0, 1.6, 1.9)
        gerak_daun(t, DAUN_BANTARAN)
        gerak_riak(t, [(28.6, -18.6, 0.07), (30.5, -20.5, 0.07)])
        pos = lerp((26.8, -29.5, 6.6), (29.6, -25.2, 4.7), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              (wx + 0.6, wy + 0.4, 0.4), lens=34, energi=30)
    elif n == 4:   # berbaris mengikuti jejak, Bima menghitung+dialog
        jalan_ke(wiryo, t, 23.2, -24.6, 23.2, -18.6, lpd=1.0, expr="kaget")
        bx, by = jalan_ke(bima, t, 24.8, -25.6, 24.8, -19.6,
                          lpd=1.0, expr="kaget", fase=0.3)
        jalan_ke(lastri, t, 22.9, -26.9, 22.9, -20.9,
                 lpd=1.0, expr="kaget", fase=0.55)
        jalan_ke(darto, t, 24.4, -27.9, 24.4, -21.9,
                 lpd=1.0, expr="kaget", fase=0.8)
        if t >= 5.0:   # Bima menunjuk jejak sambil menghitung
            kk = halus((t - 5.0) / TRANSISI)
            d = G._parts(bima)
            ayun = math.sin(t * 2 * math.pi * 1.5)
            d["lengan_kanan"].rotation_euler = lerp(
                tuple(d["lengan_kanan"].rotation_euler),
                (math.radians(-72 + 9 * ayun), 0, math.radians(-6)), kk)
            d["kepala"].rotation_euler = lerp(
                tuple(d["kepala"].rotation_euler),
                (math.radians(16), 0, math.radians(-4)), kk)
            G.set_lipsync(bima, amp_dialog(t, 5.5, 10.5))
        gerak_daun(t, DAUN_BANTARAN)
        gerak_riak(t, [(28.8, -19.0, 0.07)])
        pos = lerp((29.6, -31.5, 6.2), (29.0, -26.6, 4.8), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              lerp((24.0, -24.0, 0.4), (24.0, -19.8, 0.4), k),
              lens=34, energi=30)
    elif n == 5:   # jejak berhenti tepi air, bubu bergoyang, riak
        bubu.rotation_euler = (math.radians(2.2 * math.sin(t * 1.9)),
                               math.radians(2.6 * math.sin(t * 1.6 + 1)), 0)
        gerak_riak(t, [(26.8, -18.7, 0.07), (28.9, -19.4, 0.07)])
        gerak_daun(t, DAUN_BANTARAN)
        akhir = [(wiryo, 23.6, -21.4), (darto, 24.6, -22.8),
                 (lastri, 22.2, -22.0), (bima, 23.4, -19.9)]
        for i, (root, ex, ey) in enumerate(akhir):
            sx, sy = ex - 1.1, ey - 1.5     # masuk berjalan dari barat daya
            if t < 3.4:
                jalan_ke(root, t, sx, sy, ex, ey, lpd=1.0,
                         expr="kaget", fase=0.25 * i)
            else:
                taruh(root, ex, ey, hadap_deg(ex, ey, 29, -27))
                if root is darto:
                    campur_pose(root, t, 6.0,
                                lambda tt: (G.gerak_kaget(darto, tt - 3.4),
                                            G.set_lipsync(darto, 0)),
                                lambda tt: bicara(darto, tt, 6.0, 9.5,
                                                  semangat=1.15))
                elif root is lastri:
                    G.gerak_kaget(lastri, (t - 3.4) * 0.8 + 0.4)
                    G.set_lipsync(lastri, 0)
                else:
                    G.gerak_menunjuk(root, t, "kaget")
                    G.set_lipsync(root, 0)
        pos = lerp((30.8, -29.6, 5.6), (30.0, -27.5, 4.6), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              (25.4, -20.4, 0.4), lens=33, energi=22)
    elif n == 6:   # close-up dolly cetakan papan + rafia + sandal
        cetakan.rotation_euler = (0, 0, math.radians(
            150 + 1.6 * math.sin(t * 1.4)))   # rafia/papan terusik angin
        taruh(bima, 22.9, -22.2, hadap_deg(22.9, -22.2, 26.6, -26))
        campur_pose(bima, t, 6.0,
                    lambda tt: (G.gerak_menunjuk(bima, tt, "kaget"),
                                G.set_lipsync(bima, 0)),
                    lambda tt: bicara(bima, tt, 6.0, 9.5, semangat=1.2))
        taruh(wiryo, 24.95, -18.5, hadap_deg(24.95, -18.5, 26.6, -26))
        campur_pose(wiryo, t, 5.2,
                    lambda tt: (G.gerak_kaget(wiryo, tt + 0.4),
                                G.set_lipsync(wiryo, 0)),
                    lambda tt: (G.gerak_membungkuk(wiryo, tt, dalam=0.38,
                                                   expr="kaget"),
                                G.set_lipsync(wiryo, 0)))  # salah tingkah
        taruh(darto, 22.2, -19.1, hadap_deg(22.2, -19.1, 26.6, -26))
        G.gerak_menunjuk(darto, t + 0.35, "kaget"); G.set_lipsync(darto, 0)
        gerak_daun(t, DAUN_BANTARAN)
        pos = lerp((28.2, -27.8, 4.3), (26.6, -25.6, 3.3), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              (23.7, -20.5, 0.3), lens=32, energi=20)
    elif n == 7:   # kilas balik subuh cetakan -> siang mengaku
        if t < 8.0:
            _tahap7["siang"] = False
            wx, wy = jalan_ke(wiryo, t, -6.8, -56.9, -1.6, -53.6,
                              lpd=1.4, expr="senyum")
            # cetakan papan terikat di sandal: ikut langkah bergantian,
            # terangkat saat kaki mengayun, menapak rata saat mendarat
            arah = math.radians(hadap_deg(wx, wy, -1.6, -53.6))
            f = t * 1.4 * math.pi
            for grp, sisi, fase in ((cetakan, -0.30, 0.0),
                                    (cetakan2, 0.30, math.pi)):
                ayun = math.sin(f + fase)
                angkat = max(0.0, math.cos(f + fase))
                lx = sisi
                ly = -0.42 * ayun
                gx = wx + lx * math.cos(arah) + ly * math.sin(arah)
                gy = wy - lx * math.sin(arah) + ly * math.cos(arah)
                grp.location = (gx, gy, 0.045 + 0.17 * angkat ** 1.5)
                grp.rotation_euler = (math.radians(-13 * angkat *
                                                   (1 if ayun > 0 else -1)),
                                      0, arah)
            gerak_daun(t, DAUN_LAPANGAN)
            pos = lerp((1.8, -49.2, 3.4), (0.9, -50.0, 2.7), halus(t / 8))
            bidik(tuple(p + gg for p, gg in zip(pos, g)),
                  (wx - 0.2, wy - 0.2, 0.35), lens=32, energi=24)
        else:
            if not _tahap7["siang"]:   # hard cut beat: kembali siang
                _tahap7["siang"] = True
                siang(); tampil([wiryo, darto, lastri, bima])
                bersih_jejak(); deret_jejak(24.4, -27, 25.6, -20.2, 5,
                                            skala=1.55)
                for grp, gx in ((cetakan, 23.55), (cetakan2, 24.25)):
                    tampil_grup(grp, True); grp.scale = (0.88, 0.88, 0.88)
                    grp.location = (gx, -20.55, 0.045)
                    grp.rotation_euler = (0, 0, math.radians(150))
            tt = t - 8.0
            taruh(wiryo, 23.9, -21.3, hadap_deg(23.9, -21.3, 29, -27))
            campur_pose(wiryo, tt, 0.6,
                        lambda u: (G.gerak_membungkuk(wiryo, u, dalam=0.45,
                                                      expr="kaget"),
                                   G.set_lipsync(wiryo, 0)),
                        lambda u: bicara(wiryo, u + 8.0, 8.6, 11.8,
                                         semangat=0.8))
            taruh(lastri, 22.4, -22.0, hadap_deg(22.4, -22.0, 29, -27))
            diam(lastri, t, "senyum")
            taruh(bima, 23.4, -19.9, hadap_deg(23.4, -19.9, 29, -27))
            G.gerak_menunjuk(bima, t, "senyum"); G.set_lipsync(bima, 0)
            taruh(darto, 24.8, -22.8, hadap_deg(24.8, -22.8, 29, -27))
            diam(darto, t, "senyum")
            gerak_daun(t, DAUN_BANTARAN)
            pos = lerp((29.6, -27.8, 4.9), (29.0, -26.8, 4.3), halus(tt / 4))
            bidik(tuple(p + gg for p, gg in zip(pos, g)),
                  (24.2, -20.9, 0.4), lens=33, energi=22)
    elif n == 8:   # bubu diangkat, ikan melompat, terharu + tertawa
        angkat = halus(min(t / 3.0, 1.0))
        bz = 0.15 + 0.42 * angkat + 0.02 * math.sin(t * 2.1)
        bubu.location = (25.9, -19.6, bz)
        bubu.rotation_euler = (math.radians(3.0 * math.sin(t * 1.8)),
                               math.radians(3.4 * math.sin(t * 1.5 + 1)), 0)
        gerak_ikan(t, (25.9, -19.6, bz + 0.78), tinggi=0.55)
        gerak_riak(t, [(25.9, -19.6, 0.07), (28.4, -20.2, 0.07)])
        gerak_daun(t, DAUN_BANTARAN)
        taruh(wiryo, 24.3, -20.6, hadap_deg(24.3, -20.6, 29, -26.5))
        G.gerak_menunjuk(wiryo, t, "senyum"); G.set_lipsync(wiryo, 0)
        taruh(lastri, 23.1, -18.85, hadap_deg(23.1, -18.85, 29, -26.5))
        campur_pose(lastri, t, 6.5,
                    lambda tt: diam(lastri, tt, "senyum"),
                    lambda tt: bicara(lastri, tt, 6.5, 10.5, semangat=0.85))
        lompat = abs(math.sin(t * 2 * math.pi * 1.15)) ** 1.4
        taruh(bima, 24.8, -18.1, hadap_deg(24.8, -18.1, 29, -26.5),
              z=0.02 + 0.16 * lompat)          # melompat senang
        G.gerak_tertawa(bima, t)
        taruh(darto, 23.9, -21.6, hadap_deg(23.9, -21.6, 29, -26.5))
        campur_pose(darto, t, 4.5,
                    lambda tt: diam(darto, tt, "senyum"),
                    lambda tt: G.gerak_tertawa(darto, tt))
        pos = lerp((29.8, -27.6, 4.8), (29.0, -26.4, 4.1), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              (25.0, -19.8, 0.5), lens=33, energi=22)
    elif n == 9:   # malam: senter tergenggam menyapu, mata merah
        taruh(wiryo, 25.1, -20.0, hadap_deg(25.1, -20.0, 33.6, -17.6))
        wiryo.rotation_euler = (0, 0, wiryo.rotation_euler.z +
                                math.radians(1.3 * math.sin(t * 11.0)))
        campur_pose(wiryo, t, 6.5,
                    lambda tt: (G.gerak_menunjuk(wiryo, tt, "kaget"),
                                G.set_lipsync(wiryo, 0)),
                    lambda tt: bicara(wiryo, tt, 6.5, 10.5, semangat=0.7))
        target = lerp((29.6, -18.9, 0.07), (33.6, -17.6, 0.95),
                      halus(min(t / 6.0, 1.0)))
        target = (target[0], target[1] + 0.10 * math.sin(t * 2.2),
                  target[2])
        genggam_senter(t, target, energi=1400)
        oval.location = (29.8 + 0.5 * halus(min(t / 6.0, 1.0)),
                         -18.9 + 0.08 * math.sin(t * 2.2), 0.07)
        gerak_kucing(t, mata_kuat=13.0)
        gerak_riak(t, [(29.8, -18.9, 0.07), (31.8, -18.2, 0.07)])
        gerak_daun(t, DAUN_BANTARAN)
        pos = lerp((20.6, -26.6, 3.3), (21.6, -25.4, 2.7), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              lerp((27.6, -19.2, 0.7), (28.6, -18.6, 0.7), k), lens=34)
    elif n == 10:  # punchline: kucing + Mahmud, Wiryo terduduk lega
        def duduk_tertawa(tt):
            G.pose_duduk(wiryo, tinggi_dudukan=0.30)
            G.set_expr(wiryo, "tertawa"); G.set_lipsync(wiryo, 0)
            d = G._parts(wiryo)
            gk = math.sin(tt * 2 * math.pi * 2.6)
            d["lengan_kiri"].rotation_euler = (
                math.radians(-20 + 10 * gk), math.radians(118), 0)
            d["lengan_kanan"].rotation_euler = (
                math.radians(-20 - 10 * gk), math.radians(-118), 0)
            d["kepala"].rotation_euler = (
                math.radians(-13 + 6 * gk), 0,
                math.radians(7 * math.sin(tt * 2 * math.pi * 1.3)))
            d["badan"].scale = (1.05 + 0.03 * gk, 1.05 + 0.03 * gk,
                                0.95 - 0.03 * gk)
        taruh(wiryo, 25.1, -20.2, hadap_deg(25.1, -20.2, 33.6, -17.6))
        campur_pose(wiryo, t, 3.0,
                    lambda tt: (G.gerak_menunjuk(wiryo, tt, "kaget"),
                                G.set_lipsync(wiryo, 0)),
                    duduk_tertawa)
        taruh(darto, 23.9, -21.5, hadap_deg(23.9, -21.5, 29, -27))
        campur_pose(darto, t, 3.4,
                    lambda tt: (G.gerak_kaget(darto, tt + 0.3),
                                G.set_lipsync(darto, 0)),
                    lambda tt: G.gerak_tertawa(darto, tt))
        # senter tetap tergenggam; sesudah terduduk sorot turun ke air
        target = lerp((33.6, -17.6, 0.95), (30.6, -18.7, 0.07),
                      halus(max(0.0, (t - 3.0) / 3.0)))
        genggam_senter(t, target, energi=1600)
        oval.location = (29.6 + 0.4 * math.sin(t * 0.8), -18.9, 0.07)
        gerak_kucing(t, mata_kuat=10.0)
        taruh(mahmud, 34.35, -19.4, hadap_deg(34.35, -19.4, 22.5, -25.5))
        campur_pose(mahmud, t, 6.0,
                    lambda tt: G.gerak_tertawa(mahmud, tt),
                    lambda tt: bicara(mahmud, tt, 6.0, 9.5, semangat=1.2))
        joran.rotation_euler = (0, 0, math.radians(
            hadap_deg(34.35, -19.4, 28.5, -19.5) + 1.8 * math.sin(t * 1.6)))
        lampu_kepala.location = (34.05 + 0.05 * math.sin(t * 2.6),
                                 -19.7, 1.85 + 0.03 * math.sin(t * 5.2))
        gerak_riak(t, [(32.0, -19.2, 0.07), (29.6, -18.9, 0.07)])
        gerak_daun(t, DAUN_BANTARAN)
        pos = lerp((19.4, -28.6, 3.8), (20.2, -27.4, 3.2), k)
        bidik(tuple(p + gg for p, gg in zip(pos, g)),
              (29.2, -18.8, 0.7), lens=32)

def shot_dari_frame(f):
    sisa = f
    for i, n in enumerate(SHOT_FRAMES):
        if sisa <= n:
            return i + 1, (sisa - 1) / FPS, n / FPS
        sisa -= n
    return len(SHOT_FRAMES), (SHOT_FRAMES[-1] - 1) / FPS, SHOT_FRAMES[-1] / FPS

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
mode = args[0] if args else "audit"
print("JEJAK37 total", TOTAL, "frame", TOTAL / FPS, "dtk shot", DURASI,
      flush=True)
if mode == "audit":
    aktif = None
    for f in range(1, TOTAL + 1):
        n, t, dur = shot_dari_frame(f)
        if n != aktif:
            siapkan_shot(n); aktif = n
        pose_shot(n, t, dur)
        # view_layer.update() scene desa ~detik/frame: hanya saat audit
        if f % 24 == 1 or f == TOTAL:
            bpy.context.view_layer.update()
            m = at.audit()
            print("AUDIT f", f, "shot", n, m[:4] if m else "BERSIH",
                  flush=True)
    print("AUDIT_SELESAI total", TOTAL)
elif mode in ("contoh", "cek", "render"):
    if mode == "render":
        f0, f1 = int(args[1]), int(args[2])
        outdir = args[3]
        if len(args) > 4:
            scene.cycles.samples = int(args[4])
        daftar = [(f, "f%04d.png" % f) for f in range(f0, f1 + 1)]
    elif mode == "cek":
        outdir = args[1] if len(args) > 1 else "cek-jejak37"
        if len(args) > 2:
            scene.cycles.samples = int(args[2])
        daftar = []
        awal = 1
        for i, nf in enumerate(SHOT_FRAMES):
            daftar.append((awal + nf // 2, "cek%02d.png" % (i + 1)))
            awal += nf
    else:   # contoh 10 dtk: diorama + menyusuri + kilas balik + punchline
        outdir = args[1] if len(args) > 1 else "contoh-jejak37"
        if len(args) > 2:
            scene.cycles.samples = int(args[2])
        segmen = [(1, 0.0, 2.5), (3, 2.0, 4.5), (7, 1.0, 3.5),
                  (10, 3.0, 5.5)]
        daftar = []
        for shot, t0, t1 in segmen:
            awal = 1 + sum(SHOT_FRAMES[:shot - 1])
            for f in range(awal + int(t0 * FPS), awal + int(t1 * FPS)):
                daftar.append((f, "c%04d.png" % (len(daftar) + 1)))
    os.makedirs(outdir, exist_ok=True)
    aktif = None
    for f, nama in daftar:
        n, t, dur = shot_dari_frame(f)
        if n != aktif:
            siapkan_shot(n); aktif = n
            pose_shot(n, t, dur)
            bpy.context.view_layer.update()
            m = at.audit()
            print("AUDIT_AWAL_SHOT", n, m[:4] if m else "BERSIH", flush=True)
        pose_shot(n, t, dur)
        scene.render.filepath = os.path.join(outdir, nama)
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, "shot", n, nama, flush=True)
    print("RENDER_SELESAI", mode, len(daftar), "frame ->", outdir)
else:
    print("MODE_TIDAK_DIKENAL", mode, "(audit|contoh|cek|render)")
