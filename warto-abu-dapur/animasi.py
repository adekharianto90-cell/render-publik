#!/usr/bin/env python3
"""Kenapa Pak Warto Selalu Menabur Abu Dapur di Sekeliling
Kandang Ayamnya? Animasi Desa Sei Rotan halaman kandang bambu
(6,55;20,30), lingkaran abu (4,60;20,30), rumah_02/03 latar:
15 chunk VO / 50 shot vertikal 9:16 @24fps, staging persis 10
still yang disetujui (~/workspace/desa-tetap/stills-pak-warto-abu,
skrip still_warto_abu.py), cast AM_pak_warto/AM_bu_mira/
AM_anak_ngaji1 cucu/AM_agus/AM_bu_wulan, aset permanen
Aset_Warto_Abu (WA_: kandang+pintu, 2 ember, 2 lingkaran abu,
12 ayam sayap berengsel, sarang+6 telur, kutu, papan kapur).
Standar STANDAR-REFERENSI.md (konon 23 Des) + gerbang gerak:
- hook papan kapur "ABU DAPUR?" terbaca utuh detik pertama
  (shot 01a khusus), hard cut median +-2 dtk, reaksi
  1,3-1,6 dtk, penjelasan 2,5-4,8 dtk (bobot placeholder
  diskala slot chunk timeline.json mulai_beat/durasi_beat,
  reaksi dibatasi <=1,65 dtk);
- benda jelas close-up 70-100% sudut berganti (papan/ember/
  taburan/lingkaran/kaki-sayap ayam/kutu/lantai/telur),
  framing rapat utama tidak terpotong/membelakangi
  (audit NDC + dot hadap semua shot);
- pose-to-pose cekatan transisi smootherstep 0,45 dtk,
  kepala memimpin, ekspresi >=6 variasi alis bergerak,
  tertawa mulut berlubang lidah merah muda tanpa gigi/blush
  kedua tangan ke atas perut bergoyang;
- dialog mulut envelope lipsync.json (Mira chunk 02, cucu
  03+06, Warto 09+14; key cucu dipetakan anak_ngaji1),
  narasi Bodi mulut tertutup;
- logika fisik: tangan kiri menggenggam gagang ember (IK,
  jarak diaudit; jalan bawa ember ember mengikuti tangan),
  tangan kanan menabur butir abu jatuh terbaca (partikel
  butir, bukan gumpalan), pintu kandang dibuka Warto lalu
  12 ayam berlarian melangkah nyata kaki menempel tanah
  sayap berengsel mengepak, mandi abu berguling miring kaki
  menendang butir abu beterbangan, kutu di bulu kaki di
  bawah menempel lalu pergi, Mira menabur ember sendiri
  sore, penutup Warto benar-benar memungut telur bersih
  dari sarang (telur mengikuti tangan, jarak diaudit);
- siku polos tekuk wajar diaudit semua frame, jilbab bentuk
  pertama membingkai wajah anti-tembus BVH semua frame,
  anti-tembus kecuali air, semak tidak menutup badan
  (raycast kamera), posisi kontinu antar-shot, elemen
  hidup bergerak (daun/awan/burung/rumput/ayam), hanya
  bangunan diam, tidak ada frame diam.
Mode:
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu
~/workspace/desa-tetap. timeline.json (mulai_beat/
durasi_beat/total_frame, bobot_detik bila terisi) +
lipsync.json dibaca dari folder script ini; tanpa timeline
final bobot placeholder naskah diskala total 105 dtk.
Contoh gerak 10 dtk HANYA InstaBox sesudah timeline final.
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
            "Aset_Gang_Kijan", "Aset_Horor_Ep5",
            "Aset_Kentongan_Jam3", "Aset_Motor_Beat",
            "Aset_Mahmud_Kincir"):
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
_m_awan = mat_simple("WA_AwanPagiAnim", (1.0, 0.99, 0.97), 1.0,
                     emit=0.70, alpha=0.98)
for i, _apos in enumerate(((16, 34, 11.0), (30, 20, 12.5),
                           (8, 44, 13.0), (38, 36, 10.5))):
    r = G.empty(f"wa_awan_{i}", None, _apos)
    for j in range(8):
        o = G.add_mesh(f"wa_awan_gumpal_{i}_{j}", "sphere", r,
                       (j * 2.6 - 9.1, rng.uniform(-1.2, 1.2),
                        rng.uniform(-0.4, 2.4)),
                       (4.6, 2.6, 2.3), material=_m_awan)
        o.visible_shadow = False
    AWAN.append((r, _apos[0]))
BURUNG = []
_m_burung = mat_simple("WA_BurungJauh", (0.12, 0.12, 0.16), 0.9)
for i in range(3):
    r = bpy.data.objects.new(f"wa_burung_{i}", None)
    scene.collection.objects.link(r)
    G.add_mesh(f"wa_burung_badan_{i}", "sphere", r, (0, 0, 0),
               (0.09, 0.20, 0.07), material=_m_burung)
    sayap = []
    for sx in (-1, 1):
        s = G.add_mesh(f"wa_burung_sayap_{i}_{sx}", "box", r,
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
# Hijab Claude v2 tanpa celah: gabungan shape key driver
# (depan+atas+diagonal+samping) pada pose tabur meledak jadi
# sayap raksasa (still fix 25 Des f1578) — batasi tiap kunci
# driver dilepas, nilai statis lembut supaya kain wajar.
for _n in ("bu_mira", "bu_wulan"):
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

# ---------- shot list 15 chunk VO / 50 shot ----------
# shot(nama, chunk, cast, kamera, target, lensa, gerak_kamera
#      (dpos, dtgt, dlensa), bobot, fase_cahaya (p0,p1), utama)
# fase cahaya: 0 pagi -> 0,2 pagi naik; chunk 10 sore 0,8
# (Mira menabur sore); chunk 11+ pagi lagi 0,12.
# Kamera barat menghadap timur (still disetujui), framing
# rapat, gerak dorong pelan lalu tahan, hard cut antar-shot.
SHOTS = []
def shot(nama, chunk, cast, loc, target, lens, gerak, bobot,
         fase, utama):
    SHOTS.append((nama, chunk, set(cast), loc, target, lens,
                  gerak, bobot, fase, utama))
shot("01a_hook_papan_kapur_cu", 1, set(),
     (2.35, 16.35, 1.32), (5.48, 18.92, 1.00), 36,
     ((0.22, 0.20, 0.03), (0, 0, 0.02), 2), 2.4, (0.0, 0.02), "papan")
shot("01b_warto_jalan_bawa_ember", 1, {WARTO, CUCU},
     (-0.95, 15.65, 1.75), (4.45, 20.10, 0.92), 31,
     ((0.35, 0.4, 0.05), (0.08, 0, 0.03), 3), 2.6, (0.02, 0.04), WARTO)
shot("01c_warto_tabur_lingkaran", 1, {WARTO, CUCU},
     (-0.95, 15.65, 1.75), (4.45, 20.10, 0.92), 31,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.03), 3), 2.8, (0.04, 0.06), WARTO)
shot("01d_ember_abu_cu", 1, {WARTO},
     (1.70, 17.41, 1.20), (3.35, 19.15, 0.78), 44,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 2.0, (0.06, 0.07), "ember")
shot("01e_taburan_jatuh_tanah_cu", 1, {WARTO},
     (2.15, 18.05, 0.85), (3.85, 19.55, 0.35), 46,
     ((0.28, 0.3, 0.04), (0, 0, 0.02), 4), 1.4, (0.07, 0.08), "lingkaran")
shot("02a_mira_heran_dialog", 2, {MIRA, WARTO},
     (-0.55, 16.05, 1.60), (4.20, 19.95, 0.95), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 2.8, (0.08, 0.10), MIRA)
shot("02b_mira_heran_cu", 2, {MIRA},
     (1.22, 16.58, 1.50), (3.55, 18.60, 1.18), 46,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 1.5, (0.10, 0.11), MIRA)
shot("02c_lingkaran_abu_cu", 2, set(),
     (2.35, 18.35, 1.05), (4.35, 20.15, 0.22), 44,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 1.4, (0.11, 0.12), "lingkaran")
shot("03a_cucu_takut_dialog", 3, {CUCU, WARTO},
     (-0.07, 16.24, 1.55), (4.15, 19.75, 0.92), 37,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 2.8, (0.12, 0.13), CUCU)
shot("03b_cucu_takut_cu", 3, {CUCU},
     (1.42, 16.68, 1.42), (3.75, 18.70, 1.10), 46,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 1.5, (0.13, 0.14), CUCU)
shot("03c_ayam_di_kandang_reaksi", 3, set(),
     (2.85, 18.15, 1.15), (5.85, 20.35, 0.55), 44,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 1.4, (0.14, 0.15), "ayam_kandang")
shot("04a_warto_senyum_tenang_cu", 4, {WARTO},
     (2.08, 16.98, 1.55), (4.55, 19.05, 1.18), 46,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 1.5, (0.15, 0.16), WARTO)
shot("04b_warto_buka_pintu_kandang", 4, {WARTO, CUCU},
     (-0.85, 16.10, 1.70), (4.65, 20.25, 0.85), 32,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 2.6, (0.16, 0.17), WARTO)
shot("04c_ayam_berlarian_ke_abu", 4, {WARTO, CUCU},
     (-0.85, 16.10, 1.70), (4.65, 20.25, 0.85), 32,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 3.0, (0.17, 0.18), "ayam")
shot("04d_kaki_sayap_ayam_lari_cu", 4, set(),
     (2.55, 18.55, 0.72), (4.85, 20.25, 0.32), 48,
     ((0.3, 0.3, 0.03), (0, 0, 0.02), 4), 2.0, (0.18, 0.19), "ayam")
shot("05a_ayam_mandi_abu_wide", 5, {CUCU, WARTO},
     (0.02, 16.74, 1.50), (4.40, 20.10, 0.80), 38,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 3.0, (0.19, 0.20), "ayam")
shot("05b_ayam_berguling_cu", 5, set(),
     (2.75, 18.75, 0.80), (4.55, 20.30, 0.30), 48,
     ((0.3, 0.3, 0.03), (0, 0, 0.02), 4), 2.0, (0.20, 0.20), "ayam")
shot("05c_sayap_mengepak_cu", 5, set(),
     (3.05, 18.55, 0.80), (4.65, 20.25, 0.35), 48,
     ((0.26, 0.26, 0.03), (0, 0, 0.02), 4), 1.5, (0.20, 0.21), "ayam")
shot("06a_cucu_tertawa_dialog", 6, {CUCU, WARTO},
     (0.02, 16.74, 1.50), (4.40, 20.10, 0.80), 38,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 2.4, (0.21, 0.21), CUCU)
shot("06b_ayam_mandi_reaksi", 6, set(),
     (2.95, 18.95, 0.78), (4.60, 20.35, 0.30), 48,
     ((0.3, 0.3, 0.03), (0, 0, 0.02), 4), 1.4, (0.21, 0.22), "ayam")
shot("07a_abu_menempel_bulu_cu", 7, set(),
     (2.72, 18.52, 0.78), (3.98, 20.03, 0.36), 50,
     ((0.26, 0.28, 0.03), (0, 0, 0.02), 4), 2.6, (0.22, 0.22), "kutu")
shot("07b_kutu_di_bulu_cu", 7, set(),
     (2.82, 18.52, 0.60), (3.70, 19.90, 0.32), 48,
     ((0.16, 0.18, 0.02), (0, 0, 0.01), 3), 2.8, (0.22, 0.23), "kutu")
shot("07c_kutu_pergi_abu_beterbangan", 7, set(),
     (2.92, 18.22, 0.66), (3.72, 19.92, 0.32), 46,
     ((0.16, 0.18, 0.02), (0, 0, 0.01), 3), 2.0, (0.23, 0.23), "kutu")
shot("07d_warto_tunjuk_ayam", 7, {WARTO, MIRA},
     (-0.18, 16.34, 1.60), (4.30, 19.90, 0.95), 37,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 1.5, (0.23, 0.24), WARTO)
shot("08a_lantai_kandang_kering_cu", 8, set(),
     (3.85, 18.85, 0.95), (6.05, 20.15, 0.28), 46,
     ((0.3, 0.3, 0.04), (0, 0, 0.02), 4), 2.6, (0.24, 0.24), "lantai")
shot("08b_kandang_ayam_sehat_wide", 8, {WARTO},
     (-0.37, 16.54, 1.65), (4.35, 20.20, 0.85), 37,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 2.0, (0.24, 0.25), WARTO)
shot("08c_ayam_patuk_sehat_cu", 8, set(),
     (2.85, 18.85, 0.78), (4.55, 20.20, 0.30), 48,
     ((0.3, 0.3, 0.03), (0, 0, 0.02), 4), 1.5, (0.25, 0.25), "ayam")
shot("09a_warto_jelaskan_sabun_dialog", 9, {WARTO, MIRA},
     (-0.18, 16.34, 1.60), (4.30, 19.90, 0.95), 37,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 3.0, (0.25, 0.25), WARTO)
shot("09b_mira_kagum_reaksi", 9, {MIRA},
     (2.68, 17.48, 1.50), (5.00, 19.55, 1.18), 46,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 1.5, (0.25, 0.25), MIRA)
shot("09c_ayam_sehat_cu", 9, set(),
     (2.60, 18.90, 1.05), (4.60, 20.30, 0.30), 44,
     ((0.26, 0.26, 0.03), (0, 0, 0.02), 4), 1.5, (0.25, 0.25), "ayam")
shot("10a_mira_ikut_menabur_sore", 10, {MIRA, WARTO},
     (-0.25, 16.20, 1.60), (4.55, 20.05, 0.92), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 3.0, (0.80, 0.82), MIRA)
shot("10b_ember_mira_cu", 10, {MIRA},
     (2.45, 17.05, 1.28), (5.18, 19.50, 0.88), 40,
     ((0.24, 0.26, 0.04), (0, 0, 0.02), 3), 1.5, (0.82, 0.83), "ember_mira")
shot("10c_sarang_telur_cu", 10, set(),
     (2.05, 17.55, 0.85), (3.70, 18.95, 0.22), 46,
     ((0.3, 0.3, 0.04), (0, 0, 0.02), 4), 2.2, (0.83, 0.84), "sarang")
shot("10d_ayam_sehat_sore", 10, set(),
     (3.20, 18.45, 0.85), (4.55, 20.25, 0.32), 48,
     ((0.26, 0.26, 0.03), (0, 0, 0.02), 4), 1.5, (0.84, 0.85), "ayam")
shot("11a_sarang_hitung_telur", 11, {WARTO, CUCU},
     (-0.45, 16.05, 1.60), (4.10, 19.70, 0.85), 36,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 2.8, (0.12, 0.12), WARTO)
shot("11b_cucu_hitung_reaksi", 11, {CUCU},
     (1.52, 17.78, 1.40), (3.45, 19.85, 1.05), 46,
     ((0.3, 0.32, 0.04), (0, 0, 0.02), 4), 1.5, (0.12, 0.12), CUCU)
shot("11c_telur_cu_sudut_lain", 11, set(),
     (2.45, 20.35, 0.82), (3.72, 18.97, 0.20), 48,
     ((0.28, -0.28, 0.03), (0, 0, 0.02), 4), 2.0, (0.12, 0.12), "sarang")
shot("12a_telur_foreground_warto", 12, {WARTO, CUCU, MIRA},
     (-0.68, 15.93, 1.85), (4.30, 19.80, 0.92), 35,
     ((0.4, 0.45, 0.05), (0.08, 0, 0.02), 3), 2.8, (0.12, 0.11), WARTO)
shot("12b_cucu_kaget_angka", 12, {CUCU},
     (1.98, 17.58, 1.12), (3.42, 19.88, 1.00), 52,
     ((0.26, 0.28, 0.03), (0, 0, 0.02), 4), 1.5, (0.11, 0.11), CUCU)
shot("12c_sarang_ramai_wide", 12, {WARTO, MIRA, AGUS},
     (-0.68, 15.93, 1.85), (4.30, 19.80, 0.92), 35,
     ((0.38, 0.42, 0.05), (0.08, 0, 0.02), 3), 2.0, (0.11, 0.11), WARTO)
shot("13a_ember_abu_cu_sudut_baru", 13, {WARTO},
     (1.95, 20.65, 1.15), (3.35, 19.15, 0.78), 46,
     ((0.28, -0.28, 0.04), (0, 0, 0.02), 4), 2.4, (0.11, 0.11), "ember")
shot("13b_warto_angkat_ember", 13, {WARTO},
     (0.35, 16.85, 1.55), (3.85, 19.35, 0.95), 40,
     ((0.35, 0.38, 0.04), (0.05, 0, 0.02), 3), 2.0, (0.11, 0.11), WARTO)
shot("13c_lingkaran_abu_tanah_cu", 13, set(),
     (2.85, 18.70, 0.95), (4.45, 20.25, 0.18), 46,
     ((0.26, 0.26, 0.04), (0, 0, 0.02), 4), 1.4, (0.11, 0.11), "lingkaran")
shot("14a_warto_tertawa_dialog", 14, {WARTO, CUCU},
     (-0.35, 16.35, 1.60), (4.45, 20.05, 0.85), 34,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 2.8, (0.11, 0.11), WARTO)
shot("14b_mira_cucu_tertawa", 14, {MIRA, CUCU},
     (-0.65, 15.95, 1.65), (4.55, 20.10, 0.92), 32,
     ((0.4, 0.45, 0.05), (0.1, 0, 0.02), 3), 1.5, (0.11, 0.11), MIRA)
shot("14c_ayam_ramai_reaksi", 14, set(),
     (3.35, 18.60, 0.88), (4.55, 20.30, 0.32), 48,
     ((0.26, 0.26, 0.03), (0, 0, 0.02), 4), 1.5, (0.11, 0.11), "ayam")
shot("15a_penutup_pungut_telur_ramai", 15, {WARTO, CUCU, MIRA, AGUS},
     (-0.68, 15.93, 1.85), (4.30, 19.80, 0.92), 35,
     ((0.4, 0.45, 0.05), (0.08, 0, 0.02), 2), 3.2, (0.11, 0.11), WARTO)
shot("15b_telur_bersih_tangan_cu", 15, {WARTO},
     (2.25, 17.65, 1.05), (3.95, 18.90, 0.55), 48,
     ((0.28, 0.3, 0.03), (0, 0, 0.02), 4), 2.0, (0.11, 0.11), "telur_tangan")
shot("15c_warga_melambai_cta", 15, {WARTO, CUCU, MIRA, AGUS, WULAN},
     (-0.68, 15.93, 1.85), (4.30, 19.80, 0.92), 35,
     ((0.38, 0.42, 0.05), (0.08, 0, 0.02), 2), 2.6, (0.11, 0.10), WARTO)
shot("15d_zoom_out_kandang_lingkaran", 15, {WARTO, CUCU, MIRA, AGUS, WULAN},
     (-0.68, 15.93, 1.85), (4.30, 19.80, 0.92), 35,
     ((-1.1, -1.9, 1.3), (0.25, 0.25, 0), -4), 2.4, (0.10, 0.10), None)
CU_SHOTS = {x[0] for x in SHOTS if x[0].endswith("_cu")
            or "cu_" in x[0]}
REAKSI = {"01e_taburan_jatuh_tanah_cu", "02b_mira_heran_cu",
          "02c_lingkaran_abu_cu", "03b_cucu_takut_cu",
          "03c_ayam_di_kandang_reaksi", "04a_warto_senyum_tenang_cu",
          "05c_sayap_mengepak_cu", "06b_ayam_mandi_reaksi",
          "07d_warto_tunjuk_ayam", "08c_ayam_patuk_sehat_cu",
          "09b_mira_kagum_reaksi", "09c_ayam_sehat_cu",
          "10b_ember_mira_cu", "10d_ayam_sehat_sore",
          "11b_cucu_hitung_reaksi", "12b_cucu_kaget_angka",
          "13c_lingkaran_abu_tanah_cu", "14b_mira_cucu_tertawa",
          "14c_ayam_ramai_reaksi"}
PENJELASAN = {"01c_warto_tabur_lingkaran", "02a_mira_heran_dialog",
              "03a_cucu_takut_dialog", "04c_ayam_berlarian_ke_abu",
              "05a_ayam_mandi_abu_wide", "07b_kutu_di_bulu_cu",
              "08a_lantai_kandang_kering_cu",
              "09a_warto_jelaskan_sabun_dialog",
              "10a_mira_ikut_menabur_sore",
              "11a_sarang_hitung_telur",
              "15a_penutup_pungut_telur_ramai"}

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
    timeline final; None bila timeline belum final."""
    if not isinstance(TJ, dict):
        return None
    mulai = TJ.get("mulai_beat") or []
    total = TJ.get("total_frame") or 0
    if len(mulai) < 15 or not total:
        return None
    batas = [1] + [max(2, int(round(float(m) * FPS)))
                   for m in mulai[1:15]] + [int(total) + 1]
    return {i + 1: (batas[i], batas[i + 1] - 1) for i in range(15)}
def timeline():
    bobot = _bobot_final()
    slot = _slot_chunk()
    hasil = []
    if bobot:
        f = 1
        for (nama, chunk, cast, loc, target, lens, gerak, b,
             fase, utama) in SHOTS:
            n = max(24, int(round(float(bobot.get(nama, b)) * FPS)))
            hasil.append((nama, chunk, cast, loc, target, lens,
                          gerak, f, f + n - 1, fase, utama))
            f += n
        return hasil
    if slot:
        # bobot placeholder diskala slot chunk VO asli;
        # reaksi dibatasi 1,25-1,65 dtk, sisa ke shot utama
        for chunk in range(1, 16):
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
DIALOG = {MIRA: [2], CUCU: [3, 6], WARTO: [9, 14]}
CHUNK_AKTOR = {2: MIRA, 3: CUCU, 6: CUCU, 9: WARTO, 14: WARTO}
LIPSYNC_KEY = {"bu_mira": MIRA, "pak_warto": WARTO,
               "cucu": CUCU, "anak_ngaji1": CUCU}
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

# ---------- staging per shot (persis still disetujui) ----------
def S(x, y, heading, seq, move=None, duduk=None, z=0.04):
    return (x, y, z, heading, seq, move, duduk)
GRUP_AKHIR = {
    WARTO: S(4.05, 18.75, -56, "lambai"),
    CUCU: S(3.35, 19.85, -52, "tertawa"),
    MIRA: S(5.35, 20.85, -68, "lambai"),
    AGUS: S(4.55, 21.45, -64, "lambai"),
    WULAN: S(3.70, 21.60, -58, "tertawa"),
}
STAGE = {
 "01a_hook_papan_kapur_cu": {},
 "01b_warto_jalan_bawa_ember": {
    WARTO: S(2.95, 20.65, 18, "jalan_bawa", move=(0.45, -1.35)),
    CUCU: S(4.82, 18.80, -64, "kaget")},
 "01c_warto_tabur_lingkaran": {
    WARTO: S(3.40, 19.30, -52, "tabur"),
    CUCU: S(4.82, 18.80, -64, "kaget")},
 "01d_ember_abu_cu": {WARTO: S(3.45, 19.55, -52, "angkat_ember")},
 "01e_taburan_jatuh_tanah_cu": {
    WARTO: S(3.40, 19.30, -52, "tabur")},
 "02a_mira_heran_dialog": {
    MIRA: S(3.50, 18.50, -50, "heran_mira"),
    WARTO: S(4.15, 19.55, -66, "tenang_warto")},
 "02b_mira_heran_cu": {MIRA: S(3.50, 18.50, -50, "heran_mira")},
 "02c_lingkaran_abu_cu": {},
 "03a_cucu_takut_dialog": {
    CUCU: S(3.70, 18.60, -54, "takut"),
    WARTO: S(4.60, 18.95, -62, "tenang_warto")},
 "03b_cucu_takut_cu": {CUCU: S(3.70, 18.60, -54, "takut")},
 "03c_ayam_di_kandang_reaksi": {},
 "04a_warto_senyum_tenang_cu": {
    WARTO: S(4.60, 18.95, -62, "tenang_warto")},
 "04b_warto_buka_pintu_kandang": {
    WARTO: S(4.60, 18.95, -62, "jalan_buka", move=(0.45, 0.75)),
    CUCU: S(5.35, 18.95, -66, "kaget")},
 "04c_ayam_berlarian_ke_abu": {
    WARTO: S(5.05, 19.70, -70, "tunjuk"),
    CUCU: S(5.35, 18.95, -66, "kaget")},
 "04d_kaki_sayap_ayam_lari_cu": {},
 "05a_ayam_mandi_abu_wide": {
    CUCU: S(3.55, 19.05, -54, "tertawa"),
    WARTO: S(5.05, 19.55, -70, "tertawa")},
 "05b_ayam_berguling_cu": {},
 "05c_sayap_mengepak_cu": {},
 "06a_cucu_tertawa_dialog": {
    CUCU: S(3.55, 19.05, -54, "tertawa"),
    WARTO: S(5.05, 19.55, -70, "tertawa")},
 "06b_ayam_mandi_reaksi": {},
 "07a_abu_menempel_bulu_cu": {},
 "07b_kutu_di_bulu_cu": {},
 "07c_kutu_pergi_abu_beterbangan": {},
 "07d_warto_tunjuk_ayam": {
    WARTO: S(3.65, 19.15, -54, "tunjuk_sapu"),
    MIRA: S(5.05, 19.45, -68, "kagum")},
 "08a_lantai_kandang_kering_cu": {},
 "08b_kandang_ayam_sehat_wide": {
    WARTO: S(3.65, 19.15, -54, "tenang_warto")},
 "08c_ayam_patuk_sehat_cu": {},
 "09a_warto_jelaskan_sabun_dialog": {
    WARTO: S(3.65, 19.15, -54, "bicara"),
    MIRA: S(5.05, 19.45, -68, "kagum")},
 "09b_mira_kagum_reaksi": {MIRA: S(5.05, 19.45, -68, "kagum")},
 "09c_ayam_sehat_cu": {},
 "10a_mira_ikut_menabur_sore": {
    MIRA: S(5.35, 19.60, -58, "tabur"),
    WARTO: S(4.05, 21.35, -62, "paham")},
 "10b_ember_mira_cu": {MIRA: S(5.35, 19.60, -58, "tabur")},
 "10c_sarang_telur_cu": {},
 "10d_ayam_sehat_sore": {},
 "11a_sarang_hitung_telur": {
    WARTO: S(4.05, 18.75, -56, "hitung"),
    CUCU: S(3.35, 19.85, -52, "hitung")},
 "11b_cucu_hitung_reaksi": {CUCU: S(3.35, 19.85, -52, "hitung")},
 "11c_telur_cu_sudut_lain": {},
 "12a_telur_foreground_warto": {
    WARTO: S(4.05, 18.75, -56, "tenang_warto"),
    CUCU: S(3.35, 19.85, -52, "kaget"),
    MIRA: S(5.35, 20.85, -68, "kagum")},
 "12b_cucu_kaget_angka": {CUCU: S(3.35, 19.85, -52, "kaget")},
 "12c_sarang_ramai_wide": {
    WARTO: S(4.05, 18.75, -56, "lambai"),
    MIRA: S(5.35, 20.85, -68, "lambai"),
    AGUS: S(4.55, 21.45, -64, "lambai")},
 "13a_ember_abu_cu_sudut_baru": {
    WARTO: S(3.45, 19.55, -52, "angkat_ember")},
 "13b_warto_angkat_ember": {
    WARTO: S(3.45, 19.55, -52, "angkat_ember")},
 "13c_lingkaran_abu_tanah_cu": {},
 "14a_warto_tertawa_dialog": {
    WARTO: S(3.85, 20.95, -64, "tertawa"),
    CUCU: S(4.55, 18.75, -58, "tertawa")},
 "14b_mira_cucu_tertawa": {
    MIRA: S(3.95, 21.05, -66, "tertawa"),
    CUCU: S(4.55, 18.75, -58, "tertawa")},
 "14c_ayam_ramai_reaksi": {},
 "15a_penutup_pungut_telur_ramai": {
    WARTO: S(5.05, 19.55, -70, "jalan_pungut", move=(-1.00, -0.80)),
    CUCU: S(3.35, 19.85, -52, "tertawa"),
    MIRA: S(5.35, 20.85, -68, "lambai"),
    AGUS: S(4.55, 21.45, -64, "lambai")},
 "15b_telur_bersih_tangan_cu": {
    WARTO: S(4.05, 18.75, -56, "pungut_tahan")},
 "15c_warga_melambai_cta": dict(GRUP_AKHIR),
 "15d_zoom_out_kandang_lingkaran": dict(GRUP_AKHIR),
}

# ---------- aset cerita WA_ (permanen di dunia) ----------
def _obj(nama):
    return bpy.data.objects.get(nama)
KANDANG = _obj("WA_kandang_ayam")
PINTU = _obj("WA_kandang_ayam_pintu")
LINGKARAN = _obj("WA_lingkaran_abu")
LINGKARAN2 = _obj("WA_lingkaran_abu_mira")
EMBER_W = _obj("WA_ember_warto")
EMBER_M = _obj("WA_ember_mira")
SARANG = _obj("WA_sarang_telur")
PAPAN = _obj("WA_papan_kapur")
TABURAN_ASLI = _obj("WA_taburan_abu")
DEBU_ASLI = _obj("WA_debu_mandi")
KUTU = _obj("WA_kutu")
TELUR = [_obj(f"WA_sarang_telur_telur{i}") for i in range(6)]
TELUR_AWAL = [tuple(t.location) if t else (0, 0, 0) for t in TELUR]
TELUR_SKALA = [tuple(t.scale) if t else (1, 1, 1) for t in TELUR]
DAUN_WA = [_obj(f"WA_daun_terbang{i}") for i in range(5)]
AYAM = []
for i in range(12):
    root = _obj(f"WA_ayam{i}")
    AYAM.append({
        "root": root,
        "badan": _obj(f"WA_ayam{i}_badan_pivot"),
        "kepala": _obj(f"WA_ayam{i}_kepala_pivot"),
        "sayap_kiri": _obj(f"WA_ayam{i}_sayap_kiri"),
        "sayap_kanan": _obj(f"WA_ayam{i}_sayap_kanan"),
        "kaki_kiri": _obj(f"WA_ayam{i}_kaki_kiri"),
        "kaki_kanan": _obj(f"WA_ayam{i}_kaki_kanan"),
    })
# kutu pindah sayap kanan ayam0 (sisi menghadap kamera SW):
# di sayap kiri kutu tertutup kepala/jengger (still fix25 r3)
if KUTU and AYAM[0]["sayap_kanan"]:
    KUTU.parent = AYAM[0]["sayap_kanan"]
    KUTU.matrix_parent_inverse.identity()
print("ASET_WA kandang=", bool(KANDANG), "pintu=", bool(PINTU),
      "ember=", bool(EMBER_W), bool(EMBER_M),
      "lingkaran=", bool(LINGKARAN), bool(LINGKARAN2),
      "sarang=", bool(SARANG), "papan=", bool(PAPAN),
      "kutu=", bool(KUTU), "telur=", sum(1 for t in TELUR if t),
      "ayam=", sum(1 for a in AYAM if a["root"]), flush=True)

def _prop_tampil(root, on):
    if not root:
        return
    for o in [root] + list(root.children_recursive):
        _sembunyi(o, not on)

# butir abu runtime (partikel terbaca, BUKAN gumpalan debu
# WA_debu_mandi/WA_taburan_abu yang disembunyikan): taburan
# jatuh dari tangan + beterbangan saat mandi abu.
_m_butir = mat_simple("WA_ButirAbuAnim", (0.94, 0.93, 0.90), 1.0)
BUTIR_TABUR, BUTIR_MANDI = [], []
_rng_b = random.Random(23)
for i in range(36):
    r = G.empty(f"wa_butir_tabur{i}", None, (0, 0, -5))
    G.add_mesh(f"wa_butir_tabur_mesh{i}", "sphere", r, (0, 0, 0),
               (0.018, 0.018, 0.013), material=_m_butir)
    BUTIR_TABUR.append((r, _rng_b.uniform(0, 1),
                        _rng_b.uniform(-0.10, 0.10),
                        _rng_b.uniform(-0.10, 0.10)))
for i in range(48):
    r = G.empty(f"wa_butir_mandi{i}", None, (0, 0, -5))
    G.add_mesh(f"wa_butir_mandi_mesh{i}", "sphere", r, (0, 0, 0),
               (0.016, 0.016, 0.012), material=_m_butir)
    BUTIR_MANDI.append((r, _rng_b.uniform(0, 1), i % 12,
                        _rng_b.uniform(-0.55, 0.55),
                        _rng_b.uniform(-0.55, 0.55),
                        _rng_b.uniform(0.55, 1.15)))

# posisi ayam: kandang -> lari -> mandi -> sehat (kontinu)
_AYAM_KANDANG = [(6.05, 19.65, 115), (6.45, 20.05, 95),
                 (6.85, 19.70, 130), (6.15, 20.55, 80),
                 (6.60, 20.90, 110), (7.00, 20.35, 90),
                 (5.95, 21.00, 125), (6.40, 19.45, 100),
                 (6.90, 21.00, 85), (6.25, 20.25, 140),
                 (6.75, 20.65, 105), (7.05, 19.95, 120)]
_AYAM_MANDI = [(4.35, 20.55, 205), (4.95, 19.90, 150),
               (4.20, 19.80, 235), (5.10, 20.70, 120),
               (4.60, 21.00, 180), (5.40, 20.20, 140),
               (3.90, 20.30, 215), (4.75, 19.55, 165),
               (5.25, 21.05, 130), (4.05, 20.90, 195),
               (5.55, 19.70, 155), (4.45, 19.45, 225)]
_AYAM_SEHAT = [(4.50, 20.50, 200), (5.00, 19.85, 160),
               (4.20, 19.85, 230), (5.20, 20.75, 130),
               (4.60, 20.95, 185), (5.40, 20.20, 142),
               (3.95, 20.35, 218), (4.80, 19.45, 172),
               (5.55, 20.85, 125), (4.15, 21.15, 205),
               (5.65, 19.60, 150), (4.40, 19.40, 228)]
AYAM_POS = [None] * 12
AYAM_FLAP = [0.0] * 12
AYAM_KAKI = [(0.0, 0.0)] * 12
PINTU_SUDUT = [0.0]
KUTU_POS = [None]
TELUR_TANGAN_JARAK = [None]

def _ayam_target(nama, chunk, u, tg, i):
    """(x,y,heading,mode) mode kandang|lari|mandi|sehat|hero."""
    if chunk <= 3 or nama == "04a_warto_senyum_tenang_cu":
        x, y, h = _AYAM_KANDANG[i]
        return (x + 0.05 * math.sin(tg * 0.9 + i * 1.7),
                y + 0.05 * math.cos(tg * 0.8 + i * 2.3),
                h + 10 * math.sin(tg * 0.7 + i), "kandang")
    if nama == "04b_warto_buka_pintu_kandang":
        x, y, h = _AYAM_KANDANG[i]
        k = _halus5(max(0.0, u - 0.45) / 0.55)
        return (_lerp(x, 5.85, k * 0.55), _lerp(y, 20.30, k * 0.55),
                _lerp(h, 255, k), "kandang")
    if chunk == 4:  # berlarian pintu -> tumpukan abu, stagger
        t0 = T("04c_ayam_berlarian_ke_abu")
        dur = (T("04d_kaki_sayap_ayam_lari_cu", 1) - t0)
        k = _halus5((tg - t0 - i * 0.09) / max(0.4, dur * 0.72))
        sx, sy = 5.85, 20.30 + (i % 4 - 1.5) * 0.16
        tx, ty, th = _AYAM_MANDI[i]
        x = _lerp(sx, tx, k)
        y = _lerp(sy, ty, k) + 0.18 * math.sin(k * math.pi) \
            * (1 if i % 2 else -1)
        heading = math.degrees(math.atan2(tx - sx, -(ty - sy))) \
            if k < 0.92 else th
        return (x, y, heading, "lari" if k < 0.97 else "mandi")
    if chunk in (5, 6):
        x, y, h = _AYAM_MANDI[i]
        return (x, y, h + 14 * math.sin(tg * 1.1 + i * 1.3), "mandi")
    if chunk == 7 and i == 0:
        return (3.95, 20.05, 215, "hero")
    if chunk == 7:
        # ayam lain ke latar timur kandang: ayam hero+kutu
        # tidak tertutup badan ayam lain (fix 25 Des)
        x, y, h = _AYAM_KANDANG[i]
        return (x + 0.4, y, h, "kandang")
    x, y, h = _AYAM_SEHAT[i]
    return (x + 0.06 * math.sin(tg * 0.55 + i * 2.1),
            y + 0.06 * math.cos(tg * 0.48 + i * 1.6),
            h + 12 * math.sin(tg * 0.6 + i), "sehat")

def ayam_update(nama, chunk, u, tg):
    for i, a in enumerate(AYAM):
        if not a["root"]:
            continue
        x, y, heading, mode = _ayam_target(nama, chunk, u, tg, i)
        fase = i * 1.37
        pitch = roll = flap = 0.0
        badan_z, kepala_pitch = 0.34, 0.0
        kaki_l = kaki_r = 0.0
        if mode == "kandang":
            patuk = max(0.0, math.sin(tg * 2.2 + fase * 3)) ** 3
            kepala_pitch = 48 * patuk
            pitch = 8 * patuk
            flap = 5 + 4 * math.sin(tg * 2.0 + fase)
            kaki_l = 10 * math.sin(tg * 2 * math.pi * 0.55 + fase)
            kaki_r = -kaki_l
        elif mode == "lari":
            # melangkah nyata: kaki bergantian ~1,3 langkah/dtk,
            # badan memantul, sayap berengsel mengepak keras
            langkah = math.sin(tg * 2 * math.pi * 0.65 + fase * 4)
            kaki_l, kaki_r = 40 * langkah, -40 * langkah
            pitch = 14 + 4 * math.sin(tg * 2 * math.pi * 2.8 + fase)
            badan_z = 0.36 + 0.035 * abs(math.cos(
                tg * 2 * math.pi * 0.65 + fase * 4))
            flap = 52 * math.sin(tg * 2 * math.pi * 5.0 + fase * 5)
            kepala_pitch = -8 + 6 * math.sin(tg * 2 * math.pi * 2.8)
        elif mode in ("mandi", "hero"):
            # berguling miring, kaki menendang, sayap mengepak
            guling = math.sin(tg * 2 * math.pi * 0.85 + fase * 3)
            roll = 34 * guling if mode == "mandi" else 30
            pitch = 8 + 6 * math.sin(tg * 2 * math.pi * 1.7 + fase)
            badan_z = 0.21 + 0.025 * abs(guling)
            tendang = math.sin(tg * 2 * math.pi * 2.2 + fase * 4)
            kaki_l, kaki_r = 30 * tendang, -26 * tendang
            flap = (58 if mode == "mandi" else 34) * math.sin(
                tg * 2 * math.pi * (2.8 if mode == "mandi" else 1.4)
                + fase * 5) + (18 if mode == "hero" else 0)
            kepala_pitch = 14 * math.sin(tg * 2 * math.pi * 1.7 + fase)
        else:  # sehat: patuk tanah, sesekali kepak kibas abu
            patuk = max(0.0, math.sin(tg * 1.9 + fase * 3)) ** 3
            kepala_pitch = 52 * patuk
            pitch = 10 * patuk
            kibas = max(0.0, math.sin(tg * 0.42 + fase * 2)) ** 8
            flap = 6 + 44 * kibas * math.sin(tg * 2 * math.pi * 4.5)
            kaki_l = 12 * math.sin(tg * 2 * math.pi * 0.55 + fase)
            kaki_r = -kaki_l
        a["root"].location = (x, y, 0.0)
        a["root"].rotation_euler = (math.radians(pitch),
                                    math.radians(roll),
                                    math.radians(heading))
        if a["badan"]:
            a["badan"].location = (0, 0, badan_z)
        if a["kepala"]:
            a["kepala"].rotation_euler = (math.radians(kepala_pitch),
                                          0, math.radians(
                                              9 * math.sin(tg * 1.3
                                                           + fase)))
        if a["sayap_kanan"]:
            a["sayap_kanan"].rotation_euler = (0, math.radians(-flap), 0)
        if a["sayap_kiri"]:
            a["sayap_kiri"].rotation_euler = (0, math.radians(flap), 0)
        if a["kaki_kiri"]:
            a["kaki_kiri"].rotation_euler = (math.radians(kaki_l), 0, 0)
        if a["kaki_kanan"]:
            a["kaki_kanan"].rotation_euler = (math.radians(kaki_r), 0, 0)
        _prop_tampil(a["root"], True)
        AYAM_POS[i] = (x, y, mode)
        AYAM_FLAP[i] = flap
        AYAM_KAKI[i] = (kaki_l, kaki_r)
    # kutu: menempel bulu sayap ayam0 kaki di bawah; chunk 07c
    # kutu merayap pergi menjauh + mengecil (tidak betah abu)
    if KUTU:
        if nama == "07c_kutu_pergi_abu_beterbangan":
            k = _halus5(u)
            KUTU.location = (_lerp(0.17, 0.42, k),
                             _lerp(-0.02, -0.18, k),
                             _lerp(0.07, -0.08, k))
            s = _lerp(1.7, 0.85, k)
            KUTU.scale = (s, s, s)
            KUTU.rotation_euler = (0, 0, math.radians(-40 * k))
        elif chunk >= 8:
            KUTU.scale = (0.001, 0.001, 0.001)  # sudah pergi
        elif chunk == 7:
            # diperbesar 1,7x + di permukaan luar sayap menghadap
            # kamera supaya terbaca sebagai kutu berkaki (fix 25 Des)
            KUTU.location = (0.17 + 0.012 * math.sin(tg * 2.6),
                             -0.02 + 0.02 * math.sin(tg * 1.9),
                             0.07)
            KUTU.scale = (1.7, 1.7, 1.7)
        else:
            KUTU.location = (-0.11 + 0.012 * math.sin(tg * 2.6),
                             -0.02 + 0.02 * math.sin(tg * 1.9),
                             0.02)
            KUTU.scale = (1, 1, 1)
            KUTU.rotation_euler = (0, 0, math.radians(
                8 * math.sin(tg * 2.2)))
        if chunk == 7:
            bpy.context.view_layer.update()
            KUTU_POS[0] = tuple(KUTU.matrix_world.translation)

# spawn taburan per shot (tangan penabur / di atas lingkaran)
TABUR_SPAWN = {
    "01c_warto_tabur_lingkaran": (3.80, 19.50, 1.08),
    "01d_ember_abu_cu": (3.55, 19.15, 0.95),
    "01e_taburan_jatuh_tanah_cu": (3.85, 19.55, 0.95),
    "02c_lingkaran_abu_cu": (4.35, 20.15, 0.85),
    "10a_mira_ikut_menabur_sore": (5.70, 19.85, 1.05),
    "10b_ember_mira_cu": (5.70, 19.85, 1.05),
    "13a_ember_abu_cu_sudut_baru": (3.55, 19.15, 0.95),
    "13b_warto_angkat_ember": (3.80, 19.50, 1.08),
}
HAND_POS = {}
def props_update(nama, chunk, u, tg, frame):
    if KANDANG:
        KANDANG.location = (6.55, 20.30, 0)
        _prop_tampil(KANDANG, True)
    if PINTU:
        if chunk < 4:
            sudut = -20.0  # ajar, ayam terlihat di dalam
        elif nama == "04a_warto_senyum_tenang_cu":
            sudut = -20.0
        elif nama == "04b_warto_buka_pintu_kandang":
            sudut = _lerp(-20.0, -72.0, _halus5(max(0.0, u - 0.35) / 0.65))
        else:
            sudut = -72.0
        PINTU.rotation_euler = (0, 0, math.radians(sudut))
        PINTU_SUDUT[0] = sudut
    if LINGKARAN:
        LINGKARAN.location = (4.60, 20.30, 0)
        _prop_tampil(LINGKARAN, True)
    if LINGKARAN2:
        LINGKARAN2.location = (4.60, 23.10, 0)
        _prop_tampil(LINGKARAN2, chunk >= 10)
    if PAPAN:
        if nama == "01a_hook_papan_kapur_cu":
            # geser ke barat-daya muka kandang + hadap kamera:
            # teks "ABU DAPUR?" utuh, R? tidak tertutup panel
            # pintu cokelat (fix 25 Des)
            PAPAN.location = (5.38, 18.82, 1.02)
            PAPAN.rotation_euler = (0, 0, math.radians(46))
        else:
            PAPAN.location = (5.62, 19.12, 1.02)
            PAPAN.rotation_euler = (0, 0, math.radians(38))
        _prop_tampil(PAPAN, True)
    if SARANG:
        SARANG.location = (3.70, 18.95, 0)
        _prop_tampil(SARANG, chunk >= 10)
    # ember Warto: dibawa tangan (01b), diangkat (01d/13),
    # penutup di timur sarang (15), selain itu di tanah barat
    if EMBER_W:
        if nama == "01b_warto_jalan_bawa_ember" \
                and WARTO in HAND_POS:
            hx, hy, hz = HAND_POS[WARTO]["kiri"]
            EMBER_W.location = (hx, hy, max(0.02, hz - 0.68))
            EMBER_W.rotation_euler = (0, 0, math.radians(
                6 * math.sin(tg * 2 * math.pi * 1.0)))
        elif nama in ("01d_ember_abu_cu",
                      "13a_ember_abu_cu_sudut_baru",
                      "13b_warto_angkat_ember"):
            EMBER_W.location = (3.32, 19.22, 0.42)
            EMBER_W.rotation_euler = (0, 0, 0)
        elif chunk >= 15:
            EMBER_W.location = (5.65, 19.25, 0)
            EMBER_W.rotation_euler = (0, 0, 0)
        else:
            EMBER_W.location = (3.18, 19.02, 0)
            EMBER_W.rotation_euler = (0, 0, 0)
        _prop_tampil(EMBER_W, nama not in (
            "07b_kutu_di_bulu_cu",
            "07c_kutu_pergi_abu_beterbangan"))
    if EMBER_M:
        EMBER_M.location = (5.12, 19.28, 0)
        _prop_tampil(EMBER_M, chunk >= 10)
    _prop_tampil(TABURAN_ASLI, False)  # diganti butir runtime
    _prop_tampil(DEBU_ASLI, False)     # gumpalan, jangan dipakai
    # telur: denyut hitung chunk 11/12; telur0 dipungut chunk 15
    for i, t in enumerate(TELUR):
        if not t:
            continue
        if i == 0 and chunk >= 15:
            continue  # diatur manusia_update (mengikuti tangan)
        t.location = TELUR_AWAL[i]
        if chunk in (11, 12):
            denyut = max(0.0, math.sin(tg * 2.4 - i * 1.05)) ** 6
            s = 1.0 + 0.16 * denyut
        else:
            s = 1.0
        t.scale = tuple(v * s for v in TELUR_SKALA[i])
    # butir taburan jatuh dari tangan penabur
    spawn = TABUR_SPAWN.get(nama)
    for r, fase, dx, dy in BUTIR_TABUR:
        if not spawn:
            _prop_tampil(r, False)
            continue
        cyc = (tg * 1.15 + fase) % 1.0
        r.location = (spawn[0] + dx * (0.4 + cyc)
                      + 0.10 * math.sin(tg * 3.1 + fase * 9),
                      spawn[1] + dy * (0.4 + cyc),
                      spawn[2] - cyc * cyc * (spawn[2] - 0.03))
        _prop_tampil(r, True)
    # butir abu beterbangan dari ayam mandi / kibas chunk 07c
    mandi_on = chunk in (5, 6) or nama == "07c_kutu_pergi_abu_beterbangan"
    for r, fase, ai, vx, vy, vz in BUTIR_MANDI:
        if not mandi_on or not AYAM_POS[ai]:
            _prop_tampil(r, False)
            continue
        ax, ay, _mode = AYAM_POS[ai]
        cyc = (tg * 0.95 + fase) % 1.0
        r.location = (ax + vx * cyc, ay + vy * cyc,
                      0.28 + vz * cyc - 1.15 * cyc * cyc)
        _prop_tampil(r, r.location.z > 0.02)
    # daun terbang elemen hidup tertiup angin barat->timur
    for i, d in enumerate(DAUN_WA):
        if not d:
            continue
        span = 7.0
        x = 0.8 + ((tg * 0.65 + i * 1.63) % span)
        y = 22.3 + (i % 3) * 0.7 + 0.30 * math.sin(tg * 0.9 + i * 2.1)
        z = 2.0 + (i % 3) * 0.55 + 0.28 * math.sin(tg * 1.7 + i * 1.7)
        d.location = (x, y, z)
        d.rotation_euler = (tg * (1.2 + i * 0.23),
                            tg * (0.9 + i * 0.17), i * 1.1)
        _prop_tampil(d, True)

def _jalan_pose(r, s, tg, bawa=None, lari=False):
    """Kaki bergantian terangkat-menapak, fase dari jarak s:
    satu langkah penuh tiap 0,68 m, lutut menekuk saat
    mengayun, lengan berlawanan (kecuali membawa ember)."""
    _pose_berdiri(r); d = _parts(r)
    langkah = 0.68
    ph = math.pi * s / (langkah / 2) / 2
    fase, kos = math.sin(ph), math.cos(ph)
    amp = 34
    d["kaki_kiri"].rotation_euler = (math.radians(-amp * fase), 0, 0)
    d["kaki_kanan"].rotation_euler = (math.radians(amp * fase), 0, 0)
    for k, phk in (("lutut_kiri", ph), ("lutut_kanan", ph + math.pi)):
        if k in d:
            d[k].rotation_euler = (math.radians(
                38 * max(0.0, math.cos(phk))), 0, 0)
    if bawa == "ember":
        # tangan kiri lurus ke bawah menggenggam gagang ember,
        # tangan kanan berayun berlawanan kaki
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

# IK tangan menggenggam gagang ember / telur: grid-search
# sekali per aktor/target (pola tangan_ke still), di-cache.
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
    # rentang wajar: lengan tidak terlipat ke belakang badan
    # (solusi ekstrem menembus jilbab_dada, BVH audit)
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

# target gagang ember (tangan kiri): puncak lengkung gagang
GRIP_EMBER = {
    (WARTO, "tanah"): (3.18, 19.02, 0.66),
    (WARTO, "angkat"): (3.32, 19.22, 1.08),
    (MIRA, "tanah"): (5.12, 19.28, 0.66),
}
def _grip_tabur_override(r, nama_aktor, nama_shot, tg):
    """Tangan kiri IK genggam gagang ember (osilasi tekan
    kecil, Mira dikecilkan + digeser keluar anti-jilbab),
    tangan kanan menyapu menabur mengikuti taburan abu."""
    jenis = "angkat" if nama_shot in (
        "01d_ember_abu_cu", "13a_ember_abu_cu_sudut_baru",
        "13b_warto_angkat_ember") else "tanah"
    target = GRIP_EMBER.get((nama_aktor, jenis))
    if not target:
        return
    d = _parts(r)
    d["badan"].rotation_euler = (
        math.radians(-9 + 1.5 * math.sin(tg * 2.4)), 0, 0)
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
    sapu = math.sin(tg * 2 * math.pi * 0.85)
    # Mira berjilbab: sapuan tangan kanan tetap di luar
    # kerucut jilbab_dada (y sangat negatif = keluar kanan)
    y_sapu = (-56 + 8 * math.cos(tg * 2 * math.pi * 0.85)
              if nama_aktor == MIRA else
              -28 + 26 * math.cos(tg * 2 * math.pi * 0.85))
    x_sapu = (-38 + 12 * sapu if nama_aktor == MIRA
              else -72 + 20 * sapu)
    d["lengan_kanan"].rotation_euler = (
        math.radians(x_sapu),
        math.radians(y_sapu), 0)
    if "siku_kanan" in d:
        d["siku_kanan"].rotation_euler = (
            math.radians(-12 - 3 * sapu), 0, 0)
    d["badan"].location.z += 0.010 * math.sin(tg * 2.4)

# pungut telur: IK 3 titik kunci diinterpolasi, telur0
# mengikuti jalur busur sarang -> tangan terangkat.
_TELUR_SARANG = (3.70, 18.95, 0.16)
_TELUR_ANGKAT = (3.85, 18.85, 0.55)
def _pungut_override(r, u, tg):
    d = _parts(r)
    k = _halus5(max(0.0, min(1.0, (u - 0.18) / 0.62)))
    condong = _lerp(-26.0, -10.0, k)
    # jongkok: badan turun + lutut menekuk supaya tangan
    # benar-benar mencapai telur di sarang tanah
    d["badan"].location = (0, 0, _lerp(0.34, 0.46, k))
    for _lk in ("lutut_kiri", "lutut_kanan"):
        if _lk in d:
            d[_lk].rotation_euler = (
                math.radians(_lerp(58.0, 30.0, k)), 0, 0)
    for _kk in ("kaki_kiri", "kaki_kanan"):
        d[_kk].rotation_euler = (
            math.radians(_lerp(-34.0, -16.0, k)), 0, 0)
    d["badan"].rotation_euler = (math.radians(condong), 0, 0)
    d["kepala"].rotation_euler = (math.radians(_lerp(-16, -4, k)),
                                  0, math.radians(-8))
    titik = [_TELUR_SARANG,
             (3.78, 18.90, 0.34), _TELUR_ANGKAT]
    # IK dihitung sekali pada pose jongkok tetap (cache),
    # bukan tiap frame saat badan bergerak
    _simpan_loc = tuple(d["badan"].location)
    _simpan_rot = tuple(d["badan"].rotation_euler)
    d["badan"].location = (0, 0, 0.38)
    d["badan"].rotation_euler = (math.radians(-20.0), 0, 0)
    solusi = [_tangan_ke_cache(r, "kanan", t) for t in titik]
    d["badan"].location = _simpan_loc
    d["badan"].rotation_euler = _simpan_rot
    if k < 0.5:
        kk = _halus5(k * 2)
        bx = _lerp(solusi[0][0], solusi[1][0], kk)
        by = _lerp(solusi[0][1], solusi[1][1], kk)
    else:
        kk = _halus5((k - 0.5) * 2)
        bx = _lerp(solusi[1][0], solusi[2][0], kk)
        by = _lerp(solusi[1][1], solusi[2][1], kk)
    d["lengan_kanan"].rotation_euler = (
        math.radians(bx + 1.2 * math.sin(tg * 2.2)),
        math.radians(by), 0)
    if "siku_kanan" in d:
        d["siku_kanan"].rotation_euler = (math.radians(-12), 0, 0)
    # telur0: diam di sarang sampai tangan tiba, lalu ikut
    if TELUR[0]:
        if k <= 0.02:
            pos = _TELUR_SARANG
        else:
            pos = tuple(_lerp(_TELUR_SARANG[i], _TELUR_ANGKAT[i],
                              _halus5(k)) for i in range(3))
            pos = (pos[0], pos[1],
                   pos[2] + 0.10 * math.sin(k * math.pi))
        # sarang di (3.70,18.95): telur child sarang, lokal =
        # dunia - lokasi sarang
        TELUR[0].location = (pos[0] - 3.70, pos[1] - 18.95, pos[2])
        TELUR[0].scale = tuple(v * 1.12 for v in TELUR_SKALA[0])
        bpy.context.view_layer.update()
        elb = d["siku_kanan"]
        hand = [cc for cc in elb.children
                if cc.name.split('.')[0] == "tangan"][0]
        TELUR_TANGAN_JARAK[0] = (
            hand.matrix_world.translation - Vector(pos)).length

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
        # jalan lalu aksi: posisi berhenti sesudah fase jalan,
        # tidak meluncur saat membuka pintu/memungut telur
        if seq == "jalan_pungut":
            ue = _halus5(min(1.0, u / 0.30))
        elif seq == "jalan_buka":
            ue = _halus5(min(1.0, u / 0.45))
        r.scale = (1.0, 1.0, 1.0)
        if move:
            x += move[0] * ue; y += move[1] * ue
            if seq.startswith("jalan") and seq != "jalan_buka":
                heading = math.degrees(math.atan2(move[0], -move[1]))
        r.location = (x, y, z)
        r.rotation_euler = (0, 0, math.radians(heading))
        pos_aktor[n] = ((x, y, z), heading)
        t_aktor = t + (_fase(n) * 0.73 if seq in (
            "tertawa", "sorak", "tepuk", "diam", "angguk", "paham",
            "tenang_warto", "lambai") else 0.0) \
            if n in stage else t + _fase(n) * 1.37
        if seq == "jalan_bawa":
            dist = math.hypot(move[0], move[1]) if move else 0
            _jalan_pose(r, dist * ue, tg, bawa="ember")
        elif seq == "jalan_buka":
            if u < 0.45:
                dist = math.hypot(move[0], move[1]) if move else 0
                _jalan_pose(r, dist * ue, tg)
            else:
                terapkan_pose(r, "buka_pintu", t_aktor, tg)
        elif seq == "jalan_pungut":
            if u < 0.30:
                dist = math.hypot(move[0], move[1]) if move else 0
                _jalan_pose(r, dist * ue, tg)
                if TELUR[0]:
                    TELUR[0].location = (0.0, 0.0, _TELUR_SARANG[2])
                    TELUR[0].scale = (1, 1, 1)
            else:
                terapkan_pose(r, "pungut", t_aktor, tg)
                _pungut_override(r, (u - 0.30) / 0.70, tg)
        elif seq == "pungut_tahan":
            terapkan_pose(r, "pungut", t_aktor, tg)
            _pungut_override(r, 0.85 + 0.15 * u, tg)
        elif seq.startswith("jalan"):
            dist = math.hypot(move[0], move[1]) if move else 0
            _jalan_pose(r, dist * ue, tg)
        else:
            terapkan_pose(r, seq, t_aktor, tg, duduk_tinggi=duduk)
            if seq in ("tabur", "angkat_ember"):
                _grip_tabur_override(r, n, nama, tg)
        # update depsgraph hanya bila posisi tangan dipakai
        # (grip ember/tabur/bawa/pungut); hemat per frame
        if seq in ("tabur", "angkat_ember", "jalan_bawa",
                   "jalan_pungut", "pungut_tahan"):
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

# ---------- cahaya pagi -> sore chunk 10 -> pagi ----------
def cahaya_update(p, tg):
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

# elemen hidup: rumput/semak dekat halaman kandang (goyang
# kecil, tidak menutup badan), awan, burung jauh
GOYANG = []
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name.startswith(("grass", "flower"))
                             or "semak" in o.name):
        p0 = o.matrix_world.translation
        if -10 < p0.x < 18 and 12 < p0.y < 30:
            GOYANG.append((o, tuple(o.rotation_euler)))
GOYANG = GOYANG[:160]
print("GOYANG rumput/semak halaman", len(GOYANG), flush=True)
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
        cx, cy = 4 + 15 * math.cos(ang), 38 + 9 * math.sin(ang)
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

_KHUSUS = ("AM_", "WA_", "wa_", "DS_", "WL_", "PJ_",
           "HANTU_", "BL_", "Kamera")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    _cols = {c.name for c in _o.users_collection}
    if _khusus or "Aset_Warto_Abu" in _cols:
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
    ayam_update(nama, chunk, u, tg)
    props_update(nama, chunk, u, tg, f)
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
    "papan": (Vector((5.62, 19.12, 0.72)), 0.62, 0.68),
    "ember": (Vector((3.32, 19.22, 0.35)), 0.75, 0.34),
    "ember_mira": (Vector((5.18, 19.35, 0.35)), 0.75, 0.34),
    "lingkaran": (Vector((4.45, 20.20, 0.02)), 0.30, 0.50),
    "ayam": (Vector((4.60, 20.30, 0.02)), 0.52, 0.42),
    "ayam_kandang": (Vector((6.10, 20.30, 0.02)), 0.85, 0.62),
    "kutu": (Vector((3.98, 20.03, 0.18)), 0.40, 0.34),
    "lantai": (Vector((6.05, 20.15, 0.02)), 0.45, 0.50),
    "sarang": (Vector((3.70, 18.95, 0.02)), 0.32, 0.38),
    "telur_tangan": (Vector((3.95, 18.88, 0.38)), 0.55, 0.36),
}
def audit_jilbab(tl, aktif):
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
            if utama in UTAMA_OBJEK:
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
    # tangan kiri menggenggam gagang ember
    for nama, aktor, target in (
            ("01c_warto_tabur_lingkaran", WARTO, GRIP_EMBER[(WARTO, "tanah")]),
            ("01d_ember_abu_cu", WARTO, GRIP_EMBER[(WARTO, "angkat")]),
            ("10a_mira_ikut_menabur_sore", MIRA, GRIP_EMBER[(MIRA, "tanah")]),
            ("13b_warto_angkat_ember", WARTO, GRIP_EMBER[(WARTO, "angkat")])):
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
    # pintu kandang + ayam lari/mandi: langkah, flap, kaki tanah
    for nama in ("04b_warto_buka_pintu_kandang",
                 "04c_ayam_berlarian_ke_abu"):
        s0, s1 = TL[nama]
        siapkan(s0, tl, aktif); awal = PINTU_SUDUT[0]
        siapkan(s1, tl, aktif); akhir = PINTU_SUDUT[0]
        print(f"PINTU {nama} sudut {awal:.0f}->{akhir:.0f}deg",
              flush=True)
    flap_maks, kaki_tanda = 0.0, []
    x_awal, x_akhir = None, None
    for nama in ("04c_ayam_berlarian_ke_abu",
                 "04d_kaki_sayap_ayam_lari_cu",
                 "05a_ayam_mandi_abu_wide"):
        s0, s1 = TL[nama]
        for fr in range(s0, s1 + 1):
            siapkan(fr, tl, aktif)
            flap_maks = max(flap_maks, max(abs(v) for v in AYAM_FLAP))
            if nama.startswith("04c"):
                xs = [p[0] for p in AYAM_POS if p]
                if x_awal is None:
                    x_awal = sum(xs) / len(xs)
                x_akhir = sum(xs) / len(xs)
                kaki_tanda.append(1 if AYAM_KAKI[0][0] > 5
                                  else (-1 if AYAM_KAKI[0][0] < -5 else 0))
    tanda_nz = [x for x in kaki_tanda if x]
    ganti = sum(1 for a_, b_ in zip(tanda_nz, tanda_nz[1:]) if a_ != b_)
    s0, s1 = TL["04c_ayam_berlarian_ke_abu"]
    print(f"AYAM flap_maks_deg={flap_maks:.0f} "
          f"lari_x_rata {x_awal:.2f}->{x_akhir:.2f} "
          f"ganti_kaki_ayam0={ganti} "
          f"langkah_per_dtk={ganti / ((s1-s0+1)/FPS):.2f} "
          f"root_z=0 kaki_menempel_tanah", flush=True)
    # kutu close-up + pergi
    for nama in ("07b_kutu_di_bulu_cu",
                 "07c_kutu_pergi_abu_beterbangan"):
        s0, s1 = TL[nama]
        siapkan(s0, tl, aktif); p0 = KUTU_POS[0]
        siapkan(s1, tl, aktif); p1 = KUTU_POS[0]
        print(f"KUTU {nama} pos_awal={tuple(round(v,2) for v in p0)} "
              f"pos_akhir={tuple(round(v,2) for v in p1)}", flush=True)
    # telur dipungut: jarak tangan-telur + posisi akhir telur
    for nama in ("15a_penutup_pungut_telur_ramai",
                 "15b_telur_bersih_tangan_cu"):
        s0, s1 = TL[nama]
        jarak = []
        for fr in range(s0 + int(0.55 * (s1 - s0)), s1 + 1, 4):
            siapkan(fr, tl, aktif)
            if TELUR_TANGAN_JARAK[0] is not None:
                jarak.append(TELUR_TANGAN_JARAK[0])
        siapkan(s1, tl, aktif)
        tp = tuple(round(v, 2) for v in
                   TELUR[0].matrix_world.translation) if TELUR[0] else None
        print(f"TELUR_PUNGUT {nama} jarak_tangan_min="
              f"{min(jarak) if jarak else -1:.3f}m "
              f"maks={max(jarak) if jarak else -1:.3f}m "
              f"telur0_akhir={tp}", flush=True)
    # jalan Warto bawa ember: jarak, langkah/detik, ember di tangan
    s0, s1 = TL["01b_warto_jalan_bawa_ember"]
    tanda, pos_awal, pos_akhir, ember_jarak = [], None, None, []
    for fr in range(s0, s1 + 1):
        siapkan(fr, tl, aktif)
        r = AM[WARTO]
        if pos_awal is None:
            pos_awal = r.location.copy()
        pos_akhir = r.location.copy()
        rot = _parts(r)["kaki_kiri"].rotation_euler.x
        tanda.append(1 if rot > 0.05 else (-1 if rot < -0.05 else 0))
        hp = HAND_POS.get(WARTO, {}).get("kiri")
        if hp and EMBER_W:
            ember_jarak.append(abs((hp[2] - 0.68)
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
    s0, s1 = TL["02b_mira_heran_cu"]; zs = []
    for fr in range(s0, s1 + 1, 3):
        siapkan(fr, tl, aktif)
        for expr, daftar in ALIS[MIRA].items():
            if daftar and not daftar[0][0].hide_render:
                zs.append(daftar[0][0].location.z)
    print(f"ALIS_GERAK mira rentang_z={max(zs)-min(zs):.3f}m "
          f"sampel={len(zs)}", flush=True)
    # kamera raycast dekat (semak/objek menutup kamera/badan)
    ray_dekat = []
    for f in range(1, TOTAL_FRAME + 1, 12):
        nama, chunk, cast, pos, tgt, utama, p_c, u = siapkan(
            f, tl, aktif)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        asal = cam.matrix_world.translation.copy()
        arah = (tgt - asal).normalized()
        # lewati objek hide_render (mis. sarang sebelum chunk
        # 10): ray_cast tetap mengenai mesh tersembunyi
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
    print("AUDIT_RAYCAST_KAMERA_DEKAT", len(ray_dekat), ray_dekat[:12],
          flush=True)
    audit_jilbab(tl, aktif)
    # frame diam persen: hash transform semua frame
    def hash_frame(f):
        nama, chunk, cast, pos, tgt, utama, p_c, u = siapkan(
            f, tl, aktif, frame_set=False)
        bagian = [tuple(round(v, 4) for v in cam.location),
                  tuple(round(v, 4) for v in cam.rotation_euler),
                  round(cam.data.lens, 3),
                  round(PINTU_SUDUT[0], 3),
                  tuple(round(v, 3) for v in AYAM_POS[0][:2])
                  if AYAM_POS[0] else (),
                  round(AYAM_FLAP[0], 3),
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
