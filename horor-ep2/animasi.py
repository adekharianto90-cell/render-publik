#!/usr/bin/env python3
"""Episode 2 Misteri Jam 12 Desa Sei Rotan:
'Mukena Putih Melayang di Pohon Mangga Bu Lastri'

41 shot persis timeline.json Bagian A, 112,25 dtk / 2694 frame
@24fps (bobot tabel = bobot_detik Bagian A; timeline.json di
folder script menimpa bila nama cocok >= separuh). Framing
patokan Bebek + rqLAvldtd6A: vertikal 9:16, tubuh UTUH tidak
terpotong, wajah terbaca shot medium, kamera kata pemicu
(mukena/lonceng/tali/keranjang/mangga/jejak disebut = close-up
cepat besar, lanskap turun dari atas, kelelawar kabur diikuti,
malam/sore/pagi langsung sesuai naskah), kamera dolly/pan/orbit
pelan terbatas lalu BERHENTI (gerak selesai di 75% shot), hard
cut 2,21-3,58 dtk. Shot pembuka ruang aman teks 'EPISODE 2'
0-3 dtk sepertiga atas (teks dari captions Bagian A).

Gerak halus WAJIB (pengguna 20 Des): pose tegas terbaca,
transisi smootherstep 0,45 dtk via G.gerak_pose_halus /
fungsi gerak_* gaya_asalmula terbaru, TIDAK patah-patah.
Jalan ~1 langkah/dtk maju sebanding (0,55 m/langkah, fase dari
jarak tempuh), posisi kontinu antar-shot se-adegan. Dialog
mulut ikut envelope VO asli (Darto chunk03, Lastri 08/13,
Anak 12), narasi tertutup, tertawa mulut berlubang + lidah
TANPA gigi TANPA blush. Jilbab bentuk pertama: hindari
membungkuk sangat dalam / menoleh sangat besar pemakainya
(anak_ngaji2 sore tertawa/melambai saja, Rina meraih moderat).

Koreksi pengguna 21 Des:
- Mangga: goyang HANYA pivot HE2_mangga_pivot_NN (ujung
  tangkai tetap menempel ranting), outline anak buah ikut.
- Mukena: goyang_mukena(root,t,kekuatan) builder per frame
  (bawah lentur lembut, diam jatuh tidak mekar), JANGAN
  rotasi root besar/kaku. Mukena basah bentuk sama.
- Cacat still diperbaiki: kuntilanak 03a jelas sekilas lalu
  geser ke balik batang, Wiryo 16b tubuh utuh, kelelawar
  skala 0,95 mengepak jelas kabur, jejak 16d diperbesar +
  kamera rendah mengikuti, Rina 14b/15b depan tidak tertutup.

Mode:
  blender -b <blend> --python animasi.py -- render S E OUT [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUT SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py + aset_episode2.py dicari di folder script,
folder induk, lalu ~/workspace/desa-tetap[/horor-sei-rotan].
HE2 dibangun in-memory via builder bila belum ada di blend
(slim dari dunia bersama terbaru; file sumber tidak disimpan).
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
import aset_episode2 as A2

FPS = 24
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.cycles.transparent_max_bounces = 4
scene.render.use_persistent_data = False
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

if not bpy.data.objects.get("HE2_mukena"):
    A2.build()

# ---------- cahaya malam/sore/pagi (still Ep2, malam terbaca) ----
w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear()
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
    if o.name.startswith(("DS_", "WL_", "PJ_", "pj_", "HE_")) \
            and not o.name.startswith("HE2_"):
        o.hide_render = True
    if o.name.split('.')[0] == "gigi" or "blush" in o.name.lower():
        o.hide_render = True

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
LAMPU_TERAS = cahaya("HE2_cahaya_teras", (5.2, -22.2, 2.3), 34)
LAMPU_POHON = cahaya("HE2_cahaya_pohon", (1.6, -26.2, 3.0), 30)
LAMPU_ADEGAN = cahaya("HE2_lampu_adegan", (0, -26, 3.2), 26)

def set_cahaya(jenis_cahaya, gelap=0.0):
    if jenis_cahaya == "sore":
        _bg.inputs[0].default_value = (0.55, 0.68, 0.95, 1)
        _bg.inputs[1].default_value = 0.85
        if SUN:
            SUN.data.energy = 2.6; SUN.data.color = (1.0, 0.78, 0.52)
            SUN.rotation_euler = Vector((-0.8, -0.35, -0.45)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        LAMPU_TERAS.data.energy = 6; LAMPU_POHON.data.energy = 5
        LAMPU_ADEGAN.data.energy = 8
    elif jenis_cahaya == "pagi":
        _bg.inputs[0].default_value = (0.62, 0.76, 1.0, 1)
        _bg.inputs[1].default_value = 0.9 - 0.45 * gelap
        if SUN:
            SUN.data.energy = 2.9 - 1.4 * gelap
            SUN.data.color = (1.0, 0.88, 0.66)
            SUN.rotation_euler = Vector((-0.55, 0.3, -0.8)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        LAMPU_TERAS.data.energy = 6; LAMPU_POHON.data.energy = 5
        LAMPU_ADEGAN.data.energy = 10 - 4 * gelap
    else:  # malam horor tapi aset/karakter jelas terbaca
        _bg.inputs[0].default_value = (0.020, 0.045, 0.125, 1)
        _bg.inputs[1].default_value = 1.35
        if SUN:
            SUN.data.energy = 1.05; SUN.data.color = (0.55, 0.68, 1.0)
            SUN.data.angle = math.radians(4)
            SUN.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        LAMPU_TERAS.data.energy = 65; LAMPU_POHON.data.energy = 50
        LAMPU_ADEGAN.data.energy = 38

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 300

def _ss(x):  # smoothstep
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _smoother(x):
    x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)

# ---------- aktor + cache rig ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
AM_BASE = {n: (tuple(o.location), tuple(o.rotation_euler))
           for n, o in AM.items()}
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
GIGI_BLUSH = [o for o in bpy.data.objects
              if o.name.split('.')[0] == "gigi"
              or "blush" in o.name.lower()]

def _sembunyi(o, val):
    if o.hide_render != val:
        o.hide_render = val
    if o.hide_viewport != val:
        o.hide_viewport = val
def tampil(root_obj, on=True):
    for o in ANAK_AM[root_obj.name[3:]]:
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

# ---------- 41 shot persis timeline Bagian A ----------
# (nama, jenis, cast, cam, target, lens, gerak_cam, cahaya, bobot)
SHOTS = []
def shot(nama, jenis, cast, loc, target, lens, gc, cahaya_, bobot):
    SHOTS.append((nama, jenis, set(cast), loc, target, lens, gc,
                  cahaya_, bobot))
D, L, A1, A2N, R, WI, SA = ("darto", "lastri", "anak_ngaji1",
                            "anak_ngaji2", "rina", "wiryo", "sari")
MUK = (2.72, -24.0, 1.85)      # mukena di dahan barat
LON = (2.32, -23.58, 2.32)     # lonceng kecil
JEN = (5.99, -22.95, 1.30)     # jendela kamar Lastri
shot("01a_atas_desa_malam_zoom_pohon_mangga", "atas_desa", {D},
     (-3.0, -31.2, 5.0), (3.0, -24.2, 1.20), 38, "turun", "malam", 2.916667)
shot("01b_sosok_putih_melayang_dahan", "sosok_melayang", set(),
     (0.05, -27.3, 2.10), MUK, 50, "dolly", "malam", 2.916667)
shot("01c_rambut_panjang_sosok_putih_cu", "sosok_cu", set(),
     (0.75, -26.4, 2.35), (2.75, -24.05, 2.10), 55, "orbit", "malam", 2.875)
shot("01d_tawa_pelan_daun_mangga_cu", "daun_cu", set(),
     (0.35, -26.9, 2.55), (2.45, -23.85, 2.25), 52, "orbit", "malam", 2.875)
shot("02a_darto_lewat_mundur", "darto_mundur", {D},
     (-2.5, -29.8, 1.95), (1.7, -25.1, 1.10), 42, "pan", "malam", 3.041667)
shot("02b_darto_wajah_pucat_cu", "darto_pucat", {D},
     (-1.65, -29.4, 1.80), (0.45, -26.05, 1.15), 46, "dolly", "malam", 3.0)
shot("03a_darto_dialog_kuntilanak_cu", "darto_dialog", {D},
     (-2.3, -30.3, 1.95), (1.20, -26.35, 1.10), 40, "dolly", "malam", 2.291667)
shot("04a_jalan_sepi_pohon_mangga", "jalan_sepi", set(),
     (-2.9, -30.2, 2.6), (3.0, -24.3, 1.35), 40, "pan", "malam", 2.416667)
shot("04b_warga_pintu_tertutup", "pintu_tertutup", set(),
     (3.9, -29.6, 2.0), (7.0, -22.6, 1.20), 46, "dolly", "malam", 2.375)
shot("04c_warga_intip_jendela_takut", "intip_jendela", {SA},
     (5.0, -28.6, 1.9), (5.35, -22.80, 1.25), 48, "dolly", "malam", 2.375)
shot("05a_lastri_sore_gantung_dahan", "lastri_gantung", {L},
     (-0.9, -28.7, 2.0), (2.85, -24.25, 1.50), 44, "dolly", "sore", 2.75)
shot("05b_lastri_masuk_rumah", "lastri_masuk", {L},
     (-1.5, -29.7, 2.2), (4.6, -23.9, 1.10), 42, "pan", "sore", 2.75)
shot("05c_tali_jendela_lastri_cu", "tali_jendela_cu", {L},
     (5.1, -27.9, 1.9), (5.30, -22.85, 1.25), 48, "dolly", "sore", 2.708333)
shot("06a_kelelawar_kerubung_mangga", "kelelawar_kerubung", set(),
     (-1.3, -29.7, 2.5), (3.6, -24.4, 2.35), 44, "pan", "malam", 2.625)
shot("06b_sayap_sentuh_dahan_lonceng_cu", "sayap_lonceng_cu", set(),
     (-0.45, -26.9, 2.45), (2.15, -23.70, 2.32), 52, "dolly", "malam", 2.583333)
shot("06c_mangga_matang_kelelawar_cu", "mangga_cu", set(),
     (1.20, -26.85, 2.75), (2.58, -24.92, 2.95), 52, "orbit", "malam", 2.583333)
shot("07a_sosok_putih_bergoyang_melayang", "sosok_bergoyang", set(),
     (0.05, -27.3, 2.10), MUK, 50, "orbit", "malam", 2.541667)
shot("07b_kelelawar_kabur_semua", "kelelawar_kabur", set(),
     (-2.6, -31.2, 3.2), (2.2, -25.2, 3.0), 38, "pan", "malam", 2.541667)
shot("07c_mangga_utuh_dahan_cu", "mangga_utuh_cu", set(),
     (0.55, -27.5, 2.85), (2.70, -24.80, 2.85), 55, "dolly", "malam", 2.5)
shot("08a_lastri_dialog_tunjuk_mukena_cu", "lastri_dialog", {L, A1},
     (-1.6, -30.1, 2.1), (3.55, -25.10, 1.25), 40, "dolly", "malam", 3.291667)
shot("08b_lonceng_tali_ke_jendela_orbit", "tali_orbit", set(),
     (0.0, -27.5, 2.4), LON, 48, "tali", "malam", 3.291667)
shot("09a_mukena_melayang_angin_malam", "mukena_angin", set(),
     (-0.25, -27.6, 2.05), MUK, 48, "orbit", "malam", 3.583333)
shot("09b_lonceng_dikira_tawa_cu", "lonceng_cu", set(),
     (0.35, -26.5, 2.4), LON, 56, "dolly", "malam", 3.541667)
shot("10a_anak_mengintai_bawah_pohon", "anak_mengintai", {A1},
     (-1.7, -29.1, 1.8), (2.25, -24.35, 0.90), 44, "pan", "malam", 2.625)
shot("10b_mangga_jatuh_tanah_cu", "mangga_jatuh_cu", {A1},
     (1.10, -26.4, 1.10), (2.95, -23.15, 0.30), 50, "dolly", "malam", 2.625)
shot("10c_anak_pegang_perut_cu", "anak_perut", {A1},
     (-0.20, -27.3, 1.45), (2.05, -24.25, 0.85), 48, "dolly", "malam", 2.625)
shot("11a_anak_ambil_mangga_cu", "anak_ambil", {A1},
     (0.30, -27.0, 1.30), (2.45, -23.80, 0.55), 48, "dolly", "malam", 3.208333)
shot("11b_lastri_keluar_keranjang", "lastri_keranjang", {L, A1},
     (-1.8, -30.1, 2.05), (3.0, -24.90, 1.0), 40, "pan", "malam", 3.166667)
shot("12a_anak_dialog_minta_maaf_cu", "anak_dialog", {A1, L},
     (-0.40, -28.1, 1.55), (2.45, -24.95, 0.90), 46, "dolly", "malam", 2.625)
shot("13a_lastri_dialog_senyum_cu", "lastri_senyum_dialog", {L, A1},
     (0.50, -28.3, 1.75), (3.45, -24.95, 1.05), 46, "dolly", "malam", 2.208333)
shot("13b_keranjang_bawah_pohon_cu", "keranjang_cu", {L, A1},
     (0.15, -27.7, 1.6), (3.35, -24.30, 0.55), 46, "dolly", "malam", 2.208333)
shot("14a_sore_keranjang_mangga_bawah_pohon", "keranjang_sore", set(),
     (-0.9, -28.5, 1.9), (3.30, -24.05, 0.85), 46, "dolly", "sore", 2.375)
shot("14b_anak_tertawa_lewat_pohon", "anak_tertawa_lewat", {A1, A2N, R},
     (-2.1, -30.5, 2.05), (2.75, -25.40, 1.0), 40, "pan", "sore", 2.375)
shot("14c_anak_ambil_mangga_keranjang_sore", "anak_keranjang_sore",
     {A1, A2N, R, L},
     (-1.6, -29.9, 2.0), (3.30, -24.60, 0.95), 42, "dolly", "sore", 2.375)
shot("15a_mukena_jaga_mangga_kelelawar", "mukena_jaga", set(),
     (0.05, -27.3, 2.10), MUK, 50, "orbit", "sore", 2.375)
shot("15b_anak_berkumpul_bawah_pohon", "anak_berkumpul", {A1, A2N, R, L},
     (-1.9, -30.3, 2.05), (2.95, -25.20, 1.0), 40, "dolly", "sore", 2.375)
shot("15c_pohon_mangga_lebar_sore_hidup", "lebar_sore", {A1, A2N, R, L},
     (-2.6, -31.0, 2.7), (3.2, -24.3, 1.25), 40, "pan", "sore", 2.375)
shot("16a_pagi_mukena_basah_menetes_cu", "mukena_basah_cu", set(),
     (0.05, -27.3, 2.10), MUK, 52, "dolly", "pagi", 3.083333)
shot("16b_lastri_wiryo_heran_mukena_basah", "heran_pagi", {L, WI},
     (-1.9, -30.0, 2.05), (3.70, -24.90, 1.10), 40, "dolly", "pagi", 3.083333)
shot("16c_tanah_kering_tidak_hujan", "tanah_kering", {L, WI},
     (-1.8, -29.6, 1.4), (3.4, -25.0, 0.40), 44, "pan", "pagi", 3.083333)
shot("16d_jejak_kaki_basah_sungai_gelap", "jejak_gelap", set(),
     (2.9, -26.2, 2.6), (2.3, -24.0, 0.05), 46, "jejak", "pagi", 3.083333)

def _bobot_final():
    tj = os.path.join(BASE, "timeline.json")
    if not os.path.exists(tj):
        return {}
    bobot = json.load(open(tj)).get("bobot_detik", {})
    cocok = sum(1 for x in SHOTS if x[0] in bobot)
    return bobot if cocok >= len(SHOTS) // 2 else {}
def timeline():
    bobot = _bobot_final()
    hasil, f = [], 1
    for nama, jenis, cast, loc, target, lens, gc, cah, b in SHOTS:
        n = max(24, int(round(bobot.get(nama, b) * FPS)))
        hasil.append((nama, jenis, cast, loc, target, lens, gc, cah,
                      f, f + n - 1))
        f += n
    return hasil
TL = {x[0]: (x[8], x[9]) for x in timeline()}
TOTAL_FRAME = timeline()[-1][9]
TOTAL_DETIK = TOTAL_FRAME / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# Lip-sync dialog ASLI envelope VO Bagian A (qa/envelope_lipsync_data.py;
# chunk VO tidak ikut repo publik). Darto chunk03, Lastri 08/13,
# Anak(anak_ngaji1) 12; mulai = mulai_beat timeline.json.
# Narasi Bodi amp=0 mulut tertutup; tertawa tidak ditimpa.
LIPSYNC = {
    "darto": [(17.618, "002543233455335787643235555554444565225875210000")],
    "lastri": [
        (50.659, "752025888521333323356565542110000000014788899875457764444332333210000000000013533245752000002465320000000000026988986423565444444656666333433320000000"),
        (81.234, "99888753568533565444444443000000001466442223332100011221000013466523676531025664433333321110000000"),
    ],
    "anak_ngaji1": [(78.621, "7799743345431000000356555552025864321246654333332223200")],
}
def amp_lipsync(nama, tg):
    for mulai, digit in LIPSYNC.get(nama, ()):
        i = int((tg - mulai) * FPS)
        if 0 <= i < len(digit):
            return int(digit[i]) / 9.0
    return 0.0

# ---------- posisi + gerak kontinu per jenis ----------
# POS: jenis -> aktor -> (x, y, hadap°) 0=selatan ke kamera,
# 90=timur, -90=barat, 180=utara. MOVE menimpa posisi:
# aktor -> (p0, p1, hadap0, hadap1, u0, u1, mode jalan/mundur/geser)
POS = {
    "atas_desa": {D: (0.95, -26.15, 62)},
    "darto_mundur": {D: (0.35, -26.15, -42)},
    "darto_pucat": {D: (0.35, -26.15, -42)},
    "darto_dialog": {D: (0.35, -26.15, -42)},
    "intip_jendela": {SA: (5.35, -22.75, -70)},
    "lastri_gantung": {L: (2.55, -24.95, -30)},
    "lastri_masuk": {L: (5.55, -23.35, 65)},
    "tali_jendela_cu": {L: (5.28, -22.72, -52)},
    "lastri_dialog": {L: (4.35, -25.75, -40), A1: (2.70, -25.35, -20)},
    "anak_mengintai": {A1: (1.80, -24.60, 35)},
    "mangga_jatuh_cu": {A1: (2.45, -23.55, 35)},
    "anak_perut": {A1: (2.00, -24.30, -25)},
    "anak_ambil": {A1: (2.35, -23.95, -20)},
    "lastri_keranjang": {L: (3.55, -25.35, -45), A1: (2.05, -24.95, -15)},
    "anak_dialog": {A1: (2.20, -24.95, -15), L: (3.75, -25.15, -35)},
    "lastri_senyum_dialog": {L: (3.65, -25.05, -30), A1: (2.45, -25.45, -10)},
    "keranjang_cu": {L: (3.15, -25.15, -35), A1: (2.00, -25.70, -12)},
    "anak_tertawa_lewat": {A1: (1.55, -25.55, 55), A2N: (2.65, -26.15, 40),
                           R: (3.45, -25.35, 25)},
    "anak_keranjang_sore": {A1: (2.65, -24.95, 30), A2N: (1.15, -26.60, -8),
                            R: (4.30, -26.10, -22), L: (4.95, -24.90, -55)},
    "anak_berkumpul": {A1: (1.35, -25.35, -12), A2N: (2.35, -26.35, 8),
                       R: (3.55, -25.85, -24), L: (4.65, -25.55, -45)},
    "lebar_sore": {A1: (0.85, -26.35, -65), A2N: (1.85, -27.05, -50),
                   R: (2.85, -26.55, -40), L: (4.65, -25.55, -50)},
    "heran_pagi": {WI: (2.45, -26.35, -55), L: (4.70, -25.35, -60)},
    "tanah_kering": {WI: (3.30, -25.65, -60), L: (4.70, -25.35, -65)},
}
MOVE = {
    "atas_desa": {D: ((-0.95, -27.95), (0.15, -26.85), 58, 52, 0.0, 1.0, "jalan")},
    "darto_mundur": {D: ((0.30, -26.55), (0.95, -25.75), 55, -42, 0.0, 0.50, "jalan")},
    "intip_jendela": {SA: ((5.35, -22.75), (5.75, -22.55), -70, -95, 0.55, 0.95, "geser")},
    "lastri_masuk": {L: ((3.30, -25.90), (5.00, -24.60), 62, 72, 0.0, 1.0, "jalan")},
    "anak_mengintai": {A1: ((0.95, -25.85), (1.80, -24.60), 42, 35, 0.0, 0.95, "jalan")},
    "lastri_keranjang": {
        L: ((4.90, -24.70), (3.55, -25.60), -115, -45, 0.0, 0.95, "jalan"),
        A1: ((2.35, -24.55), (2.05, -24.95), -5, -15, 0.45, 0.75, "mundur")},
    "anak_tertawa_lewat": {
        A1: ((0.85, -26.15), (2.05, -25.55), 62, 55, 0.0, 1.0, "jalan"),
        A2N: ((1.70, -27.00), (2.90, -26.40), 55, 40, 0.0, 1.0, "jalan"),
        R: ((3.10, -26.10), (4.20, -25.50), 45, 25, 0.0, 1.0, "jalan")},
    "lebar_sore": {
        A1: ((1.85, -25.85), (0.85, -26.35), -65, -65, 0.0, 1.0, "jalan"),
        A2N: ((2.85, -26.45), (1.85, -27.05), -55, -50, 0.0, 1.0, "jalan"),
        R: ((3.75, -26.05), (2.85, -26.55), -45, -40, 0.0, 1.0, "jalan")},
}
# mundur Darto sesudah kaget (fase kaki terbalik, bukan meluncur)
MUNDUR_DARTO = ((0.95, -25.75), (0.35, -26.15), 0.65, 1.0)

def posisi_aktor(jenis, nama, u):
    """(x, y, hadap, kecepatan, jarak_tempuh, mode) frame ini."""
    mv = MOVE.get(jenis, {}).get(nama)
    if jenis == "darto_mundur" and nama == D and u >= MUNDUR_DARTO[2]:
        p0, p1, u0, u1 = MUNDUR_DARTO
        k = _smoother((u - u0) / (u1 - u0))
        x = p0[0] + (p1[0] - p0[0]) * k
        y = p0[1] + (p1[1] - p0[1]) * k
        jarak = math.dist(p0, p1) * k
        return x, y, -42, 0.55, jarak, "mundur"
    if mv:
        p0, p1, h0, h1, u0, u1, mode = mv
        k = max(0.0, min(1.0, (u - u0) / max(0.01, u1 - u0)))
        ke = _smoother(k) if mode == "geser" else k
        x = p0[0] + (p1[0] - p0[0]) * ke
        y = p0[1] + (p1[1] - p0[1]) * ke
        hadap = h0 + (h1 - h0) * _smoother(k)
        dur = 2.8
        kec = math.dist(p0, p1) / max(0.1, (u1 - u0) * dur) \
            if u0 <= u <= u1 else 0.0
        return x, y, hadap, kec, math.dist(p0, p1) * ke, mode
    x, y, hadap = POS.get(jenis, {}).get(nama, (0, -26, -30))
    return x, y, hadap, 0.0, 0.0, "diam"

# ---------- pose halus per jenis ----------
def P(expr, lk=(-8, 12, 4), rk=(-8, -12, -4), kep=(2, 0, 4),
      brot=(0, 0, 0), bloc=(0, 0, 0.55)):
    return {"expr": expr, "lengan_kiri_rot": lk, "lengan_kanan_rot": rk,
            "kepala_rot": kep, "badan_rot": brot, "badan_loc": bloc}
SEQ = {
    "darto_pucat": {D: [(1.2, P("kaget", (-45, 65, 10), (-45, -65, -10),
                                (-10, 0, -6), (6, 0, 0))),
                        (1.2, P("kaget", (-52, 30, 12), (-95, -32, -12),
                                (6, 0, 10), (6, 0, 0)))]},
    "darto_dialog": {D: [(1.15, P("kaget", (-20, 18, 6), (-108, -10, -6),
                                  (-4, 0, -8), (-6, 0, 0))),
                         (1.15, P("kaget", (-45, 65, 10), (-95, -32, -10),
                                  (-8, 0, 6), (5, 0, 0)))]},
    "intip_jendela": {SA: [(1.15, P("kaget", (-58, 42, 14), (-96, -18, -8),
                                    (6, 0, 14), (-9, 0, 0))),
                           (1.15, P("kaget", (-45, 65, 10), (-45, -65, -10),
                                    (2, 0, -8), (4, 0, 0)))]},
    "lastri_gantung": {L: [(1.25, P("senyum", (-55, 22, 10), (-148, -24, -6),
                                    (-13, 0, 6), (-5, 0, 0))),
                           (1.25, P("senyum", (-35, 16, 8), (-128, -18, -10),
                                    (-8, 0, -5), (-3, 0, 0)))]},
    "tali_jendela_cu": {L: [(1.25, P("senyum", (-30, 16, 12), (-72, -14, -10),
                                     (6, 0, 8))),
                            (1.25, P("senyum", (-18, 14, 10), (-88, -10, -6),
                                     (2, 0, 12)))]},
    "lastri_dialog": {
        L: [(1.5, P("senyum", (-20, 18, 6), (-108, -10, -6), (-8, 0, -6), (-5, 0, 0))),
            (1.5, P("senyum", (-58, 26, 12), (-62, -20, -12), (4, 0, 7), (-5, 0, 0)))],
        A1: [(1.5, P("kaget", (-45, 65, 10), (-45, -65, -10), (-8, 0, 5), (5, 0, 0))),
             (1.5, P("senyum", (-30, 20, 8), (-30, -20, -8), (5, 0, -5)))]},
    "anak_perut": {A1: [(1.25, P("menangis", (-42, 18, 22), (-58, -12, -16),
                                 (18, 0, -6), (-16, 0, 3), (0, 0.03, 0.50))),
                        (1.25, P("netral", (-36, 20, 24), (-66, -10, -14),
                                 (14, 0, 5), (-12, 0, -3), (0, 0.03, 0.51)))]},
    "mangga_jatuh_cu": {A1: [(1.25, P("netral", (-42, 18, 22), (-58, -12, -16),
                                      (16, 0, -5), (-14, 0, 3), (0, 0.03, 0.51))),
                             (1.25, P("kaget", (-30, 24, 10), (-72, -16, -10),
                                      (8, 0, 6), (-8, 0, 0), (0, 0.02, 0.53)))]},
    "anak_ambil": {A1: [(1.5, P("netral", (-40, 18, 16), (-82, -10, -8),
                                (20, 0, -4), (-26, 0, 3), (0, 0.05, 0.46))),
                        (1.5, P("senyum", (-35, 20, 14), (-64, -14, -14),
                                (10, 0, 5), (-14, 0, -2), (0, 0.03, 0.51)))]},
    "anak_dialog": {
        A1: [(1.25, P("netral", (-52, 28, 18), (-52, -28, -18),
                      (17, 0, 5), (-10, 0, 0), (0, 0.02, 0.52))),
             (1.25, P("netral", (-58, 30, 16), (-42, -24, -14),
                      (13, 0, -5), (-8, 0, 0), (0, 0.02, 0.52)))],
        L: [(1.25, P("senyum", (-46, 20, 16), (-46, -20, -16), (8, 0, 6))),
            (1.25, P("senyum", (-40, 18, 14), (-52, -18, -14), (5, 0, -5)))]},
    "lastri_senyum_dialog": {
        L: [(1.1, P("senyum", (-30, 22, 10), (-62, -20, -14), (4, 0, -7), (-5, 0, 0))),
            (1.1, P("senyum", (-58, 26, 12), (-28, -24, -10), (7, 0, 7), (-5, 0, 0)))],
        A1: [(1.1, P("senyum", (-42, 22, 14), (-42, -22, -14), (6, 0, 5))),
             (1.1, P("senyum", (-30, 20, 10), (-52, -18, -12), (3, 0, -5)))]},
    "keranjang_cu": {
        L: [(1.1, P("senyum", (-52, 20, 14), (-52, -20, -14),
                    (14, 0, 4), (-18, 0, 0), (0, 0.04, 0.49))),
            (1.1, P("senyum", (-20, 18, 6), (-92, -12, -8),
                    (6, 0, -6), (-6, 0, 0)))],
        A1: [(1.1, P("senyum", (-42, 22, 14), (-42, -22, -14), (6, 0, 5))),
             (1.1, P("tertawa", (-20, 110, 0), (-20, -110, 0), (-11, 0, 6), (3, 0, 0)))]},
    "anak_keranjang_sore": {
        A1: [(1.15, P("senyum", (-35, 18, 12), (-78, -12, -8),
                      (15, 0, -4), (-18, 0, 2), (0, 0.04, 0.49))),
             (1.15, P("senyum", (-30, 20, 10), (-58, -16, -14),
                      (6, 0, 5), (-8, 0, 0), (0, 0.02, 0.53)))],
        R: [(1.15, P("senyum", (-28, 18, 8), (-64, -16, -12), (8, 0, -6), (-8, 0, 0))),
            (1.15, P("senyum", (-42, 24, 12), (-42, -24, -12), (4, 0, 6)))]},
    "heran_pagi": {
        WI: [(1.4, P("kaget", (-20, 18, 6), (-108, -10, -6), (-4, 0, -8), (-6, 0, 0))),
             (1.4, P("kaget", (-52, 30, 12), (-95, -32, -12), (6, 0, 10), (6, 0, 0)))],
        L: [(1.4, P("kaget", (-30, 22, 8), (-105, -25, -18), (9, 0, 7), (-7, 0, 0))),
            (1.4, P("kaget", (-58, 28, 14), (-58, -28, -14), (12, 0, -5), (-9, 0, 0),
                    (0, 0.02, 0.53)))]},
    "tanah_kering": {
        WI: [(1.4, P("kaget", (-20, 18, 6), (-92, -12, -8), (10, 0, -6), (-8, 0, 0))),
             (1.4, P("netral", (-30, 20, 8), (-30, -20, -8), (14, 0, 5), (-6, 0, 0)))],
        L: [(1.4, P("kaget", (-45, 40, 10), (-45, -40, -10), (4, 0, 6), (4, 0, 0))),
            (1.4, P("netral", (-25, 16, 8), (-72, -14, -10), (8, 0, -7), (-6, 0, 0)))]},
}
EXPR_JALAN = {"atas_desa": "netral", "darto_mundur": "netral",
              "lastri_masuk": "senyum", "anak_mengintai": "netral",
              "lastri_keranjang": "senyum", "anak_tertawa_lewat": "tertawa",
              "lebar_sore": "senyum"}
OFFSET = {D: 0.0, L: 0.37, A1: 0.73, A2N: 1.11, R: 1.53, WI: 0.91, SA: 0.53}

def pose_aktor(jenis, nama, t, tg, u, kec, jarak, mode):
    r = AM[nama]
    # tertawa sore: fungsi gerak_tertawa (mulut berlubang+lidah)
    if jenis in ("anak_berkumpul",) and nama in (A1, A2N, R, L):
        if nama == A2N:
            G.gerak_melambai(r, tg + OFFSET[nama], "senyum")
            G.set_expr(r, "tertawa")
        else:
            G.gerak_tertawa(r, tg + OFFSET[nama])
        return
    if jenis == "anak_tertawa_lewat" and mode == "jalan":
        # jalan sambil tertawa: kaki jalan, lengan terangkat
        G.gerak_jalan(r, jarak / 0.55, expr="tertawa", condong=4)
        d = G._parts(r)
        g = math.sin(tg * 2 * math.pi * 2.6 + OFFSET[nama] * 5)
        d["lengan_kiri"].rotation_euler = (math.radians(-20 + 10 * g),
                                           math.radians(118), 0)
        d["lengan_kanan"].rotation_euler = (math.radians(-20 - 10 * g),
                                            math.radians(-118), 0)
        d["kepala"].rotation_euler = (math.radians(-11 + 5 * g), 0,
                                      math.radians(6 * g))
        return
    if jenis == "darto_mundur" and nama == D and 0.50 <= u < 0.65:
        G.gerak_kaget(r, (u - 0.50) * 3.04)
        return
    if mode in ("jalan", "mundur") and kec > 0.06:
        tanda = -1 if mode == "mundur" else 1
        G.gerak_jalan(r, tanda * jarak / 0.55,
                      expr=EXPR_JALAN.get(jenis, "senyum"),
                      condong=7 if mode == "jalan" else -4)
        if jenis == "lastri_keranjang" and nama == L:
            d = G._parts(r)  # dua tangan kontak keranjang di depan
            d["lengan_kiri"].rotation_euler = (math.radians(-46),
                                               math.radians(20), math.radians(16))
            d["lengan_kanan"].rotation_euler = (math.radians(-46),
                                                math.radians(-20), math.radians(-16))
        if jenis == "anak_mengintai":
            d = G._parts(r)
            d["badan"].rotation_euler.x = math.radians(-16)
            d["kepala"].rotation_euler.x = math.radians(10)
        return
    seq = SEQ.get(jenis, {}).get(nama)
    if seq:
        G.gerak_pose_halus(r, t + OFFSET.get(nama, 0), seq)
        return
    if jenis == "anak_keranjang_sore" and nama == L:
        G.gerak_melambai(r, tg, "senyum"); return
    if jenis == "anak_keranjang_sore" and nama == A2N:
        G.gerak_tertawa(r, tg + 0.4); return
    if jenis == "lebar_sore" and nama == L:
        G.gerak_melambai(r, tg, "senyum"); return
    if jenis == "lastri_keranjang" and nama == A1:
        G.gerak_pose_halus(r, t, [(1.2, P("kaget", (-45, 65, 10),
                                          (-45, -65, -10), (-8, 0, 5), (5, 0, 0))),
                                  (1.2, P("netral", (-52, 28, 18),
                                          (-52, -28, -18), (15, 0, -5),
                                          (-9, 0, 0), (0, 0.02, 0.52)))])
        return
    G.gerak_diam_hidup(r, tg + OFFSET.get(nama, 0), "senyum")

# ---------- aset HE2 + hewan ----------
def _obj(nama):
    return bpy.data.objects.get(nama)
MUKENA = _obj("HE2_mukena"); MUKENA_BASAH = _obj("HE2_mukena_basah")
LONCENG_ROOT = _obj("HE2_lonceng_tali")
KERANJANG = _obj("HE2_keranjang_mangga")
JEJAK = _obj("HE2_jejak_basah")
MANGGA_ROOT = _obj("HE2_mangga_pohon")
KUNTI = _obj("HANTU_kuntilanak"); POCONG = _obj("HANTU_pocong")
BATS = [_obj(f"HE2_kelelawar_{i}") for i in (1, 2, 3)]
PIVOT_MANGGA = [o for o in bpy.data.objects
                if o.name.startswith("HE2_mangga_pivot_")]
MANGGA_JATUH = [_obj(f"HE2_mangga_jatuh_{i:02d}") for i in range(3)]
MANGGA_JATUH_POS = [tuple(o.location) for o in MANGGA_JATUH if o]
MANGGA_KERANJANG = [_obj(f"HE2_mangga_keranjang_{i:02d}") for i in range(6)]
MK_POS = [tuple(o.location) for o in MANGGA_KERANJANG if o]
BANDUL = [o for o in LONCENG_ROOT.children_recursive
          if "bandul" in o.name or "bibir" in o.name] if LONCENG_ROOT else []
BANDUL_POS = [(o, tuple(o.location)) for o in BANDUL]
TETES = [o for o in MUKENA_BASAH.children_recursive
         if "tetes" in o.name] if MUKENA_BASAH else []
TETES_POS = [(o, tuple(o.location)) for o in TETES]
SAYAP = []
for b in BATS:
    if b:
        SAYAP.append([(c, tuple(c.rotation_euler),
                       1 if c.location.x >= 0 else -1)
                      for c in b.children_recursive if "sayap" in c.name])
    else:
        SAYAP.append([])
if JEJAK:  # jejak diperjelas (cacat still 10): telapak x1,6 dan
    # diangkat di atas permukaan jalan/tanah (z bawaan 0,016
    # tertimbun aspal sehingga tidak terlihat sama sekali)
    for c in JEJAK.children_recursive:
        c.scale = (c.scale.x * 1.6, c.scale.y * 1.6, c.scale.z)
        c.location.z = 0.075
POHON = _obj("pohon_01_island")
POHON_ROT = tuple(POHON.rotation_euler) if POHON else (0, 0, 0)
# semak/rumput dekat zona untuk gerak hidup (bukan DS_/PJ_)
SEMAK = []
for o in bpy.data.objects:
    if o.type == 'MESH' and ("semak" in o.name.lower()
                             or "rumput" in o.name.lower()) \
            and not o.name.startswith(("DS_", "PJ_", "WL_")):
        q = o.matrix_world.translation
        if -8 <= q.x <= 14 and -34 <= q.y <= -14:
            SEMAK.append((o, tuple(o.rotation_euler)))
SEMAK = SEMAK[:40]

KEKUATAN_MUKENA = {
    "atas_desa": 0.7, "sosok_melayang": 0.95, "sosok_cu": 0.9,
    "daun_cu": 0.85, "darto_mundur": 0.8, "darto_pucat": 0.8,
    "darto_dialog": 0.8, "jalan_sepi": 0.75, "pintu_tertutup": 0.6,
    "intip_jendela": 0.6, "lastri_gantung": 0.3, "lastri_masuk": 0.35,
    "tali_jendela_cu": 0.85, "kelelawar_kerubung": 0.9,
    "sayap_lonceng_cu": 1.15, "mangga_cu": 0.9, "sosok_bergoyang": 1.25,
    "kelelawar_kabur": 1.2, "mangga_utuh_cu": 0.8,
    "lastri_dialog": 0.7, "tali_orbit": 0.9, "mukena_angin": 1.3,
    "lonceng_cu": 1.1, "anak_mengintai": 0.55, "mangga_jatuh_cu": 0.5,
    "anak_perut": 0.5, "anak_ambil": 0.5, "lastri_keranjang": 0.55,
    "anak_dialog": 0.5, "lastri_senyum_dialog": 0.5, "keranjang_cu": 0.45,
    "keranjang_sore": 0.4, "anak_tertawa_lewat": 0.4,
    "anak_keranjang_sore": 0.4, "mukena_jaga": 0.45,
    "anak_berkumpul": 0.4, "lebar_sore": 0.4, "mukena_basah_cu": 0.35,
    "heran_pagi": 0.35, "tanah_kering": 0.3, "jejak_gelap": 0.25,
}
JENIS_BASAH = {"mukena_basah_cu", "heran_pagi", "tanah_kering",
               "jejak_gelap"}

def bat_pos(i, jenis, u, tg):
    """(pos, terlihat, kepak_hz) kelelawar i pada shot ini."""
    if jenis in ("kelelawar_kerubung", "sayap_lonceng_cu", "mangga_cu"):
        if jenis == "sayap_lonceng_cu" and i == 0:
            return ((1.55 + 0.10 * math.sin(tg * 2.1), -24.55,
                     2.72 + 0.07 * math.sin(tg * 7.0)), True, 7.0)
        if jenis == "mangga_cu" and i == 0:
            return ((1.55, -25.55, 3.55 + 0.06 * math.sin(tg * 5.0)),
                    True, 5.0)
        pusat = (2.35, -25.45, 3.20)
        rad = (1.55, 1.95, 1.25)[i]
        ang = tg * (1.15 + 0.22 * i) + i * 2.2
        return ((pusat[0] + rad * math.cos(ang),
                 pusat[1] + rad * 0.82 * math.sin(ang),
                 pusat[2] + 0.28 * math.sin(tg * 1.7 + i * 2.0)),
                True, 7.5)
    if jenis == "kelelawar_kabur":
        awal = [(1.85, -26.9, 2.95), (5.10, -23.4, 3.40), (6.30, -26.2, 3.10)][i]
        akhir = [(-4.8, -25.8, 4.9), (0.8, -31.5, 5.6), (8.5, -28.5, 5.0)][i]
        k = _smoother(u)
        return (tuple(awal[j] + (akhir[j] - awal[j]) * k
                      + (0.10 * math.sin(tg * 9 + i) if j == 2 else 0)
                      for j in range(3)), True, 8.0)
    if jenis == "mukena_jaga" and i == 0:
        ang = tg * 0.85
        return ((0.5 + 1.6 * math.cos(ang), -25.5 + 1.2 * math.sin(ang),
                 4.80 + 0.2 * math.sin(tg * 1.3)), True, 6.5)
    if jenis in ("sosok_melayang", "daun_cu") and i == 0:
        ang = tg * 0.7 + 1.0
        return ((6.2 + 2.0 * math.cos(ang), -27.2 + 1.5 * math.sin(ang),
                 4.1 + 0.18 * math.sin(tg * 1.5)), True, 6.5)
    return ((0, -30, 4), False, 7.0)

def tangan_pos(nama, jenis, u, tinggi=0.78, maju=0.44):
    x, y, hadap, *_ = posisi_aktor(jenis, nama, u)
    h = math.radians(hadap)
    return Vector((x + math.sin(h) * maju, y - math.cos(h) * maju, tinggi))

def aset_update(jenis, t, tg, u):
    basah = jenis in JENIS_BASAH
    tampil_root(MUKENA, not basah)
    tampil_root(MUKENA_BASAH, basah)
    tampil_root(MANGGA_ROOT, True)
    tampil_root(LONCENG_ROOT, True)
    kek = KEKUATAN_MUKENA.get(jenis, 0.6)
    # mukena lentur via builder (bawah bergoyang lembut, outline ikut)
    A2.goyang_mukena(MUKENA_BASAH if basah else MUKENA, tg, kek)
    if basah:  # tetes jatuh bergantian dari hem, reset di ujung kain
        for i, (o, pos0) in enumerate(TETES_POS):
            frac = (tg * 0.55 + i * 0.27) % 1.0
            o.location = (pos0[0], pos0[1], pos0[2] - frac * 0.95)
            s = 1.0 - 0.35 * frac
            o.scale = (s, s, 1.0 + 0.5 * frac)
    # bandul lonceng berayun seirama ting (tali statis tidak digeser)
    ayun = 0.035 * kek * math.sin(tg * 2 * math.pi * 1.9)
    for o, pos0 in BANDUL_POS:
        o.location = (pos0[0] + ayun, pos0[1], pos0[2])
    # mangga: goyang pivot saja, tangkai tetap menempel ranting
    amp_m = 0.065 if jenis in ("mangga_cu", "mangga_utuh_cu",
                               "mukena_jaga", "kelelawar_kerubung") else 0.028
    for i, piv in enumerate(PIVOT_MANGGA):
        piv.rotation_euler = (
            amp_m * math.sin(tg * 1.9 + i * 1.37),
            amp_m * 0.7 * math.sin(tg * 1.55 + i * 2.11), 0)
    # pohon mangga: kanopi/batang goyang sangat kecil dari pangkal
    if POHON:
        POHON.rotation_euler = (
            POHON_ROT[0] + 0.0045 * math.sin(tg * 1.15),
            POHON_ROT[1] + 0.0035 * math.sin(tg * 0.95 + 1.0),
            POHON_ROT[2])
    for i, (o, rot0) in enumerate(SEMAK):
        g = 0.016 * math.sin(tg * 1.6 + i * 0.83)
        o.rotation_euler = (rot0[0] + g, rot0[1] + g * 0.6, rot0[2])
    # kelelawar mengepak jelas (skala 0,95, bukan siluet kecil still)
    for i, b in enumerate(BATS):
        if not b:
            continue
        pos, terlihat, hz = bat_pos(i, jenis, u, tg)
        tampil_root(b, terlihat)
        if not terlihat:
            continue
        pos2, _, _ = bat_pos(i, jenis, min(1.0, u + 0.02), tg + 0.05)
        dx, dy = pos2[0] - pos[0], pos2[1] - pos[1]
        heading = math.degrees(math.atan2(dx, -dy)) if (dx or dy) else -60
        if jenis == "mangga_cu" and i == 0:
            heading = 55  # menoleh ke sosok putih/mangga
        if jenis == "sayap_lonceng_cu" and i == 0:
            heading = 95  # profil timur: sayap terbentang terbaca
        b.location = pos
        _sk = 1.12 if jenis in ("kelelawar_kabur", "kelelawar_kerubung") else 0.95
        b.scale = (_sk, _sk, _sk)
        b.rotation_euler = (math.radians(-8), 0, math.radians(heading))
        kepak = math.sin(tg * 2 * math.pi * hz + i * 1.9)
        for c, rot0, sx in SAYAP[i]:
            c.rotation_euler = (rot0[0],
                                rot0[1] + math.radians(-30 * sx) * kepak,
                                rot0[2])
    # kuntilanak sekilas jelas lalu geser ke balik batang (bukan blink)
    if KUNTI:
        if jenis == "darto_dialog":
            k = _smoother((u - 0.72) / 0.28)
            x = 2.10 + (3.85 - 2.10) * k
            y = -26.85 + (-25.35 + 26.85) * k
            tampil_root(KUNTI, True)
            KUNTI.location = (x, y, 0.30)
            KUNTI.rotation_euler = (0, 0, math.radians(-35 + 55 * k))
            G.gerak_kuntilanak(KUNTI, tg)
            KUNTI.location.z += 0.28
        elif jenis == "lonceng_cu":
            k = _smoother((u - 0.55) / 0.45)
            tampil_root(KUNTI, True)
            KUNTI.location = (3.90 + 1.10 * k, -22.35 - 0.30 * k, 0.30)
            KUNTI.rotation_euler = (0, 0, math.radians(-42 + 40 * k))
            G.gerak_kuntilanak(KUNTI, tg)
            KUNTI.location.z += 0.28
        else:
            tampil_root(KUNTI, False)
    tampil_root(POCONG, False)
    # keranjang: dibawa Lastri 11b-13a, ditaruh bawah pohon 13b-15c,
    # digeser pagi agar tidak menutupi jejak
    if KERANJANG:
        if jenis in ("lastri_keranjang", "anak_dialog",
                     "lastri_senyum_dialog"):
            tampil_root(KERANJANG, True)
            p = tangan_pos(L, jenis, u, tinggi=0.06, maju=0.52)
            KERANJANG.location = (p.x, p.y, 0.10)
            KERANJANG.rotation_euler = (0, 0, 0)
        elif jenis in ("keranjang_cu", "keranjang_sore",
                       "anak_tertawa_lewat", "anak_keranjang_sore",
                       "mukena_jaga", "anak_berkumpul", "lebar_sore"):
            tampil_root(KERANJANG, True)
            KERANJANG.location = (3.30, -24.20, 0.0)
            KERANJANG.rotation_euler = (0, 0, 0)
        elif jenis in JENIS_BASAH:
            tampil_root(KERANJANG, True)
            KERANJANG.location = (3.85, -22.30, 0.0)
            KERANJANG.rotation_euler = (0, 0, 0)
        else:
            tampil_root(KERANJANG, False)
    # mangga jatuh pertama: tanah -> tangan anak 11a -> dipegang s.d. 13b
    if MANGGA_JATUH and MANGGA_JATUH[0]:
        m0 = MANGGA_JATUH[0]
        if jenis == "anak_ambil":
            k = _smoother((u - 0.45) / 0.40)
            p_tanah = Vector(MANGGA_JATUH_POS[0])
            p_tangan = tangan_pos(A1, jenis, u, tinggi=0.62, maju=0.46)
            m0.location = p_tanah.lerp(p_tangan, k)
        elif jenis in ("lastri_keranjang", "anak_dialog",
                       "lastri_senyum_dialog", "keranjang_cu"):
            m0.location = tangan_pos(A1, jenis, u, tinggi=0.72, maju=0.42)
        elif jenis in ("keranjang_sore", "anak_tertawa_lewat",
                       "anak_keranjang_sore", "mukena_jaga",
                       "anak_berkumpul", "lebar_sore") or jenis in JENIS_BASAH:
            m0.location = MANGGA_JATUH_POS[0]  # mangga jatuh lain di tanah
        else:
            m0.location = MANGGA_JATUH_POS[0]
    # mangga atas keranjang: diambil anak sore, dipegang berkumpul/pulang
    if MANGGA_KERANJANG and len(MANGGA_KERANJANG) > 5:
        m5 = MANGGA_KERANJANG[5]
        if jenis == "anak_keranjang_sore":
            k = _smoother((u - 0.40) / 0.40)
            p_ker = Vector(KERANJANG.location) + Vector(MK_POS[5])
            p_tangan = tangan_pos(A1, jenis, u, tinggi=0.80, maju=0.44)
            p = p_ker.lerp(p_tangan, k)
            m5.location = p - Vector(KERANJANG.location)
        elif jenis in ("anak_berkumpul", "lebar_sore"):
            p = tangan_pos(A1, jenis, u, tinggi=0.80, maju=0.44)
            m5.location = p - Vector(KERANJANG.location)
        else:
            m5.location = MK_POS[5]
    tampil_root(JEJAK, jenis == "jejak_gelap")
    for o in GIGI_BLUSH:  # TANPA GIGI, TANPA BLUSH selalu
        _sembunyi(o, True)

# ---------- kamera: gerak terbatas lalu berhenti, hard cut ----------
def kamera_anim(gc, u, loc, target, lens, jenis, tg, dur):
    loc, target = Vector(loc), Vector(target)
    e = _ss(u / 0.75)  # berhenti di 25% terakhir shot
    pos, tgt, ln = loc.copy(), target.copy(), lens
    if gc == "turun":  # lanskap atas desa turun ke pohon mangga
        pos = Vector((-6.2, -34.0, 8.6)).lerp(loc, e)
        tgt = Vector((1.2, -25.6, 0.45)).lerp(target, e)
        ln = 34 + 4 * e
    elif gc == "orbit":
        ang = (e - 0.5) * math.radians(15)
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca,
                               rel.z + 0.08 * e))
    elif gc == "pan":
        pos = loc + Vector((0.60 * e, 0.18 * e, 0.07 * e))
        tgt = target + Vector((0.38 * e, 0, 0))
    elif gc == "tali":  # lonceng -> mengikuti tali -> jendela kamar
        pos = loc.lerp(Vector((5.0, -28.2, 2.0)), e)
        tgt = target.lerp(Vector(JEN), e)
        tgt.y -= math.sin(e * math.pi) * 1.20  # busur selatan hindari batang
    elif gc == "jejak":  # rendah mengikuti jejak basah ke jalan barat
        pos = loc.lerp(Vector((0.4, -26.6, 2.4)), e)
        tgt = target.lerp(Vector((-0.60, -24.75, 0.05)), e)
    else:  # dolly: objek disebut langsung CU, dorong pelan lalu stop
        arah = target - loc; arah.normalize()
        sisi = Vector((-arah.y, arah.x, 0))
        pos = (loc - arah * (0.55 * (1 - e)) + sisi * (0.22 * (1 - e))
               + Vector((0, 0, 0.10 * (1 - e))))
    # getar kaget singkat saja (Darto mundur / dialog kuntilanak)
    getar = 0.0
    if jenis == "darto_mundur" and 0.48 <= u <= 0.60:
        getar = 1 - abs(u - 0.54) / 0.06
    elif jenis == "darto_dialog" and u * dur < 0.28:
        getar = 1 - (u * dur) / 0.28
    if getar > 0:
        pos = pos + Vector((math.sin(tg * 95) * 0.018 * getar, 0,
                            math.cos(tg * 83) * 0.011 * getar))
    cam.location = pos; cam.data.lens = ln
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    LAMPU_ADEGAN.location = (pos.x * 0.55 + tgt.x * 0.45,
                             pos.y * 0.55 + tgt.y * 0.45,
                             max(pos.z, tgt.z) + 1.7)
    return pos

_KHUSUS = ("AM_", "RM_", "HE2_", "HE_", "HANTU_", "bebek_", "beringin",
           "Kamera", "DS_", "WL_", "PJ_", "pj_", "pohon_01", "rumah_02",
           "rumah_03", "tanah", "jalan", "aspal")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    if _khusus:
        if _o.name.startswith(("DS_", "WL_", "PJ_", "pj_", "RM_", "bebek_")) \
                or (_o.name.startswith("HE_")
                    and not _o.name.startswith("HE2_")) \
                or _o.name.split('.')[0] == "gigi" \
                or "blush" in _o.name.lower():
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
            _sembunyi(o, hide_awal or (pos - tgt).length > 42)

def siapkan(f, tl, aktif=[None]):
    nama, jenis, cast, loc, target, lens, gc, cah, s0, s1 = next(
        x for x in tl if x[8] <= f <= x[9])
    if nama != aktif[0]:
        aktif[0] = nama; culling(target)
        print("SHOT", nama, s0, s1, flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS; tg = f / FPS
    gelap = _ss((u - 0.55) / 0.45) if jenis == "jejak_gelap" else 0.0
    set_cahaya(cah, gelap)
    hanya(cast)
    for nama_a in cast:
        if nama_a not in AM:
            continue
        x, y, hadap, kec, jarak, mode = posisi_aktor(jenis, nama_a, u)
        r = AM[nama_a]
        r.location = (x, y, 0.02)
        r.rotation_euler = (0, 0, math.radians(hadap))
        pose_aktor(jenis, nama_a, t, tg, u, kec, jarak, mode)
    hanya(cast)
    for nama_a in cast:  # lip-sync sesudah pose; narasi amp 0
        if nama_a in AM:
            G.set_lipsync(AM[nama_a], amp_lipsync(nama_a, tg))
    aset_update(jenis, t, tg, u)
    pos = kamera_anim(gc, u, loc, target, lens, jenis, tg,
                      (s1 - s0 + 1) / FPS)
    return nama, jenis, cast, pos

def render(f0, f1, outdir, samples=16, lebar=720):
    if os.environ.get("QA_CEPAT"):
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 1
        scene.cycles.transparent_max_bounces = 1
        scene.cycles.adaptive_threshold = 0.2
        scene.cycles.use_light_tree = False
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][9]
    print("TOTAL_FRAME", total, "TIMELINE",
          "final" if _bobot_final() else "bobot-animasi", flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        nama = siapkan(f, tl, aktif)[0]
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

def audit():
    tl = timeline(); aktif = [None]
    for x in tl:
        nama, jenis, cast = x[0], x[1], x[2]
        fmid = (x[8] + x[9]) // 2
        pos = siapkan(fmid, tl, aktif)[3]
        pos2 = siapkan(min(fmid + 12, x[9]), tl, aktif)[3]
        siapkan(fmid, tl, aktif)
        titik = [(n, AM[n].location.xy) for n in cast if n in AM]
        if KUNTI and not KUNTI.hide_render:
            titik.append(("kuntilanak", KUNTI.location.xy))
        dmin, pasangan = 99.0, ""
        for i in range(len(titik)):
            for j in range(i + 1, len(titik)):
                d = (Vector(titik[i][1]) - Vector(titik[j][1])).length
                if d < dmin:
                    dmin, pasangan = d, f"{titik[i][0]}~{titik[j][0]}"
        dpohon = min([(Vector(t[1]) - Vector((4.42, -24.65))).length
                      for t in titik], default=99.0)
        gigi = sum(1 for o in GIGI_BLUSH if not o.hide_render)
        def sidik():
            vals = []
            for n in cast:
                if n in AM:
                    d = G._parts(AM[n])
                    vals += [round(math.degrees(
                        d[k].rotation_euler.x), 1) for k in
                        ("lengan_kiri", "lengan_kanan", "kepala")]
                    vals.append(round(AM[n].location.x, 3))
                    vals.append(round(AM[n].location.y, 3))
            for i, b in enumerate(BATS):
                if b and not b.hide_render:
                    vals.append(round(b.location.x, 3))
                    vals.append(round(b.location.z, 3))
            _muk = MUKENA_BASAH if (MUKENA_BASAH and not MUKENA_BASAH.hide_render) else MUKENA
            if _muk and not _muk.hide_render:
                sk = None
                for c in _muk.children_recursive:
                    if c.type == 'MESH' and c.data.shape_keys and \
                            "angin_x_a" in c.data.shape_keys.key_blocks:
                        sk = c.data.shape_keys.key_blocks["angin_x_a"].value
                        break
                vals.append(round(sk or 0, 3))
            for o, _p in TETES_POS[:2]:
                if not o.hide_render:
                    vals.append(round(o.location.z, 3))
            return vals
        s1v = sidik()
        siapkan(min(fmid + 13, x[9]), tl, aktif)
        s2v = sidik()
        siapkan(fmid, tl, aktif)
        berubah = sum(1 for a, b in zip(s1v, s2v) if abs(a - b) > 0.02)
        print(f"AUDIT {nama} jarak_min={dmin:.2f} {pasangan} "
              f"jarak_pohon={dpohon:.2f} "
              f"cam_gerak={(pos2 - pos).length:.3f} gigi_blush={gigi} "
              f"pose_berubah={berubah}/{len(s1v)}", flush=True)
    for aktor, daftar in LIPSYNC.items():
        for mulai, digit in daftar:
            aktif_n = sum(1 for c in digit if int(c) / 9.0 > 0.07)
            transisi = sum(1 for a, b in zip(digit, digit[1:])
                           if (int(a) > 0) != (int(b) > 0))
            print(f"LIPSYNC {aktor} mulai={mulai} frame={len(digit)} "
                  f"aktif={aktif_n} transisi={transisi}", flush=True)
    for shot_nama, t_off in (("03a_darto_dialog_kuntilanak_cu", 0.55),
                             ("08a_lastri_dialog_tunjuk_mukena_cu", 0.85),
                             ("12a_anak_dialog_minta_maaf_cu", 0.30),
                             ("13a_lastri_dialog_senyum_cu", 0.55),
                             ("01b_sosok_putih_melayang_dahan", 0.5)):
        f = int(T(shot_nama, 0) * FPS + t_off * FPS)
        nama_f, jenis_f, cast_f, _ = siapkan(f, tl, aktif)
        for n in ("darto", "lastri", "anak_ngaji1"):
            mulut = [c for c in AM[n].children_recursive
                     if c.name.split('.')[0] == "mulut_lipsync"]
            m = mulut[0] if mulut else None
            print(f"LIPSYNC_FRAME f{f} {nama_f} {n} cast={n in cast_f} "
                  f"amp={amp_lipsync(n, f / FPS):.2f} "
                  f"mulut_tampil={bool(m) and not m.hide_render} "
                  f"skala_z={m.scale.z:.3f}" if m else
                  f"LIPSYNC_FRAME f{f} {nama_f} {n} mulut_tidak_ada",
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
elif args and args[0] == "total":
    tl = timeline()
    print("TOTAL_FRAME", tl[-1][9], "SHOT", len(tl), "TIMELINE",
          "final" if _bobot_final() else "bobot-animasi")
    for x in tl:
        print("SHOTRANGE", x[0], x[8], x[9])
print("ANIMASI_SELESAI")
