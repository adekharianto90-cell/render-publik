#!/usr/bin/env python3
"""Kenapa Wasit Pak Rusli Selalu Menolak Gol di Menit Terakhir?

Animasi persis NASKAH.md: 17 chunk / 36 shot vertikal 9:16,
lapangan bola permanen Desa Sei Rotan (pusat -3;-54,5, gawang
timur x=8, bangku selatan y=-62,6, tikar y=-64,75) + 30 orang
lapangan + pepohonan + aset Aset_Bola_Rusli. Referensi
rqLAvldtd6A + 8qsUSELeDh4 kecuali aset/bentuk karakter:
- framing utama tidak terpotong/membelakangi (diaudit proyeksi
  NDC + dot hadap-kamera semua shot), sudut close-up tidak
  diulang identik (azimuth/elevasi/lensa CU diaudit berpasangan);
- lighting matahari sore dari barat daya jatuh ke wajah +
  langit bergradasi berawan (shader dunia: gradasi horizon
  hangat barat -> zenit biru + noise awan bergerak), magrib
  tidak muram rata: lampu praktis lentera bambu menyala hangat
  dari samping; transisi waktu visual sore->magrib di 13b
  (matahari turun, langit berubah, lampu menyala);
- ritme shot bervariasi via bobot timeline: reaksi cepat
  1,3-2 dtk, penjelasan 4,5-6,5 dtk, median ~2,9 dtk;
- ekspresi >=6 variasi alis bergerak (biasa/tegas/curiga/
  kaget/haru/sedih/tertawa/heran) di atas wajah gaya tetap;
- gestur kerja spesifik: menendang, kiper menangkap/melompat,
  meniup peluit (peluit terangkat ke mulut), mengangkat kartu
  kuning, membawa tikar gulung/nampan/teko, menggelar tikar;
- bola bergerak jadi pelaku: meluncur masuk gawang terlihat
  melewati garis x=8 tiga kali, memantul/menggelinding;
- jalan melangkah kaki bergantian fase dari jarak tempuh,
  posisi kontinu antar-shot jalan; tertawa kedua tangan ke
  atas + perut bergoyang + mulut berlubang tanpa gigi/blush;
- anti-tembus diaudit (jarak antar-aktor, kamera vs pohon/
  bangunan, BVH jilbab), lip-sync dialog envelope asli
  (lipsync.json), narasi Bodi mulut tertutup, frame diam
  diukur persen dari hash transform semua frame.
Mode:
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu ~/workspace/desa-tetap.
"""
import glob, json, math, os, random, sys
import bpy
from mathutils import Vector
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
    if o.name.startswith(("DS_", "WL_", "PJ_", "HANTU_")) \
            or o.name.split('.')[0] == "gigi":
        o.hide_render = True
for _cn in ("Aset_Darto_Siram", "Aset_Horor_Ep1", "Aset_Horor_Ep2",
            "Aset_Horor_Ep3", "Aset_Joyo_Mangkuk", "Aset_Sawit_AsalMula",
            "Aset_Bebek_AsalMula", "Aset_Sawah_AsalMula",
            "Aset_Hantu_Desa", "Aset_Pemakaman_Tua"):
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

# ---------- lampu praktis lentera bambu (sesi ini) ----------
# Tiga lentera: bangku selatan barat, bangku selatan timur,
# dekat gawang timur. Menyala hangat saat magrib, cahaya jatuh
# ke wajah dari samping/depan, bukan muram rata.
LENTERA = []
_m_bambu_l = mat_simple("RB_BambuLentera", (0.72, 0.58, 0.30), 0.85)
_m_atap_l = mat_simple("RB_AtapLentera", (0.35, 0.20, 0.10), 0.9)
# 22 Des: +2 lentera pengapit tikar (cahaya jatuh ke wajah
# duduk dari depan-samping) +1 lapangan timur-tengah (aksi
# magrib 14a-14c tidak lagi >10 m dari lampu praktis)
_LENTERA_POS = ((-7.0, -61.4, 1.85, 60.0), (1.0, -61.4, 1.85, 60.0),
                (9.7, -60.8, 1.85, 60.0), (-6.3, -63.5, 1.70, 46.0),
                (0.3, -63.5, 1.70, 46.0), (6.8, -61.8, 1.85, 60.0))
for _i, (_lx, _ly, _lz, _lw) in enumerate(_LENTERA_POS):
    _root = G.empty(f"rb_lentera_{_i}", None, (_lx, _ly, 0))
    G.cyl(f"rb_lentera_tiang_{_i}", _root, (0, 0, _lz/2), 0.045, _lz,
          _m_bambu_l)
    G.cyl(f"rb_lentera_ruas_{_i}", _root, (0, 0, _lz-0.35), 0.055, 0.07,
          _m_atap_l)
    G.cone(f"rb_lentera_atap_{_i}", _root, (0, 0, _lz+0.32), 0.34, 0.0,
           0.30, _m_atap_l)
    _m_bola = mat_simple(f"RB_BolaLentera_{_i}", (1.0, 0.72, 0.34),
                         0.4, emit=0.15)
    _bola = G.sphere(f"rb_lentera_bola_{_i}", _root, (0, 0, _lz),
                     (0.17, 0.17, 0.20), _m_bola, 20)
    _bola.visible_shadow = False
    _ld = bpy.data.lights.new(f"rb_cahaya_lentera_{_i}", 'POINT')
    _ld.energy = 0.0; _ld.color = (1.0, 0.70, 0.38)
    _ld.shadow_soft_size = 0.45
    _lo = bpy.data.objects.new(f"rb_cahaya_lentera_{_i}", _ld)
    scene.collection.objects.link(_lo)
    _lo.parent = _root; _lo.location = (0, 0, _lz)
    LENTERA.append((_root, _m_bola, _ld, _lw))

# awan gumpal utara (terlihat kamera menghadap utara) + burung
# sore + kunang-kunang magrib: elemen hidup, bangunan diam.
rng = random.Random(47)
AWAN = []
_m_awan = mat_simple("RB_AwanSore", (1.0, 0.94, 0.88), 1.0, 0.45,
                     alpha=0.34)
_AWAN_POS = ((-40, 34, 34), (-12, 42, 38), (18, 36, 35),
             (-34, -104, 33), (2, -108, 37), (30, -100, 34),
             (-72, -54, 32))
for i, _apos in enumerate(_AWAN_POS):
    r = bpy.data.objects.new(f"rb_awan_{i}", None)
    scene.collection.objects.link(r)
    r.location = _apos
    for j in range(5):
        o = G.add_mesh(f"rb_awan_gumpal_{i}_{j}", "sphere", r,
                       (j * 3.4 - 6.8, rng.uniform(-1.0, 1.0),
                        rng.uniform(-0.4, 0.9)),
                       (5.5, 2.6, 0.38), material=_m_awan)
        o.visible_shadow = False
    AWAN.append((r, r.location.x))
BURUNG = []
_m_burung = mat_simple("RB_BurungSore", (0.10, 0.10, 0.14), 0.9)
for i in range(3):
    r = bpy.data.objects.new(f"rb_burung_{i}", None)
    scene.collection.objects.link(r)
    G.add_mesh(f"rb_burung_badan_{i}", "sphere", r, (0, 0, 0),
               (0.09, 0.20, 0.07), material=_m_burung)
    sayap = []
    for sx in (-1, 1):
        s = G.add_mesh(f"rb_burung_sayap_{i}_{sx}", "box", r,
                       (0.30 * sx, 0, 0.02), (0.55, 0.16, 0.015),
                       material=_m_burung)
        sayap.append(s)
    BURUNG.append((r, sayap, i * 2.1))
KUNANG = []
_m_kunang = mat_simple("RB_Kunang", (1.0, 0.85, 0.35), 0.3, 2.6)
for i in range(20):
    o = G.add_mesh(f"rb_kunang_{i}", "sphere", None, (-3, -66, 1.0),
                   (0.016, 0.016, 0.016), material=_m_kunang)
    o.visible_shadow = False
    KUNANG.append((o, rng.uniform(-12, 6), rng.uniform(-68, -62),
                   rng.uniform(0.5, 1.9), rng.uniform(0, 6.28)))
_m_matahari = mat_simple("RB_CakramMatahari", (1.0, 0.62, 0.25),
                         1.0, emit=2.2)
MATAHARI = G.sphere("rb_cakram_matahari", None, (-38, -54, 7.5),
                    (3.2, 3.2, 3.2), _m_matahari, 24)
MATAHARI.visible_shadow = False
_ld_fill = bpy.data.lights.new("rb_fill_wajah", 'POINT')
_ld_fill.energy = 0.0; _ld_fill.color = (1.0, 0.72, 0.42)
_ld_fill.shadow_soft_size = 0.6
FILL_WAJAH = bpy.data.objects.new("rb_fill_wajah", _ld_fill)
scene.collection.objects.link(FILL_WAJAH)
# tikar gulung yang dibawa Yanto (sesi ini, motif sama tikar)
_m_roll_a = mat_simple("RB_TikarGulungMerah", (0.72, 0.18, 0.14), 0.95)
_m_roll_b = mat_simple("RB_TikarGulungKrem", (0.92, 0.82, 0.58), 0.95)
ROLL = G.empty("rb_tikar_gulung", None, (-9, -62, 1.2))
for _i in range(5):
    G.cyl(f"rb_tikar_gulung_seg_{_i}", ROLL, (-0.72 + _i * 0.36, 0, 0),
          0.14, 0.35, _m_roll_a if _i % 2 else _m_roll_b,
          rot=(0, math.radians(90), 0))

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

WASIT = "bola_wasit"
RUDI, GALIH, ILHAM = "bola_rudi", "bola_galih", "bola_ilham"
KRISNA, MADE, LUKMAN = "bola_krisna", "bola_made", "bola_lukman"
LAPANGAN = sorted(n for n in AM if n.startswith(("bola_",
                                                 "penonton_")))
AMBIENT_SEQ = {}
for _n in LAPANGAN:
    if _n.endswith(("andi", "krisna")):
        AMBIENT_SEQ[_n] = "kiper_siap"
    elif _n.startswith("bola_"):
        AMBIENT_SEQ[_n] = "siap"
    elif any(k in _n for k in ("tarno", "yanto", "ujang", "zaki")):
        AMBIENT_SEQ[_n] = "sorak"
    elif any(k in _n for k in ("desi", "lilis")):
        AMBIENT_SEQ[_n] = "tepuk"
    elif any(k in _n for k in ("sri", "ratna", "tuti")):
        # berjilbab: lengan tidak menembus kain dada
        AMBIENT_SEQ[_n] = "angguk"
    else:
        AMBIENT_SEQ[_n] = "diam"
AMBIENT_SEQ[WASIT] = "pinggang"

# ---------- shot list 17 chunk / 36 shot ----------
# shot(nama, chunk, cast, kamera, target, lensa, gerak_kamera
#      (dpos, dtgt, dlensa), bobot, fase_cahaya (p0,p1), utama)
# fase cahaya: 0 sore -> 0,55 senja -> 1 magrib lampu menyala.
SHOTS = []
def shot(nama, chunk, cast, loc, target, lens, gerak, bobot,
         fase, utama):
    SHOTS.append((nama, chunk, set(cast), loc, target, lens,
                  gerak, bobot, fase, utama))
ALL = set(LAPANGAN)
shot("01a_atas_lapangan_sore", 1, ALL, (10.5, -68.5, 9.5),
     (-4.5, -53.5, 0.3), 34, ((-1.6, 1.2, -1.2), (0.6, 0.4, 0), 2),
     3.6, (0.0, 0.04), None)
shot("01b_bola_masuk_gawang", 1, {RUDI, KRISNA, MADE, GALIH},
     (2.2, -63.4, 1.3), (5.8, -54.6, 0.75), 36,
     ((0.9, 0.7, -0.1), (0.7, 0, 0), 4), 2.9, (0.04, 0.08), RUDI)
shot("01c_rusli_peluit_tidak_sah", 1, {WASIT},
     (-5.0, -51.9, 1.35), (-3.5, -48.7, 1.08), 58,
     ((0.45, 0.35, 0.06), (0, 0, 0.04), 4), 1.45, (0.08, 0.11), WASIT)
shot("02a_rudi_protes_cu", 2, {RUDI, GALIH},
     (2.3, -56.9, 1.5), (3.7, -52.9, 1.05), 48,
     ((0.4, 0.4, 0.05), (0, 0, 0.03), 4), 2.7, (0.11, 0.14), RUDI)
shot("02b_rusli_tenang_garis", 2, {WASIT, RUDI},
     (-3.4, -55.6, 1.25), (-3.5, -50.8, 0.95), 46,
     ((0.7, 0.3, 0.08), (0.25, 0, 0), -2), 1.35, (0.14, 0.17), WASIT)
shot("03a_pemain_protes_garis", 3, {WASIT, RUDI, GALIH, ILHAM},
     (-4.2, -59.6, 1.35), (-4.0, -53.6, 0.9), 44,
     ((0.8, 0.45, 0.1), (0.3, 0, 0), 2), 3.5, (0.17, 0.20), RUDI)
shot("03b_kartu_kuning_cu", 3, {WASIT, RUDI},
     (0.7, -56.3, 1.2), (-1.9, -52.85, 1.15), 54,
     ((-0.35, 0.4, 0.10), (0, 0, 0.05), 5), 1.35, (0.20, 0.23), WASIT)
shot("04a_tendangan_berikutnya", 4, {GALIH, RUDI, LUKMAN},
     (0.2, -63.6, 1.2), (5.2, -55.6, 0.7), 42,
     ((1.4, 0.5, -0.05), (1.0, 0.2, 0), 2), 4.4, (0.23, 0.27), GALIH)
shot("04b_kiper_gagal_tangkap", 4, {KRISNA, MADE},
     (3.4, -60.8, 1.15), (7.2, -54.5, 0.8), 48,
     ((0.5, 0.5, -0.05), (0.3, 0, 0), 3), 1.5, (0.27, 0.30), KRISNA)
shot("04c_peluit_lagi_cu", 4, {WASIT},
     (-4.9, -52.6, 1.4), (-6.15, -49.9, 1.08), 60,
     ((-0.3, 0.35, -0.12), (0, 0, 0.03), 5), 1.4, (0.30, 0.33), WASIT)
shot("05a_bu_tuti_berbisik", 5, {"penonton_bu_tuti",
     "penonton_tarno"},
     (-7.9, -52.8, 1.4), (-7.85, -46.65, 0.95), 44,
     ((0.55, 0.4, 0.06), (0.2, 0, 0), 3), 2.6, (0.33, 0.36),
     "penonton_bu_tuti")
shot("05b_tarno_curiga_cu", 5, {"penonton_tarno",
     "penonton_bu_tuti"}, (-9.6, -51.2, 1.3),
     (-8.15, -46.7, 1.0), 42, ((0.35, 0.3, 0.03), (0.1, 0, 0.02), 2),
     1.8, (0.36, 0.39), "penonton_tarno")
shot("06a_rusli_pandang_matahari", 6, {WASIT},
     (-11.3, -54.7, 1.35), (-8.7, -50.9, 1.12), 50,
     ((0.55, 0.4, 0.14), (0, 0, 0.10), 3), 3.6, (0.39, 0.46), WASIT)
shot("06b_matahari_turun_wide", 6, ALL, (2.5, -63.8, 2.6),
     (-7.5, -52.5, 1.2), 38, ((-1.2, 0.6, 0.5), (-0.5, 0, 0.25), -2),
     2.7, (0.46, 0.55), WASIT)
shot("07a_anak_pulang_jalan", 7, {"penonton_anak_dika",
     "penonton_anak_salsa", "penonton_anak_rio", RUDI},
     (-0.9, -41.2, 1.72), (-0.9, -48.2, 0.9), 42,
     ((0.35, -0.9, 0.10), (0.1, -0.7, 0), 2), 3.2, (0.55, 0.62),
     "penonton_anak_dika")
shot("07b_lapangan_sepi", 7, {WASIT}, (1.8, -60.2, 1.6),
     (-2.6, -55.2, 0.85), 44, ((-0.9, 0.7, -0.2), (-0.2, 0, 0), 2),
     2.3, (0.62, 0.68), WASIT)
shot("08a_rusli_sendiri_bangku", 8, {WASIT},
     (-5.9, -59.0, 1.35), (-3.35, -62.35, 0.88), 52,
     ((0.5, 0.45, 0.06), (0.1, 0, 0.03), 4), 4.2, (0.68, 0.73), WASIT)
shot("08b_bola_diam_cu", 8, {WASIT}, (-0.75, -60.55, 0.45),
     (-1.68, -61.85, 0.28), 58, ((-0.3, 0.28, 0.05), (-0.15, 0, 0), 4),
     1.3, (0.73, 0.76), "bola")
shot("09a_rusli_bicara_sepi_cu", 9, {WASIT},
     (-0.85, -58.8, 1.32), (-3.3, -62.4, 1.0), 54,
     ((-0.42, 0.38, 0.05), (0, 0, 0.03), 5), 5.4, (0.76, 0.80), WASIT)
shot("10a_anak_bermain_suara", 10, {"penonton_anak_dika",
     "penonton_anak_salsa", "penonton_anak_rio", RUDI, WASIT},
     (-4.3, -62.8, 1.45), (-4.0, -57.2, 0.85), 46,
     ((0.8, 0.4, 0.08), (0.35, 0, 0), 2), 3.0, (0.80, 0.83),
     "penonton_anak_salsa")
shot("10b_rusli_haru_cu", 10, {WASIT}, (0.35, -63.1, 1.38),
     (-0.6, -59.7, 1.05), 48, ((0.4, 0.38, 0.05), (0, 0, 0.03), 4),
     2.1, (0.83, 0.85), WASIT)
shot("11a_bu_desi_bawa_nampan", 11, {"penonton_bu_desi"},
     (-6.4, -60.2, 1.35), (-8.0, -63.6, 0.9), 44,
     ((1.7, 0.15, 0.03), (1.9, 0.4, 0), 2), 2.9, (0.85, 0.87),
     "penonton_bu_desi")
shot("11b_yanto_bawa_tikar_teko", 11, {"penonton_yanto",
     "penonton_bu_lilis"}, (-6.2, -58.6, 1.5),
     (-9.0, -62.2, 0.9), 44, ((1.3, 0.2, 0.06), (1.7, 0.15, 0), 2),
     2.6, (0.87, 0.89), "penonton_yanto")
shot("12a_bu_desi_bicara", 12, {"penonton_bu_desi", WASIT},
     (-4.3, -58.8, 1.45), (-4.3, -63.0, 0.85), 40,
     ((0.55, 0.4, 0.06), (0.2, 0, 0.02), 3), 3.2, (0.89, 0.91),
     "penonton_bu_desi")
shot("12b_rusli_kaget_reaksi", 12, {WASIT},
     (-5.4, -58.7, 1.28), (-3.4, -62.4, 1.0), 54,
     ((0.38, 0.34, 0.04), (0, 0, 0.03), 4), 1.35, (0.91, 0.92), WASIT)
shot("13a_gelar_tikar", 13, {"penonton_yanto",
     "penonton_anak_rio", "penonton_bu_desi", WASIT},
     (1.6, -61.9, 1.55), (-3.6, -64.7, 0.5), 40,
     ((0.6, 0.5, -0.25), (0.15, 0, 0), 2), 1.7, (0.92, 0.96),
     "penonton_yanto")
shot("13b_transisi_sore_magrib", 13, {WASIT, RUDI, GALIH,
     "penonton_bu_desi", "penonton_yanto", "penonton_anak_salsa"},
     (0.2, -58.7, 2.0), (-3.3, -64.4, 0.75), 40,
     ((-0.6, -0.8, -0.35), (0, 0, 0.1), 3), 5.6, (0.55, 1.0), WASIT)
shot("14a_gol_sah_tendangan", 14, {RUDI, KRISNA, GALIH},
     (2.0, -63.2, 1.35), (5.9, -54.0, 0.8), 38,
     ((0.7, 0.6, -0.15), (0.5, 0, 0), 3), 3.3, (1.0, 1.0), RUDI)
shot("14b_rusli_angkat_tangan_sah", 14, {WASIT},
     (-0.9, -54.3, 1.35), (0.8, -50.65, 1.05), 56,
     ((0.45, 0.4, 0.06), (0, 0, 0.04), 4), 1.5, (1.0, 1.0), WASIT)
shot("14c_anak_sorak_tertawa", 14, {"penonton_anak_dika",
     "penonton_anak_salsa", "penonton_anak_rio", RUDI, GALIH},
     (-3.0, -64.9, 1.75), (-3.0, -56.6, 0.95), 38,
     ((0.5, 0.3, 0.05), (0.2, 0, 0), 2), 1.6, (1.0, 1.0),
     "penonton_anak_salsa")
shot("15a_rudi_tanya_sah_cu", 15, {RUDI, WASIT},
     (-3.75, -60.2, 1.35), (-3.75, -65.15, 0.72), 42,
     ((0.3, 0.3, 0.03), (0, 0, 0.02), 3), 1.9, (1.0, 1.0), RUDI)
shot("15b_rusli_senyum_reaksi", 15, {WASIT},
     (-4.6, -61.9, 1.25), (-3.05, -65.3, 0.8), 52,
     ((0.36, 0.34, 0.05), (0, 0, 0.03), 4), 1.7, (1.0, 1.0), WASIT)
shot("16a_rusli_bicara_gorengan", 16, {WASIT,
     "penonton_bu_desi", "penonton_yanto"},
     (-2.9, -59.8, 1.5), (-3.05, -64.9, 0.75), 36,
     ((-0.45, 0.42, 0.05), (-0.1, 0, 0.02), 4), 3.6, (1.0, 1.0), WASIT)
shot("16b_warga_tertawa_tikar", 16, {WASIT, RUDI, GALIH,
     "penonton_bu_desi", "penonton_yanto", "penonton_anak_salsa"},
     (-6.8, -59.2, 1.9), (-2.6, -64.6, 0.7), 40,
     ((0.65, 0.5, 0.15), (0.1, 0, 0), 2), 2.4, (1.0, 1.0), WASIT)
shot("17a_duduk_bersama_magrib", 17, {WASIT, RUDI, GALIH,
     "penonton_bu_desi", "penonton_yanto", "penonton_anak_salsa",
     "penonton_anak_dika", "penonton_bu_lilis"},
     (0.8, -58.9, 2.0), (-3.2, -64.5, 0.7), 42,
     ((0.8, 0.7, 0.35), (0.15, 0, 0), -2), 4.0, (1.0, 1.0), WASIT)
shot("17b_penutup_atas_lapangan", 17, ALL, (-3.0, -59.5, 2.4),
     (-3.0, -64.4, 0.7), 36, ((1.8, 3.8, 4.2), (0, -0.6, 0), -4),
     3.2, (1.0, 1.0), None)
CU_SHOTS = {"01c_rusli_peluit_tidak_sah", "02a_rudi_protes_cu",
            "03b_kartu_kuning_cu", "04c_peluit_lagi_cu",
            "05b_tarno_curiga_cu", "08b_bola_diam_cu",
            "09a_rusli_bicara_sepi_cu", "10b_rusli_haru_cu",
            "12b_rusli_kaget_reaksi", "15a_rudi_tanya_sah_cu",
            "15b_rusli_senyum_reaksi"}
REAKSI = {"01c_rusli_peluit_tidak_sah", "02b_rusli_tenang_garis",
          "03b_kartu_kuning_cu", "04b_kiper_gagal_tangkap",
          "04c_peluit_lagi_cu", "05b_tarno_curiga_cu",
          "08b_bola_diam_cu", "12b_rusli_kaget_reaksi",
          "14b_rusli_angkat_tangan_sah", "14c_anak_sorak_tertawa",
          "15b_rusli_senyum_reaksi"}
PENJELASAN = {"08a_rusli_sendiri_bangku", "13b_transisi_sore_magrib"}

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
DIALOG = {RUDI: [2, 15], "penonton_bu_tuti": [5], WASIT: [9, 10, 16],
          "penonton_bu_desi": [12]}
CHUNK_AKTOR = {2: RUDI, 5: "penonton_bu_tuti", 9: WASIT, 10: WASIT,
               12: "penonton_bu_desi", 15: RUDI, 16: WASIT}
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
def S(x, y, heading, seq, move=None, duduk=None, z=0.05):
    return (x, y, z, heading, seq, move, duduk)
TIKAR_DUDUK = {
    WASIT: S(-3.45, -65.35, 174, "bicara_haru", duduk=0.10, z=0.06),
    RUDI: S(-4.80, -65.30, 188, "tertawa", duduk=0.10, z=0.06),
    GALIH: S(-1.30, -65.30, 168, "tertawa", duduk=0.10, z=0.06),
    "penonton_bu_desi": S(-3.95, -64.12, 196, "tepuk", duduk=0.10,
                          z=0.06),
    "penonton_yanto": S(-1.90, -64.20, 164, "tertawa", duduk=0.10,
                        z=0.06),
    "penonton_anak_salsa": S(-2.85, -63.55, 180, "sorak", duduk=0.10,
                             z=0.06),
    "penonton_anak_dika": S(-5.05, -64.12, 200, "sorak", duduk=0.10,
                            z=0.06),
    "penonton_bu_lilis": S(-0.95, -64.12, 160, "tepuk", duduk=0.10,
                           z=0.06),
}
STAGE = {
 "01a_atas_lapangan_sore": {},
 "01b_bola_masuk_gawang": {
    RUDI: S(4.6, -55.6, 60, "tendang"),
    KRISNA: S(7.3, -53.5, -78, "kiper_dive"),
    MADE: S(5.9, -51.7, -55, "lari", move=(-0.7, -0.5)),
    GALIH: S(2.7, -57.7, 62, "lari", move=(0.9, 0.35))},
 "01c_rusli_peluit_tidak_sah": {
    WASIT: S(-3.5, -48.6, -24, "peluit_silang")},
 "02a_rudi_protes_cu": {
    RUDI: S(3.8, -52.8, -14, "protes"),
    GALIH: S(2.1, -51.5, -28, "kaget")},
 "02b_rusli_tenang_garis": {
    WASIT: S(-2.6, -50.2, -12, "pinggang"),
    RUDI: S(-4.5, -51.5, 34, "tunjuk")},
 "03a_pemain_protes_garis": {
    RUDI: S(-4.3, -53.9, 18, "protes"),
    GALIH: S(-5.8, -55.2, 6, "tunjuk_bawah"),
    ILHAM: S(-6.9, -52.7, 32, "kaget"),
    WASIT: S(-1.8, -52.8, -34, "pinggang")},
 "03b_kartu_kuning_cu": {
    WASIT: S(-1.8, -52.8, 28, "kartu"),
    RUDI: S(-3.5, -54.7, 52, "kaget")},
 "04a_tendangan_berikutnya": {
    GALIH: S(3.2, -57.8, 74, "tendang"),
    RUDI: S(1.5, -55.3, 64, "lari", move=(0.9, -0.3)),
    LUKMAN: S(7.7, -56.8, -102, "lari", move=(-0.6, 0.4))},
 "04b_kiper_gagal_tangkap": {
    KRISNA: S(7.4, -54.1, -72, "kiper_dive"),
    MADE: S(5.5, -52.1, -38, "kaget")},
 "04c_peluit_lagi_cu": {
    WASIT: S(-6.2, -49.8, 16, "peluit_silang")},
 "05a_bu_tuti_berbisik": {
    "penonton_bu_tuti": S(-8.6, -46.6, -18, "berbisik"),
    "penonton_tarno": S(-7.1, -46.7, -34, "dengar_curiga"),
    "penonton_samsul": S(-10.2, -46.7, 12, "kaget"),
    "penonton_anak_dika": S(-5.6, -46.6, -8, "diam")},
 "05b_tarno_curiga_cu": {
    "penonton_tarno": S(-7.1, -46.7, -26, "dengar_curiga"),
    "penonton_bu_tuti": S(-8.6, -46.6, 28, "berbisik")},
 "06a_rusli_pandang_matahari": {
    WASIT: S(-8.8, -50.8, -45, "lihat_matahari")},
 "06b_matahari_turun_wide": {
    WASIT: S(-8.8, -50.8, -40, "lihat_matahari")},
 "07a_anak_pulang_jalan": {
    "penonton_anak_dika": S(-1.3, -49.2, 176, "jalan",
                            move=(0.35, 2.15)),
    "penonton_anak_salsa": S(-2.7, -50.0, 182, "jalan",
                             move=(0.35, 2.15)),
    "penonton_anak_rio": S(0.15, -50.4, 172, "jalan",
                           move=(0.35, 2.15)),
    RUDI: S(2.3, -51.2, 178, "jalan", move=(0.3, 2.05))},
 "07b_lapangan_sepi": {WASIT: S(-3.0, -54.5, -14, "sedih")},
 "08a_rusli_sendiri_bangku": {
    WASIT: S(-3.4, -62.35, 210, "sedih", duduk=0.42)},
 "08b_bola_diam_cu": {
    WASIT: S(-3.4, -62.35, 192, "sedih", duduk=0.42)},
 "09a_rusli_bicara_sepi_cu": {
    WASIT: S(-3.4, -62.35, 162, "bicara_haru", duduk=0.42)},
 "10a_anak_bermain_suara": {
    "penonton_anak_dika": S(-5.7, -56.7, -6, "tertawa"),
    "penonton_anak_salsa": S(-4.2, -57.7, 4, "sorak"),
    "penonton_anak_rio": S(-6.2, -58.5, 58, "lari",
                           move=(0.8, 0.4)),
    RUDI: S(-2.9, -56.1, -16, "tertawa"),
    WASIT: S(-0.5, -59.7, -34, "haru")},
 "10b_rusli_haru_cu": {WASIT: S(-0.5, -59.7, -16, "haru")},
 "11a_bu_desi_bawa_nampan": {
    "penonton_bu_desi": S(-8.7, -63.9, 84, "jalan_nampan",
                          move=(1.95, 0.45))},
 "11b_yanto_bawa_tikar_teko": {
    "penonton_yanto": S(-9.5, -61.7, 80, "jalan_tikar",
                        move=(1.95, -0.4)),
    "penonton_bu_lilis": S(-10.7, -63.7, 84, "jalan_teko",
                           move=(1.95, 0.5))},
 "12a_bu_desi_bicara": {
    "penonton_bu_desi": S(-5.2, -63.2, 100, "bicara_nampan"),
    WASIT: S(-3.4, -62.35, 235, "kaget", duduk=0.42)},
 "12b_rusli_kaget_reaksi": {
    WASIT: S(-3.4, -62.35, 188, "kaget", duduk=0.42)},
 "13a_gelar_tikar": {
    "penonton_yanto": S(-5.4, -64.75, 92, "gelar",
                        move=(0.55, 0.1)),
    "penonton_anak_rio": S(-0.6, -64.75, -92, "gelar",
                           move=(-0.55, 0.1)),
    "penonton_bu_desi": S(-6.7, -63.6, 70, "bawa_nampan"),
    WASIT: S(-5.7, -62.38, 185, "diam", duduk=0.42)},
 "13b_transisi_sore_magrib": dict(TIKAR_DUDUK),
 "14a_gol_sah_tendangan": {
    RUDI: S(4.4, -53.3, 80, "tendang"),
    KRISNA: S(7.3, -55.9, -74, "kiper_dive"),
    GALIH: S(2.5, -51.8, 58, "lari", move=(0.9, -0.4))},
 "14b_rusli_angkat_tangan_sah": {
    WASIT: S(0.8, -50.6, -12, "angkat_sah")},
 "14c_anak_sorak_tertawa": {
    "penonton_anak_dika": S(-4.4, -57.0, -8, "sorak"),
    "penonton_anak_salsa": S(-3.0, -57.8, 2, "tertawa"),
    "penonton_anak_rio": S(-1.7, -57.0, 10, "sorak"),
    RUDI: S(-4.9, -56.4, -18, "tertawa"),
    GALIH: S(-1.1, -56.4, 14, "sorak")},
 "15a_rudi_tanya_sah_cu": {
    RUDI: S(-4.45, -65.30, 188, "bicara", duduk=0.10, z=0.06),
    WASIT: S(-3.0, -65.35, 172, "dengar_curiga", duduk=0.10,
             z=0.06)},
 "15b_rusli_senyum_reaksi": {
    WASIT: S(-3.0, -65.35, 205, "angguk", duduk=0.10, z=0.06)},
 "16a_rusli_bicara_gorengan": {
    WASIT: S(-3.0, -65.35, 178, "bicara_haru", duduk=0.10, z=0.06),
    "penonton_bu_desi": TIKAR_DUDUK["penonton_bu_desi"],
    "penonton_yanto": TIKAR_DUDUK["penonton_yanto"],
    RUDI: S(-4.45, -65.30, 192, "diam", duduk=0.10, z=0.06)},
 "16b_warga_tertawa_tikar": dict(TIKAR_DUDUK),
 "17a_duduk_bersama_magrib": dict(TIKAR_DUDUK),
 "17b_penutup_atas_lapangan": dict(TIKAR_DUDUK),
}
# 13b/16b/17a hanya sebagian TIKAR_DUDUK sesuai cast shot
for _nama in ("13b_transisi_sore_magrib", "16b_warga_tertawa_tikar",
              "17a_duduk_bersama_magrib"):
    _cast = next(x[2] for x in SHOTS if x[0] == _nama)
    STAGE[_nama] = {k: v for k, v in TIKAR_DUDUK.items()
                    if k in _cast}
STAGE["17b_penutup_atas_lapangan"] = {
    k: v for k, v in TIKAR_DUDUK.items()}
STAGE["17b_penutup_atas_lapangan"].update({
    "penonton_bu_nia": S(-5.4, -62.38, 186, "tepuk", duduk=0.42),
    "penonton_wahyu": S(-3.6, -62.38, 174, "diam", duduk=0.42),
    "penonton_bu_ratna": S(-0.2, -62.38, 182, "tepuk", duduk=0.42),
    "penonton_zaki": S(-1.3, -61.7, 168, "sorak"),
    "penonton_anak_rio": S(0.1, -60.8, 192, "sorak"),
})

# bola: (mulai, selesai, tinggi_busur, u_mulai, u_selesai)
# garis gawang timur x=8; bola melewatinya terlihat di 01b/04b/14a.
BOLA = bpy.data.objects.get("bola_pertandingan")
BOLA_PATH = {
 "01a_atas_lapangan_sore": ((0.5, -54.0), (3.4, -54.8), 0.30,
                            0.15, 0.85),
 "01b_bola_masuk_gawang": ((5.35, -55.25), (9.45, -54.55), 0.22,
                           0.42, 0.96),
 "02a_rudi_protes_cu": ((6.2, -53.4), (6.2, -53.4), 0, 0, 1),
 "03a_pemain_protes_garis": ((-2.9, -54.6), (-2.9, -54.6), 0, 0, 1),
 "04a_tendangan_berikutnya": ((3.95, -57.35), (7.55, -55.15), 0.85,
                              0.42, 1.0),
 "04b_kiper_gagal_tangkap": ((6.15, -55.65), (9.55, -54.35), 0.42,
                             0.05, 0.92),
 "06b_matahari_turun_wide": ((-3.0, -54.5), (-1.4, -55.2), 0.18,
                             0.2, 0.8),
 "07b_lapangan_sepi": ((-1.9, -55.7), (-1.15, -56.05), 0.0,
                       0.1, 0.9),
 "08a_rusli_sendiri_bangku": ((-1.7, -61.85), (-1.7, -61.85), 0,
                              0, 1),
 "08b_bola_diam_cu": ((-1.7, -61.85), (-1.62, -61.80), 0.0, 0, 1),
 "09a_rusli_bicara_sepi_cu": ((-1.7, -61.85), (-1.7, -61.85), 0,
                              0, 1),
 "10a_anak_bermain_suara": ((-5.0, -57.1), (-3.6, -56.6), 0.55,
                            0.15, 0.75),
 "14a_gol_sah_tendangan": ((5.15, -53.05), (9.45, -54.35), 0.34,
                           0.42, 0.96),
 "14c_anak_sorak_tertawa": ((-3.0, -56.4), (-2.2, -56.9), 0.30,
                            0.2, 0.8),
 "17a_duduk_bersama_magrib": ((-6.1, -63.9), (-6.1, -63.9), 0, 0, 1),
 "17b_penutup_atas_lapangan": ((-6.1, -63.9), (-6.1, -63.9), 0, 0, 1),
}
BOLA_DEFAULT = (-3.0, -54.5)
def bola_update(nama, u, tg):
    if not BOLA:
        return
    (ax, ay), (bx, by), arc, u0, u1 = BOLA_PATH.get(
        nama, (BOLA_DEFAULT, BOLA_DEFAULT, 0, 0, 1))
    k = _halus5((u - u0) / max(1e-6, u1 - u0)) if u1 > u0 else 1.0
    x, y = _lerp(ax, bx, k), _lerp(ay, by, k)
    z = 0.21 + arc * math.sin(math.pi * k)
    if arc > 0 and k > 0.85:  # pantulan kecil sesudah mendarat
        z += 0.07 * math.sin((k - 0.85) / 0.15 * math.pi)
    BOLA.location = (x, y, z)
    jarak = math.hypot(bx - ax, by - ay) * k
    BOLA.rotation_euler = (jarak / 0.16 * 0.7, 0,
                           -jarak / 0.16 * 0.45 + tg * 0.05)

# props Aset_Bola_Rusli + tikar gulung sesi
TIKAR = bpy.data.objects.get("BR_tikar")
NAMPAN = bpy.data.objects.get("BR_nampan_gorengan")
TEKO = bpy.data.objects.get("BR_teko_gelas")
def _prop_tampil(root, on):
    if not root:
        return
    for o in [root] + list(root.children_recursive):
        _sembunyi(o, not on)
def _ikut(actor_pos, heading_deg, maju, z):
    h = math.radians(heading_deg)
    # arah hadap: heading 0 = -Y, 90 = +X
    fx, fy = math.sin(h), -math.cos(h)
    return (actor_pos[0] + fx * maju, actor_pos[1] + fy * maju, z)
def props_update(nama, u, pos_aktor):
    # bawaan: semua prop tikar sembunyi sampai warga datang
    tampil_tikar = nama in ("13a_gelar_tikar",
                            "13b_transisi_sore_magrib",
                            "15a_rudi_tanya_sah_cu",
                            "15b_rusli_senyum_reaksi",
                            "16a_rusli_bicara_gorengan",
                            "16b_warga_tertawa_tikar",
                            "17a_duduk_bersama_magrib",
                            "17b_penutup_atas_lapangan")
    _prop_tampil(TIKAR, tampil_tikar)
    _prop_tampil(ROLL, nama in ("11b_yanto_bawa_tikar_teko",
                                "13a_gelar_tikar"))
    _prop_tampil(NAMPAN, nama in (
        "11a_bu_desi_bawa_nampan", "12a_bu_desi_bicara",
        "13a_gelar_tikar", "13b_transisi_sore_magrib",
        "15a_rudi_tanya_sah_cu", "16a_rusli_bicara_gorengan",
        "16b_warga_tertawa_tikar", "17a_duduk_bersama_magrib",
        "17b_penutup_atas_lapangan"))
    _prop_tampil(TEKO, nama in (
        "11b_yanto_bawa_tikar_teko", "13a_gelar_tikar",
        "13b_transisi_sore_magrib", "16a_rusli_bicara_gorengan",
        "16b_warga_tertawa_tikar", "17a_duduk_bersama_magrib",
        "17b_penutup_atas_lapangan"))
    if TIKAR and tampil_tikar:
        if nama == "13a_gelar_tikar":
            k = _halus5(u)
            TIKAR.scale = (0.22 + 0.78 * k, 1, 1)
            TIKAR.location = (-5.3 + 2.3 * (0.22 + 0.78 * k),
                              -64.75, 0.055)
        else:
            TIKAR.scale = (1, 1, 1)
            TIKAR.location = (-3.0, -64.75, 0.055)
    if NAMPAN:
        if nama == "11a_bu_desi_bawa_nampan" and \
                "penonton_bu_desi" in pos_aktor:
            p, h = pos_aktor["penonton_bu_desi"]
            NAMPAN.location = _ikut(p, h, 0.52, 0.82)
            NAMPAN.rotation_euler = (0, 0, math.radians(h))
        elif nama == "12a_bu_desi_bicara" and \
                "penonton_bu_desi" in pos_aktor:
            p, h = pos_aktor["penonton_bu_desi"]
            NAMPAN.location = _ikut(p, h, 0.52, 0.82)
            NAMPAN.rotation_euler = (0, 0, math.radians(h))
        elif nama == "13a_gelar_tikar":
            k = _halus5((u - 0.45) / 0.5)
            NAMPAN.location = _lerp3((-6.2, -62.8, 0.82),
                                     (-3.0, -64.75, 0.10), k)
            NAMPAN.rotation_euler = (0, 0, 0)
        else:
            NAMPAN.location = (-3.0, -64.75, 0.10)
            NAMPAN.rotation_euler = (0, 0, 0)
    if TEKO:
        if nama == "11b_yanto_bawa_tikar_teko" and \
                "penonton_bu_lilis" in pos_aktor:
            p, h = pos_aktor["penonton_bu_lilis"]
            TEKO.location = _ikut(p, h, 0.48, 0.55)
            TEKO.rotation_euler = (0, 0, math.radians(h))
        elif nama == "13a_gelar_tikar":
            TEKO.location = (-1.55, -64.55, 0.08)
        else:
            TEKO.location = (-1.55, -64.55, 0.08)
    if ROLL:
        if nama == "11b_yanto_bawa_tikar_teko" and \
                "penonton_yanto" in pos_aktor:
            p, h = pos_aktor["penonton_yanto"]
            ROLL.location = (p[0], p[1], 1.42)
            ROLL.rotation_euler = (0, 0, math.radians(h) + 0.25)
            ROLL.scale = (1, 1, 1)
        elif nama == "13a_gelar_tikar":
            k = _halus5(u)
            ROLL.location = (-5.45 + 4.4 * k, -64.75, 0.20)
            ROLL.rotation_euler = (0, 0, math.radians(90))
            s = max(0.08, 1 - k)
            ROLL.scale = (1, s, s)

# peluit + kartu wasit: pelaku bergerak
PELUIT = bpy.data.objects.get("peluit")
TALI = bpy.data.objects.get("tali_peluit")
KARTU = bpy.data.objects.get("kartu_kuning")
PELUIT_DADA = (0, -0.26, 0.18)
# skala RELATIF skala asli mesh (peluit 0,05/0,09/0,045;
# kartu 0,13/0,015/0,18): menimpa absolut = kotak raksasa
if PELUIT: PELUIT.scale = (0.095, 0.171, 0.086)
if KARTU: KARTU.scale = (0.273, 0.032, 0.378)
if NAMPAN: NAMPAN.scale = (1.45, 1.45, 1.45)
PELUIT_MULUT = (0, -0.42, 0.50)
def peluit_update(nama, u):
    if not PELUIT:
        return
    if nama in ("01c_rusli_peluit_tidak_sah", "04c_peluit_lagi_cu"):
        k = _halus5(u / 0.30) * (1 - _halus5((u - 0.62) / 0.30))
    elif nama == "14b_rusli_angkat_tangan_sah":
        k = _halus5(u / 0.28) * (1 - _halus5((u - 0.45) / 0.30))
    else:
        k = 0.0
    PELUIT.location = _lerp3(PELUIT_DADA, PELUIT_MULUT, k)
    PELUIT.rotation_euler = (math.radians(-18 * k), 0, 0)
    if TALI:
        _sembunyi(TALI, False)  # tali tetap terlihat saat terangkat
    if KARTU:
        _sembunyi(KARTU, nama != "03b_kartu_kuning_cu")

# ---------- gerak aktor: jalan melangkah, tendang, kiper ----------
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

def _tendang_pose(r, u, tg):
    """Ayunan kaki menendang: antisipasi kaki ke belakang,
    ayun cepat ke depan menyentuh bola di u~0,42, follow-through."""
    _pose_berdiri(r); d = _parts(r)
    if u < 0.38:
        k = _halus5(u / 0.38)
        kaki = _lerp(-8, 44, k); condong = _lerp(6, -4, k)
    elif u < 0.55:
        k = _halus5((u - 0.38) / 0.17)
        kaki = _lerp(44, -76, k); condong = _lerp(-4, 12, k)
    else:
        k = _halus5((u - 0.55) / 0.45)
        kaki = _lerp(-76, -16, k); condong = _lerp(12, 5, k)
    d["kaki_kanan"].rotation_euler = (math.radians(kaki), 0, 0)
    if "lutut_kanan" in d:
        d["lutut_kanan"].rotation_euler = (math.radians(
            42 * max(0.0, kaki) / 44.0 + 10), 0, 0)
    d["kaki_kiri"].rotation_euler = (math.radians(12), 0,
                                     math.radians(7))
    if "lutut_kiri" in d:
        d["lutut_kiri"].rotation_euler = (math.radians(16), 0, 0)
    d["lengan_kiri"].rotation_euler = (math.radians(-34),
                                       math.radians(56), 0)
    d["lengan_kanan"].rotation_euler = (math.radians(36),
                                        math.radians(-50), 0)
    d["badan"].location = (0, 0, 0.55 + 0.02 * math.sin(u * math.pi))
    d["badan"].rotation_euler = (math.radians(condong), 0,
                                 math.radians(9 * math.sin(u * 3.1)))
    d["kepala"].rotation_euler = (math.radians(12 - 14 * u), 0,
                                  math.radians(-6))
    _set_expr(r, "kaget")
    terapkan_alis(r, "kaget", "tegas", tg)

def _kiper_pose(r, u, tg):
    """Kiper melompat menangkap: siap, melompat menyamping
    tangan meraih bola, mendarat. Bola lewat di samping tangan
    (gagal menangkap) pada 01b/04b/14a."""
    _pose_berdiri(r); d = _parts(r)
    k = _halus5((u - 0.22) / 0.48)
    lompat = math.sin(math.pi * min(1.0, k * 1.08))
    d["badan"].location = (0, 0, 0.55 + 0.16 * lompat)
    d["badan"].rotation_euler = (math.radians(14 - 8 * k), 0,
                                 math.radians(26 * k))
    d["lengan_kiri"].rotation_euler = (
        math.radians(-48 - 62 * k), math.radians(42 - 18 * k), 0)
    d["lengan_kanan"].rotation_euler = (
        math.radians(-48 - 62 * k), math.radians(-42 + 18 * k), 0)
    for s_ in ("siku_kiri", "siku_kanan"):
        if s_ in d:
            d[s_].rotation_euler = (math.radians(-15 + 7 * k), 0, 0)
    d["kaki_kiri"].rotation_euler = (math.radians(-14 - 30 * k), 0,
                                     math.radians(16))
    d["kaki_kanan"].rotation_euler = (math.radians(12 + 34 * k), 0,
                                      math.radians(-16))
    for s_ in ("lutut_kiri", "lutut_kanan"):
        if s_ in d:
            d[s_].rotation_euler = (math.radians(26), 0, 0)
    d["kepala"].rotation_euler = (math.radians(-6 - 8 * k), 0,
                                  math.radians(-10 * k))
    _set_expr(r, "kaget" if k > 0.25 else "netral")
    terapkan_alis(r, "kaget" if k > 0.25 else "netral",
                  "kaget" if k > 0.25 else "tegas", tg)
    return lompat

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
            seq, move, duduk = AMBIENT_SEQ.get(n, "diam"), None, None
        ue = 0.12 * u + 0.88 * _halus5(u)
        if move:
            x += move[0] * ue; y += move[1] * ue
            if seq.startswith("jalan") or seq == "lari":
                heading = math.degrees(math.atan2(move[0], -move[1]))
        r.location = (x, y, z)
        r.rotation_euler = (0, 0, math.radians(heading))
        pos_aktor[n] = ((x, y, z), heading)
        # sorak/tepuk/tertawa grup tidak sinkron; gestur yang
        # terikat prop (peluit/kartu/angkat) tetap sefase shot
        t_aktor = t + (_fase(n) * 0.73 if seq in (
            "tertawa", "sorak", "tepuk", "diam", "angguk",
            "bicara_haru", "haru") else 0.0) \
            if n in stage else t + _fase(n) * 1.37
        if seq == "tendang":
            _tendang_pose(r, u, tg)
        elif seq == "kiper_dive":
            lompat = _kiper_pose(r, u, tg)
            r.location = (x - 0.30 * _halus5((u - 0.22) / 0.48),
                          y + 0.25 * _halus5((u - 0.22) / 0.48),
                          z + 0.22 * lompat)
            pos_aktor[n] = (tuple(r.location), heading)
        elif seq.startswith("jalan") or seq == "lari":
            dist = math.hypot(move[0], move[1]) if move else 0
            bawa = {"jalan_nampan": "nampan", "jalan_teko": "teko",
                    "jalan_tikar": "tikar"}.get(seq)
            _jalan_pose(r, dist * ue, tg, bawa=bawa,
                        lari=(seq == "lari"))
        elif seq == "bicara_nampan":
            terapkan_pose(r, "bawa_nampan", t_aktor, tg)
            d = _parts(r)
            kata = math.sin(tg * 2 * math.pi * 1.6)
            d["kepala"].rotation_euler = (
                math.radians(4 * kata), 0,
                math.radians(6 * math.sin(tg * 2 * math.pi * 0.8)))
        else:
            terapkan_pose(r, seq, t_aktor, tg, duduk_tinggi=duduk)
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
    MATAHARI.location = (-38, -54, _lerp(7.5, 1.2, p))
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
                             or "semak_lapangan" in o.name):
        p0 = o.matrix_world.translation
        if -22 < p0.x < 16 and -72 < p0.y < -40:
            GOYANG.append((o, tuple(o.rotation_euler)))
GOYANG = GOYANG[:160]
print("GOYANG rumput/semak lapangan", len(GOYANG), flush=True)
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
        cx, cy = -16 + 15 * math.cos(ang), -26 + 11 * math.sin(ang)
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

_KHUSUS = ("AM_", "BR_", "rb_", "DS_", "WL_", "PJ_", "HANTU_",
           "Kamera", "bola_pertandingan", "bola_cadangan")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    _cols = {c.name for c in _o.users_collection}
    if _khusus or "Aset_Lapangan_Bola" in _cols \
            or "Aset_Bola_Rusli" in _cols:
        if _o.name.startswith(("DS_", "WL_", "PJ_", "HANTU_")) \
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
            _sembunyi(o, hide_awal or (pos - tgt).length > 62)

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
    bola_update(nama, u, tg)
    props_update(nama, u, pos_aktor)
    peluit_update(nama, u)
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
                              if nama in CU_SHOTS or nama in (
                                  "08a_rusli_sendiri_bangku",
                                  "15a_rusli_tanya_sah_cu",
                                  "16a_rusli_bicara_gorengan") else 0.0)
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

# ---------- audit kunci wajib ----------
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
    for x in tl:
        nama, cast, utama = x[0], x[2], x[10]
        for frac in (0.15, 0.5, 0.85):
            f = int(x[7] + frac * (x[8] - x[7]))
            nama_f, chunk, cast_f, pos, tgt, utama_f, p_c, u = \
                siapkan(f, tl, aktif)
            bpy.context.view_layer.update()
            if utama == "bola":
                pusat = BOLA.matrix_world.translation.copy()
                skala, tinggi = 1.0, 0.34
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
                lebar = 0.48 * skala if utama != "bola" else 0.20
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
    # bola melewati garis gawang + peluit ke mulut + kartu terangkat
    for nama in ("01b_bola_masuk_gawang", "04b_kiper_gagal_tangkap",
                 "14a_gol_sah_tendangan"):
        s0, s1 = TL[nama]; xmax, f_cross = -99, None
        for f in range(s0, s1 + 1):
            siapkan(f, tl, aktif)
            bx = BOLA.location.x  # matrix_world bisa basi antar-shot
            xmax = max(xmax, bx)
            if f_cross is None and bx > 8.0:
                f_cross = f
        print(f"BOLA_GOL {nama} x_maks={xmax:.2f} garis=8.0 "
              f"frame_lewat={f_cross}", flush=True)
    for nama in ("01c_rusli_peluit_tidak_sah", "04c_peluit_lagi_cu",
                 "14b_rusli_angkat_tangan_sah"):
        s0, s1 = TL[nama]; dmin = 9.9
        for f in range(s0, s1 + 1):
            siapkan(f, tl, aktif)
            bpy.context.view_layer.update()
            mulut = AM[WASIT].matrix_world @ Vector((0, -0.37, 1.115))
            dmin = min(dmin, (PELUIT.matrix_world.translation
                              - mulut).length)
        print(f"PELUIT_MULUT {nama} jarak_min={dmin:.3f}m", flush=True)
    s0, s1 = TL["03b_kartu_kuning_cu"]; zmax = 0
    for f in range(s0, s1 + 1):
        siapkan(f, tl, aktif)
        bpy.context.view_layer.update()
        zmax = max(zmax, KARTU.matrix_world.translation.z)
    print(f"KARTU_KUNING z_maks={zmax:.2f}m tampil="
          f"{not KARTU.hide_render}", flush=True)
    # jalan melangkah: kaki bergantian + jarak tempuh 07a
    s0, s1 = TL["07a_anak_pulang_jalan"]
    tanda, pos_awal, pos_akhir = [], None, None
    for f in range(s0, s1 + 1):
        siapkan(f, tl, aktif)
        r = AM["penonton_anak_dika"]
        if pos_awal is None:
            pos_awal = r.location.copy()
        pos_akhir = r.location.copy()
        rot = _parts(r)["kaki_kiri"].rotation_euler.x
        tanda.append(1 if rot > 0.05 else (-1 if rot < -0.05 else 0))
    tanda_nz = [x for x in tanda if x]
    ganti = sum(1 for a, b in zip(tanda_nz, tanda_nz[1:]) if a != b)
    print(f"JALAN 07a jarak={(pos_akhir-pos_awal).length:.2f}m "
          f"ganti_kaki_depan={ganti} frame={s1-s0+1}", flush=True)
    # alis bergerak: rentang z alis wasit selama 09a
    s0, s1 = TL["09a_rusli_bicara_sepi_cu"]; zs = []
    for f in range(s0, s1 + 1, 3):
        siapkan(f, tl, aktif)
        for expr, daftar in ALIS[WASIT].items():
            if daftar and not daftar[0][0].hide_render:
                zs.append(daftar[0][0].location.z)
    print(f"ALIS_GERAK wasit rentang_z={max(zs)-min(zs):.3f}m "
          f"sampel={len(zs)}", flush=True)
    # kamera raycast dekat + aktor vs tiang gawang/bangku/lentera
    ray_dekat = []
    statis = [("gawang_timur_kiri", Vector((8, -56.3)), 0.55),
              ("gawang_timur_kanan", Vector((8, -52.7)), 0.55),
              ("gawang_barat_kiri", Vector((-14, -56.3)), 0.55),
              ("gawang_barat_kanan", Vector((-14, -52.7)), 0.55),
              ("lentera_barat", Vector((-7.0, -61.4)), 0.55),
              ("lentera_timur", Vector((1.0, -61.4)), 0.55),
              ("lentera_gawang", Vector((9.7, -60.8)), 0.55)]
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
    # BVH jilbab lawan baju/lengan/rok frame tengah shot berjilbab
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
                  tuple(round(v, 4) for v in BOLA.location),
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
