#!/usr/bin/env python3
"""Kenapa Bu Wati Selalu Menabur Kulit Telur Remuk di Sekeliling
Tanaman Sawinya? Animasi Desa Sei Rotan bedeng sawi halaman
timur (6,3;25,9), slot @qennanmusic 29 Des 11:30: 18 chunk VO /
54 shot vertikal 9:16 @24fps, staging persis 10 still v3 yang
disetujui (~/workspace/desa-tetap/stills-bu-wati-kulit-telur,
builder still_bu_wati_kulit_telur_v2.py; aktor yang di still
berdiri di dalam bedeng digeser ke barat bedeng supaya tidak
menembus bedeng), cast AM_wati/AM_darto/AM_anak_ngaji1 cucu/
AM_bu_mira, aset permanen Aset_Wati_KulitTelur (KTClaudeSiput_/
KTClaudeTelur_/KTClaudeSawi_ + KT_).
Standar wajib:
- konon editing kecuali karakter: hook detik pertama close-up
  ember + lingkaran remuk TANPA papan, hard cut median +-2 dtk,
  reaksi 1,3-1,6 dtk, objek pelaku besar jelas 70-100% close-up
  tidak terpotong (audit NDC + hadap semua shot), kamera kata
  pemicu (ember/lingkaran/siput/daun/keranjang/payung);
- gerak cekatan paten 25 Des: pose-to-pose smootherstep 0,45 dtk,
  siku menyatu di pivot tekuk -20..-4 derajat tanpa spike/celah
  (diaudit semua frame), lead-follow kepala-bahu, antisipasi+
  overshoot, jalan +-2 langkah/dtk posisi kontinu antar-shot;
- dialog mulut envelope lipsync.json (Pak Darto baris 3, cucu
  4+13, Bu Wati 9+16), narasi Bodi mulut tertutup; tertawa mulut
  berlubang lidah tanpa gigi/blush kedua tangan ke atas;
- logika fisik: ember tergenggam gagang (IK tangan kiri, jarak
  diaudit; jalan bawa ember mengikuti tangan), taburan remuk
  jatuh hanya dari tangan menabur Bu Wati/Bu Mira, NOL telur
  melayang (audit z-min semua mesh kulit telur terlihat),
  cangkang siput duduk di punggung menyatu mantel (audit tumpang
  z), siput merayap nyata (badan peristaltik, tentakel mata
  bergerak, jejak lendir) lalu perut menyentuh remukan tajam ->
  berbalik kabur, slug ikut berbalik, daun payung + keranjang
  panen penutup, senter tergenggam + kunang-kunang + lampu teras
  malam shot chunk 6-7;
- hijab Claude v2 Bu Mira tanpa celah lengan anti-tembus BVH
  semua frame, 10 hukum dunia, karakter tidak menembus pohon/
  bedeng (audit BVH pohon + kotak bedeng), elemen hidup bergerak
  hanya bangunan diam, tidak ada frame diam/adegan kosong.
Mode:
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu
~/workspace/desa-tetap. timeline.json (mulai_beat/durasi_beat/
total_frame 18 chunk, bobot_detik bila terisi) + lipsync.json
dibaca dari folder script ini; tanpa timeline final bobot
placeholder naskah diskala total 105 dtk. Contoh gerak 10 dtk
HANYA InstaBox. Render penuh GitHub / upload / jadwal BUKAN di
script ini.
"""
import glob, json, math, os, random, sys
import bpy
from mathutils import Euler, Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.expanduser("~/workspace/desa-tetap"))
import gaya_asalmula as G

FPS = 24
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.cycles.transparent_max_bounces = 4
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _halus5(x):
    x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def _lerp(a, b, k): return a + (b - a) * k
def _lerp3(a, b, k): return tuple(_lerp(a[i], b[i], k) for i in range(3))
def _fase(nama):
    return (sum(ord(c) * (i + 3) for i, c in enumerate(nama)) % 97) / 97.0

# ---------- langit pagi bergradasi berawan (still Mahmud) ----------
w = scene.world or bpy.data.worlds.new("World")
scene.world = w
try:
    w.use_nodes = True
except Exception:
    pass
nt = w.node_tree
nt.nodes.clear()
_geo = nt.nodes.new('ShaderNodeNewGeometry')
_sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(_geo.outputs['Incoming'], _sep.inputs[0])
_ramp = nt.nodes.new('ShaderNodeValToRGB')
_ramp.color_ramp.elements[0].position = 0.44
_ramp.color_ramp.elements[0].color = (0.99, 0.80, 0.55, 1)
_ramp.color_ramp.elements[1].position = 0.74
_ramp.color_ramp.elements[1].color = (0.20, 0.47, 0.96, 1)
_mid = _ramp.color_ramp.elements.new(0.57)
_mid.color = (0.55, 0.75, 1.0, 1)
_mz = nt.nodes.new('ShaderNodeMath'); _mz.operation = 'MULTIPLY_ADD'
_mz.inputs[1].default_value = -0.5; _mz.inputs[2].default_value = 0.5
nt.links.new(_sep.outputs['Z'], _mz.inputs[0])
nt.links.new(_mz.outputs[0], _ramp.inputs[0])
_bg = nt.nodes.new('ShaderNodeBackground'); _bg.inputs[1].default_value = 1.10
nt.links.new(_ramp.outputs[0], _bg.inputs[0])
_out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(_bg.outputs[0], _out.inputs[0])

SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
        o.data.angle = math.radians(4.0)
    if o.name.startswith(("DS_", "WL_", "PJ_", "HANTU_", "BL_",
                          "SL_", "BR_")) \
            or o.name.split('.')[0] == "gigi" \
            or ("kunang" in o.name.lower()
                and not o.name.startswith("KT_")):
        o.hide_render = True
for _c in bpy.data.collections:
    if _c.name.startswith("Aset_") and _c.name not in (
            "Aset_Wati_KulitTelur", "Aset_Listrik_Desa",
            "Aset_Ramai_Desa", "Aset_Sawah_AsalMula",
            "Aset_Sawit_AsalMula"):
        for o in _c.objects:
            o.hide_render = True
cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 400
cam.data.clip_start = 0.05

def mat_simple(nama, warna, rough=0.6, emit=0.0, alpha=None):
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

# awan cumulus pagi utara/timur (latar kamera menghadap utara),
# bergeser ke timur tertiup angin barat; burung jauh melingkar.
rng = random.Random(41)
AWAN = []
_m_awan = mat_simple("KT_AwanPagiAnim", (1.0, 0.99, 0.97), 1.0,
                     emit=0.70, alpha=0.98)
for i, _apos in enumerate(((14, 46, 15.5), (30, 38, 16.5),
                           (4, 56, 17.5), (38, 48, 15.0))):
    r = G.empty(f"kt_awan_{i}", None, _apos)
    for j in range(8):
        o = G.add_mesh(f"kt_awan_gumpal_{i}_{j}", "sphere", r,
                       (j * 2.6 - 9.1, rng.uniform(-1.2, 1.2),
                        rng.uniform(-0.4, 2.4)),
                       (4.6, 2.6, 2.3), material=_m_awan)
        o.visible_shadow = False
    AWAN.append((r, _apos[0]))
BURUNG = []
_m_burung = mat_simple("KT_BurungJauh", (0.12, 0.12, 0.16), 0.9)
for i in range(3):
    r = bpy.data.objects.new(f"kt_burung_{i}", None)
    scene.collection.objects.link(r)
    G.add_mesh(f"kt_burung_badan_{i}", "sphere", r, (0, 0, 0),
               (0.09, 0.20, 0.07), material=_m_burung)
    sayap = []
    for sx in (-1, 1):
        s = G.add_mesh(f"kt_burung_sayap_{i}_{sx}", "box", r,
                       (0.30 * sx, 0, 0.02), (0.55, 0.16, 0.015),
                       material=_m_burung)
        sayap.append(s)
    BURUNG.append((r, sayap, i * 2.1))

# ---------- aktor lapangan: cache rig + alis ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
AM_BASE = {n: (tuple(o.location), tuple(o.rotation_euler),
               tuple(o.scale)) for n, o in AM.items()}
PARTS = {n: {c.name.split('.')[0]: c for c in o.children_recursive}
         for n, o in AM.items()}
# Hijab Claude v2 tanpa celah: gabungan shape key driver
# (depan+atas+diagonal+samping) pada pose tabur meledak jadi
# sayap raksasa (still fix 25 Des f1578) — batasi tiap kunci
# driver dilepas, nilai statis lembut supaya kain wajar.
for _n in ("bu_mira", "wati"):
    if _n in AM:
        for _c in AM[_n].children_recursive:
            if _c.name.split('.')[0].startswith("jilbab") \
                    and _c.type == 'MESH' and _c.data.shape_keys:
                for _kb in _c.data.shape_keys.key_blocks:
                    _kb.driver_remove("value")
                    _kb.value = 0.25 if _kb.name.startswith(
                        "depan") else 0.0
WAJAH, ANAK_AM, ALIS = {}, {}, {}
for _n, _o in AM.items():
    ANAK_AM[_n] = [_o] + list(_o.children_recursive)
    WAJAH[_n] = {}
    ALIS[_n] = {}
    for _c in _o.children_recursive:
        if _c.name.startswith("wajah_"):
            _expr = _c.name.split('.')[0][6:]
            WAJAH[_n][_expr] = [_c] + list(_c.children_recursive)
            ALIS[_n][_expr] = [
                (a, tuple(a.location), tuple(a.rotation_euler))
                for a in _c.children_recursive
                if a.name.split('.')[0] == "alis"]
GIGI = [o for o in bpy.data.objects if o.name.split('.')[0] == "gigi"]

def _sembunyi(o, val):
    if o.hide_render != val:
        o.hide_render = val
def _parts(r):
    return PARTS[r.name[3:]]
def _set_expr(r, expr):
    for nama_expr, grup in WAJAH[r.name[3:]].items():
        on = nama_expr == expr
        for o in grup:
            _sembunyi(o, not on)
            if o.hide_viewport != (not on):
                o.hide_viewport = not on
def _pose_berdiri(r):
    d = _parts(r)
    for k in ("lengan_kiri", "lengan_kanan", "kaki_kiri", "kaki_kanan",
              "kepala", "badan", "siku_kiri", "siku_kanan",
              "lutut_kiri", "lutut_kanan"):
        if k in d:
            d[k].rotation_euler = (0, 0, 0)
    d["badan"].location = (0, 0, 0.55); d["badan"].scale = (1, 1, 1)
    for grup in ("sarung_grup", "rok_grup", "celana_grup"):
        if grup in d:
            d[grup].location = (0, 0, 0)
            d[grup].rotation_euler = (0, 0, 0)
            d[grup].scale = (1, 1, 1)
    d["lengan_kiri"].rotation_euler = (0, math.radians(16), 0)
    d["lengan_kanan"].rotation_euler = (0, math.radians(-16), 0)
    d["lengan_kiri"].location = (-0.20, 0, 0.36)
    d["lengan_kanan"].location = (0.20, 0, 0.36)
    d["kaki_kiri"].location = (-0.10, 0, 0.55)
    d["kaki_kanan"].location = (0.10, 0, 0.55)
    _set_expr(r, "senyum")
def _pose_duduk(r, tinggi=0.42):
    _pose_berdiri(r); d = _parts(r)
    d["badan"].location = (0, 0.10, tinggi + 0.15)
    for grup in ("sarung_grup", "rok_grup"):
        if grup in d:
            d[grup].location = (0, -0.03, 0.08)
            d[grup].rotation_euler = (math.radians(-22), 0, 0)
    d["kaki_kiri"].location = (-0.11, -0.12, tinggi + 0.11)
    d["kaki_kanan"].location = (0.11, -0.12, tinggi + 0.11)
    d["kaki_kiri"].rotation_euler = (math.radians(-32), 0, 0)
    d["kaki_kanan"].rotation_euler = (math.radians(-32), 0, 0)

_WAJAH_SET = {id(o) for grup in WAJAH.values() for lst in grup.values()
              for o in lst}
def tampil(root_obj, on=True):
    for o in ANAK_AM[root_obj.name[3:]]:
        if id(o) in _WAJAH_SET:
            if not on:
                _sembunyi(o, True)
            continue
        _sembunyi(o, not on)
_cast_terakhir = [None]
def hanya(cast):
    kunci = frozenset(cast)
    if kunci == _cast_terakhir[0]:
        return
    _cast_terakhir[0] = kunci
    for n, r in AM.items():
        tampil(r, n in cast)

# variasi alis bergerak: (geser_z, miring_kiri, miring_kanan,
# angkat_satu_sisi) derajat; osilasi halus selalu ditambah.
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
def terapkan_alis(r, expr, brow, tg):
    ALIS_DIPAKAI.add(brow)
    dz, ml, mr, satu = ALIS_VAR.get(brow, ALIS_VAR["biasa"])
    goyang = 0.007 * math.sin(tg * 2.3 + _fase(r.name) * 6.28)
    for a, loc0, rot0 in ALIS[r.name[3:]].get(expr, []):
        kiri = loc0[0] < 0
        a.location = (loc0[0], loc0[1],
                      loc0[2] + dz + goyang + (satu if kiri else 0))
        a.rotation_euler = (rot0[0], rot0[1],
                            rot0[2] + math.radians(
                                (ml if kiri else mr)
                                + 3.0 * math.sin(tg * 1.9
                                                 + _fase(r.name) * 9)))

# ---------- pose halus (transisi 0,45 dtk smootherstep) ----------
# _P(expr, brow, lengan_kiri(x,y), lengan_kanan(x,y), kepala(x,z),
#    condong, skala, kaki_kiri_x, kaki_kanan_x)
def _P(expr, brow, lk, rk, kepala, condong=3, skala=(1, 1, 1),
       kaki=(0, 0)):
    return {"expr": expr, "brow": brow,
            "lengan_kiri_rot": (lk[0], lk[1], 0),
            "lengan_kanan_rot": (rk[0], rk[1], 0),
            "kepala_rot": (kepala[0], 0, kepala[1]),
            "badan_rot": (condong, 0, 0), "badan_scale": skala,
            "kaki_kiri_rot": (kaki[0], 0, 0),
            "kaki_kanan_rot": (kaki[1], 0, 0)}
P_DIAM = _P("senyum", "biasa", (-8, 14), (-8, -14), (2, 4), 2)
P_NETRAL = _P("netral", "biasa", (-8, 14), (-8, -14), (3, -5), 2)
P_TEGAS = _P("netral", "tegas", (-14, 20), (-14, -20), (5, 0), 4)
P_PINGGANG = _P("senyum", "biasa", (-6, 18), (16, -46), (2, -6), 3)
P_PINGGANG2 = _P("netral", "tegas", (16, 46), (-6, -18), (4, 6), 3)
P_SILANG = _P("netral", "tegas", (-72, -34), (-72, 34), (-4, -6), 3)
P_SILANG2 = _P("netral", "tegas", (-68, -38), (-76, 30), (2, 6), 3)
P_PELUIT = _P("netral", "tegas", (-30, 24), (-104, 20), (-4, -4), 5)
P_KARTU = _P("netral", "tegas", (-18, 128), (-30, -20), (-6, 6), 2)
P_TUNJUK = _P("kaget", "curiga", (-18, 16), (-90, -4), (0, -8), 6)
P_TUNJUK_BAWAH = _P("kaget", "heran", (-70, 10), (-24, -16), (16, 6), 8)
P_PROTES = _P("kaget", "curiga", (-34, 78), (-92, -6), (-4, -8), 7)
P_PROTES2 = _P("kaget", "tegas", (-92, 6), (-34, -78), (-2, 8), 7)
P_KAGET = _P("kaget", "kaget", (-28, 88), (-28, -88), (-12, 5), 0)
P_TANGAN_MULUT = _P("kaget", "kaget", (-24, 12), (-106, 20), (-6, -8), 4)
# tangan menangkup di sisi mulut DI LUAR kerucut hijab
# (y positif = keluar); -98/-24 lama menembus jilbab_dada
P_BERBISIK = _P("senyum", "curiga", (-84, 10), (-20, -16), (6, 14), 7)
P_DENGAR = _P("netral", "curiga", (-36, 10), (-36, -10), (8, -12), 9)
P_BICARA = _P("senyum", "biasa", (-28, 22), (-64, -20), (0, -7), 5)
P_BICARA2 = _P("senyum", "heran", (-60, 26), (-28, -24), (2, 7), 5)
P_BICARA_HARU = _P("senyum", "haru", (-46, 14), (-40, -14), (6, 6), 4)
P_HARU_DADA = _P("senyum", "haru", (-50, 12), (-50, -12), (8, 8), 4)
P_SEDIH = _P("netral", "sedih", (-30, 16), (-30, -16), (8, 4), 8)
P_LIHAT_MATAHARI = _P("netral", "heran", (-118, 46), (-16, -14),
                      (-14, -10), 1)
P_ANGKAT_SAH = _P("senyum", "biasa", (-20, 120), (-20, -120),
                  (-10, 4), 1)
P_TERTAWA = _P("tertawa", "tertawa", (-20, 118), (-20, -118),
               (-13, 7), -2, (1.06, 1.06, 0.94))
P_TERTAWA2 = _P("tertawa", "tertawa", (-34, 108), (-34, -108),
                (-8, -7), 0, (1.04, 1.04, 0.96))
P_SORAK = _P("tertawa", "tertawa", (-40, 118), (-16, -92),
             (-10, 6), 2, (1.03, 1.03, 0.97))
P_TEPUK = _P("senyum", "biasa", (-62, 14), (-62, -14), (-4, 5), 4)
# tepuk tidak masuk ke tengah: lengan pemakai hijab
# tidak menembus kerucut dada (audit BVH 22 Des)
P_TEPUK2 = _P("senyum", "biasa", (-54, 20), (-54, -20), (-2, -5), 4)
P_SIAP = _P("netral", "tegas", (-30, 34), (-30, -34), (4, 0), 10,
            kaki=(-12, 10))
P_KIPER_SIAP = _P("netral", "tegas", (-48, 42), (-48, -42), (2, 0),
                  14, kaki=(-14, 12))
P_LARI_A = _P("senyum", "biasa", (38, 14), (-42, -14), (4, 5), 12,
              kaki=(-48, 40))
P_LARI_B = _P("senyum", "biasa", (-42, 14), (38, -14), (4, -5), 12,
              kaki=(40, -48))
P_BAWA_NAMPAN = _P("senyum", "biasa", (-64, 16), (-64, -16), (4, 4), 5)
P_BAWA_TEKO = _P("senyum", "biasa", (-24, 16), (-38, -22), (4, -4), 5)
P_BAWA_TIKAR = _P("senyum", "biasa", (-28, 20), (-132, -44), (2, 8), 6)
P_GELAR = _P("senyum", "biasa", (-58, 14), (-58, -14), (20, 4), 30)
P_GELAR2 = _P("senyum", "biasa", (-44, 18), (-70, -10), (16, -5), 24)
P_ANGGUK = _P("senyum", "biasa", (-24, 14), (-24, -14), (11, 0), 4)
P_LAMBAI = _P("senyum", "biasa", (-18, 14), (-28, -122), (-6, 6), 2)
P_LAMBAI2 = _P("senyum", "biasa", (-18, 14), (-46, -104), (-4, -4), 2)

# pose kerja Pak Tarno: mengikat cekatan dua tangan ke tali,
# mengangkat sapu, menunjuk sapu, heran, paham, lihat sapu.
P_IKAT_A = _P("senyum", "heran", (-88, 18), (-96, -14), (-8, -18), 10)
P_IKAT_B = _P("senyum", "biasa", (-96, 10), (-84, -22), (-6, -24), 12)
P_IKAT_C = _P("kaget", "heran", (-80, 26), (-104, -8), (-10, -14), 8)
P_ANGKAT_SAPU = _P("kaget", "kaget", (-104, 20), (-112, -16),
                   (-14, -20), 6)
P_TUNJUK_SAPU = _P("senyum", "heran", (-24, 16), (-92, -10),
                   (-4, -18), 6)
P_TUNJUK_SAPU2 = _P("senyum", "biasa", (-58, 22), (-84, -18),
                    (-2, -10), 5)
P_HERAN = _P("kaget", "heran", (-52, 34), (-92, -6), (2, -14), 7)
P_HERAN2 = _P("kaget", "curiga", (-30, 20), (-78, -20), (4, -8), 6)
P_PAHAM = _P("senyum", "haru", (-46, 18), (-46, -18), (8, -6), 5)
P_LIHAT_SAPU = _P("kaget", "kaget", (-30, 30), (-30, -30),
                  (-16, -24), 2)
P_SENYUM_LEGA = _P("senyum", "haru", (-36, 22), (-36, -22),
                   (-8, -8), 3)

SEQ_LIB = {
    "diam": [(0.95, P_DIAM), (0.9, P_ANGGUK)],
    "netral": [(0.95, P_NETRAL), (0.9, P_DIAM)],
    "tegas": [(0.95, P_TEGAS), (0.9, P_PINGGANG2)],
    "pinggang": [(0.95, P_PINGGANG), (0.9, P_PINGGANG2)],
    "peluit_silang": [(0.75, P_PELUIT), (1.1, P_SILANG),
                      (0.7, P_SILANG2)],
    "kartu": [(0.45, P_TEGAS), (1.3, P_KARTU), (0.8, P_PINGGANG)],
    "tunjuk": [(0.85, P_TUNJUK), (0.8, P_PROTES2)],
    "tunjuk_bawah": [(0.85, P_TUNJUK_BAWAH), (0.8, P_TUNJUK)],
    "protes": [(0.8, P_PROTES), (0.75, P_PROTES2), (0.8, P_TUNJUK)],
    "kaget": [(0.35, P_NETRAL), (1.1, P_KAGET), (0.9, P_TANGAN_MULUT)],
    "berbisik": [(0.85, P_BERBISIK), (0.8, P_BICARA2)],
    "dengar_curiga": [(0.9, P_DENGAR), (0.85, P_TUNJUK)],
    "bicara": [(0.85, P_BICARA), (0.8, P_BICARA2), (0.85, P_BICARA)],
    "bicara_haru": [(0.95, P_BICARA_HARU), (0.9, P_HARU_DADA),
                    (0.95, P_BICARA_HARU)],
    "haru": [(1.0, P_HARU_DADA), (0.95, P_BICARA_HARU)],
    "sedih": [(1.05, P_SEDIH), (1.0, P_NETRAL)],
    "lihat_matahari": [(2.4, P_LIHAT_MATAHARI), (0.8, P_NETRAL)],
    "angkat_sah": [(0.5, P_PELUIT), (1.4, P_ANGKAT_SAH),
                   (0.9, P_TERTAWA2)],
    "tertawa": [(0.85, P_TERTAWA), (0.7, P_TERTAWA2),
                (0.85, P_TERTAWA)],
    "sorak": [(0.75, P_SORAK), (0.7, P_TERTAWA), (0.75, P_SORAK)],
    "tepuk": [(0.6, P_TEPUK), (0.55, P_TEPUK2)],
    "siap": [(0.8, P_SIAP), (0.75, P_NETRAL)],
    "kiper_siap": [(0.8, P_KIPER_SIAP), (0.75, P_SIAP)],
    "lari": [(0.42, P_LARI_A), (0.42, P_LARI_B)],
    "bawa_nampan": [(0.9, P_BAWA_NAMPAN), (0.85, P_BICARA_HARU)],
    "bawa_teko": [(0.9, P_BAWA_TEKO), (0.85, P_DIAM)],
    "bawa_tikar": [(0.9, P_BAWA_TIKAR), (0.85, P_DIAM)],
    "gelar": [(0.8, P_GELAR), (0.75, P_GELAR2)],
    "lambai": [(0.8, P_LAMBAI), (0.65, P_LAMBAI2)],
    "angguk": [(0.9, P_ANGGUK), (0.9, P_DIAM)],
    "ikat": [(0.62, P_IKAT_A), (0.58, P_IKAT_B), (0.62, P_IKAT_C)],
    "angkat_sapu": [(0.7, P_ANGKAT_SAPU), (0.65, P_IKAT_B)],
    "tunjuk_sapu": [(0.75, P_TUNJUK_SAPU), (0.7, P_TUNJUK_SAPU2)],
    "heran": [(0.7, P_HERAN), (0.65, P_HERAN2)],
    "paham": [(0.8, P_PAHAM), (0.75, P_ANGGUK)],
    "lihat_sapu": [(0.65, P_LIHAT_SAPU), (0.7, P_SENYUM_LEGA)],
    "lega": [(0.8, P_SENYUM_LEGA), (0.75, P_ANGGUK)],
}
BOB_SEQ = {"tertawa": 1.0, "sorak": 0.8}

def terapkan_pose(r, seq_nama, t, tg, duduk_tinggi=None):
    seq = [(d * 1.55, pose) for d, pose in SEQ_LIB[seq_nama]]
    p = G.pose_seq_halus(seq, G.waktu_halus(t, periode=2.6,
                                            kekuatan=0.35),
                         transisi=G.TRANSISI_POSE_HALUS)
    d = _parts(r)
    if duduk_tinggi is not None:
        _pose_duduk(r, duduk_tinggi)
        simpan_badan = tuple(d["badan"].location)
        simpan_kaki = {k: (tuple(d[k].location),
                           tuple(d[k].rotation_euler))
                       for k in ("kaki_kiri", "kaki_kanan")}
        simpan_kain = {k: (tuple(d[k].location),
                           tuple(d[k].rotation_euler))
                       for k in ("sarung_grup", "rok_grup",
                                 "celana_grup") if k in d}
    else:
        _pose_berdiri(r)
        simpan_badan = None
    expr = p.get("expr", "senyum")
    _set_expr(r, expr)
    napas = math.sin(tg * 2 * math.pi * 0.28 + _fase(r.name) * 6.28)
    if simpan_badan:
        d["badan"].location = simpan_badan
        for k, (loc, rot) in simpan_kaki.items():
            d[k].location, d[k].rotation_euler = loc, rot
        for k, (loc, rot) in simpan_kain.items():
            d[k].location, d[k].rotation_euler = loc, rot
    else:
        d["badan"].location = (0, 0, 0.55 + 0.008 * napas)
        for kunci, bagian in (("kaki_kiri_rot", "kaki_kiri"),
                              ("kaki_kanan_rot", "kaki_kanan")):
            if kunci in p:
                d[bagian].rotation_euler = tuple(
                    math.radians(v) for v in p[kunci])
                lutut = "lutut_" + bagian.split("_")[1]
                if lutut in d:
                    d[lutut].rotation_euler = (
                        math.radians(30 * max(
                            0.0, -p[kunci][0]) / 55.0), 0, 0)
    rot = p.get("badan_rot", (0, 0, 0))
    # lead-follow cekatan 25 Des: kepala memimpin putaran,
    # bahu/badan menyusul dengan jeda fase (overshoot kecil)
    _lead = 2.4 * math.sin(tg * 0.9 + _fase(r.name) * 6.28)
    _follow = 1.5 * math.sin(tg * 0.9 + _fase(r.name) * 6.28 - 0.65)
    d["badan"].rotation_euler = tuple(math.radians(v) for v in (
        rot[0], rot[1], rot[2] + _follow))
    skala = p.get("badan_scale", (1, 1, 1))
    sx = skala[0] * (1 + 0.012 * napas)
    sz = skala[2] * (1 - 0.010 * napas)
    bob = BOB_SEQ.get(seq_nama, 0.0)
    if bob:  # tertawa: perut bergoyang + badan memantul
        g = math.sin(tg * 2 * math.pi * 2.6 + _fase(r.name) * 6.28)
        sx *= 1 + 0.030 * g * bob
        sz *= 1 - 0.024 * g * bob
        d["badan"].location.z += abs(g) * 0.018 * bob
        d["kepala"].rotation_euler = (
            math.radians(p.get("kepala_rot", (0, 0, 0))[0] + 6 * g),
            0, math.radians(p.get("kepala_rot", (0, 0, 0))[2]
                            + 5 * math.sin(tg * 2 * math.pi * 1.3)))
    else:
        kepala = p.get("kepala_rot", (0, 0, 0))
        d["kepala"].rotation_euler = (
            math.radians(kepala[0] + 1.4 * math.sin(tg * 1.15 + 1.0)),
            0, math.radians(kepala[2] + 1.7 * math.sin(tg * 0.8)))
    d["badan"].scale = (sx, sx, sz)
    for kunci, bagian in (("lengan_kiri_rot", "lengan_kiri"),
                          ("lengan_kanan_rot", "lengan_kanan")):
        if kunci in p:
            d[bagian].rotation_euler = tuple(
                math.radians(v) for v in p[kunci])
            siku = "siku_" + bagian.split("_")[1]
            if siku in d:
                # KUNCI SIKU 22 Des: hanya -20..-4 derajat
                # searah depan, lengan satu garis luwes
                angkat = max(0.0, -p[kunci][0]) / 130.0
                d[siku].rotation_euler = (
                    math.radians(max(-20.0, min(-4.0,
                        -8 - 10 * angkat
                        + 3 * math.sin(tg * 1.9)))), 0, 0)
    terapkan_alis(r, expr, p.get("brow", "biasa"), tg)
    return p


WARTO, MIRA, CUCU = "pak_warto", "bu_mira", "anak_ngaji1"
AGUS, WULAN = "agus", "bu_wulan"
# alias seq cerita kincir di atas pose lib framework Tarno
SEQ_LIB["tancap"] = SEQ_LIB["ikat"]
SEQ_LIB["pasang"] = SEQ_LIB["ikat"]
SEQ_LIB["periksa_gabah"] = SEQ_LIB["gelar"]
SEQ_LIB["tenang"] = [(0.95, P_SENYUM_LEGA), (0.9, P_ANGGUK)]
SEQ_LIB["pahami"] = SEQ_LIB["paham"]
# heran Bu Mira: lengan lebih keluar supaya lengan atas tidak
# menembus jilbab_dada (BVH audit2: 64 frame tembus seq heran)
P_HERAN_MIRA = _P("kaget", "heran", (-30, 64), (-36, -76), (2, -14), 7)
P_HERAN_MIRA2 = _P("kaget", "curiga", (-24, 72), (-30, -82), (4, -8), 6)
SEQ_LIB["heran_mira"] = [(0.7, P_HERAN_MIRA), (0.65, P_HERAN_MIRA2)]
SEQ_LIB["dengar_mira"] = [(0.9, P_DENGAR), (0.85, P_HERAN_MIRA2)]


# pose kerja abu dapur: menabur (tangan kanan menyapu, kiri
# genggam ember via IK override), buka pintu, pungut telur,
# hitung telur, angkat ember, kagum/lega.
P_TABUR_A = _P("senyum", "heran", (-24, 20), (-78, -18), (10, -14), 12)
P_TABUR_B = _P("senyum", "biasa", (-24, 20), (-58, -46), (12, -22), 14)
P_TABUR_C = _P("senyum", "heran", (-24, 20), (-88, 6), (8, -6), 11)
P_BUKA_PINTU = _P("senyum", "biasa", (-26, 22), (-86, -30), (2, -16), 8)
P_BUKA_PINTU2 = _P("senyum", "heran", (-30, 26), (-70, -52), (0, -20), 9)
P_PUNGUT_A = _P("senyum", "heran", (-34, 24), (-72, -14), (18, -10), 26)
P_PUNGUT_B = _P("senyum", "haru", (-30, 20), (-52, -20), (10, -8), 18)
P_ANGKAT_EMBER = _P("senyum", "heran", (-40, 24), (-76, -22), (12, -12), 12)
P_HITUNG_A = _P("kaget", "heran", (-64, 18), (-84, -12), (8, -14), 8)
P_HITUNG_B = _P("senyum", "heran", (-84, 12), (-64, -18), (6, -18), 8)
# kagum Mira: lengan jauh keluar anti-jilbab_dada (BVH)
P_KAGUM = _P("kaget", "kaget", (-34, 74), (-34, -74), (-8, -6), 3)
P_TAKUT = _P("kaget", "kaget", (-68, 30), (-68, -30), (-4, -12), 6)
P_TAKUT2 = _P("kaget", "heran", (-76, 22), (-60, -38), (-8, -16), 7)
SEQ_LIB["tabur"] = [(0.55, P_TABUR_A), (0.5, P_TABUR_B),
                    (0.55, P_TABUR_C)]
SEQ_LIB["buka_pintu"] = [(0.7, P_BUKA_PINTU), (0.65, P_BUKA_PINTU2)]
SEQ_LIB["pungut"] = [(0.8, P_PUNGUT_A), (0.75, P_PUNGUT_B)]
SEQ_LIB["angkat_ember"] = [(0.7, P_ANGKAT_EMBER), (0.65, P_TABUR_A)]
SEQ_LIB["hitung"] = [(0.5, P_HITUNG_A), (0.5, P_HITUNG_B)]
SEQ_LIB["kagum"] = [(0.7, P_KAGUM), (0.65, P_HERAN_MIRA2)]
SEQ_LIB["takut"] = [(0.65, P_TAKUT), (0.6, P_TAKUT2)]
SEQ_LIB["tenang_warto"] = [(0.95, P_SENYUM_LEGA), (0.9, P_ANGGUK)]


WATI, DARTO, CUCU, MIRA = "wati", "darto", "anak_ngaji1", "bu_mira"
# pose kerja kulit telur: menabur (kiri genggam ember IK, kanan
# menyapu), meremuk cangkang di atas ember, tunjuk lingkaran,
# dialog, heran Darto, cucu pegang telur, senter, pegang daun,
# panen membungkuk, hitung ikatan, kagum.
# Mira berjilbab: lengan jauh keluar anti-jilbab_dada (BVH Warto)
P_TABUR_A = _P("senyum", "heran", (-24, 20), (-78, -18), (10, -14), 12)
P_TABUR_B = _P("senyum", "biasa", (-24, 20), (-58, -46), (12, -22), 14)
P_TABUR_C = _P("senyum", "heran", (-24, 20), (-88, 6), (8, -6), 11)
P_REMUK_A = _P("senyum", "heran", (-52, 24), (-78, -14), (14, -10), 16)
P_REMUK_B = _P("senyum", "biasa", (-58, 18), (-66, -24), (16, -14), 18)
P_TUNJUK_LING = _P("senyum", "heran", (-24, 20), (-84, -30), (12, -16), 10)
P_TUNJUK_LING2 = _P("senyum", "biasa", (-30, 26), (-70, -48), (14, -22), 12)
P_DIALOG_WATI = _P("senyum", "biasa", (-34, 30), (-72, -34), (2, 10), 6)
P_DIALOG_WATI2 = _P("senyum", "heran", (-64, 36), (-36, -30), (0, 14), 7)
P_HERAN_DARTO = _P("kaget", "heran", (-40, 44), (-92, -8), (2, -14), 8)
P_HERAN_DARTO2 = _P("kaget", "curiga", (-58, 38), (-78, -22), (4, -8), 7)
P_CUCU_TELUR = _P("kaget", "heran", (-44, 36), (-82, -18), (-6, -12), 6)
P_CUCU_TELUR2 = _P("kaget", "kaget", (-62, 30), (-88, -10), (-10, -8), 5)
P_SENTER = _P("kaget", "heran", (-36, 34), (-88, -36), (8, -18), 10)
P_SENTER2 = _P("kaget", "curiga", (-48, 28), (-80, -48), (10, -24), 12)
P_PEGANG_DAUN = _P("senyum", "heran", (-28, 26), (-104, -42), (-8, -12), 5)
P_PEGANG_DAUN2 = _P("senyum", "biasa", (-40, 32), (-92, -58), (-6, -18), 6)
P_PEGANG_MIRA = _P("kaget", "heran", (-30, 66), (-88, -64), (2, -12), 7)
P_PANEN_A = _P("senyum", "heran", (-58, 24), (-84, -20), (18, -12), 26)
P_PANEN_B = _P("senyum", "haru", (-44, 30), (-62, -34), (12, -18), 18)
P_HITUNG_A = _P("kaget", "heran", (-64, 18), (-84, -12), (8, -14), 8)
P_HITUNG_B = _P("senyum", "heran", (-84, 12), (-64, -18), (6, -18), 8)
P_KAGUM_DARTO = _P("kaget", "kaget", (-58, 42), (-58, -42), (-8, -6), 3)
P_KAGUM_MIRA = _P("kaget", "kaget", (-34, 74), (-34, -74), (-8, -6), 3)
P_HERAN_MIRA = _P("kaget", "heran", (-30, 64), (-36, -76), (2, -14), 7)
P_HERAN_MIRA2 = _P("kaget", "curiga", (-24, 72), (-30, -82), (4, -8), 6)
SEQ_LIB["tabur"] = [(0.55, P_TABUR_A), (0.5, P_TABUR_B),
                    (0.55, P_TABUR_C)]
SEQ_LIB["remuk"] = [(0.6, P_REMUK_A), (0.55, P_REMUK_B)]
SEQ_LIB["tunjuk_lingkaran"] = [(0.8, P_TUNJUK_LING),
                               (0.75, P_TUNJUK_LING2)]
SEQ_LIB["dialog_wati"] = [(0.85, P_DIALOG_WATI),
                          (0.8, P_DIALOG_WATI2)]
SEQ_LIB["heran_darto"] = [(0.75, P_HERAN_DARTO),
                          (0.7, P_HERAN_DARTO2)]
SEQ_LIB["cucu_telur"] = [(0.8, P_CUCU_TELUR), (0.75, P_CUCU_TELUR2)]
SEQ_LIB["senter"] = [(0.85, P_SENTER), (0.8, P_SENTER2)]
SEQ_LIB["pegang_daun"] = [(0.85, P_PEGANG_DAUN),
                          (0.8, P_PEGANG_DAUN2)]
SEQ_LIB["pegang_mira"] = [(0.85, P_PEGANG_MIRA),
                          (0.8, P_KAGUM_MIRA)]
SEQ_LIB["panen"] = [(0.85, P_PANEN_A), (0.8, P_PANEN_B)]
SEQ_LIB["hitung"] = [(0.55, P_HITUNG_A), (0.55, P_HITUNG_B)]
SEQ_LIB["kagum_darto"] = [(0.75, P_KAGUM_DARTO), (0.7, P_HERAN_DARTO2)]
SEQ_LIB["kagum_mira"] = [(0.75, P_KAGUM_MIRA), (0.7, P_HERAN_MIRA2)]
SEQ_LIB["heran_mira"] = [(0.75, P_HERAN_MIRA), (0.7, P_HERAN_MIRA2)]
SEQ_LIB["tenang"] = [(0.95, P_SENYUM_LEGA), (0.9, P_ANGGUK)]

# ---------- shot list 18 chunk VO / 54 shot ----------
# shot(nama, chunk, cast, kamera, target, lensa, gerak_kamera
#      (dpos, dtgt, dlensa), bobot, fase_cahaya (p0,p1), utama)
# fase cahaya: 0 pagi, 0,55 sore, 1 malam (chunk 6-7).
# Kamera barat-daya menghadap bedeng (still v3), gerak dorong
# pelan lalu tahan, hard cut antar-shot.
# FRAMING ASAL MULA (perintah 26 Des 19:45, analisis Claude):
# subjek sepertiga tengah-atas, puncak kepala ~0,86-0,89 NDC
# (headroom 11-14%), eye level shot orang, CU objek murni lebar
# proksi 0,68, CU objek+cast lensa 32 dekat agar objek foreground
# besar, zona subtitle bawah dijaga. Solver: framing_solver.py,
# angka per shot framing_baru.json. Cadangan kamera lama:
# animasi_pre_framing_asalmula.py. Pengecualian kamera asal
# dipertahankan (solver eye-level terhalang semak/pohon/daun
# foreground): 10c, 11b, 12a, 15a, 17a, 18a, 18c.
SHOTS = []
def shot(nama, chunk, cast, loc, target, lens, gerak, bobot,
         fase, utama):
    SHOTS.append((nama, chunk, set(cast), loc, target, lens,
                  gerak, bobot, fase, utama))
PAGI = (0.05, 0.06); PAGI2 = (0.10, 0.11); SORE = (0.55, 0.56)
MALAM = (1.0, 1.0)
shot("01a_hook_ember_lingkaran_cu", 1, {WATI},
     (3.04, 23.37, 1.29), (4.73, 25.27, 0.73), 32,
     ((0.27, 0.27, 0.04), (0.05, 0.05, 0.02), 3), 2.2, (0.05, 0.06), "ember")
shot("01b_wati_jalan_bawa_ember", 1, {WATI, CUCU},
     (2.66, 23.72, 0.75), (4.51, 26.02, 0.69), 36,
     ((0.17, 0.19, 0.02), (0.08, 0, 0.03), 3), 2.4, (0.05, 0.06), WATI)
shot("01c_wati_tabur_lingkaran", 1, {WATI, CUCU},
     (2.41, 22.90, 0.58), (4.51, 25.52, 0.53), 36,
     ((0.22, 0.25, 0.03), (0.10, 0, 0.03), 3), 2.6, (0.05, 0.06), WATI)
shot("02a_remuk_cangkang_ember_cu", 2, {WATI},
     (2.92, 23.51, 1.29), (4.75, 25.32, 0.74), 32,
     ((0.29, 0.31, 0.04), (0, 0, 0.02), 4), 2.6, (0.05, 0.06), "ember")
shot("02b_taburan_jatuh_lingkaran_cu", 2, {WATI},
     (3.19, 23.83, 1.45), (4.93, 25.50, 0.83), 32,
     ((0.30, 0.32, 0.04), (0.05, 0.05, 0), 4), 1.9, (0.05, 0.06), "lingkaran")
shot("02c_lingkaran_putih_tanah_cu", 2, set(),
     (3.31, 23.48, 0.94), (5.09, 25.48, 0.05), 48,
     ((0.34, 0.40, 0.04), (0.08, 0.10, 0), 4), 1.5, (0.05, 0.06), "lingkaran")
shot("03a_darto_heran_dialog", 3, {DARTO, WATI},
     (4.33, 20.61, 1.04), (4.46, 25.27, 0.40), 40,
     ((0.33, 0.38, 0.05), (0.05, 0, 0.02), 3), 2.8, (0.05, 0.06), DARTO)
shot("03b_darto_heran_cu", 3, {DARTO},
     (2.25, 21.95, 0.94), (4.03, 24.80, 0.90), 48,
     ((0.36, 0.39, 0.04), (0, 0, 0.02), 4), 1.5, (0.05, 0.06), DARTO)
shot("03c_lingkaran_reaksi", 3, {DARTO, WATI},
     (2.79, 23.22, 1.73), (4.58, 25.40, 0.81), 32,
     ((0.32, 0.34, 0.04), (0.05, 0.05, 0), 3), 1.5, (0.05, 0.06), "lingkaran")
shot("04a_cucu_telur_menetas", 4, {CUCU, WATI},
     (2.23, 23.68, 0.53), (4.34, 25.57, 0.47), 35,
     ((0.18, 0.20, 0.02), (0.08, 0, 0.03), 3), 2.8, (0.05, 0.06), CUCU)
shot("04b_cucu_telur_cu", 4, {CUCU},
     (3.01, 23.77, 0.93), (4.01, 24.84, 0.65), 32,
     ((0.18, 0.19, 0.02), (0, 0, 0.02), 4), 1.5, (0.05, 0.06), "telur_tangan")
shot("04c_wati_tertawa_reaksi", 4, {WATI},
     (2.62, 23.21, 0.80), (4.88, 26.24, 0.76), 46,
     ((0.36, 0.39, 0.04), (0, 0, 0.02), 4), 1.5, (0.05, 0.06), WATI)
shot("05a_wati_senyum_cu", 5, {WATI},
     (2.44, 22.86, 0.89), (4.86, 25.67, 0.85), 46,
     ((0.40, 0.43, 0.05), (0, 0, 0.02), 4), 1.9, (0.05, 0.06), WATI)
shot("05b_wati_tunjuk_lingkaran", 5, {WATI, CUCU},
     (4.28, 22.23, 0.84), (4.73, 25.76, 0.80), 40,
     ((0.28, 0.32, 0.04), (0.05, 0, 0.02), 3), 2.4, (0.15, 0.30), "lingkaran")
shot("05c_lingkaran_senja_cu", 5, set(),
     (3.55, 23.34, 0.79), (5.10, 25.47, 0.05), 48,
     ((0.28, 0.30, 0.03), (0.08, 0.10, 0), 4), 1.5, (0.35, 0.80), "lingkaran")
shot("06a_malam_senter_siput_wide", 6, {WATI, CUCU},
     (1.51, 23.00, 0.28), (4.34, 25.59, 0.23), 37,
     ((0.25, 0.28, 0.03), (0.08, 0, 0.03), 3), 2.8, (1.0, 1.0), WATI)
shot("06b_siput_merayap_cu", 6, set(),
     (2.63, 23.29, 0.70), (4.88, 25.52, 0.07), 50,
     ((0.32, 0.35, 0.03), (0.10, 0.02, 0), 4), 2.2, (1.0, 1.0), "siput")
shot("06c_slug_siput_mengincar", 6, set(),
     (3.11, 24.21, 0.69), (4.95, 26.24, 0.05), 48,
     ((0.30, 0.32, 0.03), (0.08, 0.04, 0), 4), 1.7, (1.0, 1.0), "slug")
shot("07a_perut_sentuh_remuk_cu", 7, set(),
     (2.77, 23.37, 0.64), (4.94, 25.54, 0.08), 48,
     ((0.26, 0.28, 0.02), (0, 0, 0), 4), 2.6, (1.0, 1.0), "siput")
shot("07b_siput_slug_berbalik_kabur", 7, set(),
     (3.06, 23.53, 0.66), (5.01, 25.56, 0.07), 48,
     ((-0.20, -0.13, 0.05), (-0.15, -0.05, 0), 2), 2.2, (1.0, 1.0), "siput")
shot("07c_wati_cucu_reaksi_senter", 7, {WATI, CUCU},
     (1.71, 22.69, 0.34), (4.43, 25.62, 0.30), 40,
     ((0.27, 0.30, 0.03), (0.05, 0, 0.02), 3), 1.5, (1.0, 1.0), WATI)
shot("08a_lingkaran_pagar_pagi_cu", 8, set(),
     (3.47, 23.40, 0.82), (5.10, 25.47, 0.04), 48,
     ((0.27, 0.29, 0.03), (0.08, 0.10, 0), 4), 2.2, (0.05, 0.06), "lingkaran")
shot("08b_wati_tunjuk_pagar_berduri", 8, {WATI, DARTO},
     (2.06, 22.44, 1.35), (4.43, 25.32, 0.67), 38,
     ((0.32, 0.36, 0.04), (0.08, 0, 0.03), 3), 2.6, (0.05, 0.06), WATI)
shot("08c_siput_di_luar_pagar", 8, set(),
     (2.56, 23.41, 0.82), (4.95, 25.54, 0.07), 50,
     ((0.32, 0.35, 0.03), (-0.05, 0, 0), 4), 1.7, (0.05, 0.06), "siput")
shot("09a_wati_jelaskan_dialog", 9, {WATI, DARTO},
     (4.32, 20.72, 1.07), (4.43, 25.26, 0.45), 40,
     ((0.33, 0.38, 0.05), (0.05, 0, 0.02), 3), 2.8, (0.05, 0.06), WATI)
shot("09b_wati_dialog_cu", 9, {WATI},
     (2.59, 22.70, 0.86), (4.82, 25.65, 0.82), 48,
     ((0.41, 0.44, 0.05), (0, 0, 0.02), 4), 1.6, (0.05, 0.06), WATI)
shot("09c_darto_kagum_reaksi", 9, {DARTO},
     (2.04, 22.08, 0.97), (4.01, 24.88, 0.94), 46,
     ((0.39, 0.42, 0.04), (0, 0, 0.02), 4), 1.5, (0.05, 0.06), DARTO)
shot("10a_daun_utuh_hijau_cu", 10, {WATI},
     (3.38, 24.44, 1.30), (4.95, 26.14, 0.90), 32,
     ((0.30, 0.33, 0.04), (0, 0, 0.04), 4), 2.2, (0.05, 0.06), "daun_utuh")
shot("10b_wati_pegang_daun_renyah", 10, {WATI, CUCU},
     (2.59, 23.53, 0.73), (4.53, 26.03, 0.69), 38,
     ((0.24, 0.27, 0.03), (0.08, 0, 0.03), 3), 2.4, (0.05, 0.06), WATI)
shot("10c_bedeng_hijau_wide", 10, set(),
     (1.20, 21.20, 2.00), (5.90, 25.90, 0.60), 34,
     ((0.45, 0.50, 0.08), (0.10, 0.05, 0), 3), 1.7, (0.05, 0.06), "bedeng")
shot("11a_mira_daun_bolong", 11, {MIRA, WATI},
     (2.20, 23.14, 0.89), (4.38, 25.66, 0.84), 36,
     ((0.26, 0.29, 0.04), (0.06, 0, 0.02), 3), 2.4, (0.55, 0.56), "daun_bolong")
shot("11b_mira_ikut_menabur_sore", 11, {MIRA, WATI},
     (-0.10, 19.95, 1.92), (5.30, 23.80, 0.90), 35,
     ((0.42, 0.46, 0.05), (0.08, 0, 0.03), 3), 2.8, (0.55, 0.56), MIRA)
shot("11c_ember_mira_tabur_cu", 11, {MIRA},
     (3.28, 21.41, 1.48), (5.10, 23.09, 0.71), 32,
     ((0.34, 0.36, 0.04), (0.04, 0.04, 0), 4), 1.7, (0.55, 0.56), "ember_mira")
shot("12a_wati_panen_keranjang", 12, {WATI, CUCU, MIRA},
     (2.15, 20.55, 1.90), (5.05, 25.95, 0.95), 35,
     ((0.42, 0.46, 0.05), (0.08, 0, 0.03), 3), 2.8, (0.10, 0.11), "keranjang")
shot("12b_daun_panen_utuh_cu", 12, {WATI},
     (3.38, 24.26, 1.45), (4.95, 25.62, 1.05), 32,
     ((0.30, 0.33, 0.04), (0, 0, 0.04), 4), 1.9, (0.10, 0.11), "daun_utuh")
shot("12c_ikatan_sawi_keranjang_cu", 12, set(),
     (2.38, 22.76, 1.14), (4.48, 24.49, 0.31), 50,
     ((0.35, 0.38, 0.05), (0, 0, 0.03), 4), 1.6, (0.10, 0.11), "keranjang")
shot("13a_cucu_daun_payung", 13, {CUCU, WATI},
     (3.39, 22.36, 0.79), (5.04, 25.47, 0.74), 35,
     ((0.24, 0.26, 0.03), (0.08, 0, 0.03), 3), 2.6, (0.10, 0.11), CUCU)
shot("13b_cucu_tertawa_cu", 13, {CUCU},
     (3.35, 23.91, 0.50), (4.99, 26.04, 0.46), 46,
     ((0.31, 0.34, 0.04), (0, 0, 0.02), 4), 1.5, (0.10, 0.11), CUCU)
shot("13c_wati_tertawa_reaksi", 13, {WATI},
     (2.01, 22.26, 0.85), (4.75, 24.91, 0.82), 46,
     ((0.42, 0.45, 0.05), (0, 0, 0.02), 4), 1.5, (0.10, 0.11), WATI)
shot("14a_hitung_ikatan_keranjang", 14, {WATI, DARTO},
     (1.71, 21.56, 0.24), (4.46, 25.71, 0.20), 38,
     ((0.42, 0.46, 0.06), (0.06, 0, 0.02), 3), 2.8, (0.10, 0.11), "keranjang")
shot("14b_darto_kaget_angka", 14, {DARTO},
     (2.11, 22.70, 0.80), (4.19, 26.13, 0.76), 48,
     ((0.41, 0.44, 0.05), (0, 0, 0.02), 4), 1.5, (0.10, 0.11), DARTO)
shot("14c_ikatan_cu_sudut_lain", 14, set(),
     (3.02, 26.75, 1.05), (4.50, 24.52, 0.31), 50,
     ((0.35, -0.32, 0.05), (0, 0, 0.03), 4), 1.7, (0.10, 0.11), "keranjang")
shot("15a_ember_cu_sudut_baru", 15, {WATI},
     (3.15, 26.35, 1.05), (4.55, 25.05, 0.50), 48,
     ((0.24, -0.22, 0.03), (0, 0, 0.02), 4), 2.4, (0.10, 0.11), "ember")
shot("15b_wati_angkat_cangkang", 15, {WATI},
     (2.35, 22.74, 0.75), (4.75, 25.26, 0.71), 44,
     ((0.36, 0.39, 0.05), (0, 0, 0.02), 4), 2.0, (0.10, 0.11), WATI)
shot("15c_lingkaran_tanah_cu", 15, set(),
     (3.48, 23.23, 0.78), (5.11, 25.48, 0.06), 50,
     ((0.27, 0.32, 0.04), (0.08, 0.10, 0), 4), 1.5, (0.10, 0.11), "lingkaran")
shot("16a_wati_tertawa_dialog", 16, {WATI, CUCU},
     (2.80, 23.11, 0.81), (4.53, 25.32, 0.76), 38,
     ((0.23, 0.25, 0.03), (0.06, 0, 0.02), 3), 2.8, (0.10, 0.11), WATI)
shot("16b_wati_tertawa_cu", 16, {WATI},
     (2.64, 22.71, 0.91), (4.92, 25.69, 0.88), 48,
     ((0.40, 0.43, 0.05), (0, 0, 0.02), 4), 1.6, (0.10, 0.11), WATI)
shot("16c_mira_cucu_tertawa", 16, {MIRA, CUCU},
     (1.42, 21.86, 0.30), (4.10, 25.85, 0.27), 40,
     ((0.44, 0.49, 0.06), (0.06, 0, 0.02), 3), 1.5, (0.10, 0.11), MIRA)
shot("17a_grup_bedeng_wide", 17, {WATI, CUCU, DARTO, MIRA},
     (0.90, 20.90, 2.05), (5.35, 25.90, 0.85), 34,
     ((0.45, 0.50, 0.08), (0.10, 0.05, 0), 3), 2.8, (0.10, 0.11), WATI)
shot("17b_siput_luar_daun_utuh", 17, set(),
     (2.56, 23.39, 0.78), (4.95, 25.52, 0.07), 50,
     ((0.32, 0.35, 0.03), (-0.05, 0.02, 0), 4), 1.7, (0.10, 0.11), "siput")
shot("17c_wati_senyum_cu", 17, {WATI},
     (2.36, 22.46, 0.89), (4.79, 25.44, 0.85), 48,
     ((0.42, 0.45, 0.05), (0, 0, 0.02), 4), 1.7, (0.10, 0.11), WATI)
shot("18a_grup_melambai_cta", 18, {WATI, CUCU, DARTO, MIRA},
     (2.15, 20.55, 1.90), (5.05, 25.95, 0.95), 35,
     ((0.42, 0.46, 0.05), (0.08, 0, 0.03), 3), 2.8, (0.10, 0.11), WATI)
shot("18b_keranjang_payung_foreground", 18, {CUCU, WATI},
     (2.77, 22.25, 0.87), (4.90, 25.27, 0.83), 42,
     ((0.31, 0.36, 0.04), (0.04, 0.04, 0.02), 3), 1.9, (0.10, 0.11), "keranjang")
shot("18c_zoom_out_bedeng_lingkaran", 18, {WATI, CUCU, DARTO, MIRA},
     (2.15, 20.55, 1.90), (5.05, 25.95, 0.95), 35,
     ((-1.20, -2.00, 1.40), (0.30, 0.30, 0), -4), 2.2, (0.10, 0.11), None)
CU_SHOTS = {x[0] for x in SHOTS if x[0].endswith("_cu")
            or "_cu_" in x[0]}
REAKSI = {"02c_lingkaran_putih_tanah_cu", "03b_darto_heran_cu",
          "03c_lingkaran_reaksi", "04b_cucu_telur_cu",
          "04c_wati_tertawa_reaksi", "05c_lingkaran_senja_cu",
          "07c_wati_cucu_reaksi_senter", "09c_darto_kagum_reaksi",
          "13b_cucu_tertawa_cu", "13c_wati_tertawa_reaksi",
          "14b_darto_kaget_angka", "15c_lingkaran_tanah_cu",
          "16c_mira_cucu_tertawa"}
PENJELASAN = {"01c_wati_tabur_lingkaran", "02a_remuk_cangkang_ember_cu",
              "03a_darto_heran_dialog", "04a_cucu_telur_menetas",
              "06a_malam_senter_siput_wide", "07a_perut_sentuh_remuk_cu",
              "08b_wati_tunjuk_pagar_berduri", "09a_wati_jelaskan_dialog",
              "11b_mira_ikut_menabur_sore", "12a_wati_panen_keranjang",
              "14a_hitung_ikatan_keranjang", "16a_wati_tertawa_dialog",
              "18a_grup_melambai_cta"}
N_CHUNK = 18

def _timeline_json():
    tj = os.path.join(BASE, "timeline.json")
    if not os.path.exists(tj):
        return {}
    try:
        return json.load(open(tj))
    except Exception as e:
        print("TIMELINE_JSON_GAGAL", e, flush=True)
        return {}
TJ = _timeline_json()
def _bobot_final():
    bobot = TJ.get("bobot_detik", {}) if isinstance(TJ, dict) else {}
    if not bobot and isinstance(TJ, dict):
        for s in TJ.get("shots", []) or []:
            if isinstance(s, dict) and "nama" in s:
                bobot[s["nama"]] = s.get("bobot_detik",
                                         s.get("durasi", 0))
    cocok = sum(1 for x in SHOTS if x[0] in bobot)
    return bobot if cocok >= len(SHOTS) // 2 else {}
def _slot_chunk():
    """Slot frame per chunk dari mulai_beat/total_frame
    timeline final 18 chunk; None bila belum final."""
    if not isinstance(TJ, dict):
        return None
    mulai = TJ.get("mulai_beat") or []
    total = TJ.get("total_frame") or 0
    if len(mulai) < N_CHUNK or not total:
        return None
    batas = [1] + [max(2, int(round(float(m) * FPS)))
                   for m in mulai[1:N_CHUNK]] + [int(total) + 1]
    return {i + 1: (batas[i], batas[i + 1] - 1)
            for i in range(N_CHUNK)}
def timeline():
    bobot = _bobot_final()
    slot = _slot_chunk()
    hasil = []
    if bobot:
        f = 1
        for (nama, chunk, cast, loc, target, lens, gerak, b,
             fase, utama) in SHOTS:
            n = max(12, int(round(float(bobot.get(nama, b)) * FPS)))
            hasil.append((nama, chunk, cast, loc, target, lens,
                          gerak, f, f + n - 1, fase, utama))
            f += n
        return hasil
    if slot:
        # bobot placeholder diskala slot chunk VO asli;
        # reaksi dibatasi 1,25-1,65 dtk, sisa ke shot utama
        for chunk in range(1, N_CHUNK + 1):
            grup = [x for x in SHOTS if x[1] == chunk]
            s0, s1 = slot[chunk]
            total_f = s1 - s0 + 1
            dur = {x[0]: x[7] for x in grup}
            skala = (total_f / FPS) / sum(dur.values())
            dur = {k: v * skala for k, v in dur.items()}
            for _ in range(8):
                sisa = total_f / FPS - sum(dur.values())
                bebas = [x[0] for x in grup if x[0] not in REAKSI]
                if abs(sisa) < 0.01 or not bebas:
                    break
                for k in bebas:
                    dur[k] += sisa / len(bebas)
                for x in grup:
                    if x[0] in REAKSI:
                        dur[x[0]] = max(1.25, min(1.65, dur[x[0]]))
            f = s0
            for i, (nama, ch, cast, loc, target, lens, gerak, b,
                    fase, utama) in enumerate(grup):
                if i == len(grup) - 1:
                    n = s1 - f + 1
                else:
                    n = max(24, int(round(dur[nama] * FPS)))
                hasil.append((nama, ch, cast, loc, target, lens,
                              gerak, f, f + n - 1, fase, utama))
                f += n
        return hasil
    skala = 105.0 / sum(x[7] for x in SHOTS)
    f = 1
    for (nama, chunk, cast, loc, target, lens, gerak, b,
         fase, utama) in SHOTS:
        n = max(24, int(round(b * skala * FPS)))
        hasil.append((nama, chunk, cast, loc, target, lens, gerak,
                      f, f + n - 1, fase, utama))
        f += n
    return hasil
TL = {x[0]: (x[7], x[8]) for x in timeline()}
TOTAL_FRAME = timeline()[-1][8]
TOTAL_DETIK = TOTAL_FRAME / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# ---------- lip-sync dialog envelope asli ----------
# Bu Wati baris 9+16, Pak Darto 3, cucu 4+13; narasi tertutup
DIALOG = {DARTO: [3], CUCU: [4, 13], WATI: [9, 16]}
CHUNK_AKTOR = {3: DARTO, 4: CUCU, 9: WATI, 13: CUCU, 16: WATI}
LIPSYNC_KEY = {"bu_wati": WATI, "wati": WATI, "pak_darto": DARTO,
               "darto": DARTO, "cucu": CUCU, "anak_ngaji1": CUCU}
LIPSYNC = {}
LIPSYNC_MODE = "placeholder-pulsa-dialog"
def _muat_lipsync():
    global LIPSYNC, LIPSYNC_MODE
    lj = os.path.join(BASE, "lipsync.json")
    if os.path.exists(lj):
        try:
            data = json.load(open(lj))
            LIPSYNC = {}
            for k, v in data.items():
                aktor = LIPSYNC_KEY.get(k, k)
                LIPSYNC.setdefault(aktor, []).extend(
                    (float(a), str(b)) for a, b in v)
            LIPSYNC_MODE = "lipsync.json"
            return
        except Exception as e:
            print("LIPSYNC_JSON_GAGAL", e, flush=True)
    mulai = {}
    if isinstance(TJ, dict) and isinstance(TJ.get("mulai_beat"), list):
        mulai = {i + 1: float(v) for i, v in enumerate(TJ["mulai_beat"])}
    if not mulai:
        return
    hasil = {}
    for chunk, aktor in CHUNK_AKTOR.items():
        berkas = os.path.join(BASE, "voice", f"chunk{chunk:02d}.wav")
        if chunk not in mulai or not os.path.exists(berkas):
            continue
        try:
            env = G.envelope_dari_wav(berkas, FPS)
        except Exception as e:
            print("ENVELOPE_GAGAL", berkas, e, flush=True)
            continue
        digit = "".join(str(min(9, int(round(v * 9)))) for v in env)
        hasil.setdefault(aktor, []).append((mulai[chunk], digit))
    if hasil:
        LIPSYNC = hasil
        LIPSYNC_MODE = "envelope-wav-voice"
_muat_lipsync()
print("LIPSYNC_MODE", LIPSYNC_MODE, flush=True)
def amp_lipsync(nama, tg):
    for mulai, digit in LIPSYNC.get(nama, ()):
        i = int((tg - mulai) * FPS)
        if 0 <= i < len(digit):
            return int(digit[i]) / 9.0
    if LIPSYNC:
        return 0.0
    for nama_shot, chunk, cast, *_ in SHOTS:
        if CHUNK_AKTOR.get(chunk) == nama and nama in cast:
            a, b = T(nama_shot), T(nama_shot, 1)
            if a <= tg < b:
                fasa = _fase(nama + nama_shot) * 6.28
                kata = 0.5 + 0.5 * math.sin(tg * 2 * math.pi * 0.9
                                            + fasa)
                if kata < 0.22:
                    return 0.0
                suku = abs(math.sin(tg * 2 * math.pi * 3.6
                                    + fasa)) ** 1.4
                return min(1.0, 0.18 + 0.82 * suku) * _ss(
                    (kata - 0.22) / 0.3)
    return 0.0

# ---------- staging per shot (persis still v3) ----------
def S(x, y, heading, seq, move=None, duduk=None, z=0.04):
    return (x, y, z, heading, seq, move, duduk)
GRUP_AKHIR = {
    WATI: S(4.75, 24.95, -56, "lambai"),
    CUCU: S(5.15, 26.20, -58, "tertawa"),
    DARTO: S(4.45, 27.45, -50, "lambai"),
    MIRA: S(3.82, 25.72, -62, "lambai"),
}
STAGE = {
 "01a_hook_ember_lingkaran_cu": {WATI: S(4.78, 25.30, -55, "tabur")},
 "01b_wati_jalan_bawa_ember": {
    WATI: S(4.90, 27.55, -4, "jalan_bawa", move=(-0.14, -2.18)),
    CUCU: S(4.35, 25.85, -62, "kaget")},
 "01c_wati_tabur_lingkaran": {
    WATI: S(4.78, 25.30, -55, "tabur"),
    CUCU: S(4.35, 25.85, -62, "kaget")},
 "02a_remuk_cangkang_ember_cu": {WATI: S(4.78, 25.30, -55, "remuk")},
 "02b_taburan_jatuh_lingkaran_cu": {WATI: S(4.78, 25.30, -55, "tabur")},
 "02c_lingkaran_putih_tanah_cu": {},
 "03a_darto_heran_dialog": {
    DARTO: S(4.02, 24.98, 78, "heran_darto"),
    WATI: S(5.05, 25.85, -68, "tenang")},
 "03b_darto_heran_cu": {DARTO: S(4.02, 24.98, 32, "heran_darto")},
 "03c_lingkaran_reaksi": {
    DARTO: S(4.02, 24.98, 78, "tunjuk_lingkaran"),
    WATI: S(5.05, 25.85, -68, "tenang")},
 "04a_cucu_telur_menetas": {
    CUCU: S(4.10, 24.95, -50, "cucu_telur"),
    WATI: S(4.98, 26.35, -58, "tertawa")},
 "04b_cucu_telur_cu": {CUCU: S(4.10, 24.95, -50, "cucu_telur")},
 "04c_wati_tertawa_reaksi": {WATI: S(4.98, 26.35, -58, "tertawa")},
 "05a_wati_senyum_cu": {WATI: S(5.02, 25.78, -62, "tenang")},
 "05b_wati_tunjuk_lingkaran": {
    WATI: S(5.02, 25.78, -68, "tunjuk_lingkaran"),
    CUCU: S(4.35, 25.85, -62, "kaget")},
 "05c_lingkaran_senja_cu": {},
 "06a_malam_senter_siput_wide": {
    WATI: S(4.88, 26.42, -70, "senter"),
    CUCU: S(4.12, 24.98, -60, "kaget")},
 "06b_siput_merayap_cu": {},
 "06c_slug_siput_mengincar": {},
 "07a_perut_sentuh_remuk_cu": {},
 "07b_siput_slug_berbalik_kabur": {},
 "07c_wati_cucu_reaksi_senter": {
    WATI: S(4.88, 26.42, -70, "senter"),
    CUCU: S(4.12, 24.98, -60, "tertawa")},
 "08a_lingkaran_pagar_pagi_cu": {},
 "08b_wati_tunjuk_pagar_berduri": {
    WATI: S(5.05, 25.85, -68, "tunjuk_lingkaran"),
    DARTO: S(4.02, 24.98, 78, "kagum_darto")},
 "08c_siput_di_luar_pagar": {},
 "09a_wati_jelaskan_dialog": {
    WATI: S(5.05, 25.85, -68, "dialog_wati"),
    DARTO: S(4.02, 24.98, 78, "kagum_darto")},
 "09b_wati_dialog_cu": {WATI: S(5.02, 25.78, -62, "dialog_wati")},
 "09c_darto_kagum_reaksi": {DARTO: S(4.02, 24.98, 32, "kagum_darto")},
 "10a_daun_utuh_hijau_cu": {WATI: S(5.05, 26.35, -62, "pegang_daun")},
 "10b_wati_pegang_daun_renyah": {
    WATI: S(5.05, 26.35, -62, "pegang_daun"),
    CUCU: S(4.35, 25.85, -62, "kaget")},
 "10c_bedeng_hijau_wide": {},
 "11a_mira_daun_bolong": {
    MIRA: S(4.02, 25.38, -48, "pegang_mira"),
    WATI: S(5.05, 26.35, -62, "pegang_daun")},
 "11b_mira_ikut_menabur_sore": {
    MIRA: S(5.00, 24.55, -6, "jalan_tabur", move=(0.18, -1.43)),
    WATI: S(4.45, 24.55, -54, "tenang")},
 "11c_ember_mira_tabur_cu": {MIRA: S(5.18, 23.12, -34, "tabur")},
 "12a_wati_panen_keranjang": {
    WATI: S(4.92, 25.12, -58, "panen"),
    CUCU: S(5.15, 26.35, -58, "tertawa"),
    MIRA: S(4.02, 26.18, -62, "kagum_mira")},
 "12b_daun_panen_utuh_cu": {WATI: S(4.95, 25.55, -60, "pegang_daun")},
 "12c_ikatan_sawi_keranjang_cu": {},
 "13a_cucu_daun_payung": {
    CUCU: S(5.05, 26.10, -58, "tertawa"),
    WATI: S(4.85, 25.00, -56, "tertawa")},
 "13b_cucu_tertawa_cu": {CUCU: S(5.05, 26.10, -58, "tertawa")},
 "13c_wati_tertawa_reaksi": {WATI: S(4.85, 25.00, -56, "tertawa")},
 "14a_hitung_ikatan_keranjang": {
    WATI: S(4.95, 25.35, -58, "hitung"),
    DARTO: S(4.30, 26.25, -44, "kaget")},
 "14b_darto_kaget_angka": {DARTO: S(4.30, 26.25, -44, "kaget")},
 "14c_ikatan_cu_sudut_lain": {},
 "15a_ember_cu_sudut_baru": {WATI: S(4.78, 25.30, -55, "remuk")},
 "15b_wati_angkat_cangkang": {WATI: S(4.78, 25.30, -55, "remuk")},
 "15c_lingkaran_tanah_cu": {},
 "16a_wati_tertawa_dialog": {
    WATI: S(5.02, 25.78, -62, "tertawa"),
    CUCU: S(4.30, 24.95, -56, "tertawa")},
 "16b_wati_tertawa_cu": {WATI: S(5.02, 25.78, -62, "tertawa")},
 "16c_mira_cucu_tertawa": {
    MIRA: S(3.95, 26.30, -62, "tertawa"),
    CUCU: S(4.55, 25.45, -56, "tertawa")},
 "17a_grup_bedeng_wide": dict(GRUP_AKHIR),
 "17b_siput_luar_daun_utuh": {},
 "17c_wati_senyum_cu": {WATI: S(4.95, 25.55, -60, "tenang")},
 "18a_grup_melambai_cta": dict(GRUP_AKHIR),
 "18b_keranjang_payung_foreground": {
    CUCU: S(5.05, 26.10, -58, "tertawa"),
    WATI: S(4.85, 25.00, -56, "lambai")},
 "18c_zoom_out_bedeng_lingkaran": dict(GRUP_AKHIR),
}

# ---------- aset cerita KT (permanen di dunia) ----------
def _obj(nama):
    return bpy.data.objects.get(nama)
BEDENG = _obj("KTClaudeSawi_RootBedeng")
BEDENG2 = _obj("KTClaudeSawiTetangga_RootBedeng")
RING = _obj("KTClaudeTelur_RootRing")
RING2 = _obj("KTClaudeTelurTetangga_RootRing")
EMBER_W = _obj("KTClaudeTelur_EmberWati")
EMBER_M = _obj("KTClaudeTelurTetangga_EmberMira")
TABUR_ROOT = _obj("KTClaudeTelurTabur_Root")
BESAR_ROOT = _obj("KTClaudeTelurBesar_Root")
CANGKANG_TANGAN = _obj("KTClaudeTelurTabur_CangkangTangan")
TELUR_TANGAN = _obj("KT_telur_tangan")
DAUN_BOLONG = _obj("KTClaudeSawiBolong_Root")
DAUN_UTUH = _obj("KTClaudeSawiUtuh_Root")
KERANJANG = _obj("KT_keranjang_panen")
IKATAN = [_obj(f"KTClaudeSawiIkat{i}_Root") for i in range(5)]
IKATAN_TANAH = _obj("KTClaudeSawiIkatTanah_Root")
PAYUNG = _obj("KT_daun_payung")
PAYUNG_TANAMAN = _obj("KTClaudeSawiPayung_Root")
SENTER = _obj("KT_senter")
KUNANG = _obj("KT_kunang")
DAUN_TERBANG = [_obj(f"KT_daun_terbang{i}") for i in range(5)]
SIPUT = {
    "hero": _obj("KTClaudeSiput_Merayap_Root"),
    "kabur": _obj("KTClaudeSiput_Kabur_Root"),
    "siput2": _obj("KTClaudeSiput2_Merayap_Root"),
    "siput3": _obj("KTClaudeSiput3_Merayap_Root"),
    "slug": _obj("KTClaudeSlug_Merayap_Root"),
    "slug2": _obj("KTClaudeSlug2_Merayap_Root"),
}
# yatim duplikat ember tabur/besar di origin (bukan anak root):
# sembunyikan permanen, kalau tidak ember melayang di (0,0)
for _o in bpy.data.objects:
    if _o.parent is None and _o.name.startswith(
            ("KTClaudeTelurTabur_", "KTClaudeTelurBesar_")) \
            and not _o.name.endswith(("_Root", "_CangkangTangan")):
        _o.hide_render = True
        _o.hide_viewport = True
_berkas_mat = bpy.data.materials.get("KT_BerkasSenter")
if _berkas_mat and _berkas_mat.use_nodes:
    _bs = [n for n in _berkas_mat.node_tree.nodes
           if n.type == 'BSDF_PRINCIPLED'][0]
    _bs.inputs["Alpha"].default_value = 0.16
    _bs.inputs["Emission Strength"].default_value = 0.6
print("ASET_KT bedeng=", bool(BEDENG), bool(BEDENG2),
      "ring=", bool(RING), bool(RING2),
      "ember=", bool(EMBER_W), bool(EMBER_M),
      "siput=", {k: bool(v) for k, v in SIPUT.items()},
      "keranjang=", bool(KERANJANG), "payung=", bool(PAYUNG),
      "senter=", bool(SENTER), "kunang=", bool(KUNANG),
      flush=True)

def _prop_tampil(root, on):
    if not root:
        return
    for o in [root] + list(root.children_recursive):
        _sembunyi(o, not on or bool(o.get("sembunyi_permanen")))
    # slug tanpa cangkang selalu
    if root in (SIPUT.get("slug"), SIPUT.get("slug2")):
        for o in root.children_recursive:
            if "Cangkang" in o.name:
                _sembunyi(o, True)

# butir remuk runtime: jatuh HANYA dari tangan penabur/meremuk
_m_butir = [mat_simple("KT_ButirRemukPutih", (0.97, 0.94, 0.88), 0.95),
            mat_simple("KT_ButirRemukKrem", (0.92, 0.84, 0.70), 0.95),
            mat_simple("KT_ButirRemukCoklat", (0.84, 0.66, 0.48), 0.95)]
BUTIR = []
_rng_b = random.Random(26)
for i in range(42):
    r = G.empty(f"kt_butir_remuk{i}", None, (0, 0, -5))
    G.add_mesh(f"kt_butir_remuk_mesh{i}", "sphere", r, (0, 0, 0),
               (0.020, 0.016, 0.008), material=_m_butir[i % 3])
    BUTIR.append((r, _rng_b.uniform(0, 1),
                  _rng_b.uniform(-0.06, 0.06),
                  _rng_b.uniform(-0.06, 0.06),
                  _rng_b.uniform(0.5, 1.0)))
BUTIR_SPAWN_JARAK = [None]

# lampu teras + titik senter (pola still malam)
lampu_teras = bpy.data.objects.new(
    "KT_LampuTerasAnim", bpy.data.lights.new("KT_LampuTerasAnim",
                                             'POINT'))
scene.collection.objects.link(lampu_teras)
lampu_teras.location = (4.6, 28.6, 2.1)
lampu_teras.data.energy = 0
lampu_teras.data.color = (1.0, 0.72, 0.42)
lampu_teras.data.shadow_soft_size = 0.4
lampu_senter = bpy.data.objects.new(
    "KT_LampuSenterAnim", bpy.data.lights.new("KT_LampuSenterAnim",
                                              'POINT'))
scene.collection.objects.link(lampu_senter)
lampu_senter.location = (5.4, 26.4, 1.1)
lampu_senter.data.energy = 0
lampu_senter.data.color = (1.0, 0.90, 0.68)
lampu_senter.data.shadow_soft_size = 0.25

# kunang: posisi dasar anak disimpan untuk gerak melayang
KUNANG_ANAK = []
if KUNANG:
    for i, o in enumerate(KUNANG.children_recursive):
        KUNANG_ANAK.append((o, tuple(o.location), i * 1.37))

# siput: bagian untuk gerak peristaltik/tentakel/jejak
SIPUT_BAGIAN = {}
for _k, _r in SIPUT.items():
    if not _r:
        continue
    SIPUT_BAGIAN[_k] = {
        "root": _r,
        "badan": [o for o in _r.children_recursive
                  if o.name.endswith("_Badan")],
        "cangkang": [o for o in _r.children_recursive
                     if o.name.endswith("_Cangkang")],
        "mata": [o for o in _r.children_recursive
                 if "_Mata_" in o.name],
        "jejak": [o for o in _r.children_recursive
                  if o.name.endswith("_JejakLendir")],
    }
SIPUT_POS = {}
MATA_GERAK = {"min": 9.9, "maks": -9.9}

def _siput_taruh(kunci, x, y, rotz_deg, tg, kecepatan=1.0,
                 recoil=0.0):
    """Kepala lokal +X. Badan peristaltik (skala x/z berlawanan
    fase, kaki menempel z=0), tentakel mata bob+ayun, jejak
    lendir memanjang-memendek di belakang, cangkang TIDAK
    digeser relatif badan (duduk menyatu mantel)."""
    b = SIPUT_BAGIAN.get(kunci)
    if not b:
        return
    r = b["root"]
    fase = tg * 2 * math.pi * 0.9 * kecepatan + _fase(kunci) * 6.28
    r.location = (x, y, 0.0)
    r.rotation_euler = (0, 0, math.radians(rotz_deg)
                        + 0.03 * math.sin(fase * 0.5))
    sx = 1.0 + 0.045 * math.sin(fase)
    sz = 1.0 - 0.035 * math.sin(fase)
    for o in b["badan"]:
        o.scale = (sx, 1.0 + 0.02 * math.cos(fase), sz)
    for i, o in enumerate(b["mata"]):
        # recoil: tentakel menarik masuk saat perut kena remuk
        o.location = (-0.012 * recoil
                      + 0.006 * math.sin(fase * 0.7 + i * 2.1),
                      0.008 * math.sin(fase * 0.55 + i * 3.4),
                      0.010 * math.sin(fase * 0.8 + i * 1.7)
                      - 0.014 * recoil)
        MATA_GERAK["min"] = min(MATA_GERAK["min"], o.location.z)
        MATA_GERAK["maks"] = max(MATA_GERAK["maks"], o.location.z)
    for o in b["jejak"]:
        o.scale = (1.0 + 0.06 * math.sin(fase * 0.5), 1.0, 1.0)
    _prop_tampil(r, True)
    SIPUT_POS[kunci] = (x, y, rotz_deg)

def siput_update(nama, chunk, u, tg):
    # bawaan siang: siput kecil di tepi bedeng merayap pelan
    _siput_taruh("siput2", 5.02 + 0.05 * math.sin(tg * 0.11),
                 27.30, 100 + 8 * math.sin(tg * 0.2), tg, 0.5)
    _siput_taruh("siput3", 5.05 + 0.04 * math.sin(tg * 0.09 + 2),
                 24.55, -95 + 8 * math.sin(tg * 0.17), tg, 0.5)
    for kunci in ("hero", "kabur", "slug", "slug2"):
        if SIPUT.get(kunci):
            _prop_tampil(SIPUT[kunci], False)
    if chunk == 6:
        # merayap keluar mengincar daun: barat -> ring barat
        k = _halus5(u)
        if nama == "06a_malam_senter_siput_wide":
            hx = _lerp(4.42, 4.72, k)
        elif nama == "06b_siput_merayap_cu":
            hx = _lerp(4.72, 4.94, k)
        else:
            hx = _lerp(4.94, 5.00, k)
        _siput_taruh("hero", hx, 25.55, 0, tg, 1.0)
        _siput_taruh("slug", _lerp(4.58, 4.96, k), 26.28, 4, tg, 1.1)
        _siput_taruh("slug2", _lerp(4.70, 5.00, k), 24.98, -4, tg, 1.0)
        _siput_taruh("siput2", _lerp(4.66, 4.88, k), 26.85, 6, tg, 0.9)
        _siput_taruh("siput3", _lerp(4.72, 4.94, k), 24.48, -6, tg, 0.9)
    elif chunk == 7:
        if nama == "07a_perut_sentuh_remuk_cu":
            if u < 0.42:
                # perut menyentuh remukan tajam di ring barat
                k = _halus5(u / 0.42)
                _siput_taruh("hero", _lerp(5.00, 5.06, k), 25.55, 0,
                             tg, 0.7, recoil=_ss((u - 0.25) / 0.17))
                _siput_taruh("slug", _lerp(4.96, 5.02, k), 26.28, 4,
                             tg, 0.8, recoil=_ss((u - 0.3) / 0.12))
            else:
                # berbalik: pose kabur, kepala menoleh menjauh
                k = _halus5((u - 0.42) / 0.58)
                _siput_taruh("kabur", _lerp(5.06, 4.88, k),
                             _lerp(25.60, 25.48, k),
                             _lerp(35, 168, k), tg, 1.6)
                _siput_taruh("slug", _lerp(5.02, 4.86, k), 26.28,
                             _lerp(4, 172, k), tg, 1.7)
        elif nama == "07b_siput_slug_berbalik_kabur":
            k = _halus5(u)
            _siput_taruh("kabur", _lerp(4.88, 4.38, k),
                         _lerp(25.48, 25.22, k), _lerp(168, 192, k),
                         tg, 1.9)
            _siput_taruh("slug", _lerp(4.86, 4.42, k),
                         _lerp(26.28, 26.05, k), _lerp(172, 198, k),
                         tg, 2.0)
            _siput_taruh("slug2", _lerp(4.94, 4.55, k), 24.92,
                         _lerp(-4, 185, k), tg, 1.8)
        else:
            _siput_taruh("kabur", 4.38, 25.22, 192, tg, 1.2)
            _siput_taruh("slug", 4.42, 26.05, 198, tg, 1.2)
    elif nama in ("08c_siput_di_luar_pagar",
                  "17b_siput_luar_daun_utuh"):
        # siang: siput di luar pagar, merayap menjauh pelan
        k = _halus5(u)
        _siput_taruh("hero", _lerp(4.78, 4.62, k), 25.48, 178, tg, 0.8)
        _siput_taruh("slug", _lerp(4.82, 4.68, k), 26.12, 186, tg, 0.9)
    elif chunk >= 12:
        _siput_taruh("siput2", 5.05, 24.42, 128, tg, 0.5)

HAND_POS = {}
def _jalan_pose(r, s, tg, bawa=None):
    """Kaki bergantian terangkat-menapak, fase dari jarak s:
    siklus langkah 0,50 m -> pada 1 m/dtk = +-2 langkah/dtk,
    lutut menekuk saat mengayun, lengan berlawanan (kecuali
    membawa ember: kiri lurus menggenggam gagang)."""
    _pose_berdiri(r); d = _parts(r)
    langkah = 0.50
    ph = math.pi * s / langkah
    fase, kos = math.sin(ph), math.cos(ph)
    amp = 34
    d["kaki_kiri"].rotation_euler = (math.radians(-amp * fase), 0, 0)
    d["kaki_kanan"].rotation_euler = (math.radians(amp * fase), 0, 0)
    for k, phk in (("lutut_kiri", ph), ("lutut_kanan", ph + math.pi)):
        if k in d:
            d[k].rotation_euler = (math.radians(
                38 * max(0.0, math.cos(phk))), 0, 0)
    if bawa == "ember":
        d["lengan_kiri"].rotation_euler = (math.radians(-58),
                                           math.radians(20), 0)
        d["lengan_kanan"].rotation_euler = (
            math.radians(-28 * fase), math.radians(-13), 0)
    else:
        d["lengan_kiri"].rotation_euler = (
            math.radians(28 * fase), math.radians(13), 0)
        d["lengan_kanan"].rotation_euler = (
            math.radians(-28 * fase), math.radians(-13), 0)
    for k in ("siku_kiri", "siku_kanan"):
        if k in d:
            d[k].rotation_euler = (math.radians(-12 - 4 * fase), 0, 0)
    d["badan"].location = (0, 0, 0.55 + 0.018 * abs(kos) - 0.008)
    d["badan"].rotation_euler = (math.radians(7), 0,
                                 math.radians(3.5 * fase))
    d["kepala"].rotation_euler = (
        math.radians(-4 + 3 * math.sin(ph - 0.7)), 0,
        math.radians(-4.5 * fase))
    _set_expr(r, "senyum")
    terapkan_alis(r, "senyum", "biasa", tg)
    return ph

# IK tangan menggenggam gagang ember / cangkang / senter:
# grid-search sekali per aktor/target, di-cache (pola Warto).
_IK_CACHE = {}
def _tangan_ke_cache(r, side, target):
    _bd = _parts(r)["badan"]
    kunci = (r.name, side, target, tuple(round(v, 2)
             for v in r.location), round(r.rotation_euler.z, 3),
             tuple(round(v, 2) for v in _bd.location),
             tuple(round(v, 2) for v in _bd.rotation_euler))
    if kunci in _IK_CACHE:
        return _IK_CACHE[kunci]
    d = _parts(r); arm = d["lengan_" + side]; elb = d["siku_" + side]
    elb.rotation_euler = (math.radians(-12), 0, 0)
    hand = [cc for cc in elb.children
            if cc.name.split('.')[0] == "tangan"][0]
    tgt = Vector(target); best = None
    y_range = range(0, 111, 8) if side == "kiri" else range(-110, 1, 8)
    for x in range(-120, 36, 8):
        for y in y_range:
            arm.rotation_euler = (math.radians(x), math.radians(y), 0)
            bpy.context.view_layer.update()
            dist = (hand.matrix_world.translation - tgt).length
            if best is None or dist < best[0]:
                best = (dist, x, y)
    _, bx, by = best
    for step in (2.0, 0.5, 0.1):
        improved = True
        while improved:
            improved = False
            for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step)):
                arm.rotation_euler = (math.radians(bx + dx),
                                      math.radians(by + dy), 0)
                bpy.context.view_layer.update()
                dist = (hand.matrix_world.translation - tgt).length
                if dist < best[0] - 1e-6:
                    best = (dist, bx + dx, by + dy)
                    bx, by = bx + dx, by + dy; improved = True
    _IK_CACHE[kunci] = (bx, by, best[0])
    print("IK_TANGAN", r.name, side, "jarak", round(best[0], 4),
          flush=True)
    return _IK_CACHE[kunci]

# puncak lengkung gagang ember (mesh Ember z maks 0,361)
GRIP_EMBER = {
    WATI: (4.62, 25.14, 0.34),
    MIRA: (4.94, 22.96, 0.34),
}
EMBER_POS = {WATI: (4.62, 25.14, 0.0), MIRA: (4.94, 22.96, 0.0)}
def _grip_tabur_override(r, nama_aktor, nama_shot, tg, remuk=False):
    """Tangan kiri IK genggam gagang ember, tangan kanan
    menyapu menabur (Mira tetap di luar kerucut jilbab_dada)
    atau meremuk cangkang di atas ember (IK kanan)."""
    target = GRIP_EMBER.get(nama_aktor)
    if not target:
        return
    d = _parts(r)
    d["badan"].location.z = 0.40 + 0.008 * math.sin(tg * 2.4)
    for _lk in ("lutut_kiri", "lutut_kanan"):
        if _lk in d:
            d[_lk].rotation_euler = (math.radians(28), 0, 0)
    for _kk in ("kaki_kiri", "kaki_kanan"):
        d[_kk].rotation_euler = (math.radians(-16), 0, 0)
    d["badan"].rotation_euler = (
        math.radians(-14 + 1.5 * math.sin(tg * 2.4)), 0, 0)
    d["kepala"].rotation_euler = (math.radians(-8), 0,
                                  math.radians(-12))
    amp = 0.45 if nama_aktor == MIRA else 1.0
    bx, by, _dist = _tangan_ke_cache(r, "kiri", target)
    if nama_aktor == MIRA:
        by += 2.0
    d["lengan_kiri"].rotation_euler = (
        math.radians(bx + amp * 1.6 * math.sin(tg * 2.4)),
        math.radians(by + amp * 1.2 * math.cos(tg * 2.4)), 0)
    if "siku_kiri" in d:
        d["siku_kiri"].rotation_euler = (
            math.radians(-12 - 2 * math.sin(tg * 2.4)), 0, 0)
    if remuk:
        # tangan kanan menggenggam cangkang di atas ember,
        # remas berulang (cangkang mengikuti tangan di props)
        ex, ey, _ez = EMBER_POS[nama_aktor]
        rx, ry, _rd = _tangan_ke_cache(r, "kanan",
                                       (ex, ey, 0.74))
        remas = math.sin(tg * 2 * math.pi * 1.1)
        d["lengan_kanan"].rotation_euler = (
            math.radians(rx + 3.0 * remas),
            math.radians(ry + 2.0 * math.cos(tg * 2 * math.pi * 1.1)),
            0)
        if "siku_kanan" in d:
            d["siku_kanan"].rotation_euler = (
                math.radians(-14 - 3 * remas), 0, 0)
    else:
        sapu = math.sin(tg * 2 * math.pi * 0.85)
        y_sapu = (-56 + 8 * math.cos(tg * 2 * math.pi * 0.85)
                  if nama_aktor == MIRA else
                  -28 + 26 * math.cos(tg * 2 * math.pi * 0.85))
        x_sapu = (-38 + 12 * sapu if nama_aktor == MIRA
                  else -72 + 20 * sapu)
        d["lengan_kanan"].rotation_euler = (
            math.radians(x_sapu), math.radians(y_sapu), 0)
        if "siku_kanan" in d:
            d["siku_kanan"].rotation_euler = (
                math.radians(-12 - 3 * sapu), 0, 0)
    d["badan"].location.z += 0.006 * math.sin(tg * 2.4)

def _senter_override(r, tg):
    """Tangan kanan IK ke titik genggam senter di timur Wati
    (mengarah bedeng), sapuan kecil; senter mengikuti tangan."""
    d = _parts(r)
    bx, by, _dist = _tangan_ke_cache(r, "kanan", (5.52, 26.42, 1.02))
    d["lengan_kanan"].rotation_euler = (
        math.radians(bx + 2.5 * math.sin(tg * 1.6)),
        math.radians(by + 3.0 * math.cos(tg * 1.3)), 0)
    if "siku_kanan" in d:
        d["siku_kanan"].rotation_euler = (math.radians(-12), 0, 0)

def manusia_update(nama, cast, u, t, tg):
    stage = STAGE.get(nama, {})
    pos_aktor = {}
    for n in cast:
        if n not in AM:
            continue
        r = AM[n]
        if n in stage:
            x, y, z, heading, seq, move, duduk = stage[n]
        else:
            (x, y, z), rot0, _sk = AM_BASE[n]
            heading = math.degrees(rot0[2])
            seq, move, duduk = "diam", None, None
        ue = 0.12 * u + 0.88 * _halus5(u)
        if seq == "jalan_tabur":
            ue = _halus5(min(1.0, u / 0.42))
        r.scale = AM_BASE[n][2]
        if move:
            x += move[0] * ue; y += move[1] * ue
            if seq.startswith("jalan") and seq != "jalan_tabur":
                heading = math.degrees(math.atan2(move[0], -move[1]))
        r.location = (x, y, z)
        r.rotation_euler = (0, 0, math.radians(heading))
        pos_aktor[n] = ((x, y, z), heading)
        t_aktor = t + (_fase(n) * 0.73 if seq in (
            "tertawa", "sorak", "tepuk", "diam", "angguk", "paham",
            "tenang", "lambai") else 0.0) \
            if n in stage else t + _fase(n) * 1.37
        if seq == "jalan_bawa":
            dist = math.hypot(move[0], move[1]) if move else 0
            _jalan_pose(r, dist * ue, tg, bawa="ember")
        elif seq == "jalan_tabur":
            if u < 0.42:
                dist = math.hypot(move[0], move[1]) if move else 0
                _jalan_pose(r, dist * ue, tg)
                # berputar menghadap ember/bedeng sesudah jalan
                r.rotation_euler = (0, 0, math.radians(
                    _lerp(heading, -34, _halus5(u / 0.42))))
            else:
                r.rotation_euler = (0, 0, math.radians(-34))
                terapkan_pose(r, "tabur", t_aktor, tg)
                _grip_tabur_override(r, n, nama, tg)
        elif seq.startswith("jalan"):
            dist = math.hypot(move[0], move[1]) if move else 0
            _jalan_pose(r, dist * ue, tg)
        else:
            terapkan_pose(r, seq, t_aktor, tg, duduk_tinggi=duduk)
            if seq == "tabur":
                _grip_tabur_override(r, n, nama, tg)
            elif seq == "remuk":
                _grip_tabur_override(r, n, nama, tg, remuk=True)
            elif seq == "senter":
                _senter_override(r, tg)
        if seq in ("tabur", "remuk", "jalan_bawa", "jalan_tabur",
                   "senter", "pegang_daun", "pegang_mira",
                   "cucu_telur", "tertawa"):
            bpy.context.view_layer.update()
        d = _parts(r)
        HAND_POS[n] = {}
        for side in ("kiri", "kanan"):
            elb = d.get("siku_" + side)
            if elb:
                hand = [cc for cc in elb.children
                        if cc.name.split('.')[0] == "tangan"]
                if hand:
                    HAND_POS[n][side] = tuple(
                        hand[0].matrix_world.translation)
    for o in GIGI:
        _sembunyi(o, True)
    return pos_aktor

def props_update(nama, chunk, u, tg, frame):
    stage = STAGE.get(nama, {})
    seq_aktor = {n: stage[n][4] for n in stage}
    # bedeng + lingkaran selalu (aset tetap dunia)
    for root, pos in ((BEDENG, (6.3, 25.9, 0)),
                      (BEDENG2, (6.45, 22.9, 0)),
                      (RING, (6.3, 25.9, 0)),
                      (RING2, (6.45, 22.9, 0))):
        if root:
            root.location = pos
            _prop_tampil(root, True)
    _prop_tampil(TABUR_ROOT, False)  # diganti butir dari tangan
    # remuk besar tanah hanya close-up siput kabur
    if BESAR_ROOT:
        BESAR_ROOT.location = (5.38, 25.62, 0)
        _prop_tampil(BESAR_ROOT, nama in (
            "07a_perut_sentuh_remuk_cu",
            "07b_siput_slug_berbalik_kabur"))
    # ember Wati: jalan mengikuti tangan, tabur/remuk di tanah
    # barat bedeng tergenggam gagang, malam disembunyikan
    if EMBER_W:
        if nama == "01b_wati_jalan_bawa_ember" and WATI in HAND_POS:
            hx, hy, hz = HAND_POS[WATI]["kiri"]
            EMBER_W.location = (hx, hy, max(0.02, hz - 0.34))
            EMBER_W.rotation_euler = (0, 0, math.radians(
                6 * math.sin(tg * 2 * math.pi * 1.0)))
        elif chunk in (1, 2, 15):
            EMBER_W.location = EMBER_POS[WATI]
            EMBER_W.rotation_euler = (0, 0, 0)
        elif chunk in (16, 17, 18):
            EMBER_W.location = (4.35, 24.60, 0)
            EMBER_W.rotation_euler = (0, 0, 0)
        else:
            EMBER_W.location = (3.95, 24.15, 0)
            EMBER_W.rotation_euler = (0, 0, 0)
        _prop_tampil(EMBER_W, chunk not in (6, 7))
    if EMBER_M:
        EMBER_M.location = EMBER_POS[MIRA]
        EMBER_M.rotation_euler = (0, 0, 0)
        _prop_tampil(EMBER_M, chunk >= 11)
    # cangkang di tangan kanan Wati saat meremuk
    if CANGKANG_TANGAN:
        on = seq_aktor.get(WATI) == "remuk" and WATI in HAND_POS
        if on:
            hx, hy, hz = HAND_POS[WATI]["kanan"]
            CANGKANG_TANGAN.location = (hx, hy, hz - 0.10)
            CANGKANG_TANGAN.rotation_euler = (
                math.radians(-38 + 8 * math.sin(tg * 2 * math.pi * 1.1)),
                0, math.radians(-18))
        _prop_tampil(CANGKANG_TANGAN, on)
    # telur utuh digenggam cucu chunk 4
    if TELUR_TANGAN:
        on = chunk == 4 and CUCU in HAND_POS
        if on:
            hx, hy, hz = HAND_POS[CUCU]["kanan"]
            TELUR_TANGAN.location = (hx, hy, hz - 0.10)
            TELUR_TANGAN.rotation_euler = (
                0, 0, math.radians(10 * math.sin(tg * 1.8)))
        _prop_tampil(TELUR_TANGAN, on)
    # daun bolong (Mira) vs utuh (Wati) mengikuti tangan kanan
    for root, aktor, on in (
            (DAUN_BOLONG, MIRA, nama == "11a_mira_daun_bolong"),
            (DAUN_UTUH, WATI, nama in (
                "10a_daun_utuh_hijau_cu", "10b_wati_pegang_daun_renyah",
                "11a_mira_daun_bolong", "12b_daun_panen_utuh_cu"))):
        if root:
            if on and aktor in HAND_POS:
                hx, hy, hz = HAND_POS[aktor]["kanan"]
                root.location = (hx, hy, hz - 0.55)
                root.scale = (1.7, 1.7, 1.7)
                root.rotation_euler = (
                    math.radians(-38 + 5 * math.sin(tg * 1.7)),
                    0, math.radians(
                        (25 if aktor == WATI else -25)
                        + 6 * math.sin(tg * 1.3)))
            _prop_tampil(root, on)
    # keranjang + ikatan panen chunk >=12
    panen_on = chunk >= 12
    if KERANJANG:
        KERANJANG.location = (4.50, 24.50, 0)
        _prop_tampil(KERANJANG, panen_on)
    for i, root in enumerate(IKATAN):
        if root:
            off = ((0, 0), (0.16, 0.10), (-0.15, 0.09),
                   (0.10, -0.15), (-0.12, -0.13))[i]
            denyut = 1.0 + (0.10 * max(0.0, math.sin(
                tg * 2.4 - i * 1.05)) ** 6 if chunk == 14 else 0.0)
            root.location = (4.50 + off[0], 24.50 + off[1], 0.28)
            root.scale = (0.85 * denyut,) * 3
            root.rotation_euler = (0, 0, math.radians(
                4 * math.sin(tg * 1.5 + i)))
            _prop_tampil(root, panen_on)
    if IKATAN_TANAH:
        IKATAN_TANAH.location = (4.15, 26.75, 0)
        IKATAN_TANAH.rotation_euler = (0, 0, math.radians(
            3 * math.sin(tg * 1.4)))
        _prop_tampil(IKATAN_TANAH, True)
    # daun payung cucu: tangkai di tangan kanan, tanaman di atas
    payung_on = nama in ("13a_cucu_daun_payung", "13b_cucu_tertawa_cu",
                         "18a_grup_melambai_cta",
                         "18b_keranjang_payung_foreground",
                         "18c_zoom_out_bedeng_lingkaran",
                         "17a_grup_bedeng_wide")
    if PAYUNG and PAYUNG_TANAMAN:
        if payung_on and CUCU in HAND_POS:
            hx, hy, hz = HAND_POS[CUCU]["kanan"]
            goyang = 6 * math.sin(tg * 1.9)
            PAYUNG.location = (hx, hy, hz - 0.05)
            PAYUNG.rotation_euler = (math.radians(10 + goyang), 0,
                                     math.radians(-24))
            PAYUNG_TANAMAN.location = (hx, hy, hz + 0.64)
            PAYUNG_TANAMAN.scale = (2.3, 2.3, 1.5)
            PAYUNG_TANAMAN.rotation_euler = (
                math.radians(goyang * 0.6), 0,
                math.radians(5 * math.sin(tg * 1.5)))
        _prop_tampil(PAYUNG, payung_on)
        _prop_tampil(PAYUNG_TANAMAN, payung_on)
    # senter tergenggam tangan kanan Wati malam, berkas ke bedeng
    senter_on = chunk in (6, 7) and WATI in HAND_POS \
        and seq_aktor.get(WATI) == "senter"
    if SENTER:
        if senter_on:
            hx, hy, hz = HAND_POS[WATI]["kanan"]
            SENTER.location = (hx, hy, hz)
            SENTER.rotation_euler = (
                math.radians(4 * math.sin(tg * 1.6)), 0,
                math.radians(-90 + 9 * math.sin(tg * 1.3)))
            lampu_senter.location = (hx + 0.25, hy, hz)
        _prop_tampil(SENTER, senter_on)
    # kunang-kunang malam melayang berkedip gerak
    if KUNANG:
        malam_on = chunk in (6, 7)
        KUNANG.location = (5.3, 25.9, 0)
        for o, loc0, fasa in KUNANG_ANAK:
            o.location = (loc0[0] + 0.22 * math.sin(tg * 0.7 + fasa),
                          loc0[1] + 0.22 * math.cos(tg * 0.55 + fasa),
                          loc0[2] + 0.14 * math.sin(tg * 0.9 + fasa * 2))
        _prop_tampil(KUNANG, malam_on)
    # butir remuk jatuh dari tangan penabur/meremuk saja
    penabur = None
    for aktor in (WATI, MIRA):
        if seq_aktor.get(aktor) in ("tabur", "remuk") \
                or (nama == "11b_mira_ikut_menabur_sore"
                    and aktor == MIRA and u >= 0.42):
            penabur = aktor
    spawn = None
    if penabur and penabur in HAND_POS:
        spawn = HAND_POS[penabur]["kanan"]
    jarak_spawn = []
    for r, fase, dx, dy, spd in BUTIR:
        if not spawn:
            _prop_tampil(r, False)
            continue
        cyc = (tg * 1.35 * spd + fase) % 1.0
        # jatuh dari tangan ke tanah/ember, menyebar ke ring timur
        tujuan_z = 0.36 if seq_aktor.get(penabur) == "remuk" else 0.03
        r.location = (spawn[0] + dx + 0.30 * cyc,
                      spawn[1] + dy + 0.08 * cyc,
                      spawn[2] - cyc * cyc * (spawn[2] - tujuan_z))
        r.rotation_euler = (tg * 3 + fase * 9, tg * 2.2, fase * 6)
        _prop_tampil(r, True)
        if cyc < 0.08:
            jarak_spawn.append((Vector(r.location)
                                - Vector(spawn)).length)
    if jarak_spawn:
        BUTIR_SPAWN_JARAK[0] = max(jarak_spawn)
    # daun terbang elemen hidup tertiup angin
    for i, d in enumerate(DAUN_TERBANG):
        if not d:
            continue
        span = 7.0
        d.location = (0.8 + ((tg * 0.65 + i * 1.63) % span),
                      27.6 - (i % 3) * 1.4
                      + 0.30 * math.sin(tg * 0.9 + i * 2.1),
                      2.0 + (i % 3) * 0.55
                      + 0.28 * math.sin(tg * 1.7 + i * 1.7))
        d.rotation_euler = (tg * (1.2 + i * 0.23),
                            tg * (0.9 + i * 0.17), i * 1.1)
        _prop_tampil(d, True)
    siput_update(nama, chunk, u, tg)

# ---------- cahaya pagi -> sore -> malam -> pagi ----------
# p: 0 pagi, 0,55 sore, 1 malam
_CAHAYA = [
    (0.0, (-0.55, 0.42, -0.72), 5.2, (1.0, 0.84, 0.60),
     (0.99, 0.80, 0.55), (0.55, 0.75, 1.0), (0.20, 0.47, 0.96),
     1.10, 0.0, 0, 0),
    (0.55, (0.82, 0.30, -0.30), 4.4, (1.0, 0.62, 0.34),
     (0.98, 0.58, 0.30), (0.62, 0.58, 0.92), (0.24, 0.36, 0.82),
     0.95, -0.08, 0, 0),
    (1.0, (-0.55, 0.42, -0.72), 0.35, (0.55, 0.68, 1.0),
     (0.10, 0.14, 0.30), (0.05, 0.09, 0.24), (0.02, 0.04, 0.13),
     0.50, -0.05, 34, 17),
]
def cahaya_update(p, tg):
    p = max(0.0, min(1.0, p))
    a, b = (_CAHAYA[0], _CAHAYA[1]) if p <= 0.55 \
        else (_CAHAYA[1], _CAHAYA[2])
    k = _ss((p - a[0]) / (b[0] - a[0]))
    if SUN:
        arah = Vector(_lerp3(a[1], b[1], k)).normalized()
        SUN.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
        SUN.data.energy = _lerp(a[2], b[2], k)
        SUN.data.color = _lerp3(a[3], b[3], k)
    _ramp.color_ramp.elements[0].color = (*_lerp3(a[4], b[4], k), 1)
    _mid.color = (*_lerp3(a[5], b[5], k), 1)
    _ramp.color_ramp.elements[1].color = (*_lerp3(a[6], b[6], k), 1)
    _bg.inputs[1].default_value = _lerp(a[7], b[7], k)
    scene.view_settings.exposure = _lerp(a[8], b[8], k)
    lampu_teras.data.energy = _lerp(a[9], b[9], k)
    lampu_senter.data.energy = _lerp(a[10], b[10], k) \
        * (1.0 + 0.06 * math.sin(tg * 7.0))
    return p

# elemen hidup: rumput/bunga dekat bedeng, awan, burung jauh
GOYANG = []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(("grass", "flower")):
        p0 = o.matrix_world.translation
        if -4 < p0.x < 14 and 18 < p0.y < 34:
            GOYANG.append((o, tuple(o.rotation_euler)))
GOYANG = GOYANG[:160]
print("GOYANG rumput/bunga bedeng", len(GOYANG), flush=True)
def hidup(tg):
    for idx, (o, base) in enumerate(GOYANG):
        fase = idx * 2.39996
        hembus = 0.65 + 0.35 * math.sin(tg * 0.45 + fase * 0.13)
        g = (math.sin(tg * 1.35 + fase) * 0.016
             + math.sin(tg * 2.6 + fase * 1.7) * 0.006) * hembus
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7,
                            base[2] + g * 0.35)
    for r, x0 in AWAN:
        r.location.x = -40 + ((x0 + 40 + tg * 0.35) % 95)
    for r, sayap, fasa in BURUNG:
        ang = tg * 0.055 + fasa
        cx, cy = 6 + 15 * math.cos(ang), 42 + 9 * math.sin(ang)
        r.location = (cx, cy, 15.5 + 1.6 * math.sin(tg * 0.4 + fasa))
        r.rotation_euler = (0, 0, -ang)
        kepak = math.sin(tg * 7.0 + fasa * 3)
        for j, s_ in enumerate(sayap):
            s_.rotation_euler = (0, math.radians(
                (28 * kepak) * (1 if j else -1)), 0)

def kamera_anim(gerak, u, loc, target, lens):
    e = 0.15 * u + 0.85 * _halus5(u)
    dpos, dtgt, dlens = gerak
    pos = Vector(loc) + Vector(dpos) * e
    tgt = Vector(target) + Vector(dtgt) * e
    cam.location = pos
    cam.data.lens = lens + dlens * e
    cam.rotation_euler = (tgt - pos).to_track_quat(
        '-Z', 'Y').to_euler()
    return pos, tgt

_KHUSUS = ("AM_", "KT_", "KTClaude", "kt_", "DS_", "WL_", "PJ_",
           "HANTU_", "BL_", "Kamera")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    _cols = {c.name for c in _o.users_collection}
    if _khusus or "Aset_Wati_KulitTelur" in _cols:
        if _o.name.startswith(("DS_", "WL_", "PJ_", "HANTU_", "BL_")) \
                or _o.name.split('.')[0] == "gigi":
            _CULL.append((_o, None, True, True))
    elif _o.type == 'MESH':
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
            _sembunyi(o, hide_awal or (pos - tgt).length > 55)
_LIPSYNC_CACHE = {}
def set_lipsync_cache(nama, amp):
    if nama not in _LIPSYNC_CACHE:
        root = AM[nama]
        mulut = lidah = None
        statis = []
        for c in root.children_recursive:
            nm = c.name.split('.')[0]
            if nm == "mulut_lipsync":
                mulut = c
            elif nm == "lidah_lipsync":
                lidah = c
            elif nm.startswith("mulut_"):
                grup = c.parent.name.split('.')[0] if c.parent else ""
                statis.append((c, grup))
        _LIPSYNC_CACHE[nama] = (mulut, lidah, statis)
    mulut, lidah, statis = _LIPSYNC_CACHE[nama]
    if mulut is None:
        return
    wajah_aktif = None
    for expr, grup in WAJAH[nama].items():
        if grup and not grup[0].hide_render:
            wajah_aktif = expr
            break
    amp = max(0.0, min(1.0, float(amp or 0.0)))
    if wajah_aktif in ("tertawa", "menangis"):
        amp = 0.0
    aktif = amp > 0.07
    mulut.hide_render = mulut.hide_viewport = not aktif
    if aktif:
        mulut.scale = (0.078 - 0.018 * amp, 0.085, 0.012 + 0.058 * amp)
        mulut.location = (0, -0.305, -0.145 - 0.010 * amp)
    if lidah is not None:
        lidah.hide_render = lidah.hide_viewport = \
            not (aktif and amp > 0.35)
        if aktif:
            lidah.scale = (0.040 + 0.012 * amp, 0.040,
                           0.008 + 0.014 * amp)
            lidah.location = (0, -0.345, -0.168 - 0.018 * amp)
    for c, grup in statis:
        tampil_statis = (not aktif) and grup == "wajah_" + str(wajah_aktif)
        c.hide_render = c.hide_viewport = not tampil_statis


def siapkan(f, tl, aktif=[None], frame_set=True):
    nama, chunk, cast, loc, target, lens, gerak, s0, s1, fase, \
        utama = next(x for x in tl if x[7] <= f <= x[8])
    if frame_set:
        scene.frame_set(f)
    if nama != aktif[0]:
        aktif[0] = nama; culling(target)
        print("SHOT", nama, s0, s1, flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS
    tg = f / FPS
    hanya(cast)
    p_cahaya = _lerp(fase[0], fase[1], _halus5(u))
    cahaya_update(p_cahaya, tg)
    pos_aktor = manusia_update(nama, cast, u, t, tg)
    props_update(nama, chunk, u, tg, f)
    for n in cast:
        if n in AM:
            set_lipsync_cache(n, amp_lipsync(n, tg)
                              if n in DIALOG else 0.0)
    hidup(tg)
    pos, tgt = kamera_anim(gerak, u, loc, target, lens)
    # rumput/bunga tepat di depan lensa menutup frame: sembunyikan
    for _o, _base in GOYANG:
        _p = _o.matrix_world.translation
        if (_p.x - pos.x) ** 2 + (_p.y - pos.y) ** 2 < 1.44:
            _sembunyi(_o, True)
    return nama, chunk, cast, pos, tgt, utama, p_cahaya, u

def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][8]
    print("TOTAL_FRAME", total, "TIMELINE",
          "final" if (_bobot_final() or _slot_chunk())
          else "placeholder-naskah",
          "LIPSYNC_MODE", LIPSYNC_MODE, flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        nama = siapkan(f, tl, aktif)[0]
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

UTAMA_OBJEK = {
    "ember": (Vector((4.62, 25.14, 0.0)), 0.72, 0.30),
    "ember_mira": (Vector((4.94, 22.96, 0.0)), 0.72, 0.30),
    "lingkaran": (Vector((5.15, 25.55, 0.0)), 0.26, 0.38),
    "siput": (Vector((4.95, 25.55, 0.0)), 0.34, 0.42),
    "slug": (Vector((5.00, 26.28, 0.0)), 0.28, 0.38),
    "daun_utuh": (Vector((5.00, 25.85, 0.35)), 0.80, 0.36),
    "daun_bolong": (Vector((4.20, 24.95, 0.35)), 0.80, 0.36),
    "keranjang": (Vector((4.50, 24.50, 0.0)), 0.80, 0.36),
    "bedeng": (Vector((6.30, 25.90, 0.0)), 0.60, 1.05),
    "telur_tangan": (Vector((4.05, 24.75, 0.55)), 0.55, 0.30),
}
def audit_jilbab(tl, aktif):
    # BVH jilbab Mira lawan baju/lengan/rok semua frame tampil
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
    for x in tl:
      for fmid in range(x[7], x[8] + 1):
        if MIRA not in x[2]:
            continue
        siapkan(fmid, tl, aktif)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        root = AM[MIRA]
        jilbab = [c for c in root.children_recursive
                  if c.name.split('.')[0].startswith("jilbab")
                  and c.type == 'MESH' and not c.hide_render]
        if not jilbab:
            continue
        diperiksa += 1
        lawan = [c for c in root.children_recursive
                 if c.name.split('.')[0] in LAWAN
                 and c.type == 'MESH' and not c.hide_render]
        def bbox(o):
            pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
            return (Vector((min(q.x for q in pts),
                            min(q.y for q in pts),
                            min(q.z for q in pts))),
                    Vector((max(q.x for q in pts),
                            max(q.y for q in pts),
                            max(q.z for q in pts))))
        jb = [bbox(j) for j in jilbab]
        pj = {o.name: pohon(o, dg) for o in jilbab}
        for o in lawan:
            lo, hi = bbox(o)
            if all(hi.x < a.x or lo.x > b.x or hi.y < a.y
                   or lo.y > b.y or hi.z < a.z or lo.z > b.z
                   for a, b in jb):
                continue
            t_ = pohon(o, dg)
            for j in jilbab:
                cnt = len(pj[j.name].overlap(t_))
                if cnt:
                    tembus.append((x[0], fmid, MIRA, j.name,
                                   o.name, cnt))
    from collections import Counter
    print("AUDIT_JILBAB_SEMUA_FRAME DIPERIKSA", diperiksa,
          "TEMBUS", len(tembus),
          Counter(t[0] for t in tembus), tembus[:8], flush=True)

def audit():
    import statistics
    tl = timeline(); aktif = [None]
    dur = {x[0]: (x[8] - x[7] + 1) / FPS for x in tl}
    vals = sorted(dur.values())
    print(f"RITME shot={len(vals)} median={statistics.median(vals):.2f} "
          f"min={vals[0]:.2f} maks={vals[-1]:.2f} "
          f"reaksi={min(dur[n] for n in REAKSI):.2f}-"
          f"{max(dur[n] for n in REAKSI):.2f} "
          f"penjelasan={min(dur[n] for n in PENJELASAN):.2f}-"
          f"{max(dur[n] for n in PENJELASAN):.2f}", flush=True)
    print("DURASI_SHOT", {k: round(v, 2) for k, v in dur.items()},
          flush=True)
    cu_sudut = {}
    margin_min, hadap_min, jarak_min_global = 9.9, 9.9, 9.9
    margin_terburuk = [9.9, None]
    bedeng_tembus = []
    BEDENG_BOX = (5.37, 7.23, 24.24, 27.56)
    for x in tl:
        nama, cast, utama = x[0], x[2], x[10]
        for frac in (0.15, 0.5, 0.85):
            f = int(x[7] + frac * (x[8] - x[7]))
            nama_f, chunk, cast_f, pos, tgt, utama_f, p_c, u = \
                siapkan(f, tl, aktif)
            bpy.context.view_layer.update()
            if utama in UTAMA_OBJEK:
                pusat, tinggi, lebar = UTAMA_OBJEK[utama]
                pusat = pusat.copy(); hadap = 1.0
            elif utama and utama in AM:
                r = AM[utama]
                pusat = r.matrix_world.translation.copy()
                skala = r.scale[0] or 1.0
                tinggi = 1.70 * skala; lebar = 0.48 * skala
                h = r.rotation_euler.z
                hadap_vec = Vector((math.sin(h), -math.cos(h)))
                ke_cam = (pos.xy - pusat.xy)
                hadap = hadap_vec.dot(ke_cam.normalized()) \
                    if ke_cam.length else 1.0
            else:
                pusat, tinggi, lebar, hadap = None, 0, 0, 1.0
            if pusat is not None:
                arah_cam = (pos - pusat); arah_cam.z = 0
                arah_cam.normalize()
                sisi = Vector((-arah_cam.y, arah_cam.x, 0))
                titik = [pusat + Vector((0, 0, 0.02)),
                         pusat + Vector((0, 0, tinggi)),
                         pusat + sisi * lebar + Vector((0, 0, tinggi * 0.55)),
                         pusat - sisi * lebar + Vector((0, 0, tinggi * 0.55)),
                         pusat + Vector((0, 0, tinggi * 0.75))]
                margin = 9.9
                for tp in titik:
                    ndc = world_to_camera_view(scene, cam, tp)
                    margin = min(margin, ndc.x, 1 - ndc.x,
                                 ndc.y, 1 - ndc.y)
                    if ndc.z < 0:
                        margin = -1.0
                margin_min = min(margin_min, margin)
                if margin < margin_terburuk[0]:
                    margin_terburuk = [margin, (nama, frac)]
                hadap_min = min(hadap_min, hadap)
                if frac == 0.5:
                    print(f"FRAMING {nama} utama={utama} "
                          f"margin_ndc={margin:.3f} hadap_dot={hadap:.2f} "
                          f"fase_cahaya={p_c:.2f}", flush=True)
                    if nama in CU_SHOTS:
                        rel = pos - pusat
                        cu_sudut[nama] = (
                            math.degrees(math.atan2(rel.x, -rel.y)),
                            math.degrees(math.atan2(
                                rel.z, math.hypot(rel.x, rel.y))),
                            cam.data.lens, rel.length)
            if frac == 0.5:
                titik_aktor = [(n, AM[n].location.xy) for n in cast
                               if n in AM]
                dmin, pasangan = 9.9, ""
                for i in range(len(titik_aktor)):
                    for j in range(i + 1, len(titik_aktor)):
                        dd = (Vector(titik_aktor[i][1])
                              - Vector(titik_aktor[j][1])).length
                        if dd < dmin:
                            dmin, pasangan = dd, \
                                f"{titik_aktor[i][0]}~{titik_aktor[j][0]}"
                jarak_min_global = min(jarak_min_global, dmin)
                gigi = sum(1 for o in GIGI if not o.hide_render)
                print(f"AUDIT {nama} jarak_min={dmin:.2f} {pasangan} "
                      f"gigi={gigi} dur={dur[nama]:.2f}s", flush=True)
                for n, (ax, ay) in titik_aktor:
                    if BEDENG_BOX[0] < ax < BEDENG_BOX[1] \
                            and BEDENG_BOX[2] < ay < BEDENG_BOX[3]:
                        bedeng_tembus.append((nama, n, round(ax, 2),
                                              round(ay, 2)))
    print("MARGIN_TERBURUK", round(margin_terburuk[0], 3),
          margin_terburuk[1], flush=True)
    print(f"FRAMING_RINGKAS margin_ndc_min={margin_min:.3f} "
          f"hadap_dot_min={hadap_min:.2f} "
          f"jarak_antaraktor_min={jarak_min_global:.2f}", flush=True)
    print("AUDIT_BEDENG_TEMBUS", len(bedeng_tembus),
          bedeng_tembus[:8], flush=True)
    nama_cu = sorted(cu_sudut)
    beda_min, pasangan_min = 9e9, ""
    for i in range(len(nama_cu)):
        for j in range(i + 1, len(nama_cu)):
            a, b = cu_sudut[nama_cu[i]], cu_sudut[nama_cu[j]]
            d_az = abs((a[0] - b[0] + 180) % 360 - 180)
            beda = d_az + abs(a[1] - b[1]) * 1.5 + abs(a[2] - b[2])
            if beda < beda_min:
                beda_min, pasangan_min = beda, \
                    f"{nama_cu[i]}~{nama_cu[j]}"
    print("CU_SUDUT", {k: tuple(round(v, 1) for v in val)
                       for k, val in cu_sudut.items()}, flush=True)
    print(f"CU_BEDA_MIN skor={beda_min:.1f} {pasangan_min}", flush=True)
    print("ALIS_VARIASI_DIPAKAI", sorted(ALIS_DIPAKAI),
          len(ALIS_DIPAKAI), flush=True)
    # tangan kiri menggenggam gagang ember (IK diaudit)
    for nama, aktor in (("01a_hook_ember_lingkaran_cu", WATI),
                        ("01c_wati_tabur_lingkaran", WATI),
                        ("02a_remuk_cangkang_ember_cu", WATI),
                        ("11c_ember_mira_tabur_cu", MIRA),
                        ("15a_ember_cu_sudut_baru", WATI)):
        target = GRIP_EMBER[aktor]
        s0, s1 = TL[nama]
        dmin, dmaks = 9.9, 0.0
        for fr in range(s0, s1 + 1):
            siapkan(fr, tl, aktif)
            hp = HAND_POS.get(aktor, {}).get("kiri")
            if hp:
                dd = (Vector(hp) - Vector(target)).length
                dmin = min(dmin, dd); dmaks = max(dmaks, dd)
        print(f"TANGAN_EMBER {nama} aktor={aktor} "
              f"jarak_gagang_min={dmin:.3f}m maks={dmaks:.3f}m",
              flush=True)
    # jalan Wati bawa ember: jarak, langkah/detik, ember di tangan
    s0, s1 = TL["01b_wati_jalan_bawa_ember"]
    tanda, pos_awal, pos_akhir, ember_jarak = [], None, None, []
    for fr in range(s0, s1 + 1):
        siapkan(fr, tl, aktif)
        r = AM[WATI]
        if pos_awal is None:
            pos_awal = r.location.copy()
        pos_akhir = r.location.copy()
        rot = _parts(r)["kaki_kiri"].rotation_euler.x
        tanda.append(1 if rot > 0.05 else (-1 if rot < -0.05 else 0))
        hp = HAND_POS.get(WATI, {}).get("kiri")
        if hp and EMBER_W:
            ember_jarak.append(abs((hp[2] - 0.34)
                                   - EMBER_W.location.z))
    tanda_nz = [x for x in tanda if x]
    ganti = sum(1 for a_, b_ in zip(tanda_nz, tanda_nz[1:]) if a_ != b_)
    jarak_jalan = (pos_akhir - pos_awal).length
    print(f"JALAN 01b jarak={jarak_jalan:.2f}m "
          f"ganti_kaki_depan={ganti} frame={s1-s0+1} "
          f"langkah_per_dtk={ganti / ((s1-s0+1)/FPS):.2f} "
          f"kecepatan={jarak_jalan / ((s1-s0+1)/FPS):.2f}m/dtk "
          f"ember_di_tangan_selisih_z_maks="
          f"{max(ember_jarak) if ember_jarak else -1:.3f}m", flush=True)
    # siput: merayap -> sentuh -> berbalik kabur, slug ikut,
    # cangkang duduk (tumpang z), mata bergerak, kaki z=0
    for nama in ("06b_siput_merayap_cu", "07a_perut_sentuh_remuk_cu",
                 "07b_siput_slug_berbalik_kabur"):
        s0, s1 = TL[nama]
        siapkan(s0, tl, aktif)
        awal = dict(SIPUT_POS)
        siapkan((s0 + s1) // 2, tl, aktif)
        tengah = dict(SIPUT_POS)
        siapkan(s1, tl, aktif)
        akhir = dict(SIPUT_POS)
        print(f"SIPUT {nama} awal={ {k: tuple(round(v,2) for v in val) for k,val in awal.items() if k in ('hero','kabur','slug')} } "
              f"tengah={ {k: tuple(round(v,2) for v in val) for k,val in tengah.items() if k in ('hero','kabur','slug')} } "
              f"akhir={ {k: tuple(round(v,2) for v in val) for k,val in akhir.items() if k in ('hero','kabur','slug')} }",
              flush=True)
    siapkan(TL["06b_siput_merayap_cu"][0], tl, aktif)
    bpy.context.view_layer.update()
    def bb_z(o):
        cs = [o.matrix_world @ Vector(c) for c in o.bound_box]
        return min(c.z for c in cs), max(c.z for c in cs)
    for kunci in ("hero", "kabur", "slug"):
        b = SIPUT_BAGIAN.get(kunci)
        if b and b["badan"] and b["cangkang"]:
            bz = bb_z(b["badan"][0]); cz = bb_z(b["cangkang"][0])
            print(f"AUDIT_CANGKANG {kunci} dasar_cangkang_z={cz[0]:.3f} "
                  f"puncak_badan_z={bz[1]:.3f} "
                  f"tumpang_z={bz[1]-cz[0]:.3f} "
                  f"kaki_zmin={bz[0]:.3f}", flush=True)
    print(f"MATA_SIPUT_GERAK rentang_z_lokal="
          f"{MATA_GERAK['maks']-MATA_GERAK['min']:.3f}m", flush=True)
    # NOL telur melayang: z-min mesh kulit telur terlihat,
    # kecuali isi ember/keping ember + cangkang/telur di tangan
    melayang = []
    for f in range(1, TOTAL_FRAME + 1, 12):
        siapkan(f, tl, aktif)
        bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type != 'MESH' or o.hide_render:
                continue
            if "KTClaudeTelur" not in o.name:
                continue
            if any(p in o.name for p in ("Ember", "IsiEmber",
                                         "KepingEmber")):
                continue
            anc = o
            di_tangan = False
            while anc:
                if "CangkangTangan" in anc.name:
                    di_tangan = True
                anc = anc.parent
            if di_tangan:
                continue
            zlo, _zhi = bb_z(o)
            if zlo > 0.03:
                melayang.append((f, o.name, round(zlo, 3)))
    print("AUDIT_TELUR_MELAYANG", len(melayang), melayang[:8],
          flush=True)
    print("TABURAN_SPAWN jarak_ke_tangan_maks="
          f"{BUTIR_SPAWN_JARAK[0]}", flush=True)
    # pohon dekat bedeng: jarak aktor ke pohon_05_island
    pohon = bpy.data.objects.get("pohon_05_island")
    if pohon:
        from mathutils.bvhtree import BVHTree
        dg = bpy.context.evaluated_depsgraph_get()
        tree = BVHTree.FromObject(pohon, dg)
        inv = pohon.matrix_world.inverted()
        jarak_pohon = {}
        for x in tl:
            f = (x[7] + x[8]) // 2
            siapkan(f, tl, aktif)
            for n in x[2]:
                if n in AM:
                    p = AM[n].matrix_world.translation \
                        + Vector((0, 0, 1.0))
                    _loc, _nrm, _idx, dist = tree.find_nearest(inv @ p)
                    if dist is not None:
                        jarak_pohon[n] = min(jarak_pohon.get(n, 9.9),
                                             dist)
        print("AUDIT_POHON jarak_min",
              {k: round(v, 3) for k, v in jarak_pohon.items()},
              flush=True)
    # posisi kontinu antar-shot (aktor sama shot berurutan)
    lompat = []
    for a, b in zip(tl, tl[1:]):
        for n in a[2] & b[2]:
            pa = STAGE.get(a[0], {}).get(n)
            pb = STAGE.get(b[0], {}).get(n)
            if pa and pb:
                ea = (pa[0] + (pa[5][0] if pa[5] else 0),
                      pa[1] + (pa[5][1] if pa[5] else 0))
                dd = math.hypot(pb[0] - ea[0], pb[1] - ea[1])
                if dd > 1.2:
                    lompat.append((a[0], b[0], n, round(dd, 2)))
    print("AUDIT_POSISI_LOMPAT_GT1.2M", len(lompat), lompat[:10],
          flush=True)
    # kamera raycast dekat (objek menutup kamera)
    ray_dekat = []
    for f in range(1, TOTAL_FRAME + 1, 12):
        nama, chunk, cast, pos, tgt, utama, p_c, u = siapkan(
            f, tl, aktif)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        asal = cam.matrix_world.translation.copy()
        arah = (tgt - asal).normalized()
        titik = asal.copy()
        for _ in range(6):
            hit, pos_hit, _n, _i, obj_hit, _m = scene.ray_cast(
                dg, titik, arah, distance=40)
            if not hit:
                break
            if obj_hit is not None and obj_hit.hide_render:
                titik = pos_hit + arah * 0.02
                continue
            if (pos_hit - asal).length < 0.35:
                ray_dekat.append((f, nama,
                                  round((pos_hit - asal).length, 3),
                                  obj_hit.name if obj_hit else "?"))
            break
    print("AUDIT_RAYCAST_KAMERA_DEKAT", len(ray_dekat),
          ray_dekat[:12], flush=True)
    audit_jilbab(tl, aktif)
    # frame diam + siku semua frame
    def hash_frame(f):
        nama, chunk, cast, pos, tgt, utama, p_c, u = siapkan(
            f, tl, aktif, frame_set=False)
        bagian = [tuple(round(v, 4) for v in cam.location),
                  tuple(round(v, 4) for v in cam.rotation_euler),
                  round(cam.data.lens, 3),
                  tuple(round(v, 3) for v in SIPUT_POS.get(
                      "hero", (0, 0, 0))),
                  tuple(round(v, 3) for v in SIPUT_POS.get(
                      "kabur", (0, 0, 0))),
                  round(SUN.data.energy, 4) if SUN else 0]
        for n in sorted(cast):
            if n not in AM:
                continue
            r = AM[n]; d = _parts(r)
            bagian.append(tuple(round(v, 4) for v in r.location))
            bagian.append(tuple(round(v, 4)
                                for v in r.rotation_euler))
            for k in ("badan", "kepala", "lengan_kiri",
                      "lengan_kanan", "kaki_kiri", "kaki_kanan"):
                if k in d:
                    bagian.append(tuple(
                        round(v, 4) for v in d[k].rotation_euler))
        return hash(tuple(bagian))
    SIKU_AUDIT = {"maks": 0.0, "menyamping": 0, "n": 0,
                  "terburuk": None}
    _hash_asli = hash_frame
    def hash_frame(f):
        h = _hash_asli(f)
        nama_f = next(x[0] for x in tl if x[7] <= f <= x[8])
        cast_f = next(x[2] for x in tl if x[7] <= f <= x[8])
        for n in cast_f:
            if n not in AM:
                continue
            d = _parts(AM[n])
            for side in ("kiri", "kanan"):
                k = "siku_" + side
                if k not in d:
                    continue
                rx, ry, rz = (math.degrees(v)
                              for v in d[k].rotation_euler)
                SIKU_AUDIT["n"] += 1
                if abs(ry) > 0.5 or abs(rz) > 0.5:
                    SIKU_AUDIT["menyamping"] += 1
                if abs(rx) > SIKU_AUDIT["maks"]:
                    SIKU_AUDIT["maks"] = abs(rx)
                    SIKU_AUDIT["terburuk"] = (f, nama_f, n, side,
                                              round(rx, 1))
        return h
    hashes = [hash_frame(f) for f in range(1, TOTAL_FRAME + 1)]
    print("AUDIT_SIKU_SEMUA_FRAME n=", SIKU_AUDIT["n"],
          "tekuk_maks_deg=", round(SIKU_AUDIT["maks"], 1),
          "menyamping=", SIKU_AUDIT["menyamping"],
          "terburuk=", SIKU_AUDIT["terburuk"], flush=True)
    diam = sum(1 for a, b in zip(hashes, hashes[1:]) if a == b)
    print(f"FRAME_DIAM {diam}/{len(hashes)-1} = "
          f"{diam/max(1,len(hashes)-1)*100:.2f}%", flush=True)
    print("LIPSYNC_MODE", LIPSYNC_MODE, flush=True)
    for n, chunks in DIALOG.items():
        aktif_frame = sum(1 for f in range(1, TOTAL_FRAME + 1)
                          if amp_lipsync(n, f / FPS) > 0.07)
        print(f"LIPSYNC {n} chunk={chunks} "
              f"frame_aktif={aktif_frame}", flush=True)
    print("AUDIT_TOTAL_FRAME", TOTAL_FRAME, "SHOT", len(tl),
          "DETIK", round(TOTAL_DETIK, 2), "TIMELINE",
          "final" if (_bobot_final() or _slot_chunk())
          else "placeholder-naskah",
          flush=True)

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
elif args and args[0] == "audit-jilbab":
    audit_jilbab(timeline(), [None])
elif args and args[0] == "total":
    tl = timeline()
    print("TOTAL_FRAME", tl[-1][8], "SHOT", len(tl), "TIMELINE",
          "final" if (_bobot_final() or _slot_chunk())
          else "placeholder-naskah",
          "LIPSYNC_MODE", LIPSYNC_MODE)
    for x in tl:
        print("SHOTRANGE", x[0], x[7], x[8])
print("ANIMASI_SELESAI")
