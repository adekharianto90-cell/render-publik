#!/usr/bin/env python3
"""Kenapa Pak Mahmud Selalu Menaruh Kincir Angin Kecil di Atas
Jemuran Padinya? Animasi Desa Sei Rotan halaman rumah_05:
15 chunk VO / 30 shot vertikal 9:16 @24fps, staging persis 10
still yang disetujui (tikar1 3,95;15,15 tiang 2,82;15,15,
tikar2 3,95;12,30 kincir biru 2,86;12,30, cast AM_pak_mahmud/
AM_bu_mira/AM_anak_ngaji1 cucu/AM_agus/AM_bu_wulan).
Standar STANDAR-REFERENSI.md + gerbang gerak:
- benda jelas close-up 70-100% sudut berganti (kincir/pita/
  gabah/tangan-tiang/pipit), framing rapat utama tidak
  terpotong/membelakangi (audit NDC + dot hadap semua shot);
- pose-to-pose cekatan transisi smootherstep 0,45 dtk
  (pose_seq_halus), kepala memimpin, ekspresi >=6 variasi
  alis bergerak, tertawa mulut berlubang lidah merah muda
  tanpa gigi/blush kedua tangan ke atas perut bergoyang;
- dialog mulut envelope lipsync.json (Mira chunk 04/12,
  Mahmud 05/11, cucu 10), narasi Bodi mulut tertutup;
- logika fisik kincir: rotor KM_kincir_mahmud_rotor +
  KM_kincir_biru_rotor berputar sumbu X lokal, sudut odometer
  kontinu dari waktu global (tidak reset antar-shot),
  kecepatan naik saat angin datang chunk 08, pelan penutup;
  bilah+hub+pita satu rotor, ekor sejajar angin barat,
  pita tidak menembus bilah, tiang di tepi tikar, tangan
  Mahmud/Mira benar-benar menggenggam tiang (IK tangan_ke,
  jarak tangan-tiang diaudit), pipit 9 ekor mengepak turun
  mengincar gabah, hinggap tepi tikar kaki tidak menembus
  gabah, kabur ke barat, penutup menonton dari bubungan
  atap rumah_05 (beringin landmark terlalu jauh untuk satu
  frame rapat dengan jemuran, seperti still 10);
- siku polos tekuk wajar diaudit semua frame, jilbab bentuk
  pertama anti-tembus BVH semua frame, anti-tembus kecuali
  air, kamera raycast, jalan melangkah ~1 langkah/dtk,
  semua elemen hidup bergerak (daun/awan/burung jauh/
  rumput/pita/kincir/pipit), hanya bangunan diam;
- cahaya pagi -> sore chunk 13 -> pagi penutup, langit
  bergradasi berawan, ritme shot bervariasi.
Mode:
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu ~/workspace/desa-tetap.
timeline.json (bobot_detik per shot) + lipsync.json dibaca dari
folder script ini; tanpa timeline final bobot placeholder naskah.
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
            or "kunang" in o.name.lower():
        o.hide_render = True
for _cn in ("Aset_Darto_Siram", "Aset_Horor_Ep1", "Aset_Horor_Ep2",
            "Aset_Horor_Ep3", "Aset_Horor_Ep4", "Aset_Joyo_Mangkuk",
            "Aset_Sawit_AsalMula", "Aset_Bebek_AsalMula",
            "Aset_Sawah_AsalMula", "Aset_Hantu_Desa",
            "Aset_Pemakaman_Tua", "Aset_Lilis_Tikar",
            "Aset_Bola_Rusli", "Aset_Lapangan_Bola",
            "Aset_Salim_Lampu_Gang", "Aset_Tarno_Sapu",
            "Aset_Gang_Kijan"):
    _c = bpy.data.collections.get(_cn)
    if _c:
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
_m_awan = mat_simple("KM_AwanPagiAnim", (1.0, 0.99, 0.97), 1.0,
                     emit=0.70, alpha=0.98)
for i, _apos in enumerate(((16, 34, 11.0), (30, 20, 12.5),
                           (8, 44, 13.0), (38, 36, 10.5))):
    r = G.empty(f"km_awan_{i}", None, _apos)
    for j in range(8):
        o = G.add_mesh(f"km_awan_gumpal_{i}_{j}", "sphere", r,
                       (j * 2.6 - 9.1, rng.uniform(-1.2, 1.2),
                        rng.uniform(-0.4, 2.4)),
                       (4.6, 2.6, 2.3), material=_m_awan)
        o.visible_shadow = False
    AWAN.append((r, _apos[0]))
BURUNG = []
_m_burung = mat_simple("KM_BurungJauh", (0.12, 0.12, 0.16), 0.9)
for i in range(3):
    r = bpy.data.objects.new(f"km_burung_{i}", None)
    scene.collection.objects.link(r)
    G.add_mesh(f"km_burung_badan_{i}", "sphere", r, (0, 0, 0),
               (0.09, 0.20, 0.07), material=_m_burung)
    sayap = []
    for sx in (-1, 1):
        s = G.add_mesh(f"km_burung_sayap_{i}_{sx}", "box", r,
                       (0.30 * sx, 0, 0.02), (0.55, 0.16, 0.015),
                       material=_m_burung)
        sayap.append(s)
    BURUNG.append((r, sayap, i * 2.1))

# ---------- aktor lapangan: cache rig + alis ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
AM_BASE = {n: (tuple(o.location), tuple(o.rotation_euler))
           for n, o in AM.items()}
PARTS = {n: {c.name.split('.')[0]: c for c in o.children_recursive}
         for n, o in AM.items()}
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
    d["badan"].rotation_euler = tuple(math.radians(v) for v in (
        rot[0], rot[1], rot[2] + 1.6 * math.sin(tg * 0.9)))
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


MAHMUD, MIRA, CUCU = "pak_mahmud", "bu_mira", "anak_ngaji1"
AGUS, WULAN = "agus", "bu_wulan"
# alias seq cerita kincir di atas pose lib framework Tarno
SEQ_LIB["tancap"] = SEQ_LIB["ikat"]
SEQ_LIB["pasang"] = SEQ_LIB["ikat"]
SEQ_LIB["periksa_gabah"] = SEQ_LIB["gelar"]
SEQ_LIB["tenang"] = [(0.95, P_SENYUM_LEGA), (0.9, P_ANGGUK)]
SEQ_LIB["pahami"] = SEQ_LIB["paham"]
# heran Bu Mira: lengan lebih keluar supaya lengan atas tidak
# menembus jilbab_dada (BVH audit2: 64 frame tembus seq heran)
P_HERAN_MIRA = _P("kaget", "heran", (-30, 64), (-55, -58), (2, -14), 7)
P_HERAN_MIRA2 = _P("kaget", "curiga", (-24, 72), (-40, -70), (4, -8), 6)
SEQ_LIB["heran_mira"] = [(0.7, P_HERAN_MIRA), (0.65, P_HERAN_MIRA2)]
SEQ_LIB["dengar_mira"] = [(0.9, P_DENGAR), (0.85, P_HERAN_MIRA2)]

# ---------- shot list 15 chunk / 30 shot ----------
# shot(nama, chunk, cast, kamera, target, lensa, gerak_kamera
#      (dpos, dtgt, dlensa), bobot, fase_cahaya (p0,p1), utama)
# fase cahaya: 0 pagi -> 0,25 pagi naik; chunk 13 sore 0,8;
# penutup pagi lagi 0,12 (jemuran setiap pagi).
# Kamera barat-daya menghadap timur-laut (still disetujui),
# framing rapat, gerak dorong pelan lalu tahan.
SHOTS = []
def shot(nama, chunk, cast, loc, target, lens, gerak, bobot,
         fase, utama):
    SHOTS.append((nama, chunk, set(cast), loc, target, lens,
                  gerak, bobot, fase, utama))
shot("01a_mahmud_menancapkan_kincir", 1, {MAHMUD, CUCU},
     (-1.20, 10.40, 1.65), (3.50, 14.95, 1.10), 36,
     ((0.35, 0.45, 0.05), (0.1, 0, 0.03), 3), 4.9, (0.0, 0.03), MAHMUD)
shot("01b_tangan_menggenggam_tiang_cu", 1, {MAHMUD},
     (0.60, 16.60, 1.60), (2.85, 14.85, 1.10), 46,
     ((0.3, 0.35, 0.04), (0, 0, 0.02), 4), 2.2, (0.03, 0.05), "kincir")
shot("02a_kincir_delapan_bilah_cu", 2, set(),
     (0.45, 13.45, 2.00), (2.78, 15.15, 1.82), 48,
     ((0.35, 0.3, 0.06), (0, 0, 0.05), 3), 4.6, (0.05, 0.08), "kincir")
shot("02b_cucu_kagum_jalan", 2, {CUCU},
     (1.70, 11.70, 1.35), (4.90, 14.50, 1.05), 44,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.0, (0.08, 0.10), CUCU)
shot("03a_gabah_tikar_cu", 3, set(),
     (1.85, 13.35, 0.95), (3.95, 15.15, 0.30), 44,
     ((0.32, 0.3, 0.05), (0, 0, 0.03), 3), 3.8, (0.10, 0.12), "tikar")
shot("03b_mahmud_periksa_gabah", 3, {MAHMUD},
     (0.00, 11.20, 1.50), (4.00, 14.75, 0.90), 38,
     ((0.35, 0.4, 0.04), (0.05, 0, 0.02), 3), 2.2, (0.12, 0.14), MAHMUD)
shot("04a_mira_heran_dialog", 4, {MIRA, MAHMUD},
     (-0.85, 10.95, 1.55), (3.75, 15.00, 1.15), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 4.3, (0.14, 0.16), MIRA)
shot("04b_mira_heran_cu", 4, {MIRA},
     (1.45, 11.75, 1.50), (4.00, 14.05, 1.20), 50,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.2, (0.16, 0.17), MIRA)
shot("05a_mahmud_tunggu_angin_dialog", 5, {MAHMUD, MIRA},
     (-0.20, 11.50, 1.55), (3.65, 15.05, 1.20), 37,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 4.3, (0.17, 0.19), MAHMUD)
shot("05b_mahmud_tunjuk_langit_cu", 5, {MAHMUD},
     (2.00, 13.20, 1.65), (4.55, 15.60, 1.30), 48,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.2, (0.19, 0.20), MAHMUD)
shot("06a_pipit_datang_mengincar", 6, {MAHMUD, CUCU},
     (-0.70, 10.90, 1.75), (3.85, 15.05, 1.40), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 4.6, (0.20, 0.22), MAHMUD)
shot("06b_pipit_atas_gabah_cu", 6, set(),
     (2.00, 13.55, 1.25), (3.90, 15.10, 1.20), 50,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.2, (0.22, 0.23), "pipit")
shot("07a_pipit_hinggap_berputar", 7, {MAHMUD, CUCU},
     (-0.65, 10.85, 1.65), (3.80, 15.02, 1.15), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 4.6, (0.23, 0.24), MAHMUD)
shot("07b_mahmud_senyum_tenang_cu", 7, {MAHMUD},
     (2.05, 13.45, 1.60), (4.70, 16.05, 1.25), 50,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.0, (0.24, 0.25), MAHMUD)
shot("08a_angin_kincir_berputar_cu", 8, set(),
     (0.15, 17.50, 2.20), (2.75, 15.15, 1.84), 48,
     ((0.32, 0.3, 0.05), (0, 0, 0.03), 3), 4.3, (0.25, 0.25), "kincir")
shot("08b_pita_berkilau_cu", 8, set(),
     (1.15, 12.55, 2.30), (2.70, 15.10, 1.90), 50,
     ((0.28, 0.3, 0.04), (0, 0, 0.02), 4), 2.2, (0.25, 0.25), "kincir")
shot("09a_pipit_kabur_tertawa", 9, {CUCU, MAHMUD},
     (-0.35, 11.25, 1.65), (3.55, 15.00, 1.35), 37,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 4.3, (0.25, 0.24), CUCU)
shot("09b_gabah_selamat_tikar_cu", 9, set(),
     (1.95, 12.45, 0.90), (4.15, 15.05, 0.28), 42,
     ((0.3, 0.3, 0.05), (0, 0, 0.03), 3), 2.2, (0.24, 0.23), "tikar")
shot("10a_cucu_pita_lampu_dialog", 10, {CUCU},
     (0.20, 12.45, 1.65), (2.95, 14.85, 1.55), 40,
     ((0.32, 0.34, 0.04), (0.05, 0, 0.02), 3), 4.3, (0.23, 0.22), CUCU)
shot("10b_cucu_kagum_dialog_cu", 10, {CUCU},
     (1.55, 12.35, 1.40), (3.40, 14.60, 1.10), 50,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.2, (0.22, 0.21), CUCU)
shot("11a_mahmud_jelaskan_pita_dialog", 11, {MAHMUD, CUCU, MIRA},
     (-0.20, 11.45, 1.55), (3.68, 15.02, 1.20), 37,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 4.6, (0.21, 0.20), MAHMUD)
shot("11b_pita_dari_timur_cu", 11, set(),
     (5.60, 13.90, 2.20), (2.70, 15.15, 1.85), 48,
     ((-0.3, 0.3, 0.04), (0, 0, 0.02), 4), 2.2, (0.20, 0.19), "kincir")
shot("12a_mira_paham_dialog", 12, {MIRA, MAHMUD},
     (-0.50, 11.30, 1.55), (3.62, 14.95, 1.18), 37,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 4.3, (0.19, 0.18), MIRA)
shot("12b_mira_angguk_paham_cu", 12, {MIRA},
     (1.60, 11.90, 1.50), (4.02, 14.02, 1.20), 52,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.0, (0.18, 0.17), MIRA)
shot("13a_mira_pasang_kincir_biru_sore", 13, {MIRA},
     (5.90, 14.30, 1.75), (3.10, 12.35, 1.05), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 4.9, (0.80, 0.82), MIRA)
shot("13b_tangan_mira_tiang_biru_cu", 13, {MIRA},
     (4.70, 13.55, 1.55), (2.90, 12.30, 1.15), 46,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.2, (0.82, 0.83), "kincir_biru")
shot("14a_penutup_jemuran_ramai", 14, {MAHMUD, CUCU, MIRA, AGUS, WULAN},
     (-0.45, 9.45, 1.95), (3.70, 14.40, 1.12), 35,
     ((0.4, 0.45, 0.06), (0.08, 0, 0.02), 2), 4.9, (0.12, 0.12), MAHMUD)
shot("14b_pipit_bubungan_atap_cu", 14, set(),
     (4.20, 14.60, 3.00), (6.80, 17.70, 3.70), 52,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.8, (0.12, 0.12), "pipit_atap")
shot("15a_warga_melambai_penutup", 15, {MAHMUD, CUCU, MIRA, AGUS, WULAN},
     (-0.30, 10.15, 1.75), (3.72, 14.45, 1.18), 36,
     ((0.38, 0.42, 0.05), (0.08, 0, 0.02), 2), 4.3, (0.12, 0.11), MAHMUD)
shot("15b_zoom_out_dua_jemuran", 15, {MAHMUD, CUCU, MIRA, AGUS, WULAN},
     (-0.70, 9.00, 2.10), (3.70, 14.30, 1.15), 34,
     ((-1.2, -2.0, 1.4), (0.2, 0.2, 0), -4), 2.8, (0.11, 0.10), None)
CU_SHOTS = {"01b_tangan_menggenggam_tiang_cu",
            "02a_kincir_delapan_bilah_cu", "02b_cucu_kagum_jalan",
            "03a_gabah_tikar_cu", "04b_mira_heran_cu",
            "05b_mahmud_tunjuk_langit_cu", "06b_pipit_atas_gabah_cu",
            "07b_mahmud_senyum_tenang_cu",
            "08a_angin_kincir_berputar_cu", "08b_pita_berkilau_cu",
            "09b_gabah_selamat_tikar_cu", "10b_cucu_kagum_dialog_cu",
            "11b_pita_dari_timur_cu", "12b_mira_angguk_paham_cu",
            "13b_tangan_mira_tiang_biru_cu",
            "14b_pipit_bubungan_atap_cu"}
REAKSI = {"01b_tangan_menggenggam_tiang_cu", "02b_cucu_kagum_jalan",
          "04b_mira_heran_cu", "05b_mahmud_tunjuk_langit_cu",
          "06b_pipit_atas_gabah_cu", "07b_mahmud_senyum_tenang_cu",
          "08b_pita_berkilau_cu", "09b_gabah_selamat_tikar_cu",
          "10b_cucu_kagum_dialog_cu", "11b_pita_dari_timur_cu",
          "12b_mira_angguk_paham_cu",
          "13b_tangan_mira_tiang_biru_cu"}
PENJELASAN = {"01a_mahmud_menancapkan_kincir",
              "02a_kincir_delapan_bilah_cu", "03a_gabah_tikar_cu",
              "06a_pipit_datang_mengincar",
              "07a_pipit_hinggap_berputar",
              "08a_angin_kincir_berputar_cu",
              "11a_mahmud_jelaskan_pita_dialog",
              "13a_mira_pasang_kincir_biru_sore",
              "14a_penutup_jemuran_ramai"}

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
def timeline():
    bobot = _bobot_final()
    hasil, f = [], 1
    for (nama, chunk, cast, loc, target, lens, gerak, b,
         fase, utama) in SHOTS:
        n = max(24, int(round(float(bobot.get(nama, b)) * FPS)))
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
DIALOG = {MIRA: [4, 12], MAHMUD: [5, 11], CUCU: [10]}
CHUNK_AKTOR = {4: MIRA, 5: MAHMUD, 10: CUCU, 11: MAHMUD, 12: MIRA}
LIPSYNC = {}
LIPSYNC_MODE = "placeholder-pulsa-dialog"
def _muat_lipsync():
    global LIPSYNC, LIPSYNC_MODE
    lj = os.path.join(BASE, "lipsync.json")
    if os.path.exists(lj):
        try:
            data = json.load(open(lj))
            LIPSYNC = {k: [(float(a), str(b)) for a, b in v]
                       for k, v in data.items()}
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

# ---------- staging per shot (persis still disetujui) ----------
# (x, y, z, heading_deg, seq, move(dx,dy)|None, duduk_tinggi|None)
# heading = rotasi z root; 0 hadap selatan (ke kamera),
# -58 hadap barat-daya seperti still.
def S(x, y, heading, seq, move=None, duduk=None, z=0.04):
    return (x, y, z, heading, seq, move, duduk)
GRUP_AKHIR = {
    MAHMUD: S(4.85, 16.15, -74, "lambai"),
    CUCU: S(3.30, 13.85, -64, "lambai"),
    MIRA: S(4.00, 12.70, -66, "lambai"),
    AGUS: S(4.95, 14.85, -70, "lambai"),
    WULAN: S(4.30, 16.95, -82, "tertawa"),
}
STAGE = {
 "01a_mahmud_menancapkan_kincir": {
    MAHMUD: S(2.74, 14.66, -64, "tancap", z=0.09),
    CUCU: S(4.80, 14.50, -70, "kaget")},
 "01b_tangan_menggenggam_tiang_cu": {
    MAHMUD: S(2.74, 14.66, -64, "tancap", z=0.09)},
 "02a_kincir_delapan_bilah_cu": {},
 "02b_cucu_kagum_jalan": {
    CUCU: S(5.60, 14.90, -51, "jalan_kagum", move=(-1.10, -0.90))},
 "03a_gabah_tikar_cu": {},
 "03b_mahmud_periksa_gabah": {
    MAHMUD: S(4.35, 14.05, -42, "periksa_gabah")},
 "04a_mira_heran_dialog": {
    MIRA: S(4.02, 14.00, -60, "heran_mira"),
    MAHMUD: S(4.85, 16.10, -88, "diam")},
 "04b_mira_heran_cu": {MIRA: S(4.02, 14.00, -60, "heran_mira")},
 "05a_mahmud_tunggu_angin_dialog": {
    MAHMUD: S(4.60, 15.65, -72, "bicara"),
    MIRA: S(4.05, 13.95, -56, "dengar_mira")},
 "05b_mahmud_tunjuk_langit_cu": {
    MAHMUD: S(4.60, 15.65, -72, "tunjuk")},
 "06a_pipit_datang_mengincar": {
    MAHMUD: S(4.75, 16.10, -84, "kaget"),
    CUCU: S(4.02, 13.85, -74, "tunjuk")},
 "06b_pipit_atas_gabah_cu": {},
 "07a_pipit_hinggap_berputar": {
    MAHMUD: S(4.75, 16.10, -84, "tenang"),
    CUCU: S(4.02, 13.85, -74, "kaget")},
 "07b_mahmud_senyum_tenang_cu": {
    MAHMUD: S(4.75, 16.10, -84, "tenang")},
 "08a_angin_kincir_berputar_cu": {},
 "08b_pita_berkilau_cu": {},
 "09a_pipit_kabur_tertawa": {
    CUCU: S(3.35, 13.82, -64, "tertawa"),
    MAHMUD: S(4.70, 15.90, -78, "tertawa")},
 "09b_gabah_selamat_tikar_cu": {},
 "10a_cucu_pita_lampu_dialog": {
    CUCU: S(3.38, 14.58, -66, "kaget")},
 "10b_cucu_kagum_dialog_cu": {
    CUCU: S(3.38, 14.58, -66, "bicara")},
 "11a_mahmud_jelaskan_pita_dialog": {
    MAHMUD: S(4.60, 15.65, -72, "tunjuk_sapu"),
    CUCU: S(3.55, 13.95, -64, "dengar_curiga"),
    MIRA: S(4.60, 13.60, -62, "angguk")},
 "11b_pita_dari_timur_cu": {},
 "12a_mira_paham_dialog": {
    MIRA: S(4.02, 14.00, -60, "pahami"),
    MAHMUD: S(4.85, 16.10, -88, "angguk")},
 "12b_mira_angguk_paham_cu": {MIRA: S(4.02, 14.00, -60, "pahami")},
 "13a_mira_pasang_kincir_biru_sore": {
    MIRA: S(2.52, 12.00, 120, "pasang", z=0.09)},
 "13b_tangan_mira_tiang_biru_cu": {
    MIRA: S(2.52, 12.00, 120, "pasang", z=0.09)},
 "14a_penutup_jemuran_ramai": dict(GRUP_AKHIR),
 "14b_pipit_bubungan_atap_cu": {},
 "15a_warga_melambai_penutup": dict(GRUP_AKHIR),
 "15b_zoom_out_dua_jemuran": dict(GRUP_AKHIR),
}

# ---------- aset cerita KM_ (permanen di dunia) ----------
KINCIR = bpy.data.objects.get("KM_kincir_mahmud")
ROTOR = bpy.data.objects.get("KM_kincir_mahmud_rotor")
KINCIR_BIRU = bpy.data.objects.get("KM_kincir_biru")
ROTOR_BIRU = bpy.data.objects.get("KM_kincir_biru_rotor")
TIKAR1 = bpy.data.objects.get("KM_tikar_mahmud")
TIKAR2 = bpy.data.objects.get("KM_tikar_tetangga")
PIPIT = []
for i in range(9):
    root = bpy.data.objects.get(f"KM_pipit{i}")
    sayap = {}
    if root:
        for sisi in ("kiri", "kanan"):
            sayap[sisi] = bpy.data.objects.get(
                f"KM_pipit{i}_sayap_{sisi}")
    PIPIT.append((root, sayap))
DAUN = [bpy.data.objects.get(f"KM_daun_terbang{i}") for i in range(7)]
PITA_MAT = bpy.data.materials.get("KM_PitaPerak")
print("ASET_KM kincir=", bool(KINCIR), "rotor=", bool(ROTOR),
      "biru=", bool(KINCIR_BIRU), "rotor_biru=", bool(ROTOR_BIRU),
      "tikar=", bool(TIKAR1), bool(TIKAR2),
      "pipit=", sum(1 for r, _ in PIPIT if r),
      "daun=", sum(1 for d in DAUN if d), flush=True)

# Odometer sudut rotor: kecepatan angin w(t) rad/dtk dari waktu
# global, diintegrasikan per frame; sudut TIDAK reset antar-shot.
# Pagi sepoi 1,6 -> angin datang chunk 08 naik 7,5 -> sesudahnya
# 4,2 -> penutup pelan 2,0. Kincir biru sudut sama + fase tetap.
def _kecepatan_angin(tg):
    t08 = T("08a_angin_kincir_berputar_cu")
    t09 = T("09a_pipit_kabur_tertawa")
    t14 = T("14a_penutup_jemuran_ramai")
    if tg < t08 - 0.6:
        return 1.6 + 0.25 * math.sin(tg * 0.5)
    if tg < t08 + 1.2:
        k = _halus5((tg - (t08 - 0.6)) / 1.8)
        return _lerp(1.6, 7.5, k)
    if tg < t09 + 1.0:
        return 7.5 + 0.6 * math.sin(tg * 1.7)
    if tg < t14:
        k = _halus5((tg - (t09 + 1.0)) / 2.5)
        return _lerp(7.5, 4.2, min(1.0, k)) + 0.3 * math.sin(tg * 0.9)
    k = _halus5((tg - t14) / 3.0)
    return _lerp(4.2, 2.0, min(1.0, k))
THETA = [0.0] * (TOTAL_FRAME + 2)
for _f in range(1, TOTAL_FRAME + 2):
    THETA[_f] = THETA[_f - 1] + _kecepatan_angin(_f / FPS) / FPS
def _gust(tg):
    return max(0.0, min(1.0, (_kecepatan_angin(tg) - 1.6) / 5.9))

def _prop_tampil(root, on):
    if not root:
        return
    for o in [root] + list(root.children_recursive):
        _sembunyi(o, not on)

PIPIT_POS = [None] * 9
PIPIT_FLAP = [0.0] * 9
# offset formasi pipit (dx, dy, dz, fase kepak)
_PIPIT_OFF = [(-0.50, -0.60, 0.05, 0.0), (0.10, 0.15, 0.25, 1.3),
              (0.60, -0.35, -0.05, 2.6), (-0.75, 0.70, 0.35, 3.9),
              (0.40, 0.75, 0.30, 5.2), (-0.15, -0.95, -0.15, 0.7),
              (0.90, 0.35, 0.15, 2.0), (-0.35, -0.15, 0.45, 3.3),
              (0.75, -0.85, 0.45, 4.6)]
_PIPIT_ATAP = [(6.55, 17.15, 3.62, -72), (7.05, 17.85, 3.78, -64),
               (6.15, 16.60, 3.48, -80), (7.45, 18.45, 3.86, -58),
               (6.80, 18.95, 3.80, -68)]
def _pipit_target(nama, u, tg, i):
    """(x,y,z,rotdeg,pitch_deg,flap_amp) atau None sembunyi."""
    dx, dy, dz, fase = _PIPIT_OFF[i]
    chunk = next(x[1] for x in SHOTS if x[0] == nama)
    if chunk <= 5:
        return None
    if nama == "06a_pipit_datang_mengincar":
        k = _halus5(u)
        awal = (1.10 + dx * 1.7, 17.60 + dy * 1.4, 4.30 + dz)
        hover = (3.95 + dx, 15.15 + dy, 1.60 + dz)
        x, y, z = (_lerp(awal[0], hover[0], k),
                   _lerp(awal[1], hover[1], k),
                   _lerp(awal[2], hover[2], k)
                   + 0.10 * math.sin(tg * 6.0 + fase))
        return (x, y, z, _lerp(-118, -112, k),
                _lerp(30, 12, k), 58)
    if nama == "06b_pipit_atas_gabah_cu":
        z = _lerp(1.60, 1.28, _halus5(u)) + dz \
            + 0.07 * math.sin(tg * 6.5 + fase)
        return (3.95 + dx + 0.08 * math.sin(tg * 1.3 + fase),
                15.15 + dy, z, -112 + 8 * math.sin(tg * 0.9 + fase),
                14, 58)
    if chunk == 7:
        if i < 3:  # hinggap tepi selatan tikar, kaki di alas tikar
            hx = (3.35, 4.05, 4.70)[i]
            lompat = 0.012 * abs(math.sin(tg * 2.2 + fase))
            return (hx, 14.34, 0.235 + lompat, -68 + 10 * i,
                    4 * math.sin(tg * 2.2 + fase), 7)
        ang = tg * 0.85 + fase  # berputar-putar di atas tikar
        return (3.95 + 0.85 * math.cos(ang), 15.15 + 0.70 * math.sin(ang),
                1.85 + dz + 0.08 * math.sin(tg * 5.0 + fase),
                -math.degrees(ang) - 90, 8, 55)
    if chunk == 8:  # angin datang: yang hinggap melonjak kaget
        k = _halus5(min(1.0, u * 2.2)) if nama.startswith("08a") else 1.0
        if i < 3:
            hx = (3.35, 4.05, 4.70)[i]
            return (_lerp(hx, 3.55 + dx, k), _lerp(14.34, 14.95 + dy, k),
                    _lerp(0.235, 1.95 + dz, k)
                    + 0.08 * k * math.sin(tg * 7.0 + fase),
                    _lerp(-68 + 10 * i, -40, k), _lerp(0, -14, k), 62)
        ang = tg * 1.15 + fase
        return (3.95 + 0.95 * math.cos(ang) - 0.25 * _gust(tg),
                15.15 + 0.75 * math.sin(ang),
                2.05 + dz + 0.09 * math.sin(tg * 6.0 + fase),
                -math.degrees(ang) - 90, 4, 62)
    if nama == "09a_pipit_kabur_tertawa":
        k = _halus5(u)
        awal = (3.70 + dx, 15.05 + dy, 2.00 + dz)
        akhir = (0.45 + dx * 1.8, 14.55 + dy * 1.3, 3.45 + dz)
        return (_lerp(awal[0], akhir[0], k),
                _lerp(awal[1], akhir[1], k),
                _lerp(awal[2], akhir[2], k)
                + 0.09 * math.sin(tg * 7.0 + fase),
                _lerp(-40, 56, k), _lerp(-8, -18, k), 64)
    if chunk >= 14:
        if i >= len(_PIPIT_ATAP):
            return None
        ax, ay, az, arot = _PIPIT_ATAP[i]
        hop = 0.015 * abs(math.sin(tg * 1.8 + fase))
        return (ax, ay, az + hop, arot + 6 * math.sin(tg * 0.7 + fase),
                5 * math.sin(tg * 2.4 + fase), 6)
    return None
def pipit_update(nama, u, tg):
    for i, (root, sayap) in enumerate(PIPIT):
        if not root:
            PIPIT_POS[i] = None
            continue
        tgt = _pipit_target(nama, u, tg, i)
        if tgt is None:
            _prop_tampil(root, False)
            PIPIT_POS[i] = None
            continue
        x, y, z, rot, pitch, amp = tgt
        _prop_tampil(root, True)
        root.location = (x, y, z)
        root.rotation_euler = (math.radians(pitch), 0,
                               math.radians(rot))
        flap = amp * math.sin(tg * 2 * math.pi * 7.0
                              + _PIPIT_OFF[i][3])
        if sayap.get("kanan"):
            sayap["kanan"].rotation_euler = (0, math.radians(-flap), 0)
        if sayap.get("kiri"):
            sayap["kiri"].rotation_euler = (0, math.radians(flap), 0)
        PIPIT_POS[i] = (x, y, z)
        PIPIT_FLAP[i] = flap

def props_update(nama, u, tg, frame):
    """Kincir berputar odometer kontinu, kincir biru tampil
    mulai chunk 13 (sore Mira memasang), tikar selalu ada,
    daun terbang tertiup angin barat->timur, pita berkilau."""
    chunk = next(x[1] for x in SHOTS if x[0] == nama)
    theta = THETA[min(frame, TOTAL_FRAME + 1)]
    if KINCIR:
        KINCIR.location = (2.82, 15.15, 0.0)
        KINCIR.rotation_euler = (0, 0, 0)
        _prop_tampil(KINCIR, True)
    if ROTOR:
        ROTOR.rotation_euler = (theta, 0, 0)
    biru_on = chunk >= 13
    if KINCIR_BIRU:
        KINCIR_BIRU.location = (2.86, 12.30, 0.0)
        KINCIR_BIRU.rotation_euler = (0, 0, 0)
        _prop_tampil(KINCIR_BIRU, biru_on)
    if ROTOR_BIRU:
        ROTOR_BIRU.rotation_euler = (theta + 0.7, 0, 0)
    if TIKAR1:
        TIKAR1.location = (3.95, 15.15, 0.0)
        _prop_tampil(TIKAR1, True)
    if TIKAR2:
        TIKAR2.location = (3.95, 12.30, 0.0)
        _prop_tampil(TIKAR2, True)
    if PITA_MAT and PITA_MAT.use_nodes:
        bs = [n for n in PITA_MAT.node_tree.nodes
              if n.type == 'BSDF_PRINCIPLED'][0]
        bs.inputs["Emission Strength"].default_value = \
            0.30 + 0.55 * _gust(tg) * (0.5 + 0.5 * math.sin(tg * 9.0))
    gust = _gust(tg)
    for i, d in enumerate(DAUN):
        if not d:
            continue
        laju = 0.55 + 1.5 * gust
        span = 7.5
        x = 0.2 + ((tg * laju + i * 1.37) % span)
        y = 14.8 + (i % 4) * 0.70 + 0.35 * math.sin(tg * 0.9 + i * 2.1)
        z = 0.65 + (i % 3) * 0.75 + 0.30 * math.sin(tg * 1.7 + i * 1.7)
        d.location = (x, y, z)
        d.rotation_euler = (tg * (1.2 + i * 0.23),
                            tg * (0.9 + i * 0.17), i * 1.1)
        _prop_tampil(d, True)

def _jalan_pose(r, s, tg, bawa=None, lari=False):
    """Kaki bergantian terangkat-menapak, fase dari jarak s (m):
    satu langkah penuh tiap 0,68 m jalan / 0,60 m lari, lutut
    menekuk saat mengayun, lengan berlawanan (kecuali membawa)."""
    _pose_berdiri(r); d = _parts(r)
    langkah = 0.60 if lari else 0.68
    ph = math.pi * s / langkah * 2 / 2  # pi per langkah
    ph = math.pi * s / (langkah / 2) / 2
    fase, kos = math.sin(ph), math.cos(ph)
    amp = 52 if lari else 34
    d["kaki_kiri"].rotation_euler = (math.radians(-amp * fase), 0, 0)
    d["kaki_kanan"].rotation_euler = (math.radians(amp * fase), 0, 0)
    for k, phk in (("lutut_kiri", ph), ("lutut_kanan", ph + math.pi)):
        if k in d:
            d[k].rotation_euler = (math.radians(
                (46 if lari else 38) * max(0.0, math.cos(phk))), 0, 0)
    if bawa == "nampan":
        d["lengan_kiri"].rotation_euler = (math.radians(-64),
                                           math.radians(16), 0)
        d["lengan_kanan"].rotation_euler = (math.radians(-64),
                                            math.radians(-16), 0)
    elif bawa == "teko":
        d["lengan_kiri"].rotation_euler = (
            math.radians(-26 * fase), math.radians(14), 0)
        d["lengan_kanan"].rotation_euler = (math.radians(-40),
                                            math.radians(-20), 0)
    elif bawa == "tikar":
        d["lengan_kiri"].rotation_euler = (
            math.radians(-26 * fase), math.radians(16), 0)
        d["lengan_kanan"].rotation_euler = (math.radians(-150),
                                            math.radians(-52), 0)
    else:
        ayun = 40 if lari else 28
        d["lengan_kiri"].rotation_euler = (
            math.radians(ayun * fase), math.radians(13), 0)
        d["lengan_kanan"].rotation_euler = (
            math.radians(-ayun * fase), math.radians(-13), 0)
    for k in ("siku_kiri", "siku_kanan"):
        if k in d:
            d[k].rotation_euler = (math.radians(-12 - 4 * fase), 0, 0)
    d["badan"].location = (0, 0, 0.55 + (0.030 if lari else 0.018)
                           * abs(kos) - 0.008)
    d["badan"].rotation_euler = (math.radians(13 if lari else 7), 0,
                                 math.radians(3.5 * fase))
    d["kepala"].rotation_euler = (
        math.radians(-4 + 3 * math.sin(ph - 0.7)), 0,
        math.radians(-4.5 * fase))
    _set_expr(r, "senyum")
    terapkan_alis(r, "senyum", "biasa", tg)
    return ph




# IK tangan menggenggam tiang: grid-search sekali per aktor/
# target (pola tangan_ke still), di-cache; osilasi tekan kecil
# tiap frame, tangan tetap di tiang.
_IK_CACHE = {}
def _tangan_ke_cache(r, side, target):
    kunci = (r.name, side, target, tuple(round(v, 2)
             for v in r.location), round(r.rotation_euler.z, 3))
    if kunci in _IK_CACHE:
        return _IK_CACHE[kunci]
    d = _parts(r); arm = d["lengan_" + side]; elb = d["siku_" + side]
    elb.rotation_euler = (math.radians(-12), 0, 0)
    hand = [cc for cc in elb.children
            if cc.name.split('.')[0] == "tangan"][0]
    tgt = Vector(target); best = None
    # lengan tidak menyilang badan: kiri y>=0, kanan y<=0
    # (solusi menyilang menembus jilbab_dada Bu Mira, audit3)
    y_range = range(0, 171, 8) if side == "kiri" else range(-170, 1, 8)
    for x in (range(-170, -99, 8) if r.name == "AM_bu_mira" else range(-170, -19, 8)):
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
# target genggam tiang (kiri, kanan): permukaan tiang bambu
# r=0,036 di tepi tikar; tangan menempel sisi selatan tiang.
# dua tangan bertumpuk di tiang: kiri atas, kanan bawah;
# jarak bahu-target ~0,54m = panjang lengan stick (siku -12)
GRIP = {
    MAHMUD: ((2.84, 15.10, 1.40), (2.84, 15.08, 1.02)),
    MIRA: ((2.90, 12.24, 1.30), (2.82, 12.36, 1.30)),
}
def _grip_override(r, nama_aktor, tg):
    target = GRIP.get(nama_aktor)
    if not target:
        return
    d = _parts(r)
    # badan/kepala persis still sebelum IK: condong pose lib
    # menggeser bahu sampai tangan kanan tidak mencapai tiang
    d["badan"].rotation_euler = (math.radians(-9 + 1.5 * math.sin(tg * 2.4)), 0, 0)
    d["kepala"].rotation_euler = (math.radians(-8), 0, math.radians(-12))
    # Bu Mira berjilbab: osilasi grip dikecilkan + lengan digeser
    # keluar 2 derajat agar lengan atas kanan tidak menembus
    # jilbab_dada di puncak osilasi (audit final: 6 frame tembus
    # 13a/13b sebelum perbaikan ini).
    amp = 0.45 if nama_aktor == MIRA else 1.0
    for i, side in enumerate(("kiri", "kanan")):
        bx, by, _dist = _tangan_ke_cache(r, side, target[i])
        if nama_aktor == MIRA:
            by += 2.0 if side == "kiri" else -2.0
        fase = tg * 2.4 + i * math.pi
        d["lengan_" + side].rotation_euler = (
            math.radians(bx + amp * 1.6 * math.sin(fase)),
            math.radians(by + amp * 1.2 * math.cos(fase)), 0)
        if "siku_" + side in d:
            d["siku_" + side].rotation_euler = (
                math.radians(-12 - 2 * math.sin(fase)), 0, 0)
    # badan menekan tiang cekatan mengikuti irama tangan
    d["badan"].location.z += 0.010 * math.sin(tg * 2.4)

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
            (x, y, z), rot0 = AM_BASE[n]
            heading = math.degrees(rot0[2])
            seq, move, duduk = "diam", None, None
        ue = 0.12 * u + 0.88 * _halus5(u)
        r.scale = (1.0, 1.0, 1.0)
        if move:
            x += move[0] * ue; y += move[1] * ue
            if seq.startswith("jalan"):
                heading = math.degrees(math.atan2(move[0], -move[1]))
        r.location = (x, y, z)
        r.rotation_euler = (0, 0, math.radians(heading))
        pos_aktor[n] = ((x, y, z), heading)
        t_aktor = t + (_fase(n) * 0.73 if seq in (
            "tertawa", "sorak", "tepuk", "diam", "angguk", "paham",
            "pahami", "tenang", "lega", "lambai") else 0.0) \
            if n in stage else t + _fase(n) * 1.37
        if seq.startswith("jalan"):
            dist = math.hypot(move[0], move[1]) if move else 0
            _jalan_pose(r, dist * ue, tg)
            if seq == "jalan_kagum":
                _set_expr(r, "kaget")
                terapkan_alis(r, "kaget", "kaget", tg)
                _parts(r)["kepala"].rotation_euler = (
                    math.radians(-14 + 2 * math.sin(tg * 1.8)), 0,
                    math.radians(-12))
        else:
            terapkan_pose(r, seq, t_aktor, tg, duduk_tinggi=duduk)
            if seq in ("tancap", "pasang"):
                _grip_override(r, n, tg)
    for o in GIGI:
        _sembunyi(o, True)
    return pos_aktor

# ---------- cahaya pagi -> sore -> pagi ----------
def cahaya_update(p, tg):
    """p 0 pagi cerah -> 0,25 pagi naik -> 0,8 sore hangat
    (chunk 13) -> 0,12 pagi penutup. Matahari tenggara pagi,
    barat sore; langit gradasi menghangat saat sore."""
    sore = _ss((p - 0.45) / 0.35)
    if SUN:
        arah = Vector(_lerp3((-0.55, 0.42, -0.72),
                             (0.82, 0.30, -0.30), sore)).normalized()
        SUN.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
        SUN.data.energy = _lerp(5.2, 4.4, sore)
        SUN.data.color = _lerp3((1.0, 0.84, 0.60),
                                (1.0, 0.62, 0.34), sore)
    _ramp.color_ramp.elements[0].color = (
        *_lerp3((0.99, 0.80, 0.55), (0.98, 0.58, 0.30), sore), 1)
    _mid.color = (*_lerp3((0.55, 0.75, 1.0),
                          (0.62, 0.58, 0.92), sore), 1)
    _ramp.color_ramp.elements[1].color = (
        *_lerp3((0.20, 0.47, 0.96), (0.24, 0.36, 0.82), sore), 1)
    _bg.inputs[1].default_value = _lerp(1.10, 0.95, sore)
    scene.view_settings.exposure = _lerp(0.0, -0.08, sore)
    return sore

# elemen hidup: rumput/semak dekat halaman, awan, burung jauh
GOYANG = []
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name.startswith(("grass", "flower"))
                             or "semak" in o.name):
        p0 = o.matrix_world.translation
        if -10 < p0.x < 18 and 4 < p0.y < 24:
            GOYANG.append((o, tuple(o.rotation_euler)))
GOYANG = GOYANG[:160]
print("GOYANG rumput/semak halaman", len(GOYANG), flush=True)
def hidup(tg):
    gust = 0.65 + 0.7 * _gust(tg)
    for idx, (o, base) in enumerate(GOYANG):
        fase = idx * 2.39996
        hembus = (0.65 + 0.35 * math.sin(tg * 0.45 + fase * 0.13)) * gust
        g = (math.sin(tg * 1.35 + fase) * 0.016
             + math.sin(tg * 2.6 + fase * 1.7) * 0.006) * hembus
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7,
                            base[2] + g * 0.35)
    for r, x0 in AWAN:
        r.location.x = -40 + ((x0 + 40 + tg * 0.35) % 95)
    for r, sayap, fasa in BURUNG:
        ang = tg * 0.055 + fasa
        cx, cy = 4 + 15 * math.cos(ang), 34 + 9 * math.sin(ang)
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

_KHUSUS = ("AM_", "KM_", "km_", "DS_", "WL_", "PJ_",
           "HANTU_", "BL_", "Kamera")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    _cols = {c.name for c in _o.users_collection}
    if _khusus or "Aset_Mahmud_Kincir" in _cols:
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
    props_update(nama, u, tg, f)
    pipit_update(nama, u, tg)
    for n in cast:
        if n in AM:
            set_lipsync_cache(n, amp_lipsync(n, tg)
                              if n in DIALOG else 0.0)
    hidup(tg)
    pos, tgt = kamera_anim(gerak, u, loc, target, lens)
    return nama, chunk, cast, pos, tgt, utama, p_cahaya, u

def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][8]
    print("TOTAL_FRAME", total, "TIMELINE",
          "final" if _bobot_final() else "placeholder-naskah",
          "LIPSYNC_MODE", LIPSYNC_MODE, flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        nama = siapkan(f, tl, aktif)[0]
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

UTAMA_OBJEK = {
    "kincir": (Vector((2.58, 15.15, 1.20)), 1.24, 0.60),
    "kincir_biru": (Vector((2.62, 12.30, 1.12)), 1.18, 0.56),
    "tikar": (Vector((3.95, 15.15, 0.02)), 0.38, 0.62),
    "pipit": (Vector((3.95, 15.15, 0.95)), 0.80, 0.55),
    "pipit_atap": (Vector((6.80, 17.70, 3.15)), 0.85, 0.75),
}
# kotak subjek per shot CU tangan: genggaman + tiang, bukan rotor
UTAMA_SHOT = {
    "01b_tangan_menggenggam_tiang_cu":
        (Vector((2.82, 15.15, 0.45)), 0.85, 0.42),
    "13b_tangan_mira_tiang_biru_cu":
        (Vector((2.86, 12.30, 0.45)), 0.85, 0.42),
}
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
    for x in tl:
        nama, cast, utama = x[0], x[2], x[10]
        for frac in (0.15, 0.5, 0.85):
            f = int(x[7] + frac * (x[8] - x[7]))
            nama_f, chunk, cast_f, pos, tgt, utama_f, p_c, u = \
                siapkan(f, tl, aktif)
            bpy.context.view_layer.update()
            if nama in UTAMA_SHOT:
                pusat, tinggi, lebar = UTAMA_SHOT[nama]
                pusat = pusat.copy(); skala = 1.0; hadap = 1.0
            elif utama in UTAMA_OBJEK:
                pusat, tinggi, lebar = UTAMA_OBJEK[utama]
                pusat = pusat.copy(); skala = 1.0; hadap = 1.0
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
                pusat, skala, tinggi, lebar, hadap = None, 1.0, 0, 0, 1.0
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
    print("MARGIN_TERBURUK", round(margin_terburuk[0], 3),
          margin_terburuk[1], flush=True)
    print(f"FRAMING_RINGKAS margin_ndc_min={margin_min:.3f} "
          f"hadap_dot_min={hadap_min:.2f} "
          f"jarak_antaraktor_min={jarak_min_global:.2f}", flush=True)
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
    # tangan menggenggam tiang: jarak tangan ke sumbu tiang
    for nama, aktor, sumbu in (
            ("01a_mahmud_menancapkan_kincir", MAHMUD, (2.82, 15.15)),
            ("01b_tangan_menggenggam_tiang_cu", MAHMUD, (2.82, 15.15)),
            ("13a_mira_pasang_kincir_biru_sore", MIRA, (2.86, 12.30)),
            ("13b_tangan_mira_tiang_biru_cu", MIRA, (2.86, 12.30))):
        s0, s1 = TL[nama]
        dmin, dmaks = 9.9, 0.0
        for fr in range(s0, s1 + 1):
            siapkan(fr, tl, aktif)
            bpy.context.view_layer.update()
            for side in ("kiri", "kanan"):
                elb = _parts(AM[aktor])["siku_" + side]
                hand = [cc for cc in elb.children
                        if cc.name.split('.')[0] == "tangan"][0]
                hp = hand.matrix_world.translation
                dd = math.hypot(hp.x - sumbu[0], hp.y - sumbu[1])
                dmin = min(dmin, dd); dmaks = max(dmaks, dd)
        print(f"TANGAN_TIANG {nama} aktor={aktor} "
              f"jarak_sumbu_min={dmin:.3f}m maks={dmaks:.3f}m "
              f"(jari_tiang=0.036)", flush=True)
    # rotor kontinu: delta sudut per frame + batas shot
    delta = [THETA[f + 1] - THETA[f]
             for f in range(1, TOTAL_FRAME + 1)]
    batas = []
    for x in tl[1:]:
        f = x[7]
        batas.append((x[0], round(math.degrees(THETA[f] - THETA[f - 1]), 2)))
    print(f"ROTOR_KONTINU delta_frame_deg min="
          f"{math.degrees(min(delta)):.2f} maks="
          f"{math.degrees(max(delta)):.2f} "
          f"kecepatan_pagi={_kecepatan_angin(2.0):.2f}rad/dtk "
          f"angin_chunk08={_kecepatan_angin(T('08a_angin_kincir_berputar_cu') + 2.0):.2f} "
          f"penutup={_kecepatan_angin(TOTAL_DETIK - 1.0):.2f} "
          f"total_putaran={THETA[TOTAL_FRAME] / (2 * math.pi):.1f}",
          flush=True)
    print("ROTOR_BATAS_SHOT", batas, flush=True)
    # pipit: flap, kaki vs gabah/tikar, kabur ke barat
    flap_maks, kaki_min, tembus_gabah = 0.0, 9.9, 0
    x_awal_kabur, x_akhir_kabur = None, None
    for nama in ("06a_pipit_datang_mengincar", "06b_pipit_atas_gabah_cu",
                 "07a_pipit_hinggap_berputar",
                 "08a_angin_kincir_berputar_cu",
                 "09a_pipit_kabur_tertawa"):
        s0, s1 = TL[nama]
        for fr in range(s0, s1 + 1):
            siapkan(fr, tl, aktif)
            flap_maks = max(flap_maks, max(abs(v) for v in PIPIT_FLAP))
            for p in PIPIT_POS:
                if p is None:
                    continue
                kaki_z = p[2] - 0.14 * 1.25
                kaki_min = min(kaki_min, kaki_z)
                dalam_gabah = (2.87 <= p[0] <= 5.03
                               and 14.40 <= p[1] <= 15.90)
                if dalam_gabah and kaki_z < 0.10:
                    tembus_gabah += 1
            if nama.startswith("09a"):
                xs = [p[0] for p in PIPIT_POS if p]
                if xs:
                    if x_awal_kabur is None:
                        x_awal_kabur = sum(xs) / len(xs)
                    x_akhir_kabur = sum(xs) / len(xs)
    print(f"PIPIT flap_maks_deg={flap_maks:.0f} kaki_z_min={kaki_min:.3f} "
          f"tembus_gabah={tembus_gabah} kabur_x_rata "
          f"{x_awal_kabur:.2f}->{x_akhir_kabur:.2f}", flush=True)
    # jalan cucu 02b: jarak, ganti kaki, langkah/detik
    s0, s1 = TL["02b_cucu_kagum_jalan"]
    tanda, pos_awal, pos_akhir = [], None, None
    for fr in range(s0, s1 + 1):
        siapkan(fr, tl, aktif)
        r = AM[CUCU]
        if pos_awal is None:
            pos_awal = r.location.copy()
        pos_akhir = r.location.copy()
        rot = _parts(r)["kaki_kiri"].rotation_euler.x
        tanda.append(1 if rot > 0.05 else (-1 if rot < -0.05 else 0))
    tanda_nz = [x for x in tanda if x]
    ganti = sum(1 for a_, b_ in zip(tanda_nz, tanda_nz[1:]) if a_ != b_)
    jarak_jalan = (pos_akhir - pos_awal).length
    print(f"JALAN 02b jarak={jarak_jalan:.2f}m "
          f"ganti_kaki_depan={ganti} frame={s1-s0+1} "
          f"langkah_per_dtk={ganti / ((s1-s0+1)/FPS):.2f} "
          f"kecepatan={jarak_jalan / ((s1-s0+1)/FPS):.2f}m/dtk",
          flush=True)
    s0, s1 = TL["04b_mira_heran_cu"]; zs = []
    for fr in range(s0, s1 + 1, 3):
        siapkan(fr, tl, aktif)
        for expr, daftar in ALIS[MIRA].items():
            if daftar and not daftar[0][0].hide_render:
                zs.append(daftar[0][0].location.z)
    print(f"ALIS_GERAK mira rentang_z={max(zs)-min(zs):.3f}m "
          f"sampel={len(zs)}", flush=True)
    # kamera raycast dekat + aktor vs tiang kincir
    ray_dekat = []
    statis = [("tiang_kincir", Vector((2.82, 15.15)), 0.42),
              ("tiang_biru", Vector((2.86, 12.30)), 0.42)]
    dekat_statis = []
    for f in range(1, TOTAL_FRAME + 1, 12):
        nama, chunk, cast, pos, tgt, utama, p_c, u = siapkan(
            f, tl, aktif)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        asal = cam.matrix_world.translation.copy()
        arah = (tgt - asal).normalized()
        hit, pos_hit, *_ = scene.ray_cast(dg, asal, arah, distance=40)
        if hit and (pos_hit - asal).length < 0.35:
            ray_dekat.append((f, nama, round((pos_hit - asal).length, 3)))
        for n in cast:
            if n not in AM:
                continue
            pp = Vector(AM[n].location.xy)
            for sn, sp, rmin in statis:
                dd = (pp - sp).length
                if dd < rmin:
                    dekat_statis.append((f, nama, n, sn, round(dd, 2)))
    print("AUDIT_RAYCAST_KAMERA_DEKAT", len(ray_dekat), ray_dekat[:12],
          flush=True)
    print("AUDIT_AKTOR_DEKAT_STATIS", len(dekat_statis),
          dekat_statis[:12], flush=True)
    # BVH jilbab lawan baju/lengan/rok semua frame berjilbab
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
        if not (x[2] & {MIRA, WULAN}):
            continue
        siapkan(fmid, tl, aktif)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for n in x[2]:
            if n not in AM:
                continue
            root = AM[n]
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
                        tembus.append((x[0], fmid, n, j.name,
                                       o.name, cnt))
    from collections import Counter
    print("AUDIT_JILBAB_SEMUA_FRAME DIPERIKSA", diperiksa,
          "TEMBUS", len(tembus),
          Counter(t[0] for t in tembus), tembus[:8], flush=True)
    # frame diam persen: hash transform semua frame
    def hash_frame(f):
        nama, chunk, cast, pos, tgt, utama, p_c, u = siapkan(
            f, tl, aktif, frame_set=False)
        bagian = [tuple(round(v, 4) for v in cam.location),
                  tuple(round(v, 4) for v in cam.rotation_euler),
                  round(cam.data.lens, 3),
                  round(THETA[min(f, TOTAL_FRAME + 1)], 4),
                  tuple(round(v, 3) for v in PIPIT_POS[0])
                  if PIPIT_POS[0] else (),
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
          "final" if _bobot_final() else "placeholder-naskah",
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
elif args and args[0] == "total":
    tl = timeline()
    print("TOTAL_FRAME", tl[-1][8], "SHOT", len(tl), "TIMELINE",
          "final" if _bobot_final() else "placeholder-naskah",
          "LIPSYNC_MODE", LIPSYNC_MODE)
    for x in tl:
        print("SHOTRANGE", x[0], x[7], x[8])
print("ANIMASI_SELESAI")
