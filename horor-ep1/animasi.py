#!/usr/bin/env python3
"""Episode 1 Misteri Jam 12 Desa Sei Rotan:
'Kenapa Kentongan Pos Ronda Bunyi Sendiri Jam 12 Malam?'

39 shot persis timeline.json Bagian A, 113,25 dtk / 2718 frame @24fps
(bobot per shot mudah disesuaikan; timeline.json Bagian A menimpa
bobot bila nama shot cocok >= separuh). Framing patokan Bebek +
rqLAvldtd6A: vertikal 9:16, tubuh UTUH tidak terpotong, wajah
terbaca shot medium, kamera kata pemicu (kentongan/papan/tali/
karung/jejak disebut = close-up cepat, prop kecil orbit pelan,
lanskap dari atas turun ke tokoh, musang/bebek diikuti close-up,
malam langsung malam), kamera dolly/pan/orbit lambat terbatas
lalu BERHENTI (gerak selesai di 75% shot), hard cut 2,8-3,4 dtk.
Shot pembuka memberi ruang aman teks 'EPISODE 1' 0-3 dtk di
sepertiga atas (teks dari captions Bagian A, bukan render ini).
Pose-to-pose TEGAS: pose kunci tahan 0,4-1,0 dtk lalu pindah
jelas (transisi 0,12 dtk), ekspresi swap 1 frame, TANPA sway/
drift sinus lambat, tidak slow/kaku/diam/joget terus. Jalan
~1 langkah/dtk maju sebanding, kaki melangkah nyata, posisi
kontinu antar-shot. TANPA GIGI sama sekali: tertawa mulut
terbuka + lidah merah muda + blush saja; lip-sync dialog via
set_lipsync tanpa gigi, tidak menimpa tertawa/menangis; narasi
biasa mulut tertutup. Malam horor tapi aset/karakter jelas.
Mode:
  blender -b <blend> --python animasi.py -- render S E OUT [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUT SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu ~/workspace/desa-tetap.
Aset HE_* harus sudah ada di blend (slim dari dunia tergabung);
bila belum, builder aset_episode1.py dicoba dari folder induk.
"""
import json, math, os, sys
import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.expanduser("~/workspace/desa-tetap"))
sys.path.insert(0, os.path.dirname(BASE))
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

if not bpy.data.objects.get("HE_musang"):
    import aset_episode1
    aset_episode1.build()

# ---------- malam horor tapi terbaca (lebih terang dari still) ----
w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear()
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
_bg.inputs[0].default_value = (0.020, 0.045, 0.125, 1)
_bg.inputs[1].default_value = 1.35
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
        o.data.energy = 1.05; o.data.color = (0.55, 0.68, 1.0)
        o.data.angle = math.radians(4)
        o.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized(
            ).to_track_quat("-Z", "Y").to_euler()
    if o.name.startswith(("DS_", "WL_", "PJ_", "pj_")) \
            or o.name.split('.')[0] == "gigi":
        o.hide_render = True

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
cahaya("HE_cahaya_kandang", (4.2, -20.0, 2.6), 55)
cahaya("HE_cahaya_beringin", (0.4, -9.0, 2.8), 45)
cahaya("HE_cahaya_warung", (3.4, -9.5, 2.6), 45)
cahaya("HE_cahaya_kentongan", (-2.3, -14.9, 2.3), 80)
cahaya("HE_cahaya_pos", (-4.6, -19.5, 2.6), 40)
LAMPU_ADEGAN = cahaya("HE_lampu_adegan", (0, -21, 3.2), 35)

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 300

def _fase(nama):
    return (sum(ord(c) * (i + 3) for i, c in enumerate(nama)) % 97) / 97.0
def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------- aktor + cache rig (pola Joyo) ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
AM_BASE = {n: (tuple(o.location), tuple(o.rotation_euler))
           for n, o in AM.items()}
PARTS = {n: {c.name.split('.')[0]: c for c in o.children_recursive}
         for n, o in AM.items()}
WAJAH, ANAK_AM = {}, {}
for _n, _o in AM.items():
    ANAK_AM[_n] = [_o] + list(_o.children_recursive)
    WAJAH[_n] = {}
    for _c in _o.children_recursive:
        if _c.name.startswith("wajah_"):
            WAJAH[_n][_c.name.split('.')[0][6:]] = \
                [_c] + list(_c.children_recursive)
GIGI = [o for o in bpy.data.objects if o.name.split('.')[0] == "gigi"]

def _sembunyi(o, val):
    if o.hide_render != val:
        o.hide_render = val
    if o.hide_viewport != val:
        o.hide_viewport = val
def _parts(r):
    return PARTS[r.name[3:]]
def _set_expr(r, expr):
    for nama_expr, grup in WAJAH[r.name[3:]].items():
        on = nama_expr == expr
        for o in grup:
            _sembunyi(o, not on)
def _pose_berdiri(r):
    d = _parts(r)
    for k in ("lengan_kiri", "lengan_kanan", "kaki_kiri", "kaki_kanan",
              "kepala", "badan"):
        d[k].rotation_euler = (0, 0, 0)
    d["badan"].location = (0, 0, 0.55); d["badan"].scale = (1, 1, 1)
    for grup in ("sarung_grup", "rok_grup", "celana_grup"):
        if grup in d:
            d[grup].location = (0, 0, 0)
            d[grup].rotation_euler = (0, 0, 0)
            d[grup].scale = (1, 1, 1)
    d["lengan_kiri"].rotation_euler = (0, math.radians(13), 0)
    d["lengan_kanan"].rotation_euler = (0, math.radians(-13), 0)
    d["lengan_kiri"].location = (-0.20, 0, 0.36)
    d["lengan_kanan"].location = (0.20, 0, 0.36)
    d["kaki_kiri"].location = (-0.10, 0, 0.55)
    d["kaki_kanan"].location = (0.10, 0, 0.55)
    _set_expr(r, "senyum")
def _pose_duduk(r, tinggi=0.45):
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
def hanya(cast):
    for n, r in AM.items():
        tampil(r, n in cast)

def tampil_root(root, on):
    if not root:
        return
    for x in [root] + list(root.children_recursive):
        if x.name.startswith("wajah_"):
            continue
        _sembunyi(x, not on)

# ---------- interpolasi + jalur (pola Joyo) ----------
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

# ---------- 32 shot (nama, jenis, cast, cam, target, lens, gerak, bobot)
SHOTS = []
def shot(nama, jenis, cast, loc, target, lens, gerak_cam, bobot):
    SHOTS.append((nama, jenis, set(cast), loc, target, lens,
                  gerak_cam, bobot))
WIRYO, LASTRI = "wiryo", "lastri"
# Nama+bobot persis timeline.json Bagian A (39 shot, 2718 frame,
# 113,25 dtk); bobot di sini cadangan sama persis bobot_detik.
shot("01a_atas_desa_malam_zoom_pos_ronda", "atas_desa", set(),
     (0.5, -23.5, 4.2), (-3.6, -16.3, 0.45), 38, "turun", 2.458333)
shot("01b_kentongan_berayun_sendiri_cu", "kentongan_cu", set(),
     (-2.0, -16.2, 1.72), (-3.9, -15.65, 1.45), 48, "dolly", 2.458333)
shot("01c_pos_ronda_kosong_lebar", "pos_kosong", set(),
     (0.6, -22.6, 2.8), (-4.2, -16.4, 0.8), 40, "pan", 2.416667)
shot("02a_pocong_melompat_beringin", "pocong", {"darto", "sari"},
     (3.4, -15.8, 2.4), (-2.2, -7.0, 0.9), 38, "pan", 3.375)
shot("02b_warga_mengunci_pintu", "warga_mundur",
     {"darto", "sari", "wati"},
     (3.6, -16.2, 2.3), (-1.4, -9.2, 0.9), 40, "pan", 3.375)
shot("03a_darto_takut_bicara_kunci_pintu", "darto_dialog",
     {"darto", "sari"},
     (2.6, -15.6, 1.9), (-0.6, -10.4, 0.95), 44, "dolly", 3.375)
shot("04a_lastri_penasaran_teras", "warung_takut", {LASTRI, "yati"},
     (0.2, -13.6, 1.9), (4.8, -7.8, 1.0), 44, "dolly", 2.958333)
shot("04b_kentongan_jam_dua_belas_cu", "kentongan_cu", set(),
     (-2.0, -16.2, 1.72), (-3.9, -15.65, 1.45), 48, "orbit", 2.916667)
shot("04c_lastri_menatap_pos_ronda", "lastri_menatap", {LASTRI},
     (1.2, -12.2, 1.8), (4.4, -8.4, 1.0), 48, "dolly", 2.916667)
shot("05a_lastri_bicara_penasaran_cu", "lastri_dialog", {LASTRI, "yati"},
     (1.4, -12.0, 1.8), (4.6, -8.2, 1.0), 48, "dolly", 3.208333)
shot("05b_bebek_ribut_kandang_cu", "bebek_ribut", set(),
     (3.0, -21.8, 2.0), (7.2, -17.6, 0.5), 46, "dolly", 3.208333)
shot("06a_lastri_mengintai_warung", "lastri_intai_warung",
     {LASTRI, "yati"},
     (0.8, -13.2, 1.9), (4.6, -8.2, 1.0), 46, "orbit", 2.458333)
shot("06b_kandang_bebek_wiryo_pov", "bebek_tenang", set(),
     (3.2, -21.6, 2.1), (7.0, -17.5, 0.55), 44, "dolly", 2.458333)
shot("06c_mata_lastri_kandang_cu", "lastri_intai_kandang", {LASTRI},
     (0.6, -23.6, 2.1), (4.8, -18.7, 0.85), 44, "dolly", 2.416667)
shot("07a_musang_menyelinap_kandang", "musang_selinap", {LASTRI},
     (0.2, -24.0, 2.5), (5.4, -18.2, 0.55), 38, "ikuti_musang", 2.541667)
shot("07b_kaki_musang_injak_papan_cu", "injak_papan", set(),
     (3.8, -20.8, 1.35), (5.55, -17.5, 0.35), 52, "dolly", 2.5)
shot("07c_kentongan_berbunyi_cu", "kentongan_cu", set(),
     (-2.0, -16.2, 1.72), (-3.9, -15.65, 1.45), 48, "dolly", 2.5)
shot("08a_lastri_kaget_bicara_cu", "lastri_kaget_dialog", {LASTRI},
     (1.4, -23.0, 1.9), (4.6, -19.6, 0.95), 46, "dolly", 2.5)
shot("08b_papan_tali_tertarik_cu", "tali_cu", set(),
     (2.6, -20.6, 1.5), (5.2, -17.5, 0.4), 50, "orbit", 2.458333)
shot("09a_musang_kabur", "musang_kabur", {LASTRI},
     (-1.8, -24.4, 3.4), (2.6, -19.0, 0.5), 42, "pan", 3.25)
shot("09b_bebek_ribut_lalu_tenang", "bebek_ribut_tenang", set(),
     (4.4, -21.0, 1.6), (7.3, -17.7, 0.5), 50, "orbit", 3.208333)
shot("10a_wiryo_bicara_tunjuk_papan_cu", "wiryo_dialog",
     {WIRYO, LASTRI},
     (1.0, -22.6, 2.0), (5.0, -18.4, 0.9), 44, "dolly", 2.75)
shot("10b_tali_ke_pemukul_kentongan_orbit", "tali_orbit", {WIRYO},
     (2.2, -21.2, 1.7), (4.4, -17.9, 0.5), 48, "orbit", 2.708333)
shot("11a_papan_diinjak_tali_tertarik_cu", "injak_papan", set(),
     (3.8, -20.8, 1.35), (5.55, -17.5, 0.35), 52, "orbit", 2.458333)
shot("11b_kentongan_bunyi_musang_lari", "musang_kabur", {WIRYO},
     (-1.8, -24.4, 3.4), (2.6, -19.0, 0.5), 42, "pan", 2.458333)
shot("11c_bebek_selamat_kandang_cu", "bebek_tenang", set(),
     (4.6, -20.6, 1.5), (7.3, -17.7, 0.45), 52, "orbit", 2.416667)
shot("12a_lastri_bicara_tunjuk_bayangan_cu", "lastri_tanya_karung",
     {LASTRI, WIRYO},
     (2.2, -22.4, 1.9), (5.4, -18.8, 0.95), 46, "dolly", 3.625)
shot("13a_karung_pakan_bergoyang_cu", "karung_cu", {WIRYO, LASTRI},
     (3.0, -20.6, 1.8), (5.57, -15.9, 1.05), 46, "dolly", 2.958333)
shot("13b_wiryo_tertawa_tanpa_gigi", "wiryo_tertawa", {WIRYO, LASTRI},
     (1.6, -22.8, 1.9), (5.4, -19.0, 0.95), 46, "dolly", 2.958333)
shot("14a_wiryo_memberi_pakan_bebek", "wiryo_bebek_dialog", {WIRYO},
     (2.8, -21.8, 1.8), (6.0, -18.2, 0.8), 46, "dolly", 3.291667)
shot("14b_bebek_tenang_wiryo_tersenyum_cu", "bebek_tenang_wiryo",
     {WIRYO},
     (3.2, -22.0, 1.8), (6.4, -18.0, 0.7), 44, "orbit", 3.291667)
shot("15a_warga_keluar_bawa_kopi", "warga_kopi_datang",
     {LASTRI, "darto", "sari", WIRYO},
     (-0.4, -24.0, 2.6), (-2.2, -17.8, 0.85), 40, "pan", 3.375)
shot("15b_ronda_bergantian_pos_hangat", "ronda_kopi",
     {WIRYO, LASTRI, "mbah_karto", "darto"},
     (1.0, -23.8, 2.4), (-3.6, -17.4, 0.85), 42, "dolly", 3.375)
shot("15c_kentongan_warga_bersama_cu", "kentongan_jaga",
     {"mbah_karto", WIRYO, LASTRI},
     (-0.6, -20.6, 2.3), (-3.8, -16.4, 1.15), 44, "dolly", 3.375)
shot("16a_malam_berikutnya_pos_kosong", "pos_kosong", set(),
     (0.6, -22.6, 2.8), (-4.2, -16.4, 0.8), 40, "pan", 3.083333)
shot("16b_kentongan_tujuh_kali_cu", "kentongan_tujuh", set(),
     (-2.0, -16.2, 1.72), (-3.9, -15.65, 1.45), 48, "dolly", 3.041667)
shot("16c_bebek_tidur_papan_diam_cu", "bebek_tidur", set(),
     (4.6, -20.6, 1.5), (7.3, -17.7, 0.45), 52, "orbit", 3.041667)
shot("16d_tali_putus_tanah_cu", "tali_putus", set(),
     (-0.8, -19.8, 1.4), (-2.2, -16.7, 0.3), 50, "orbit", 3.041667)
shot("16e_jejak_kaki_basah_sungai_gelap", "jejak_gelap", set(),
     (-0.7, -20.4, 2.1), (-2.7, -17.0, 0.2), 46, "dolly", 3.041667)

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
    for nama, jenis, cast, loc, target, lens, gc, b in SHOTS:
        n = max(24, int(round(bobot.get(nama, b) * FPS)))
        hasil.append((nama, jenis, cast, loc, target, lens, gc,
                      f, f + n - 1))
        f += n
    return hasil
TL = {x[0]: (x[7], x[8]) for x in timeline()}
TOTAL_FRAME = timeline()[-1][8]
TOTAL_DETIK = TOTAL_FRAME / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# Lip-sync dialog ASLI envelope VO Bagian A (qa/envelope_ep1.py,
# replika gaya_asalmula.envelope_dari_wav; chunk VO tidak ikut ke
# repo publik). Darto chunk03, Lastri 05/08/12, Wiryo 10/13;
# mulai = mulai_beat timeline.json. Narasi Bodi amp=0 mulut
# tertutup; tertawa tanpa gigi tidak ditimpa set_lipsync.
LIPSYNC = {
    "darto": [
        # chunk03 aktif=65/74 transisi=5
        (14.069, "54444444443443564446433445566554556545542000002443464100034554655568877420"),
    ],
    "lastri": [
        # chunk05 aktif=92/146 transisi=9
        (26.266, "13674200000000000000000136799999877776677567665542222100000000001368998876553114555665566422112221100000000000000013443233212343222322111000000000"),
        # chunk08 aktif=87/111 transisi=8
        (47.543, "334200133320012333334456774200000026852268765556677752000000000000013565664234422577677676412456665677655689853"),
        # chunk12 aktif=62/80 transisi=6
        (71.743, "00025887788975100013677777433333667788677632233441000001242123667566556763000000"),
    ],
    "wiryo": [
        # chunk10 aktif=108/123 transisi=3
        (58.965, "114676567855553233344445312344335432364545324565677546785212566420000000000003797756566554434455522224366523677555665442000"),
        # chunk13 aktif=99/134 transisi=14
        (75.391, "01355312554578653577410244332246567863135887532100000003677898744454344543455432100000025775454444433223553024420000000001110011000000"),
    ],
}
def amp_lipsync(nama, tg):
    for mulai, digit in LIPSYNC.get(nama, ()):
        i = int((tg - mulai) * FPS)
        if 0 <= i < len(digit):
            return int(digit[i]) / 9.0
    return 0.0

# ---------- perjalanan kontinu antar-shot ----------
JALUR_LASTRI = Jalur([(4.3, -8.6, 0.02), (3.4, -12.5, 0.02),
                      (2.9, -16.6, 0.02), (4.2, -20.3, 0.02),
                      (5.9, -19.9, 0.02), (6.2, -19.6, 0.02),
                      (0.5, -18.6, 0.02), (-2.1, -17.5, 0.02),
                      (-1.5, -17.9, 0.02)])
_c = JALUR_LASTRI.cum
_s_lastri = pchip([
    (T("01a_atas_desa_malam_zoom_pos_ronda"), 0.0),
    (T("06a_lastri_mengintai_warung", 1), 0.0),
    (T("06c_mata_lastri_kandang_cu", 0.55), _c[3]),
    (T("09a_musang_kabur", 1), _c[3]),
    (T("10a_wiryo_bicara_tunjuk_papan_cu", 0.6), _c[5]),
    (T("14b_bebek_tenang_wiryo_tersenyum_cu", 1), _c[5]),
    (T("15a_warga_keluar_bawa_kopi", 0.8), _c[7]),
    (T("15c_kentongan_warga_bersama_cu", 1), _c[7]),
    (T("16e_jejak_kaki_basah_sungai_gelap", 1), _c[7]),
])
JALUR_WIRYO = Jalur([(6.2, -13.0, 0.02), (5.2, -16.2, 0.02),
                     (4.1, -19.3, 0.02), (5.0, -18.8, 0.02),
                     (5.9, -18.9, 0.02), (0.5, -19.2, 0.02),
                     (-3.0, -18.3, 0.02), (-2.5, -18.4, 0.02)])
_cw = JALUR_WIRYO.cum
_s_wiryo = pchip([
    (T("01a_atas_desa_malam_zoom_pos_ronda"), 0.0),
    (T("09b_bebek_ribut_lalu_tenang", 0.2), 0.0),
    (T("10a_wiryo_bicara_tunjuk_papan_cu", 0.1), _cw[2]),
    (T("10b_tali_ke_pemukul_kentongan_orbit", 1), _cw[2]),
    (T("13a_karung_pakan_bergoyang_cu", 0.6), _cw[3]),
    (T("14a_wiryo_memberi_pakan_bebek", 0.15), _cw[4]),
    (T("14b_bebek_tenang_wiryo_tersenyum_cu", 1), _cw[4]),
    (T("15a_warga_keluar_bawa_kopi", 0.1), _cw[4]),
    (T("15b_ronda_bergantian_pos_hangat", 0.4), _cw[6]),
    (T("16e_jejak_kaki_basah_sungai_gelap", 1), _cw[6]),
])
JALUR_DARTO = Jalur([(-0.2, -9.2, 0.02), (-0.4, -10.8, 0.02),
                     (0.8, -15.5, 0.02), (-1.8, -19.4, 0.02),
                     (-5.2, -18.6, 0.02)])
_cd = JALUR_DARTO.cum
_s_darto = pchip([
    (T("01a_atas_desa_malam_zoom_pos_ronda"), 0.0),
    (T("03a_darto_takut_bicara_kunci_pintu", 0.8), _cd[1]),
    (T("14b_bebek_tenang_wiryo_tersenyum_cu", 1), _cd[1]),
    (T("15b_ronda_bergantian_pos_hangat", 0.5), _cd[4]),
    (T("16e_jejak_kaki_basah_sungai_gelap", 1), _cd[4]),
])
JALUR_SARI = Jalur([(-1.5, -10.0, 0.02), (-1.9, -11.4, 0.02),
                    (-0.6, -16.0, 0.02), (-0.6, -19.6, 0.02)])
_cs = JALUR_SARI.cum
_s_sari = pchip([
    (T("01a_atas_desa_malam_zoom_pos_ronda"), 0.0),
    (T("02b_warga_mengunci_pintu", 0.8), _cs[1]),
    (T("14b_bebek_tenang_wiryo_tersenyum_cu", 1), _cs[1]),
    (T("15a_warga_keluar_bawa_kopi", 0.8), _cs[3]),
    (T("16e_jejak_kaki_basah_sungai_gelap", 1), _cs[3]),
])
PERJALANAN = {LASTRI: (JALUR_LASTRI, _s_lastri),
              WIRYO: (JALUR_WIRYO, _s_wiryo),
              "darto": (JALUR_DARTO, _s_darto),
              "sari": (JALUR_SARI, _s_sari)}
POST = {
    "yati": (5.8, -6.4, 0.02, -55, None),
    "mbah_karto": (-4.35, -17.55, 0.52, 70, 0.72),
}
# hadap diam per jenis (0=selatan ke kamera, 90=timur, -90=barat)
HADAP = {
    "warung_takut": {LASTRI: -35, "yati": -55},
    "lastri_dialog": {LASTRI: -30, "yati": -55},
    "lastri_intai_warung": {LASTRI: 35, "yati": -55},
    "lastri_intai_kandang": {LASTRI: 20},
    "musang_selinap": {LASTRI: 35},
    "musang_kabur": {LASTRI: -45},
    "wiryo_tunjuk_papan": {WIRYO: 65, LASTRI: -35},
    "tali_cu": {WIRYO: -60},
    "karung_cu": {WIRYO: 45, LASTRI: -30},
    "wiryo_dialog": {WIRYO: -25, LASTRI: -40},
    "lastri_tertawa": {LASTRI: -35, WIRYO: 20},
    "wiryo_bebek_dialog": {WIRYO: -15},
    "wiryo_senyum": {WIRYO: -30, LASTRI: -40},
    "warga_kopi_datang": {LASTRI: -70, "darto": -60, "sari": -50,
                          WIRYO: -60},
    "ronda_kopi": {WIRYO: -35, LASTRI: -55, "mbah_karto": 70,
                   "darto": 45},
    "wiryo_tunjuk_kandang": {WIRYO: 70, LASTRI: 40},
    "kentongan_jaga": {"mbah_karto": 70, WIRYO: -45, LASTRI: -55},
    "kentongan_tujuh": {WIRYO: -55, LASTRI: -65},
    "tali_putus": {LASTRI: -60},
    "jejak_pan": {WIRYO: 35, LASTRI: 45},
    "kaget_jejak": {WIRYO: 30, LASTRI: 40},
    "pocong": {"darto": -25, "sari": -35},
    "pocong_cu": {"darto": -30},
    "warga_mundur": {"darto": -20, "sari": -30, "yati": -55},
    "lastri_jalan_pos": {LASTRI: -70},
    "tali_pan": {LASTRI: -65},
    "darto_dialog": {"darto": -25, "sari": -35},
    "lastri_menatap": {LASTRI: -65},
    "lastri_kaget_dialog": {LASTRI: -20},
    "tali_orbit": {WIRYO: -60},
    "lastri_tanya_karung": {LASTRI: 15, WIRYO: -20},
    "wiryo_tertawa": {WIRYO: -30, LASTRI: -40},
    "bebek_tenang_wiryo": {WIRYO: -15},
}

def _turunan(f, tg):
    return (f(tg + 0.05) - f(tg - 0.05)) / 0.1

def manusia_pose(r, s, v, tg):
    """Jalan ~1 langkah/dtk (stride 0,34 m fase dari jarak) atau
    diam TEGAS pose-to-pose: napas hanya perpindahan pose kecil
    terkuantisasi, bukan sway sinus lambat."""
    _pose_berdiri(r); d = _parts(r)
    amp = min(1.0, abs(v) / 0.34)
    if amp > 0.03:
        ph = math.pi * s / 0.34
        fase, kos = math.sin(ph), math.cos(ph)
        d["kaki_kiri"].rotation_euler = (math.radians(32 * fase * amp), 0, 0)
        d["kaki_kanan"].rotation_euler = (math.radians(-32 * fase * amp), 0, 0)
        d["lengan_kiri"].rotation_euler = (math.radians(-28 * fase * amp),
                                           math.radians(11), 0)
        d["lengan_kanan"].rotation_euler = (math.radians(28 * fase * amp),
                                            math.radians(-11), 0)
        d["badan"].location = (0, 0, 0.55 + (0.030 * abs(kos) - 0.010) * amp)
        d["badan"].rotation_euler = (math.radians(6 * amp), 0,
                                     math.radians(3.5 * fase * amp))
        d["kepala"].rotation_euler = (
            math.radians(-3 * amp + 3 * math.sin(ph - 0.7) * amp), 0,
            math.radians(-4.5 * fase * amp))
    return amp

def manusia_update(tg, jenis):
    for n, r in AM.items():
        if n in PERJALANAN:
            jalur, fs = PERJALANAN[n]
            s, v = fs(tg), _turunan(fs, tg)
            (x, y, z), heading = jalur.pos(s)
            r.location = (x, y, z)
            manusia_pose(r, s, v, tg)
            if v > 0.05:
                r.rotation_euler = (0, 0, math.radians(heading))
            elif v < -0.05:
                r.rotation_euler = (0, 0, math.radians(heading + 180))
            else:
                r.rotation_euler = (0, 0, math.radians(
                    HADAP.get(jenis, {}).get(n, -30)))
        elif n in POST:
            x, y, z, hadap, duduk = POST[n]
            r.location = (x, y, z)
            r.rotation_euler = (0, 0, math.radians(hadap))
            manusia_pose(r, 0.0, 0.0, tg)
            if duduk:
                _pose_duduk(r, duduk)
        else:
            r.location, r.rotation_euler = AM_BASE[n]
            manusia_pose(r, 0.0, 0.0, tg)

# ---------- pose-to-pose tegas ----------
TRANSISI = 0.12
def _pose_at(seq, t):
    total = sum(p[0] for p in seq) + TRANSISI * len(seq)
    tt = t % total
    for i, (tahan, params) in enumerate(seq):
        if tt < tahan:
            return params, params, 0.0
        tt -= tahan
        if tt < TRANSISI:
            return params, seq[(i + 1) % len(seq)][1], _ss(tt / TRANSISI)
        tt -= TRANSISI
    return seq[0][1], seq[0][1], 0.0
def _pose_scalar(seq, t):
    a, b, k = _pose_at([(h, (v,)) for h, v in seq], t)
    return a[0] + (b[0] - a[0]) * k

def terapkan_pose(r, seq, t, tg, bob=0.0):
    a, b, k = _pose_at(seq, t)
    _set_expr(r, b[0] if k >= 0.5 else a[0])   # swap 1 frame
    d = _parts(r)
    for sisi, idx in (("lengan_kiri", 1), ("lengan_kanan", 2)):
        x = a[idx][0] + (b[idx][0] - a[idx][0]) * k
        y = a[idx][1] + (b[idx][1] - a[idx][1]) * k
        d[sisi].rotation_euler = (math.radians(x), math.radians(y), 0)
    tunduk = a[3][0] + (b[3][0] - a[3][0]) * k
    miring = a[3][1] + (b[3][1] - a[3][1]) * k
    d["kepala"].rotation_euler = (math.radians(tunduk), 0,
                                  math.radians(miring))
    d["badan"].rotation_euler.x = math.radians(
        a[4] + (b[4] - a[4]) * k)
    if bob:   # tertawa tanpa gigi: perut goyang pose tegas
        g = _pose_scalar([(0.22, 1.0), (0.22, -1.0)], tg)
        d["badan"].scale = (1 + 0.045 * bob + 0.025 * g * bob,
                            1 + 0.045 * bob + 0.025 * g * bob,
                            1 - 0.035 * bob - 0.02 * g * bob)
        d["badan"].location.z += abs(g) * 0.016 * bob

# (ekspresi, lengan_kiri(x,y), lengan_kanan(x,y), kepala, condong)
P_DIAM = ("senyum", (-8, 12), (-8, -12), (2, 4), 2)
P_NETRAL = ("netral", (-8, 12), (-8, -12), (3, -5), 2)
P_TANGAN_MULUT = ("kaget", (-30, 30), (-128, -22), (-6, -10), 4)
P_TANGAN_PIPI = ("kaget", (-52, 30), (-95, -32), (6, 13), 7)
P_TANGAN_DUA_PIPI = ("kaget", (-95, 32), (-95, -32), (-8, 0), 3)
P_GARUK = ("kaget", (-25, 25), (-168, -42), (8, -12), 5)
P_BAHU = ("netral", (-28, 58), (-28, -58), (2, -8), 2)
P_TUNJUK = ("kaget", (-20, 18), (-108, -10), (-4, -8), 7)
P_TUNJUK_SENYUM = ("senyum", (-20, 18), (-108, -10), (-8, -6), 5)
P_TUNJUK_KIRI = ("kaget", (-108, 10), (-20, -18), (-4, 8), 7)
P_TANGAN_DADA = ("senyum", (-58, 32), (-58, -32), (6, 8), 4)
P_HARU = ("senyum", (-52, 30), (-40, -28), (9, 10), 5)
P_SEDIH = ("netral", (-30, 20), (-30, -20), (16, 6), 8)
P_TERTAWA = ("tertawa", (-20, 125), (-20, -125), (-13, 7), -3)
P_ANGKAT_DUA = ("senyum", (-16, 128), (-16, -128), (-10, 6), 2)
P_BICARA = ("senyum", (-30, 22), (-62, -20), (4, -7), 6)
P_BICARA2 = ("senyum", (-58, 26), (-28, -24), (7, 7), 6)
P_INTAI = ("kaget", (-58, 42), (-96, -18), (6, 17), 10)
P_INTAI2 = ("kaget", (-96, 18), (-58, -42), (4, -14), 10)
P_PEGANG_TERMO = ("senyum", (-72, 22), (-72, -22), (10, 0), 8)
P_ANGGUK = ("senyum", (-30, 22), (-30, -22), (16, 0), 6)
P_LAMBAI = ("senyum", (-18, 16), (-152, -18), (-6, 6), 2)
P_MUNDUR = ("kaget", (-45, 65), (-45, -65), (-10, -6), -6)

SEQ = {
    "pocong": {"darto": [(0.55, P_TANGAN_MULUT), (0.5, P_MUNDUR),
                         (0.6, P_TUNJUK)],
               "sari": [(0.5, P_TANGAN_DUA_PIPI), (0.55, P_MUNDUR)]},
    "pocong_cu": {"darto": [(0.55, P_TUNJUK), (0.5, P_TANGAN_MULUT)]},
    "darto_dialog": {"darto": [(0.55, P_TUNJUK), (0.5, P_BICARA),
                               (0.55, P_MUNDUR)],
                     "sari": [(0.55, P_TANGAN_DUA_PIPI),
                              (0.5, P_MUNDUR)]},
    "lastri_menatap": {LASTRI: [(0.45, P_GARUK), (0.5, P_TUNJUK_KIRI), (0.45, P_TANGAN_PIPI)]},
    "lastri_kaget_dialog": {LASTRI: [(0.5, P_TANGAN_MULUT),
                                     (0.55, P_TUNJUK), (0.6, P_BICARA)]},
    "tali_orbit": {WIRYO: [(0.6, P_TUNJUK_SENYUM), (0.55, P_BICARA2)]},
    "lastri_tanya_karung": {LASTRI: [(0.6, P_TUNJUK), (0.55, P_BICARA),
                                     (0.6, P_GARUK)],
                            WIRYO: [(0.6, P_DIAM), (0.55, P_ANGGUK)]},
    "wiryo_tertawa": {WIRYO: [(0.6, P_TERTAWA), (0.45, P_ANGKAT_DUA),
                              (0.65, P_TERTAWA)],
                      LASTRI: [(0.6, P_TERTAWA), (0.55, P_TANGAN_DADA)]},
    "bebek_tenang_wiryo": {WIRYO: [(0.65, P_HARU), (0.6, P_ANGGUK)]},
    "warga_mundur": {"darto": [(0.55, P_MUNDUR), (0.5, P_TANGAN_MULUT)],
                     "sari": [(0.5, P_TANGAN_DUA_PIPI), (0.55, P_MUNDUR)],
                     "wati": [(0.55, P_TANGAN_DUA_PIPI),
                              (0.5, P_MUNDUR)]},
    "warung_takut": {LASTRI: [(0.6, P_TANGAN_PIPI), (0.55, P_TUNJUK)],
                     "yati": [(0.55, P_TANGAN_DUA_PIPI), (0.6, P_BAHU)]},
    "lastri_jalan_pos": {LASTRI: [(0.6, P_TUNJUK_KIRI), (0.55, P_TANGAN_PIPI)]},
    "lastri_dialog": {LASTRI: [(0.6, P_BICARA), (0.55, P_TUNJUK_SENYUM),
                               (0.6, P_BICARA2)],
                      "yati": [(0.6, P_TANGAN_DADA), (0.55, P_ANGGUK)]},
    "tali_pan": {LASTRI: [(0.6, P_TUNJUK_KIRI), (0.55, P_GARUK)]},
    "lastri_intai_warung": {LASTRI: [(0.65, P_INTAI), (0.6, P_INTAI2)],
                            "yati": [(0.6, P_TANGAN_PIPI), (0.55, P_BAHU)]},
    "lastri_intai_kandang": {LASTRI: [(0.65, P_INTAI), (0.6, P_TUNJUK)]},
    "musang_selinap": {LASTRI: [(0.65, P_INTAI), (0.6, P_TANGAN_MULUT)]},
    "musang_kabur": {LASTRI: [(0.5, P_TANGAN_DUA_PIPI), (0.55, P_TUNJUK),
                              (0.6, P_ANGKAT_DUA)]},
    "wiryo_tunjuk_papan": {WIRYO: [(0.6, P_TUNJUK_SENYUM), (0.55, P_BICARA)],
                           LASTRI: [(0.6, P_TANGAN_PIPI), (0.55, P_ANGGUK)]},
    "tali_cu": {WIRYO: [(0.6, P_TUNJUK_SENYUM), (0.55, P_BICARA2)]},
    "karung_cu": {WIRYO: [(0.6, P_TUNJUK_SENYUM), (0.55, P_BICARA)],
                  LASTRI: [(0.6, P_TANGAN_MULUT), (0.55, P_ANGGUK)]},
    "wiryo_dialog": {WIRYO: [(0.6, P_BICARA), (0.55, P_TUNJUK_SENYUM),
                             (0.6, P_BICARA2)],
                     LASTRI: [(0.6, P_TANGAN_DADA), (0.55, P_ANGGUK)]},
    "lastri_tertawa": {LASTRI: [(0.6, P_TERTAWA), (0.45, P_ANGKAT_DUA),
                                (0.65, P_TERTAWA)],
                       WIRYO: [(0.6, P_TANGAN_DADA), (0.55, P_HARU)]},
    "wiryo_bebek_dialog": {WIRYO: [(0.65, P_SEDIH), (0.6, P_HARU),
                                   (0.6, P_BICARA)]},
    "wiryo_senyum": {WIRYO: [(0.6, P_HARU), (0.55, P_ANGGUK)],
                     LASTRI: [(0.6, P_TANGAN_DADA), (0.55, P_DIAM)]},
    "warga_kopi_datang": {LASTRI: [(0.65, P_PEGANG_TERMO), (0.6, P_PEGANG_TERMO)],
                          "darto": [(0.6, P_LAMBAI), (0.55, P_DIAM)],
                          "sari": [(0.6, P_PEGANG_TERMO), (0.55, P_DIAM)],
                          WIRYO: [(0.6, P_DIAM), (0.55, P_ANGGUK)]},
    "ronda_kopi": {WIRYO: [(0.6, P_TANGAN_DADA), (0.55, P_HARU)],
                   LASTRI: [(0.6, P_TERTAWA), (0.5, P_ANGKAT_DUA),
                            (0.65, P_TERTAWA)],
                   "mbah_karto": [(0.65, P_BICARA), (0.6, P_TERTAWA)],
                   "darto": [(0.6, P_TERTAWA), (0.5, P_ANGKAT_DUA),
                             (0.65, P_TERTAWA)]},
    "wiryo_tunjuk_kandang": {WIRYO: [(0.6, P_TUNJUK_SENYUM), (0.55, P_HARU)],
                             LASTRI: [(0.6, P_TUNJUK), (0.55, P_TANGAN_DADA)]},
    "kentongan_jaga": {"mbah_karto": [(0.65, P_ANGGUK), (0.6, P_BICARA)],
                       WIRYO: [(0.6, P_DIAM), (0.55, P_TANGAN_DADA)],
                       LASTRI: [(0.6, P_TANGAN_DADA), (0.55, P_DIAM)]},
    "kentongan_tujuh": {WIRYO: [(0.5, P_TANGAN_DUA_PIPI), (0.55, P_TUNJUK)],
                        LASTRI: [(0.5, P_TANGAN_MULUT), (0.55, P_TUNJUK_KIRI)]},
    "tali_putus": {LASTRI: [(0.6, P_TUNJUK), (0.55, P_GARUK)]},
    "jejak_pan": {WIRYO: [(0.6, P_TUNJUK), (0.55, P_TANGAN_PIPI)],
                  LASTRI: [(0.6, P_TUNJUK), (0.55, P_TANGAN_MULUT)]},
    "kaget_jejak": {WIRYO: [(0.55, P_TUNJUK), (0.5, P_TANGAN_DUA_PIPI)],
                    LASTRI: [(0.55, P_TANGAN_MULUT), (0.5, P_TUNJUK)]},
}
BOB = {"lastri_tertawa": {LASTRI: 1.0}, "ronda_kopi": {LASTRI: 0.8,
       "darto": 1.0, "mbah_karto": 0.6},
       "wiryo_tertawa": {WIRYO: 1.0, LASTRI: 0.7}}
BAWA = {("warga_kopi_datang", LASTRI), ("warga_kopi_datang", "sari")}

def gerak(jenis, t, tg, cast):
    seqs = SEQ.get(jenis, {})
    for n in cast:
        if n not in AM:
            continue
        r = AM[n]
        v = abs(_turunan(PERJALANAN[n][1], tg)) if n in PERJALANAN else 0.0
        if n in seqs:
            if v > 0.08 and (jenis, n) not in BAWA:
                a, b, k = _pose_at(seqs[n], t)
                _set_expr(r, b[0] if k >= 0.5 else a[0])
                d = _parts(r)
                d["kepala"].rotation_euler = (
                    math.radians(a[3][0] + (b[3][0] - a[3][0]) * k), 0,
                    math.radians(a[3][1] + (b[3][1] - a[3][1]) * k))
            else:
                terapkan_pose(r, seqs[n], t, tg,
                              BOB.get(jenis, {}).get(n, 0.0))
    for o in GIGI:   # TANPA GIGI, selalu
        _sembunyi(o, True)

# ---------- hewan + prop cerita ----------
def _obj(nama):
    return bpy.data.objects.get(nama)
MUSANG = _obj("HE_musang"); POCONG = _obj("HANTU_pocong")
KUNTI = _obj("HANTU_kuntilanak")
BEBEK = [_obj(f"bebek_{i:02d}") for i in range(1, 5)]
KENTONGAN = _obj("RM_kentongan")
PAPAN_PIVOT = _obj("HE_papan_pivot")
HE = {n: _obj("HE_" + n) for n in
      ("papan_injak", "tali_utuh", "tali_putus", "karung_pakan",
       "jejak_basah", "kopi_ronda")}
MUSANG_KAKI = [c for c in MUSANG.children_recursive
               if c.name.split('.')[0] == "HE_musang_kaki"] \
    if MUSANG else []
MUSANG_KEPALA = _obj("HE_musang_kepala")
KARUNG_GOyang = []
if HE["karung_pakan"]:
    for c in HE["karung_pakan"].children:
        if c.name.split('.')[0] in (
                "HE_karung_badan", "HE_karung_leher", "HE_ikatan_karung",
                "HE_simpul_karung", "HE_label_karung", "HE_garis_label",
                "HE_jahitan_karung") or "outline" in c.name:
            KARUNG_GOyang.append((c, tuple(c.location),
                                  tuple(c.rotation_euler)))
BEBEK_POS = [(6.75, -17.95, -80), (7.35, -17.15, -110),
             (7.85, -17.95, -60), (6.85, -18.45, -95)]

JALUR_MUSANG = Jalur([(4.6, -20.6, 0.02), (5.0, -18.9, 0.02),
                      (5.5, -17.55, 0.02), (3.6, -19.6, 0.02),
                      (1.8, -20.8, 0.02), (0.5, -22.0, 0.02)])
_cm = JALUR_MUSANG.cum
_s_musang = pchip([
    (T("01a_atas_desa_malam_zoom_pos_ronda"), 0.0),
    (T("07a_musang_menyelinap_kandang", 0.15), 0.0),
    (T("07b_kaki_musang_injak_papan_cu", 0.35), _cm[2]),
    (T("09a_musang_kabur", 0.75), _cm[4]),
    (T("11a_papan_diinjak_tali_tertarik_cu", 0.35), _cm[2]),
    (T("11b_kentongan_bunyi_musang_lari", 0.8), _cm[4]),
    (T("16e_jejak_kaki_basah_sungai_gelap", 1), _cm[5]),
])
JALUR_POCONG = Jalur([(-3.1, -5.1, 0.0), (-2.7, -5.5, 0.0),
                      (-2.3, -5.9, 0.0)])
_cp = JALUR_POCONG.cum
_s_pocong = pchip([
    (T("01a_atas_desa_malam_zoom_pos_ronda"), 0.0),
    (T("02a_pocong_melompat_beringin", 0.1), 0.0),
    (T("02b_warga_mengunci_pintu", 0.9), _cp[2]),
    (T("16e_jejak_kaki_basah_sungai_gelap", 1), _cp[2]),
])
JALUR_ANJING = Jalur([(-2.5, -20.5, 0.02), (-1.0, -18.0, 0.02),
                      (0.8, -14.0, 0.02)])
_ca = JALUR_ANJING.cum
_s_anjing = pchip([(T("01a_atas_desa_malam_zoom_pos_ronda"), 0.0),
                   (T("04c_lastri_menatap_pos_ronda", 0.9), _ca[2]),
                   (T("16e_jejak_kaki_basah_sungai_gelap", 1), _ca[2])])

JENIS_MUSANG = {"musang_selinap", "injak_papan", "musang_kabur"}
JENIS_POCONG = {"pocong", "pocong_cu"}
JENIS_BEBEK_RIBUT = {"bebek_ribut", "injak_papan", "musang_kabur",
                     "bebek_ribut_cu"}
JENIS_BEBEK = JENIS_BEBEK_RIBUT | {"bebek_tenang", "wiryo_bebek_dialog",
                                  "wiryo_tunjuk_papan", "karung_cu",
                                  "wiryo_dialog", "lastri_tertawa",
                                  "wiryo_senyum", "lastri_intai_kandang",
                                  "musang_selinap", "bebek_ribut_tenang",
                                  "bebek_tenang_wiryo", "bebek_tidur",
                                  "lastri_tanya_karung", "wiryo_tertawa"}
AMP_KENTONGAN = {"atas_desa": 16, "kentongan_cu": 20, "tali_pan": 14,
                 "injak_papan": 8, "musang_kabur": 18, "pos_kosong": 12,
                 "kentongan_jaga": 10, "kentongan_tujuh": 22,
                 "tali_putus": 16, "jejak_pan": 12, "kaget_jejak": 14,
                 "jejak_gelap": 10, "bebek_tidur": 14, "tali_cu": 12,
                 "tali_orbit": 12}

def hewan_prop_update(tg, jenis, t, u):
    # musang: langkah nyata kaki bergantian fase dari jarak
    tampil_root(MUSANG, jenis in JENIS_MUSANG)
    if MUSANG:
        s, v = _s_musang(tg), _turunan(_s_musang, tg)
        (x, y, z), heading = JALUR_MUSANG.pos(s)
        amp = min(1.0, abs(v) / 0.30)
        lompat = 0.05 * abs(math.sin(math.pi * s / 0.22)) * amp \
            if jenis == "musang_kabur" else 0.0
        MUSANG.location = (x, y, z + lompat)
        MUSANG.rotation_euler = (0, 0, math.radians(
            heading if abs(v) > 0.03 else 84))
        ph = math.pi * s / 0.22
        for i, kaki in enumerate(MUSANG_KAKI):
            tanda = 1 if i % 2 == 0 else -1
            kaki.rotation_euler = (
                math.radians(38 * tanda * math.sin(ph) * amp), 0, 0)
        if MUSANG_KEPALA:
            tunduk = _pose_scalar([(0.55, 14.0), (0.5, -4.0),
                                   (0.55, 10.0)], tg)
            MUSANG_KEPALA.rotation_euler = (
                math.radians(tunduk if amp < 0.1 else 6), 0,
                math.radians(_pose_scalar([(0.6, 12.0), (0.55, -12.0)], tg)))
    # pocong lompat pose-to-pose: jongkok tahan -> udara tahan -> mendarat
    tampil_root(POCONG, jenis in JENIS_POCONG)
    tampil_root(KUNTI, False)
    if POCONG:
        s, v = _s_pocong(tg), _turunan(_s_pocong, tg)
        (x, y, z), heading = JALUR_POCONG.pos(s)
        zlompat = _pose_scalar([(0.34, 0.0), (0.30, 0.22), (0.34, 0.0)], tg)
        POCONG.location = (x, y, zlompat)
        POCONG.rotation_euler = (0, 0, math.radians(18))
        d = {c.name.split('.')[0]: c for c in POCONG.children_recursive}
        if "badan" in d:
            d["badan"].rotation_euler.x = math.radians(
                _pose_scalar([(0.34, 2.0), (0.30, 13.0), (0.34, 4.0)], tg))
        if "kepala" in d:
            d["kepala"].rotation_euler.z = math.radians(
                _pose_scalar([(0.45, 7.0), (0.45, -7.0)], tg))
    # bebek kandang: ribut mengepak pose tegas / tenang mematuk
    ribut = jenis in JENIS_BEBEK_RIBUT or \
        (jenis == "bebek_ribut_tenang" and u < 0.5)
    for i, b in enumerate(BEBEK):
        if not b:
            continue
        tampil_root(b, jenis in JENIS_BEBEK)
        x, y, rot = BEBEK_POS[i]
        goyang = _pose_scalar([(0.42, 1.0), (0.42, -1.0)], tg + i * 0.37)
        b.location = (x + (0.05 * goyang if ribut else 0.0),
                      y + (0.04 * goyang if ribut else 0.0),
                      0.02 + (0.045 * abs(goyang) if ribut else 0.0))
        b.rotation_euler = (0, 0, math.radians(
            rot + (26 * goyang if ribut else 7 * goyang)))
        for c in b.children_recursive:
            nm = c.name.split('.')[0]
            if nm.startswith("bebek_kepala"):
                c.rotation_euler = (
                    math.radians(-20 * abs(goyang) if ribut
                                 else 16 * max(0.0, goyang)), 0,
                    math.radians(18 * goyang if ribut else 6 * goyang))
            elif nm.startswith("bebek_sayap"):
                c.rotation_euler = (0, math.radians(
                    42 * abs(goyang) if ribut else 0), 0)
    # kentongan ayun tegas teredam pola pose (bukan sinus lambat)
    if KENTONGAN:
        amp = AMP_KENTONGAN.get(jenis, 0)
        if jenis == "kentongan_tujuh":
            # tujuh ketukan jelas dalam shot: 7 ayunan penuh
            fase = min(6.999, u * 7.0)
            sudut = amp * (1 - (fase % 1.0)) * \
                (1 if int(fase) % 2 == 0 else -1)
        elif amp:
            sudut = _pose_scalar([(0.24, float(amp)), (0.24, -amp * 0.72),
                                  (0.28, amp * 0.45), (0.34, -amp * 0.2)],
                                 tg)
        else:
            sudut = 0.0
        KENTONGAN.rotation_euler = (math.radians(sudut), 0, 0)
    # papan injak: terinjak tegas saat musang sampai, lalu jungkat
    if PAPAN_PIVOT:
        if jenis == "injak_papan":
            k = _ss((u - 0.30) / 0.10)
            sudut = -9 + 22 * k + (4 * _pose_scalar(
                [(0.3, 1.0), (0.3, -1.0)], tg) if k >= 1 else 0)
        elif jenis in ("musang_kabur", "bebek_ribut_cu"):
            sudut = 9
        else:
            sudut = -9
        PAPAN_PIVOT.rotation_euler = (0, math.radians(sudut), 0)
    # karung goyang pose tegas (bayangan pocong / reveal)
    goyang_k = _pose_scalar([(0.55, 1.0), (0.55, -1.0)], tg)
    for o, loc0, rot0 in KARUNG_GOyang:
        o.location = (loc0[0] + 0.055 * goyang_k, loc0[1], loc0[2])
        o.rotation_euler = (rot0[0], rot0[1],
                            rot0[2] + math.radians(4 * goyang_k))
    # visibilitas aset per fase cerita
    akhir = jenis in ("tali_putus", "jejak_pan", "kaget_jejak",
                      "kentongan_tujuh", "bebek_tidur", "jejak_gelap",
                      "pos_kosong")
    # pos_kosong awal (01c) tali utuh; malam berikutnya (16a) putus:
    # dibedakan dari tg > 90 dtk
    if jenis == "pos_kosong" and tg < 90:
        akhir = False
    tampil_root(HE["tali_utuh"], not akhir)
    tampil_root(HE["tali_putus"], akhir and jenis != "kentongan_tujuh")
    tampil_root(HE["jejak_basah"], jenis in ("jejak_pan", "kaget_jejak",
                                             "tali_putus", "jejak_gelap"))
    tampil_root(HE["papan_injak"], True)
    tampil_root(HE["karung_pakan"], True)
    # kopi: dibawa Lastri 07a, lalu di pos ronda
    kopi = HE["kopi_ronda"]
    if kopi:
        tampil_root(kopi, jenis in ("warga_kopi_datang", "ronda_kopi",
                                    "kentongan_jaga"))
        if jenis == "warga_kopi_datang":
            r = AM[LASTRI]
            th = r.rotation_euler.z
            arah = Vector((math.sin(th), -math.cos(th), 0))
            p = Vector(r.location) + arah * 0.48
            kopi.location = (p.x, p.y, 0.72)
            kopi.rotation_euler = (0, 0, th)
        else:
            kopi.location = (-3.15, -18.75, 0.30)
            kopi.rotation_euler = (0, 0, 0)
    # pohon besar di pos ronda menutupi kentongan pada CU:
    # disembunyikan hanya shot kentongan, tampil lagi shot lebar
    tampil_root(_obj("pohon_02_island"), jenis not in
                ("kentongan_cu", "kentongan_tujuh", "kentongan_jaga"))
    for _n in ("anjing_kampung", "bebek_05", "bebek_06", "bebek_07",
               "bebek_08", "RM_ayam_1", "RM_ayam_2", "RM_ayam_3"):
        tampil_root(_obj(_n), False)
    # kucing + anjing ambient bergerak bermakna
    k1 = _obj("RM_kucing_1")
    if k1:
        tampil_root(k1, jenis in ("kentongan_cu", "ronda_kopi",
                                  "atas_desa", "kentongan_jaga",
                                  "pos_kosong"))
        k1.location = (-2.85, -17.65, 0.02)
        k1.rotation_euler = (0, 0, math.radians(
            160 + 24 * _pose_scalar([(0.7, 1.0), (0.65, -1.0)], tg)))
        for e in k1.children_recursive:
            if "_ekor" in e.name:
                e.rotation_euler.z = math.radians(
                    18 * _pose_scalar([(0.45, 1.0), (0.45, -1.0)], tg))
    k2 = _obj("RM_kucing_2")
    if k2:
        tampil_root(k2, jenis in ("warung_takut", "lastri_dialog",
                                  "lastri_intai_warung"))
        k2.location = (5.3, -9.9, 0.02)
        k2.rotation_euler = (0, 0, math.radians(
            120 + 20 * _pose_scalar([(0.65, 1.0), (0.6, -1.0)], tg + 0.4)))
    an = _obj("RM_anjing_jaga")
    if an:
        tampil_root(an, jenis in ("atas_desa", "lastri_jalan_pos",
                                  "tali_pan", "pos_kosong",
                                  "lastri_menatap"))
        s, v = _s_anjing(tg), _turunan(_s_anjing, tg)
        (x, y, z), heading = JALUR_ANJING.pos(s)
        amp = min(1.0, abs(v) / 0.35)
        an.location = (x, y, z + 0.02 * abs(math.sin(
            math.pi * s / 0.24)) * amp)
        an.rotation_euler = (0, 0, math.radians(
            heading if amp > 0.05 else 55))
        for e in an.children_recursive:
            if "_ekor" in e.name:
                e.rotation_euler.z = math.radians(
                    16 * _pose_scalar([(0.3, 1.0), (0.3, -1.0)], tg))

# daun beringin/semak goyang pose tegas kecil
DAUN = []
for _n in ("beringin", "beringin.001"):
    _o = _obj(_n)
    if _o:
        DAUN.append((_o, tuple(_o.rotation_euler), 0.006))
_kanopi = _obj("beringin_kanopi_am")
if _kanopi:
    for o in _kanopi.children:
        DAUN.append((o, tuple(o.rotation_euler), 0.016))
for i in range(6):
    o = _obj(f"RM_semak_ramai_{i}")
    if o:
        DAUN.append((o, tuple(o.rotation_euler), 0.014))

def hidup(tg, jenis, u):
    for idx, (o, base, amp) in enumerate(DAUN):
        g = _pose_scalar([(0.55, 1.0), (0.5, -0.6), (0.6, 0.4)],
                         tg + idx * 0.43) * amp
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7,
                            base[2] + g * 0.35)
    # akhir gelap bertahap (bukan frame hitam mendadak)
    if jenis in ("kaget_jejak", "jejak_gelap"):
        k = _ss((u - 0.65) / 0.35)
        _bg.inputs[1].default_value = 1.35 - 0.75 * k
        LAMPU_ADEGAN.data.energy = 35 - 18 * k
    else:
        _bg.inputs[1].default_value = 1.35
        LAMPU_ADEGAN.data.energy = 35

# ---------- kamera: gerak terbatas lalu berhenti, hard cut ----------
GETAR = {"musang_kabur", "kentongan_tujuh"}
def kamera_anim(gerak_cam, u, loc, target, lens, nama, tg, dur):
    loc, target = Vector(loc), Vector(target)
    e = _ss(u / 0.75)          # berhenti di 25% terakhir shot
    pos, tgt, ln = loc.copy(), target.copy(), lens
    if gerak_cam == "turun":
        # lanskap dari atas turun ke pos ronda; sepertiga atas
        # frame ruang aman teks EPISODE 1 (target rendah)
        pos = Vector((-7.0, -27.5, 8.0)).lerp(loc, e)
        tgt = Vector((-2.5, -17.5, 0.35)).lerp(target, e)
        ln = 34 + 4 * e
    elif gerak_cam == "orbit":
        ang = (e - 0.5) * math.radians(16)
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca,
                               rel.z + 0.10 * e))
    elif gerak_cam == "pan":
        pos = loc + Vector((0.65 * e, 0.20 * e, 0.08 * e))
        tgt = target + Vector((0.40 * e, 0, 0))
    elif gerak_cam == "pan_kanan":
        pos = loc + Vector((1.15 * e, 0.10 * e, 0.15 * e))
        tgt = target + Vector((1.35 * e, 0, -0.05 * e))
    elif gerak_cam == "ikuti_musang":
        s = _s_musang(tg)
        (mx, my, mz), _h = JALUR_MUSANG.pos(s)
        tgt = Vector((mx, my, 0.45))
        pos = loc + Vector((0.9 * e, 0.5 * e, -0.25 * e))
    else:   # dolly: objek disebut langsung CU, dorong pelan lalu stop
        arah = target - loc; arah.normalize()
        sisi = Vector((-arah.y, arah.x, 0))
        pos = (loc - arah * (0.55 * (1 - e)) + sisi * (0.24 * (1 - e))
               + Vector((0, 0, 0.12 * (1 - e))))
    jenis = nama.split("_", 1)[1] if "_" in nama else ""
    if u * dur < 0.30 and any(g in nama for g in
                              ("musang_kabur", "tujuh_kali",
                               "kaget_bicara", "takut_bicara")):
        env = (1 - (u * dur) / 0.30) ** 1.5
        pos = pos + Vector((math.sin(tg * 95) * 0.02 * env, 0,
                            math.cos(tg * 83) * 0.012 * env))
    cam.location = pos; cam.data.lens = ln
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    LAMPU_ADEGAN.location = (pos.x * 0.55 + tgt.x * 0.45,
                             pos.y * 0.55 + tgt.y * 0.45,
                             max(pos.z, tgt.z) + 1.7)
    return pos

_KHUSUS = ("AM_", "RM_", "HE_", "HANTU_", "bebek_", "beringin",
           "Kamera", "DS_", "WL_", "PJ_", "pj_")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    if _khusus:
        if _o.name.startswith(("DS_", "WL_", "PJ_", "pj_")) \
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
            _sembunyi(o, hide_awal or (pos - tgt).length > 42)

def siapkan(f, tl, aktif=[None]):
    nama, jenis, cast, loc, target, lens, gc, s0, s1 = next(
        x for x in tl if x[7] <= f <= x[8])
    if nama != aktif[0]:
        aktif[0] = nama; culling(target)
        print("SHOT", nama, s0, s1, flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS; tg = f / FPS
    hanya(cast)
    hidup(tg, jenis, u)
    manusia_update(tg, jenis)
    gerak(jenis, t, tg, cast)
    hanya(cast)
    for _n in (WIRYO, LASTRI, "darto"):
        G.set_lipsync(AM[_n],
                      amp_lipsync(_n, tg) if _n in cast else 0.0)
    hewan_prop_update(tg, jenis, t, u)
    pos = kamera_anim(gc, u, loc, target, lens, nama, tg,
                      (s1 - s0 + 1) / FPS)
    return nama, jenis, cast, pos

def render(f0, f1, outdir, samples=16, lebar=720):
    if os.environ.get("QA_CEPAT"):
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 1
        scene.cycles.transparent_max_bounces = 1
        scene.cycles.adaptive_threshold = 0.2
        scene.cycles.use_light_tree = False
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][8]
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
        fmid = (x[7] + x[8]) // 2
        pos = siapkan(fmid, tl, aktif)[3]
        pos2 = siapkan(min(fmid + 12, x[8]), tl, aktif)[3]
        siapkan(fmid, tl, aktif)
        titik = [(n, AM[n].location.xy) for n in cast if n in AM]
        if jenis in JENIS_MUSANG and MUSANG:
            titik.append(("musang", MUSANG.location.xy))
        if jenis in JENIS_POCONG and POCONG:
            titik.append(("pocong", POCONG.location.xy))
        if jenis in JENIS_BEBEK:
            titik += [(b.name, b.location.xy) for b in BEBEK if b]
        dmin, pasangan = 99.0, ""
        for i in range(len(titik)):
            for j in range(i + 1, len(titik)):
                d = (Vector(titik[i][1]) - Vector(titik[j][1])).length
                if d < dmin:
                    dmin, pasangan = d, f"{titik[i][0]}~{titik[j][0]}"
        gigi = sum(1 for o in bpy.data.objects
                   if o.name.split('.')[0] == "gigi" and not o.hide_render)
        # pose berubah tegas: rotasi lengan/kepala aktor cast
        # antara tengah shot dan +0,55 dtk (atau hewan bila tanpa aktor)
        def sidik():
            vals = []
            for n in cast:
                if n in AM:
                    d = _parts(AM[n])
                    vals += [round(math.degrees(
                        d[k].rotation_euler.x), 1) for k in
                        ("lengan_kiri", "lengan_kanan", "kepala")]
                    vals.append(round(AM[n].location.x, 3))
                    vals.append(round(AM[n].location.y, 3))
            if jenis in JENIS_MUSANG and MUSANG_KAKI:
                vals += [round(math.degrees(k.rotation_euler.x), 1)
                         for k in MUSANG_KAKI]
                vals.append(round(MUSANG.location.x, 3))
            if jenis in JENIS_BEBEK:
                for b in BEBEK:
                    if b:
                        vals.append(round(b.location.z, 3))
                        vals.append(round(math.degrees(
                            b.rotation_euler.z), 1))
            if KENTONGAN:
                vals.append(round(math.degrees(
                    KENTONGAN.rotation_euler.x), 1))
            return vals
        s1v = sidik()
        siapkan(min(fmid + 13, x[8]), tl, aktif)
        s2v = sidik()
        siapkan(fmid, tl, aktif)
        berubah = sum(1 for a, b in zip(s1v, s2v) if abs(a - b) > 0.5)
        print(f"AUDIT {nama} jarak_min={dmin:.2f} {pasangan} "
              f"cam_gerak={(pos2 - pos).length:.3f} gigi={gigi} "
              f"pose_berubah={berubah}/{len(s1v)}", flush=True)
    for aktor, daftar in LIPSYNC.items():
        for mulai, digit in daftar:
            aktif_n = sum(1 for c in digit if int(c) / 9.0 > 0.07)
            transisi = sum(1 for a, b in zip(digit, digit[1:])
                           if (int(a) > 0) != (int(b) > 0))
            print(f"LIPSYNC {aktor} mulai={mulai} frame={len(digit)} "
                  f"aktif={aktif_n} transisi={transisi}", flush=True)
    # bukti lip-sync: frame dialog amp tinggi vs jeda vs narasi
    for shot_nama, t_off in (("03a_darto_takut_bicara_kunci_pintu", 0.55),
                             ("05a_lastri_bicara_penasaran_cu", 0.85),
                             ("05a_lastri_bicara_penasaran_cu", 1.35),
                             ("10a_wiryo_bicara_tunjuk_papan_cu", 0.60),
                             ("01b_kentongan_berayun_sendiri_cu", 0.5)):
        f = int(T(shot_nama, 0) * FPS + t_off * FPS)
        nama_f, jenis_f, cast_f, _ = siapkan(f, tl, aktif)
        t_shot = (f - TL[nama_f][0]) / FPS
        for n in (WIRYO, LASTRI, "darto"):
            mulut = [c for c in AM[n].children_recursive
                     if c.name.split('.')[0] == "mulut_lipsync"]
            m = mulut[0] if mulut else None
            print(f"LIPSYNC_FRAME f{f} {nama_f} {n} cast={n in cast_f} "
                  f"amp={amp_lipsync(n, f / FPS):.2f} "
                  f"mulut_tampil={bool(m) and not m.hide_render} "
                  f"skala_z={m.scale.z:.3f}" if m else
                  f"LIPSYNC_FRAME f{f} {nama_f} {n} mulut_tidak_ada",
                  flush=True)
    print("AUDIT_TOTAL_FRAME", tl[-1][8], "SHOT", len(tl),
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
    print("TOTAL_FRAME", tl[-1][8], "SHOT", len(tl), "TIMELINE",
          "final" if _bobot_final() else "bobot-animasi")
    for x in tl:
        print("SHOTRANGE", x[0], x[7], x[8])
print("ANIMASI_SELESAI")
