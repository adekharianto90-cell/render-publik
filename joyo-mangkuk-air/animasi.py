#!/usr/bin/env python3
"""Kenapa Setiap Subuh Pak Joyo Selalu Menaruh Semangkuk Air di Atas Pagar?

Animasi persis naskah+timeline Bagian A: 15 beat / 34 shot, 105,0 dtk
2520 frame @24fps (bobot_detik timeline.json; bobot di SHOTS sama
persis). Kucing oranye tua Si Belang (PJ_kucing_belang permanen di
desa tetap: belang coklat, kumis putih, mata hijau) turun dari atap,
melangkah hati-hati di pagar, minum dari mangkuk Pak Joyo; pipit
bergantian sesudahnya; Bu Mira heran->tertawa TANPA gigi; Pak Joyo
senyum haru + piring kecil; dua mangkuk berjajar penutup. 27
penduduk gaya Asal Mula, pria celana panjang, wanita rok motif,
tanpa sarung (cerita tidak butuh), aset ramai RM_ + PJ_.

Pose-to-pose referensi rqLAvldtd6A: pose kunci DITAHAN 0,4-1,0 dtk
lalu pindah TEGAS (transisi 0,14 dtk), ekspresi swap 1 frame,
kamera dolly/pan/orbit lambat KONTINU lalu hard cut, framing Bebek
rapat (objek disebut langsung CU, muka kucing/paruh menghadap
kamera saat minum). Lip-sync dialog (aturan 20 Des 20:02 WIB):
mulut Bu Mira (chunk 02/04/07/10/13) dan Pak Joyo (chunk 12)
buka-tutup mengikuti envelope VO dialog via G.set_lipsync tiap
frame; narasi Bodi mulut tertutup, tertawa tanpa gigi tidak
ditimpa. Anti-tembus diaudit (mode audit): jalur/post/
burung/kucing, lengan hanya rotasi pivot bahu menyatu, kaki kucing
di rel pagar, moncong di atas permukaan air mangkuk.
Mode:
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu ~/workspace/desa-tetap.
"""
import json, math, os, random, sys
import bpy
from mathutils import Vector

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

# ---------- subuh hangat (persis still) -> pagi cerah ----------
w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear()
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
_bg.inputs[0].default_value = (0.52, 0.62, 0.90, 1)
_bg.inputs[1].default_value = 0.55
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
        o.data.energy = 3.6; o.data.color = (1.0, 0.74, 0.48)
        o.data.angle = math.radians(3)
        o.rotation_euler = Vector((0.85, -0.20, -0.38)).normalized(
            ).to_track_quat("-Z", "Y").to_euler()
    # aset cerita lain + gigi yatim: tidak pernah tampil di cerita ini
    if o.name.startswith(("DS_", "WL_")) or o.name.split('.')[0] == "gigi":
        o.hide_render = True
LAMPU_RM = [(o, o.data.energy) for o in bpy.data.objects
            if o.type == 'LIGHT' and o.name.startswith("RM_cahaya")]

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 300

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

def _fase(nama):
    """Offset fase stabil antar-proses (chunk render deterministik)."""
    return (sum(ord(c) * (i + 3) for i, c in enumerate(nama)) % 97) / 97.0

GIGI = [o for o in bpy.data.objects if o.name.split('.')[0] == "gigi"]

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def _lerp(a, b, k):
    return a + (b - a) * k

# ---------- prosedural sesi ini: awan pagi, uap gerobak, daun jatuh,
# tetes air paruh, bangku teras Pak Joyo (duduk benar) ----------
rng = random.Random(21)
UAP = []
_m_uap = mat_simple("PJ_UapBakso", (0.92, 0.94, 0.97), 1.0, 0.0, alpha=0.20)
for i in range(7):
    # data-API, bukan bpy.ops: ops primitif di scene 12 rb objek
    # memakan puluhan detik per panggilan saat startup chunk
    o = G.add_mesh(f"pj_uap_{i}", "sphere", None, (3.1, -5.05, 2.0),
                   (0.05, 0.05, 0.04), material=_m_uap)
    UAP.append(o)
AWAN = []
_m_awan = mat_simple("PJ_AwanPagi", (0.96, 0.90, 0.88), 1.0, 0.10, alpha=0.55)
for i in range(4):
    r = bpy.data.objects.new(f"pj_awan_{i}", None)
    scene.collection.objects.link(r)
    r.location = (-40 + i * 22, 6 + (i % 2) * 14, 27 + (i % 3) * 3)
    for j in range(4):
        o = G.add_mesh(f"pj_awan_gumpal_{i}_{j}", "sphere", r,
                       (j * 2.4 - 3.6, rng.uniform(-0.7, 0.7),
                        rng.uniform(-0.3, 0.3)),
                       (2.8, 1.5, 0.65), material=_m_awan)
    AWAN.append((r, r.location.x))
DAUN_JATUH = []
_m_daun = mat_simple("PJ_DaunJatuh", (0.30, 0.55, 0.18), 0.9)
for i in range(6):
    o = G.add_mesh(f"pj_daun_jatuh_{i}", "sphere", None, (2, 6, 2),
                   (0.018, 0.006, 0.027), material=_m_daun)
    DAUN_JATUH.append(o)
# tetes air jatuh dari paruh (09b) + percik kecil di permukaan
_m_tetes = mat_simple("PJ_TetesParuh", (0.55, 0.80, 0.95), 0.05, 0.25, alpha=0.85)
TETES = G.add_mesh("pj_tetes_paruh", "sphere", None, (4.6, 8.4, 1.2),
                   (0.01, 0.01, 0.015), material=_m_tetes)
TETES.hide_render = True

# bangku kayu teras barat pagar: root Joyo duduk di tepi depan papan
# (3,99; 9,70) hadap 35 derajat ke mangkuk; papan di belakang root,
# sandaran jelas di belakang torso (anti-tembus, pose_duduk 0,42).
BANGKU_POS = (3.99, 9.70)
_bangku = bpy.data.objects.new("pj_bangku_joyo", None)
scene.collection.objects.link(_bangku)
_bangku.location = (*BANGKU_POS, 0)
_bangku.rotation_euler = (0, 0, math.radians(35))
_kayu = mat_simple("PJ_KayuBangku", (0.45, 0.30, 0.17), 0.9)
_kayu_gelap = mat_simple("PJ_KayuBangkuGelap", (0.34, 0.22, 0.12), 0.95)
G.box("pj_bangku_papan", _bangku, (0, 0.28, 0.40), (1.05, 0.42, 0.07), _kayu)
for _sx in (-0.42, 0.42):
    G.box("pj_bangku_kaki", _bangku, (_sx, 0.28, 0.19), (0.09, 0.36, 0.38), _kayu_gelap)
    G.box("pj_bangku_tiang_sandaran", _bangku, (_sx, 0.47, 0.62), (0.07, 0.06, 0.52), _kayu_gelap)
G.box("pj_bangku_sandaran", _bangku, (0, 0.47, 0.78), (1.05, 0.06, 0.30), _kayu)
BANGKU_TOP = 0.435   # permukaan papan dunia (0,40 + 0,07/2)

# ---------- aktor: 27 penduduk, post/jalur anti-tembus ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
AM_BASE = {n: (tuple(o.location), tuple(o.rotation_euler))
           for n, o in AM.items()}

# cache rig: _parts/set_expr gaya_asalmula memindai children_recursive
# tiap panggilan; di scene 12 rb objek itu mendominasi waktu per frame.
PARTS = {n: {c.name.split('.')[0]: c for c in o.children_recursive}
         for n, o in AM.items()}
WAJAH = {}
ANAK_AM = {}
for _n, _o in AM.items():
    _anak = [_o] + list(_o.children_recursive)
    ANAK_AM[_n] = _anak
    WAJAH[_n] = {}
    for _c in _o.children_recursive:
        if _c.name.startswith("wajah_"):
            WAJAH[_n][_c.name.split('.')[0][6:]] = [_c] + list(_c.children_recursive)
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
    # cermin gaya_asalmula.pose_berdiri (cache rig)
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
def _pose_duduk(r, tinggi_dudukan=0.45):
    # cermin gaya_asalmula.pose_duduk (cache rig)
    _pose_berdiri(r); d = _parts(r)
    d["badan"].location = (0, 0.10, tinggi_dudukan + 0.15)
    for grup in ("sarung_grup", "rok_grup"):
        if grup in d:
            d[grup].location = (0, -0.03, 0.08)
            d[grup].rotation_euler = (math.radians(-22), 0, 0)
    d["kaki_kiri"].location = (-0.11, -0.12, tinggi_dudukan + 0.11)
    d["kaki_kanan"].location = (0.11, -0.12, tinggi_dudukan + 0.11)
    d["kaki_kiri"].rotation_euler = (math.radians(-32), 0, 0)
    d["kaki_kanan"].rotation_euler = (math.radians(-32), 0, 0)

def _ancestors(o):
    p = o.parent
    while p:
        yield p; p = p.parent

_WAJAH_SET = {id(o) for grup in WAJAH.values() for lst in grup.values()
              for o in lst}
def tampil(root_obj, on=True):
    for o in ANAK_AM[root_obj.name[3:]]:
        if id(o) in _WAJAH_SET:
            if not on:
                _sembunyi(o, True)
            continue
        _sembunyi(o, not on)

# post tetap (x, y, z, hadap_derajat, duduk_tinggi|None): pola Wiryo
# yang terbukti untuk koridor warung/gerobak/jemuran + utara desa.
POST = {
    "bu_ani": (4.5, 0.8, 0.02, -95, None),         # menyapu depan warung
    "pak_bambang": (3.6, -0.75, 0.47, 160, 0.45),  # duduk kursi warung
    "yati": (4.45, -2.75, 0.02, -120, None),       # antri warung
    "budi": (3.04, -2.44, 0.47, 25, 0.45),         # duduk kursi warung
    "pak_jumadi": (3.35, -7.25, 0.02, -35, None),  # penjual gerobak
    "rina": (2.55, -7.55, 0.02, 35, None),         # anak antri bakso
    "anak_ngaji1": (3.35, -8.7, 0.02, -30, None),
    "anak_ngaji2": (4.05, -9.05, 0.02, -55, None),
    "bu_wulan": (4.15, 3.2, 0.02, -90, None),      # jemuran
    "anak_bima": (-5.6, 11.6, 0.02, 120, None),    # bola
    "anak_sinta": (-4.3, 12.4, 0.02, -130, None),
    "mbah_karto": (-4.6, -16.15, 0.52, 90, 0.72),  # duduk pos ronda
    "wati": (-3.6, -7.0, 0.02, -70, None),
    "rahmat": (-12.0, 3.7, 0.02, 35, None),
    "joko": (-13.0, 7.5, 0.02, 50, None),
    "agus": (0.8, 14.0, 0.02, 180, None),
    "sari": (-8.1, 0.8, 0.02, -25, None),
    "darto": (2.25, -5.9, 0.02, -55, None),
    "bu_rina": (4.1, -16.6, 0.02, -25, None),
    "lastri": (8.2, -16.4, 0.02, -20, None),
    "wiryo": (6.2, -13.0, 0.02, -80, None),
    "lurah": (9.8, 26.2, 0.02, -25, None),
    "haji": (7.0, 35.6, 0.02, -40, None),
}
SEMBUNYI_SELALU = {"kardi", "slamet"}   # kebun sawit / jauh selatan
RAMAI = [n for n in AM if n not in SEMBUNYI_SELALU]

def hanya(aktor):
    for n, r in AM.items():
        tampil(r, n in aktor and n not in SEMBUNYI_SELALU)

# ---------- interpolasi monoton (PCHIP) + jalur (pola Wiryo/sawit) ----------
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
    """Lintasan polyline (x, y, z); pos(s) -> posisi + heading derajat.
    s boleh mundur (kembali menyusuri jalur); heading dibalik pemanggil."""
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

# ---------- shot list 15 beat / 34 shot, bobot timeline 105,0 dtk 2520 frame ----------
# (nama, jenis, cast, kamera loc, target, lens, gerak_kamera, bobot_detik)
RAMAI_SET = set(RAMAI)
SHOTS = []
def shot(nama, jenis, cast, loc, target, lens, gerak_cam, bobot):
    SHOTS.append((nama, jenis, set(cast), loc, target, lens, gerak_cam, bobot))

JOYO, MIRA = "pak_joyo", "bu_mira"
shot("01a_atas_desa_subuh_zoom_joyo", "atas_desa", RAMAI_SET,
     (-3.2, 1.6, 7.8), (4.35, 7.9, 0.5), 36, "zoom_pagar", 4.75)
shot("01b_mangkuk_air_atas_pagar_cu", "joyo_menaruh", {JOYO, "bu_wulan"},
     (6.3, 4.6, 1.6), (4.35, 8.25, 1.0), 50, "dolly_cu", 4.708333)
shot("02a_mira_heran_tunjuk_pagar", "mira_heran", {MIRA, JOYO},
     (6.9, 3.6, 1.7), (4.15, 6.0, 1.0), 46, "dolly_cu", 2.875)
shot("02b_mira_tertawa_buat_siapa", "mira_tertawa_awal", {MIRA},
     (1.8, 4.3, 1.5), (4.0, 5.6, 1.05), 50, "dolly_cu", 2.833333)
shot("03a_mira_tertawa_teras", "mira_tertawa_teras", {MIRA, JOYO},
     (0.9, 3.4, 1.7), (4.1, 6.2, 1.0), 44, "pan_kanan", 3.166667)
shot("03b_joyo_senyum_masuk_rumah", "joyo_masuk", {JOYO, MIRA},
     (1.1, 6.2, 1.8), (4.5, 9.0, 1.0), 44, "ikuti_joyo", 3.125)
shot("04a_mira_curiga_sipit", "mira_curiga", {MIRA},
     (2.2, 4.3, 1.5), (4.0, 5.6, 1.05), 52, "dolly_cu", 3.75)
shot("04b_mira_rencana_awasi", "mira_rencana", {MIRA, "bu_wulan"},
     (2.6, 4.0, 1.6), (4.05, 5.8, 1.02), 48, "orbit_cu", 3.75)
shot("05a_mira_intip_jendela", "mira_intip", {MIRA, JOYO},
     (2.35, 5.0, 1.45), (4.05, 6.35, 1.05), 50, "dolly_cu", 2.416667)
shot("05b_joyo_taruh_mangkuk_lagi_cu", "joyo_menaruh_lagi", {JOYO},
     (6.3, 4.6, 1.6), (4.35, 8.25, 1.0), 50, "dolly_cu", 2.416667)
shot("05c_gang_subuh_mangkuk_pagar", "gang_subuh", {JOYO, MIRA, "bu_wulan", "agus"},
     (-0.4, 1.8, 3.0), (4.35, 7.6, 0.85), 38, "pan_atas", 2.375)
shot("06a_atap_kucing_muncul", "kucing_atap", set(),
     (2.8, 6.6, 2.2), (5.9, 9.2, 2.25), 46, "pan_atap", 2.666667)
shot("06b_kucing_melangkah_pagar", "kucing_pagar", set(),
     (2.6, 6.9, 1.7), (4.7, 9.3, 1.15), 44, "orbit_cu", 2.666667)
shot("06c_kucing_sampai_mangkuk", "kucing_sampai", set(),
     (3.25, 7.15, 1.4), (4.6, 8.55, 1.05), 52, "dolly_cu", 2.666667)
shot("07a_mira_kaget_kucing_minum", "mira_kaget", {MIRA},
     (1.9, 4.95, 1.5), (4.0, 6.4, 1.05), 52, "dolly_cu", 3.291667)
shot("07b_kucing_minum_cu", "kucing_minum", set(),
     (2.75, 6.55, 1.55), (4.6, 8.6, 1.05), 50, "dolly_cu", 3.25)
# kamera 08a/09c WAJIB barat dinding rumah_04 (x=5,9): loc lama
# x5,95/5,9 + orbit ke timur menembus dinding -> frame hitam
# 1259-1300 & 1530-1555 (QA final 21 Des). Loc baru max x5,64/5,62.
shot("08a_kucing_minum_menoleh", "kucing_menoleh", set(),
     (5.40, 6.70, 1.45), (4.6, 8.6, 1.05), 52, "orbit_cu", 3.458333)
shot("08b_anjing_jauh_kucing_tenang", "anjing_jauh", {"bu_ani"},
     (-0.6, 3.2, 2.0), (4.3, 7.9, 1.0), 42, "pan_kanan", 3.416667)
shot("09a_pipit_menunggu_pagar", "pipit_menunggu", set(),
     (2.4, 5.2, 1.55), (4.6, 7.1, 0.95), 44, "orbit_cu", 2.416667)
shot("09b_pipit_bergantian_minum_cu", "pipit_bergantian", set(),
     (3.0, 7.1, 1.55), (4.6, 8.4, 1.08), 52, "orbit_besar", 2.416667)
shot("09c_pipit_berkecipak_orbit", "pipit_kecipak", set(),
     (5.15, 6.70, 1.5), (4.6, 8.4, 1.08), 46, "orbit_besar", 2.375)
shot("10a_mira_sadar_tunjuk", "mira_sadar", {MIRA},
     (1.9, 4.95, 1.5), (4.0, 6.5, 1.02), 50, "dolly_cu", 3.125)
shot("10b_mira_tertawa_paham", "mira_tertawa", {MIRA},
     (1.8, 4.9, 1.5), (4.05, 6.55, 1.0), 48, "dolly_cu", 3.125)
shot("11a_joyo_keluar_piring_kecil", "joyo_piring", {JOYO, MIRA},
     (0.8, 5.4, 1.9), (4.6, 9.1, 1.0), 44, "ikuti_joyo", 3.541667)
shot("11b_kucing_gesek_kepala_tangan", "kucing_gesek", {JOYO, MIRA},
     (1.9, 6.9, 1.6), (4.25, 8.65, 1.0), 46, "dolly_cu", 3.541667)
shot("12a_joyo_bicara_tunjuk_pagar", "joyo_bicara", {JOYO, MIRA},
     (2.15, 7.35, 1.55), (4.05, 8.6, 1.05), 50, "dolly_cu", 2.416667)
shot("12b_mira_dengar_senyum", "mira_dengar", {MIRA, JOYO},
     (1.9, 5.6, 1.55), (4.05, 6.85, 1.02), 50, "dolly_cu", 2.416667)
shot("13a_mira_tertawa_besar", "mira_tertawa_besar", {MIRA, JOYO},
     (1.8, 5.2, 1.55), (4.0, 6.8, 1.02), 48, "dolly_cu", 3.375)
shot("13b_mira_ambil_mangkuk", "mira_ambil", {MIRA, "bu_wulan"},
     (1.2, 3.6, 1.65), (3.9, 5.0, 0.95), 46, "pan_atas", 3.375)
shot("14a_dua_mangkuk_berjajar", "mira_menaruh", {MIRA, JOYO},
     (0.2, 3.4, 2.2), (4.4, 6.9, 0.95), 42, "pan_atas", 4.125)
shot("14b_kucing_pipit_mira_tertawa", "dua_mangkuk", {MIRA, JOYO, "bu_wulan"},
     (0.6, 2.6, 2.2), (4.35, 7.3, 0.95), 44, "pan_atas", 4.083333)
shot("15a_gang_subuh_ramai", "gang_ramai", RAMAI_SET,
     (1.8, -2.8, 3.0), (4.2, 6.8, 0.85), 38, "pan_kanan", 2.375)
shot("15b_kucing_pipit_cahaya_pagi_cu", "kucing_pipit_cu", {JOYO, MIRA},
     (3.3, 7.0, 1.42), (4.6, 8.5, 1.08), 54, "dolly_cu", 2.375)
shot("15c_penutup_atas_gang", "penutup", RAMAI_SET,
     (-2.8, -1.5, 5.2), (4.2, 7.0, 0.8), 36, "zoom_out", 2.333333)

def _bobot_final():
    """bobot_detik timeline.json HANYA bila nama shot-nya cocok dengan
    shot list ini (>= separuh). Timeline Bagian A (cerita kucing Si
    Belang, nama shot lain) tidak boleh diam-diam mengubah durasi."""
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
        hasil.append((nama, jenis, cast, loc, target, lens, gc, f, f + n - 1))
        f += n
    return hasil

TL = {x[0]: (x[7], x[8]) for x in timeline()}
TOTAL_FRAME = timeline()[-1][8]
TOTAL_DETIK = TOTAL_FRAME / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# ---------- lip-sync dialog karakter (aturan Yang Mulia 20 Des
# 2026 20:02 WIB; Wiryo tidak diulang, berlaku Joyo dan seterusnya)
# Narator mengimplementasikan dialog karakter -> mulut karakter itu
# buka-tutup mengikuti kata/amplitudo VO dialognya. Envelope per
# frame (digit 0-9) dihitung dari chunk VO dialog dengan
# gaya_asalmula.envelope_dari_wav (qa/buat_envelope_lipsync.py);
# chunk VO tidak ikut ke repo render publik. Dialog: Bu Mira chunk
# 02/04/07/10/13 (Sulafat), Pak Joyo chunk 12 (Charon). Di luar
# dialog amp=0 (narasi Bodi mulut tertutup); wajah tertawa tidak
# ditimpa (set_lipsync menekan amp saat tertawa/menangis).
LIPSYNC = {
    MIRA: [
        (9.461, "111221000001221468520000014655688630148630000000047985456744354442236998544677420000000365346864235632477410000000000000000000000"),
        (21.478, "0000268631000000000000001234555444555444679986434541000000000134343224654324543353444434476654345422589984100000000000001243222435651000000122223332345456786554200000000000"),
        (44.176, "02587423677763102566555544566422455310002454434556666543100000000257999999987778764100256410034410000000001245455522453114543454443567433553234454310"),
        (64.802, "357764321012333443200000245344410221123357630004541124578863112334320014520000000000257655442135631246567855345443557664312344566665320000000"),
        (82.967, "0000023300111011100000000011000014898877543343223333346641002332233333320135543321111369886534456553111125886555532110000136897778877864454434455320000000"),
    ],
    JOYO: [
        (78.133, "113356886534443234776555565544456888531000000000002566543036752478741000000002577645576655544443557678886421"),
    ],
}
def amp_lipsync(nama, tg):
    """Amplitudo VO dialog aktor pada detik absolut tg (0 di luar
    chunk dialognya). Indeks frame dari mulai_beat timeline.json,
    sama persis penempatan chunk di mix_bersih.wav."""
    for mulai, digit in LIPSYNC.get(nama, ()):
        i = int((tg - mulai) * FPS)
        if 0 <= i < len(digit):
            return int(digit[i]) / 9.0
    return 0.0

# ---------- perjalanan absolut kontinu antar-shot ----------
# Joyo: teras timur -> keliling ujung utara pagar (celah y>10, semak
# PJ di (4,95;10,55) dihindari x<=4,0) -> barat pagar menaruh
# mangkuk -> mundur ke bangku duduk -> selatan bicara -> penutup.
JALUR_JOYO = Jalur([(5.30, 9.30, 0.02), (5.15, 10.50, 0.02),
                    (4.00, 10.50, 0.02), (3.98, 8.60, 0.02),
                    (4.02, 8.05, 0.02)])
_S_BANGKU = JALUR_JOYO.cum[2] + 0.80    # (3,99; 9,70) tepi bangku
_S_BICARA = JALUR_JOYO.cum[2] + 1.75    # y~8,75
_S_PENUTUP_J = JALUR_JOYO.cum[2] + 1.60  # y~8,90
_s_joyo = pchip([
    (T("01a_atas_desa_subuh_zoom_joyo"), 0.0),
    (T("01a_atas_desa_subuh_zoom_joyo", 0.55), JALUR_JOYO.cum[2]),
    (T("01b_mangkuk_air_atas_pagar_cu", 0.30), JALUR_JOYO.cum[4]),
    (T("03b_joyo_senyum_masuk_rumah", 0.15), JALUR_JOYO.cum[4]),
    (T("03b_joyo_senyum_masuk_rumah", 0.95), 0.0),
    (T("05a_mira_intip_jendela", 0.10), JALUR_JOYO.cum[2]),
    (T("05b_joyo_taruh_mangkuk_lagi_cu", 0.35), JALUR_JOYO.cum[4]),
    (T("05c_gang_subuh_mangkuk_pagar", 0.20), JALUR_JOYO.cum[4]),
    (T("05c_gang_subuh_mangkuk_pagar", 0.95), JALUR_JOYO.cum[1]),
    (T("10b_mira_tertawa_paham"), 0.0),
    (T("11a_joyo_keluar_piring_kecil", 0.80), _S_BICARA),
    (T("13b_mira_ambil_mangkuk", 0.60), _S_BICARA),
    (T("14a_dua_mangkuk_berjajar", 0.45), _S_PENUTUP_J),
    (T("15c_penutup_atas_gang", 1), _S_PENUTUP_J),
])
# Mira: mengintip pagarnya -> selatan berbisik di jemuran -> utara
# tertawa/bicara -> selatan mengambil mangkuk merah -> menaruh di
# pagarnya -> mundur penutup. x<=4,05: kepala+jilbab tidak menembus
# pagar x4,6 / tiang mangkuk.
JALUR_MIRA = Jalur([(3.80, 3.90, 0.02), (3.70, 4.55, 0.02),
                    (4.02, 5.65, 0.02), (3.95, 6.55, 0.02),
                    (3.92, 6.95, 0.02)])
_S_INTIP = JALUR_MIRA.cum[2] - 0.10
_S_PENUTUP_M = JALUR_MIRA.cum[2] - 0.62   # y~5,05
_s_mira = pchip([
    (T("01a_atas_desa_subuh_zoom_joyo"), _S_INTIP),
    (T("04b_mira_rencana_awasi", 0.60), _S_INTIP),
    (T("05a_mira_intip_jendela", 0.35), JALUR_MIRA.cum[3] - 0.20),
    (T("07a_mira_kaget_kucing_minum", 0.30), JALUR_MIRA.cum[3]),
    (T("10b_mira_tertawa_paham", 0.60), JALUR_MIRA.cum[3]),
    (T("12b_mira_dengar_senyum", 0.35), JALUR_MIRA.cum[4]),
    (T("13a_mira_tertawa_besar", 0.70), JALUR_MIRA.cum[4]),
    (T("13b_mira_ambil_mangkuk", 0.25), JALUR_MIRA.cum[1]),
    (T("14a_dua_mangkuk_berjajar", 0.30), JALUR_MIRA.cum[2]),
    (T("14b_kucing_pipit_mira_tertawa", 0.55), JALUR_MIRA.cum[2]),
    (T("15a_gang_subuh_ramai", 0.45), _S_PENUTUP_M),
    (T("15c_penutup_atas_gang", 1), _S_PENUTUP_M),
])
PERJALANAN = {JOYO: (JALUR_JOYO, _s_joyo), MIRA: (JALUR_MIRA, _s_mira)}
DUDUK_JOYO = set()  # naskah: Joyo berdiri/masuk rumah; duduk benar di post warung/pos ronda

def _turunan(f, tg):
    return (f(tg + 0.05) - f(tg - 0.05)) / 0.1

# ---------- manusia: jalan santai kontinu, fase dari jarak ----------
def manusia_pose(r, s, v, tg):
    """Pose dasar berdiri/jalan; gestur pose-to-pose ditimpa gerak().
    Cadence v/stride 0,34 m (~1 langkah/dtk), lengan berayun
    berlawanan kaki dari pivot bahu menyatu, diam pun napas hidup."""
    _pose_berdiri(r); d = _parts(r)
    amp = min(1.0, abs(v) / 0.34)
    if amp > 0.03:
        ph = math.pi * s / 0.34
        fase, kos = math.sin(ph), math.cos(ph)
        d["kaki_kiri"].rotation_euler = (math.radians(30 * fase * amp), 0, 0)
        d["kaki_kanan"].rotation_euler = (math.radians(-30 * fase * amp), 0, 0)
        d["lengan_kiri"].rotation_euler = (math.radians(-26 * fase * amp),
                                           math.radians(11), 0)
        d["lengan_kanan"].rotation_euler = (math.radians(26 * fase * amp),
                                            math.radians(-11), 0)
        d["badan"].location = (0, 0, 0.55 + (0.028 * abs(kos) - 0.010) * amp)
        d["badan"].rotation_euler = (math.radians(6 * amp), 0,
                                     math.radians(3.5 * fase * amp))
        d["kepala"].rotation_euler = (
            math.radians(-3 * amp + 3 * math.sin(ph - 0.7) * amp), 0,
            math.radians(-4.5 * fase * amp))
    else:
        napas = math.sin(tg * 2 * math.pi * 0.28)
        d["badan"].location = (0, 0, 0.55 + 0.008 * napas)
        d["badan"].scale = (1 + 0.012 * napas, 1 + 0.012 * napas,
                            1 - 0.010 * napas)
        d["badan"].rotation_euler = (0, 0, math.radians(1.6 * math.sin(tg * 0.9)))
        d["kepala"].rotation_euler = (
            math.radians(2.5 * math.sin(tg * 0.7 + 1.0)), 0,
            math.radians(4.0 * math.sin(tg * 0.55)))
        ayun = math.sin(tg * 2 * math.pi * 0.28 + 0.6)
        d["lengan_kiri"].rotation_euler = (math.radians(5 * ayun),
                                           math.radians(12), 0)
        d["lengan_kanan"].rotation_euler = (math.radians(-5 * ayun),
                                            math.radians(-12), 0)
    return amp

# arah hadap diam per jenis (derajat; 0=selatan, 90=timur ke pagar,
# -90=barat ke jalan/kamera). Jalan: hadap mengikuti jalur.
HADAP = {
    "atas_desa": {JOYO: 55, MIRA: 40},
    "joyo_menaruh": {JOYO: 80},
    "mira_heran": {MIRA: 38, JOYO: 65},
    "mira_tertawa_awal": {MIRA: -35},
    "mira_tertawa_teras": {MIRA: -25, JOYO: 55},
    "joyo_masuk": {JOYO: 55, MIRA: 20},
    "mira_curiga": {MIRA: -35},
    "mira_rencana": {MIRA: -20},
    "mira_intip": {MIRA: 30, JOYO: 55},
    "joyo_menaruh_lagi": {JOYO: 80},
    "gang_subuh": {JOYO: 55, MIRA: 25},
    "kucing_atap": {MIRA: 25},
    "kucing_pagar": {MIRA: 25},
    "kucing_sampai": {MIRA: 25},
    "mira_kaget": {MIRA: -40},
    "kucing_minum": {MIRA: 25},
    "kucing_menoleh": {MIRA: 25},
    "anjing_jauh": {MIRA: 25},
    "pipit_menunggu": {MIRA: 25},
    "pipit_bergantian": {MIRA: 25},
    "pipit_kecipak": {MIRA: 25},
    "mira_sadar": {MIRA: -40},
    "mira_tertawa": {MIRA: -45},
    "joyo_piring": {JOYO: 55, MIRA: 20},
    "kucing_gesek": {JOYO: -20, MIRA: 20},
    "joyo_bicara": {JOYO: -15, MIRA: 15},
    "mira_dengar": {MIRA: -20, JOYO: 30},
    "mira_tertawa_besar": {MIRA: -35, JOYO: 30},
    "mira_ambil": {MIRA: -20},
    "mira_menaruh": {MIRA: 80, JOYO: 30},
    "dua_mangkuk": {JOYO: -45, MIRA: -45},
    "gang_ramai": {JOYO: -55, MIRA: -55},
    "kucing_pipit_cu": {JOYO: 35, MIRA: 20},
    "penutup": {JOYO: -65, MIRA: -65},
}

def manusia_update(tg, jenis):
    for n, r in AM.items():
        if n in PERJALANAN:
            jalur, fs = PERJALANAN[n]
            s, v = fs(tg), _turunan(fs, tg)
            (x, y, z), heading = jalur.pos(s)
            r.location = (x, y, z)
            manusia_pose(r, s, v, tg + _fase(n) * 7)
            if n == JOYO and jenis in DUDUK_JOYO and abs(v) <= 0.08:
                # duduk benar di bangku: root di tepi depan papan,
                # hadap mangkuk; celana ikut pivot kaki
                r.location = (*BANGKU_POS, 0.02)
                r.rotation_euler = (0, 0, math.radians(35))
                _pose_duduk(r, BANGKU_TOP - 0.02)
            elif v > 0.05:
                r.rotation_euler = (0, 0, math.radians(heading))
            elif v < -0.05:   # mundur menyusuri jalur: hadap dibalik
                r.rotation_euler = (0, 0, math.radians(heading + 180))
            else:
                r.rotation_euler = (0, 0, math.radians(
                    HADAP.get(jenis, {}).get(n, 40)))
        elif n in POST:
            x, y, z, hadap, duduk = POST[n]
            r.location = (x, y, z)
            r.rotation_euler = (0, 0, math.radians(hadap))
            manusia_pose(r, 0.0, 0.0, tg + _fase(n) * 4.07)
            if duduk:
                _pose_duduk(r, duduk)
        else:   # kardi/slamet tersembunyi: parkir di posisi blend
            r.location, r.rotation_euler = AM_BASE[n]
            manusia_pose(r, 0.0, 0.0, tg)

# ---------- pose-to-pose: pose kunci tahan lalu pindah tegas ----------
TRANSISI = 0.14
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

def terapkan_pose(r, seq, t, tg, bob=0.0):
    a, b, k = _pose_at(seq, t)
    expr = b[0] if k >= 0.5 else a[0]      # swap ekspresi 1 frame
    _set_expr(r, expr)
    d = _parts(r)
    for sisi, idx in (("lengan_kiri", 1), ("lengan_kanan", 2)):
        x = a[idx][0] + (b[idx][0] - a[idx][0]) * k
        y = a[idx][1] + (b[idx][1] - a[idx][1]) * k
        d[sisi].rotation_euler = (math.radians(x), math.radians(y), 0)
    tunduk = a[3][0] + (b[3][0] - a[3][0]) * k
    miring = a[3][1] + (b[3][1] - a[3][1]) * k
    d["kepala"].rotation_euler = (
        math.radians(tunduk + 1.1 * math.sin(tg * 1.7)),
        0, math.radians(miring + 1.3 * math.sin(tg * 0.9 + 1.0)))
    condong = a[4] + (b[4] - a[4]) * k
    d["badan"].rotation_euler.x = math.radians(condong)
    if bob:   # tertawa: perut bergoyang + badan memantul kecil
        g = math.sin(tg * 2 * math.pi * 2.6)
        d["badan"].scale = (1 + 0.045 * bob + 0.025 * g * bob,
                            1 + 0.045 * bob + 0.025 * g * bob,
                            1 - 0.035 * bob - 0.02 * g * bob)
        d["badan"].location.z += abs(g) * 0.016 * bob

# kosakata pose: (ekspresi, lengan_kiri(x,y), lengan_kanan(x,y),
# kepala(tunduk,miring), condong) derajat; x negatif = angkat depan
P_DIAM = ("senyum", (-8, 12), (-8, -12), (2, 4), 2)
P_NETRAL = ("netral", (-8, 12), (-8, -12), (3, -5), 2)
P_BAWA = ("senyum", (-72, 22), (-72, -22), (12, 0), 10)
P_TARUH = ("senyum", (-84, 16), (-92, -14), (16, -6), 14)
P_TARUH2 = ("senyum", (-70, 20), (-78, -18), (13, 5), 11)
P_TANGAN_MULUT = ("kaget", (-30, 30), (-128, -22), (-6, -10), 4)
P_TANGAN_PIPI = ("kaget", (-52, 30), (-95, -32), (6, 13), 7)
P_GARUK = ("kaget", (-25, 25), (-168, -42), (8, -12), 5)
P_BAHU = ("netral", (-28, 58), (-28, -58), (2, -8), 2)
P_TUNJUK = ("kaget", (-20, 18), (-108, -10), (-4, -8), 7)
P_TUNJUK_SENYUM = ("senyum", (-20, 18), (-108, -10), (-8, -6), 5)
P_TANGAN_DADA = ("senyum", (-58, 32), (-58, -32), (6, 8), 4)
P_HARU = ("senyum", (-52, 30), (-40, -28), (9, 10), 5)
P_TERTAWA = ("tertawa", (-20, 125), (-20, -125), (-13, 7), -3)
P_ANGKAT_DUA = ("senyum", (-16, 128), (-16, -128), (-10, 6), 2)
P_BERBISIK_KIRI = ("kaget", (-118, 38), (-35, -25), (6, 18), 10)
P_BERBISIK_KANAN = ("kaget", (-35, 25), (-118, -38), (6, -18), 10)
P_BICARA = ("senyum", (-30, 22), (-62, -20), (4, -7), 6)
P_BICARA2 = ("senyum", (-58, 26), (-28, -24), (7, 7), 6)
P_LAMBAI = ("senyum", (-18, 16), (-152, -18), (-6, 6), 2)
P_LAMBAI2 = ("senyum", (-18, 16), (-132, -52), (-4, -4), 2)
P_SAPU_A = ("senyum", (-48, 18), (-30, -14), (16, 6), 12)
P_SAPU_B = ("senyum", (-28, 14), (-50, -18), (16, -6), 12)
P_JEMUR_A = ("senyum", (-132, 24), (-70, -20), (-12, 6), 2)
P_JEMUR_B = ("senyum", (-70, 20), (-132, -24), (-12, -6), 2)
P_LAYANI_A = ("senyum", (-66, 16), (-40, -16), (10, 5), 8)
P_LAYANI_B = ("senyum", (-40, 16), (-78, -12), (6, -6), 8)
P_TENDANG = ("tertawa", (-30, 55), (-30, -55), (4, 8), 6)
P_ANGKAT_SATU = ("senyum", (-18, 16), (-152, -18), (-10, -8), 3)
P_PIRING = ("senyum", (-66, 24), (-30, -16), (10, -5), 8)
P_GESEK = ("senyum", (-88, 10), (-20, -14), (12, 12), 12)
P_ANGGUK = ("senyum", (-30, 22), (-30, -22), (16, 0), 6)

SEQ = {
    "atas_desa": {JOYO: [(0.9, P_BAWA), (0.85, P_BAWA)],
                  MIRA: [(0.9, P_TANGAN_PIPI), (0.85, P_DIAM)]},
    "joyo_menaruh": {JOYO: [(0.85, P_BAWA), (0.95, P_TARUH),
                            (0.8, P_TARUH2), (0.85, P_TANGAN_DADA)]},
    "mira_heran": {MIRA: [(0.6, P_NETRAL), (0.8, P_TUNJUK),
                          (0.75, P_TANGAN_PIPI)],
                   JOYO: [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)]},
    "mira_tertawa_awal": {MIRA: [(0.8, P_TERTAWA), (0.45, P_ANGKAT_DUA),
                                 (0.95, P_TERTAWA)]},
    "mira_tertawa_teras": {MIRA: [(0.85, P_TERTAWA), (0.75, P_TUNJUK_SENYUM)],
                           JOYO: [(0.9, P_DIAM), (0.85, P_ANGGUK)]},
    "joyo_masuk": {JOYO: [(0.9, P_ANGGUK), (0.85, P_DIAM)],
                   MIRA: [(0.85, P_TANGAN_PIPI), (0.8, P_DIAM)]},
    "mira_curiga": {MIRA: [(0.8, P_GARUK), (0.75, P_BAHU),
                           (0.85, P_TANGAN_PIPI)]},
    "mira_rencana": {MIRA: [(0.75, P_BERBISIK_KANAN), (0.8, P_TUNJUK_SENYUM),
                            (0.75, P_BERBISIK_KIRI)],
                     "bu_wulan": [(0.8, P_JEMUR_A), (0.8, P_JEMUR_B)]},
    "mira_intip": {MIRA: [(0.95, P_TANGAN_PIPI), (0.8, P_TANGAN_MULUT)],
                   JOYO: [(0.9, P_BAWA), (0.85, P_BAWA)]},
    "joyo_menaruh_lagi": {JOYO: [(0.8, P_BAWA), (0.95, P_TARUH),
                                 (0.85, P_TANGAN_DADA)]},
    "gang_subuh": {JOYO: [(0.9, P_DIAM), (0.85, P_ANGGUK)],
                   MIRA: [(0.85, P_TANGAN_PIPI), (0.8, P_DIAM)]},
    "mira_kaget": {MIRA: [(0.7, P_NETRAL), (0.9, P_TANGAN_MULUT),
                          (0.8, P_TUNJUK)]},
    "mira_sadar": {MIRA: [(0.75, P_TANGAN_MULUT), (0.85, P_TUNJUK),
                          (0.9, P_TUNJUK_SENYUM)]},
    "mira_tertawa": {MIRA: [(0.8, P_TERTAWA), (0.45, P_ANGKAT_DUA),
                            (0.95, P_TERTAWA)]},
    "joyo_piring": {JOYO: [(0.9, P_PIRING), (0.85, P_PIRING)],
                    MIRA: [(0.85, P_TANGAN_DADA), (0.8, P_DIAM)]},
    "kucing_gesek": {JOYO: [(0.95, P_GESEK), (0.9, P_HARU),
                            (0.95, P_GESEK)],
                     MIRA: [(0.85, P_TANGAN_DADA), (0.8, P_DIAM)]},
    "joyo_bicara": {JOYO: [(0.85, P_BICARA), (0.8, P_TUNJUK_SENYUM),
                           (0.85, P_BICARA2)],
                    MIRA: [(0.85, P_TANGAN_DADA), (0.8, P_DIAM)]},
    "mira_dengar": {MIRA: [(0.9, P_TANGAN_DADA), (0.85, P_ANGGUK)],
                    JOYO: [(0.9, P_DIAM), (0.85, P_HARU)]},
    "mira_tertawa_besar": {MIRA: [(0.8, P_TERTAWA), (0.45, P_ANGKAT_DUA),
                                  (0.95, P_TERTAWA)],
                           JOYO: [(0.9, P_TANGAN_DADA), (0.85, P_HARU)]},
    "mira_ambil": {MIRA: [(0.9, P_BAWA), (0.85, P_BAWA)]},
    "mira_menaruh": {MIRA: [(0.85, P_BAWA), (0.95, P_TARUH),
                            (0.8, P_TARUH2), (0.85, P_TERTAWA)],
                     JOYO: [(0.9, P_ANGGUK), (0.85, P_TANGAN_DADA)]},
    "dua_mangkuk": {JOYO: [(0.9, P_ANGGUK), (0.85, P_TANGAN_DADA)],
                    MIRA: [(0.85, P_TERTAWA), (0.75, P_LAMBAI)]},
    "gang_ramai": {JOYO: [(0.9, P_LAMBAI), (0.7, P_LAMBAI2)],
                   MIRA: [(0.9, P_LAMBAI), (0.7, P_LAMBAI2)]},
    "kucing_pipit_cu": {JOYO: [(0.95, P_HARU), (0.9, P_DIAM)],
                        MIRA: [(0.9, P_TANGAN_DADA), (0.85, P_DIAM)]},
    "penutup": {JOYO: [(0.9, P_LAMBAI), (0.7, P_LAMBAI2), (0.95, P_DIAM)],
                MIRA: [(0.9, P_LAMBAI), (0.7, P_LAMBAI2), (0.95, P_DIAM)]},
}
SEQ_AMBIENT = {
    "bu_ani": [(0.65, P_SAPU_A), (0.65, P_SAPU_B)],
    "pak_bambang": [(0.8, P_BICARA), (0.75, P_TERTAWA), (0.8, P_BICARA2)],
    "budi": [(0.8, P_BICARA2), (0.75, P_TANGAN_DADA), (0.8, P_BICARA)],
    "yati": [(0.8, P_TANGAN_DADA), (0.75, P_BICARA), (0.8, P_DIAM)],
    "pak_jumadi": [(0.7, P_LAYANI_A), (0.7, P_LAYANI_B), (0.75, P_BICARA)],
    "rina": [(0.75, P_ANGKAT_SATU), (0.8, P_TANGAN_DADA), (0.7, P_TERTAWA)],
    "anak_ngaji1": [(0.8, P_BICARA), (0.75, P_TERTAWA)],
    "anak_ngaji2": [(0.8, P_TERTAWA), (0.8, P_BICARA2)],
    "bu_wulan": [(0.8, P_JEMUR_A), (0.8, P_JEMUR_B)],
    "anak_bima": [(0.7, P_TENDANG), (0.8, P_ANGKAT_DUA), (0.75, P_TERTAWA)],
    "anak_sinta": [(0.8, P_TERTAWA), (0.7, P_TENDANG), (0.8, P_ANGKAT_SATU)],
    "mbah_karto": [(0.9, P_DIAM), (0.85, P_BICARA), (0.9, P_HARU)],
    "wati": [(0.85, P_TANGAN_DADA), (0.8, P_BICARA)],
    "rahmat": [(0.9, P_DIAM), (0.85, P_BICARA)],
    "joko": [(0.8, P_ANGKAT_SATU), (0.85, P_TERTAWA)],
    "agus": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
    "sari": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
    "darto": [(0.85, P_DIAM), (0.8, P_BICARA2)],
    "bu_rina": [(0.85, P_DIAM), (0.8, P_BICARA)],
    "lastri": [(0.85, P_DIAM), (0.8, P_TANGAN_DADA)],
    "wiryo": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
    "lurah": [(0.9, P_BICARA), (0.9, P_DIAM)],
    "haji": [(0.95, P_TANGAN_DADA), (0.9, P_DIAM)],
    JOYO: [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
    MIRA: [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
}
BOB_JENIS = {"mira_tertawa": {MIRA: 1.0},
             "mira_tertawa_awal": {MIRA: 1.0},
             "mira_tertawa_teras": {MIRA: 0.8},
             "mira_tertawa_besar": {MIRA: 1.0},
             "mira_menaruh": {MIRA: 0.6},
             "dua_mangkuk": {MIRA: 0.8}}
# membawa mangkuk: lengan pose tahan dipertahankan walau sedang jalan
BAWA = {("atas_desa", JOYO), ("joyo_menaruh", JOYO),
        ("mira_intip", JOYO), ("joyo_menaruh_lagi", JOYO),
        ("joyo_piring", JOYO), ("mira_ambil", MIRA),
        ("mira_menaruh", MIRA)}

def gerak(jenis, t, u, nama, tg, cast):
    seqs = SEQ.get(jenis, {})
    for n in cast:
        if n in SEMBUNYI_SELALU or n not in AM:
            continue
        r = AM[n]
        v = abs(_turunan(PERJALANAN[n][1], tg)) if n in PERJALANAN else 0.0
        if n in seqs:
            seq = seqs[n]
            if v > 0.08 and (jenis, n) not in BAWA:
                a, b, k = _pose_at(seq, t)
                _set_expr(r, b[0] if k >= 0.5 else a[0])
                d = _parts(r)
                tunduk = a[3][0] + (b[3][0] - a[3][0]) * k
                miring = a[3][1] + (b[3][1] - a[3][1]) * k
                d["kepala"].rotation_euler = (math.radians(tunduk), 0,
                                              math.radians(miring))
            else:
                terapkan_pose(r, seq, t, tg,
                              BOB_JENIS.get(jenis, {}).get(n, 0.0))
        elif n in SEQ_AMBIENT:
            offset = _fase(n) * 4.03
            bob = 0.8 if n in ("pak_bambang", "anak_sinta", "anak_bima") else 0.0
            terapkan_pose(r, SEQ_AMBIENT[n], tg + offset, tg, bob)
    for o in GIGI:   # tertawa tanpa gigi, selalu
        _sembunyi(o, True)

# ---------- mangkuk: dibawa -> ditaruh; air/riak hidup ----------
# grup mangkuk = anak root PJ_mangkuk_* selain tiang/dudukan/paku
def _grup_mangkuk(nama_root):
    root = bpy.data.objects.get(nama_root)
    grup = []
    for o in root.children:
        dasar = o.name.split('.')[0]
        if dasar.endswith(("_tiang", "_dudukan", "_paku")):
            continue
        grup.append((o, tuple(o.location), tuple(o.rotation_euler),
                     tuple(o.scale)))
    return root, grup
MANGKUK = {JOYO: _grup_mangkuk("PJ_mangkuk_joyo"),
           MIRA: _grup_mangkuk("PJ_mangkuk_mira")}

def _arah_hadap(r):
    th = r.rotation_euler.z
    return Vector((math.sin(th), -math.cos(th), 0))

def mangkuk_update(tg, jenis, u):
    for pemilik, (root, grup) in MANGKUK.items():
        r = AM[pemilik]
        if pemilik == JOYO:
            # subuh pertama: dibawa 01a, ditaruh 01b; subuh kedua:
            # dibawa lagi 05a, ditaruh lagi 05b; sesudahnya di pagar
            if tg < T("01b_mangkuk_air_atas_pagar_cu"):
                k_taruh = 0.0
            elif jenis == "joyo_menaruh":
                k_taruh = _ss((u - 0.20) / 0.5)
            elif tg < T("05a_mira_intip_jendela"):
                k_taruh = 1.0
            elif tg < T("05b_joyo_taruh_mangkuk_lagi_cu"):
                k_taruh = 0.0
            elif jenis == "joyo_menaruh_lagi":
                k_taruh = _ss((u - 0.20) / 0.5)
            else:
                k_taruh = 1.0
            tampil_mangkuk = True
        else:
            # mangkuk merah muncul di tangan Mira mulai 13a (diambil
            # di luar frame), ditaruh selama 14a (u 0,25..0,75)
            if tg < T("13b_mira_ambil_mangkuk"):
                k_taruh, tampil_mangkuk = 0.0, False
            elif tg < T("14a_dua_mangkuk_berjajar"):
                k_taruh, tampil_mangkuk = 0.0, True
            elif jenis == "mira_menaruh":
                k_taruh, tampil_mangkuk = _ss((u - 0.25) / 0.5), True
            else:
                k_taruh, tampil_mangkuk = 1.0, True
        # posisi bawa: di depan dada, bibir setinggi tangan terangkat
        bawa = Vector(r.location) + _arah_hadap(r) * 0.52
        bawa.z = 0.80 + 0.012 * math.sin(tg * 5.2)   # langkah hati-hati
        delta = (bawa - Vector(root.location)) * (1.0 - k_taruh)
        delta.z += math.sin(k_taruh * math.pi) * 0.05   # lengkung taruh
        goyang = (1.0 - k_taruh) * 0.05 + (0.03 if k_taruh < 1.0 else 0.0)
        for o, loc0, rot0, scale0 in grup:
            _sembunyi(o, not tampil_mangkuk)
            o.location = (loc0[0] + delta.x, loc0[1] + delta.y,
                          loc0[2] + delta.z)
            dasar = o.name.split('.')[0]
            if dasar.endswith("_air"):
                o.rotation_euler = (rot0[0] + goyang * math.sin(tg * 4.1),
                                    rot0[1] + goyang * math.cos(tg * 3.6),
                                    rot0[2])
                o.location.z += 0.004 * math.sin(tg * 2.3 + delta.x)
            elif dasar.endswith("_riak"):
                # riak tak beraturan membesar-mengecil + berputar pelan
                fase = _fase(o.name) * 6.28
                s = 1.0 + 0.35 * math.sin(tg * 1.9 + fase)
                o.scale = (scale0[0] * s, scale0[1] * s, scale0[2])
                o.rotation_euler = (rot0[0], rot0[1], rot0[2] + tg * 0.25)
            else:
                o.rotation_euler = rot0
                o.scale = scale0

# ---------- burung PJ: stasiun bibir/rel, minum bergantian ----------
# rig still: badan/kepala/paruh/mata/sayap/ekor/kaki anak root.
# Kepala grup digeser waspada<->minum; sayap kepak saat lompat/terbang
# pendek antar-stasiun; kaki tetap mencengkeram (pincang: satu kaki
# terangkat dari rig aslinya, sayap kanan turun lemas).
BURUNG_BASE = {}
for _n in ("PJ_burung_pipit", "PJ_burung_kutilang", "PJ_burung_ciblek",
           "PJ_burung_madu", "PJ_burung_tua_pincang",
           "PJ_burung_mira1", "PJ_burung_mira2"):
    _o = bpy.data.objects.get(_n)
    BURUNG_BASE[_n] = {
        "root": _o, "skala": tuple(_o.scale),
        "anak": [(c, tuple(c.location), tuple(c.rotation_euler))
                 for c in _o.children],
        "minum_awal": _n in ("PJ_burung_pipit", "PJ_burung_kutilang",
                             "PJ_burung_mira1"),
    }
KEPALA_MINUM = Vector((0, -0.115, 0.085))
KEPALA_WASPADA = Vector((0, -0.085, 0.185))
PUSAT = {JOYO: Vector((4.6, 8.4, 1.115)), MIRA: Vector((4.6, 6.0, 1.115))}

def _rim(pemilik, sudut_deg):
    a = math.radians(sudut_deg)
    p = PUSAT[pemilik] + Vector((0.205 * math.cos(a), 0.205 * math.sin(a), 0))
    # hadap ke tengah mangkuk: face lokal -Y -> arah -radial
    rotz = math.degrees(math.atan2(-math.cos(a), math.sin(a)))
    return (p.x, p.y, p.z, rotz)
def _rel(x, y, rotz):
    return (x, y, 0.79, rotz)   # kaki di rel atas pagar z0,75+0,04

# kunci stasiun: (waktu, stasiun|None=sembunyi); antar-kunci diinter-
# polasi dengan lengkung lompat + kepak sayap bila stasiun berubah.
def _kunci_burung():
    t = T
    sembunyi = [(t("01a_atas_desa_subuh_zoom_joyo"), None),
                (t("15c_penutup_atas_gang", 1), None)]
    return {
        "PJ_burung_pipit": [
            (t("01a_atas_desa_subuh_zoom_joyo"), None),
            (t("09a_pipit_menunggu_pagar", 0.02), _rel(4.6, 7.0, 180)),
            (t("09a_pipit_menunggu_pagar", 0.55), _rel(4.6, 7.0, 180)),
            (t("09b_pipit_bergantian_minum_cu", 0.30), _rim(JOYO, 50)),
            (t("09c_pipit_berkecipak_orbit", 0.15), _rim(JOYO, 50)),
            (t("09c_pipit_berkecipak_orbit", 0.55), _rim(JOYO, 15)),
            (t("13b_mira_ambil_mangkuk", 0.35), _rim(JOYO, 15)),
            (t("14a_dua_mangkuk_berjajar", 0.10), _rim(MIRA, 45)),
            (t("15a_gang_subuh_ramai", 0.55), _rim(MIRA, 45)),
            (t("15b_kucing_pipit_cahaya_pagi_cu", 0.30), _rim(JOYO, 235)),
            (t("15c_penutup_atas_gang", 1), _rim(JOYO, 235)),
        ],
        "PJ_burung_kutilang": [
            (t("01a_atas_desa_subuh_zoom_joyo"), None),
            (t("09a_pipit_menunggu_pagar", 0.02), _rel(4.6, 6.55, 180)),
            (t("09a_pipit_menunggu_pagar", 0.55), _rel(4.6, 6.55, 180)),
            (t("09b_pipit_bergantian_minum_cu", 0.30), _rim(JOYO, 140)),
            (t("09c_pipit_berkecipak_orbit", 0.15), _rim(JOYO, 140)),
            (t("09c_pipit_berkecipak_orbit", 0.55), _rim(JOYO, 95)),
            (t("14a_dua_mangkuk_berjajar", 0.35), _rim(JOYO, 95)),
            (t("14b_kucing_pipit_mira_tertawa", 0.25), _rim(MIRA, 135)),
            (t("15c_penutup_atas_gang", 1), _rim(MIRA, 135)),
        ],
        "PJ_burung_ciblek": [
            (t("01a_atas_desa_subuh_zoom_joyo"), None),
            (t("09a_pipit_menunggu_pagar", 0.02), _rel(4.6, 5.35, 0)),
            (t("09a_pipit_menunggu_pagar", 0.55), _rel(4.6, 5.35, 0)),
            (t("09b_pipit_bergantian_minum_cu", 0.30), _rim(JOYO, 235)),
            (t("14a_dua_mangkuk_berjajar", 0.05), _rim(JOYO, 235)),
            (t("14a_dua_mangkuk_berjajar", 0.80), _rim(MIRA, 225)),
            (t("15c_penutup_atas_gang", 1), _rim(MIRA, 225)),
        ],
        "PJ_burung_madu": [
            (t("01a_atas_desa_subuh_zoom_joyo"), None),
            (t("09c_pipit_berkecipak_orbit", 0.02), _rel(4.6, 7.55, 180)),
            (t("09c_pipit_berkecipak_orbit", 0.45), _rim(JOYO, 285)),
            (t("13b_mira_ambil_mangkuk", 0.60), _rim(JOYO, 285)),
            (t("14b_kucing_pipit_mira_tertawa", 0.25), _rel(4.6, 7.55, 180)),
            (t("15c_penutup_atas_gang", 1), _rel(4.6, 7.55, 180)),
        ],
        "PJ_burung_tua_pincang": sembunyi,
        "PJ_burung_mira1": sembunyi,
        "PJ_burung_mira2": sembunyi,
    }
KUNCI_BURUNG = _kunci_burung()
# jendela minum bergantian (paruh depan saat gilirannya)
JENDELA_MINUM = {
    "PJ_burung_pipit": [(T("09b_pipit_bergantian_minum_cu", 0.30),
                         T("09c_pipit_berkecipak_orbit", 0.20)),
                        (T("14b_kucing_pipit_mira_tertawa", 0.30),
                         T("15a_gang_subuh_ramai", 0.60)),
                        (T("15b_kucing_pipit_cahaya_pagi_cu", 0.35),
                         TOTAL_DETIK)],
    "PJ_burung_kutilang": [(T("09c_pipit_berkecipak_orbit", 0.55),
                            T("10b_mira_tertawa_paham", 0.30)),
                           (T("14b_kucing_pipit_mira_tertawa", 0.55),
                            TOTAL_DETIK)],
    "PJ_burung_ciblek": [(T("09b_pipit_bergantian_minum_cu", 0.55),
                          T("10a_mira_sadar_tunjuk", 0.30)),
                         (T("14b_kucing_pipit_mira_tertawa", 0.40),
                          TOTAL_DETIK)],
    "PJ_burung_madu": [(T("09c_pipit_berkecipak_orbit", 0.45),
                        T("10b_mira_tertawa_paham", 0.30))],
}

def _pose_scalar(seq, t):
    total = sum(p[0] for p in seq) + TRANSISI * len(seq)
    tt = t % total
    for i, (tahan, nilai) in enumerate(seq):
        if tt < tahan:
            return nilai
        tt -= tahan
        if tt < TRANSISI:
            return nilai + (seq[(i + 1) % len(seq)][1] - nilai) * _ss(tt / TRANSISI)
        tt -= TRANSISI
    return seq[0][1]

def _stasiun_burung(nama, tg):
    kunci = KUNCI_BURUNG[nama]
    if tg <= kunci[0][0]:
        return kunci[0][1], 0.0
    for i in range(len(kunci) - 1):
        (t0, s0), (t1, s1) = kunci[i], kunci[i + 1]
        if t0 <= tg <= t1:
            if s0 is None or s1 is None:
                return (s1 if tg >= t1 - 1e-6 else s0), 0.0
            u = (tg - t0) / max(1e-6, t1 - t0)
            k = _ss(u)
            pos = tuple(_lerp(s0[j], s1[j], k) for j in range(3))
            # rotz jalan terpendek
            d = (s1[3] - s0[3] + 180) % 360 - 180
            rotz = s0[3] + d * k
            jarak = math.dist(s0[:3], s1[:3])
            lompat = math.sin(u * math.pi) if jarak > 0.05 else 0.0
            z = pos[2] + lompat * min(0.30, 0.08 + jarak * 0.18)
            return (pos[0], pos[1], z, rotz), lompat
    return kunci[-1][1], 0.0

def _amt_minum(nama, tg):
    amt = 0.0
    for a, b in JENDELA_MINUM.get(nama, []):
        if a - 0.3 <= tg <= b + 0.3:
            env = _ss((tg - a) / 0.3 + 0.5) * _ss((b - tg) / 0.3 + 0.5)
            siklus = ([(0.80, 1.0), (0.70, 0.0)]
                      if "tua" in nama else [(0.55, 1.0), (0.50, 0.0)])
            amt = max(amt, env * _pose_scalar(
                siklus, tg + _fase(nama) * 2.7))
    return amt

def burung_update(tg):
    for nama, data in BURUNG_BASE.items():
        root = data["root"]
        stasiun, lompat = _stasiun_burung(nama, tg)
        tampil_b = stasiun is not None
        for o in [root] + list(root.children_recursive):
            _sembunyi(o, not tampil_b)
        if not tampil_b:
            continue
        amt = _amt_minum(nama, tg) * (1.0 - lompat)
        pincang_jalan = False
        bob = 0.008 * math.sin(tg * 3.4 + _fase(nama) * 9)
        if pincang_jalan:   # pincang: hop kecil timpang + badan miring
            bob += 0.022 * abs(math.sin(tg * 2 * math.pi * 1.15))
        root.location = (stasiun[0], stasiun[1], stasiun[2] + bob)
        miring = (math.radians(9) * math.sin(tg * 2 * math.pi * 1.15)
                  if pincang_jalan else 0.0)
        root.rotation_euler = (math.radians(6 * amt), miring,
                               math.radians(stasiun[3]))
        root.scale = data["skala"]
        kepala_base = KEPALA_MINUM if data["minum_awal"] else KEPALA_WASPADA
        delta = KEPALA_WASPADA.lerp(KEPALA_MINUM, amt) - kepala_base
        kepak = lompat * math.sin(tg * 42 + _fase(nama) * 9) * 0.85
        for o, loc0, rot0 in data["anak"]:
            dasar = o.name.split('.')[0]
            suffix = dasar[len(nama):] if dasar.startswith(nama) else dasar
            o.location, o.rotation_euler = loc0, rot0
            if suffix in ("_kepala", "_paruh", "_mata", "_kilau_mata",
                          "_jambul"):
                o.location = (loc0[0] + delta.x, loc0[1] + delta.y,
                              loc0[2] + delta.z)
                o.rotation_euler = (rot0[0] + math.radians(38) * amt
                                    - (math.radians(38) if data["minum_awal"]
                                       else 0.0) * (1.0 - amt) * 0.0,
                                    rot0[1], rot0[2])
            elif suffix == "_leher":
                o.location = (loc0[0] + delta.x * 0.5,
                              loc0[1] + delta.y * 0.5,
                              loc0[2] + delta.z * 0.5)
            elif suffix == "_badan":
                o.rotation_euler = (math.radians(_lerp(14, 42, amt)),
                                    rot0[1], rot0[2])
                o.location = (loc0[0], loc0[1] - 0.010 * amt,
                              loc0[2] - 0.015 * amt)
            elif suffix == "_dada":
                o.location = (loc0[0], loc0[1],
                              _lerp(0.105, 0.095, amt))
            elif suffix == "_ekor":
                wag = math.radians(7) * math.sin(tg * 5.1 + _fase(nama) * 7)
                o.rotation_euler = (math.radians(_lerp(30, 52, amt)) + wag,
                                    rot0[1], rot0[2])
            elif suffix == "_sayap":
                sisi = 1 if loc0[0] > 0 else -1
                o.rotation_euler = (rot0[0], rot0[1] + kepak * sisi,
                                    rot0[2])
    # tetes air dari moncong Si Belang sesudah minum (08a menoleh)
    if T("08a_kucing_minum_menoleh", 0.45) <= tg <= T("08a_kucing_minum_menoleh", 0.95):
        u = ((tg - T("08a_kucing_minum_menoleh", 0.45)) % 0.85) / 0.85
        _sembunyi(TETES, u > 0.8)
        TETES.location = (4.6, 8.52, 1.16 - 0.07 * u * u)
        s = 0.010 + 0.006 * u
        TETES.scale = (s, s, s * 1.5)
    else:
        _sembunyi(TETES, True)

# ---------- Si Belang: kucing oranye tua permanen ----------
# Rig PJ_kucing_belang (tambah_kucing_belang.py): pivot badan/kepala/
# telinga/4 kaki/2 ekor. Stasiun: atap -> tepi atap -> lompat pagar
# -> langkah hati-hati di rel -> minum -> pergi -> kembali gesek
# kepala ke tangan Joyo -> duduk rel -> minum penutup.
KUCING = bpy.data.objects.get("PJ_kucing_belang")
if KUCING is None:
    raise RuntimeError("PJ_kucing_belang tidak ada: jalankan "
                       "desa-tetap/tambah_kucing_belang.py lalu slim ulang")
KUCING_PIVOT = {c.name: c for c in KUCING.children_recursive}
KUCING_BASE = {c.name: (tuple(c.location), tuple(c.rotation_euler),
                        tuple(c.scale))
               for c in KUCING.children_recursive}
# (waktu, (x,y,z,rotz)|None); antar-kunci lengkung lompat bila jauh
KUNCI_KUCING = [
    (T("01a_atas_desa_subuh_zoom_joyo"), None),
    (T("06a_atap_kucing_muncul", 0.02), (6.70, 9.70, 2.45, -55)),
    (T("06a_atap_kucing_muncul", 0.75), (6.15, 9.35, 2.30, -55)),
    (T("06b_kucing_melangkah_pagar", 0.30), (5.55, 9.05, 2.02, -70)),
    (T("06b_kucing_melangkah_pagar", 0.58), (4.60, 9.85, 0.78, 0)),
    (T("06b_kucing_melangkah_pagar", 0.98), (4.60, 9.25, 0.78, 0)),
    (T("06c_kucing_sampai_mangkuk", 0.70), (4.60, 8.92, 0.78, 0)),
    (T("08b_anjing_jauh_kucing_tenang", 0.95), (4.60, 8.92, 0.78, 0)),
    (T("09a_pipit_menunggu_pagar", 0.45), (4.60, 9.85, 0.78, 180)),
    (T("09a_pipit_menunggu_pagar", 0.75), (5.35, 10.35, 0.02, 140)),
    (T("09b_pipit_bergantian_minum_cu", 0.02), None),
    (T("11a_joyo_keluar_piring_kecil", 0.55), (4.60, 9.55, 0.78, 0)),
    (T("11b_kucing_gesek_kepala_tangan", 0.30), (4.60, 8.98, 0.78, -35)),
    (T("13b_mira_ambil_mangkuk", 0.70), (4.60, 8.98, 0.78, -35)),
    (T("14b_kucing_pipit_mira_tertawa", 0.30), (4.60, 8.92, 0.78, 0)),
    (T("15c_penutup_atas_gang", 1), (4.60, 8.92, 0.78, 0)),
]
JENDELA_MINUM_KUCING = [
    (T("07b_kucing_minum_cu", 0.10), T("08a_kucing_minum_menoleh", 0.40)),
    (T("08b_anjing_jauh_kucing_tenang", 0.35),
     T("08b_anjing_jauh_kucing_tenang", 0.95)),
    (T("14b_kucing_pipit_mira_tertawa", 0.35),
     T("15a_gang_subuh_ramai", 0.60)),
    (T("15b_kucing_pipit_cahaya_pagi_cu", 0.15), TOTAL_DETIK),
]

def _stasiun_kucing(tg):
    kunci = KUNCI_KUCING
    if tg <= kunci[0][0]:
        return kunci[0][1], 0.0, 0.0
    for i in range(len(kunci) - 1):
        (t0, s0), (t1, s1) = kunci[i], kunci[i + 1]
        if t0 <= tg <= t1:
            if s0 is None or s1 is None:
                return (s1 if tg >= t1 - 1e-6 else s0), 0.0, 0.0
            u = (tg - t0) / max(1e-6, t1 - t0)
            k = _ss(u)
            pos = tuple(_lerp(s0[j], s1[j], k) for j in range(3))
            d = (s1[3] - s0[3] + 180) % 360 - 180
            jarak = math.dist(s0[:3], s1[:3])
            lompat = math.sin(u * math.pi) if jarak > 0.45 else 0.0
            z = pos[2] + lompat * min(0.38, 0.10 + jarak * 0.16)
            kecepatan = jarak / max(0.1, t1 - t0) if 0.02 < u < 0.98 else 0.0
            return (pos[0], pos[1], z, s0[3] + d * k), lompat, kecepatan
    return kunci[-1][1], 0.0, 0.0

def kucing_update(tg, jenis):
    stasiun, lompat, kecepatan = _stasiun_kucing(tg)
    tampil_k = stasiun is not None
    for o in [KUCING] + list(KUCING.children_recursive):
        _sembunyi(o, not tampil_k)
    if not tampil_k:
        return
    # reset pivot ke base lalu timpa gerak frame ini
    for nama, o in KUCING_PIVOT.items():
        loc0, rot0, scale0 = KUCING_BASE[nama]
        o.location, o.rotation_euler, o.scale = loc0, rot0, scale0
    minum = 0.0
    for a, b in JENDELA_MINUM_KUCING:
        if a - 0.25 <= tg <= b + 0.25:
            env = _ss((tg - a) / 0.25 + 0.5) * _ss((b - tg) / 0.25 + 0.5)
            minum = max(minum, env * _pose_scalar(
                [(0.65, 1.0), (0.55, 0.25)], tg))
    endus = 1.0 if jenis == "kucing_sampai" else 0.0
    gesek = 1.0 if jenis == "kucing_gesek" else 0.0
    duduk = 1.0 if jenis in ("joyo_bicara", "mira_dengar",
                             "mira_tertawa_besar") else 0.0
    menoleh = _pose_scalar([(0.85, 0.0), (0.8, 0.85), (0.85, -0.5)], tg) \
        if jenis in ("kucing_menoleh", "anjing_jauh", "kucing_atap") else 0.0
    jalan = min(1.0, kecepatan / 0.45) * (1.0 - lompat)
    fase = tg * 2 * math.pi * 1.15   # langkah hati-hati ~1,15/dtk
    bob = 0.012 * abs(math.sin(fase)) * jalan \
        + 0.006 * math.sin(tg * 2.2)   # napas
    KUCING.location = (stasiun[0], stasiun[1], stasiun[2] + bob)
    KUCING.rotation_euler = (math.radians(10 * minum + 6 * endus
                                          - 14 * duduk),
                             math.radians(4 * math.sin(fase) * jalan),
                             math.radians(stasiun[3]))
    kepala = KUCING_PIVOT["PJ_kucing_kepala_pivot"]
    kepala.rotation_euler = (
        math.radians(24 * minum + 18 * endus
                     + 5 * math.sin(tg * 6.0) * endus
                     - 10 * duduk),
        math.radians(16 * math.sin(tg * 3.4) * gesek),
        math.radians(38 * menoleh
                     + 20 * math.sin(tg * 3.4) * gesek))
    kepala.location = (KUCING_BASE["PJ_kucing_kepala_pivot"][0][0]
                       + 0.035 * math.sin(tg * 3.4) * gesek,
                       KUCING_BASE["PJ_kucing_kepala_pivot"][0][1]
                       - 0.03 * minum - 0.02 * endus,
                       KUCING_BASE["PJ_kucing_kepala_pivot"][0][2]
                       - 0.06 * minum - 0.04 * endus + 0.05 * duduk)
    for sisi in ("kiri", "kanan"):
        telinga = KUCING_PIVOT[f"PJ_kucing_telinga_{sisi}_pivot"]
        loc0, rot0, _ = KUCING_BASE[telinga.name]
        kedut = _pose_scalar([(1.7, 0.0), (0.4, 1.0), (1.7, 0.0)],
                             tg + (0.7 if sisi == "kanan" else 0.0))
        telinga.rotation_euler = (rot0[0] - 0.35 * kedut
                                  - math.radians(18) * minum,
                                  rot0[1], rot0[2])
        mata = KUCING_PIVOT[f"PJ_kucing_mata_{sisi}"]
        kedip = _pose_scalar([(2.3, 0.0), (0.35, 1.0), (2.3, 0.0)], tg)
        senang = max(gesek, minum * 0.6)
        mata.scale = (KUCING_BASE[mata.name][2][0],
                      KUCING_BASE[mata.name][2][1],
                      KUCING_BASE[mata.name][2][2]
                      * (1.0 - 0.75 * max(kedip, senang)))
    for nama, fase_kaki in (("depan_kiri", 0.0), ("belakang_kanan", 0.0),
                            ("depan_kanan", math.pi),
                            ("belakang_kiri", math.pi)):
        kaki = KUCING_PIVOT[f"PJ_kucing_kaki_{nama}_pivot"]
        ayun = math.radians(26) * math.sin(fase + fase_kaki) * jalan
        lipat = math.radians(-52) if (duduk and nama.startswith("belakang")) else 0.0
        kaki.rotation_euler = (ayun + lipat
                               + math.radians(18) * lompat
                               * (1 if nama.startswith("depan") else -1),
                               0, 0)
    badan = KUCING_PIVOT["PJ_kucing_badan_pivot"]
    badan.rotation_euler = (math.radians(-16 * duduk + 5 * minum), 0,
                            math.radians(3 * math.sin(fase) * jalan))
    ekor = KUCING_PIVOT["PJ_kucing_ekor_pivot"]
    loc0, rot0, _ = KUCING_BASE[ekor.name]
    ekor.rotation_euler = (rot0[0] + math.radians(10) * minum,
                           math.radians(16 * math.sin(tg * 1.9)
                                        + 22 * math.sin(fase) * jalan),
                           rot0[2])
    ekor2 = KUCING_PIVOT["PJ_kucing_ekor2_pivot"]
    loc0, rot0, _ = KUCING_BASE[ekor2.name]
    ekor2.rotation_euler = (rot0[0],
                            math.radians(20 * math.sin(tg * 1.9 - 0.8)),
                            rot0[2])

# piring kecil Pak Joyo (prosedural sesi): dibawa 11a, di rel pagar
# sesudahnya; ikan kecil di atasnya
PIRING = bpy.data.objects.new("pj_piring_joyo", None)
scene.collection.objects.link(PIRING)
_mat_piring = mat_simple("PJ_PiringKrem", (0.96, 0.90, 0.78), 0.35)
G.cyl("pj_piring_piring", PIRING, (0, 0, 0), 0.14, 0.022, _mat_piring)
G.cyl("pj_piring_bibir", PIRING, (0, 0, 0.016), 0.115, 0.012,
      mat_simple("PJ_PiringBibir", (0.82, 0.30, 0.22), 0.4))
_ikan = G.sphere("pj_piring_ikan", PIRING, (-0.01, 0, 0.045),
                 (0.085, 0.032, 0.026),
                 mat_simple("PJ_IkanKecil", (0.55, 0.68, 0.78), 0.35), 18)
G.cone("pj_piring_ekor_ikan", PIRING, (0.10, 0, 0.045), 0.035, 0.004,
       0.07, mat_simple("PJ_IkanKecil", (0.55, 0.68, 0.78), 0.35),
       rot=(0, math.radians(-90), 0), scale=(1, 0.35, 1))
G.sphere("pj_piring_mata_ikan", PIRING, (-0.065, -0.026, 0.055),
         (0.009, 0.006, 0.009), mat_simple("PJ_Hitam", (0.05, 0.05, 0.06), 0.5), 10)

def piring_update(tg, jenis, u):
    if tg < T("11a_joyo_keluar_piring_kecil"):
        tampil_p = False
    else:
        tampil_p = True
    for o in [PIRING] + list(PIRING.children_recursive):
        _sembunyi(o, not tampil_p)
    if not tampil_p:
        return
    r = AM[JOYO]
    if jenis == "joyo_piring":
        pos = Vector(r.location) + _arah_hadap(r) * 0.50
        pos.z = 0.82 + 0.010 * math.sin(tg * 5.2)
        PIRING.location = pos
        PIRING.rotation_euler = (0, 0, r.rotation_euler.z)
    else:
        # di rel pagar selatan mangkuk, tidak menembus tiang/burung
        PIRING.location = (4.60, 8.02, 0.795)
        PIRING.rotation_euler = (0, 0, math.radians(20))


# ---------- hewan ramai hidup (pola Wiryo, koridor Joyo) ----------
def _rm(nama):
    return bpy.data.objects.get(nama)
HEWAN_BASE = {}
for _n in ("RM_kucing_1", "RM_kucing_2", "RM_anjing_jaga", "RM_ayam_1",
           "RM_ayam_2", "RM_ayam_3", "RM_bebek_1", "RM_bebek_2",
           "RM_bebek_3", "RM_kambing_1", "RM_kambing_2",
           "RM_burung_kabel_0", "RM_burung_kabel_1", "RM_burung_kabel_2",
           "RM_burung_kabel_3", "RM_burung_kabel_4", "RM_bola_anak",
           "RM_sapu_bu_ani", "RM_gerobak_bakso"):
    _o = _rm(_n)
    if _o:
        HEWAN_BASE[_n] = (tuple(_o.location), tuple(_o.rotation_euler))

_ANAK_CACHE = {}
def _anak(root_obj, potongan):
    if not root_obj:
        return []
    kunci = (root_obj.name, potongan)
    if kunci not in _ANAK_CACHE:
        _ANAK_CACHE[kunci] = [c for c in root_obj.children_recursive
                              if potongan in c.name]
    return _ANAK_CACHE[kunci]

JALUR_KUCING = Jalur([(-3.6, -3.2, 0.02), (-2.9, -1.2, 0.02),
                      (-2.5, 0.5, 0.02)])
_s_kucing = pchip([(T("01a_atas_desa_subuh_zoom_joyo"), 0.0),
                   (T("13a_mira_tertawa_besar", 0.3), 0.0),
                   (T("15a_gang_subuh_ramai", 0.5), JALUR_KUCING.total),
                   (T("15c_penutup_atas_gang"), JALUR_KUCING.total)])
JALUR_ANJING = Jalur([(-3.9, -19.8, 0.02), (-1.5, -6.0, 0.02),
                      (0.2, 1.5, 0.02), (0.8, 4.5, 0.02)])
_s_anjing = pchip([(T("01a_atas_desa_subuh_zoom_joyo"), 0.0),
                   (T("07b_kucing_minum_cu", 0.3), 0.0),
                   (T("08b_anjing_jauh_kucing_tenang", 0.35), JALUR_ANJING.total),
                   (T("15c_penutup_atas_gang"), JALUR_ANJING.total)])

def hewan_update(tg, jenis):
    k1 = _rm("RM_kucing_1")
    if k1 and "RM_kucing_1" in HEWAN_BASE:
        loc, rot = HEWAN_BASE["RM_kucing_1"]
        toleh = _pose_scalar([(0.85, 0.0), (0.8, 0.55), (0.85, -0.3)], tg)
        k1.location = loc
        k1.rotation_euler = (0, 0, rot[2] + toleh)
        for j, e in enumerate(_anak(k1, "_ekor")):
            e.rotation_euler.z = math.sin(tg * 2.2 + j) * 0.12
    k2 = _rm("RM_kucing_2")
    if k2:
        s, v = _s_kucing(tg), _turunan(_s_kucing, tg)
        (x, y, z), heading = JALUR_KUCING.pos(s)
        amp = min(1.0, abs(v) / 0.3)
        k2.location = (x, y, z + 0.015 * abs(math.sin(math.pi * s / 0.18)) * amp)
        if v > 0.04:
            k2.rotation_euler = (math.radians(4 * math.sin(math.pi * s / 0.18) * amp),
                                 0, math.radians(heading))
        else:
            toleh = _pose_scalar([(0.9, 0.0), (0.85, 0.6), (0.9, 0.25)], tg + 0.4)
            k2.rotation_euler = (0, 0, math.radians(65) + toleh)
        for j, e in enumerate(_anak(k2, "_ekor")):
            e.rotation_euler.z = math.sin(tg * 2.6 + j * 1.3) * 0.16
    an = _rm("RM_anjing_jaga")
    if an:
        s, v = _s_anjing(tg), _turunan(_s_anjing, tg)
        (x, y, z), heading = JALUR_ANJING.pos(s)
        amp = min(1.0, abs(v) / 0.35)
        an.location = (x, y, z + 0.02 * abs(math.sin(math.pi * s / 0.24)) * amp)
        if v > 0.04:
            an.rotation_euler = (math.radians(3 * math.sin(math.pi * s / 0.24) * amp),
                                 0, math.radians(heading))
        else:
            toleh = _pose_scalar([(0.9, 0.0), (0.85, 0.5), (0.9, 0.15)], tg + 0.9)
            an.rotation_euler = (0, 0, math.radians(55) + toleh)
        for e in _anak(an, "_ekor"):
            e.rotation_euler.z = math.sin(tg * 6.5) * 0.11
        for e in _anak(an, "_telinga"):
            e.rotation_euler.x = math.sin(tg * 3.1) * 0.06
    for i, n in enumerate(("RM_ayam_1", "RM_ayam_2", "RM_ayam_3")):
        o = _rm(n)
        if not o or n not in HEWAN_BASE:
            continue
        loc, rot = HEWAN_BASE[n]
        if n == "RM_ayam_1":
            loc = (3.35, 9.95, 0.02)   # ayam halaman Pak Joyo subuh
        patuk = _pose_scalar([(0.7, 0.0), (0.55, 1.0), (0.7, 0.15),
                              (0.55, 1.0)], tg + i * 0.83)
        ang = tg * 0.22
        o.location = (loc[0] + 0.22 * math.cos(ang),
                      loc[1] + 0.22 * math.sin(ang),
                      loc[2] + 0.02 * patuk)
        o.rotation_euler = (math.radians(13 * patuk), 0,
                            rot[2] + 0.5 * math.sin(tg * 0.45 + i * 2.0))
    for i, n in enumerate(("RM_bebek_1", "RM_bebek_2", "RM_bebek_3")):
        o = _rm(n)
        if not o or n not in HEWAN_BASE:
            continue
        loc, rot = HEWAN_BASE[n]
        ang = tg * 0.30
        o.location = (loc[0] + 0.30 * math.cos(ang),
                      loc[1] + 0.30 * math.sin(ang),
                      loc[2] + 0.012 * abs(math.sin(tg * 5.0 + i * 2.0)))
        o.rotation_euler = (0, math.radians(7 * math.sin(tg * 5.0 + i * 2.0)),
                            rot[2] + 0.45 * math.sin(tg * 0.30))
    for i, n in enumerate(("RM_kambing_1", "RM_kambing_2")):
        o = _rm(n)
        if not o or n not in HEWAN_BASE:
            continue
        loc, rot = HEWAN_BASE[n]
        makan = _pose_scalar([(0.95, 1.0), (0.8, 0.1), (0.95, 0.85)],
                             tg + i * 1.37)
        o.location = (loc[0], loc[1], loc[2] + 0.015 * makan)
        o.rotation_euler = (math.radians(9 * makan), 0,
                            rot[2] + 0.18 * math.sin(tg * 0.4 + i * 2.4))
        for e in _anak(o, "_ekor"):
            e.rotation_euler.z = math.sin(tg * 4.2 + i) * 0.20
    for i in range(5):
        o = _rm(f"RM_burung_kabel_{i}")
        if not o or f"RM_burung_kabel_{i}" not in HEWAN_BASE:
            continue
        loc, rot = HEWAN_BASE[f"RM_burung_kabel_{i}"]
        kepak = _pose_scalar([(1.6, 0.0), (0.45, 1.0), (1.6, 0.0)],
                             tg + i * 1.13)
        x, y, z = loc
        if i == 3:   # melompat di kabel dekat pagar Joyo y3 -> 4,8
            u = _pose_scalar([(1.4, 0.0), (0.9, 1.0), (1.4, 0.0)], tg)
            y = loc[1] + 1.8 * u
            z = 4.45 + 0.21 * ((y - 6.0) / 6.0) ** 2 + 0.10 * math.sin(u * math.pi)
        o.location = (x, y, z + 0.012 * math.sin(tg * 3.4 + i * 1.7)
                      + 0.05 * kepak)
        o.rotation_euler = (math.radians(6 * kepak), 0,
                            rot[2] + 0.55 * _pose_scalar(
                                [(0.9, 0.0), (0.85, 1.0), (0.9, -0.6)],
                                tg + i * 0.71))
        for e in _anak(o, "_sayap"):
            e.rotation_euler.y = math.sin(tg * 18 + i) * 0.85 * kepak
        for e in _anak(o, "_ekor"):
            e.rotation_euler.x = math.radians(38) + math.sin(tg * 2.8 + i) * 0.14

# ---------- hidup global: daun sepoi, jemuran, bola, sapu, cahaya ----------
DAUN = []
for _n in ("beringin", "beringin.001"):
    _o = bpy.data.objects.get(_n)
    if _o:
        DAUN.append((_o, tuple(_o.rotation_euler), 0.004))
_kanopi = bpy.data.objects.get("beringin_kanopi_am")
if _kanopi:
    for o in _kanopi.children:
        DAUN.append((o, tuple(o.rotation_euler), 0.012))
for o in bpy.data.objects:
    if o.type == 'MESH' and (o.name.startswith("grass")
                             or o.name.startswith("flower")):
        p = o.location   # grass/flower root: location = dunia
        if -14 < p.x < 14 and -16 < p.y < 20:
            DAUN.append((o, tuple(o.rotation_euler), 0.030))
for i in range(4):
    o = _rm(f"RM_semak_ramai_{i}")
    if o:
        DAUN.append((o, tuple(o.rotation_euler), 0.010))
for _n in ("PJ_semak_0", "PJ_semak_1"):
    o = _rm(_n)
    if o:
        DAUN.append((o, tuple(o.rotation_euler), 0.010))
print("GOYANG daun/rumput/semak", len(DAUN), flush=True)
JEMURAN = []
for _n in ("RM_jemuran_1", "RM_jemuran_2"):
    _r = _rm(_n)
    if _r:
        for o in _r.children_recursive:
            if "_baju" in o.name:
                JEMURAN.append((o, tuple(o.rotation_euler)))

def hidup(tg):
    # subuh -> pagi: matahari naik menguat memutih, langit cerah,
    # lampu jalan/warung meredup
    k = _ss(tg / max(1.0, TOTAL_DETIK))
    if SUN:
        SUN.data.energy = _lerp(3.6, 4.4, k)
        SUN.data.color = (_lerp(1.0, 1.0, k), _lerp(0.74, 0.90, k),
                          _lerp(0.48, 0.78, k))
    _bg.inputs[0].default_value = (_lerp(0.52, 0.35, k),
                                   _lerp(0.62, 0.58, k),
                                   _lerp(0.90, 0.95, k), 1)
    _bg.inputs[1].default_value = _lerp(0.55, 0.75, k)
    for o, e0 in LAMPU_RM:
        o.data.energy = e0 * (1.0 - 0.85 * k)
    for idx, (o, base, amp) in enumerate(DAUN):
        fase = idx * 2.39996
        hembus = 0.65 + 0.35 * math.sin(tg * 0.45 + fase * 0.13)
        g = (math.sin(tg * 1.35 + fase) * amp
             + math.sin(tg * 2.6 + fase * 1.7) * amp * 0.4) * hembus
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7,
                            base[2] + g * 0.35)
    for i, (o, base) in enumerate(JEMURAN):
        o.rotation_euler = (base[0] + math.sin(tg * 1.6 + i * 1.31) * 0.07,
                            base[1], base[2])
    bola = _rm("RM_bola_anak")
    if bola:
        u = 0.5 + 0.5 * math.sin(tg * 2 * math.pi / 2.3)
        a, b = Vector((-5.35, 11.75, 0.16)), Vector((-4.55, 12.25, 0.16))
        p = a.lerp(b, u)
        p.z += 0.38 * math.sin(u * math.pi)
        bola.location = p
        bola.rotation_euler = (tg * 2.6, 0, tg * 1.1)
    sapu = _rm("RM_sapu_bu_ani")
    if sapu and "RM_sapu_bu_ani" in HEWAN_BASE:
        loc, rot = HEWAN_BASE["RM_sapu_bu_ani"]
        sapu.rotation_euler = (rot[0] + math.sin(tg * 2 * math.pi / 1.44) * 0.10,
                               rot[1], rot[2] + math.sin(tg * 2 * math.pi / 1.44) * 0.16)
    for i, o in enumerate(UAP):
        u = (tg * 0.32 + i / len(UAP)) % 1.0
        o.location = (3.1 + 0.16 * math.sin(tg * 1.3 + i * 2.2) * u,
                      -5.05 + 0.10 * u, 1.95 + 0.95 * u)
        s = 0.045 + 0.10 * u
        o.scale = (s, s, s * 0.8)
        _sembunyi(o, u > 0.92)
    for r, x0 in AWAN:
        r.location.x = -55 + ((x0 + 55 + tg * 0.35) % 95)
    for i, o in enumerate(DAUN_JATUH):
        jatuh = (tg * 0.13 + i * 0.29) % 1.0
        o.location = (2.2 + math.sin(tg * 1.7 + i * 2.4) * 1.1 + i * 0.35,
                      6.2 + math.cos(tg * 1.1 + i) * 1.5 + jatuh * 1.2,
                      3.1 - jatuh * 2.95)
        o.rotation_euler = (tg * 2.3 + i, tg * 1.8, i * 1.3)

# ---------- kamera: gerak lambat kontinu, hard cut ----------
GETAR = {"07a_mira_kaget_kucing_minum"}   # frame getar HANYA kaget ini
def kamera_anim(gerak_cam, u, loc, target, lens, nama, tg, dur):
    loc, target = Vector(loc), Vector(target)
    e = 0.18 * u + 0.82 * _ss(u)     # tidak pernah diam total
    pos, tgt, ln = loc.copy(), target.copy(), lens
    if gerak_cam == "zoom_pagar":
        pos = Vector((-5.5, -4.5, 10.0)).lerp(Vector((-2.2, 3.2, 6.4)), e)
        tgt = Vector((3.8, 6.5, 0.5)).lerp(Vector((4.4, 8.1, 0.8)), e)
        ln = 34 + 4 * e
    elif gerak_cam == "zoom_out":
        pos = Vector((1.0, -1.0, 4.8)).lerp(Vector((-0.5, -4.0, 8.5)), e)
        tgt = Vector((4.2, 7.0, 0.8)).lerp(Vector((3.8, 6.2, 0.8)), e)
        ln = 36 - 2 * e
    elif gerak_cam == "ikuti_joyo":
        pos = Vector((0.8, 5.0, 1.9)).lerp(Vector((1.2, 5.7, 1.8)), e)
        tgt = Vector((5.0, 9.2, 1.0)).lerp(Vector((4.1, 8.6, 0.95)), e)
    elif gerak_cam == "pan_atap":
        pos = loc + Vector((0.45 * e, 0.35 * e, 0.45 * e))
        tgt = target + Vector((0.35 * e, 0.15 * e, 0.10 * e))
    elif gerak_cam == "pan_atas":
        pos = loc + Vector((0.25 * e, 0, 0.30 * e))
        tgt = target + Vector((0, 0.35 * e, 0.55 * e))
    elif gerak_cam == "pan_kanan":
        pos = loc + Vector((0.75 * e, 0.25 * e, 0.10 * e))
        tgt = target + Vector((0.45 * e, 0, 0))
    elif gerak_cam == "orbit_pagar":
        pos = Vector((6.55, 3.35, 1.65)).lerp(Vector((5.9, 4.6, 1.55)), e)
        pos.x += math.sin(e * math.pi) * 0.30
        tgt = target + Vector((-0.1 * e, 0.25 * e, 0))
    elif gerak_cam in ("orbit_cu", "orbit_besar"):
        ang = (e - 0.5) * math.radians(15 if gerak_cam == "orbit_cu" else 34)
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca, rel.z + 0.12 * e))
    else:   # dolly_cu: objek disebut langsung CU, dorong pelan terus
        arah = target - loc; arah.normalize()
        sisi = Vector((-arah.y, arah.x, 0))
        pos = (loc - arah * (0.55 * (1 - e)) + sisi * (0.28 * (1 - e))
               + Vector((0, 0, 0.14 * (1 - e))))
    if nama in GETAR and u * dur < 0.32:
        env = (1 - (u * dur) / 0.32) ** 1.5
        pos = pos + Vector((math.sin(tg * 95) * 0.022 * env, 0,
                            math.cos(tg * 83) * 0.014 * env))
    if nama in ("08a_kucing_minum_menoleh", "09c_pipit_berkecipak_orbit"):
        pos.x = min(pos.x, 5.65)   # pengaman anti-tembus dinding x=5,9
    cam.location = pos; cam.data.lens = ln
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    if nama in GETAR and u * dur < 0.32:
        env = (1 - (u * dur) / 0.32) ** 1.5
        cam.rotation_euler.z += math.sin(tg * 90) * 0.011 * env
    return pos

# sembunyikan objek jauh per shot (render ringan, seperti still)
_KHUSUS = ("AM_", "RM_", "PJ_", "pj_", "DS_", "WL_", "beringin", "Kamera")
_CULL = []   # (objek, posisi statis, hide_awal, selalu_sembunyi)
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    if _khusus:
        if _o.name.startswith(("DS_", "WL_")) \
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
            _sembunyi(o, hide_awal or (pos - tgt).length > 44)

# ---------- siapkan satu frame (dipakai render + audit) ----------
def siapkan(f, tl, aktif=[None]):
    nama, jenis, cast, loc, target, lens, gc, s0, s1 = next(
        x for x in tl if x[7] <= f <= x[8])
    if nama != aktif[0]:
        aktif[0] = nama; culling(target)
        print("SHOT", nama, s0, s1, flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS; tg = f / FPS
    hanya(cast)
    hidup(tg)
    manusia_update(tg, jenis)
    gerak(jenis, t, u, nama, tg, cast)
    hanya(cast)   # set_expr gerak tidak boleh memunculkan aktor tersembunyi
    # lip-sync dialog SETELAH set_expr/pose tiap frame; aktor di luar
    # cast dipaksa amp=0 supaya mulut lip-sync tidak tertinggal
    # melayang saat dialog berlanjut ke shot tanpa aktornya (07b)
    for _n in (JOYO, MIRA):
        G.set_lipsync(AM[_n], amp_lipsync(_n, tg) if _n in cast else 0.0)
    mangkuk_update(tg, jenis, u)
    burung_update(tg)
    kucing_update(tg, jenis)
    piring_update(tg, jenis, u)
    hewan_update(tg, jenis)
    pos = kamera_anim(gc, u, loc, target, lens, nama, tg, (s1 - s0 + 1) / FPS)
    return nama, jenis, cast, pos

def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = lebar, int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][8]
    print("TOTAL_FRAME", total, "TIMELINE",
          "final" if _bobot_final() else "placeholder-15beat", flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        nama = siapkan(f, tl, aktif)[0]
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

def audit():
    """Bukti terukur tanpa render: jarak antar-aktor + antar-burung
    tampil (anti-tembus), gigi/sarung tampil, celana/rok tokoh,
    duduk Joyo vs papan bangku, gerak kamera kontinu."""
    tl = timeline(); aktif = [None]
    hewan = ["RM_kucing_2", "RM_anjing_jaga"]
    for x in tl:
        nama, jenis, cast = x[0], x[1], x[2]
        fmid = (x[7] + x[8]) // 2
        pos = siapkan(fmid, tl, aktif)[3]
        pos2 = siapkan(min(fmid + 5, x[8]), tl, aktif)[3]
        siapkan(fmid, tl, aktif)
        titik = [(n, AM[n].location.xy) for n in cast if n in AM
                 and n not in SEMBUNYI_SELALU]
        titik += [(n, _rm(n).location.xy) for n in hewan if _rm(n)]
        dmin, pasangan = 99.0, ""
        for i in range(len(titik)):
            for j in range(i + 1, len(titik)):
                d = (Vector(titik[i][1]) - Vector(titik[j][1])).length
                if d < dmin:
                    dmin, pasangan = d, f"{titik[i][0]}~{titik[j][0]}"
        burung = [(n, d["root"].location.copy())
                  for n, d in BURUNG_BASE.items()
                  if not d["root"].hide_render]
        db, pb = 99.0, ""
        for i in range(len(burung)):
            for j in range(i + 1, len(burung)):
                d = (burung[i][1] - burung[j][1]).length
                if d < db:
                    db, pb = d, f"{burung[i][0][9:]}~{burung[j][0][9:]}"
        gigi_tampil = sum(1 for o in bpy.data.objects
                          if o.name.split('.')[0] == "gigi"
                          and not o.hide_render)
        sarung_tampil = sum(1 for o in bpy.data.objects
                            if o.name.split('.')[0].startswith("sarung")
                            and not o.hide_render)
        duduk = ""
        if jenis in DUDUK_JOYO:
            d = _parts(AM[JOYO])
            pantat = AM[JOYO].location.z + d["badan"].location.z - 0.166
            duduk = f" pantat-papan={pantat - BANGKU_TOP:+.3f}"
        kucing_info = ""
        if not KUCING.hide_render:
            dk = (Vector(KUCING.location[:2])
                  - Vector((4.6, 8.4))).length
            kucing_info = (f" kucing=({KUCING.location.x:.2f},"
                           f"{KUCING.location.y:.2f},"
                           f"{KUCING.location.z:.2f}) kucing-mangkuk={dk:.2f}")
        print(f"AUDIT {nama} jarak_min={dmin:.2f} {pasangan} "
              f"burung_min={db:.2f} {pb} cam_gerak_5f={(pos2 - pos).length:.3f} "
              f"gigi={gigi_tampil} sarung={sarung_tampil}{duduk}"
              f"{kucing_info}", flush=True)
    for n in (JOYO, MIRA):
        kids = [c.name.split('.')[0] for c in AM[n].children_recursive]
        grup = [g for g in ("celana_grup", "rok_grup", "sarung_grup")
                if g in kids]
        print(f"PAKAIAN {n} {AM[n].get('pakaian')} {grup}", flush=True)
    for n, daftar in LIPSYNC.items():
        for mulai, digit in daftar:
            n_aktif = sum(1 for c in digit if int(c) / 9.0 > 0.07)
            transisi = sum(1 for a, b in zip(digit, digit[1:])
                           if (int(a) > 0) != (int(b) > 0))
            print(f"LIPSYNC {n} mulai={mulai} frame={len(digit)} "
                  f"aktif={n_aktif} transisi={transisi}", flush=True)
    # bukti terukur lip-sync: frame dialog amp tinggi (mulut tampil
    # terbuka) vs jeda antar-kata amp 0 (mulut tertutup statis) vs
    # dialog berlanjut di shot tanpa aktornya (07b, mulut sembunyi)
    for f in (259, 263, 1909, 1917, 1150):
        nama_f, jenis_f, cast_f, _ = siapkan(f, tl, aktif)
        for n in (JOYO, MIRA):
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
elif args and args[0] == "profil":
    import time
    tl = timeline(); f = int(args[1]) if len(args) > 1 else 51
    nama, jenis, cast, loc, target, lens, gc, s0, s1 = next(
        x for x in tl if x[7] <= f <= x[8])
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS; tg = f / FPS
    for label, fn in [
            ("culling", lambda: culling(target)),
            ("hanya", lambda: hanya(cast)),
            ("hidup", lambda: hidup(tg)),
            ("manusia", lambda: manusia_update(tg, jenis)),
            ("gerak", lambda: gerak(jenis, t, u, nama, tg, cast)),
            ("hanya2", lambda: hanya(cast)),
            ("mangkuk", lambda: mangkuk_update(tg, jenis, u)),
            ("burung", lambda: burung_update(tg)),
            ("hewan", lambda: hewan_update(tg, jenis)),
            ("kamera", lambda: kamera_anim(gc, u, loc, target, lens,
                                           nama, tg, (s1 - s0 + 1) / FPS))]:
        _t0 = time.time(); fn()
        print(f"PROFIL {label} {time.time() - _t0:.3f}s", flush=True)
elif args and args[0] == "total":
    tl = timeline()
    print("TOTAL_FRAME", tl[-1][8], "SHOT", len(tl), "TIMELINE",
          "final" if _bobot_final() else "placeholder-15beat")
    for x in tl:
        print("SHOTRANGE", x[0], x[7], x[8])
print("ANIMASI_SELESAI")
