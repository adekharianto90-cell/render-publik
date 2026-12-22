#!/usr/bin/env python3
"""Kenapa Setiap Sore Pak Tarno Selalu Mengikat Sapu Lidi di
Tiang Listrik? Animasi persis NASKAH.md: 15 chunk VO / 32 shot
vertikal 9:16, mulut Gang Kijan Desa Sei Rotan (tiang 2,4;29,
sapu 120 lidi kipas pipih ikatan rotan tali merah, papan
Gg KIJAN, motor matic merah, helm biru) sesuai still revisi
22 Des yang disetujui pengguna. Standar STANDAR-REFERENSI.md:
- benda jelas close-up 70-100% (sapu/papan/simpul/tali kuning/
  motor CU sudut berganti), framing rapat utama tidak terpotong/
  membelakangi (diaudit proyeksi NDC + dot hadap semua shot);
- gerakan cekatan pose menancap, transisi halus smootherstep
  0,45 dtk (pose_seq_halus), gestur kerja spesifik mengikat/
  mengangkat/menunjuk/naik motor, kepala memimpin, ekspresi
  >=6 variasi alis bergerak, VO+karakter ekspresif sinkron;
- dialog mulut bergerak envelope VO asli (lipsync.json:
  Wulan 03/10, Tarno 04/11, Joko 08), narasi Bodi mulut
  tertutup; tertawa kedua tangan ke atas + perut bergoyang +
  mulut berlubang tanpa gigi/blush;
- siku polos tekuk wajar -20..-4 diaudit semua frame, hijab
  bentuk pertama anti-tembus BVH semua frame, anti-tembus
  kecuali air, kamera tidak tembus (raycast), jalan melangkah
  kaki bergantian, motor maju kontinu roda berputar, sapu
  bergoyang lembut, elemen hidup awan/burung/kunang/rumput;
- cahaya sore -> magrib lampu praktis tiang/pagar jatuh ke
  wajah, langit bergradasi berawan, ritme shot bervariasi
  reaksi 1,3-1,6 dtk penjelasan 3,2-3,6 dtk.
Mode:
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu ~/workspace/desa-tetap.
"""
from mathutils import Euler, Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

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

# ---------- langit bergradasi berawan + matahari sore ----------
# Shader dunia: arah pandang -> gradasi z (horizon hangat di
# barat x<0 -> zenit biru) + awan noise bergerak pelan.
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
_ramp.color_ramp.elements[0].position = 0.455
_ramp.color_ramp.elements[0].color = (0.85, 0.45, 0.22, 1)
_ramp.color_ramp.elements[1].position = 0.70
_ramp.color_ramp.elements[1].color = (0.22, 0.45, 0.88, 1)
_mid = _ramp.color_ramp.elements.new(0.535)
_mid.color = (0.45, 0.62, 0.95, 1)
# z arah -1..1 -> 0..1 untuk ramp
_mz = nt.nodes.new('ShaderNodeMath'); _mz.operation = 'MULTIPLY_ADD'
_mz.inputs[1].default_value = -0.5; _mz.inputs[2].default_value = 0.5
nt.links.new(_sep.outputs['Z'], _mz.inputs[0])
nt.links.new(_mz.outputs[0], _ramp.inputs[0])
# kehangatan barat: faktor dari -x arah (barat) dekat horizon
_mx = nt.nodes.new('ShaderNodeMath'); _mx.operation = 'MULTIPLY'
_mx.inputs[1].default_value = 1.0
nt.links.new(_sep.outputs['X'], _mx.inputs[0])
_clampx = nt.nodes.new('ShaderNodeClamp')
nt.links.new(_mx.outputs[0], _clampx.inputs[0])
_warm = nt.nodes.new('ShaderNodeMixRGB'); _warm.blend_type = 'MIX'
_warm.inputs[2].default_value = (1.0, 0.52, 0.20, 1)
nt.links.new(_ramp.outputs[0], _warm.inputs[1])
_mfac = nt.nodes.new('ShaderNodeMath'); _mfac.operation = 'MULTIPLY'
_mfac.inputs[1].default_value = 0.45
nt.links.new(_clampx.outputs[0], _mfac.inputs[0])
nt.links.new(_mfac.outputs[0], _warm.inputs[0])
# awan: noise arah, hanya di atas horizon, tepi lembut
_map = nt.nodes.new('ShaderNodeMapping')
_map.inputs['Scale'].default_value = (2.2, 2.2, 5.0)
nt.links.new(_geo.outputs['Incoming'], _map.inputs[0])
_noise = nt.nodes.new('ShaderNodeTexNoise')
_noise.inputs['Scale'].default_value = 1.15
_noise.inputs['Detail'].default_value = 4.0
_noise.inputs['Roughness'].default_value = 0.75
nt.links.new(_map.outputs[0], _noise.inputs[0])
_cramp = nt.nodes.new('ShaderNodeValToRGB')
_cramp.color_ramp.elements[0].position = 0.52
_cramp.color_ramp.elements[0].color = (0, 0, 0, 1)
_cramp.color_ramp.elements[1].position = 0.74
_cramp.color_ramp.elements[1].color = (1, 1, 1, 1)
nt.links.new(_noise.outputs['Fac'], _cramp.inputs[0])
_cloudmix = nt.nodes.new('ShaderNodeMixRGB')
_cloudmix.inputs[2].default_value = (1.0, 0.88, 0.78, 1)
nt.links.new(_warm.outputs[0], _cloudmix.inputs[1])
_cfac = nt.nodes.new('ShaderNodeMath'); _cfac.operation = 'MULTIPLY'
_cfac.inputs[1].default_value = 0.52
nt.links.new(_cramp.outputs[0], _cfac.inputs[0])
nt.links.new(_cfac.outputs[0], _cloudmix.inputs[0])
_bg = nt.nodes.new('ShaderNodeBackground')
_bg.inputs[1].default_value = 0.62
nt.links.new(_cloudmix.outputs[0], _bg.inputs[0])
_out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(_bg.outputs[0], _out.inputs[0])

SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
        o.data.angle = math.radians(5.0)
    if o.name.startswith(("DS_", "WL_", "PJ_", "HANTU_", "BL_")) \
            or o.name.split('.')[0] == "gigi":
        o.hide_render = True
for _cn in ("Aset_Darto_Siram", "Aset_Horor_Ep1", "Aset_Horor_Ep2",
            "Aset_Horor_Ep3", "Aset_Horor_Ep4", "Aset_Joyo_Mangkuk",
            "Aset_Sawit_AsalMula", "Aset_Bebek_AsalMula",
            "Aset_Sawah_AsalMula", "Aset_Hantu_Desa",
            "Aset_Pemakaman_Tua", "Aset_Lilis_Tikar",
            "Aset_Bola_Rusli", "Aset_Lapangan_Bola",
            "Aset_Salim_Lampu_Gang"):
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


# ---------- lampu praktis magrib mulut gang (sesi ini) ----------
# Bola lampu di tiang listrik + lentera pagar timur: menyala
# hangat saat magrib, cahaya jatuh ke wajah dari depan-samping.
LENTERA = []
_m_bambu_l = mat_simple("BT_BambuLentera", (0.72, 0.58, 0.30), 0.85)
_m_atap_l = mat_simple("BT_AtapLentera", (0.35, 0.20, 0.10), 0.9)
# Tiang lampu WAJIB di tepi, bukan tengah jalan/gang (teguran
# pengguna 22 Des): jalan utama x -2..2, gang Kijan y 27,3..28,8.
# Lentera 1 di tepi selatan gang, lentera 2 di tepi barat jalan;
# lampu 0 menempel tiang listrik tepi timur jalan (2,4;29).
_LENTERA_POS = ((2.40, 28.58, 3.02, 62.0), (5.90, 27.02, 1.85, 44.0),
                (-2.38, 26.85, 1.95, 40.0))
for _i, (_lx, _ly, _lz, _lw) in enumerate(_LENTERA_POS):
    _root = G.empty(f"bt_lentera_{_i}", None, (_lx, _ly, 0))
    if _i:  # lentera pagar/jalan: tiang bambu + atap kerucut
        G.cyl(f"bt_lentera_tiang_{_i}", _root, (0, 0, _lz/2), 0.045, _lz,
              _m_bambu_l)
        G.cone(f"bt_lentera_atap_{_i}", _root, (0, 0, _lz+0.32), 0.34,
               0.0, 0.30, _m_atap_l)
    else:  # lampu tiang: lengan pendek dari tiang listrik
        G.cyl("bt_lampu_tiang_lengan", _root, (0, 0.21, _lz+0.18), 0.035,
              0.45, _m_atap_l, rot=(math.radians(90), 0, 0))
        G.cone("bt_lampu_tiang_tudung", _root, (0, 0, _lz+0.20), 0.30,
               0.02, 0.22, _m_atap_l)
    _m_bola = mat_simple(f"BT_BolaLentera_{_i}", (1.0, 0.72, 0.34),
                         0.4, emit=0.15)
    _bola = G.sphere(f"bt_lentera_bola_{_i}", _root, (0, 0, _lz),
                     (0.16, 0.16, 0.19), _m_bola, 20)
    _bola.visible_shadow = False
    _ld = bpy.data.lights.new(f"bt_cahaya_lentera_{_i}", 'POINT')
    _ld.energy = 0.0; _ld.color = (1.0, 0.70, 0.38)
    _ld.shadow_soft_size = 0.45
    _lo = bpy.data.objects.new(f"bt_cahaya_lentera_{_i}", _ld)
    scene.collection.objects.link(_lo)
    _lo.parent = _root; _lo.location = (0, 0, _lz)
    LENTERA.append((_root, _m_bola, _ld, _lw))

# awan gumpal utara (latar kamera menghadap utara) + burung
# sore + kunang-kunang magrib: elemen hidup, bangunan diam.
rng = random.Random(23)
AWAN = []
_m_awan = mat_simple("BT_AwanSore", (1.0, 0.94, 0.88), 1.0, 0.45,
                     alpha=0.34)
_AWAN_POS = ((-34, 52, 30), (-10, 58, 34), (16, 54, 31),
             (38, 60, 35), (-52, 44, 28))
for i, _apos in enumerate(_AWAN_POS):
    r = bpy.data.objects.new(f"bt_awan_{i}", None)
    scene.collection.objects.link(r)
    r.location = _apos
    for j in range(5):
        o = G.add_mesh(f"bt_awan_gumpal_{i}_{j}", "sphere", r,
                       (j * 3.4 - 6.8, rng.uniform(-1.0, 1.0),
                        rng.uniform(-0.4, 0.9)),
                       (5.5, 2.6, 0.38), material=_m_awan)
        o.visible_shadow = False
    AWAN.append((r, r.location.x))
BURUNG = []
_m_burung = mat_simple("BT_BurungSore", (0.10, 0.10, 0.14), 0.9)
for i in range(3):
    r = bpy.data.objects.new(f"bt_burung_{i}", None)
    scene.collection.objects.link(r)
    G.add_mesh(f"bt_burung_badan_{i}", "sphere", r, (0, 0, 0),
               (0.09, 0.20, 0.07), material=_m_burung)
    sayap = []
    for sx in (-1, 1):
        s = G.add_mesh(f"bt_burung_sayap_{i}_{sx}", "box", r,
                       (0.30 * sx, 0, 0.02), (0.55, 0.16, 0.015),
                       material=_m_burung)
        sayap.append(s)
    BURUNG.append((r, sayap, i * 2.1))
KUNANG = []
_m_kunang = mat_simple("BT_Kunang", (1.0, 0.85, 0.35), 0.3, 2.6)
for i in range(18):
    o = G.add_mesh(f"bt_kunang_{i}", "sphere", None, (2, 28, 1.0),
                   (0.016, 0.016, 0.016), material=_m_kunang)
    o.visible_shadow = False
    KUNANG.append((o, rng.uniform(-2, 8), rng.uniform(25.5, 31.5),
                   rng.uniform(0.5, 1.9), rng.uniform(0, 6.28)))
_m_matahari = mat_simple("BT_CakramMatahari", (1.0, 0.62, 0.25),
                         1.0, emit=2.2)
MATAHARI = G.sphere("bt_cakram_matahari", None, (-34, 44, 8.5),
                    (3.0, 3.0, 3.0), _m_matahari, 24)
MATAHARI.visible_shadow = False
_ld_fill = bpy.data.lights.new("bt_fill_wajah", 'POINT')
_ld_fill.energy = 0.0; _ld_fill.color = (1.0, 0.72, 0.42)
_ld_fill.shadow_soft_size = 0.6
FILL_WAJAH = bpy.data.objects.new("bt_fill_wajah", _ld_fill)
scene.collection.objects.link(FILL_WAJAH)
# lampu depan motor: titik cahaya mengikuti motor saat magrib
_ld_motor = bpy.data.lights.new("bt_lampu_motor", 'POINT')
_ld_motor.energy = 0.0; _ld_motor.color = (1.0, 0.82, 0.50)
_ld_motor.shadow_soft_size = 0.3
LAMPU_MOTOR = bpy.data.objects.new("bt_lampu_motor", _ld_motor)
scene.collection.objects.link(LAMPU_MOTOR)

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


TARNO, WULAN, DESI = "penonton_tarno", "bu_wulan", "penonton_bu_desi"
JOKO, ANAK, RATNA = "joko", "anak_ngaji2", "penonton_bu_ratna"
AMBIENT_SEQ = {n: "diam" for n in AM}

# ---------- shot list 15 chunk / 32 shot ----------
# shot(nama, chunk, cast, kamera, target, lensa, gerak_kamera
#      (dpos, dtgt, dlensa), bobot, fase_cahaya (p0,p1), utama)
# fase cahaya: 0 sore -> 0,55 senja -> 1 magrib lampu menyala.
# Kamera selatan menghadap utara (still revisi), framing rapat.
SHOTS = []
def shot(nama, chunk, cast, loc, target, lens, gerak, bobot,
         fase, utama):
    SHOTS.append((nama, chunk, set(cast), loc, target, lens,
                  gerak, bobot, fase, utama))
shot("01a_tarno_mengikat_sapu", 1, {TARNO}, (-0.75, 23.6, 1.55),
     (2.2, 28.3, 1.05), 37, ((0.35, 0.45, 0.05), (0.1, 0, 0.03), 3),
     3.4, (0.0, 0.06), TARNO)
shot("01b_tangan_simpul_cu", 1, {TARNO}, (0.35, 25.5, 1.35),
     (1.95, 28.3, 1.15), 48, ((0.3, 0.35, 0.04), (0, 0, 0.02), 4),
     1.5, (0.06, 0.09), "sapu")
shot("01c_tarno_reaksi_cu", 1, {TARNO}, (-0.2, 25.2, 1.5),
     (1.35, 28.0, 1.15), 50, ((0.32, 0.34, 0.04), (0, 0, 0.02), 4),
     1.4, (0.09, 0.12), TARNO)
shot("02a_sapu_kipas_cu", 2, set(), (0.85, 25.7, 1.25),
     (2.0, 28.3, 0.82), 40, ((0.35, 0.3, 0.06), (0, 0, 0.05), 3),
     3.2, (0.12, 0.17), "sapu")
shot("02b_tarno_angkat_sapu", 2, {TARNO}, (-0.95, 23.4, 1.55),
     (2.15, 28.15, 1.05), 36, ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3),
     2.6, (0.17, 0.22), TARNO)
shot("03a_wulan_heran_menunjuk", 3, {WULAN, DESI},
     (-1.25, 23.5, 1.55), (2.25, 28.3, 1.05), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 3.0, (0.22, 0.27), WULAN)
shot("03b_wulan_heran_cu", 3, {WULAN}, (-0.55, 24.5, 1.5),
     (0.95, 27.45, 1.15), 50, ((0.3, 0.32, 0.04), (0, 0, 0.02), 4),
     1.5, (0.27, 0.30), WULAN)
shot("04a_tarno_menjelaskan", 4, {TARNO, WULAN},
     (-1.25, 23.4, 1.55), (2.2, 28.25, 1.05), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 3.0, (0.30, 0.35), TARNO)
shot("04b_tarno_senyum_cu", 4, {TARNO}, (2.7, 25.1, 1.5),
     (1.3, 27.9, 1.18), 48, ((-0.3, 0.34, 0.04), (0, 0, 0.02), 4),
     1.6, (0.35, 0.38), TARNO)
shot("05a_gang_sempit_gelap", 5, {WULAN}, (-0.4, 24.2, 1.7),
     (3.9, 28.2, 0.9), 34, ((0.7, 0.4, 0.1), (0.5, 0, 0), 2),
     3.4, (0.38, 0.46), "papan")
shot("05b_papan_gg_kijan_cu", 5, set(), (1.05, 25.05, 1.3),
     (2.78, 27.35, 1.12), 46, ((0.28, 0.3, 0.03), (0, 0, 0.02), 4),
     1.6, (0.46, 0.52), "papan")
shot("06a_motor_matic_datang", 6, {JOKO}, (3.9, 23.3, 1.6),
     (0.6, 27.3, 0.95), 36, ((-0.5, 0.45, 0.05), (-0.2, 0, 0.02), 3),
     3.2, (0.52, 0.68), JOKO)
shot("06b_motor_merah_cu", 6, {JOKO}, (2.2, 24.7, 1.15),
     (0.55, 27.6, 0.75), 46, ((-0.3, 0.35, 0.08), (0, 0, 0.05), 4),
     1.4, (0.68, 0.76), "motor")
shot("06c_joko_helm_cu", 6, {JOKO}, (2.25, 24.9, 1.55),
     (0.63, 27.6, 1.25), 48, ((0.3, 0.32, 0.04), (0, 0, 0.02), 4),
     1.5, (0.76, 0.84), JOKO)
shot("07a_sapu_kena_lampu_cu", 7, {JOKO}, (0.35, 25.3, 1.2),
     (2.0, 28.3, 0.9), 42, ((0.35, 0.32, 0.06), (0, 0, 0.04), 3),
     3.2, (0.84, 0.92), "sapu")
shot("07b_joko_lihat_sapu", 7, {JOKO}, (2.9, 24.4, 1.9),
     (0.7, 27.6, 1.25), 58, ((-0.3, 0.34, 0.04), (0, 0, 0.02), 4),
     1.4, (0.92, 0.97), JOKO)
shot("08a_joko_turun_tertawa", 8, {JOKO, TARNO},
     (-1.95, 23.45, 1.55), (1.8, 28.25, 1.05), 35,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 3.0, (0.97, 1.0), JOKO)
shot("08b_tarno_tertawa_cu", 8, {TARNO, JOKO}, (0.4, 25.7, 1.5),
     (1.85, 29.3, 1.15), 48, ((0.3, 0.34, 0.04), (0, 0, 0.02), 4),
     1.6, (1.0, 1.0), TARNO)
shot("09a_simpul_tali_merah_cu", 9, {TARNO}, (0.55, 25.6, 1.45),
     (2.05, 28.45, 1.1), 46, ((-0.3, 0.32, 0.05), (0, 0, 0.02), 4),
     3.0, (0.42, 0.38), "sapu")
shot("09b_tarno_ganti_tali", 9, {TARNO}, (-0.85, 23.7, 1.55),
     (2.2, 28.3, 1.05), 37, ((0.38, 0.45, 0.05), (0.1, 0, 0.02), 3),
     2.4, (0.38, 0.34), TARNO)
shot("10a_wulan_paham", 10, {WULAN, TARNO}, (-1.15, 23.6, 1.55),
     (2.1, 28.2, 1.05), 37, ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3),
     2.8, (0.34, 0.36), WULAN)
shot("10b_wulan_haru_cu", 10, {WULAN}, (-0.5, 24.55, 1.5),
     (0.85, 27.3, 1.15), 52, ((0.3, 0.32, 0.04), (0, 0, 0.02), 4),
     1.4, (0.36, 0.38), WULAN)
shot("11a_tarno_tunjuk_jauh", 11, {TARNO, WULAN},
     (-1.3, 23.5, 1.6), (2.25, 28.3, 1.05), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 2.8, (0.38, 0.40), TARNO)
shot("11b_sapu_dari_jauh_cu", 11, set(), (4.6, 25.4, 1.35),
     (2.0, 28.35, 0.95), 50, ((-0.32, 0.34, 0.05), (0, 0, 0.02), 4),
     1.5, (0.40, 0.42), "sapu")
shot("12a_tetangga_ikat_kuning", 12, {WULAN, ANAK, DESI},
     (5.7, 26.1, 1.55), (4.15, 29.45, 1.05), 37,
     ((0.4, 0.42, 0.05), (0.1, 0, 0.02), 3), 3.4, (0.30, 0.34), WULAN)
shot("12b_tali_kuning_cu", 12, {WULAN}, (5.9, 27.3, 0.95),
     (4.42, 29.6, 1.05), 38, ((0.28, 0.3, 0.04), (0, 0, 0.02), 4),
     1.5, (0.34, 0.38), "sapu2")
shot("13a_dua_penanda_bergoyang", 13, {TARNO, JOKO, WULAN, ANAK},
     (-2.4, 22.4, 1.8), (3.0, 28.8, 1.0), 32,
     ((0.45, 0.5, 0.08), (0.1, 0, 0.02), 2), 3.2, (0.55, 0.68), TARNO)
shot("13b_warga_melambai", 13, {TARNO, JOKO, WULAN, ANAK},
     (-0.6, 24.3, 1.55), (1.9, 28.3, 1.1), 42,
     ((0.35, 0.4, 0.05), (0.05, 0, 0.02), 3), 1.6, (0.68, 0.78), JOKO)
shot("14a_motor_masuk_gang_tepat", 14, {JOKO, TARNO},
     (4.1, 23.5, 1.6), (0.9, 27.7, 0.95), 36,
     ((-0.5, 0.45, 0.05), (-0.2, 0, 0.02), 3), 3.4, (0.90, 0.97), JOKO)
shot("14b_joko_berhenti_senyum_cu", 14, {JOKO, TARNO},
     (3.1, 24.6, 1.85), (1.15, 27.95, 1.25), 56,
     ((-0.3, 0.34, 0.04), (0, 0, 0.02), 4), 1.5, (0.97, 1.0), JOKO)
shot("15a_penutup_dua_penanda", 15, {TARNO, JOKO, WULAN, ANAK, DESI},
     (-2.5, 22.2, 1.85), (3.0, 28.85, 1.0), 32,
     ((0.45, 0.5, 0.08), (0.1, 0, 0.02), 2), 3.6, (1.0, 1.0), TARNO)
shot("15b_penutup_zoom_out_gang", 15, {TARNO, JOKO, WULAN, ANAK, DESI},
     (-1.2, 24.0, 1.9), (2.6, 28.6, 1.0), 36,
     ((-1.4, -2.2, 1.6), (0.2, 0.2, 0), -4), 2.8, (1.0, 1.0), None)
CU_SHOTS = {"01b_tangan_simpul_cu", "01c_tarno_reaksi_cu",
            "02a_sapu_kipas_cu", "03b_wulan_heran_cu",
            "04b_tarno_senyum_cu", "05b_papan_gg_kijan_cu",
            "06b_motor_merah_cu", "06c_joko_helm_cu",
            "07a_sapu_kena_lampu_cu", "07b_joko_lihat_sapu",
            "08b_tarno_tertawa_cu", "09a_simpul_tali_merah_cu",
            "10b_wulan_haru_cu", "11b_sapu_dari_jauh_cu",
            "12b_tali_kuning_cu", "14b_joko_berhenti_senyum_cu"}
REAKSI = {"01b_tangan_simpul_cu", "01c_tarno_reaksi_cu",
          "03b_wulan_heran_cu", "04b_tarno_senyum_cu",
          "05b_papan_gg_kijan_cu", "06b_motor_merah_cu",
          "06c_joko_helm_cu", "07b_joko_lihat_sapu",
          "08b_tarno_tertawa_cu", "10b_wulan_haru_cu",
          "11b_sapu_dari_jauh_cu", "12b_tali_kuning_cu",
          "13b_warga_melambai", "14b_joko_berhenti_senyum_cu"}
PENJELASAN = {"01a_tarno_mengikat_sapu", "02a_sapu_kipas_cu",
              "05a_gang_sempit_gelap", "06a_motor_matic_datang",
              "07a_sapu_kena_lampu_cu", "09a_simpul_tali_merah_cu",
              "12a_tetangga_ikat_kuning", "13a_dua_penanda_bergoyang",
              "14a_motor_masuk_gang_tepat", "15a_penutup_dua_penanda"}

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
DIALOG = {WULAN: [3, 10], TARNO: [4, 11], JOKO: [8]}
CHUNK_AKTOR = {3: WULAN, 4: TARNO, 8: JOKO, 10: WULAN, 11: TARNO}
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


# ---------- staging per shot ----------
# (x, y, z, heading_deg, seq, move(dx,dy)|None, duduk_tinggi|None)
# heading 0=selatan (ke kamera selatan), 90=timur, 180=utara.
# Posisi aktor persis still revisi; seq "motor" posisi mengikuti
# MOTOR_PATH, seq "jalan" melangkah kaki bergantian.
def S(x, y, heading, seq, move=None, duduk=None, z=0.05):
    return (x, y, z, heading, seq, move, duduk)
GRUP_AKHIR = {
    TARNO: S(1.15, 28.85, 12, "tertawa"),
    JOKO: S(1.35, 27.45, 20, "lambai"),
    WULAN: S(2.85, 28.60, 10, "tertawa"),
    ANAK: S(3.55, 27.95, -25, "lambai"),
    DESI: S(3.95, 30.05, 15, "tepuk"),
}
STAGE = {
 "01a_tarno_mengikat_sapu": {TARNO: S(1.42, 28.02, 48, "ikat")},
 "01b_tangan_simpul_cu": {TARNO: S(1.42, 28.02, 48, "ikat")},
 "01c_tarno_reaksi_cu": {TARNO: S(1.42, 28.02, 34, "tunjuk_sapu")},
 "02a_sapu_kipas_cu": {},
 "02b_tarno_angkat_sapu": {TARNO: S(1.30, 28.30, 42, "angkat_sapu")},
 "03a_wulan_heran_menunjuk": {
    WULAN: S(0.95, 27.45, 22, "heran"),
    DESI: S(1.85, 26.90, 10, "dengar_curiga")},
 "03b_wulan_heran_cu": {WULAN: S(0.95, 27.45, 22, "heran")},
 "04a_tarno_menjelaskan": {
    TARNO: S(1.30, 27.85, 40, "tunjuk_sapu"),
    WULAN: S(0.55, 27.10, 28, "dengar_curiga")},
 "04b_tarno_senyum_cu": {TARNO: S(1.30, 27.85, 30, "bicara")},
 "05a_gang_sempit_gelap": {
    WULAN: S(3.20, 28.55, 90, "jalan", move=(2.2, 0.10))},
 "05b_papan_gg_kijan_cu": {},
 "06a_motor_matic_datang": {JOKO: S(0.63, 27.60, 82, "motor")},
 "06b_motor_merah_cu": {JOKO: S(0.63, 27.60, 82, "motor")},
 "06c_joko_helm_cu": {JOKO: S(0.63, 27.60, 82, "motor")},
 "07a_sapu_kena_lampu_cu": {JOKO: S(0.63, 27.60, 82, "motor")},
 "07b_joko_lihat_sapu": {JOKO: S(0.63, 27.60, 82, "motor_lihat")},
 "08a_joko_turun_tertawa": {
    JOKO: S(1.45, 27.40, 18, "tertawa"),
    TARNO: S(1.85, 29.35, 10, "tertawa")},
 "08b_tarno_tertawa_cu": {
    TARNO: S(1.85, 29.35, 10, "tertawa"),
    JOKO: S(1.45, 27.40, 18, "sorak")},
 "09a_simpul_tali_merah_cu": {TARNO: S(1.42, 28.02, 48, "ikat")},
 "09b_tarno_ganti_tali": {TARNO: S(1.42, 28.02, 48, "ikat")},
 "10a_wulan_paham": {
    WULAN: S(0.85, 27.30, 28, "paham"),
    TARNO: S(1.35, 28.00, 38, "angguk")},
 "10b_wulan_haru_cu": {WULAN: S(0.85, 27.30, 28, "paham")},
 "11a_tarno_tunjuk_jauh": {
    TARNO: S(1.30, 27.85, 40, "tunjuk_sapu"),
    WULAN: S(0.55, 27.10, 28, "angguk")},
 "11b_sapu_dari_jauh_cu": {},
 "12a_tetangga_ikat_kuning": {
    WULAN: S(4.05, 29.05, 50, "ikat"),
    ANAK: S(4.95, 30.15, -20, "lambai"),
    DESI: S(3.15, 29.90, 40, "tepuk")},
 "12b_tali_kuning_cu": {WULAN: S(4.05, 29.05, 50, "ikat")},
 "13a_dua_penanda_bergoyang": {k: v for k, v in GRUP_AKHIR.items()
                               if k != DESI},
 "13b_warga_melambai": {k: v for k, v in GRUP_AKHIR.items()
                        if k != DESI},
 "14a_motor_masuk_gang_tepat": {
    JOKO: S(1.23, 28.00, 84, "motor"),
    TARNO: S(1.85, 29.35, 10, "lambai")},
 "14b_joko_berhenti_senyum_cu": {
    JOKO: S(1.23, 28.00, 84, "motor_lega"),
    TARNO: S(1.85, 29.35, 10, "lambai")},
 "15a_penutup_dua_penanda": dict(GRUP_AKHIR),
 "15b_penutup_zoom_out_gang": dict(GRUP_AKHIR),
}

# ---------- aset cerita: sapu, papan, motor, helm ----------
# Transform dikunci persis still revisi (blend bisa bergeser oleh
# produksi lain): sapu utama di sisi barat tiang, kipas pipih
# menghadap jalan; papan Gg KIJAN di mulut gang menghadap jalan.
SAPU = bpy.data.objects.get("BT_sapu_utama")
SAPU2 = bpy.data.objects.get("BT_sapu_tetangga")
TALI_MERAH = bpy.data.objects.get("BT_tali_ikat_tiang")
TALI_KUNING = bpy.data.objects.get("BT_tali_kuning_pagar")
GULUNGAN = bpy.data.objects.get("BT_gulungan_tali")
MOTOR = bpy.data.objects.get("BT_motor_ojek")
HELM = bpy.data.objects.get("BT_helm")
PAPAN = bpy.data.objects.get("GK_papan_gg_kijan")
SAPU_BASE = ((1.98, 28.30, 0.06), -38.0)
SAPU2_BASE = ((4.42, 29.62, 0.10), -45.0)
# motor: (mulai, selesai, rotz_deg, u_mulai, u_selesai); maju
# kontinu, roda berputar sebanding jarak, Joko mengikuti.
# Jalur SEJAJAR hadap motor (maju lokal +Y): titik mulai dihitung
# mundur dari titik akhir sepanjang arah hadap, supaya roda
# menggelinding searah gerak, bukan menyeret menyamping.
MOTOR_PATH = {
 "06a_motor_matic_datang": ((-1.246, 27.189), (0.45, 27.55), -78.0,
                            0.05, 0.95),
 "06b_motor_merah_cu": ((0.45, 27.55), (0.45, 27.55), -90.0, 0, 1),
 "06c_joko_helm_cu": ((0.45, 27.55), (0.45, 27.55), -90.0, 0, 1),
 "07a_sapu_kena_lampu_cu": ((0.45, 27.55), (0.45, 27.55), -90.0,
                            0, 1),
 "07b_joko_lihat_sapu": ((0.45, 27.55), (0.45, 27.55), -90.0, 0, 1),
 "08a_joko_turun_tertawa": ((0.35, 28.15), (0.35, 28.15), -84.0,
                            0, 1),
 "08b_tarno_tertawa_cu": ((0.35, 28.15), (0.35, 28.15), -84.0,
                          0, 1),
 "14a_motor_masuk_gang_tepat": ((-0.912, 27.604), (1.05, 27.95),
                                -80.0, 0.05, 0.95),
 "14b_joko_berhenti_senyum_cu": ((1.05, 27.95), (1.05, 27.95),
                                 -90.0, 0, 1),
}
# Belok masuk gang wajar: datang menyusuri jalan utama ke utara
# (x -0,85, hadap +Y), belok kanan mulus ke timur masuk mulut
# Gang Kijan. Kurva Bezier kuadrat; hadap motor = tangen kurva
# setiap frame, badan miring ke dalam belokan sebanding laju
# perubahan hadap. (P0, P1 kontrol, P2)
MOTOR_BELOK = {
 "06a_motor_matic_datang": ((-0.85, 25.90), (-0.85, 27.55),
                            (0.45, 27.55)),
 "14a_motor_masuk_gang_tepat": ((-0.85, 26.20), (-0.85, 27.95),
                                (1.05, 27.95)),
}
def _bezier(p, k):
    (ax, ay), (cx, cy), (bx, by) = p
    q = 1 - k
    return (q*q*ax + 2*q*k*cx + k*k*bx,
            q*q*ay + 2*q*k*cy + k*k*by)
def _bezier_tangen(p, k):
    (ax, ay), (cx, cy), (bx, by) = p
    return (2*(1-k)*(cx-ax) + 2*k*(bx-cx),
            2*(1-k)*(cy-ay) + 2*k*(by-cy))
def _bezier_panjang(p, k=1.0, n=200):
    tot, prev = 0.0, _bezier(p, 0.0)
    for i in range(1, n+1):
        cur = _bezier(p, k*i/n)
        tot += math.hypot(cur[0]-prev[0], cur[1]-prev[1]); prev = cur
    return tot
MOTOR_POS = [None]  # posisi motor frame ini (audit/hash)
# Roda: SEMUA bagian yang berputar (ban, velg, jari-jari velg,
# hub, cakram depan) originnya tepat di poros roda. Rotasi dasar
# tiap bagian dicatat sekali saat muat; putaran gelinding =
# rotasi murni sumbu X lokal motor (poros roda) dikomposisikan
# DI DEPAN rotasi dasar. Cara lama (Euler (0, 90deg, -jarak/R))
# memutar cakram ban/velg/hub mengelilingi sumbu tegak sesudah
# Y 90deg -> roda goyang seperti koin, dan jari-jari velg tidak
# ikut berputar sama sekali (teguran pengguna 22 Des 23:11).
RODA_NAMA = ("BT_ban", "BT_velg", "BT_jari_velg", "BT_hub",
             "BT_cakram_depan")
RODA_BASE = {}
if MOTOR:
    for _o in MOTOR.children_recursive:
        if _o.name.split('.')[0] in RODA_NAMA:
            RODA_BASE[_o.name] = tuple(_o.rotation_euler)
R_BAN = 0.30 * 1.05  # jari-jari ban x skala motor (dunia)
def _panjang_jalur(nama):
    if nama in MOTOR_BELOK:
        return _bezier_panjang(MOTOR_BELOK[nama])
    (ax, ay), (bx, by) = MOTOR_PATH[nama][0], MOTOR_PATH[nama][1]
    return math.hypot(bx - ax, by - ay)
# Odometer kontinu antar-shot: shot diam meneruskan sudut akhir
# shot jalan sebelumnya (tidak reset nol / melompat).
RODA_OFFSET = {}
_kum = 0.0
for _nm in MOTOR_PATH:
    RODA_OFFSET[_nm] = _kum
    _kum += _panjang_jalur(_nm)
def _prop_tampil(root, on):
    if not root:
        return
    for o in [root] + list(root.children_recursive):
        _sembunyi(o, not on)
def motor_update(nama, u, tg):
    """Motor + helm + lampu depan. Mengembalikan posisi motor."""
    if not MOTOR:
        return None
    if nama not in MOTOR_PATH:
        _prop_tampil(MOTOR, False); _prop_tampil(HELM, False)
        LAMPU_MOTOR.data.energy = 0.0
        MOTOR_POS[0] = None
        return None
    (ax, ay), (bx, by), rotz, u0, u1 = MOTOR_PATH[nama]
    _lin = max(0.0, min(1.0, (u - u0) / max(1e-6, u1 - u0)))
    k = 0.35 * _lin + 0.65 * _halus5(_lin) if u1 > u0 else 1.0
    miring = 0.0
    if nama in MOTOR_BELOK:
        kurva = MOTOR_BELOK[nama]
        x, y = _bezier(kurva, k)
        dx, dy = _bezier_tangen(kurva, k)
        # hadap motor sejajar arah gerak (tangen kurva)
        rotz = -math.degrees(math.atan2(dx, dy))
        # miring ke dalam belokan kanan, maks ~9 derajat di
        # tengah belokan, tegak lagi saat lurus/berhenti
        miring = math.radians(9.0) * math.sin(math.pi * k)
        jarak_tempuh = _bezier_panjang(kurva, k, 60)
    else:
        x, y = _lerp(ax, bx, k), _lerp(ay, by, k)
        jarak_tempuh = math.hypot(bx - ax, by - ay) * k
    _prop_tampil(MOTOR, True)
    MOTOR.location = (x, y, 0.0)  # ban tepat menempel tanah
    MOTOR.rotation_euler = (Matrix.Rotation(math.radians(rotz), 4, 'Z')
                            @ Matrix.Rotation(miring, 4, 'Y')
                            ).to_euler('XYZ')
    MOTOR.scale = (1.05, 1.05, 1.05)
    # Gelinding maju (+Y lokal): puncak roda bergerak +Y, jadi
    # sudut poros X = -jarak/R_BAN. Komposisi Rx(sudut) x dasar
    # menjaga bidang roda tetap tegak di porosnya, tanpa goyang.
    jarak = RODA_OFFSET[nama] + jarak_tempuh
    putar = Matrix.Rotation(-jarak / R_BAN, 4, 'X')
    for o in MOTOR.children_recursive:
        dasar = RODA_BASE.get(o.name)
        if dasar is not None:
            o.rotation_euler = (putar @ Euler(dasar).to_matrix()
                                .to_4x4()).to_euler('XYZ')
    MOTOR_POS[0] = (x, y, rotz)
    # lampu depan menyorot sapu saat magrib
    fx, fy = -math.sin(math.radians(rotz)), math.cos(math.radians(rotz))
    LAMPU_MOTOR.location = (x + fx * 0.75, y + fy * 0.75, 0.95)
    LAMPU_MOTOR.data.energy = 26.0
    return (x, y, rotz)
def helm_update(nama, u, tg, pos_joko):
    if not HELM:
        return
    if nama.startswith(("06", "07", "14")) and pos_joko:
        # helm biru pas di kepala Joko (tidak melayang)
        _prop_tampil(HELM, True)
        HELM.scale = (0.88, 0.88, 0.88)
        HELM.location = (pos_joko[0], pos_joko[1], 1.62)
        _hr = MOTOR_POS[0][2] if MOTOR_POS[0] else -90.0
        HELM.rotation_euler = (0, 0, math.radians(_hr))
    elif nama.startswith("08"):
        # helm dilepas, dipegang di samping badan Joko
        _prop_tampil(HELM, True)
        HELM.scale = (0.72, 0.72, 0.72)
        HELM.location = (1.02, 27.12, 0.70)
        HELM.rotation_euler = (math.radians(65), 0,
                               math.radians(-72))
    else:
        _prop_tampil(HELM, False)
def props_update(nama, u, tg):
    """Sapu bergoyang lembut (outline ikut), sapu kuning tampil
    mulai chunk 12, tali/gulungan/papan sesuai beat."""
    if PAPAN:
        PAPAN.location = (2.78, 27.32, 0.0)
        PAPAN.rotation_euler = (0, 0, math.radians(-10))
    goyang = 0.012 * math.sin(tg * 1.6) + 0.006 * math.sin(tg * 2.7)
    if SAPU:
        _prop_tampil(SAPU, True)
        if nama == "02b_tarno_angkat_sapu":
            # sapu diangkat cekatan di samping badan Tarno
            k = _halus5(u)
            SAPU.location = (1.90, 27.80, 0.10 + 0.14 * k)
            SAPU.rotation_euler = (math.radians(4 + 3 * math.sin(tg * 2.2)),
                                   math.radians(-6),
                                   math.radians(-38))
        else:
            SAPU.location = SAPU_BASE[0]
            SAPU.rotation_euler = (goyang, goyang * 0.6,
                                   math.radians(SAPU_BASE[1]))
        SAPU.scale = (1.55, 1.55, 1.55)
    _prop_tampil(TALI_MERAH, nama != "02b_tarno_angkat_sapu")
    _prop_tampil(GULUNGAN, nama in ("01a_tarno_mengikat_sapu",
                                    "01b_tangan_simpul_cu",
                                    "02b_tarno_angkat_sapu",
                                    "09a_simpul_tali_merah_cu",
                                    "09b_tarno_ganti_tali"))
    chunk = next(x[1] for x in SHOTS if x[0] == nama)
    tampil2 = chunk >= 12
    if SAPU2:
        _prop_tampil(SAPU2, tampil2)
        SAPU2.location = SAPU2_BASE[0]
        SAPU2.rotation_euler = (goyang * 0.8, goyang * 0.5,
                                math.radians(SAPU2_BASE[1]))
        SAPU2.scale = (1.55, 1.55, 1.55)
    _prop_tampil(TALI_KUNING, tampil2)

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


def _motor_pose(r, tg, lihat=False, lega=False):
    """Joko duduk di motor matic: badan condong, dua tangan ke
    grip stang, kaki di dek, kepala menoleh ke sapu saat lihat."""
    _pose_duduk(r, 0.78); d = _parts(r)
    _set_expr(r, "kaget" if lihat else "senyum")
    terapkan_alis(r, "kaget" if lihat else "senyum",
                  "kaget" if lihat else "haru", tg)
    d["badan"].rotation_euler = (math.radians(20), 0,
                                 math.radians(2 * math.sin(tg * 2.1)))
    d["badan"].location.z += 0.006 * math.sin(tg * 9.0)  # getar mesin
    for side, sgn in (("kiri", 1), ("kanan", -1)):
        d["lengan_" + side].rotation_euler = (
            math.radians(-62 + 3 * math.sin(tg * 2.4 + sgn)),
            math.radians(26 * sgn), 0)
        if "siku_" + side in d:
            d["siku_" + side].rotation_euler = (math.radians(-14), 0, 0)
    kepala_x = -16 if lihat else (-6 if lega else -2)
    kepala_z = -38 if lihat else -24
    d["kepala"].rotation_euler = (
        math.radians(kepala_x + 2 * math.sin(tg * 1.8)), 0,
        math.radians(kepala_z + 3 * math.sin(tg * 1.3)))
# IK tangan mengikat: grid-search sekali per aktor/target
# (pola tangan_ke still revisi), di-cache; osilasi kecil
# cekatan ditambah tiap frame, tangan tetap di tali.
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
    for x in range(-140, -39, 8):
        for y in range(-70, 71, 8):
            arm.rotation_euler = (math.radians(x), math.radians(y), 0)
            bpy.context.view_layer.update()
            dist = (hand.matrix_world.translation - tgt).length
            if best is None or dist < best[0]:
                best = (dist, x, y)
    _, bx, by = best
    for step in (2.0, 0.5):
        improved = True
        while improved:
            improved = False
            for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step)):
                arm.rotation_euler = (math.radians(bx + dx),
                                      math.radians(by + dy), 0)
                bpy.context.view_layer.update()
                dist = (hand.matrix_world.translation - tgt).length
                if dist < best[0] - 1e-6:
                    best = (dist, bx + dx, by + dy); bx, by = bx + dx, by + dy
                    improved = True
    _IK_CACHE[kunci] = (bx, by, best[0])
    print("IK_TANGAN", r.name, side, "jarak", round(best[0], 4),
          flush=True)
    return _IK_CACHE[kunci]
def _ikat_override(r, nama_aktor, tg):
    target = {"penonton_tarno": ((1.78, 28.18, 1.05),
                                 (1.90, 28.30, 1.30)),
              "bu_wulan": ((4.18, 29.40, 1.02),
                           (4.32, 29.52, 1.20))}.get(nama_aktor)
    if not target:
        return
    d = _parts(r)
    for i, side in enumerate(("kiri", "kanan")):
        bx, by, _dist = _tangan_ke_cache(r, side, target[i])
        fase = tg * 2.6 + i * math.pi
        d["lengan_" + side].rotation_euler = (
            math.radians(bx + 3.0 * math.sin(fase)),
            math.radians(by + 2.0 * math.cos(fase)), 0)
        if "siku_" + side in d:
            d["siku_" + side].rotation_euler = (
                math.radians(-12 - 3 * math.sin(fase)), 0, 0)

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
        if seq.startswith("motor") and MOTOR_POS[0]:
            mx, my, _rotz = MOTOR_POS[0]
            # pengendara sejajar hadap motor: posisi duduk lokal
            # (0, 0,19) diputar mengikuti hadap motor, heading
            # badan = -rotz (konvensi heading karakter)
            _r = math.radians(_rotz)
            x = mx - 0.19 * math.sin(_r)
            y = my + 0.19 * math.cos(_r)
            heading = -_rotz
            r.scale = (0.95, 0.95, 0.95)
        else:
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
            "lega") else 0.0) if n in stage else t + _fase(n) * 1.37
        if seq.startswith("motor"):
            _motor_pose(r, tg, lihat=(seq == "motor_lihat"),
                        lega=(seq == "motor_lega"))
        elif seq.startswith("jalan"):
            dist = math.hypot(move[0], move[1]) if move else 0
            _jalan_pose(r, dist * ue, tg)
        else:
            terapkan_pose(r, seq, t_aktor, tg, duduk_tinggi=duduk)
            if seq == "ikat":
                _ikat_override(r, n, tg)
    for o in GIGI:
        _sembunyi(o, True)
    return pos_aktor

# ---------- cahaya sore -> magrib ----------
def cahaya_update(p, tg):
    """p 0 sore cerah -> 1 magrib lampu praktis. Matahari barat
    daya turun + mengoranye, langit gradasi menggelap biru-ungu
    horizon tetap hangat, lentera menyala dari p>0,48."""
    if SUN:
        arah = Vector(_lerp3((0.58, 0.44, -0.46),
                             (0.94, 0.28, -0.14), p)).normalized()
        SUN.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
        SUN.data.energy = _lerp(3.4, 0.35, p)
        SUN.data.color = _lerp3((1.0, 0.83, 0.62), (1.0, 0.48, 0.24), p)
    _ramp.color_ramp.elements[0].color = (
        *_lerp3((0.85, 0.45, 0.22), (0.80, 0.32, 0.16), p), 1)
    _mid.color = (*_lerp3((0.45, 0.62, 0.95), (0.30, 0.34, 0.68), p), 1)
    _ramp.color_ramp.elements[1].color = (
        *_lerp3((0.22, 0.45, 0.88), (0.09, 0.15, 0.42), p), 1)
    _mfac.inputs[1].default_value = _lerp(0.22, 0.45, p)
    _cloudmix.inputs[2].default_value = (
        *_lerp3((1.0, 0.88, 0.78), (0.85, 0.55, 0.52), p), 1)
    _cfac.inputs[1].default_value = _lerp(0.52, 0.40, p)
    _bg.inputs[1].default_value = _lerp(0.58, 0.32, p)
    scene.view_settings.exposure = _lerp(0.0, -0.25, p)
    _map.inputs['Location'].default_value = (tg * 0.006, 0, 0)
    k = _ss((p - 0.48) / 0.42)
    MATAHARI.location = (-34, 44, _lerp(8.5, 1.6, p))
    _sembunyi(MATAHARI, p > 0.82)
    for i, (root, m_bola, ld, lw) in enumerate(LENTERA):
        kelip = 1 + 0.05 * math.sin(tg * 7.3 + i * 2.4)
        ld.energy = lw * k * kelip
        bs = [n for n in m_bola.node_tree.nodes
              if n.type == 'BSDF_PRINCIPLED'][0]
        bs.inputs["Emission Strength"].default_value = \
            (0.15 + 3.4 * k) * kelip
    return k

# elemen hidup: rumput/semak dekat lapangan, awan, burung, kunang
GOYANG = []
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name.startswith(("grass", "flower"))
                             or "semak" in o.name):
        p0 = o.matrix_world.translation
        if -10 < p0.x < 18 and 16 < p0.y < 42:
            GOYANG.append((o, tuple(o.rotation_euler)))
GOYANG = GOYANG[:160]
print("GOYANG rumput/semak gang", len(GOYANG), flush=True)
def hidup(tg, p_cahaya):
    for idx, (o, base) in enumerate(GOYANG):
        fase = idx * 2.39996
        hembus = 0.65 + 0.35 * math.sin(tg * 0.45 + fase * 0.13)
        g = (math.sin(tg * 1.35 + fase) * 0.016
             + math.sin(tg * 2.6 + fase * 1.7) * 0.006) * hembus
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7,
                            base[2] + g * 0.35)
    for r, x0 in AWAN:
        r.location.x = -58 + ((x0 + 58 + tg * 0.45) % 116)
    for r, sayap, fasa in BURUNG:
        ang = tg * 0.055 + fasa
        cx, cy = 2 + 15 * math.cos(ang), 36 + 9 * math.sin(ang)
        r.location = (cx, cy, 15.5 + 1.6 * math.sin(tg * 0.4 + fasa))
        r.rotation_euler = (0, 0, -ang)
        kepak = math.sin(tg * 7.0 + fasa * 3) * (1 - p_cahaya * 0.6)
        for j, s_ in enumerate(sayap):
            s_.rotation_euler = (0, math.radians(
                (28 * kepak) * (1 if j else -1)), 0)
        for o in [r] + list(r.children_recursive):
            _sembunyi(o, p_cahaya > 0.92)
    kk = _ss((p_cahaya - 0.55) / 0.35)
    for o, x0, y0, z0, fase in KUNANG:
        o.location = (x0 + 0.55 * math.sin(tg * 0.37 + fase),
                      y0 + 0.55 * math.cos(tg * 0.29 + fase * 1.7),
                      z0 + 0.28 * math.sin(tg * 0.83 + fase))
        kelip = 0.5 + 0.5 * math.sin(tg * 2.4 + fase * 3.1)
        s_ = (0.004 + 0.011 * kelip) * kk
        o.scale = (max(s_, 0.0001),) * 3
        _sembunyi(o, kk <= 0.01)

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

_KHUSUS = ("AM_", "BT_", "GK_", "bt_", "DS_", "WL_", "PJ_",
           "HANTU_", "BL_", "Kamera")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    _cols = {c.name for c in _o.users_collection}
    if _khusus or "Aset_Tarno_Sapu" in _cols \
            or "Aset_Gang_Kijan" in _cols:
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
    motor_update(nama, u, tg)
    pos_aktor = manusia_update(nama, cast, u, t, tg)
    props_update(nama, u, tg)
    helm_update(nama, u, tg,
                pos_aktor.get(JOKO, (None,))[0])
    for n in cast:
        if n in AM:
            set_lipsync_cache(n, amp_lipsync(n, tg)
                              if n in DIALOG else 0.0)
    hidup(tg, p_cahaya)
    pos, tgt = kamera_anim(gerak, u, loc, target, lens)
    _kanan = (tgt - pos).cross(Vector((0, 0, 1)))
    _kanan.normalize() if _kanan.length else None
    FILL_WAJAH.location = pos + _kanan * 0.8 + Vector((0, 0, 0.25))
    FILL_WAJAH.data.energy = (18.0 * _ss((p_cahaya - 0.35) / 0.5)
                              if nama in CU_SHOTS else 0.0)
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
    # framing utama + hadap + jarak antar-aktor + gigi + cahaya wajah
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
            if utama in ("sapu", "sapu2", "papan", "motor"):
                _obj = {"sapu": SAPU, "sapu2": SAPU2,
                        "papan": PAPAN, "motor": MOTOR}[utama]
                pusat = _obj.location.copy()
                skala = 1.0
                tinggi = {"sapu": 1.48, "sapu2": 1.48,
                          "papan": 1.34, "motor": 1.15}[utama]
                hadap = 1.0
            elif utama and utama in AM:
                r = AM[utama]
                pusat = r.matrix_world.translation.copy()
                skala = r.scale[0] or 1.0
                tinggi = 1.70 * skala
                h = r.rotation_euler.z
                hadap_vec = Vector((math.sin(h), -math.cos(h)))
                ke_cam = (pos.xy - pusat.xy)
                hadap = hadap_vec.dot(ke_cam.normalized()) \
                    if ke_cam.length else 1.0
            else:
                pusat, skala, tinggi, hadap = None, 1.0, 0, 1.0
            if pusat is not None:
                arah_cam = (pos - pusat); arah_cam.z = 0
                arah_cam.normalize()
                sisi = Vector((-arah_cam.y, arah_cam.x, 0))
                lebar = 0.48 * skala if utama in AM else 0.55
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
    # sudut close-up tidak diulang identik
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
    # tangan Tarno menyentuh tali + motor masuk gang + jalan Wulan
    for nama in ("01a_tarno_mengikat_sapu", "09b_tarno_ganti_tali",
                 "12a_tetangga_ikat_kuning"):
        s0, s1 = TL[nama]; dmin = 9.9
        aktor = WULAN if nama.startswith("12") else TARNO
        target_tali = Vector((4.32, 29.52, 1.20)) \
            if nama.startswith("12") else Vector((1.90, 28.30, 1.30))
        for fr in range(s0, s1 + 1):
            siapkan(fr, tl, aktif)
            bpy.context.view_layer.update()
            for side in ("kiri", "kanan"):
                elb = _parts(AM[aktor])["siku_" + side]
                hand = [cc for cc in elb.children
                        if cc.name.split('.')[0] == "tangan"][0]
                dmin = min(dmin, (hand.matrix_world.translation
                                  - target_tali).length)
        print(f"TANGAN_TALI {nama} jarak_min={dmin:.3f}m", flush=True)
    for nama in ("06a_motor_matic_datang",
                 "14a_motor_masuk_gang_tepat"):
        s0, s1 = TL[nama]; xmax, xawal = -99, None
        for fr in range(s0, s1 + 1):
            siapkan(fr, tl, aktif)
            if MOTOR_POS[0]:
                if xawal is None:
                    xawal = MOTOR_POS[0][0]
                xmax = max(xmax, MOTOR_POS[0][0])
        print(f"MOTOR_MASUK {nama} x_awal={xawal:.2f} "
              f"x_maks={xmax:.2f}", flush=True)
    s0, s1 = TL["05a_gang_sempit_gelap"]
    tanda, pos_awal, pos_akhir = [], None, None
    for fr in range(s0, s1 + 1):
        siapkan(fr, tl, aktif)
        r = AM[WULAN]
        if pos_awal is None:
            pos_awal = r.location.copy()
        pos_akhir = r.location.copy()
        rot = _parts(r)["kaki_kiri"].rotation_euler.x
        tanda.append(1 if rot > 0.05 else (-1 if rot < -0.05 else 0))
    tanda_nz = [x for x in tanda if x]
    ganti = sum(1 for a_, b_ in zip(tanda_nz, tanda_nz[1:]) if a_ != b_)
    print(f"JALAN 05a jarak={(pos_akhir-pos_awal).length:.2f}m "
          f"ganti_kaki_depan={ganti} frame={s1-s0+1}", flush=True)
    s0, s1 = TL["03b_wulan_heran_cu"]; zs = []
    for fr in range(s0, s1 + 1, 3):
        siapkan(fr, tl, aktif)
        for expr, daftar in ALIS[WULAN].items():
            if daftar and not daftar[0][0].hide_render:
                zs.append(daftar[0][0].location.z)
    print(f"ALIS_GERAK wulan rentang_z={max(zs)-min(zs):.3f}m "
          f"sampel={len(zs)}", flush=True)
    # kamera raycast dekat + aktor vs tiang gawang/bangku/lentera
    ray_dekat = []
    statis = [("tiang_listrik", Vector((2.4, 29.0)), 0.55),
              ("sapu_utama", Vector((1.98, 28.30)), 0.55),
              ("papan_gg_kijan", Vector((2.78, 27.32)), 0.55),
              ("sapu_tetangga", Vector((4.42, 29.62)), 0.55),
              ("lentera_pagar", Vector((5.90, 27.55)), 0.55)]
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
             "lengan_stick_atas", "lengan_stick_bawah", "siku_bola", "rok", "rok_pinggang", "rok_lis_bawah")
    tembus, diperiksa = [], 0
    # 22 Des (pengguna: hijab masih menembus tubuh): BVH SEMUA
    # frame yang memuat pemakai hijab, bukan frame tengah saja
    for x in tl:
      for fmid in range(x[7], x[8] + 1):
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
            pj = {o.name: pohon(o, dg) for o in jilbab}
            for o in lawan:
                # pra-cek jarak pusat: lewati yang jelas jauh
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
    # frame diam persen: hash transform semua frame
    def hash_frame(f):
        nama, chunk, cast, pos, tgt, utama, p_c, u = siapkan(
            f, tl, aktif, frame_set=False)
        bagian = [tuple(round(v, 4) for v in cam.location),
                  tuple(round(v, 4) for v in cam.rotation_euler),
                  round(cam.data.lens, 3),
                  tuple(round(v, 4) for v in SAPU.location)
                  if SAPU else (),
                  tuple(round(v, 4) for v in MOTOR_POS[0])
                  if MOTOR_POS[0] else (),
                  round(SUN.data.energy, 4) if SUN else 0,
                  round(LENTERA[0][2].energy, 3)]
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
