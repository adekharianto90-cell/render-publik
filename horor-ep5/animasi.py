#!/usr/bin/env python3
"""Episode 5 Misteri Jam 12 Desa Sei Rotan:
'Rumah Kosong di Ujung Desa Berasap Tiap Malam Jumat'

41 shot FINAL urutan timeline.json jalur audio (114,458 dtk =
2747 frame @24fps, integrasi 23 Des 2026): nama shot persis
timeline, bobot = frame_count timeline, total dipaksakan
persis 2747. Jenis/kamera/pose memakai 40 sub-shot still yang
disetujui pengguna (revisi rumah/interior/semak/hijab 23 Des)
dipetakan mengikuti adegan timeline (mis. 01e-01g sesudah 04d,
07a-07b sebelum dialog 06a-06b, 09a sebelum 01h/05f); jenis
baru rumah_berasap_sepi/rumah_gelap_sepi/asap_atap_sore/
mira_warisan/dapur_bersama/anak_lewat untuk shot timeline yang
belum punya sub-shot sendiri. Framing rapat, tubuh utuh, hard
cut, kamera gerak terbatas lalu BERHENTI di 25% terakhir shot.
Teks 'EPISODE 5' 0-3 dtk urusan captions, tidak dibakar di
sini; shot 01a menyisakan ruang aman sepertiga atas.

Lip-sync dialog (Bima 02c mulai 16,001 dtk, Mira 06a-06b mulai
65,059 dtk): envelope asli qa/envelope_lipsync.json TERTANAM
di kode ini (digit 0-9 per frame @24fps, alias bima=anak_bima)
supaya paket render mandiri; file lipsync.json/envelope.json/
qa/envelope_lipsync.json di folder script menimpanya bila ada.
Narasi biasa mulut tertutup (amp=0 di luar jendela envelope).
Tertawa tidak ditimpa lip-sync.

Gerak (standar referensi terkunci + gerbang gerak): pose tegas
transisi smootherstep 0,45 dtk (gerak_pose_halus/gerak_* gaya
asalmula), jalan melangkah nyata ~1 langkah/dtk stride 0,55 m
fase dari jarak tempuh, posisi+fase kontinu antar-shot
se-adegan (anak 02a->02b->02d mundur, Mira 04a->04b->04c bawa
keranjang+kayu, warga 03a->03b, Sari/Darto 08c->08d), tertawa
tangan atas perut bergoyang mulut berlubang lidah tanpa gigi/
blush, siku polos tekuk maks 20 derajat searah wajar, hijab
bentuk pertama tidak menutup pipi (audit BVH semua pose),
glowing outline tipis (rig dunia), anti-tembus kecuali air.
Logika fisik: asap lahir di bara -> naik ke tudung -> pipa ->
cerobong lereng barat -> kolom luar miring angin timur-laut,
tiap kepul naik-membesar-memudar berurutan (bukan bola diam
berderet); api bara berkedip; ikan para-para di atas bara,
ikan gantung berayun di talinya; capit membalik ikan; kipas
mengipas bara; radio di meja jauh api antena bergetar halus;
pintu dibuka berengsel; jejak basah pipih menempel ubin
berkilau; daun/semak bergoyang; langit malam/magrib/pagi
bergradasi + awan bergerak; lampu praktis jatuh ke wajah.

Perbaikan warisan Ep4 (LAPORAN-PERBAIKAN): HE5 selalu dibangun
ulang dari aset_episode5.build(); migrasi stick_sendi dua ruas
polos semua stick ber-Hook (log MIGRASI_STICK_POLOS
hook_tersisa=0); armature hide_render; celana_jahitan selalu
sembunyi; gigi/blush selalu sembunyi.

Mode (argumen frame range sama seperti Ep4, siap GitHub):
  blender -b <blend> --python animasi.py -- render S E OUT [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUT SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
  blender -b <blend> --python animasi.py -- retime
Blend: desa_gaya_asalmula.blend terbaru (hijab membingkai wajah
23 Des) / slim-nya; HE5 dibangun in-memory. gaya_asalmula.py + aset_episode2/4/5.py dicari di
folder script, folder induk, ~/workspace/desa-tetap[/horor-sei-rotan].
"""
import json, math, os, sys
import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
for _p in (BASE, os.path.dirname(BASE),
           os.path.expanduser("~/workspace/desa-tetap/horor-sei-rotan"),
           os.path.expanduser("~/workspace/desa-tetap")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import gaya_asalmula as G
import aset_episode5 as A5

FPS = 24
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.cycles.transparent_max_bounces = 6
scene.cycles.use_light_tree = False
scene.render.use_persistent_data = False
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

# HE5 selalu dibangun ulang dari builder terbaru (revisi rumah/
# interior/semak 23 Des), tidak mengandalkan isi blend.
ASET = A5.build()

def _migrasi_stick_polos():
    """Stick satu tabung + Hook meledak jadi garis hitam saat root
    berpindah (cacat final Ep4). Ganti semua dengan stick_sendi
    dua ruas polos tanpa bola sendi."""
    diganti = 0
    for root in [o for o in bpy.data.objects
                 if o.name.startswith("AM_") and o.parent is None]:
        nama = [c.name.split('.')[0] for c in root.children_recursive]
        berjilbab = any('jilbab' in n for n in nama)
        for side, sx in (("kiri", -1), ("kanan", 1)):
            for jenis, pangkal_n, pivot_n in (
                    ("lengan", "lengan_" + side, "siku_" + side),
                    ("kaki", "kaki_" + side, "lutut_" + side)):
                pangkal = pivot = None
                for c in root.children_recursive:
                    base = c.name.split('.')[0]
                    if base == pangkal_n:
                        pangkal = c
                    elif base == pivot_n:
                        pivot = c
                if not pangkal or not pivot:
                    continue
                lama = [c for c in pangkal.children
                        if c.name.split('.')[0] == jenis + "_stick"]
                if not lama:
                    continue
                for o in lama:
                    bpy.data.objects.remove(o, do_unlink=True)
                if jenis == "lengan":
                    G.stick_sendi("lengan_stick", pangkal, pivot,
                                  -0.14 if berjilbab else 0.03, -0.56,
                                  0.027, 0.024, x_atas=0.0,
                                  x_bawah=0.02 * sx)
                else:
                    G.stick_sendi("kaki_stick", pangkal, pivot,
                                  0.02, -0.545, 0.028, 0.025)
                diganti += 1
    for o in [x for x in bpy.data.objects if 'stick' in x.name
              and any(m.type == 'HOOK' for m in x.modifiers)]:
        pangkal = o.parent
        pivot = [m.object for m in o.modifiers
                 if m.type == 'HOOK' and m.object][0]
        jenis = 'lengan' if 'lengan' in o.name else 'kaki'
        sx = -1 if 'kiri' in pivot.name else 1
        bpy.data.objects.remove(o, do_unlink=True)
        if pangkal and pivot:
            if jenis == 'lengan':
                G.stick_sendi('lengan_stick', pangkal, pivot, 0.03,
                              -0.56, 0.027, 0.024, x_bawah=0.02 * sx)
            else:
                G.stick_sendi('kaki_stick', pangkal, pivot, 0.02,
                              -0.545, 0.028, 0.025)
            diganti += 1
    sisa = sum(1 for o in bpy.data.objects if 'stick' in o.name
               and any(m.type == 'HOOK' for m in o.modifiers))
    print(f"MIGRASI_STICK_POLOS diganti={diganti} hook_tersisa={sisa}",
          flush=True)
    return sisa
HOOK_TERSISA = _migrasi_stick_polos()

def _bangun_ulang_hijab():
    """Jilbab selalu dibangun ulang in-memory dari buat_jilbab
    terbaru (perbaikan tembus Ep5 23 Des 2026: panel depan/
    belakang terangkat vertikal tanpa dorongan ke pipi,
    driver depan tidak mereda di lengan sangat ke atas),
    pola sama seperti HE5 dari aset_episode5.build() — paket
    render tidak bergantung versi jilbab di dalam blend.
    Material lama tiap pemakai dipertahankan, bentuk basis
    persis bentuk pertama, lokasi root tidak disentuh."""
    n = 0
    for root in [o for o in bpy.data.objects
                 if o.parent is None and o.name.startswith("AM_")]:
        lama = [c for c in root.children_recursive
                if c.name.split('.')[0] in ("jilbab", "jilbab_dada")]
        if not lama:
            continue
        mat = None
        for c in lama:
            if c.type == 'MESH' and c.data.materials:
                mat = c.data.materials[0]
                break
        for c in lama:
            bpy.data.objects.remove(c, do_unlink=True)
        d = G._parts(root)
        G.buat_jilbab(d["kepala"], d["badan"], root.name, mat)
        G.pasang_driver_jilbab(root)
        n += 1
    print(f"HIJAB_DIBANGUN_ULANG_ANIMASI pemakai={n}", flush=True)
    return n
HIJAB_DIBANGUN_ULANG = _bangun_ulang_hijab()
for o in bpy.data.objects:
    if o.type == 'ARMATURE':
        o.hide_render = True
    if o.name.split('.')[0].startswith('celana_jahitan'):
        o.hide_render = True
    # aset episode lain / latar nyasar tidak ikut Ep5
    if o.parent is None and o.name.startswith(
            ("HE_", "HE2_", "HE3_", "HE4_", "RM_", "bebek_", "DS_",
             "WL_", "BL_", "BL2_", "SL_", "PJ_", "pj_")):
        for x in [o] + list(o.children_recursive):
            x.hide_render = True
    if o.name.split('.')[0] == "gigi" or "blush" in o.name.lower():
        o.hide_render = True
# tekstur hilang -> warna dasar cokelat (pola still_episode5)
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
_tanah = bpy.data.objects.get("tanah_desa")
if _tanah and _tanah.data.materials:
    _tanah.data.materials[0] = G.mat_grass()

# asap lebih lembut dari still: alpha diturunkan, kepul membesar
# tumpang tindih + naik-memudar di aset_update (bukan bola diam)
for _nama, _alpha in (("HE5_Asap", 0.034), ("HE5_AsapTipis", 0.022)):
    _m = bpy.data.materials.get(_nama)
    if _m and _m.use_nodes:
        _bs = [n for n in _m.node_tree.nodes
               if n.type == 'BSDF_PRINCIPLED'][0]
        _bs.inputs["Alpha"].default_value = _alpha
        _bs.inputs["Emission Strength"].default_value = 0.45

# ---------- langit bergradasi + awan, cahaya praktis ----------
w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True
w.node_tree.nodes.clear()
_tc = w.node_tree.nodes.new('ShaderNodeTexCoord')
_sep = w.node_tree.nodes.new('ShaderNodeSeparateXYZ')
_ramp = w.node_tree.nodes.new('ShaderNodeValToRGB')
_ramp.color_ramp.elements[0].position = 0.42
_ramp.color_ramp.elements[1].position = 0.72
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(_tc.outputs["Normal"], _sep.inputs[0])
w.node_tree.links.new(_sep.outputs["Z"], _ramp.inputs[0])
_map_awan = w.node_tree.nodes.new('ShaderNodeMapping')
_map_awan.inputs['Scale'].default_value = (2.2, 2.2, 5.0)
w.node_tree.links.new(_tc.outputs["Normal"], _map_awan.inputs[0])
_noise_awan = w.node_tree.nodes.new('ShaderNodeTexNoise')
_noise_awan.inputs['Scale'].default_value = 1.15
_noise_awan.inputs['Detail'].default_value = 4.0
_noise_awan.inputs['Roughness'].default_value = 0.75
w.node_tree.links.new(_map_awan.outputs[0], _noise_awan.inputs[0])
_cramp_awan = w.node_tree.nodes.new('ShaderNodeValToRGB')
_cramp_awan.color_ramp.elements[0].position = 0.52
_cramp_awan.color_ramp.elements[0].color = (0, 0, 0, 1)
_cramp_awan.color_ramp.elements[1].position = 0.74
_cramp_awan.color_ramp.elements[1].color = (1, 1, 1, 1)
w.node_tree.links.new(_noise_awan.outputs['Fac'], _cramp_awan.inputs[0])
_cloudmix = w.node_tree.nodes.new('ShaderNodeMixRGB')
w.node_tree.links.new(_ramp.outputs[0], _cloudmix.inputs[1])
_cfac = w.node_tree.nodes.new('ShaderNodeMath')
_cfac.operation = 'MULTIPLY'; _cfac.inputs[1].default_value = 0.30
w.node_tree.links.new(_cramp_awan.outputs[0], _cfac.inputs[0])
w.node_tree.links.new(_cfac.outputs[0], _cloudmix.inputs[0])
w.node_tree.links.new(_cloudmix.outputs[0], _bg.inputs[0])
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
LAMPU_ADEGAN = cahaya("HE5_lampu_adegan_anim", (-2, -30, 3), 45)
LAMPU_DAPUR = cahaya("HE5_lampu_dapur_anim", (-6.8, -32.95, 2.0), 0)
LAMPU_TUNGKU = cahaya("HE5_lampu_tungku_anim", (-6.85, -34.45, 1.15),
                      0, (1.0, 0.5, 0.2))
LAMPU_BELAKANG = cahaya("HE5_lampu_belakang_anim", (-2.4, -37.5, 2.2), 0)

def _mat_emit(nama):
    m = bpy.data.materials.get(nama)
    if not m or not m.use_nodes:
        return None
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    return bs[0].inputs["Emission Strength"] if bs else None
EMIT_JENDELA = _mat_emit("HE5_JendelaNyala")
EMIT_BARA = _mat_emit("HE5_Bara")
EMIT_API = _mat_emit("HE5_ApiKecil")
EMIT_BASAH = _mat_emit("HE5_JejakBasah")
EMIT_LAMPU = _mat_emit("HE5_LampuGantung")

def set_cahaya(jenis_cahaya, gelap=0.0):
    if jenis_cahaya == "magrib":
        _ramp.color_ramp.elements[0].color = (0.98, 0.48, 0.20, 1)
        _ramp.color_ramp.elements[1].color = (0.10, 0.16, 0.42, 1)
        _bg.inputs[1].default_value = 1.15
        _cloudmix.inputs[2].default_value = (1.0, 0.62, 0.38, 1)
        _cfac.inputs[1].default_value = 0.55
        if SUN:
            SUN.data.energy = 2.0; SUN.data.color = (1.0, 0.58, 0.30)
            SUN.rotation_euler = Vector((-0.9, -0.25, -0.28)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
    elif jenis_cahaya == "pagi":
        _ramp.color_ramp.elements[0].color = (0.95, 0.82, 0.58, 1)
        _ramp.color_ramp.elements[1].color = (0.30, 0.55, 1.0, 1)
        _bg.inputs[1].default_value = 0.9
        _cloudmix.inputs[2].default_value = (1.0, 0.97, 0.92, 1)
        _cfac.inputs[1].default_value = 0.42
        if SUN:
            SUN.data.energy = 2.9; SUN.data.color = (1.0, 0.88, 0.66)
            SUN.rotation_euler = Vector((-0.55, 0.3, -0.8)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
    else:  # malam: gradasi biru gelap, aset/wajah tetap terbaca
        _ramp.color_ramp.elements[0].color = (0.045, 0.045, 0.095, 1)
        _ramp.color_ramp.elements[1].color = (0.008, 0.018, 0.065, 1)
        _bg.inputs[1].default_value = 1.25 * (1 - 0.55 * gelap)
        _cloudmix.inputs[2].default_value = (0.32, 0.36, 0.52, 1)
        _cfac.inputs[1].default_value = 0.30
        if SUN:
            SUN.data.energy = 1.25 * (1 - 0.5 * gelap)
            SUN.data.color = (0.55, 0.68, 1.0)
            SUN.data.angle = math.radians(4)
            SUN.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 300

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _smoother(x):
    x = max(0.0, min(1.0, x))
    return x * x * x * (x * (x * 6 - 15) + 10)
def hadap_deg(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))

# ---------- aktor + cache rig ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
ANAK_AM, WAJAH = {}, {}
for _n, _o in AM.items():
    ANAK_AM[_n] = [_o] + list(_o.children_recursive)
    WAJAH[_n] = {}
    for _c in _o.children_recursive:
        if _c.name.startswith("wajah_"):
            WAJAH[_n][_c.name.split('.')[0][6:]] = \
                [_c] + list(_c.children_recursive)
_WAJAH_SET = {id(o) for grup in WAJAH.values() for lst in grup.values()
              for o in lst}
ALIS = {}
for _n, _o in AM.items():
    ALIS[_n] = {}
    for _c in _o.children_recursive:
        if _c.name.startswith("wajah_"):
            ALIS[_n][_c.name.split('.')[0][6:]] = [
                (a, tuple(a.location), tuple(a.rotation_euler))
                for a in _c.children_recursive
                if a.name.split('.')[0] == "alis"]
ALIS_VAR = {
    "biasa":   (0.000, 0, 0, 0),
    "tegas":   (-0.022, -20, 20, 0),
    "curiga":  (-0.010, -24, 8, 0.030),
    "kaget":   (0.038, 14, -14, 0),
    "haru":    (0.026, 22, -22, 0),
    "sedih":   (-0.014, 18, -18, 0),
    "tertawa": (0.020, 10, -10, 0),
    "heran":   (0.012, -6, -4, 0.036),
}
ALIS_DIPAKAI = set()
def _fase_nama(nama):
    return (sum(ord(c) * (i + 3) for i, c in enumerate(nama)) % 97) / 97.0
def terapkan_alis(r, brow, tg):
    ALIS_DIPAKAI.add(brow)
    dz, ml, mr, satu = ALIS_VAR.get(brow, ALIS_VAR["biasa"])
    goyang = 0.007 * math.sin(tg * 2.3 + _fase_nama(r.name) * 6.28)
    for expr, daftar in ALIS[r.name[3:]].items():
        for a, loc0, rot0 in daftar:
            kiri = loc0[0] < 0
            a.location = (loc0[0], loc0[1],
                          loc0[2] + dz + goyang + (satu if kiri else 0))
            a.rotation_euler = (rot0[0], rot0[1],
                                rot0[2] + math.radians(
                                    (ml if kiri else mr)
                                    + 3.0 * math.sin(
                                        tg * 1.9 + _fase_nama(r.name) * 9)))
GIGI_BLUSH = [o for o in bpy.data.objects
              if o.name.split('.')[0] == "gigi"
              or "blush" in o.name.lower()]
HIJAB = {n for n, o in AM.items()
         if any('jilbab' in c.name.split('.')[0]
                for c in o.children_recursive)}

def _sembunyi(o, val):
    if o.hide_render != val:
        o.hide_render = val
    if o.hide_viewport != val:
        o.hide_viewport = val
def tampil(root_obj, on=True):
    for o in ANAK_AM[root_obj.name[3:]]:
        if o.name.split('.')[0].startswith('celana_jahitan'):
            _sembunyi(o, True); continue
        if id(o) in _WAJAH_SET:
            if not on:
                _sembunyi(o, True)
            continue
        _sembunyi(o, not on)
def hanya(cast):
    for n, r in AM.items():
        tampil(r, n in cast)
def tampil_root(root, on):
    if not root:
        return
    for x in [root] + list(root.children_recursive):
        if x.name.startswith("wajah_"):
            if not on:
                _sembunyi(x, True)
            continue
        _sembunyi(x, not on)

# ---------- 41 shot final urutan timeline.json ----------
# (nama persis timeline, jenis, cast, cam, target, lens,
#  gerak_cam, cahaya, bobot_detik=frame_count/24) total
#  2747 frame = 114,458 dtk. Jenis/kamera dari sub-shot still
#  yang disetujui, dipetakan mengikuti adegan timeline.
SHOTS = []
def shot(nama, jenis, cast, loc, target, lens, gc, cahaya_, bobot):
    SHOTS.append((nama, jenis, set(cast), loc, target, lens, gc,
                  cahaya_, bobot))
MI, WI, LA, BI, N1, N2, SI, SA, DA = (
    "bu_mira", "wiryo", "lastri", "anak_bima", "anak_ngaji1",
    "anak_ngaji2", "anak_sinta", "sari", "darto")
# 01 malam Jumat rumah kosong berasap
shot("01a_atas_desa_malam_turun_rumah_berasap", "atas_rumah", {WI},
     (2.6, -25.9, 4.6), (-4.7, -33.7, 1.45), 29, "turun", "malam", 86/24)
shot("01b_asap_atap_dapur_cu", "asap_cerobong_cu", set(),
     (-0.6, -30.2, 5.7), (-6.7, -34.4, 5.05), 38, "dolly", "malam", 59/24)
shot("01c_rumah_kosong_tanpa_penghuni", "rumah_berasap_sepi", set(),
     (2.6, -27.4, 2.3), (-3.6, -33.6, 1.2), 30, "dolly", "malam", 69/24)
shot("01d_pintu_jendela_wajan_bisikan_cu", "jendela_cu", set(),
     (-0.7, -30.3, 1.85), (-3.35, -34.35, 1.55), 36, "dolly", "malam", 98/24)
# 02 anak pulang mengaji mundur + dialog Bima
shot("02a_anak_pulang_mengaji_jalan", "anak_datang", {BI, N1},
     (1.8, -36.8, 1.9), (-0.8, -32.2, 1.0), 32, "pan", "malam", 41/24)
shot("02b_anak_mundur_kaget_rumah_berasap", "anak_mundur", {BI, N1},
     (1.6, -36.5, 1.9), (-1.0, -32.4, 1.05), 30, "dolly", "malam", 31/24)
shot("02c_bima_dialog_ada_yang_masak_cu", "bima_dialog", {BI, N1},
     (1.15, -29.55, 1.35), (-1.0, -32.05, 0.95), 38, "dolly", "malam", 35/24)
# 03 warga takut, pocong sekilas, jalan sepi
shot("03a_warga_tunjuk_rumah_berasap_takut", "warga_tunjuk", {WI, LA},
     (3.6, -27.9, 2.6), (-2.9, -34.0, 1.25), 29, "pan", "malam", 50/24)
shot("03b_pocong_sekilas_sumur_pohon", "pocong_sekilas", {WI, LA},
     (3.3, -28.4, 2.15), (-3.05, -34.75, 1.2), 28, "pan", "malam", 40/24)
shot("03c_jalan_ujung_desa_sepi_malam", "rumah_berasap_sepi", set(),
     (2.2, -28.2, 1.75), (-1.9, -32.6, 1.05), 30, "pan", "malam", 87/24)
# 04 sore Bu Mira santai, jalan bawa ikan + kayu, sampai rumah
shot("04a_mira_santai_sore_tersenyum", "mira_teras", {MI},
     (0.9, -29.9, 1.8), (-2.85, -33.1, 1.05), 34, "dolly", "magrib", 65/24)
shot("04b_mira_jalan_bawa_ikan_kayu_sore", "mira_jalan", {MI},
     (2.4, -37.2, 2.0), (-0.4, -32.6, 1.0), 32, "pan", "magrib", 46/24)
shot("04c_keranjang_ikan_kayu_bakar_cu", "keranjang_cu", {MI},
     (-0.1, -35.9, 1.5), (-1.55, -33.0, 0.9), 34, "dolly", "magrib", 37/24)
shot("04d_mira_sampai_rumah_kosong_sore", "mira_setapak", {MI},
     (2.3, -35.6, 1.95), (-1.7, -33.05, 1.05), 32, "pan", "magrib", 41/24)
# 01 lagi: malam berikutnya asap + bisikan, warga mundur
shot("01e_asap_naik_atap_dapur_malam_lagi", "asap_cerobong_cu", set(),
     (2.6, -25.9, 4.6), (-4.7, -33.7, 1.45), 29, "dolly", "malam", 91/24)
shot("01f_celah_atap_sss_wajan_cu", "asap_cerobong_cu", set(),
     (-0.6, -30.2, 5.7), (-6.7, -34.4, 5.05), 40, "dolly", "malam", 74/24)
shot("01g_jendela_gelap_bisikan_bayangan", "jendela_cu", set(),
     (-0.7, -30.3, 1.85), (-3.35, -34.35, 1.55), 38, "dolly", "malam", 81/24)
shot("03d_warga_dengar_bisikan_mundur", "lastri_kaget", {WI, LA},
     (-2.20, -30.20, 1.7), (0.30, -31.40, 1.0), 32, "dolly", "malam", 67/24)
# 05 reveal dapur: Mira sendiri mengasapi ikan
shot("05a_reveal_mira_tungku_dapur", "reveal_dapur", {MI},
     (-7.12, -31.32, 1.95), (-6.45, -34.35, 1.0), 27, "dolly", "malam", 87/24)
shot("05b_rumah_warisan_ibu_mira", "mira_warisan", {MI},
     (-4.85, -31.85, 1.78), (-6.2, -34.35, 1.12), 30, "dolly", "malam", 64/24)
shot("05c_mira_asapi_ikan_dapur", "capit_ikan_cu", {MI},
     (-5.45, -32.25, 1.72), (-6.45, -34.45, 1.22), 28, "dolly", "malam", 75/24)
shot("05d_asap_naik_tetangga_tidak_terganggu", "asap_atap_sore", set(),
     (2.6, -25.9, 4.6), (-4.7, -33.7, 1.45), 29, "dolly", "magrib", 61/24)
shot("05e_ikan_gantung_atas_bara_cu", "ikan_para_cu", set(),
     (-6.02, -32.85, 1.85), (-6.8, -34.5, 1.5), 31, "orbit", "malam", 56/24)
# 07 radio kecil = bisikan
shot("07a_radio_kecil_bisikan_cu", "radio_cu", set(),
     (-6.15, -32.35, 1.62), (-6.95, -31.05, 1.12), 32, "dolly", "malam", 59/24)
shot("07b_mira_dengar_radio_kipas_bara", "mira_radio", {MI},
     (-6.7, -33.6, 1.62), (-6.4, -31.35, 1.0), 27, "pan", "malam", 61/24)
# 06 dialog Mira (envelope 65,059 dtk, dua shot)
shot("06a_ikan_asap_capit_dialog_mira_cu", "capit_ikan_cu", {MI},
     (-5.30, -32.85, 1.8), (-6.55, -34.5, 1.28), 30, "orbit", "malam", 63/24)
shot("06b_wajah_mira_dialog_rumah_sempit_cu", "mira_dialog", {MI},
     (-4.85, -31.85, 1.78), (-6.2, -34.35, 1.12), 30, "dolly", "malam", 63/24)
# 09a kenangan belajar membaca, 01h gelap bertahun, 05f hidup lagi
shot("09a_mira_belajar_membaca_ruang_depan", "anak_belajar", {MI},
     (-3.85, -32.10, 1.75), (-5.05, -34.35, 0.80), 28, "dolly", "magrib", 103/24)
shot("01h_rumah_gelap_bertahun_ditakuti", "rumah_gelap_sepi", set(),
     (2.6, -27.4, 2.3), (-3.6, -33.6, 1.2), 30, "dolly", "malam", 85/24)
shot("05f_asap_dapur_rumah_hidup_lagi", "asap_atap_sore", set(),
     (2.6, -25.9, 4.6), (-4.7, -33.7, 1.45), 29, "dolly", "magrib", 94/24)
# 08 pagi pintu dibuka, dapur bersama, rumah paling ramai
shot("08a_mira_buka_pintu_lebar_pagi", "pintu_dibuka", {MI},
     (0.7, -30.15, 1.85), (-3.05, -33.15, 1.15), 34, "dolly", "pagi", 67/24)
shot("08b_warga_datang_bahan_masakan", "warga_bahan_datang", {SA, DA},
     (2.3, -37.0, 2.0), (-0.75, -33.05, 1.05), 29, "pan", "pagi", 71/24)
shot("08c_dapur_bersama_warga_memasak", "dapur_bersama", {MI, SA, DA},
     (-7.12, -31.32, 1.95), (-6.45, -34.35, 1.0), 27, "dolly", "pagi", 75/24)
shot("08d_rumah_paling_ramai_ujung_desa", "warga_masuk", {MI, SA, DA},
     (2.55, -36.7, 2.0), (-2.1, -33.45, 1.1), 29, "pan", "pagi", 72/24)
# 09 anak belajar tertawa + lewat berani
shot("09b_anak_belajar_tertawa_ruang_depan", "anak_tertawa",
     {MI, BI, SI, N2},
     (-3.72, -31.45, 1.8), (-4.75, -33.75, 0.72), 27, "dolly", "pagi", 69/24)
shot("09c_anak_lewat_berani_tidak_takut", "anak_lewat", {BI, N1, SI},
     (1.8, -36.8, 1.9), (-0.8, -32.2, 1.0), 32, "pan", "pagi", 65/24)
# 10 malam Jumat berikutnya: gelap, jejak basah, kaget
shot("10a_malam_jumat_rumah_gelap_mira_tidak_datang",
     "rumah_gelap_sepi", set(),
     (2.6, -25.9, 4.6), (-4.7, -33.7, 1.45), 29, "dolly", "malam", 77/24)
shot("10b_dapur_gelap_radio_mati_cu", "dapur_gelap", set(),
     (-6.15, -32.35, 1.62), (-6.95, -31.05, 1.12), 32, "dolly", "malam", 63/24)
shot("10c_jejak_basah_lantai_dapur_cu", "jejak_basah_cu", set(),
     (-6.35, -31.55, 1.35), (-7.12, -33.15, 0.2), 32, "dolly", "malam", 69/24)
shot("10d_jejak_pintu_belakang_ke_tungku", "jejak_tungku", {MI, WI},
     (-6.45, -31.3, 1.95), (-6.7, -34.2, 0.5), 27, "pan", "malam", 73/24)
shot("10e_mira_wiryo_kaget_tunjuk_jejak", "kaget_jejak", {MI, WI},
     (-6.35, -31.35, 2.0), (-6.6, -34.15, 0.55), 26, "dolly", "malam", 77/24)

# ---------- retime: placeholder -> timeline.json ----------
def _baca_timeline_json():
    tj = os.path.join(BASE, "timeline.json")
    if not os.path.exists(tj):
        return {}, None, "placeholder"
    try:
        data = json.load(open(tj))
    except Exception as e:
        print("TIMELINE_JSON_RUSAK", e, flush=True)
        return {}, None, "placeholder"
    bobot = {}
    mentah = data.get("bobot_detik") or data.get("durasi") or {}
    for k, v in mentah.items():
        bobot[k] = float(v)
    for s in data.get("shots", []):
        nama = s.get("nama") or s.get("shot") or s.get("id")
        if not nama:
            continue
        if s.get("durasi_detik") is not None:
            bobot[nama] = float(s["durasi_detik"])
        elif s.get("detik") is not None:
            bobot[nama] = float(s["detik"])
        elif s.get("durasi") is not None:
            bobot[nama] = float(s["durasi"])
        elif s.get("frame") is not None:
            bobot[nama] = float(s["frame"]) / FPS
        elif s.get("frames") is not None:
            bobot[nama] = float(s["frames"]) / FPS
        elif s.get("durasi_frame") is not None:
            bobot[nama] = float(s["durasi_frame"]) / FPS
        elif s.get("frame_count") is not None:
            bobot[nama] = float(s["frame_count"]) / FPS
    total = data.get("total_frame")
    # nama shot timeline beda dari animasi (mis. 41 shot jalur
    # audio): bila yang cocok < separuh, petakan menurut urutan
    # cerita agar total + ritme tetap mengikuti timeline final
    cocok = sum(1 for x in SHOTS
                if x[0] in bobot or x[0][:3] in bobot)
    if bobot and cocok == 0 and \
            abs(len(bobot) - len(SHOTS)) <= 2:
        vals = list(bobot.values())
        bobot = {SHOTS[i][0]: vals[min(i, len(vals) - 1)]
                 for i in range(len(SHOTS))}
        return bobot, (int(total) if total else None), \
            "timeline.json-urutan"
    return bobot, (int(total) if total else None), "timeline.json"

def retime(bobot=None, total_frame=None):
    """Rentang frame tiap shot dari bobot detik (nama penuh atau
    id pendek 01a). Tanpa argumen: timeline.json bila ada, selain
    itu placeholder. total_frame dipaksakan persis bila diberi."""
    if bobot is None:
        bobot, total_json, sumber = _baca_timeline_json()
        if total_frame is None:
            total_frame = total_json
    else:
        sumber = "argumen"
    ns = []
    for x in SHOTS:
        detik = bobot.get(x[0], bobot.get(x[0][:3], x[8]))
        ns.append(max(18, int(round(float(detik) * FPS))))
    if total_frame and sum(ns) != int(total_frame):
        # skala proporsional agar ritme antar-shot terjaga,
        # sisa pembulatan masuk shot terpanjang
        skala = int(total_frame) / sum(ns)
        ns = [max(18, int(round(n * skala))) for n in ns]
        diff = sum(ns) - int(total_frame)
        i_max = ns.index(max(ns))
        ns[i_max] = max(18, ns[i_max] - diff)
    hasil, f = [], 1
    for (nama, jenis, cast, loc, target, lens, gc, cah, b), n in \
            zip(SHOTS, ns):
        hasil.append((nama, jenis, cast, loc, target, lens, gc, cah,
                      f, f + n - 1))
        f += n
    return hasil, sumber

def timeline():
    return retime()[0]
TL = {x[0]: (x[8], x[9]) for x in timeline()}
TOTAL_FRAME = timeline()[-1][9]
TOTAL_DETIK = TOTAL_FRAME / FPS
SUMBER_TIMELINE = retime()[1]
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# ---------- lip-sync dialog: envelope file / fallback pola ----------
def _baca_lipsync():
    for nama_file in ("lipsync.json", "envelope.json",
                      os.path.join("qa", "envelope_lipsync.json"),
                      "timeline.json"):
        p = os.path.join(BASE, nama_file)
        if not os.path.exists(p):
            continue
        try:
            data = json.load(open(p))
        except Exception:
            continue
        mentah = data.get("lipsync") or data.get("envelope") or \
            (data if nama_file != "timeline.json" else {})
        hasil = {}
        for aktor, daftar in (mentah or {}).items():
            if isinstance(daftar, dict):
                daftar = [daftar]
            entri = []
            for d in daftar:
                if isinstance(d, dict):  # qa/envelope_lipsync.json
                    entri.append((float(d.get("mulai_detik",
                                              d.get("mulai", 0))),
                                  str(d.get("digit", ""))))
                else:
                    entri.append((float(d[0]), str(d[1])))
            hasil[aktor] = entri
        if hasil:
            return hasil, nama_file
    return {}, "fallback-pola"
LIPSYNC, SUMBER_LIPSYNC = _baca_lipsync()
# Envelope asli TERTANAM (qa/envelope_lipsync.json 23 Des 2026)
# supaya paket render mandiri tanpa folder qa/; file eksternal
# di atas menimpanya bila ada. Kunci file "bima" = aktor
# "anak_bima" di animasi (alias wajib, tanpa ini mulut Bima
# diam sepanjang dialog karena fallback ikut tertekan).
_ENVELOPE_TERTANAM = {
    "anak_bima": [(16.001,
                   "4466655664444346786456741000")],
    "bu_mira": [(65.059,
                 "9875456755665565346676655534566555420133"
                 "3222221000014788888743334466766531135666"
                 "42000000022545345644444556420025766642")],
}
_ALIAS_LIPSYNC = {"bima": "anak_bima", "mira": "bu_mira"}
for _k in list(LIPSYNC):
    if _k in _ALIAS_LIPSYNC:
        LIPSYNC.setdefault(_ALIAS_LIPSYNC[_k], LIPSYNC.pop(_k))
if not LIPSYNC:
    LIPSYNC = dict(_ENVELOPE_TERTANAM)
    SUMBER_LIPSYNC = "tertanam-envelope-asli"
# shot dialog + jendela bicara (fraksi shot) untuk fallback pola;
# envelope asli (detik absolut) selalu menang bila file ada.
DIALOG = {"bima_dialog": (BI, 0.12, 0.92),
          "mira_dialog": (MI, 0.08, 0.96),
          "mira_tunjuk_jendela": (MI, 0.15, 0.85)}
def amp_lipsync(nama, tg, jenis=None, u=0.0):
    for mulai, digit in LIPSYNC.get(nama, ()):
        i = int((tg - mulai) * FPS)
        if 0 <= i < len(digit):
            return int(digit[i]) / 9.0
    if LIPSYNC:
        return 0.0  # envelope asli ada: di luar jendelanya diam
    d = DIALOG.get(jenis)
    if not d or d[0] != nama or not (d[1] <= u <= d[2]):
        return 0.0
    # pola suku kata fallback: denyut 3,4 Hz + jeda antar-frasa
    frasa = 0.5 + 0.5 * math.sin(tg * 2 * math.pi * 0.42 + 1.1)
    if frasa < 0.16:
        return 0.0
    suku = abs(math.sin(tg * 2 * math.pi * 3.4
                        + 0.9 * math.sin(tg * 2 * math.pi * 1.3)))
    return max(0.0, min(1.0, (suku - 0.18) * 1.45)) * \
        (0.55 + 0.45 * frasa)

# ---------- posisi + gerak kontinu per jenis ----------
# POS: jenis -> aktor -> (x, y, hadap, z); hadap 0=selatan,
# 90=timur, -90=barat, 180=utara (wajah lokal -Y).
# MOVE: jenis -> aktor -> (titik_jalur, mode, z, jarak_awal)
# mode jalan = maju searah jalur; mundur = melangkah mundur
# sambil menghadap rumah (fase kaki terbalik, badan tidak
# berbalik). Kecepatan dari panjang jalur/durasi shot hasil
# retime; jalur dirancang ~0,55 m/dtk pada placeholder.
POS = {
    "atas_rumah": {WI: (-0.55, -30.9, 128, 0.02)},
    "wiryo_kaget": {WI: (-0.55, -30.9, 118, 0.02)},
    "bima_dialog": {BI: (-0.55, -31.25, 122, 0.02),
                    N1: (-0.85, -32.35, 116, 0.02)},
    "warga_tunjuk": {WI: (-0.15, -32.55, 124, 0.02),
                     LA: (0.5, -31.6, 122, 0.02)},
    "pocong_sekilas": {WI: (-0.15, -32.55, 124, 0.02),
                       LA: (0.5, -31.6, 122, 0.02)},
    "mira_teras": {MI: (-2.55, -33.0, 128, 0.18)},
    "mira_warisan": {MI: (-5.85, -34.15, 112, 0.18)},
    "dapur_bersama": {MI: (-5.85, -34.15, -140, 0.18),
                      SA: (-6.60, -34.20, 150, 0.18),
                      DA: (-5.60, -33.60, -150, 0.18)},
    "reveal_dapur": {MI: (-5.95, -33.85, -152, 0.18)},
    "asap_tudung_cu": {MI: (-5.95, -33.85, -152, 0.18)},
    "mira_kipas": {MI: (-6.02, -33.72, -158, 0.18)},
    "capit_ikan_cu": {MI: (-5.85, -34.15, -140, 0.18)},
    "mira_dialog": {MI: (-5.85, -34.15, 112, 0.18)},
    "ikan_balik_cu": {MI: (-5.85, -34.15, -140, 0.18)},
    "mira_tunjuk_jendela": {MI: (-5.85, -34.15, 98, 0.18)},
    "mira_radio": {MI: (-6.18, -31.95, 12, 0.18)},
    "radio_skala_cu": {MI: (-6.18, -31.95, 12, 0.18)},
    "mira_angguk_radio": {MI: (-6.18, -31.95, 18, 0.18)},
    "mira_melambai": {MI: (-2.55, -33.0, 128, 0.18)},
    "anak_belajar": {MI: (-5.35, -34.55, 138, 0.18),
                     BI: (-4.15, -33.95, 128, 0.20),
                     SI: (-4.05, -32.45, 132, 0.20),
                     N2: (-4.95, -32.75, 124, 0.20)},
    "mira_mengajari": {MI: (-5.35, -34.55, 138, 0.18),
                       BI: (-4.15, -33.95, 128, 0.20),
                       SI: (-4.05, -32.45, 132, 0.20),
                       N2: (-4.95, -32.75, 124, 0.20)},
    "anak_tertawa": {MI: (-5.35, -34.55, 138, 0.18),
                     BI: (-4.15, -33.95, 128, 0.20),
                     SI: (-4.05, -32.45, 132, 0.20),
                     N2: (-4.95, -32.75, 124, 0.20)},
    "semua_tertawa": {MI: (-5.35, -34.55, 138, 0.18),
                      BI: (-4.15, -33.95, 128, 0.20),
                      SI: (-4.05, -32.45, 132, 0.20),
                      N2: (-4.95, -32.75, 124, 0.20)},
    "dapur_gelap": {MI: (-6.62, -33.55, 168, 0.18),
                    WI: (-6.02, -34.62, 172, 0.18)},
    "jejak_tungku": {MI: (-6.62, -33.55, 168, 0.18),
                     WI: (-6.02, -34.62, 172, 0.18)},
    "kaget_jejak": {MI: (-6.62, -33.55, 168, 0.18),
                    WI: (-6.02, -34.62, 172, 0.18)},
}
MOVE = {
    # anak datang dari utara jalan, berhenti di depan pagar,
    # lalu mundur kontinu (02b->02c diam dialog->02d mundur lagi)
    "anak_datang": {
        BI: ([(-0.30, -31.10), (-0.60, -31.45), (-0.95, -31.85)],
             "jalan", 0.02, 0.0),
        N1: ([(-0.55, -32.00), (-0.85, -32.45), (-1.20, -32.95)],
             "jalan", 0.02, 0.28)},
    "anak_lewat": {
        BI: ([(-0.20, -31.20), (-0.65, -31.80), (-1.10, -32.40)],
             "jalan", 0.02, 0.0),
        N1: ([(-0.45, -31.85), (-0.90, -32.45), (-1.35, -33.05)],
             "jalan", 0.02, 0.28),
        SI: ([(0.30, -31.75), (-0.15, -32.35), (-0.60, -32.95)],
             "jalan", 0.02, 0.56)},
    "anak_mundur": {
        BI: ([(-0.95, -31.85), (-0.55, -31.25)], "mundur", 0.02, 0.0),
        N1: ([(-1.20, -32.95), (-0.85, -32.35)], "mundur", 0.02, 0.28)},
    "anak_mundur_lagi": {
        BI: ([(-0.55, -31.25), (0.15, -30.35)], "mundur", 0.02, 0.72),
        N1: ([(-0.85, -32.35), (-0.15, -31.45)], "mundur", 0.02, 1.0)},
    # warga datang, menunjuk (diam), pocong sekilas, mundur kaget
    "warga_datang": {
        WI: ([(0.35, -30.95), (-0.15, -32.55)], "jalan", 0.02, 0.0),
        LA: ([(1.15, -29.9), (0.5, -31.6)], "jalan", 0.02, 0.28)},
    "lastri_kaget": {
        WI: ([(-0.15, -32.55), (0.40, -31.45)], "mundur", 0.02, 0.0),
        LA: ([(0.5, -31.6), (0.80, -30.95)], "mundur", 0.02, 0.28)},
    # Mira sore: jalan utama -> gerbang -> setapak -> teras,
    # satu perjalanan kontinu 04a->04b->04c (fase kaki menyambung)
    # urutan timeline: jalan (04b) -> keranjang CU (04c) ->
    # setapak sampai teras (04d), posisi+fase kaki kontinu
    "mira_jalan": {MI: ([(-0.30, -32.10), (-0.95, -32.90)],
                        "jalan", 0.02, 0.0)},
    "keranjang_cu": {MI: ([(-0.95, -32.90), (-1.80, -33.0)],
                          "jalan", 0.06, 1.03)},
    "mira_setapak": {MI: ([(-1.80, -33.0), (-2.55, -33.0)],
                          "jalan", 0.14, 1.88)},
    # pintu dibuka: Mira melangkah dari dalam ke teras
    "pintu_dibuka": {MI: ([(-3.75, -33.0), (-2.55, -33.0)],
                          "jalan", 0.18, 0.0)},
    # warga pagi datang bawa bahan, masuk sampai teras
    "warga_bahan_datang": {
        SA: ([(0.35, -31.30), (-0.65, -32.15)], "jalan", 0.02, 0.0),
        DA: ([(0.30, -32.40), (-0.48, -33.85)], "jalan", 0.02, 0.28)},
    "warga_masuk": {
        MI: ([(-2.55, -33.0), (-2.55, -33.0)], "diam", 0.18, 0.0),
        SA: ([(-0.65, -32.15), (-1.85, -32.55)], "jalan", 0.02, 2.15),
        DA: ([(-0.48, -33.85), (-1.70, -33.65)], "jalan", 0.06, 2.43)},
}
DUR_JENIS = {}
for _x in timeline():
    DUR_JENIS[_x[1]] = (_x[9] - _x[8] + 1) / FPS

def _di_jalur(titik, jarak):
    """Titik + arah pada jarak tempuh sepanjang polijalur."""
    sisa = jarak
    for i in range(len(titik) - 1):
        a, b = titik[i], titik[i + 1]
        seg = math.dist(a, b)
        if sisa <= seg or i == len(titik) - 2:
            k = max(0.0, min(1.0, sisa / max(0.001, seg)))
            return (a[0] + (b[0] - a[0]) * k,
                    a[1] + (b[1] - a[1]) * k,
                    b[0] - a[0], b[1] - a[1])
        sisa -= seg
    a, b = titik[-2], titik[-1]
    return b[0], b[1], b[0] - a[0], b[1] - a[1]

def posisi_aktor(jenis, nama, u):
    """(x, y, hadap, z, kecepatan, jarak_tempuh, mode)."""
    mv = MOVE.get(jenis, {}).get(nama)
    if mv:
        titik, mode, z, jarak_awal = mv
        total = sum(math.dist(titik[i], titik[i + 1])
                    for i in range(len(titik) - 1))
        dur = DUR_JENIS.get(jenis, 2.5)
        # langkah mulai/berhenti halus di ujung shot jalan jauh,
        # tapi fase kaki tetap dari jarak tempuh sebenarnya
        k = _smoother(u / 0.18) * 0.09 + \
            (max(0.0, min(1.0, (u - 0.09) / 0.82))) * 0.82 + \
            _smoother((u - 0.91) / 0.09) * 0.09 if total > 0.05 else 0.0
        k = max(0.0, min(1.0, k))
        x, y, dx, dy = _di_jalur(titik, total * k)
        if mode == "mundur":
            hadap = hadap_deg(x, y, -4.2, -34.2)  # tetap hadap rumah
        elif total > 0.05:
            hadap = hadap_deg(0, 0, dx, dy)
            # condongkan wajah ke kamera selatan agar ekspresi
            # terbaca tanpa berjalan menyamping
            bias = 34.0 if jenis in ("mira_jalan", "mira_setapak",
                                      "keranjang_cu") else (
                55.0 if jenis in ("anak_mundur",
                                  "anak_mundur_lagi") else 26.0)
            hadap += bias if hadap < 0 else -bias
        else:
            hadap = POS.get(jenis, {}).get(nama, (0, 0, 128, z))[2]
        kec = total / max(0.1, dur) if total > 0.05 else 0.0
        return x, y, hadap, z, kec, jarak_awal + total * k, mode
    x, y, hadap, z = POS.get(jenis, {}).get(nama, (-2.0, -33.0, 128, 0.02))
    return x, y, hadap, z, 0.0, 0.0, "diam"

# ---------- pose halus per jenis ----------
def P(expr, lk=(-8, 12, 4), rk=(-8, -12, -4), kep=(2, 0, 4),
      brot=(0, 0, 0), bloc=(0, 0, 0.55)):
    return {"expr": expr, "lengan_kiri_rot": lk,
            "lengan_kanan_rot": rk, "kepala_rot": kep,
            "badan_rot": brot, "badan_loc": bloc}
KAGET1 = P("kaget", (-45, 65, 10), (-45, -65, -10), (-14, 0, -6), (7, 0, 0))
KAGET2 = P("kaget", (-52, 30, 12), (-95, -32, -12), (-10, 0, 10), (6, 0, 0))
SEQ = {
    "atas_rumah": {WI: [(1.7, KAGET1), (1.7, KAGET2)]},
    "wiryo_kaget": {WI: [(0.75, KAGET1), (0.75, KAGET2)]},
    "anak_mundur": {n: [(0.75, KAGET1), (0.75, KAGET2)]
                    for n in (BI, N1)},
    "anak_mundur_lagi": {n: [(0.75, KAGET2), (0.75, KAGET1)]
                         for n in (BI, N1)},
    "bima_dialog": {N1: [(1.25, KAGET1), (1.25, KAGET2)]},
    "lastri_kaget": {LA: [(0.75, KAGET1), (0.75, KAGET2)],
                     WI: [(0.75, KAGET2), (0.75, KAGET1)]},
    "pocong_sekilas": {WI: [(0.9, KAGET1), (0.9, KAGET2)],
                       LA: [(0.9, KAGET2), (0.9, KAGET1)]},
    "kaget_jejak": {MI: [(1.7, P("kaget", (-30, 26, 8), (-92, -16, -8),
                                 (10, 0, -7), (-8, 0, 0),
                                 (0, 0.03, 0.51))),
                         (1.7, KAGET2)],
                    WI: [(1.7, P("kaget", (-20, 18, 6), (-108, -10, -6),
                                 (8, 0, -8), (-6, 0, 0),
                                 (0, 0.03, 0.51))),
                         (1.7, KAGET1)]},
    "dapur_gelap": {MI: [(1.5, P("kaget", (-26, 24, 8), (-64, -20, -10),
                                 (12, 0, -6), (-9, 0, 0),
                                 (0, 0.03, 0.51))),
                         (1.5, P("kaget", (-44, 28, 10), (-88, -18, -8),
                                 (16, 0, 6), (-11, 0, 0),
                                 (0, 0.04, 0.50)))],
                    WI: [(1.5, P("kaget", (-20, 18, 6), (-88, -14, -8),
                                 (10, 0, -7), (-8, 0, 0),
                                 (0, 0.03, 0.51))),
                         (1.5, P("kaget", (-42, 26, 10), (-62, -22, -10),
                                 (14, 0, 7), (-10, 0, 0),
                                 (0, 0.03, 0.50)))]},
    "jejak_tungku": {MI: [(1.25, P("kaget", (-30, 26, 8), (-92, -16, -8),
                                   (12, 0, -7), (-9, 0, 0),
                                   (0, 0.03, 0.51))),
                          (1.25, P("kaget", (-48, 30, 12), (-70, -24, -10),
                                   (16, 0, 6), (-11, 0, 0),
                                   (0, 0.04, 0.50)))],
                     WI: [(1.25, P("kaget", (-20, 18, 6), (-108, -10, -6),
                                   (10, 0, -8), (-7, 0, 0),
                                   (0, 0.03, 0.51))),
                          (1.25, P("kaget", (-44, 28, 10), (-84, -20, -10),
                                   (14, 0, 7), (-10, 0, 0),
                                   (0, 0.03, 0.50)))]},
    "reveal_dapur": {MI: [(1.7, P("senyum", (-34, 20, 10), (-58, -18, -12),
                                  (6, 0, -7), (-7, 0, 0),
                                  (0, 0.02, 0.52))),
                          (1.7, P("senyum", (-52, 22, 12), (-40, -20, -10),
                                  (2, 0, 7), (-5, 0, 0),
                                  (0, 0.02, 0.53)))]},
    "asap_tudung_cu": {MI: [(1.25, P("senyum", (-40, 20, 10),
                                     (-62, -18, -12), (-6, 0, -6),
                                     (-5, 0, 0), (0, 0.02, 0.53))),
                            (1.25, P("senyum", (-56, 22, 12),
                                     (-44, -20, -10), (-10, 0, 6),
                                     (-4, 0, 0), (0, 0.02, 0.54)))]},
    "mira_warisan": {MI: [(1.3, P("senyum", (-30, 22, 10), (-58, -18, -12),
                                  (-8, 0, -8), (-6, 0, 0),
                                  (0, 0.02, 0.53))),
                          (1.3, P("senyum", (-48, 24, 12), (-42, -20, -10),
                                  (-2, 0, 8), (-4, 0, 0),
                                  (0, 0.02, 0.54)))]},
    "mira_teras": {MI: [(1.25, P("senyum", (-26, 18, 8), (-64, -16, -12),
                                 (-4, 0, -7), (-5, 0, 0))),
                        (1.25, P("senyum", (-46, 22, 10), (-42, -18, -10),
                                 (2, 0, 7), (-4, 0, 0)))]},
}
EXPR_JALAN = {"anak_datang": "senyum", "anak_mundur": "kaget",
              "anak_mundur_lagi": "kaget", "warga_datang": "netral",
              "lastri_kaget": "kaget", "mira_jalan": "senyum",
              "mira_setapak": "senyum", "keranjang_cu": "senyum",
              "pintu_dibuka": "senyum",
              "warga_bahan_datang": "senyum", "warga_masuk": "senyum",
              "anak_lewat": "senyum"}
OFFSET = {MI: 0.0, WI: 0.37, LA: 0.73, BI: 1.11, N1: 1.53,
          N2: 1.91, SI: 2.29, SA: 2.67, DA: 3.05}
DUDUK = {"anak_belajar", "mira_mengajari", "anak_tertawa",
         "semua_tertawa"}

def tertawa_tangan_atas(r, tg, nama):
    G.gerak_tertawa(r, tg + OFFSET[nama])
    d = G._parts(r)
    g = math.sin((tg + OFFSET[nama]) * 2 * math.pi * 2.6)
    # rotasi terukur: tangan di atas pusat kepala, menyebar
    # keluar siluet (cek posisi tangan dunia 23 Des)
    if nama in HIJAB:  # sedikit ke depan, bebas jilbab dada/pipi
        d["lengan_kiri"].rotation_euler = (
            math.radians(-18 + 9 * g), math.radians(124),
            math.radians(10))
        d["lengan_kanan"].rotation_euler = (
            math.radians(-18 - 9 * g), math.radians(-124),
            math.radians(-10))
    else:
        d["lengan_kiri"].rotation_euler = (
            math.radians(-16 + 9 * g), math.radians(128),
            math.radians(12))
        d["lengan_kanan"].rotation_euler = (
            math.radians(-16 - 9 * g), math.radians(-128),
            math.radians(-12))
    for k in ("siku_kiri", "siku_kanan"):
        if k in d:
            d[k].rotation_euler = (math.radians(-6 + 6 * g), 0, 0)

def pose_aktor(jenis, nama, t, tg, u, kec, jarak, mode):
    r = AM[nama]
    d = G._parts(r)
    # --- dialog: gestur bicara, mulut dari envelope/fallback ---
    if jenis in DIALOG and DIALOG[jenis][0] == nama:
        G.gerak_bicara(r, tg, semangat=0.95, amp=0.0)
        if jenis == "bima_dialog":  # tunjuk rumah, wajah kaget
            G.set_expr(r, "kaget")
            tunjuk = 0.5 + 0.5 * math.sin(tg * 2 * math.pi * 0.9)
            d["lengan_kanan"].rotation_euler = (
                math.radians(-72 - 24 * tunjuk), math.radians(-14), 0)
            d["kepala"].rotation_euler = (
                math.radians(-6 - 8 * tunjuk), 0,
                math.radians(-6 * tunjuk))
        elif jenis == "mira_dialog":
            # tangan kanan memegang capit ke ikan, kiri gestur kata
            G.set_expr(r, "senyum")
            kata = math.sin(tg * 2 * math.pi * 1.7)
            d["lengan_kanan"].rotation_euler = (
                math.radians(-60 - 6 * kata), math.radians(-16),
                math.radians(-10))
            d["lengan_kiri"].rotation_euler = (
                math.radians(-36 - 14 * kata), math.radians(24),
                math.radians(12))
        elif jenis == "mira_tunjuk_jendela":
            G.set_expr(r, "senyum")
            denyut = math.sin(tg * 2 * math.pi * 1.2)
            d["lengan_kiri"].rotation_euler = (
                math.radians(-68 + 4 * denyut), math.radians(18),
                math.radians(10))  # tunjuk jendela barat/tetangga
            d["kepala"].rotation_euler = (
                math.radians(-4), math.radians(16),
                math.radians(5 * denyut))
        return
    # --- kerja dapur spesifik ---
    if jenis in ("mira_kipas", "mira_radio", "radio_skala_cu",
                 "mira_angguk_radio") and nama == MI:
        G.gerak_diam_hidup(r, tg, "senyum")
        ayun = math.sin(tg * 2 * math.pi * 1.55)  # kipas ke bara
        d["lengan_kanan"].rotation_euler = (
            math.radians(-52 - 14 * (0.5 + 0.5 * ayun)),
            math.radians(-18), math.radians(-12))
        d["lengan_kiri"].rotation_euler = (
            math.radians(-24 + 6 * ayun), math.radians(20),
            math.radians(10))
        if jenis in ("mira_radio", "mira_angguk_radio"):
            angguk = math.sin(tg * 2 * math.pi * 0.85)
            d["kepala"].rotation_euler = (
                math.radians(4 + 7 * angguk), 0,
                math.radians(6 * math.sin(tg * 2 * math.pi * 0.45)))
        else:
            d["kepala"].rotation_euler = (
                math.radians(10 + 4 * ayun), 0,
                math.radians(4 * math.sin(tg * 0.8)))
        d["badan"].rotation_euler = (math.radians(-9), 0,
                                     math.radians(3 * ayun))
        return
    if jenis in ("capit_ikan_cu", "ikan_balik_cu",
                 "dapur_bersama") and nama == MI:
        G.gerak_diam_hidup(r, tg, "senyum")
        # membalik ikan: raih capit, angkat-putar, letakkan lagi
        siklus = (t / 1.25) % 1.0
        angkat = math.sin(siklus * math.pi)
        d["lengan_kanan"].rotation_euler = (
            math.radians(-56 - 14 * angkat), math.radians(-14),
            math.radians(-16 * angkat))
        d["lengan_kiri"].rotation_euler = (
            math.radians(-30 + 8 * angkat), math.radians(20),
            math.radians(10))
        d["kepala"].rotation_euler = (
            math.radians(16 - 8 * angkat), 0,
            math.radians(-6 * angkat))
        d["badan"].rotation_euler = (math.radians(-13 - 5 * angkat),
                                     0, math.radians(4 * angkat))
        return
    # --- belajar / tertawa duduk di tikar ---
    if jenis in DUDUK:
        if nama == MI:
            if jenis == "semua_tertawa":
                tertawa_tangan_atas(r, tg, nama)
            elif jenis == "mira_mengajari":
                G.gerak_menunjuk(r, tg, "senyum")  # ke papan tulis
                # tunjuk keluar di bawah hem hijab (baku -88
                # menembus panel dada)
                denyut = math.sin(tg * 2 * math.pi * 1.4)
                d["lengan_kanan"].rotation_euler = (
                    math.radians(-68 + 4 * denyut), 0,
                    math.radians(-6))
                d["kepala"].rotation_euler.z += math.radians(
                    5 * math.sin(tg * 1.4))
            else:
                G.gerak_diam_hidup(r, tg, "senyum")
                d["lengan_kanan"].rotation_euler = (
                    math.radians(-52 + 10 * math.sin(tg * 2.0)),
                    math.radians(-20), math.radians(-10))
            return
        if jenis in ("anak_tertawa", "semua_tertawa"):
            tertawa_tangan_atas(r, tg, nama)
            d["badan"].location.z -= 0.30  # duduk di tikar
            return
        # belajar: menunduk ke buku, tangan menulis/menunjuk baris
        G.gerak_diam_hidup(r, tg + OFFSET[nama], "senyum")
        d["badan"].location.z -= 0.30
        tulis = math.sin(tg * 2 * math.pi * 1.1 + OFFSET[nama] * 3)
        d["lengan_kanan"].rotation_euler = (
            math.radians(-54 - 12 * tulis), math.radians(-18), 0)
        d["lengan_kiri"].rotation_euler = (
            math.radians(-40), math.radians(22), math.radians(10))
        d["kepala"].rotation_euler = (
            math.radians(20 + 4 * tulis), 0,
            math.radians(5 * math.sin(tg * 0.7 + OFFSET[nama])))
        d["badan"].rotation_euler = (math.radians(-16), 0,
                                     math.radians(3 * tulis))
        return
    # --- menunjuk / melambai ---
    if jenis == "warga_tunjuk":
        G.gerak_menunjuk(r, tg, "kaget")
        return
    if jenis == "mira_melambai" or \
            (jenis == "warga_masuk" and nama == MI):
        G.gerak_melambai(r, tg, "senyum")
        # lambaian pemakai hijab diarahkan sedikit lebih
        # ke depan-bawah (pola Ep4 tertawa atas-depan):
        # ayunan baku ry -122+-18 menembus tepi bawah bola
        # jilbab (sisa audit Ep5 38/1004 probe langkah-2,
        # shot 08b/08d); ry -114+-11 + rx -34 tetap terbaca
        # melambai dan bebas bola/pipi
        g = math.sin(tg * 2 * math.pi * 2.2)
        d["lengan_kanan"].rotation_euler = (
            math.radians(-34 + 6 * g), math.radians(-114 + 11 * g), 0)
        return
    # --- jalan / mundur melangkah nyata ---
    if mode in ("jalan", "mundur") and kec > 0.06:
        arah = 1.0 if mode == "jalan" else -1.0
        G.gerak_jalan(r, arah * jarak / 0.55,
                      expr=EXPR_JALAN.get(jenis, "senyum"), condong=7)
        d["kepala"].rotation_euler.z += math.radians(
            5.0 * math.sin(jarak / 0.55 * math.pi - 0.7))
        if nama == MI and jenis in ("mira_jalan", "mira_setapak",
                                    "keranjang_cu"):
            # kanan bawa keranjang ikan, kiri menahan kayu di bahu
            bob = math.sin(jarak / 0.55 * math.pi)
            d["lengan_kanan"].rotation_euler = (
                math.radians(-34 - 6 * bob), math.radians(-26),
                math.radians(-14))
            # kayu dipegang tangan kiri depan-bawah keluar
            # di bawah hem hijab (pose bahu lama rx -96
            # menembus panel dada + tangan di mulut)
            d["lengan_kiri"].rotation_euler = (
                math.radians(-64 - 3 * bob), math.radians(30),
                math.radians(18))
        if jenis in ("warga_bahan_datang", "warga_masuk") \
                and nama in (SA, DA):
            bob = math.sin(jarak / 0.55 * math.pi
                           + OFFSET[nama])
            d["lengan_kanan"].rotation_euler = (
                math.radians(-42 - 8 * bob), math.radians(-24),
                math.radians(-12))  # bawa bahan masakan
        if mode == "mundur":  # tangan terangkat kaget saat mundur
            g = math.sin(tg * 2 * math.pi * 1.3 + OFFSET[nama])
            d["lengan_kiri"].rotation_euler = (
                math.radians(-52 + 10 * g), math.radians(58),
                math.radians(12))
            d["lengan_kanan"].rotation_euler = (
                math.radians(-52 - 10 * g), math.radians(-58),
                math.radians(-12))
            d["badan"].rotation_euler.x = math.radians(8)
        return
    seq = SEQ.get(jenis, {}).get(nama)
    if seq:
        G.gerak_pose_halus(r, t + OFFSET.get(nama, 0), seq)
        g = math.sin(tg * 2 * math.pi * 0.9 + OFFSET.get(nama, 0))
        d["kepala"].rotation_euler.z += math.radians(2.5 * g)
        d["lengan_kiri"].rotation_euler.x += math.radians(3.0 * g)
        d["lengan_kanan"].rotation_euler.x -= math.radians(3.0 * g)
        return
    G.gerak_diam_hidup(r, tg + OFFSET.get(nama, 0), "senyum")

# ---------- aset HE5 + hantu + elemen hidup ----------
def _obj(nama):
    return bpy.data.objects.get(nama)
ASAP_LUAR = ASET["asap_luar"]; ASAP_DALAM = ASET["asap_dalam"]
for _o in list(ASAP_LUAR.children_recursive) + list(ASAP_DALAM.children_recursive):
    _o.visible_shadow = False
JEJAK = ASET["jejak_basah"]; BELAJAR = ASET["belajar"]
LAMPU_FIX = ASET["lampu_dapur"]; KIPAS = ASET["kipas"]
CAPIT = ASET["capit"]; KERANJANG = ASET["keranjang"]
KAYU = ASET["kayu_bakar"]; PINTU = ASET["pintu_depan"]
RADIO = ASET["radio"]
POCONG = _obj("HANTU_pocong"); KUNTI = _obj("HANTU_kuntilanak")
API_KERUCUT = [(o, tuple(o.scale)) for o in bpy.data.objects
               if o.name.split('.')[0] == "HE5_api"]
BARA_BATU = [o for o in bpy.data.objects
             if o.name.split('.')[0] == "HE5_bara_batu"]
WAJAN_MINYAK = [(o, tuple(o.scale)) for o in bpy.data.objects
                if o.name.split('.')[0] == "HE5_wajan_minyak"]
# kolom asap: kepul diurutkan dari pangkal, dianimasikan naik
def _kepul(root):
    anak = [c for c in root.children
            if c.name.split('.')[0] == "HE5_asap_bola"]
    anak.sort(key=lambda c: c.location.z)
    return [(c, i / max(1, len(anak) - 1), tuple(c.scale))
            for i, c in enumerate(anak)]
KEPUL_LUAR = _kepul(ASAP_LUAR)
KEPUL_DALAM = _kepul(ASAP_DALAM)
# ikan: gantung (ayun di tali), para-para (diam di atas bara,
# satu dibalik capit), wajan (bergetar di minyak), keranjang
IKAN_GANTUNG, IKAN_PARA, IKAN_WAJAN = [], [], []
for o in bpy.data.objects:
    if o.name.split('.')[0] != "HE5_ikan":
        continue
    induk = o.parent.name.split('.')[0] if o.parent else ""
    if induk == "HE5_wajan":
        IKAN_WAJAN.append((o, tuple(o.location), tuple(o.rotation_euler)))
    elif induk == "HE5_parapara":
        IKAN_PARA.append((o, tuple(o.location), tuple(o.rotation_euler)))
    elif induk == "HE5_dapur":
        IKAN_GANTUNG.append((o, tuple(o.location),
                             tuple(o.rotation_euler)))
IKAN_DIBALIK = min(IKAN_PARA, key=lambda x: math.dist(
    x[1], (0.14, 0.0, 1.24)))[0] if IKAN_PARA else None
SEMAK = [(o, tuple(o.rotation_euler)) for o in bpy.data.objects
         if o.name.split('.')[0] in ("HE5_semak_halaman",
                                     "HE5_tanaman_pot")]
DAUN = []
for o in bpy.data.objects:
    if o.type == 'MESH' and ("pisang" in o.name.lower()
                             or "semak" in o.name.lower()
                             or "pohon" in o.name.lower()) \
            and not o.name.startswith(("DS_", "PJ_", "WL_", "RM_",
                                       "HE5_", "AM_")):
        q = o.matrix_world.translation
        if -20 <= q.x <= 8 and -46 <= q.y <= -20:
            DAUN.append((o, tuple(o.rotation_euler)))
DAUN = DAUN[:60]

LUAR_MALAM = {"atas_rumah", "asap_cerobong_cu", "jendela_cu",
              "wiryo_kaget", "anak_datang", "anak_mundur",
              "bima_dialog", "anak_mundur_lagi", "warga_datang",
              "warga_tunjuk", "pocong_sekilas", "lastri_kaget",
              "rumah_berasap_sepi", "rumah_gelap_sepi"}
INTERIOR = {"reveal_dapur", "asap_tudung_cu", "ikan_para_cu",
            "mira_kipas", "capit_ikan_cu", "mira_dialog",
            "ikan_balik_cu", "mira_tunjuk_jendela", "radio_cu",
            "mira_radio", "radio_skala_cu", "mira_angguk_radio",
            "anak_belajar", "mira_mengajari", "anak_tertawa",
            "semua_tertawa", "dapur_gelap", "jejak_basah_cu",
            "jejak_tungku", "kaget_jejak", "mira_warisan",
            "dapur_bersama"}
# rumah_gelap_sepi (01h bertahun gelap, 10a Mira tidak datang):
# TANPA asap/api/lampu jendela walau termasuk LUAR_MALAM
API_ON = (LUAR_MALAM - {"rumah_gelap_sepi"}) | \
    {"reveal_dapur", "asap_tudung_cu",
                       "ikan_para_cu", "mira_kipas", "capit_ikan_cu",
                       "mira_dialog", "ikan_balik_cu",
                       "mira_tunjuk_jendela", "radio_cu",
                       "mira_radio", "radio_skala_cu",
                       "mira_angguk_radio", "pintu_dibuka",
                       "mira_melambai", "warga_bahan_datang",
                       "warga_masuk", "rumah_berasap_sepi",
                       "asap_atap_sore", "mira_warisan",
                       "dapur_bersama", "anak_lewat"}
JEJAK_ON = {"dapur_gelap", "jejak_basah_cu", "jejak_tungku",
            "kaget_jejak"}
PINTU_BUKA = {"pintu_dibuka", "mira_melambai",
              "warga_bahan_datang", "warga_masuk",
              "dapur_bersama", "anak_lewat"}

def _anim_asap(kepul, tg, tinggi, miring, siklus):
    for i, (o, frac0, skala0) in enumerate(kepul):
        frac = (tg / siklus + frac0) % 1.0
        o.location = (
            miring * frac * frac
            + 0.13 * math.sin(i * 2.3 + tg * 0.7) * frac,
            0.13 * math.cos(i * 1.9 + tg * 0.6) * frac,
            tinggi * frac)
        tumbuh = (0.80 + 0.75 * frac) * \
            (0.30 + 0.70 * math.sin(math.pi * min(1.0, frac * 1.12)))
        o.scale = (skala0[0] * tumbuh * 1.25,
                   skala0[1] * tumbuh * 1.25,
                   skala0[2] * tumbuh * 1.90)

def _di_tangan(jenis, nama, u, sisi, jarak_sisi, depan_jarak, z):
    x, y, hadap, _z, kec, jarak, mode = posisi_aktor(jenis, nama, u)
    h = math.radians(hadap)
    depan = (math.sin(h), -math.cos(h))
    kanan = (math.cos(h), math.sin(h))
    bob = 0.035 * abs(math.sin(jarak / 0.55 * math.pi)) \
        if mode in ("jalan", "mundur") and kec > 0.06 else 0.0
    return (x + kanan[0] * jarak_sisi * sisi + depan[0] * depan_jarak,
            y + kanan[1] * jarak_sisi * sisi + depan[1] * depan_jarak,
            z + bob), hadap, jarak

def aset_update(jenis, t, tg, u):
    api_on = jenis in API_ON
    tampil_root(ASAP_LUAR, api_on)
    tampil_root(ASAP_DALAM, jenis in INTERIOR and api_on)
    tampil_root(JEJAK, jenis in JEJAK_ON)
    tampil_root(BELAJAR, jenis in DUDUK or jenis in PINTU_BUKA)
    tampil_root(LAMPU_FIX, api_on or jenis in DUDUK)
    for _mn, _al in (("HE5_Asap", 0.16), ("HE5_AsapTipis", 0.10)):
        _mm = bpy.data.materials.get(_mn)
        if _mm and _mm.use_nodes:
            _bs = [n for n in _mm.node_tree.nodes
                   if n.type == 'BSDF_PRINCIPLED']
            if _bs:
                _bs[0].inputs["Alpha"].default_value = \
                    _al if jenis == "asap_atap_sore" else \
                    (0.065 if _mn == "HE5_Asap" else 0.04)
    if api_on:
        _anim_asap(KEPUL_LUAR, tg, 2.4, 1.25, 3.4)
        _anim_asap(KEPUL_DALAM, tg, 0.85, 0.0, 1.7)
    # api bara berkedip, cahaya tungku ikut berkedip
    kedip = 0.82 + 0.28 * math.sin(tg * 11.0) \
        + 0.14 * math.sin(tg * 23.7 + 1.3)
    for i, (o, skala0) in enumerate(API_KERUCUT):
        _sembunyi(o, not api_on)
        if api_on:
            f = 0.80 + 0.34 * math.sin(tg * 13.0 + i * 2.1) \
                + 0.12 * math.sin(tg * 27.0 + i)
            o.scale = (skala0[0] * (1.0 + 0.16 * math.sin(
                           tg * 17.0 + i * 1.7)),
                       skala0[1], skala0[2] * max(0.45, f))
            o.rotation_euler = (0.10 * math.sin(tg * 9.0 + i * 2.4),
                                0.08 * math.cos(tg * 7.5 + i), 0)
    if EMIT_BARA:
        EMIT_BARA.default_value = 2.6 * kedip if api_on else 0.25
    if EMIT_API:
        EMIT_API.default_value = 3.2 * kedip if api_on else 0.0
    LAMPU_TUNGKU.data.energy = (9.0 * kedip if jenis in INTERIOR
                                else 4.5 * kedip) if api_on else 0.0
    LAMPU_DAPUR.data.energy = 26 if (jenis in INTERIOR and api_on) \
        else 14 if jenis in LUAR_MALAM \
        and jenis != "rumah_gelap_sepi" else \
        16 if jenis in DUDUK else 3.0 if jenis in JEJAK_ON else 0.0
    if EMIT_LAMPU:
        EMIT_LAMPU.default_value = 2.8 if (api_on or jenis in DUDUK) \
            else 0.05
    # jendela menyala bergetar (lampu + bayangan gerak di dalam);
    # pagi redup, malam jejak dapur gelap radio mati
    if EMIT_JENDELA:
        if jenis in JEJAK_ON or jenis == "rumah_gelap_sepi":
            EMIT_JENDELA.default_value = 0.0
        elif jenis in LUAR_MALAM or jenis in INTERIOR:
            EMIT_JENDELA.default_value = 1.35 * (
                0.88 + 0.12 * math.sin(tg * 7.3)
                + 0.06 * math.sin(tg * 19.1))
        else:
            EMIT_JENDELA.default_value = 0.35
    if EMIT_BASAH:
        EMIT_BASAH.default_value = 0.10 + 0.09 * (
            0.5 + 0.5 * math.sin(tg * 2.2)) \
            if jenis in JEJAK_ON else 0.10
    # pintu berengsel: dibuka di 08a, tetap terbuka 08b-d
    if jenis == "pintu_dibuka":
        PINTU.rotation_euler = (0, 0, math.radians(
            -108 * _smoother((u - 0.12) / 0.55)))
    elif jenis in PINTU_BUKA:
        PINTU.rotation_euler = (0, 0, math.radians(-108))
    else:
        PINTU.rotation_euler = (0, 0, 0)
    # keranjang + kayu: dibawa Mira 04, di teras 04d, dapur
    # 05-07/09/10, dibawa Sari 08c-d
    if jenis in ("mira_jalan", "mira_setapak", "keranjang_cu"):
        loc, hadap, jarak = _di_tangan(jenis, MI, u, 1, 0.52, 0.10, 0.30)
        KERANJANG.location = loc
        KERANJANG.rotation_euler = (0, 0, math.radians(hadap))
        KERANJANG.scale = (0.88, 0.88, 0.88)
        # kayu di tangan kiri depan-bawah di BAWAH hem hijab
        # (z 0,80 lama menembus panel dada di frame 726 final41)
        loc_k, _h, _j = _di_tangan(jenis, MI, u, -1, 0.30, 0.58, 0.58)
        KAYU.location = loc_k
        KAYU.rotation_euler = (math.radians(30), 0,
                               math.radians(hadap + 90))
        KAYU.scale = (0.55, 0.55, 0.55)
    elif jenis == "mira_teras":
        KERANJANG.location = (-2.15, -33.62, 0.18)
        KERANJANG.rotation_euler = (0, 0, 0)
        KERANJANG.scale = (1, 1, 1)
        KAYU.location = (-2.95, -34.15, 0.20)
        KAYU.rotation_euler = (0, 0, 0)
        KAYU.scale = (0.8, 0.8, 0.8)
    elif jenis in ("warga_bahan_datang", "warga_masuk"):
        loc, hadap, jarak = _di_tangan(jenis, SA, u, 1, 0.52, 0.10, 0.30)
        KERANJANG.location = loc
        KERANJANG.rotation_euler = (0, 0, math.radians(hadap))
        KERANJANG.scale = (0.88, 0.88, 0.88)
        KAYU.location = (-7.05, -35.28, 0.18)
        KAYU.rotation_euler = (0, 0, 0)
        KAYU.scale = (1, 1, 1)
    else:
        KERANJANG.location = (-5.95, -35.05, 0.18)
        KERANJANG.rotation_euler = (0, 0, 0)
        KERANJANG.scale = (1, 1, 1)
        KAYU.location = (-7.05, -35.28, 0.18)
        KAYU.rotation_euler = (0, 0, 0)
        KAYU.scale = (1, 1, 1)
    tampil_root(KERANJANG, True); tampil_root(KAYU, True)
    # kipas di tangan kanan Mira saat mengipas, selain itu di bangku
    if jenis in ("mira_kipas", "mira_radio", "radio_skala_cu",
                 "mira_angguk_radio"):
        ayun = math.sin(tg * 2 * math.pi * 1.55)
        loc, hadap, _j = _di_tangan(jenis, MI, u, 1, 0.20, 0.50,
                                    1.04 + 0.10 * ayun)
        KIPAS.location = loc
        KIPAS.rotation_euler = (math.radians(-24 + 30 * ayun), 0,
                                math.radians(hadap - 180))
        tampil_root(KIPAS, True)
    else:
        KIPAS.location = (-6.15, -31.05, 0.68)
        KIPAS.rotation_euler = (math.radians(-70), 0, 0)
        tampil_root(KIPAS, jenis in INTERIOR)
    # capit membalik ikan 06, selain itu bersandar di para-para
    if jenis in ("capit_ikan_cu", "ikan_balik_cu", "mira_dialog",
                 "mira_tunjuk_jendela", "dapur_bersama"):
        siklus = (t / 1.25) % 1.0
        angkat = math.sin(siklus * math.pi) \
            if jenis in ("capit_ikan_cu", "ikan_balik_cu") else \
            0.35 + 0.2 * math.sin(tg * 2 * math.pi * 1.7)
        CAPIT.location = (-6.42, -34.42, 1.50 + 0.17 * angkat)
        CAPIT.rotation_euler = (math.radians(-18 * angkat), 0,
                                math.radians(35 + 42 * angkat))
        tampil_root(CAPIT, True)
        if IKAN_DIBALIK:
            loc0 = [x[1] for x in IKAN_PARA
                    if x[0] is IKAN_DIBALIK][0]
            rot0 = [x[2] for x in IKAN_PARA
                    if x[0] is IKAN_DIBALIK][0]
            IKAN_DIBALIK.location = (loc0[0], loc0[1],
                                     loc0[2] + 0.15 * angkat)
            IKAN_DIBALIK.rotation_euler = (
                rot0[0] + math.pi * angkat, rot0[1],
                rot0[2] + 0.3 * angkat)
    else:
        CAPIT.location = (-6.25, -34.05, 1.42)
        CAPIT.rotation_euler = (0, 0, math.radians(35))
        tampil_root(CAPIT, jenis in INTERIOR)
        if IKAN_DIBALIK:
            loc0 = [x[1] for x in IKAN_PARA
                    if x[0] is IKAN_DIBALIK][0]
            rot0 = [x[2] for x in IKAN_PARA
                    if x[0] is IKAN_DIBALIK][0]
            IKAN_DIBALIK.location = loc0
            IKAN_DIBALIK.rotation_euler = rot0
    # ikan gantung berayun di tali, para-para bergetar halus,
    # ikan wajan bergetar di minyak panas
    for i, (o, loc0, rot0) in enumerate(IKAN_GANTUNG):
        o.rotation_euler = (rot0[0] + 0.07 * math.sin(tg * 1.35 + i * 1.4),
                            rot0[1],
                            rot0[2] + 0.06 * math.cos(tg * 1.1 + i))
    for i, (o, loc0, rot0) in enumerate(IKAN_PARA):
        if o is IKAN_DIBALIK and jenis in ("capit_ikan_cu",
                                           "ikan_balik_cu",
                                           "mira_dialog",
                                           "mira_tunjuk_jendela",
                                           "dapur_bersama"):
            continue
        o.rotation_euler = (rot0[0], rot0[1],
                            rot0[2] + 0.018 * math.sin(tg * 2.4 + i))
    for i, (o, loc0, rot0) in enumerate(IKAN_WAJAN):
        o.location = (loc0[0], loc0[1],
                      loc0[2] + (0.008 * abs(math.sin(tg * 9.0 + i * 2.0))
                                 if api_on else 0.0))
    for o, skala0 in WAJAN_MINYAK:
        s = 1.0 + (0.03 * math.sin(tg * 8.0) if api_on else 0.0)
        o.scale = (skala0[0] * s, skala0[1] * s, skala0[2])
    # radio bergetar halus saat menyala, mati di dapur gelap
    radio_on = jenis not in JEJAK_ON and jenis not in (
        "mira_jalan", "mira_setapak", "keranjang_cu", "mira_teras")
    RADIO.rotation_euler = (0, 0, math.radians(18) + (
        0.006 * math.sin(tg * 22.0) if radio_on else 0.0))
    # pocong sekilas melompat di halaman selatan, tidak menutupi warga
    if POCONG:
        if jenis == "pocong_sekilas":
            tampil_root(POCONG, True)
            POCONG.location = (-2.75 + 0.55 * u, -36.55 + 0.20 * u, 0.02)
            POCONG.scale = (1.15, 1.15, 1.15)
            POCONG.rotation_euler = (0, 0, math.radians(122))
            G.gerak_pocong(POCONG, tg)
            POCONG.location.z = 0.02 + POCONG.location.z
            LAMPU_BELAKANG.location = (-2.4, -37.6, 2.2)
            LAMPU_BELAKANG.data.energy = 55
        else:
            tampil_root(POCONG, False)
            LAMPU_BELAKANG.data.energy = 0
    tampil_root(KUNTI, False)
    # semak halaman + daun pohon bergoyang angin (batang tetap)
    angin = 1.4 if jenis in LUAR_MALAM else 1.0
    for i, (o, rot0) in enumerate(SEMAK):
        g = 0.012 * angin * math.sin(tg * 1.6 + i * 0.91)
        o.rotation_euler = (rot0[0] + g, rot0[1] + g * 0.6, rot0[2])
    for i, (o, rot0) in enumerate(DAUN):
        g = 0.014 * angin * math.sin(tg * 1.55 + i * 0.83)
        o.rotation_euler = (rot0[0] + g, rot0[1] + g * 0.6, rot0[2])
    for o in GIGI_BLUSH:
        _sembunyi(o, True)

# ---------- kamera: gerak terbatas lalu berhenti, hard cut ----------
def kamera_anim(gc, u, loc, target, lens, jenis, tg, dur):
    loc, target = Vector(loc), Vector(target)
    e = _ss(u / 0.75)  # berhenti di 25% terakhir shot
    pos, tgt, ln = loc.copy(), target.copy(), lens
    if gc == "turun":  # atas ujung desa turun ke rumah berasap
        pos = Vector((5.2, -22.5, 8.6)).lerp(loc, e)
        tgt = Vector((-3.2, -32.5, 1.2)).lerp(target, e)
        ln = 27 + 2 * e
    elif gc == "mundur":
        arah = loc - target; arah.z = 0; arah.normalize()
        pos = loc + arah * (0.55 * _ss(u)) + Vector((0, 0, 0.18 * _ss(u)))
    elif gc == "orbit":
        ang = (e - 0.5) * math.radians(14)
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca,
                               rel.z + 0.06 * e))
    elif gc == "pan":
        pos = loc + Vector((0.42 * e, -0.30 * e, 0.06 * e))
        tgt = target + Vector((0.24 * e, -0.18 * e, 0))
    else:  # dolly pelan lalu berhenti
        arah = target - loc; arah.normalize()
        sisi = Vector((-arah.y, arah.x, 0))
        pos = (loc - arah * (0.45 * (1 - e)) + sisi * (0.18 * (1 - e))
               + Vector((0, 0, 0.08 * (1 - e))))
    getar = 0.0
    if jenis in ("anak_mundur", "lastri_kaget") and u * dur < 0.30:
        getar = 1 - (u * dur) / 0.30
    if getar > 0:
        pos = pos + Vector((math.sin(tg * 95) * 0.016 * getar, 0,
                            math.cos(tg * 83) * 0.010 * getar))
    pos = pos + Vector((0.006 * math.sin(tg * 0.9),
                        0.004 * math.cos(tg * 0.7),
                        0.003 * math.sin(tg * 1.1)))
    cam.location = pos; cam.data.lens = ln
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    LAMPU_ADEGAN.location = (pos.x * 0.55 + tgt.x * 0.45,
                             pos.y * 0.55 + tgt.y * 0.45,
                             max(pos.z, tgt.z) + 1.5)
    energi = 26 if jenis == "rumah_gelap_sepi" else \
        62 if jenis in JEJAK_ON else \
        54 if jenis in INTERIOR else \
        38 if jenis in ("pintu_dibuka", "mira_melambai",
                        "warga_bahan_datang", "warga_masuk") else 45
    LAMPU_ADEGAN.data.energy = energi
    return pos

_KHUSUS = ("AM_", "HE5_", "HANTU_", "Kamera", "tanah", "jalan",
           "aspal", "marka", "garis")
_SELALU_SEMBUNYI = ("HE_", "HE2_", "HE3_", "HE4_", "RM_", "bebek_",
                    "DS_", "WL_", "BL_", "BL2_", "SL_", "PJ_", "pj_")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    if _o.name.startswith(_SELALU_SEMBUNYI) and \
            not _o.name.startswith("HE5_"):
        _CULL.append((_o, None, True, True))
    elif not _khusus and _o.type == 'MESH':
        _tetap = ('gunung' in _o.name.lower()
                  or 'tanah' in _o.name.lower())
        _CULL.append((_o, _o.matrix_world.translation.copy(),
                      _o.hide_render, _tetap))
def culling(target):
    tgt = Vector(target)
    for o, pos, hide_awal, tetap in _CULL:
        if pos is None:
            _sembunyi(o, True)
        elif tetap:
            _sembunyi(o, hide_awal)
        else:
            _sembunyi(o, hide_awal or (pos - tgt).length > 42)

BROW_JENIS = {
    "atas_rumah": "kaget", "wiryo_kaget": "kaget",
    "anak_datang": "biasa", "anak_mundur": "kaget",
    "bima_dialog": "heran", "anak_mundur_lagi": "kaget",
    "warga_datang": "curiga", "warga_tunjuk": "curiga",
    "pocong_sekilas": "kaget", "lastri_kaget": "kaget",
    "mira_jalan": "biasa", "mira_setapak": "biasa",
    "keranjang_cu": "biasa", "mira_teras": "haru",
    "reveal_dapur": "biasa", "asap_tudung_cu": "heran",
    "mira_kipas": "biasa", "capit_ikan_cu": "biasa",
    "mira_dialog": "haru", "ikan_balik_cu": "biasa",
    "mira_tunjuk_jendela": "tegas", "mira_radio": "haru",
    "radio_skala_cu": "biasa", "mira_angguk_radio": "tertawa",
    "pintu_dibuka": "haru", "mira_melambai": "haru",
    "warga_bahan_datang": "biasa", "warga_masuk": "biasa",
    "anak_belajar": "biasa", "mira_mengajari": "biasa",
    "anak_tertawa": "tertawa", "semua_tertawa": "tertawa",
    "dapur_gelap": "curiga", "jejak_tungku": "curiga",
    "kaget_jejak": "kaget", "mira_warisan": "haru",
    "dapur_bersama": "biasa", "anak_lewat": "tertawa",
    "rumah_berasap_sepi": "curiga", "rumah_gelap_sepi": "curiga",
    "asap_atap_sore": "biasa",
}

def batas_lengan_hijab(nama):
    """Lengan pemakai hijab diarahkan keluar di BAWAH hem
    panel dada tanpa memotong kain (perbaikan tembus Ep5
    23 Des, pola Ep4 tertawa atas-depan): lengan maju
    dibatasi rx >= -70 derajat dan ry keluar <= 32 derajat
    saat maju; lengan samping-atas (tertawa/melambai,
    ry keluar > 80) bebas lewat celah sisi. Gestur spesifik
    Mira sudah diremap ke rentang ini di pose_aktor supaya
    ayunannya tidak mentok batas; batas ini menjaga pose
    SEQ/kaget/jalan semua pemakai hijab di cast."""
    if nama not in HIJAB:
        return
    d = G._parts(AM[nama])
    for side, tanda in (("kiri", 1), ("kanan", -1)):
        arm = d.get("lengan_" + side)
        if arm is None:
            continue
        rx, ry, rz = arm.rotation_euler
        ry_keluar = tanda * math.degrees(ry)
        if ry_keluar > 80:
            continue
        rx = max(rx, math.radians(-70))
        if math.degrees(rx) < -35 and ry_keluar > 32:
            ry = tanda * math.radians(32)
        arm.rotation_euler = (rx, ry, rz)

def siapkan(f, tl, aktif=[None]):
    nama, jenis, cast, loc, target, lens, gc, cah, s0, s1 = next(
        x for x in tl if x[8] <= f <= x[9])
    if nama != aktif[0]:
        aktif[0] = nama; culling(target)
        print("SHOT", nama, s0, s1, flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS; tg = f / FPS
    gelap = _ss((u - 0.55) / 0.45) if jenis == "kaget_jejak" else 0.0
    set_cahaya(cah, gelap)
    hanya(cast)
    for nama_a in cast:
        if nama_a not in AM:
            continue
        x, y, hadap, z, kec, jarak, mode = posisi_aktor(jenis, nama_a, u)
        r = AM[nama_a]
        r.location = (x, y, z)
        r.rotation_euler = (0, 0, math.radians(hadap))
        pose_aktor(jenis, nama_a, t, tg, u, kec, jarak, mode)
        batas_lengan_hijab(nama_a)
    hanya(cast)
    _map_awan.inputs['Location'].default_value = (tg * 0.012, 0, 0)
    for nama_a in cast:
        if nama_a in AM:
            d_ = G._parts(AM[nama_a])
            for k_ in ("siku_kiri", "siku_kanan"):
                if k_ in d_:
                    x_ = math.degrees(d_[k_].rotation_euler.x)
                    d_[k_].rotation_euler = (
                        math.radians(max(-20.0, min(0.0, x_))), 0, 0)
            terapkan_alis(AM[nama_a],
                          BROW_JENIS.get(jenis, "biasa"), tg)
    for nama_a in cast:  # lip-sync dialog saja; narasi amp 0
        if nama_a in AM:
            G.set_lipsync(AM[nama_a],
                          amp_lipsync(nama_a, tg, jenis, u))
    aset_update(jenis, t, tg, u)
    if gelap > 0:
        LAMPU_ADEGAN.data.energy *= (1 - 0.55 * gelap)
    pos = kamera_anim(gc, u, loc, target, lens, jenis, tg,
                      (s1 - s0 + 1) / FPS)
    if gelap > 0:
        LAMPU_ADEGAN.data.energy *= (1 - 0.55 * gelap)
    return nama, jenis, cast, pos

def render(f0, f1, outdir, samples=16, lebar=720):
    if os.environ.get("QA_CEPAT"):
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 1
        scene.cycles.transparent_max_bounces = 1
        scene.cycles.adaptive_threshold = 0.2
        scene.cycles.use_light_tree = False
    if not os.environ.get("QA_CEPAT"):
        scene.cycles.transparent_max_bounces = 32
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][9]
    print("TOTAL_FRAME", total, "TIMELINE", SUMBER_TIMELINE,
          "LIPSYNC", SUMBER_LIPSYNC, flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        nama = siapkan(f, tl, aktif)[0]
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

def audit():
    tl = timeline(); aktif = [None]
    print(f"AUDIT_AWAL shot={len(tl)} total_frame={tl[-1][9]} "
          f"detik={tl[-1][9]/FPS:.2f} timeline={SUMBER_TIMELINE} "
          f"lipsync={SUMBER_LIPSYNC} hook_tersisa={HOOK_TERSISA} "
          f"hijab_cast={sorted(HIJAB & {n for x in tl for n in x[2]})}",
          flush=True)
    for x in tl:
        nama, jenis, cast = x[0], x[1], x[2]
        fmid = (x[8] + x[9]) // 2
        pos = siapkan(fmid, tl, aktif)[3]
        pos2 = siapkan(min(fmid + 12, x[9]), tl, aktif)[3]
        siapkan(fmid, tl, aktif)
        titik = [(n, AM[n].location.xy) for n in cast if n in AM]
        if POCONG and not POCONG.hide_render:
            titik.append(("pocong", POCONG.location.xy))
        dmin, pasangan = 99.0, ""
        for i in range(len(titik)):
            for j in range(i + 1, len(titik)):
                d = (Vector(titik[i][1]) - Vector(titik[j][1])).length
                if d < dmin:
                    dmin, pasangan = d, f"{titik[i][0]}~{titik[j][0]}"
        gigi = sum(1 for o in GIGI_BLUSH if not o.hide_render)
        def sidik():
            vals = []
            for n in cast:
                if n in AM:
                    d = G._parts(AM[n])
                    vals += [round(math.degrees(
                        d[k].rotation_euler.x), 1) for k in
                        ("lengan_kiri", "lengan_kanan", "kepala",
                         "kaki_kiri", "kaki_kanan")]
                    vals.append(round(AM[n].location.x, 3))
                    vals.append(round(AM[n].location.y, 3))
            if KEPUL_LUAR and not ASAP_LUAR.hide_render:
                vals.append(round(KEPUL_LUAR[3][0].location.z, 3))
            if API_KERUCUT and not API_KERUCUT[0][0].hide_render:
                vals.append(round(API_KERUCUT[0][0].scale.z, 3))
            vals.append(round(math.degrees(PINTU.rotation_euler.z), 1))
            vals.append(round(CAPIT.location.z, 3))
            vals.append(round(KIPAS.location.z, 3))
            if POCONG and not POCONG.hide_render:
                vals.append(round(POCONG.location.x, 3))
                vals.append(round(POCONG.location.z, 3))
            return vals
        s1v = sidik()
        siapkan(min(fmid + 13, x[9]), tl, aktif)
        s2v = sidik()
        siapkan(fmid, tl, aktif)
        berubah = sum(1 for a, b in zip(s1v, s2v) if abs(a - b) > 0.02)
        print(f"AUDIT {nama} jarak_min={dmin:.2f} {pasangan} "
              f"cam_gerak={(pos2 - pos).length:.3f} gigi_blush={gigi} "
              f"pose_berubah={berubah}/{len(s1v)} "
              f"asap_luar={not ASAP_LUAR.hide_render} "
              f"asap_dalam={not ASAP_DALAM.hide_render} "
              f"jejak={not JEJAK.hide_render} "
              f"pintu_deg={math.degrees(PINTU.rotation_euler.z):.0f}",
              flush=True)
    # jalan melangkah: cadence/stride/kecepatan terukur
    for nama, aktor in (("02a_anak_pulang_mengaji_jalan", BI),
                        ("02b_anak_mundur_kaget_rumah_berasap", BI),
                        ("03d_warga_dengar_bisikan_mundur", WI),
                        ("04b_mira_jalan_bawa_ikan_kayu_sore", MI),
                        ("04c_keranjang_ikan_kayu_bakar_cu", MI),
                        ("04d_mira_sampai_rumah_kosong_sore", MI),
                        ("08a_mira_buka_pintu_lebar_pagi", MI),
                        ("08b_warga_datang_bahan_masakan", SA),
                        ("08d_rumah_paling_ramai_ujung_desa", DA),
                        ("09c_anak_lewat_berani_tidak_takut", BI)):
        x = next(s for s in tl if s[0] == nama)
        dur = (x[9] - x[8] + 1) / FPS
        p0 = posisi_aktor(x[1], aktor, 0.0)
        p1 = posisi_aktor(x[1], aktor, 1.0)
        jarak = abs(p1[5] - p0[5])
        kec = jarak / dur
        print(f"JALAN {nama} {aktor} jarak={jarak:.2f}m dur={dur:.2f}dtk "
              f"kecepatan={kec:.3f}m/dtk stride=0.55m "
              f"cadence={kec / 0.55:.3f}langkah/dtk "
              f"pos_awal=({p0[0]:.2f},{p0[1]:.2f}) "
              f"pos_akhir=({p1[0]:.2f},{p1[1]:.2f})", flush=True)
        for frac in (0.30, 0.42, 0.55, 0.67):
            f = int(x[8] + frac * (x[9] - x[8]))
            siapkan(f, tl, aktif)
            d = G._parts(AM[aktor])
            print(f"LANGKAH {nama} {aktor} f{f} "
                  f"kaki_kiri={math.degrees(d['kaki_kiri'].rotation_euler.x):.0f} "
                  f"kaki_kanan={math.degrees(d['kaki_kanan'].rotation_euler.x):.0f} "
                  f"lutut_kiri={math.degrees(d['lutut_kiri'].rotation_euler.x):.0f} "
                  f"lutut_kanan={math.degrees(d['lutut_kanan'].rotation_euler.x):.0f} "
                  f"x={AM[aktor].location.x:.2f} "
                  f"y={AM[aktor].location.y:.2f}", flush=True)
    for a, b, aktor in (("02a_anak_pulang_mengaji_jalan",
                         "02b_anak_mundur_kaget_rumah_berasap", BI),
                        ("02b_anak_mundur_kaget_rumah_berasap",
                         "02c_bima_dialog_ada_yang_masak_cu", BI),
                        ("03a_warga_tunjuk_rumah_berasap_takut",
                         "03b_pocong_sekilas_sumur_pohon", WI),
                        ("04b_mira_jalan_bawa_ikan_kayu_sore",
                         "04c_keranjang_ikan_kayu_bakar_cu", MI),
                        ("04c_keranjang_ikan_kayu_bakar_cu",
                         "04d_mira_sampai_rumah_kosong_sore", MI),
                        ("08b_warga_datang_bahan_masakan",
                         "08d_rumah_paling_ramai_ujung_desa", SA),
                        ("08b_warga_datang_bahan_masakan",
                         "08d_rumah_paling_ramai_ujung_desa", DA)):
        xa = next(s for s in tl if s[0] == a)
        xb = next(s for s in tl if s[0] == b)
        pa = posisi_aktor(xa[1], aktor, 1.0)
        pb = posisi_aktor(xb[1], aktor, 0.0)
        print(f"KONTINU {a}->{b} {aktor} "
              f"akhir=({pa[0]:.2f},{pa[1]:.2f}) "
              f"awal_berikut=({pb[0]:.2f},{pb[1]:.2f}) "
              f"selisih={math.dist(pa[:2], pb[:2]):.2f}m", flush=True)
    # dialog: amp aktif hanya di shot dialog, narasi tertutup
    for nama in ("02c_bima_dialog_ada_yang_masak_cu",
                 "06a_ikan_asap_capit_dialog_mira_cu",
                 "06b_wajah_mira_dialog_rumah_sempit_cu",
                 "05a_reveal_mira_tungku_dapur",
                 "09b_anak_belajar_tertawa_ruang_depan"):
        x = next(s for s in tl if s[0] == nama)
        amps = []
        for f in range(x[8], x[9] + 1):
            u = (f - x[8]) / max(1, x[9] - x[8])
            aktor = DIALOG.get(x[1], (MI,))[0]
            amps.append(amp_lipsync(aktor, f / FPS, x[1], u))
        aktif_n = sum(1 for a in amps if a > 0.07)
        transisi = sum(1 for a, b in zip(amps, amps[1:])
                       if (a > 0.07) != (b > 0.07))
        print(f"LIPSYNC {nama} sumber={SUMBER_LIPSYNC} "
              f"frame_aktif={aktif_n}/{len(amps)} "
              f"transisi={transisi} amp_maks={max(amps):.2f}",
              flush=True)
    durasi_shot = [(x[9] - x[8] + 1) / FPS for x in tl]
    print(f"RITME shot min={min(durasi_shot):.2f}dtk "
          f"maks={max(durasi_shot):.2f}dtk "
          f"median={sorted(durasi_shot)[len(durasi_shot)//2]:.2f}dtk "
          f"reaksi_cepat<1.6dtk={sum(1 for d in durasi_shot if d < 1.6)} "
          f"penjelasan>3.5dtk={sum(1 for d in durasi_shot if d > 3.5)}",
          flush=True)
    # semua frame: siku, frame diam, jarak cast anti-tembus
    siku_maks, siku_samping, siku_n, siku_buruk = 0.0, 0, 0, None
    hashes = []
    jarak_global = (99.0, None)
    for f in range(1, TOTAL_FRAME + 1):
        nama_f, jenis_f, cast_f, pos_f = siapkan(f, tl, aktif)
        bagian = [tuple(round(v, 4) for v in cam.location),
                  tuple(round(v, 4) for v in cam.rotation_euler),
                  round(cam.data.lens, 3),
                  round(CAPIT.location.z, 4),
                  round(KIPAS.location.z, 4)]
        titik = []
        for n in sorted(cast_f):
            if n not in AM:
                continue
            r = AM[n]; d = G._parts(r)
            titik.append((n, r.location.xy))
            bagian.append(tuple(round(v, 4) for v in r.location))
            for k in ("badan", "kepala", "lengan_kiri", "lengan_kanan",
                      "kaki_kiri", "kaki_kanan"):
                if k in d:
                    bagian.append(tuple(round(v, 4)
                                        for v in d[k].rotation_euler))
            for side in ("kiri", "kanan"):
                k = "siku_" + side
                if k not in d:
                    continue
                rx, ry, rz = (math.degrees(v)
                              for v in d[k].rotation_euler)
                siku_n += 1
                if abs(ry) > 0.5 or abs(rz) > 0.5:
                    siku_samping += 1
                if abs(rx) > siku_maks:
                    siku_maks = abs(rx)
                    siku_buruk = (f, nama_f, n, side, round(rx, 1))
        for i in range(len(titik)):
            for j in range(i + 1, len(titik)):
                dd = (Vector(titik[i][1])
                      - Vector(titik[j][1])).length
                if dd < jarak_global[0]:
                    jarak_global = (dd, (f, nama_f, titik[i][0],
                                         titik[j][0]))
        hashes.append(hash(tuple(bagian)))
    diam = sum(1 for x_, y_ in zip(hashes, hashes[1:]) if x_ == y_)
    print(f"AUDIT_SIKU_SEMUA_FRAME n={siku_n} "
          f"tekuk_maks_deg={siku_maks:.1f} menyamping={siku_samping} "
          f"terburuk={siku_buruk}", flush=True)
    print(f"FRAME_DIAM {diam}/{len(hashes)-1} = "
          f"{diam/max(1,len(hashes)-1)*100:.2f}% (referensi 1.79%)",
          flush=True)
    print(f"JARAK_CAST_MIN_SEMUA_FRAME {jarak_global[0]:.2f}m "
          f"{jarak_global[1]}", flush=True)
    print(f"ALIS_VARIASI {len(ALIS_DIPAKAI)} {sorted(ALIS_DIPAKAI)}",
          flush=True)
    # BVH jilbab semua pose pemakai hijab di cast (dedup transform)
    from mathutils.bvhtree import BVHTree
    def pohon(obj, dg_):
        ev = obj.evaluated_get(dg_)
        me = ev.to_mesh(); mw = ev.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        return BVHTree.FromPolygons(verts, polys)
    LAWAN = ("torso", "torso_garis", "kancing", "bahu",
             "lengan_atas_stick", "lengan_bawah_stick", "tangan",
             "lengan_stick_atas", "lengan_stick_bawah", "siku_bola",
             "rok", "rok_pinggang", "rok_lis_bawah")
    tembus, diperiksa = [], 0
    _sig = {}
    for x in tl:
        for fmid in range(x[8], x[9] + 1):
            siapkan(fmid, tl, aktif)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            for n in x[2]:
                if n not in AM or n not in HIJAB:
                    continue
                root = AM[n]
                jilbab = [c for c in root.children_recursive
                          if c.name.split('.')[0].startswith("jilbab")
                          and c.type == 'MESH' and not c.hide_render]
                if not jilbab:
                    continue
                d_ = G._parts(root)
                # sidik PENUH (perbaikan hijab Ep5 23 Des): rotasi
                # 3 sumbu + lokasi/skala badan/kepala/lengan/siku;
                # sidik lama hanya rx sehingga pose yang hanya
                # berubah ry/rz (melambai/tertawa) bisa terlewat
                sig = (tuple(round(v, 3) for v in root.location),
                       tuple(round(v, 3) for v in root.rotation_euler),
                       tuple((tuple(round(math.degrees(v), 1)
                                    for v in d_[k].rotation_euler),
                              tuple(round(v, 3)
                                    for v in d_[k].location),
                              tuple(round(v, 3) for v in d_[k].scale))
                             for k in ("badan", "kepala", "lengan_kiri",
                                       "lengan_kanan", "siku_kiri",
                                       "siku_kanan") if k in d_))
                if _sig.get(n) == sig:
                    continue
                _sig[n] = sig
                diperiksa += 1
                lawan = [c for c in root.children_recursive
                         if c.name.split('.')[0] in LAWAN
                         and c.type == 'MESH' and not c.hide_render]
                pj = {o.name: pohon(o, dg) for o in jilbab}
                for o in lawan:
                    if all((o.matrix_world.translation
                            - j.matrix_world.translation).length > 1.1
                           for j in jilbab):
                        continue
                    t_ = pohon(o, dg)
                    for j in jilbab:
                        cnt = len(pj[j.name].overlap(t_))
                        if cnt:
                            tembus.append((x[0], fmid, n, j.name,
                                           o.name, cnt))
    print("AUDIT_JILBAB_SEMUA_FRAME DIPERIKSA", diperiksa,
          "TEMBUS", len(tembus), tembus[:20], flush=True)
    if tembus:
        from collections import Counter
        print("AUDIT_JILBAB_RINCIAN per_shot",
              dict(Counter(t[0] for t in tembus)), flush=True)
        print("AUDIT_JILBAB_RINCIAN per_aktor_pasangan",
              dict(Counter((t[2], t[3].split('.')[0],
                            t[4].split('.')[0]) for t in tembus)),
              flush=True)
        print("AUDIT_JILBAB_TERBURUK", max(tembus, key=lambda t: t[5]),
              flush=True)
    print("AUDIT_TOTAL_FRAME", tl[-1][9], "SHOT", len(tl),
          "DETIK", round(TOTAL_DETIK, 2), flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "render":
    render(int(args[1]), int(args[2]), args[3],
           int(args[4]) if len(args) > 4 else 16,
           int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "qa":
    for fr in [int(x) for x in args[4:]]:
        render(fr, fr, args[1], int(args[2]), int(args[3]))
elif args and args[0] == "audit":
    audit()
elif args and args[0] in ("total", "retime"):
    tl, sumber = retime()
    print("TOTAL_FRAME", tl[-1][9], "SHOT", len(tl),
          "DETIK", round(tl[-1][9] / FPS, 2),
          "TIMELINE", sumber, "LIPSYNC", SUMBER_LIPSYNC)
    for x in tl:
        print("SHOTRANGE", x[0], x[8], x[9],
              round((x[9] - x[8] + 1) / FPS, 2))
print("ANIMASI_SELESAI")
