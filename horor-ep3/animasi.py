#!/usr/bin/env python3
"""Episode 3 Misteri Jam 12 Desa Sei Rotan:
'Suara Perempuan Menangis di Sungai Sei Rotan'

41 shot persis timeline.json Bagian A, 111,08 dtk / 2666 frame
@24fps (bobot tabel = bobot_detik Bagian A; timeline.json di
folder script menimpa bila nama cocok >= separuh). Framing
patokan Bebek + 8qsUSELeDh4: vertikal 9:16, tubuh UTUH tidak
terpotong, wajah terbaca shot medium, kamera kata pemicu
(bambu/botol, orang-orangan, lampu teras, karung gabah, air
naik disebut = close-up cepat besar 70-100% frame), kamera
rendah dolly/pan/orbit pelan terbatas lalu BERHENTI (gerak
selesai di 75% shot), hard cut 1,88-3,42 dtk. Shot pembuka
ruang aman teks 'EPISODE 3' 0-3 dtk sepertiga atas (teks dari
captions Bagian A).

Gerak halus WAJIB: pose tegas terbaca, transisi smootherstep
0,45 dtk via G.gerak_pose_halus / fungsi gerak_* gaya_asalmula
terbaru, TIDAK patah-patah. JALAN MELANGKAH NYATA (pengguna
21 Des 13:30): kaki bergantian terangkat-menapak lutut
menekuk ~1 langkah/dtk, maju root sebanding langkah
(0,55 m/langkah, fase dari jarak tempuh), posisi kontinu
antar-shot se-adegan (Wiryo 02a->02b, Wati 05a->05b->05c,
warga 15a), BUKAN bergeser/meluncur. Tertawa (13:31): mulut
berlubang + lidah TANPA gigi TANPA blush, KEDUA tangan ke
atas menjulang terlihat (lengan +-158 derajat patokan still
09), perut bergoyang, kepala goyang. Menangis tangan ke mata
+ air mata ekspresi menangis. Dialog mulut ikut envelope VO
asli (Wiryo chunk03, Wati chunk12), narasi Bodi tertutup.

Cacat still diperbaiki di animasi: Wiryo kaget/dialog wajah
terbaca menghadap kamera, kuntilanak sekilas di dahan latar
tidak menutupi Wiryo; Wati sore berjalan ke selatan wajah
terbaca + bambu/botol bawaan di tangan terlihat; gaun
orang-orangan kain berlipatan (lipatan diperkuat builder,
lengan kayu + tangan jerami keluar gaun, ikat pinggang),
bawah lentur goyang_mukena tidak mekar outline ikut; air
naik warna saluran menyatu, permukaan naik di bawah puncak
pematang; penduduk latar nyasar disembunyikan (hanya cast);
satu lampu teras samping pintu, bohlam padam->menyala 11b;
karung gabah tanpa ikat padi; burung paruh ke depan mengepak
kabur; daun/padi/riak air bergerak, hanya bangunan diam.
Anti-tembus terkunci, air satu-satunya pengecualian.

Mode:
  blender -b <blend> --python animasi.py -- render S E OUT [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUT SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py + aset_episode2.py + aset_episode3.py dicari
di folder script, folder induk, lalu ~/workspace/desa-tetap
[/horor-sei-rotan]. HE3 dibangun in-memory via builder bila
belum ada di blend (slim dari dunia bersama terbaru; file
sumber tidak disimpan).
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
import aset_episode3 as A3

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

if not bpy.data.objects.get("HE3_bambu_botol"):
    A3.build()

# ---------- cahaya malam/sore/pagi (still Ep3, malam terbaca) ----
w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear()
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
    if o.name.startswith(("DS_", "WL_", "PJ_", "pj_", "HE_", "HE2_",
                          "RM_", "bebek_", "SL_")) \
            and not o.name.startswith("HE3_"):
        o.hide_render = True
    if o.name.split('.')[0] == "gigi" or "blush" in o.name.lower():
        o.hide_render = True
_meter = bpy.data.objects.get("meter_listrik_rumah_04")
if _meter:
    _meter.hide_render = True

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
LAMPU_SUNGAI = cahaya("HE3_cahaya_sungai", (-7.5, 3.8, 3.4), 70)
LAMPU_TERAS = cahaya("HE3_cahaya_teras", (4.6, 8.6, 2.4), 36)
LAMPU_ADEGAN = cahaya("HE3_lampu_adegan", (-6, -4, 3), 45)
BOHLAM_MAT = bpy.data.materials.get("HE3_BohlamTeras")

def set_cahaya(jenis_cahaya, gelap=0.0, teras_nyala=0.0):
    if jenis_cahaya == "sore":
        _bg.inputs[0].default_value = (0.55, 0.68, 0.95, 1)
        _bg.inputs[1].default_value = 0.85
        if SUN:
            SUN.data.energy = 2.6; SUN.data.color = (1.0, 0.78, 0.52)
            SUN.rotation_euler = Vector((-0.8, -0.35, -0.45)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        LAMPU_SUNGAI.data.energy = 8
        LAMPU_TERAS.data.energy = 6
        LAMPU_ADEGAN.data.energy = 8
    elif jenis_cahaya == "pagi":
        _bg.inputs[0].default_value = (0.62, 0.76, 1.0, 1)
        _bg.inputs[1].default_value = 0.9
        if SUN:
            SUN.data.energy = 2.9; SUN.data.color = (1.0, 0.88, 0.66)
            SUN.rotation_euler = Vector((-0.55, 0.3, -0.8)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        LAMPU_SUNGAI.data.energy = 14
        LAMPU_TERAS.data.energy = 6
        LAMPU_ADEGAN.data.energy = 24
    else:  # malam horor tapi aset/karakter jelas terbaca
        _bg.inputs[0].default_value = (0.020, 0.045, 0.125, 1)
        _bg.inputs[1].default_value = 1.5 * (1 - 0.55 * gelap)
        if SUN:
            SUN.data.energy = 1.25 * (1 - 0.5 * gelap)
            SUN.data.color = (0.55, 0.68, 1.0)
            SUN.data.angle = math.radians(4)
            SUN.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized(
                ).to_track_quat("-Z", "Y").to_euler()
        LAMPU_SUNGAI.data.energy = 72 * (1 - 0.45 * gelap)
        LAMPU_TERAS.data.energy = 4 + 52 * teras_nyala
        LAMPU_ADEGAN.data.energy = 46 * (1 - 0.45 * gelap)
    if BOHLAM_MAT and BOHLAM_MAT.use_nodes:
        bs = [n for n in BOHLAM_MAT.node_tree.nodes
              if n.type == 'BSDF_PRINCIPLED']
        if bs:
            bs[0].inputs["Emission Strength"].default_value = \
                0.04 + 2.2 * teras_nyala

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 300

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _smoother(x):
    x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)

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
W, WI, B, S, D = "wati", "wiryo", "pak_bambang", "sari", "darto"
ORANG = (-7.20, 2.70, 2.60)    # orang-orangan di dahan barat
BAMBU = (-8.80, 4.60, 0.95)    # bambu+botol pematang timur
LAMPU = (5.20, 9.12, 1.87)     # bohlam teras rumah_04
shot("01a_atas_desa_jam_dua_turun_beringin", "atas_desa", {WI},
     (-14.5, 10.5, 6.5), (-6.8, 3.2, 1.20), 36, "turun", "malam", 2.791667)
shot("01b_sosok_putih_dahan_tangisan", "sosok_dahan", set(),
     (-12.8, -0.5, 3.0), ORANG, 50, "orbit", "malam", 2.791667)
shot("01c_permukaan_sungai_riakan_cu", "sungai_cu", set(),
     (-10.1, -0.2, 1.05), (-9.95, 3.2, 0.05), 52, "dolly", "malam", 2.75)
shot("01d_daun_beringin_tangisan_cu", "daun_cu", set(),
     (-11.8, 5.8, 3.4), (-7.6, 2.9, 3.10), 52, "orbit", "malam", 2.75)
shot("02a_wiryo_pulang_ronda_jalan", "wiryo_jalan", {WI},
     (-12.3, -2.6, 1.9), (-7.1, 1.25, 1.00), 42, "pan", "malam", 2.5)
shot("02b_wiryo_berhenti_kaget", "wiryo_kaget", {WI},
     (-10.9, -1.0, 1.75), (-7.0, 0.75, 1.05), 46, "dolly", "malam", 2.5)
shot("02c_sosok_gaun_putih_dahan_cu", "sosok_cu", set(),
     (-11.2, 0.0, 2.9), ORANG, 55, "orbit", "malam", 2.5)
shot("03a_wiryo_dialog_kuntilanak_cu", "wiryo_dialog", {WI},
     (-9.9, -0.7, 1.7), (-6.95, 0.85, 1.05), 48, "dolly", "malam", 1.875)
shot("04a_jalan_tepi_sungai_sepi", "jalan_sepi", set(),
     (-13.5, -3.5, 2.4), (-7.8, 2.2, 1.10), 40, "pan", "malam", 2.458333)
shot("04b_pintu_warga_tertutup_malam", "pintu_tertutup", set(),
     (0.8, 4.6, 1.9), (5.7, 8.3, 1.15), 46, "pan", "malam", 2.458333)
shot("04c_warga_intip_jendela_takut", "intip_jendela", {S},
     (1.6, 5.2, 1.8), (5.5, 7.6, 1.10), 48, "dolly", "malam", 2.416667)
shot("05a_wati_santai_sore_sawah", "wati_jalan", {W},
     (-13.6, 3.4, 2.0), (-8.2, 6.9, 1.00), 42, "pan", "sore", 2.875)
shot("05b_wati_bawa_bambu_botol_cu", "wati_bawaan_cu", {W},
     (-11.6, 2.7, 1.55), (-8.1, 5.45, 0.95), 50, "dolly", "sore", 2.833333)
shot("05c_wati_pasang_tepi_sungai", "wati_pasang", {W},
     (-12.4, 0.9, 2.1), (-8.55, 4.25, 0.95), 46, "dolly", "sore", 2.833333)
shot("06a_angin_dari_sungai_malam", "angin_malam", set(),
     (-14.8, 9.6, 2.6), (-9.2, 4.8, 1.20), 40, "pan", "malam", 2.875)
shot("06b_bambu_botol_bersiul_cu", "bambu_botol_cu", set(),
     (-8.5, 8.8, 1.45), (-8.8, 4.6, 0.90), 56, "dolly", "malam", 2.875)
shot("06c_beringin_daun_bergoyang_tangisan", "beringin_tangisan", set(),
     (-13.2, -1.2, 2.8), (-7.3, 2.8, 2.50), 48, "orbit", "malam", 2.833333)
shot("07a_burung_hinggap_sawah_wati", "burung_hinggap", set(),
     (-10.9, 0.9, 1.70), (-13.9, 4.3, 1.10), 50, "pan", "malam", 2.791667)
shot("07b_burung_terbang_kabur_semua", "burung_kabur", set(),
     (-10.9, 0.8, 2.1), (-14.8, 5.4, 1.90), 44, "pan", "malam", 2.75)
shot("08a_reveal_bukan_kuntilanak", "reveal", set(),
     (-11.4, 0.2, 3.0), ORANG, 48, "reveal", "malam", 2.541667)
shot("08b_siulan_angin_bambu_berongga_cu", "bambu_cu", set(),
     (-6.3, 2.6, 1.35), (-9.15, 4.65, 1.35), 56, "dolly", "malam", 2.5)
shot("08c_botol_kosong_tepi_sungai_cu", "botol_cu", set(),
     (-6.15, 3.15, 1.15), (-8.35, 4.50, 0.85), 56, "dolly", "malam", 2.5)
shot("09a_orang_orangan_gaun_putih_dahan", "orang_orangan", set(),
     (-11.6, 0.4, 2.95), ORANG, 50, "orbit", "malam", 3.375)
shot("09b_wati_tunjuk_orang_orangan_beringin", "wati_tunjuk", {W},
     (-12.6, 1.5, 2.0), (-7.35, 5.35, 1.30), 42, "dolly", "malam", 3.375)
shot("10a_kenangan_suami_buat_bambu_teras", "kenangan_teras", {W, B},
     (0.0, 4.4, 2.0), (4.5, 8.1, 0.95), 42, "dolly", "sore", 2.75)
shot("10b_wati_menangis_teringat_suami_cu", "wati_menangis", {W},
     (2.85, 6.85, 1.65), (4.55, 8.90, 1.15), 52, "dolly", "sore", 2.708333)
shot("10c_bambu_siulan_teras_cu", "bambu_teras_cu", {B},
     (1.7, 5.7, 1.30), (4.05, 8.0, 0.80), 52, "dolly", "sore", 2.708333)
shot("11a_wati_tersenyum_dengar_siulan", "wati_senyum_malam", {W},
     (0.6, 5.2, 1.95), (4.85, 8.45, 1.15), 46, "pan", "malam", 3.166667)
shot("11b_wati_nyalakan_lampu_teras_cu", "lampu_cu", {W},
     (2.55, 6.50, 1.80), (5.05, 8.85, 1.45), 50, "dolly", "malam", 3.166667)
shot("12a_wati_dialog_sawahnya_dijaga_cu", "wati_dialog", {W},
     (2.0, 5.9, 1.8), (4.9, 8.55, 1.20), 50, "dolly", "malam", 2.458333)
shot("13a_lampu_teras_menyala_sungai_jauh", "lampu_jauh", {W},
     (0.5, -1.5, 2.2), (4.8, 8.4, 1.30), 44, "pan", "malam", 3.083333)
shot("13b_sawah_terjaga_bambu_botol_malam", "sawah_terjaga", set(),
     (-14.6, 9.8, 2.6), (-9.4, 4.9, 1.15), 40, "pan", "malam", 3.041667)
shot("14a_panen_bagikan_padi_tetangga", "panen_bagi", {W, S, D},
     (-16.4, 2.6, 2.1), (-11.7, 6.8, 0.95), 42, "dolly", "pagi", 3.416667)
shot("14b_warga_tertawa_tepi_sawah", "warga_tertawa", {W, S, D},
     (-16.4, 2.6, 2.0), (-11.65, 6.8, 1.00), 42, "dolly", "pagi", 3.375)
shot("15a_warga_lewat_sungai_jam_dua", "warga_lewat", {S, D},
     (-11.9, -2.2, 1.85), (-6.7, 2.0, 1.00), 46, "pan", "malam", 2.208333)
shot("15b_bambu_botol_jaga_sawah_malam", "bambu_jaga", set(),
     (-8.5, 8.8, 1.45), BAMBU, 54, "orbit", "malam", 2.208333)
shot("15c_wati_lampu_teras_tersenyum_jauh", "wati_teras_jauh", {W},
     (0.2, 4.9, 2.0), (4.8, 8.4, 1.20), 44, "dolly", "malam", 2.166667)
shot("16a_malam_jumat_tangisan_berhenti", "tangisan_berhenti", set(),
     (-8.5, 8.8, 1.45), BAMBU, 56, "dolly", "malam", 2.5)
shot("16b_angin_bertiup_daun_bergoyang", "angin_heran", {W, WI},
     (-13.2, 3.2, 2.1), (-7.3, 5.7, 1.15), 46, "pan", "malam", 2.458333)
shot("16c_air_sungai_tiba_tiba_naik_cu", "air_naik_cu", set(),
     (-10.0, -0.4, 1.55), (-10.0, 4.4, 0.12), 50, "dolly", "malam", 2.458333)
shot("16d_wiryo_wati_heran_tepi_sungai_gelap", "heran_gelap", {W, WI},
     (-12.8, 3.0, 2.1), (-7.2, 5.6, 1.10), 44, "mundur", "malam", 2.458333)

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
# chunk VO tidak ikut repo publik). Wiryo chunk03 mulai 18,574 dtk,
# Wati chunk12 mulai 79,251 dtk. Narasi Bodi amp=0 mulut tertutup;
# tertawa/menangis tidak ditimpa.
LIPSYNC = {
    "wiryo": [(18.574, "6544688644320134457776665457874357631")],
    "wati": [(79.251, "000012244420136886300000145643334433467532579974100")],
}
def amp_lipsync(nama, tg):
    for mulai, digit in LIPSYNC.get(nama, ()):
        i = int((tg - mulai) * FPS)
        if 0 <= i < len(digit):
            return int(digit[i]) / 9.0
    return 0.0

# ---------- posisi + gerak kontinu per jenis ----------
# POS: jenis -> aktor -> (x, y, hadap) 0=selatan, 90=timur,
# -90=barat, 180=utara. MOVE: aktor -> (p0, p1, h0, h1, u0, u1,
# mode, durasi_shot). Jalan: kecepatan ~0,55 m/dtk = cadence
# 1 langkah/dtk x stride 0,55 m; fase kaki dari jarak tempuh.
POS = {
    "wiryo_kaget": {WI: (-7.0, 0.62, -62)},
    "wiryo_dialog": {WI: (-7.0, 0.62, -52)},
    "intip_jendela": {S: (5.62, 7.05, -95)},
    "wati_pasang": {W: (-8.15, 3.85, -105)},
    "wati_tunjuk": {W: (-6.40, 6.60, -100)},
    "kenangan_teras": {B: (4.25, 7.55, -62), W: (4.55, 8.95, -42)},
    "wati_menangis": {W: (4.55, 8.95, -48)},
    "bambu_teras_cu": {B: (4.25, 7.55, -62)},
    "wati_senyum_malam": {W: (4.95, 8.60, -62)},
    "lampu_cu": {W: (4.95, 8.60, -62)},
    "wati_dialog": {W: (4.95, 8.60, -58)},
    "lampu_jauh": {W: (4.95, 8.60, -62)},
    "panen_bagi": {W: (-12.60, 6.20, -70), S: (-11.20, 7.00, -55),
                   D: (-10.05, 6.60, -85)},
    "warga_tertawa": {W: (-12.60, 6.20, -45), S: (-11.20, 7.00, -40),
                      D: (-10.05, 6.60, -65)},
    "wati_teras_jauh": {W: (4.95, 8.60, -62)},
    "angin_heran": {W: (-7.25, 6.55, -102), WI: (-6.60, 5.00, -116)},
    "heran_gelap": {W: (-7.25, 6.55, -102), WI: (-6.60, 5.00, -116)},
}
MOVE = {
    "atas_desa": {WI: ((-7.0, 2.60), (-7.0, 1.05), -8, -8, 0.0, 1.0,
                       "jalan", 2.791667)},
    "wiryo_jalan": {WI: ((-7.0, 2.05), (-7.0, 0.68), -8, -8, 0.0, 1.0,
                         "jalan", 2.5)},
    "wati_jalan": {W: ((-8.05, 7.95), (-8.05, 6.38), -10, -10, 0.0, 1.0,
                       "jalan", 2.875)},
    "wati_bawaan_cu": {W: ((-8.05, 6.38), (-8.05, 4.88), -10, -14, 0.0,
                           1.0, "jalan", 2.833333)},
    "warga_lewat": {
        S: ((-6.85, 3.55), (-6.85, 2.33), -6, -6, 0.0, 1.0,
            "jalan", 2.208333),
        D: ((-6.05, 3.95), (-6.05, 2.73), 4, 4, 0.0, 1.0,
            "jalan", 2.208333)},
    "intip_jendela": {S: ((5.62, 7.05), (5.30, 6.55), -95, -60, 0.55,
                          0.95, "geser", 2.416667)},
}
# jarak tempuh kumulatif sebelum shot jalan (fase kaki kontinu
# antar-shot se-adegan, posisi tidak reset)
JARAK_AWAL = {("wiryo_jalan", WI): 1.55, ("wati_bawaan_cu", W): 1.57,
              ("warga_lewat", D): 0.27}  # fase Darto setengah langkah dari Sari

def posisi_aktor(jenis, nama, u):
    """(x, y, hadap, kecepatan, jarak_tempuh, mode) frame ini."""
    mv = MOVE.get(jenis, {}).get(nama)
    if mv:
        p0, p1, h0, h1, u0, u1, mode, dur = mv
        k = max(0.0, min(1.0, (u - u0) / max(0.01, u1 - u0)))
        ke = _smoother(k) if mode == "geser" else k
        x = p0[0] + (p1[0] - p0[0]) * ke
        y = p0[1] + (p1[1] - p0[1]) * ke
        hadap = h0 + (h1 - h0) * _smoother(k)
        kec = math.dist(p0, p1) / max(0.1, (u1 - u0) * dur) \
            if u0 <= u <= u1 else 0.0
        jarak = JARAK_AWAL.get((jenis, nama), 0.0) \
            + math.dist(p0, p1) * ke
        return x, y, hadap, kec, jarak, mode
    x, y, hadap = POS.get(jenis, {}).get(nama, (-7, 2, -40))
    return x, y, hadap, 0.0, 0.0, "diam"

# ---------- pose halus per jenis ----------
def P(expr, lk=(-8, 12, 4), rk=(-8, -12, -4), kep=(2, 0, 4),
      brot=(0, 0, 0), bloc=(0, 0, 0.55)):
    return {"expr": expr, "lengan_kiri_rot": lk, "lengan_kanan_rot": rk,
            "kepala_rot": kep, "badan_rot": brot, "badan_loc": bloc}
SEQ = {
    "wiryo_kaget": {WI: [(1.2, P("kaget", (-45, 65, 10), (-45, -65, -10),
                                 (-14, 0, -6), (7, 0, 0))),
                         (1.2, P("kaget", (-52, 30, 12), (-95, -32, -12),
                                 (-10, 0, 10), (6, 0, 0)))]},
    "wiryo_dialog": {WI: [(0.95, P("kaget", (-20, 18, 6), (-108, -10, -6),
                                   (-10, 0, -8), (-6, 0, 0))),
                          (0.95, P("kaget", (-45, 65, 10), (-95, -32, -10),
                                   (-12, 0, 6), (5, 0, 0)))]},
    "intip_jendela": {S: [(1.15, P("kaget", (-58, 42, 14), (-96, -18, -8),
                                   (6, 0, 14), (-9, 0, 0))),
                          (1.15, P("kaget", (-118, -24, 0), (-118, 24, 0),
                                   (14, 0, -6), (4, 0, 0)))]},
    "wati_pasang": {W: [(1.4, P("senyum", (-62, 20, 14), (-78, -14, -10),
                                (18, 0, 5), (-24, 0, 2), (0, 0.04, 0.48))),
                        (1.4, P("senyum", (-48, 18, 12), (-92, -10, -8),
                                (12, 0, -5), (-18, 0, -2), (0, 0.03, 0.50)))]},
    "kenangan_teras": {
        B: [(1.35, P("senyum", (-52, 16, 14), (-66, -14, -12),
                     (18, 0, 6), (-16, 0, 3), (0, 0.03, 0.50))),
            (1.35, P("senyum", (-44, 18, 16), (-80, -10, -8),
                     (22, 0, -5), (-20, 0, -3), (0, 0.04, 0.48)))],
        W: [(1.35, P("senyum", (-30, 18, 8), (-42, -16, -10),
                     (8, 0, -6), (-6, 0, 0))),
            (1.35, P("netral", (-38, 20, 10), (-36, -18, -8),
                     (12, 0, 5), (-8, 0, 0)))]},
    "bambu_teras_cu": {B: [(1.3, P("senyum", (-52, 16, 14), (-66, -14, -12),
                                   (18, 0, 6), (-16, 0, 3), (0, 0.03, 0.50))),
                           (1.3, P("senyum", (-44, 18, 16), (-80, -10, -8),
                                   (22, 0, -5), (-20, 0, -3),
                                   (0, 0.04, 0.48)))]},
    "wati_senyum_malam": {W: [(1.55, P("senyum", (-24, 18, 8), (-58, -18, -12),
                                       (-4, 0, -7), (-5, 0, 0))),
                              (1.55, P("senyum", (-42, 22, 10), (-34, -20, -10),
                                       (2, 0, 7), (-4, 0, 0)))]},
    "lampu_cu": {W: [(1.55, P("senyum", (-24, 18, 8), (-122, -20, -12),
                              (-8, 0, -6), (-5, 0, 0))),
                     (1.55, P("senyum", (-36, 20, 10), (-128, -16, -10),
                              (-12, 0, 6), (-4, 0, 0)))]},
    "wati_dialog": {W: [(1.2, P("senyum", (-24, 18, 8), (-62, -18, -12),
                                (2, 0, -7), (-5, 0, 0))),
                        (1.2, P("senyum", (-46, 24, 12), (-36, -22, -10),
                                (5, 0, 7), (-5, 0, 0)))]},
    "panen_bagi": {
        W: [(1.65, P("senyum", (-58, 22, 14), (-58, -22, -14),
                     (10, 0, 4), (-14, 0, 2), (0, 0.03, 0.51))),
            (1.65, P("senyum", (-30, 18, 8), (-84, -14, -10),
                     (4, 0, -6), (-6, 0, 0)))],
        S: [(1.65, P("senyum", (-52, 24, 12), (-52, -24, -12),
                     (8, 0, -5), (-10, 0, 0))),
            (1.65, P("senyum", (-40, 20, 10), (-64, -18, -12),
                     (5, 0, 6), (-8, 0, 0)))],
        D: [(1.65, P("senyum", (-46, 20, 12), (-46, -20, -12),
                     (9, 0, 5), (-11, 0, 0), (0, 0.02, 0.52))),
            (1.65, P("senyum", (-34, 18, 10), (-70, -16, -12),
                     (5, 0, -6), (-7, 0, 0)))]},
    "angin_heran": {
        W: [(1.2, P("kaget", (-45, 65, 10), (-45, -65, -10),
                    (-10, 0, 6), (6, 0, 0))),
            (1.2, P("kaget", (-30, 22, 8), (-105, -25, -18),
                    (4, 0, -7), (-7, 0, 0)))],
        WI: [(1.2, P("kaget", (-20, 18, 6), (-108, -10, -6),
                     (-6, 0, -8), (-6, 0, 0))),
             (1.2, P("kaget", (-52, 30, 12), (-95, -32, -12),
                     (2, 0, 10), (6, 0, 0)))]},
    "heran_gelap": {
        W: [(1.2, P("kaget", (-30, 22, 8), (-105, -25, -18),
                    (4, 0, -7), (-7, 0, 0))),
            (1.2, P("kaget", (-58, 28, 14), (-58, -28, -14),
                    (8, 0, 5), (-9, 0, 0), (0, 0.02, 0.53)))],
        WI: [(1.2, P("kaget", (-52, 30, 12), (-95, -32, -12),
                     (2, 0, 10), (6, 0, 0))),
             (1.2, P("kaget", (-20, 18, 6), (-108, -10, -6),
                     (-6, 0, -8), (-6, 0, 0)))]},
}
EXPR_JALAN = {"atas_desa": "netral", "wiryo_jalan": "netral",
              "wati_jalan": "senyum", "wati_bawaan_cu": "senyum",
              "warga_lewat": "senyum"}
OFFSET = {W: 0.0, WI: 0.37, B: 0.73, S: 1.11, D: 1.53}

def pose_aktor(jenis, nama, t, tg, u, kec, jarak, mode):
    r = AM[nama]
    if jenis == "warga_tertawa":
        # tertawa: perut bergoyang + kepala goyang (gerak_tertawa)
        # + KEDUA tangan menjulang ke atas terlihat (lengan
        # +-158 derajat, koreksi pengguna 21 Des 13:31)
        G.gerak_tertawa(r, tg + OFFSET[nama])
        d = G._parts(r)
        g = math.sin((tg + OFFSET[nama]) * 2 * math.pi * 2.6)
        d["lengan_kiri"].rotation_euler = (
            math.radians(-18 + 9 * g), math.radians(140), 0)
        d["lengan_kanan"].rotation_euler = (
            math.radians(-18 - 9 * g), math.radians(-140), 0)
        for k in ("siku_kiri", "siku_kanan"):
            if k in d:
                d[k].rotation_euler = (math.radians(-6 + 6 * g), 0, 0)
        return
    if jenis == "wati_menangis":
        G.gerak_menangis(r, tg)  # tangan ke mata, bahu bergetar
        d = G._parts(r)  # tegaskan tangan menempel ke mata
        g = math.sin(tg * 2 * math.pi * 1.9)
        d["lengan_kiri"].rotation_euler = (
            math.radians(-140 + 7 * g), math.radians(-25), 0)
        d["lengan_kanan"].rotation_euler = (
            math.radians(-140 - 7 * g), math.radians(25), 0)
        for k in ("siku_kiri", "siku_kanan"):
            if k in d:
                d[k].rotation_euler = (math.radians(-12), 0, 0)
        return
    if jenis == "wati_tunjuk":
        G.gerak_menunjuk(r, tg, "senyum")
        return
    if mode == "jalan" and kec > 0.06:
        # melangkah nyata: fase dari jarak tempuh, 1 langkah =
        # 0,55 m; kaki bergantian terangkat-menapak, lutut
        # menekuk saat mengayun (gerak_jalan gaya_asalmula)
        G.gerak_jalan(r, jarak / 0.55,
                      expr=EXPR_JALAN.get(jenis, "senyum"), condong=7)
        if jenis in ("wati_jalan", "wati_bawaan_cu"):
            d = G._parts(r)  # tangan kanan memegang bawaan
            d["lengan_kanan"].rotation_euler = (
                math.radians(-42), math.radians(-20), math.radians(-14))
        return
    seq = SEQ.get(jenis, {}).get(nama)
    if seq:
        G.gerak_pose_halus(r, t + OFFSET.get(nama, 0), seq)
        return
    G.gerak_diam_hidup(r, tg + OFFSET.get(nama, 0), "senyum")

# ---------- aset HE3 + hewan + elemen hidup ----------
def _obj(nama):
    return bpy.data.objects.get(nama)
BAMBU_BOTOL = _obj("HE3_bambu_botol")
ORANG_ORANGAN = _obj("HE3_orang_orangan")
LAMPU_TERAS_ROOT = _obj("HE3_lampu_teras")
PANEN = _obj("HE3_panen_padi")
AIR_NAIK = _obj("HE3_air_naik")
BAWAAN = _obj("HE3_bawaan_wati")
KUNTI = _obj("HANTU_kuntilanak"); POCONG = _obj("HANTU_pocong")
BURUNG = [_obj(f"HE3_burung_{i}") for i in range(1, 6)]
SAYAP = []
for b in BURUNG:
    if b:
        SAYAP.append([(c, tuple(c.rotation_euler),
                       1 if c.location.x >= 0 else -1)
                      for c in b.children_recursive
                      if "sayap" in c.name])
    else:
        SAYAP.append([])
BERINGIN = [o for o in bpy.data.objects
            if o.name.split('.')[0] == "beringin" and o.type == 'MESH']
BERINGIN_ROT = [(o, tuple(o.rotation_euler)) for o in BERINGIN]
# padi dekat sawah Bu Wati untuk goyang angin (bukan DS_/PJ_)
PADI = []
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.split('.')[0] == "padi":
        q = o.matrix_world.translation
        if -22 <= q.x <= -12.5 and -2 <= q.y <= 14:
            PADI.append((o, tuple(o.rotation_euler)))
PADI = PADI[:60]
SEMAK = []
for o in bpy.data.objects:
    if o.type == 'MESH' and ("semak" in o.name.lower()
                             or "rumput" in o.name.lower()) \
            and not o.name.startswith(("DS_", "PJ_", "WL_", "RM_")):
        q = o.matrix_world.translation
        if -16 <= q.x <= 8 and -6 <= q.y <= 14:
            SEMAK.append((o, tuple(o.rotation_euler)))
SEMAK = SEMAK[:40]
RIAK = _obj("riak_saluran")
RIAK_ANAK = [(c, tuple(c.location), tuple(c.scale))
             for c in RIAK.children_recursive] if RIAK else []
IKAN = _obj("ikan_kecil_saluran")
KUNANG = _obj("kunang_senja_sawah")
KUNANG_ANAK = [(c, tuple(c.location))
               for c in KUNANG.children_recursive] if KUNANG else []

KEKUATAN_GAUN = {
    "atas_desa": 1.0, "sosok_dahan": 1.25, "sungai_cu": 1.0,
    "daun_cu": 1.15, "wiryo_jalan": 1.0, "wiryo_kaget": 1.0,
    "sosok_cu": 1.2, "jalan_sepi": 0.95, "angin_malam": 1.45,
    "bambu_botol_cu": 1.2, "beringin_tangisan": 1.5,
    "reveal": 1.1, "orang_orangan": 0.95, "wati_tunjuk": 0.8,
    "sawah_terjaga": 0.9, "panen_bagi": 0.45, "warga_tertawa": 0.45,
    "warga_lewat": 0.9, "bambu_jaga": 0.9, "tangisan_berhenti": 1.35,
    "angin_heran": 1.5, "air_naik_cu": 1.4, "heran_gelap": 1.35,
}
# getar bambu/botol bersiul per jenis (0 = diam, tangisan berhenti)
GETAR_BAMBU = {
    "bambu_botol_cu": 1.0, "bambu_cu": 1.0, "botol_cu": 1.0,
    "angin_malam": 0.9, "beringin_tangisan": 0.8, "reveal": 0.8,
    "sawah_terjaga": 0.55, "bambu_jaga": 0.55, "warga_lewat": 0.5,
    "orang_orangan": 0.6, "wati_tunjuk": 0.6, "sosok_dahan": 0.7,
    "sosok_cu": 0.7, "atas_desa": 0.6, "daun_cu": 0.7,
    "sungai_cu": 0.7, "jalan_sepi": 0.6, "wiryo_jalan": 0.6,
    "wiryo_kaget": 0.6, "burung_hinggap": 0.8, "burung_kabur": 0.9,
    "tangisan_berhenti": 0.0, "angin_heran": 0.0,
    "air_naik_cu": 0.0, "heran_gelap": 0.0,
}
HINGGAP = [(-13.85, 6.85, 1.02), (-14.75, 5.15, 0.95),
           (-14.05, 3.55, 1.08), (-15.35, 7.85, 0.90),
           (-13.35, 2.15, 1.12)]
KABUR_AKHIR = [(-20.5, 11.5, 4.6), (-21.5, 6.5, 5.2),
               (-19.8, 1.0, 4.2), (-22.0, 13.5, 5.6),
               (-18.8, -1.5, 3.9)]

def burung_pos(i, jenis, u, tg):
    """(pos, terlihat, kepak_hz, hadap) burung i pada shot ini."""
    if jenis == "burung_hinggap":
        x, y, z = HINGGAP[i]
        # menoleh kaget ke arah siulan (timur) di akhir shot
        hadap = 55 + 45 * _smoother((u - 0.55) / 0.45) \
            + 7 * math.sin(tg * 3.1 + i * 1.7)
        return ((x, y, z + 0.012 * math.sin(tg * 2.4 + i)), True,
                0.0, hadap)
    if jenis == "burung_kabur":
        awal, akhir = HINGGAP[i], KABUR_AKHIR[i]
        k = _smoother(min(1.0, u * 1.12))
        pos = tuple(awal[j] + (akhir[j] - awal[j]) * k
                    + (0.09 * math.sin(tg * 9 + i * 2.0) if j == 2
                       else 0) for j in range(3))
        dx, dy = akhir[0] - awal[0], akhir[1] - awal[1]
        hadap = math.degrees(math.atan2(dx, -dy))
        return (pos, True, 7.5, hadap)  # paruh ke depan arah kabur
    if jenis == "bambu_jaga" and i < 2:
        ang = tg * 0.55 + i * 2.4
        return ((-17.5 + 1.8 * math.cos(ang), 6.5 + 2.2 * math.sin(ang),
                 4.4 + 0.25 * math.sin(tg * 1.2 + i)), True, 6.5,
                math.degrees(math.atan2(-math.sin(ang), -math.cos(ang))))
    if jenis in ("wati_jalan", "panen_bagi") and i < 2:
        x, y, z = HINGGAP[i + 2]
        return ((x, y, z), True, 0.0, 70 + 8 * math.sin(tg * 2.2 + i))
    return ((0, 0, 5), False, 7.0, -90)

def teras_nyala(jenis, u):
    if jenis == "lampu_cu":
        return _smoother((u - 0.42) / 0.16)
    if jenis in ("wati_dialog", "lampu_jauh", "wati_teras_jauh"):
        return 1.0
    return 0.0

def aset_update(jenis, t, tg, u):
    # bambu+botol: belum terpasang saat Wati membawanya sore (05a/b)
    tampil_root(BAMBU_BOTOL, jenis not in ("wati_jalan",
                                           "wati_bawaan_cu"))
    tampil_root(ORANG_ORANGAN, jenis != "wiryo_dialog")
    tampil_root(LAMPU_TERAS_ROOT, True)
    tampil_root(PANEN, jenis in ("panen_bagi", "warga_tertawa"))
    tampil_root(AIR_NAIK, jenis in ("air_naik_cu", "heran_gelap"))
    # gaun orang-orangan lentur via builder (bawah bergoyang
    # lembut, diam jatuh tidak mekar, outline ikut persis)
    if ORANG_ORANGAN and jenis != "wiryo_dialog":
        A2.goyang_mukena(ORANG_ORANGAN, tg,
                         KEKUATAN_GAUN.get(jenis, 0.7))
    # bambu/botol bergetar bersiul; diam total saat tangisan
    # berhenti mendadak (16a-d) walau daun tetap bergoyang
    if BAMBU_BOTOL:
        g = GETAR_BAMBU.get(jenis, 0.5)
        BAMBU_BOTOL.rotation_euler = (
            0.010 * g * math.sin(tg * 2 * math.pi * 7.3),
            0.008 * g * math.sin(tg * 2 * math.pi * 6.1 + 1.0),
            0.006 * g * math.sin(tg * 2 * math.pi * 5.2))
        BAMBU_BOTOL.location = (-8.8, 4.6,
                                0.10 + 0.006 * g * math.sin(
                                    tg * 2 * math.pi * 8.0))
    # bawaan Wati: di tangan saat jalan sore, di teras kenangan
    if BAWAAN:
        if jenis in ("wati_jalan", "wati_bawaan_cu"):
            tampil_root(BAWAAN, True)
            x, y, hadap, kec, jarak, _m = posisi_aktor(jenis, W, u)
            h = math.radians(hadap)
            bob = 0.03 * abs(math.sin(jarak / 0.55 * math.pi))
            BAWAAN.location = (x + math.sin(h) * 0.40
                               - math.cos(h) * 0.22,
                               y - math.cos(h) * 0.40
                               - math.sin(h) * 0.22, 0.42 + bob)
            BAWAAN.rotation_euler = (math.radians(6), 0,
                                     math.radians(hadap + 18))
        elif jenis in ("kenangan_teras", "bambu_teras_cu"):
            tampil_root(BAWAAN, True)
            BAWAAN.location = (3.90, 7.90, 0.35)
            BAWAAN.rotation_euler = (0, 0, math.radians(-30))
        else:
            tampil_root(BAWAAN, False)
    # burung pemakan padi: hinggap menoleh -> mengepak kabur
    for i, b in enumerate(BURUNG):
        if not b:
            continue
        pos, terlihat, hz, hadap = burung_pos(i, jenis, u, tg)
        tampil_root(b, terlihat)
        if not terlihat:
            continue
        b.location = pos
        b.scale = (1.45, 1.45, 1.45)
        b.rotation_euler = (math.radians(-6 if hz else 0), 0,
                            math.radians(hadap))
        kepak = math.sin(tg * 2 * math.pi * hz + i * 1.9) if hz else 0.0
        for c, rot0, sx in SAYAP[i]:
            if hz:  # mengepak jelas naik-turun
                c.rotation_euler = (
                    rot0[0], rot0[1] + math.radians(-42 * sx) * kepak,
                    rot0[2])
            else:  # sayap terlipat rapat ke badan saat hinggap
                c.rotation_euler = (
                    rot0[0], math.radians(14 * sx), rot0[2])
    # kuntilanak sekilas di dahan latar dialog Wiryo, tidak
    # menutupi wajahnya (geser ke utara-timur, lebih tinggi)
    if KUNTI:
        if jenis == "wiryo_dialog":
            tampil_root(KUNTI, True)
            KUNTI.location = (-5.70, 2.00, 0.95)
            KUNTI.rotation_euler = (0, 0, math.radians(-125))
            G.gerak_kuntilanak(KUNTI, tg)
            KUNTI.location.z = 0.95 + 0.05 * math.sin(tg * 2.1)
        else:
            tampil_root(KUNTI, False)
    tampil_root(POCONG, False)
    # air naik: permukaan meninggi dari bawah air saluran normal
    # (z 0,06) sampai 0,095, tetap di bawah puncak pematang
    # (z 0,10); riak ikut naik, warna menyatu sungai
    if AIR_NAIK and jenis in ("air_naik_cu", "heran_gelap"):
        k = _smoother(u) if jenis == "air_naik_cu" else 1.0
        AIR_NAIK.location = (0, 0, -0.29 + 0.055 * k
                             + 0.004 * math.sin(tg * 5.3))
        for c in AIR_NAIK.children_recursive:
            if c.name.startswith("HE3_riak_naik"):
                c.scale = (0.01, 0.01, 1)
    # elemen hidup: daun beringin, padi, semak bergoyang angin;
    # hanya bangunan diam. Angin menguat shot angin/16b.
    angin = 1.6 if jenis in ("angin_malam", "beringin_tangisan",
                             "angin_heran", "tangisan_berhenti",
                             "air_naik_cu", "heran_gelap") else 1.0
    for o, rot0 in BERINGIN_ROT:
        o.rotation_euler = (
            rot0[0] + 0.0038 * angin * math.sin(tg * 1.25),
            rot0[1] + 0.0030 * angin * math.sin(tg * 1.05 + 1.0),
            rot0[2])
    for i, (o, rot0) in enumerate(PADI):
        g = 0.020 * angin * math.sin(tg * 1.7 + i * 0.91)
        o.rotation_euler = (rot0[0] + g, rot0[1] + g * 0.6, rot0[2])
    for i, (o, rot0) in enumerate(SEMAK):
        g = 0.016 * angin * math.sin(tg * 1.6 + i * 0.83)
        o.rotation_euler = (rot0[0] + g, rot0[1] + g * 0.6, rot0[2])
    # riak sungai tidak beraturan: cincin membesar-memudar fase
    # berbeda; ikan bergerak di bawah permukaan tembus pandang
    for i, (c, loc0, sk0) in enumerate(RIAK_ANAK):
        frac = (tg * (0.16 + 0.05 * (i % 3)) + i * 0.37) % 1.0
        s = 0.55 + 1.15 * frac
        c.scale = (sk0[0] * s, sk0[1] * s, sk0[2])
        c.location = (loc0[0] + 0.05 * math.sin(tg * 0.9 + i * 2.1),
                      loc0[1] + 0.10 * frac, loc0[2])
    if IKAN:
        IKAN.location = (-10.05 + 0.28 * math.sin(tg * 0.55),
                         3.25 + 1.15 * math.sin(tg * 0.34 + 0.8), 0.045)
        IKAN.rotation_euler = (0, 0, math.radians(
            90 + 55 * math.cos(tg * 0.34 + 0.8)))
    # kunang-kunang malam melayang di atas sawah
    malam = jenis not in ("wati_jalan", "wati_bawaan_cu", "wati_pasang",
                          "kenangan_teras", "wati_menangis",
                          "bambu_teras_cu", "panen_bagi",
                          "warga_tertawa")
    for i, (c, loc0) in enumerate(KUNANG_ANAK):
        _sembunyi(c, not malam)
        if malam:
            c.location = (loc0[0] + 0.35 * math.sin(tg * 0.7 + i * 1.93),
                          loc0[1] + 0.35 * math.cos(tg * 0.53 + i * 2.41),
                          loc0[2] + 0.16 * math.sin(tg * 1.1 + i))
    for o in GIGI_BLUSH:  # TANPA GIGI, TANPA BLUSH selalu
        _sembunyi(o, True)

# ---------- kamera: gerak terbatas lalu berhenti, hard cut ----------
def kamera_anim(gc, u, loc, target, lens, jenis, tg, dur):
    loc, target = Vector(loc), Vector(target)
    e = _ss(u / 0.75)  # berhenti di 25% terakhir shot
    pos, tgt, ln = loc.copy(), target.copy(), lens
    if gc == "turun":  # atas desa jam dua turun ke beringin
        pos = Vector((-19.0, 16.0, 11.0)).lerp(loc, e)
        tgt = Vector((-7.5, 4.5, 0.6)).lerp(target, e)
        ln = 32 + 4 * e
    elif gc == "reveal":  # sosok dahan -> turun ke bambu tepi sungai
        pos = loc.lerp(Vector((-9.2, 0.1, 2.6)), e)
        tgt = target.lerp(Vector((-8.4, 3.6, 1.40)), e)
    elif gc == "mundur":  # mundur pelan, layar gelap bertahap
        pos = loc.lerp(Vector((-14.4, 0.0, 2.8)), _ss(u))
    elif gc == "orbit":
        ang = (e - 0.5) * math.radians(15)
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca,
                               rel.z + 0.08 * e))
    elif gc == "pan":
        pos = loc + Vector((0.55 * e, -0.35 * e, 0.07 * e))
        tgt = target + Vector((0.30 * e, -0.22 * e, 0))
    else:  # dolly: objek disebut langsung CU, dorong pelan lalu stop
        arah = target - loc; arah.normalize()
        sisi = Vector((-arah.y, arah.x, 0))
        pos = (loc - arah * (0.55 * (1 - e)) + sisi * (0.22 * (1 - e))
               + Vector((0, 0, 0.10 * (1 - e))))
    # getar kaget singkat saja (Wiryo berhenti / dialog)
    getar = 0.0
    if jenis == "wiryo_kaget" and u * dur < 0.30:
        getar = 1 - (u * dur) / 0.30
    elif jenis == "wiryo_dialog" and u * dur < 0.25:
        getar = 1 - (u * dur) / 0.25
    if getar > 0:
        pos = pos + Vector((math.sin(tg * 95) * 0.018 * getar, 0,
                            math.cos(tg * 83) * 0.011 * getar))
    cam.location = pos; cam.data.lens = ln
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    LAMPU_ADEGAN.location = (pos.x * 0.55 + tgt.x * 0.45,
                             pos.y * 0.55 + tgt.y * 0.45,
                             max(pos.z, tgt.z) + 1.7)
    return pos

_KHUSUS = ("AM_", "HE3_", "HE_", "HE2_", "HANTU_", "bebek_",
           "beringin", "Kamera", "DS_", "WL_", "PJ_", "pj_",
           "RM_", "SL_", "rumah_04", "tanah", "jalan", "aspal",
           "air_saluran", "dasar_saluran", "pematang")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    if _khusus:
        if _o.name.startswith(("DS_", "WL_", "PJ_", "pj_", "RM_",
                               "SL_", "bebek_")) \
                or (_o.name.startswith(("HE_", "HE2_"))
                    and not _o.name.startswith("HE3_")) \
                or _o.name.split('.')[0] == "gigi" \
                or "blush" in _o.name.lower() \
                or _o.name == "meter_listrik_rumah_04":
            _CULL.append((_o, None, True, True))
    elif _o.type == 'MESH':
        _tetap = ('gunung' in _o.name.lower()
                  or 'tanah' in _o.name.lower()
                  or 'sawah' in _o.name.lower())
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
    gelap = _ss((u - 0.45) / 0.55) if jenis == "heran_gelap" else 0.0
    set_cahaya(cah, gelap, teras_nyala(jenis, u))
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
        dbambu = min([(Vector(t[1]) - Vector(BAMBU[:2])).length
                      for t in titik], default=99.0)
        dberingin = min([(Vector(t[1]) - Vector((-4.0, -2.0))).length
                         for t in titik], default=99.0)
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
            for i, b in enumerate(BURUNG):
                if b and not b.hide_render:
                    vals.append(round(b.location.x, 3))
                    vals.append(round(b.location.z, 3))
                    if SAYAP[i]:
                        vals.append(round(math.degrees(
                            SAYAP[i][0][0].rotation_euler.y), 1))
            if ORANG_ORANGAN and not ORANG_ORANGAN.hide_render:
                sk = None
                for c in ORANG_ORANGAN.children_recursive:
                    if c.type == 'MESH' and c.data.shape_keys and \
                            "angin_x_a" in c.data.shape_keys.key_blocks:
                        sk = c.data.shape_keys.key_blocks["angin_x_a"].value
                        break
                vals.append(round(sk or 0, 3))
            if BAMBU_BOTOL and not BAMBU_BOTOL.hide_render:
                vals.append(round(math.degrees(
                    BAMBU_BOTOL.rotation_euler.x), 3))
            return vals
        s1v = sidik()
        siapkan(min(fmid + 13, x[9]), tl, aktif)
        s2v = sidik()
        siapkan(fmid, tl, aktif)
        berubah = sum(1 for a, b in zip(s1v, s2v) if abs(a - b) > 0.02)
        print(f"AUDIT {nama} jarak_min={dmin:.2f} {pasangan} "
              f"jarak_bambu={dbambu:.2f} jarak_beringin={dberingin:.2f} "
              f"cam_gerak={(pos2 - pos).length:.3f} gigi_blush={gigi} "
              f"pose_berubah={berubah}/{len(s1v)}", flush=True)
    # gate jalan melangkah nyata: cadence/stride/kecepatan terukur
    for nama, aktor in (("02a_wiryo_pulang_ronda_jalan", WI),
                        ("05a_wati_santai_sore_sawah", W),
                        ("05b_wati_bawa_bambu_botol_cu", W),
                        ("15a_warga_lewat_sungai_jam_dua", S),
                        ("15a_warga_lewat_sungai_jam_dua", D)):
        x = next(s for s in tl if s[0] == nama)
        dur = (x[9] - x[8] + 1) / FPS
        p0 = posisi_aktor(x[1], aktor, 0.0)
        p1 = posisi_aktor(x[1], aktor, 1.0)
        jarak = math.dist(p0[:2], p1[:2])
        kec = jarak / dur
        print(f"JALAN {nama} {aktor} jarak={jarak:.2f}m dur={dur:.2f}dtk "
              f"kecepatan={kec:.3f}m/dtk stride=0.55m "
              f"cadence={kec / 0.55:.3f}langkah/dtk "
              f"pos_awal=({p0[0]:.2f},{p0[1]:.2f}) "
              f"pos_akhir=({p1[0]:.2f},{p1[1]:.2f})", flush=True)
        # bukti kaki bergantian: rotasi kaki/lutut 4 fase berurutan
        for frac in (0.30, 0.42, 0.55, 0.67):
            f = int(x[8] + frac * (x[9] - x[8]))
            siapkan(f, tl, aktif)
            d = G._parts(AM[aktor])
            print(f"LANGKAH {nama} {aktor} f{f} "
                  f"kaki_kiri={math.degrees(d['kaki_kiri'].rotation_euler.x):.0f} "
                  f"kaki_kanan={math.degrees(d['kaki_kanan'].rotation_euler.x):.0f} "
                  f"lutut_kiri={math.degrees(d['lutut_kiri'].rotation_euler.x):.0f} "
                  f"lutut_kanan={math.degrees(d['lutut_kanan'].rotation_euler.x):.0f} "
                  f"y={AM[aktor].location.y:.2f}", flush=True)
    for aktor, daftar in LIPSYNC.items():
        for mulai, digit in daftar:
            aktif_n = sum(1 for c in digit if int(c) / 9.0 > 0.07)
            transisi = sum(1 for a, b in zip(digit, digit[1:])
                           if (int(a) > 0) != (int(b) > 0))
            print(f"LIPSYNC {aktor} mulai={mulai} frame={len(digit)} "
                  f"aktif={aktif_n} transisi={transisi}", flush=True)
    for shot_nama, t_off in (("03a_wiryo_dialog_kuntilanak_cu", 0.55),
                             ("12a_wati_dialog_sawahnya_dijaga_cu", 0.35),
                             ("01b_sosok_putih_dahan_tangisan", 0.5),
                             ("14b_warga_tertawa_tepi_sawah", 0.5),
                             ("10b_wati_menangis_teringat_suami_cu", 0.5)):
        f = int(T(shot_nama, 0) * FPS + t_off * FPS)
        nama_f, jenis_f, cast_f, _ = siapkan(f, tl, aktif)
        for n in ("wiryo", "wati"):
            if n not in AM:
                continue
            mulut = [c for c in AM[n].children_recursive
                     if c.name.split('.')[0] == "mulut_lipsync"]
            m = mulut[0] if mulut else None
            print(f"LIPSYNC_FRAME f{f} {nama_f} {n} cast={n in cast_f} "
                  f"amp={amp_lipsync(n, f / FPS):.2f} "
                  f"mulut_tampil={bool(m) and not m.hide_render} "
                  f"skala_z={m.scale.z:.3f}" if m else
                  f"LIPSYNC_FRAME f{f} {nama_f} {n} mulut_tidak_ada",
                  flush=True)
    # air naik vs puncak pematang (anti-tembus, air pengecualian)
    siapkan(tl[-2][9], tl, aktif)
    print(f"AIR_NAIK z_root={AIR_NAIK.location.z:.3f} "
          f"permukaan={0.33 + AIR_NAIK.location.z:.3f} "
          f"puncak_pematang=0.10 air_normal=0.06", flush=True)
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
