#!/usr/bin/env python3
"""Kenapa Setiap Magrib Lampu di Gang Pak Salim Selalu Berkedip Tiga Kali?

Animasi persis NASKAH.md: 15 chunk / 31 shot vertikal 9:16.
Pak Salim (AM_pak_salim topi cap gelap polos, wajah putih bersih,
kemeja biru kotak-kotak, celana panjang navy) menjaga saklar lampu
gang (tiang 2,95;-10,8 saklar z1,12); Bu Mira menjaga lampu gang
sebelah (2,95;4,6). Lampu berkedip TEPAT tiga kali sinkron narasi
chunk 1/4/6/9/14 (shot 01b/04b/06b/09b/14a; 14a dua gang
bergantian masing-masing tiga kedip), tuas saklar ikut bergerak.
Lip-sync dialog chunk 02 Bu Rina, 04 Pak Wiryo, 07 Bu Rina, 09 Pak
Salim, 11+13 Bu Mira via G.set_lipsync tiap frame; narasi Bodi
mulut tertutup. Envelope: dari wav voice/asli + timeline.json
Bagian A bila sudah ada (G.envelope_dari_wav), atau lipsync.json,
atau placeholder pulsa suku kata selama jendela dialog (ditandai
LIPSYNC_MODE di audit) sampai VO Bagian A mendarat.
Timeline: bobot_detik timeline.json Bagian A bila nama shot cocok
>= separuh; selain itu bobot placeholder naskah (~93 dtk).
Gerak halus mengalir (pose_seq_halus transisi 0,45 dtk
smootherstep + gerak mikro, bukan pose-to-pose menyentak),
jalan ~1 langkah/dtk posisi kontinu antar-shot (pchip absolut),
framing/lighting/gerak referensi 8qsUSELeDh4 + Bebek: close-up
objek 70-100% frame, kamera rendah sejajar objek, medium kepala
35-45%, dolly/pan/orbit/tracking kecil lalu hard cut, magrib
langit biru-abu lampu kuning hangat dari samping, jendela/lampu
jalan menyala, tidak hitam pekat. Jilbab bentuk pertama bawah
lemas anti-tembus, mulut berlubang tanpa gigi/blush (gaya terbaru).
Anti-tembus diaudit (mode audit): jarak antar-aktor + aktor vs
tiang/saklar/bangku/dinding, BVH jilbab lawan baju/lengan/rok,
kamera tidak menembus dinding/kanopi (bbox semua frame + raycast
shot dekat bangunan, pelajaran Joyo hitam), hitung kedip = 3.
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

# ---------- magrib (persis still): langit biru-abu, matahari oranye
# rendah dari barat, lampu kuning hangat sumber utama ----------
w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear()
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
_bg.inputs[0].default_value = (0.24, 0.28, 0.55, 1)
_bg.inputs[1].default_value = 0.52
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
        o.data.energy = 2.6; o.data.color = (1.0, 0.58, 0.32)
        o.data.angle = math.radians(4)
        o.rotation_euler = Vector((-0.88, 0.18, -0.30)).normalized(
            ).to_track_quat("-Z", "Y").to_euler()
    if o.name.startswith(("DS_", "WL_", "PJ_", "HANTU_")) \
            or o.name.split('.')[0] == "gigi":
        o.hide_render = True
# lampu jalan/warung/gerobak ramai menyala magrib (tidak meredup)
LAMPU_RM = []
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.name.startswith("RM_cahaya"):
        o.data.energy = max(o.data.energy, 14.0)
        o.data.color = (1.0, 0.76, 0.45)
        LAMPU_RM.append(o)

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
cam.data.clip_end = 300
cam.data.clip_start = 0.08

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
    return (sum(ord(c) * (i + 3) for i, c in enumerate(nama)) % 97) / 97.0

GIGI = [o for o in bpy.data.objects if o.name.split('.')[0] == "gigi"]

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def _lerp(a, b, k):
    return a + (b - a) * k

# ---------- prosedural sesi ini: kunang-kunang magrib, awan senja,
# daun jatuh (elemen hidup; bangunan saja yang diam) ----------
rng = random.Random(31)
KUNANG = []
_m_kunang = mat_simple("SL_Kunang", (1.0, 0.85, 0.35), 0.3, 2.6)
for i in range(22):
    o = G.add_mesh(f"sl_kunang_{i}", "sphere", None, (3.5, -11, 1.2),
                   (0.016, 0.016, 0.016), material=_m_kunang)
    KUNANG.append((o, rng.uniform(3.6, 5.4),
                   rng.choice([rng.uniform(-15.5, -8.5),
                               rng.uniform(-6.5, -2.5),
                               rng.uniform(0.5, 6.5)]),
                   rng.uniform(0.5, 1.9), rng.uniform(0, 6.28)))
AWAN = []
_m_awan = mat_simple("SL_AwanMagrib", (0.34, 0.30, 0.46), 1.0, 0.03,
                     alpha=0.32)
for i in range(4):
    r = bpy.data.objects.new(f"sl_awan_{i}", None)
    scene.collection.objects.link(r)
    r.location = (-42 + i * 24, 4 + (i % 2) * 16, 28 + (i % 3) * 3)
    for j in range(4):
        G.add_mesh(f"sl_awan_gumpal_{i}_{j}", "sphere", r,
                   (j * 2.6 - 3.9, rng.uniform(-0.7, 0.7),
                    rng.uniform(-0.3, 0.3)),
                   (3.2, 1.7, 0.38), material=_m_awan)
    AWAN.append((r, r.location.x))
DAUN_JATUH = []
_m_daun = mat_simple("SL_DaunJatuh", (0.35, 0.5, 0.16), 0.9)
for i in range(6):
    o = G.add_mesh(f"sl_daun_jatuh_{i}", "sphere", None, (3, -11, 2),
                   (0.018, 0.006, 0.027), material=_m_daun)
    DAUN_JATUH.append(o)

# ---------- aktor: 28 penduduk, cache rig (pola Joyo) ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
AM_BASE = {n: (tuple(o.location), tuple(o.rotation_euler))
           for n, o in AM.items()}
PARTS = {n: {c.name.split('.')[0]: c for c in o.children_recursive}
         for n, o in AM.items()}
WAJAH = {}
ANAK_AM = {}
for _n, _o in AM.items():
    ANAK_AM[_n] = [_o] + list(_o.children_recursive)
    WAJAH[_n] = {}
    for _c in _o.children_recursive:
        if _c.name.startswith("wajah_"):
            WAJAH[_n][_c.name.split('.')[0][6:]] = \
                [_c] + list(_c.children_recursive)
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
    d["lengan_kiri"].rotation_euler = (0, math.radians(22), 0)
    d["lengan_kanan"].rotation_euler = (0, math.radians(-22), 0)
    d["lengan_kiri"].location = (-0.20, 0, 0.36)
    d["lengan_kanan"].location = (0.20, 0, 0.36)
    d["kaki_kiri"].location = (-0.10, 0, 0.55)
    d["kaki_kanan"].location = (0.10, 0, 0.55)
    _set_expr(r, "senyum")
def _pose_duduk(r, tinggi_dudukan=0.45):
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

_WAJAH_SET = {id(o) for grup in WAJAH.values() for lst in grup.values()
              for o in lst}
def tampil(root_obj, on=True):
    for o in ANAK_AM[root_obj.name[3:]]:
        if id(o) in _WAJAH_SET:
            if not on:
                _sembunyi(o, True)
            continue
        _sembunyi(o, not on)

SALIM, RINA, MIRA, WIRYO = "pak_salim", "bu_rina", "bu_mira", "wiryo"
N1, N2 = "anak_ngaji1", "anak_ngaji2"
# post ambient ramai (pola Joyo, koridor dua gang + warung; tokoh
# utama punya jalur sendiri). Duduk benar di kursi warung/pos ronda.
POST = {
    "bu_ani": (4.5, 0.8, 0.02, -95, None),
    "pak_bambang": (3.6, -0.75, 0.47, 160, 0.45),
    "yati": (4.45, -2.75, 0.02, -120, None),
    "budi": (3.04, -2.44, 0.47, 25, 0.45),
    "pak_jumadi": (3.9, -7.3, 0.02, -35, None),
    "rina": (3.3, -6.75, 0.02, 35, None),
    "bu_wulan": (5.2, 3.35, 0.02, -90, None),
    "anak_bima": (-5.6, 11.6, 0.02, 120, None),
    "anak_sinta": (-4.3, 12.4, 0.02, -130, None),
    "mbah_karto": (-4.6, -16.15, 0.52, 90, 0.72),
    "wati": (-3.6, -7.0, 0.02, -70, None),
    "rahmat": (-12.0, 3.7, 0.02, 35, None),
    "joko": (-13.0, 7.5, 0.02, 50, None),
    "agus": (0.8, 14.0, 0.02, 180, None),
    "sari": (-8.1, 0.8, 0.02, -25, None),
    "darto": (1.35, -5.2, 0.02, 60, None),
    "lastri": (8.2, -16.4, 0.02, -20, None),
    "lurah": (9.8, 26.2, 0.02, -25, None),
    "haji": (7.0, 35.6, 0.02, -40, None),
    "pak_joyo": (4.3, 9.3, 0.02, -60, None),
}
SEMBUNYI_SELALU = {"kardi", "slamet"}
RAMAI = [n for n in AM if n not in SEMBUNYI_SELALU]

def hanya(aktor):
    for n, r in AM.items():
        tampil(r, n in aktor and n not in SEMBUNYI_SELALU)

# ---------- interpolasi monoton (PCHIP) + jalur (pola Joyo) ----------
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

# ---------- shot list 15 chunk / 31 shot persis NASKAH.md ----------
# (nama, jenis, cast, kamera loc, target, lens, gerak_kamera, bobot)
# bobot placeholder = taksiran durasi chunk VO (total ~93 dtk);
# timeline.json Bagian A menimpa bila nama shot cocok.
RAMAI_SET = set(RAMAI)
SHOTS = []
def shot(nama, jenis, cast, loc, target, lens, gerak_cam, bobot):
    SHOTS.append((nama, jenis, set(cast), loc, target, lens,
                  gerak_cam, bobot))

# lampu Salim: tiang (2,95;-10,8) bohlam (3,73;-10,8;3,08)
# saklar (3,04;-10,8;1,12); lampu Mira: tiang (2,95;4,6)
# bohlam (3,73;4,6;3,08) saklar (3,04;4,6;1,12)
shot("01a_atas_desa_magrib_gang", "atas_desa", RAMAI_SET,
     (-0.7, -17.6, 2.3), (3.7, -11.2, 1.15), 38, "dolly", 3.6)
shot("01b_lampu_berkedip_cu", "lampu_kedip1", {SALIM},
     (2.72, -11.85, 2.72), (3.70, -10.82, 3.02), 50, "orbit_cu", 3.6)
shot("02a_rina_heran_tunjuk_lampu", "rina_heran", {RINA},
     (2.30, -14.90, 1.58), (4.08, -13.02, 1.18), 48, "dolly_cu", 2.3)
shot("02b_rina_tanya_salim", "rina_tanya", {RINA, SALIM},
     (0.90, -15.30, 1.88), (3.62, -12.30, 1.10), 40, "pan_kanan", 2.3)
shot("03a_salim_senyum_tiang", "salim_senyum", {SALIM},
     (1.70, -13.20, 1.55), (3.48, -11.30, 1.20), 48, "dolly_cu", 3.3)
shot("03b_salim_pandang_ujung_gang", "salim_pandang", {SALIM, N1, N2},
     (1.15, -9.15, 1.62), (3.52, -10.95, 1.20), 46, "pan_kanan", 3.3)
shot("04a_wiryo_sipit_curiga", "wiryo_sipit", {WIRYO, SALIM},
     (2.60, -13.00, 1.55), (4.36, -11.22, 1.20), 50, "dolly_cu", 2.6)
shot("04b_lampu_tiga_kedip_cu", "lampu_kedip4", {WIRYO},
     (4.68, -11.95, 2.82), (3.70, -10.82, 3.02), 50, "orbit_cu", 2.6)
shot("05a_rina_perhatikan_teras", "rina_perhatikan", {RINA},
     (2.68, -14.95, 1.62), (4.30, -13.18, 1.18), 46, "dolly_cu", 3.3)
shot("05b_anak_ngaji_ujung_gang", "anak_ngaji", {N1, N2, "darto",
     "pak_jumadi", "rina"},
     (-0.35, -7.20, 1.45), (2.50, -8.20, 0.95), 40, "tracking", 3.3)
shot("06a_anak_terakhir_masuk_gang", "anak_masuk", {N1, N2, SALIM},
     (0.20, -14.60, 1.90), (3.35, -11.55, 1.02), 40, "pan_kanan", 3.0)
shot("06b_lampu_kedip_terang_cu", "lampu_kedip6", {SALIM},
     (2.58, -12.05, 2.62), (3.70, -10.82, 3.02), 52, "dolly_cu", 3.0)
shot("07a_rina_kaget_sadar", "rina_kaget", {RINA},
     (2.42, -14.82, 1.55), (4.08, -13.05, 1.20), 50, "dolly_cu", 3.0)
shot("07b_rina_tunjuk_anak_lampu", "rina_tunjuk", {RINA, N1, N2, SALIM},
     (1.10, -15.20, 1.95), (3.90, -12.40, 1.30), 38, "pan_atas", 3.0)
shot("08a_salim_angguk_pelan", "salim_angguk", {SALIM, RINA},
     (1.80, -13.20, 1.55), (3.48, -11.30, 1.20), 48, "dolly_cu", 2.8)
shot("08b_tangan_salim_saklar_cu", "tangan_saklar", {SALIM},
     (2.20, -13.60, 1.10), (3.20, -11.00, 1.45), 50, "dolly_cu", 2.8)
shot("09a_salim_bicara_warung", "salim_bicara", {SALIM, RINA},
     (1.50, -13.65, 1.65), (3.55, -11.25, 1.20), 44, "dolly_cu", 3.6)
shot("09b_lampu_tiga_kedip_anak", "lampu_kedip9", {SALIM, N1, N2},
     (0.30, -15.60, 2.60), (3.60, -11.80, 1.55), 38, "pan_atas", 3.6)
shot("10a_rina_terdiam_teras", "rina_terdiam", {RINA},
     (2.12, -15.22, 1.58), (4.08, -13.30, 1.20), 48, "dolly_cu", 3.0)
shot("10b_anak_sampai_rumah_rina", "anak_sampai_rina",
     {RINA, N1, N2},
     (1.45, -15.55, 1.82), (3.90, -13.30, 1.02), 42, "pan_kanan", 3.0)
shot("11a_mira_tertawa_paham", "mira_tertawa", {MIRA, "bu_ani",
     "bu_wulan"},
     (2.32, 0.52, 1.52), (3.92, 2.02, 1.18), 48, "dolly_cu", 3.3)
shot("11b_warga_tenang_gang", "warga_tenang",
     {SALIM, RINA, WIRYO, N1, N2},
     (0.55, -15.75, 2.05), (4.02, -12.35, 1.02), 40, "pan_kanan", 3.3)
shot("12a_salim_tertawa_pelan", "salim_tertawa", {SALIM, N1, N2},
     (1.82, -13.18, 1.55), (3.48, -11.30, 1.20), 48, "dolly_cu", 3.0)
shot("12b_anak_melambai_lari", "anak_lari", {N1, N2, SALIM, RINA},
     (0.35, -14.55, 1.78), (3.52, -12.10, 1.02), 40, "tracking", 3.0)
shot("13a_mira_bicara_tunjuk_gang_sebelah", "mira_bicara",
     {MIRA, "bu_wulan"},
     (1.80, 0.68, 1.60), (3.85, 2.72, 1.18), 46, "dolly_cu", 3.3)
shot("13b_mira_di_lampu_sebelah", "mira_saklar", {MIRA, N1, N2},
     (2.35, 1.55, 1.20), (3.20, 4.50, 1.50), 46, "dolly_cu", 3.3)
shot("14a_dua_gang_berkedip", "dua_gang_kedip", RAMAI_SET,
     (-1.7, -19.2, 3.8), (2.4, -4.5, 1.4), 38, "pan_atas", 3.6)
shot("14b_anak_sampai_orang_tua_lega", "orang_tua_lega",
     {SALIM, RINA, WIRYO, N1, N2},
     (0.85, -15.95, 2.00), (3.95, -12.80, 1.05), 40, "pan_kanan", 3.6)
shot("15a_gang_magrib_hangat", "gang_hangat", RAMAI_SET,
     (-0.85, -16.9, 2.65), (3.85, -11.85, 1.02), 38, "pan_kanan", 2.4)
shot("15b_lampu_salim_senyum_cu", "lampu_salim_cu", {SALIM},
     (1.70, -13.45, 1.72), (3.62, -11.02, 2.00), 46, "dolly_cu", 2.4)
shot("15c_penutup_atas_gang", "penutup", RAMAI_SET,
     (-0.9, -17.2, 3.4), (3.0, -3.0, 0.9), 34, "zoom_out", 2.4)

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
    """bobot_detik timeline.json Bagian A HANYA bila nama shot-nya
    cocok dengan shot list ini (>= separuh)."""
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
    for nama, jenis, cast, loc, target, lens, gc, b in SHOTS:
        n = max(24, int(round(float(bobot.get(nama, b)) * FPS)))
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

# ---------- lip-sync dialog (chunk 02 Rina, 04 Wiryo, 07 Rina,
# 09 Salim, 11+13 Mira); narasi Bodi mulut tertutup ----------
DIALOG = {RINA: ["02a_rina_heran_tunjuk_lampu",
                 "02b_rina_tanya_salim",
                 "07a_rina_kaget_sadar",
                 "07b_rina_tunjuk_anak_lampu"],
          WIRYO: ["04a_wiryo_sipit_curiga",
                  "04b_lampu_tiga_kedip_cu"],
          SALIM: ["09a_salim_bicara_warung",
                  "09b_lampu_tiga_kedip_anak"],
          MIRA: ["11a_mira_tertawa_paham",
                 "13a_mira_bicara_tunjuk_gang_sebelah",
                 "13b_mira_di_lampu_sebelah"]}
CHUNK_AKTOR = {2: RINA, 4: WIRYO, 7: RINA, 9: SALIM, 11: MIRA,
               13: MIRA}
LIPSYNC = {}
LIPSYNC_MODE = "placeholder-pulsa-dialog"

def _muat_lipsync():
    """Envelope asli bila Bagian A sudah mendarat:
    1) lipsync.json {aktor: [[mulai_detik, "digit0-9"], ...]}
    2) wav voice/asli chunk dialog + mulai_beat timeline.json
       (envelope_dari_wav gaya_asalmula). Selain itu placeholder."""
    global LIPSYNC, LIPSYNC_MODE
    lj = os.path.join(BASE, "lipsync.json")
    if os.path.exists(lj):
        try:
            data = json.load(open(lj))
            alias = {"pak_wiryo": WIRYO}
            LIPSYNC = {alias.get(k, k): [(float(a), str(b))
                                          for a, b in v]
                       for k, v in data.items()}
            LIPSYNC_MODE = "lipsync.json"
            return
        except Exception as e:
            print("LIPSYNC_JSON_GAGAL", e, flush=True)
    mulai = {}
    if isinstance(TJ, dict):
        # format Bagian A: mulai_beat = list, indeks chunk-1
        if isinstance(TJ.get("mulai_beat"), list):
            mulai = {i + 1: float(v)
                     for i, v in enumerate(TJ["mulai_beat"])}
        for kunci in ("mulai_chunk", "chunk_mulai"):
            if not mulai and isinstance(TJ.get(kunci), dict):
                mulai = {int(k): float(v)
                         for k, v in TJ[kunci].items()}
        if not mulai:
            for c in TJ.get("chunks", []) or []:
                if isinstance(c, dict) and "mulai" in c:
                    mulai[int(c.get("chunk", c.get("nomor", 0)))] = \
                        float(c["mulai"])
    if not mulai:
        return
    hasil = {}
    for chunk, aktor in CHUNK_AKTOR.items():
        if chunk not in mulai:
            continue
        # format Bagian A: voice/chunkXX.wav (atempo, sinkron mix)
        pola = [os.path.join(BASE, "voice", f"chunk{chunk:02d}.wav"),
                os.path.join(BASE, "voice", "asli",
                             f"*{chunk:02d}*.wav"),
                os.path.join(BASE, "audio", f"*{chunk:02d}*.wav")]
        berkas = []
        for pat in pola:
            berkas = sorted(glob.glob(pat))
            if berkas:
                break
        if not berkas:
            continue
        try:
            env = G.envelope_dari_wav(berkas[0], FPS)
        except Exception as e:
            print("ENVELOPE_GAGAL", berkas[0], e, flush=True)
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
    # placeholder: pulsa suku kata + jeda kata selama shot dialog
    # aktor ini (mulut bergerak mengikuti kata sampai VO asli ada)
    for shot_nama in DIALOG.get(nama, ()):
        a, b = T(shot_nama), T(shot_nama, 1)
        if a <= tg < b:
            fasa = _fase(nama + shot_nama) * 6.28
            kata = 0.5 + 0.5 * math.sin(tg * 2 * math.pi * 0.9 + fasa)
            if kata < 0.22:
                return 0.0
            suku = abs(math.sin(tg * 2 * math.pi * 3.6 + fasa)) ** 1.4
            return min(1.0, 0.18 + 0.82 * suku) * _ss((kata - 0.22) / 0.3)
    return 0.0

# ---------- perjalanan absolut kontinu antar-shot ----------
# Salim: post saklar (3,42;-11,25) <-> langkah pandang ujung gang
# (3,66;-10,95) <-> sapa warga (3,85;-11,85). Jarak root ke tiang
# >= 0,55 (kepala r0,44 + tiang r0,045 tidak menembus).
JALUR_SALIM = Jalur([(3.42, -11.25, 0.02), (3.48, -10.88, 0.02),
                     (3.70, -12.05, 0.02)])
_s_salim = pchip([
    (T("01a_atas_desa_magrib_gang"), 0.0),
    (T("03a_salim_senyum_tiang", 1), 0.0),
    (T("03b_salim_pandang_ujung_gang", 0.45), JALUR_SALIM.cum[1]),
    (T("04a_wiryo_sipit_curiga", 0.5), JALUR_SALIM.cum[1]),
    (T("06a_anak_terakhir_masuk_gang", 0.35), 0.0),
    (T("08a_salim_angguk_pelan", 1), 0.0),
    (T("09b_lampu_tiga_kedip_anak", 1), 0.0),
    (T("10b_anak_sampai_rumah_rina", 1), 0.0),
    (T("11b_warga_tenang_gang", 0.4), JALUR_SALIM.cum[2]),
    (T("12a_salim_tertawa_pelan", 0.3), JALUR_SALIM.cum[1]),
    (T("14b_anak_sampai_orang_tua_lega", 0.4), 0.0),
    (T("15b_lampu_salim_senyum_cu", 0.3), 0.0),
    (T("15c_penutup_atas_gang", 1), 0.0),
])
# Rina: teras (4,35;-13,25) <-> maju heran/kaget (4,12;-12,95)
JALUR_RINA = Jalur([(4.02, -12.90, 0.02), (4.05, -13.45, 0.02),
                    (3.80, -13.70, 0.02)])
_s_rina = pchip([
    (T("01a_atas_desa_magrib_gang"), 0.0),
    (T("02b_rina_tanya_salim", 1), 0.0),
    (T("05a_rina_perhatikan_teras", 0.4), JALUR_RINA.cum[1]),
    (T("07a_rina_kaget_sadar", 0.35), 0.0),
    (T("10a_rina_terdiam_teras", 0.4), JALUR_RINA.cum[1]),
    (T("10b_anak_sampai_rumah_rina", 0.6), JALUR_RINA.cum[2]),
    (T("15c_penutup_atas_gang", 1), JALUR_RINA.cum[2]),
])
# Wiryo: dekat rumah_03 (4,58;-10,95) <-> warga (4,62;-12,15)
JALUR_WIRYO = Jalur([(4.34, -11.20, 0.02), (4.22, -11.50, 0.02)])
_s_wiryo = pchip([
    (T("01a_atas_desa_magrib_gang"), 0.0),
    (T("11b_warga_tenang_gang", 0.4), JALUR_WIRYO.cum[1]),
    (T("14b_anak_sampai_orang_tua_lega", 0.5), JALUR_WIRYO.cum[1]),
    (T("15c_penutup_atas_gang", 1), JALUR_WIRYO.cum[1]),
])
# Mira: warung/jemuran (3,95;2,0) -> bicara (3,85;2,85) -> saklar
# lampu sebelah (3,42;4,22). Jauh dari jemuran bu_wulan (4,15;3,2):
# jalur x<=3,85 saat y~3,2 (jarak >= 0,75).
JALUR_MIRA = Jalur([(3.95, 2.00, 0.02), (3.85, 2.85, 0.02),
                    (3.42, 4.22, 0.02)])
_s_mira = pchip([
    (T("01a_atas_desa_magrib_gang"), 0.0),
    (T("11a_mira_tertawa_paham", 1), 0.0),
    (T("13a_mira_bicara_tunjuk_gang_sebelah", 1),
     JALUR_MIRA.cum[1]),
    (T("13b_mira_di_lampu_sebelah", 0.45), JALUR_MIRA.cum[2]),
    (T("15c_penutup_atas_gang", 1), JALUR_MIRA.cum[2]),
])
# Anak ngaji: ujung gang utara (lajur x2,42 tepi jalan, barat tiang
# lampu) -> masuk gang -> rumah Rina; anak2 lari pulang ke utara
# 12b lalu kembali selatan 14b. Lajur menghindari gerobak (3,1;-5,6),
# pak_jumadi (3,9;-7,3), rina antri (2,55;-7,55: anak x2,42 y-7,55
# jarak 0,13! -> lajur digeser x2,30 dan rina antri tetap; audit
# jarak antar-aktor memeriksa), tiang lampu (2,95;-10,8).
JALUR_N1 = Jalur([(2.42, -7.80, 0.02), (2.38, -9.60, 0.02),
                  (2.35, -11.30, 0.02), (3.30, -11.95, 0.02),
                  (3.45, -13.15, 0.02)])
_s_n1 = pchip([
    (T("01a_atas_desa_magrib_gang"), 0.0),
    (T("05b_anak_ngaji_ujung_gang", 0.15), 0.0),
    (T("05b_anak_ngaji_ujung_gang", 1), JALUR_N1.cum[1]),
    (T("06a_anak_terakhir_masuk_gang", 0.55), JALUR_N1.cum[3]),
    (T("07b_rina_tunjuk_anak_lampu", 0.6), JALUR_N1.cum[4]),
    (T("10b_anak_sampai_rumah_rina", 0.7), JALUR_N1.cum[4]),
    (T("12b_anak_melambai_lari", 0.3), JALUR_N1.cum[4]),
    (T("12b_anak_melambai_lari", 1), JALUR_N1.cum[3] + 0.55),
    (T("14b_anak_sampai_orang_tua_lega", 0.6), JALUR_N1.cum[4]),
    (T("15c_penutup_atas_gang", 1), JALUR_N1.cum[4]),
])
JALUR_N2 = Jalur([(2.90, -8.35, 0.02), (2.62, -9.95, 0.02),
                  (2.35, -11.55, 0.02), (3.45, -12.20, 0.02),
                  (4.05, -12.70, 0.02)])
_s_n2 = pchip([
    (T("01a_atas_desa_magrib_gang"), 0.0),
    (T("05b_anak_ngaji_ujung_gang", 0.15), 0.0),
    (T("05b_anak_ngaji_ujung_gang", 1), JALUR_N2.cum[1]),
    (T("06a_anak_terakhir_masuk_gang", 0.95), JALUR_N2.cum[3]),
    (T("10b_anak_sampai_rumah_rina", 0.7), JALUR_N2.cum[4]),
    (T("12b_anak_melambai_lari", 0.25), JALUR_N2.cum[4]),
    (T("12b_anak_melambai_lari", 1), JALUR_N2.cum[1]),
    (T("14b_anak_sampai_orang_tua_lega", 0.7), JALUR_N2.cum[3]),
    (T("15c_penutup_atas_gang", 1), JALUR_N2.cum[3]),
])
PERJALANAN = {SALIM: (JALUR_SALIM, _s_salim),
              RINA: (JALUR_RINA, _s_rina),
              WIRYO: (JALUR_WIRYO, _s_wiryo),
              MIRA: (JALUR_MIRA, _s_mira),
              N1: (JALUR_N1, _s_n1), N2: (JALUR_N2, _s_n2)}

def _turunan(f, tg):
    return (f(tg + 0.05) - f(tg - 0.05)) / 0.1

# ---------- manusia: jalan santai kontinu, fase dari jarak ----------
def manusia_pose(r, s, v, tg):
    _pose_berdiri(r); d = _parts(r)
    amp = min(1.0, abs(v) / 0.34)
    if amp > 0.03:
        ph = math.pi * s / 0.34
        fase, kos = math.sin(ph), math.cos(ph)
        d["kaki_kiri"].rotation_euler = \
            (math.radians(30 * fase * amp), 0, 0)
        d["kaki_kanan"].rotation_euler = \
            (math.radians(-30 * fase * amp), 0, 0)
        d["lengan_kiri"].rotation_euler = \
            (math.radians(-20 * fase * amp), math.radians(22), 0)
        d["lengan_kanan"].rotation_euler = \
            (math.radians(20 * fase * amp), math.radians(-22), 0)
        for k, phk in (("lutut_kiri", ph), ("lutut_kanan", ph + math.pi)):
            if k in d:
                d[k].rotation_euler = \
                    (math.radians(34 * max(0.0, math.cos(phk)) * amp), 0, 0)
        d["badan"].location = \
            (0, 0, 0.55 + (0.028 * abs(kos) - 0.010) * amp)
        d["badan"].rotation_euler = \
            (math.radians(6 * amp), 0,
             math.radians(3.5 * fase * amp))
        d["kepala"].rotation_euler = (
            math.radians(-3 * amp + 3 * math.sin(ph - 0.7) * amp), 0,
            math.radians(-4.5 * fase * amp))
    else:
        napas = math.sin(tg * 2 * math.pi * 0.28)
        d["badan"].location = (0, 0, 0.55 + 0.008 * napas)
        d["badan"].scale = (1 + 0.012 * napas, 1 + 0.012 * napas,
                            1 - 0.010 * napas)
        d["badan"].rotation_euler = \
            (0, 0, math.radians(1.6 * math.sin(tg * 0.9)))
        d["kepala"].rotation_euler = (
            math.radians(2.5 * math.sin(tg * 0.7 + 1.0)), 0,
            math.radians(4.0 * math.sin(tg * 0.55)))
        ayun = math.sin(tg * 2 * math.pi * 0.28 + 0.6)
        d["lengan_kiri"].rotation_euler = \
            (math.radians(5 * ayun), math.radians(20), 0)
        d["lengan_kanan"].rotation_euler = \
            (math.radians(-5 * ayun), math.radians(-20), 0)
    return amp

# arah hadap diam per jenis (0=selatan, 90=timur, -90=barat ke
# jalan/kamera, 180=utara). Jalan: hadap mengikuti jalur.
HADAP = {
    "atas_desa": {SALIM: -70, RINA: -45, MIRA: -40, WIRYO: -60},
    "lampu_kedip1": {SALIM: -70},
    "rina_heran": {RINA: -55},
    "rina_tanya": {RINA: -78, SALIM: -35},
    "salim_senyum": {SALIM: -62},
    "salim_pandang": {SALIM: 165},
    "wiryo_sipit": {WIRYO: -55, SALIM: -60},
    "lampu_kedip4": {WIRYO: -70},
    "rina_perhatikan": {RINA: -32},
    "anak_ngaji": {N1: 0, N2: 0},
    "anak_masuk": {SALIM: -82},
    "lampu_kedip6": {SALIM: -72},
    "rina_kaget": {RINA: -50},
    "rina_tunjuk": {RINA: -45, SALIM: -45},
    "salim_angguk": {SALIM: -55, RINA: -45},
    "tangan_saklar": {SALIM: -105},
    "salim_bicara": {SALIM: -38, RINA: -45},
    "lampu_kedip9": {SALIM: -80},
    "rina_terdiam": {RINA: -55},
    "anak_sampai_rina": {RINA: -35},
    "mira_tertawa": {MIRA: -52},
    "warga_tenang": {SALIM: -55, RINA: -40, WIRYO: -65},
    "salim_tertawa": {SALIM: -58},
    "anak_lari": {SALIM: -60, RINA: -40},
    "mira_bicara": {MIRA: -30},
    "mira_saklar": {MIRA: -105},
    "dua_gang_kedip": {SALIM: -45, MIRA: -60, RINA: -35, WIRYO: -45},
    "orang_tua_lega": {SALIM: -55, RINA: -40, WIRYO: -65},
    "gang_hangat": {SALIM: -60, RINA: -45, MIRA: -70, WIRYO: -60},
    "lampu_salim_cu": {SALIM: -72},
    "penutup": {SALIM: -45, MIRA: -60, RINA: -35, WIRYO: -45},
}

def manusia_update(tg, jenis):
    for n, r in AM.items():
        if n in PERJALANAN:
            jalur, fs = PERJALANAN[n]
            s, v = fs(tg), _turunan(fs, tg)
            (x, y, z), heading = jalur.pos(s)
            r.location = (x, y, z)
            manusia_pose(r, s, v, tg + _fase(n) * 7)
            pa = jalur.pos(fs(tg - 0.06))[0]
            pb = jalur.pos(fs(tg + 0.06))[0]
            vx, vy = (pb[0] - pa[0]) / 0.12, (pb[1] - pa[1]) / 0.12
            if math.hypot(vx, vy) > 0.30:
                r.rotation_euler = (0, 0, math.atan2(vx, -vy))
            else:
                r.rotation_euler = (0, 0, math.radians(
                    HADAP.get(jenis, {}).get(n, -50)))
        elif n in POST:
            x, y, z, hadap, duduk = POST[n]
            r.location = (x, y, z)
            r.rotation_euler = (0, 0, math.radians(hadap))
            manusia_pose(r, 0.0, 0.0, tg + _fase(n) * 4.07)
            if duduk:
                _pose_duduk(r, duduk)
        else:
            r.location, r.rotation_euler = AM_BASE[n]
            manusia_pose(r, 0.0, 0.0, tg)

# ---------- pose halus mengalir: pose_seq_halus gaya_asalmula
# transisi 0,45 dtk smootherstep + gerak mikro (tidak menyentak) --
def _P(expr, lk, rk, kepala, condong=3, skala=(1, 1, 1)):
    return {"expr": expr,
            "lengan_kiri_rot": (lk[0], lk[1], 0),
            "lengan_kanan_rot": (rk[0], rk[1], 0),
            "kepala_rot": (kepala[0], 0, kepala[1]),
            "badan_rot": (condong, 0, 0),
            "badan_scale": skala}
P_DIAM = _P("senyum", (-8, 12), (-8, -12), (2, 4), 2)
P_NETRAL = _P("netral", (-8, 12), (-8, -12), (3, -5), 2)
P_SENYUM_MISTERI = _P("senyum", (-14, 14), (-30, -18), (-4, 8), 2)
P_TANGAN_SAKLAR = _P("senyum", (-10, 14), (-64, -8), (6, -10), 5)
P_TANGAN_SAKLAR2 = _P("senyum", (-10, 14), (-58, -14), (3, -6), 4)
P_TUNJUK_ATAS = _P("kaget", (-20, 14), (-35, -118), (-16, -8), 4)
P_TUNJUK = _P("kaget", (-20, 14), (-88, -4), (-6, -8), 6)
P_TUNJUK_SENYUM = _P("senyum", (-20, 14), (-88, -4), (-8, -6), 5)
P_TUNJUK_UTARA = _P("senyum", (-16, 12), (-86, -4), (-4, -12), 5)
P_TANGAN_MULUT = _P("kaget", (-24, 10), (-122, 24), (-6, -10), 4)
P_TANGAN_PIPI = _P("kaget", (-30, 10), (-118, 24), (4, 6), 2)
P_GARUK = _P("kaget", (-25, 25), (-162, -42), (8, -12), 5)
P_SIPIT = _P("netral", (-34, 8), (-34, -8), (5, -7), 9)
P_HITUNG = _P("kaget", (-26, 8), (-80, -6), (-12, 6), 6)
P_BAHU = _P("netral", (-28, 56), (-28, -56), (2, -8), 2)
P_TANGAN_DADA = _P("senyum", (-48, 10), (-48, -10), (6, 8), 4)
P_HARU = _P("senyum", (-44, 8), (-36, -8), (9, 10), 5)
P_TERTAWA = _P("tertawa", (-20, 122), (-20, -122), (-13, 7), -3,
               (1.05, 1.05, 0.95))
P_TERTAWA_PELAN = _P("tertawa", (-26, 72), (-26, -72), (-9, 6), -2,
                     (1.04, 1.04, 0.96))
P_ANGKAT_DUA = _P("senyum", (-16, 124), (-16, -124), (-10, 6), 2)
P_BICARA = _P("senyum", (-30, 22), (-62, -20), (0, -7), 5)
P_BICARA2 = _P("senyum", (-58, 26), (-28, -24), (2, 7), 5)
P_LAMBAI = _P("senyum", (-18, 14), (-32, -128), (-6, 6), 2)
P_LAMBAI2 = _P("senyum", (-18, 14), (-52, -104), (-4, -4), 2)
P_ANGGUK = _P("senyum", (-26, 12), (-26, -12), (9, 0), 4)
P_PANDANG_JAUH = _P("senyum", (-12, 14), (-12, -14), (-7, 5), 1)
P_SAPU_A = _P("senyum", (-48, 18), (-30, -14), (16, 6), 12)
P_SAPU_B = _P("senyum", (-28, 14), (-50, -18), (16, -6), 12)
P_JEMUR_A = _P("senyum", (-128, 24), (-70, -20), (-12, 6), 2)
P_JEMUR_B = _P("senyum", (-70, 20), (-128, -24), (-12, -6), 2)
P_LAYANI_A = _P("senyum", (-66, 16), (-40, -16), (10, 5), 8)
P_LAYANI_B = _P("senyum", (-40, 16), (-78, -12), (6, -6), 8)
P_TENDANG = _P("tertawa", (-30, 55), (-30, -55), (4, 8), 6)

SEQ = {
    "atas_desa": {SALIM: [(1.0, P_TANGAN_SAKLAR), (0.95, P_SENYUM_MISTERI)],
                  RINA: [(0.95, P_TANGAN_PIPI), (0.9, P_DIAM)],
                  MIRA: [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)],
                  WIRYO: [(0.95, P_DIAM), (0.9, P_SIPIT)]},
    "lampu_kedip1": {SALIM: [(0.95, P_TANGAN_SAKLAR),
                             (0.9, P_TANGAN_SAKLAR2)]},
    "rina_heran": {RINA: [(0.7, P_NETRAL), (0.9, P_TUNJUK_ATAS),
                          (0.85, P_TANGAN_PIPI)]},
    "rina_tanya": {RINA: [(0.9, P_BICARA), (0.85, P_TUNJUK),
                          (0.9, P_BICARA2)],
                   SALIM: [(0.95, P_SENYUM_MISTERI), (0.9, P_DIAM)]},
    "salim_senyum": {SALIM: [(1.0, P_SENYUM_MISTERI),
                             (0.95, P_TANGAN_SAKLAR),
                             (0.95, P_SENYUM_MISTERI)]},
    "salim_pandang": {SALIM: [(1.0, P_PANDANG_JAUH),
                              (0.95, P_SENYUM_MISTERI)]},
    "wiryo_sipit": {WIRYO: [(0.85, P_SIPIT), (0.85, P_HITUNG),
                            (0.85, P_GARUK)],
                    SALIM: [(0.95, P_DIAM), (0.9, P_SENYUM_MISTERI)]},
    "lampu_kedip4": {WIRYO: [(0.9, P_HITUNG), (0.9, P_SIPIT)]},
    "rina_perhatikan": {RINA: [(1.0, P_TANGAN_PIPI),
                               (0.95, P_PANDANG_JAUH)]},
    "anak_masuk": {SALIM: [(0.95, P_TANGAN_SAKLAR),
                           (0.9, P_TANGAN_SAKLAR2)]},
    "lampu_kedip6": {SALIM: [(0.95, P_TANGAN_SAKLAR),
                             (0.9, P_TANGAN_SAKLAR2)]},
    "rina_kaget": {RINA: [(0.65, P_NETRAL), (1.0, P_TANGAN_MULUT),
                          (0.9, P_TUNJUK_ATAS)]},
    "rina_tunjuk": {RINA: [(0.9, P_TUNJUK), (0.9, P_TUNJUK_ATAS),
                           (0.9, P_TUNJUK_SENYUM)],
                    SALIM: [(0.95, P_SENYUM_MISTERI), (0.9, P_ANGGUK)]},
    "salim_angguk": {SALIM: [(0.95, P_SENYUM_MISTERI),
                             (0.9, P_ANGGUK), (0.95, P_SENYUM_MISTERI)],
                     RINA: [(0.95, P_TANGAN_DADA), (0.9, P_HARU)]},
    "tangan_saklar": {SALIM: [(1.0, P_TANGAN_SAKLAR),
                              (0.95, P_TANGAN_SAKLAR2)]},
    "salim_bicara": {SALIM: [(0.9, P_BICARA), (0.9, P_TUNJUK_UTARA),
                             (0.9, P_BICARA2)],
                     RINA: [(0.95, P_TANGAN_DADA), (0.9, P_HARU)]},
    "lampu_kedip9": {SALIM: [(0.95, P_TANGAN_SAKLAR),
                             (0.9, P_SENYUM_MISTERI)]},
    "rina_terdiam": {RINA: [(1.05, P_HARU), (1.0, P_TANGAN_DADA)]},
    "anak_sampai_rina": {RINA: [(0.95, P_TANGAN_DADA),
                                (0.9, P_ANGKAT_DUA),
                                (0.95, P_TANGAN_DADA)]},
    "mira_tertawa": {MIRA: [(0.9, P_TERTAWA), (0.55, P_ANGKAT_DUA),
                            (0.95, P_TERTAWA)]},
    "warga_tenang": {SALIM: [(0.95, P_DIAM), (0.9, P_ANGGUK)],
                     RINA: [(0.95, P_TANGAN_DADA), (0.9, P_DIAM)],
                     WIRYO: [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)]},
    "salim_tertawa": {SALIM: [(0.95, P_TERTAWA_PELAN),
                              (0.9, P_SENYUM_MISTERI),
                              (0.95, P_TERTAWA_PELAN)]},
    "anak_lari": {SALIM: [(0.9, P_LAMBAI), (0.75, P_LAMBAI2)],
                  RINA: [(0.9, P_LAMBAI), (0.75, P_LAMBAI2)]},
    "mira_bicara": {MIRA: [(0.9, P_BICARA), (0.9, P_TUNJUK_UTARA),
                           (0.9, P_BICARA2)]},
    "mira_saklar": {MIRA: [(0.95, P_TANGAN_SAKLAR),
                           (0.9, P_TANGAN_SAKLAR2),
                           (0.95, P_TUNJUK_SENYUM)]},
    "dua_gang_kedip": {SALIM: [(0.95, P_TANGAN_SAKLAR),
                               (0.9, P_LAMBAI)],
                       MIRA: [(0.95, P_TANGAN_SAKLAR),
                              (0.9, P_LAMBAI)],
                       RINA: [(0.95, P_TANGAN_DADA), (0.9, P_DIAM)],
                       WIRYO: [(0.95, P_DIAM), (0.9, P_ANGGUK)]},
    "orang_tua_lega": {SALIM: [(0.95, P_ANGGUK), (0.9, P_DIAM)],
                       RINA: [(0.95, P_TANGAN_DADA), (0.9, P_HARU)],
                       WIRYO: [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)]},
    "gang_hangat": {SALIM: [(0.9, P_LAMBAI), (0.75, P_LAMBAI2)],
                    RINA: [(0.9, P_LAMBAI), (0.75, P_LAMBAI2)],
                    MIRA: [(0.9, P_LAMBAI), (0.75, P_LAMBAI2)],
                    WIRYO: [(0.95, P_DIAM), (0.9, P_ANGGUK)]},
    "lampu_salim_cu": {SALIM: [(1.0, P_SENYUM_MISTERI),
                               (0.95, P_TANGAN_SAKLAR)]},
    "penutup": {SALIM: [(0.9, P_LAMBAI), (0.75, P_LAMBAI2),
                        (0.95, P_DIAM)],
                MIRA: [(0.9, P_LAMBAI), (0.75, P_LAMBAI2),
                       (0.95, P_DIAM)],
                RINA: [(0.95, P_TANGAN_DADA), (0.9, P_DIAM)],
                WIRYO: [(0.95, P_DIAM), (0.9, P_ANGGUK)]},
}
SEQ_AMBIENT = {
    "bu_ani": [(0.7, P_SAPU_A), (0.7, P_SAPU_B)],
    "pak_bambang": [(0.85, P_BICARA), (0.8, P_TERTAWA_PELAN),
                    (0.85, P_BICARA2)],
    "budi": [(0.85, P_BICARA2), (0.8, P_TANGAN_DADA),
             (0.85, P_BICARA)],
    "yati": [(0.85, P_TANGAN_DADA), (0.8, P_BICARA), (0.85, P_DIAM)],
    "pak_jumadi": [(0.75, P_LAYANI_A), (0.75, P_LAYANI_B),
                   (0.8, P_BICARA)],
    "rina": [(0.8, P_ANGKAT_DUA), (0.85, P_TANGAN_DADA),
             (0.75, P_TERTAWA_PELAN)],
    "bu_wulan": [(0.85, P_JEMUR_A), (0.85, P_JEMUR_B)],
    "anak_bima": [(0.75, P_TENDANG), (0.85, P_ANGKAT_DUA)],
    "anak_sinta": [(0.85, P_TERTAWA_PELAN), (0.75, P_TENDANG)],
    "mbah_karto": [(0.95, P_DIAM), (0.9, P_BICARA), (0.95, P_HARU)],
    "wati": [(0.9, P_TANGAN_DADA), (0.85, P_BICARA)],
    "rahmat": [(0.95, P_DIAM), (0.9, P_BICARA)],
    "joko": [(0.85, P_ANGKAT_DUA), (0.9, P_TERTAWA_PELAN)],
    "agus": [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)],
    "sari": [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)],
    "darto": [(0.9, P_DIAM), (0.85, P_BICARA2)],
    "lastri": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
    "lurah": [(0.95, P_BICARA), (0.95, P_DIAM)],
    "haji": [(1.0, P_TANGAN_DADA), (0.95, P_DIAM)],
    "pak_joyo": [(0.95, P_DIAM), (0.9, P_ANGGUK)],
    N1: [(0.85, P_BICARA), (0.8, P_TERTAWA_PELAN)],
    N2: [(0.85, P_TERTAWA_PELAN), (0.85, P_ANGGUK)],
    SALIM: [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)],
    RINA: [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)],
    MIRA: [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)],
    WIRYO: [(0.95, P_DIAM), (0.9, P_TANGAN_DADA)],
}
BOB_JENIS = {"mira_tertawa": {MIRA: 1.0},
             "salim_tertawa": {SALIM: 0.55}}

def terapkan_pose_halus(r, seq, t, tg, bob=0.0):
    """pose_seq_halus gaya_asalmula (transisi 0,45 dtk) diterapkan
    lewat cache rig; gerak mikro napas/goyang selalu ada."""
    p = G.pose_seq_halus(seq, G.waktu_halus(t, periode=1.8,
                                           kekuatan=0.35),
                         transisi=G.TRANSISI_POSE_HALUS)
    d = _parts(r)
    # aktor duduk (kursi warung/pos ronda): pose halus hanya
    # lengan/kepala/ekspresi, dudukan+kaki+kain tidak direset
    duduk = d["badan"].location.z > 0.62
    simpan = None
    if duduk:
        simpan = (tuple(d["badan"].location),
                  {k: (tuple(d[k].location),
                       tuple(d[k].rotation_euler))
                   for k in ("kaki_kiri", "kaki_kanan",
                             "sarung_grup", "rok_grup",
                             "celana_grup") if k in d})
    _pose_berdiri(r)
    if simpan:
        d["badan"].location = simpan[0]
        for k, (loc, rot) in simpan[1].items():
            d[k].location, d[k].rotation_euler = loc, rot
    _set_expr(r, p.get("expr", "senyum"))
    napas = math.sin(tg * 2 * math.pi * 0.28 + _fase(r.name) * 6.28)
    if not duduk:
        d["badan"].location = (0, 0, 0.55 + 0.008 * napas)
    rot = p.get("badan_rot", (0, 0, 0))
    d["badan"].rotation_euler = tuple(math.radians(v) for v in (
        rot[0], rot[1], rot[2] + 1.6 * math.sin(tg * 0.9)))
    skala = p.get("badan_scale", (1, 1, 1))
    sx = skala[0] * (1 + 0.012 * napas)
    sz = skala[2] * (1 - 0.010 * napas)
    if bob:   # tertawa: perut bergoyang + badan memantul kecil
        g = math.sin(tg * 2 * math.pi * 2.6)
        sx *= 1 + 0.028 * g * bob
        sz *= 1 - 0.022 * g * bob
        d["badan"].location.z += abs(g) * 0.016 * bob
    d["badan"].scale = (sx, sx, sz)
    kepala = p.get("kepala_rot", (0, 0, 0))
    d["kepala"].rotation_euler = (
        math.radians(kepala[0] + 1.4 * math.sin(tg * 1.15 + 1.0)),
        0, math.radians(kepala[2] + 1.7 * math.sin(tg * 0.8)))
    for kunci, bagian in (("lengan_kiri_rot", "lengan_kiri"),
                          ("lengan_kanan_rot", "lengan_kanan")):
        if kunci in p:
            v = p[kunci]
            d[bagian].rotation_euler = tuple(
                math.radians(x) for x in v)
    # siku menekuk halus mengikuti lengan (rigging)
    for kunci, siku in (("lengan_kiri_rot", "siku_kiri"),
                        ("lengan_kanan_rot", "siku_kanan")):
        if siku in d and kunci in p:
            angkat = max(0.0, -p[kunci][0]) / 130.0
            d[siku].rotation_euler = (
                math.radians(-14 - 26 * angkat
                             + 5 * math.sin(tg * 1.9)), 0, 0)

def gerak(jenis, t, u, nama, tg, cast):
    seqs = SEQ.get(jenis, {})
    for n in cast:
        if n in SEMBUNYI_SELALU or n not in AM:
            continue
        r = AM[n]
        v = abs(_turunan(PERJALANAN[n][1], tg)) if n in PERJALANAN \
            else 0.0
        if n in seqs and v <= 0.08:
            terapkan_pose_halus(r, seqs[n], t, tg,
                                BOB_JENIS.get(jenis, {}).get(n, 0.0))
        elif n in seqs:
            # sedang jalan: kaki/lengan ayun manusia_pose tetap,
            # ekspresi + kepala mengikuti pose halus
            p = G.pose_seq_halus(seqs[n], t,
                                 transisi=G.TRANSISI_POSE_HALUS)
            _set_expr(r, p.get("expr", "senyum"))
            kepala = p.get("kepala_rot", (0, 0, 0))
            _parts(r)["kepala"].rotation_euler = (
                math.radians(kepala[0]), 0, math.radians(kepala[2]))
            if jenis == "anak_lari" or (jenis == "anak_sampai_rina"
                                        and n in (N1, N2)):
                pass
        elif n in SEQ_AMBIENT and v <= 0.08:
            offset = _fase(n) * 4.03
            bob = 0.6 if n in ("pak_bambang", "anak_sinta") else 0.0
            terapkan_pose_halus(r, SEQ_AMBIENT[n], tg + offset, tg, bob)
        elif n in (N1, N2) and jenis in ("anak_lari", "anak_masuk",
                                         "anak_ngaji",
                                         "anak_sampai_rina"):
            # anak melambai sambil jalan/lari: lengan kanan terangkat
            d = _parts(r)
            g = math.sin(tg * 2 * math.pi * 2.2 + _fase(n) * 6.28)
            if jenis == "anak_lari" or u > 0.45:
                d["lengan_kanan"].rotation_euler = (
                    math.radians(-32), math.radians(-118 + 8 * g), 0)
                _set_expr(r, "tertawa" if jenis == "anak_lari"
                          else "senyum")
    for o in GIGI:
        _sembunyi(o, True)

# ---------- lampu gang: kedip tepat tiga kali ----------
# Material bohlam/halo/filamen diklon per lampu (bawaan still
# berbagi satu material) supaya dua gang bisa berkedip bergantian.
LAMPU = {}
for _kunci, _root_nama in (("salim", "SL_lampu_gang_salim"),
                           ("mira", "SL_lampu_gang_mira")):
    _root = bpy.data.objects.get(_root_nama)
    _bagian = {}
    for _o in _root.children_recursive:
        _dasar = _o.name.split('.')[0]
        for _suf in ("_bohlam", "_halo", "_filamen", "_tuas_saklar",
                     "_knop_saklar", "_cahaya"):
            # cocok PERSIS: endswith("_bohlam") ikut menangkap
            # "_dudukan_bohlam" (soket) sehingga klon material
            # mendarat di soket dan bohlam asli tetap menyala
            # terang saat kedip (ketahuan QA dispatch Bagian C,
            # piksel bohlam 255,255,196 di pusat celupan).
            if _dasar == f"{_root_nama}{_suf}":
                _bagian[_suf[1:]] = _o
    for _suf in ("bohlam", "halo", "filamen"):
        _o = _bagian.get(_suf)
        if _o and _o.data.materials:
            _o.data = _o.data.copy()
            _m = _o.data.materials[0].copy()
            _m.name = f"SL_{_suf}_{_kunci}"
            _o.data.materials[0] = _m
            _bagian[_suf + "_mat"] = _m
            _bagian[_suf + "_skala"] = tuple(_o.scale)
    _cahaya = _bagian.get("cahaya")
    LAMPU[_kunci] = {"root": _root, "bagian": _bagian,
                     "energi": _cahaya.data.energy if _cahaya else 26.0,
                     "tuas_loc": tuple(_bagian["tuas_saklar"].location)
                     if "tuas_saklar" in _bagian else None,
                     "knop_loc": tuple(_bagian["knop_saklar"].location)
                     if "knop_saklar" in _bagian else None}
print("LAMPU", {k: sorted(v["bagian"]) for k, v in LAMPU.items()},
      flush=True)

# peristiwa kedip: (lampu, shot, u_mulai, u_selesai, terang_sesudah)
# Tiga celupan dalam jendela; sinkron narasi chunk 1/4/6/9/14.
KEDIP = [
    ("salim", "01b_lampu_berkedip_cu", 0.32, 0.88, 1.0),
    ("salim", "04b_lampu_tiga_kedip_cu", 0.14, 0.68, 1.0),
    ("salim", "06b_lampu_kedip_terang_cu", 0.28, 0.80, 1.28),
    ("salim", "09b_lampu_tiga_kedip_anak", 0.24, 0.78, 1.0),
    ("salim", "14a_dua_gang_berkedip", 0.06, 0.44, 1.0),
    ("mira", "14a_dua_gang_berkedip", 0.54, 0.92, 1.0),
]

def faktor_lampu(kunci, tg):
    """1 = menyala normal; celupan ke ~0,08 tepat tiga kali per
    peristiwa kedip; sesudah kedip chunk 6 menyala lebih terang."""
    f = 1.0
    for lampu, shot_nama, u0, u1, terang in KEDIP:
        if lampu != kunci:
            continue
        a, b = T(shot_nama, u0), T(shot_nama, u1)
        if a <= tg <= b:
            # tiga celupan: pusat di 1/6, 3/6, 5/6 jendela
            u = (tg - a) / max(1e-6, b - a)
            celup = 0.0
            for pusat in (1 / 6, 3 / 6, 5 / 6):
                d = abs(u - pusat) / (1 / 6)
                if d < 1.0:
                    celup = max(celup, 0.5 + 0.5 * math.cos(
                        math.pi * d))
            f = min(f, 1.0 - 0.92 * celup)
        elif terang > 1.0 and tg > b and tg < T(shot_nama, 1) + 2.0:
            f = max(f, terang)
    return f

def lampu_update(tg):
    for kunci, data in LAMPU.items():
        f = faktor_lampu(kunci, tg)
        b = data["bagian"]
        if "cahaya" in b:
            b["cahaya"].data.energy = data["energi"] * f
        for suf, emit0 in (("bohlam", 3.2), ("filamen", 4.0),
                           ("halo", 1.4)):
            m = b.get(suf + "_mat")
            if m:
                bs = [n for n in m.node_tree.nodes
                      if n.type == 'BSDF_PRINCIPLED'][0]
                bs.inputs["Emission Strength"].default_value = \
                    emit0 * f * f
                if suf in ("bohlam", "filamen"):
                    # bohlam padam benar-benar gelap saat kedip
                    dasar = (1.0, 0.80, 0.45) if suf == "bohlam" \
                        else (1.0, 0.62, 0.20)
                    k = 0.04 + 0.96 * min(1.0, f)
                    bs.inputs["Base Color"].default_value = \
                        (dasar[0] * k, dasar[1] * k, dasar[2] * k, 1)
                if suf == "halo":
                    bs.inputs["Alpha"].default_value = 0.10 * f
            o = b.get(suf)
            if o and suf == "halo":
                s0 = b["halo_skala"]
                k = 0.42 + 0.38 * f
                o.scale = (s0[0] * k, s0[1] * k, s0[2] * k)
        # tuas+knop saklar bergerak mengikuti kedip (tangan penjaga)
        tekan = 1.0 - min(1.0, f)
        if "tuas_saklar" in b and data["tuas_loc"]:
            loc = data["tuas_loc"]
            b["tuas_saklar"].location = (loc[0], loc[1],
                                         loc[2] - 0.018 * tekan)
        if "knop_saklar" in b and data["knop_loc"]:
            loc = data["knop_loc"]
            b["knop_saklar"].location = (loc[0], loc[1],
                                         loc[2] - 0.022 * tekan)

# ---------- hewan ramai hidup (pola Joyo) ----------
def _rm(nama):
    return bpy.data.objects.get(nama)
HEWAN_BASE = {}
for _n in ("RM_kucing_1", "RM_kucing_2", "RM_anjing_jaga",
           "RM_ayam_1", "RM_ayam_2", "RM_ayam_3", "RM_bebek_1",
           "RM_bebek_2", "RM_bebek_3", "RM_kambing_1",
           "RM_kambing_2", "RM_burung_kabel_0", "RM_burung_kabel_1",
           "RM_burung_kabel_2", "RM_burung_kabel_3",
           "RM_burung_kabel_4", "RM_bola_anak", "RM_sapu_bu_ani"):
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

def _pose_scalar(seq, t):
    # nilai mengalir halus antar pose (transisi 0,45 dtk)
    total = sum(p[0] for p in seq)
    tt = t % total
    for i, (dur, nilai) in enumerate(seq):
        if tt < dur:
            berikut = seq[(i + 1) % len(seq)][1]
            tr = min(0.45, 0.8 * dur)
            if tt <= dur - tr:
                return nilai
            k = G._halus((tt - (dur - tr)) / tr)
            return nilai + (berikut - nilai) * k
        tt -= dur
    return seq[0][1]

JALUR_KUCING = Jalur([(4.6, -13.9, 0.05), (3.9, -14.6, 0.05),
                      (3.2, -15.3, 0.05)])
_s_kucing = pchip([(T("01a_atas_desa_magrib_gang"), 0.0),
                   (T("11b_warga_tenang_gang", 0.3), 0.0),
                   (T("15a_gang_magrib_hangat", 0.6),
                    JALUR_KUCING.total),
                   (T("15c_penutup_atas_gang", 1), JALUR_KUCING.total)])
JALUR_ANJING = Jalur([(-3.9, -19.8, 0.02), (-1.5, -14.0, 0.02),
                      (-0.6, -9.0, 0.02)])
_s_anjing = pchip([(T("01a_atas_desa_magrib_gang"), 0.0),
                   (T("09b_lampu_tiga_kedip_anak", 0.3), 0.0),
                   (T("14a_dua_gang_berkedip", 0.5),
                    JALUR_ANJING.total),
                   (T("15c_penutup_atas_gang", 1), JALUR_ANJING.total)])

def hewan_update(tg, jenis):
    k1 = _rm("RM_kucing_1")
    if k1:
        s, v = _s_kucing(tg), _turunan(_s_kucing, tg)
        (x, y, z), heading = JALUR_KUCING.pos(s)
        amp = min(1.0, abs(v) / 0.3)
        k1.location = (x, y, z + 0.015 * abs(
            math.sin(math.pi * s / 0.18)) * amp)
        if v > 0.04:
            k1.rotation_euler = (0, 0, math.radians(heading))
        else:
            toleh = _pose_scalar([(0.9, 0.0), (0.85, 0.55),
                                  (0.9, -0.3)], tg)
            k1.rotation_euler = (0, 0, math.radians(-40) + toleh)
        for j, e in enumerate(_anak(k1, "_ekor")):
            e.rotation_euler.z = math.sin(tg * 2.2 + j) * 0.14
    k2 = _rm("RM_kucing_2")
    if k2 and "RM_kucing_2" in HEWAN_BASE:
        loc, rot = HEWAN_BASE["RM_kucing_2"]
        k2.location = loc
        k2.rotation_euler = (0, 0, rot[2] + _pose_scalar(
            [(0.9, 0.0), (0.85, 0.6), (0.9, 0.25)], tg + 0.4))
        for j, e in enumerate(_anak(k2, "_ekor")):
            e.rotation_euler.z = math.sin(tg * 2.6 + j * 1.3) * 0.16
    an = _rm("RM_anjing_jaga")
    if an:
        s, v = _s_anjing(tg), _turunan(_s_anjing, tg)
        (x, y, z), heading = JALUR_ANJING.pos(s)
        amp = min(1.0, abs(v) / 0.35)
        an.location = (x, y, z + 0.02 * abs(
            math.sin(math.pi * s / 0.24)) * amp)
        if v > 0.04:
            an.rotation_euler = (math.radians(
                3 * math.sin(math.pi * s / 0.24) * amp), 0,
                math.radians(heading))
        else:
            an.rotation_euler = (0, 0, math.radians(55)
                                 + _pose_scalar(
                                     [(0.9, 0.0), (0.85, 0.5),
                                      (0.9, 0.15)], tg + 0.9))
        for e in _anak(an, "_ekor"):
            e.rotation_euler.z = math.sin(tg * 6.5) * 0.11
        for e in _anak(an, "_telinga"):
            e.rotation_euler.x = math.sin(tg * 3.1) * 0.06
    for i, n in enumerate(("RM_ayam_1", "RM_ayam_2", "RM_ayam_3")):
        o = _rm(n)
        if not o or n not in HEWAN_BASE:
            continue
        loc, rot = HEWAN_BASE[n]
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
        o.rotation_euler = (0, math.radians(
            7 * math.sin(tg * 5.0 + i * 2.0)),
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
        o.location = (loc[0], loc[1],
                      loc[2] + 0.012 * math.sin(tg * 3.4 + i * 1.7)
                      + 0.05 * kepak)
        o.rotation_euler = (math.radians(6 * kepak), 0,
                            rot[2] + 0.55 * _pose_scalar(
                                [(0.9, 0.0), (0.85, 1.0), (0.9, -0.6)],
                                tg + i * 0.71))
        for e in _anak(o, "_sayap"):
            e.rotation_euler.y = math.sin(tg * 18 + i) * 0.85 * kepak
        for e in _anak(o, "_ekor"):
            e.rotation_euler.x = math.radians(38) \
                + math.sin(tg * 2.8 + i) * 0.14

# ---------- hidup global: daun/rumput goyang, jemuran, bola, sapu,
# kunang-kunang, awan senja, daun jatuh; magrib tetap ----------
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
        p = o.location
        if -14 < p.x < 14 and -18 < p.y < 12:
            DAUN.append((o, tuple(o.rotation_euler), 0.030))
for i in range(4):
    o = _rm(f"RM_semak_ramai_{i}")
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
    # magrib menggelap sangat pelan (tidak hitam pekat); lampu
    # kuning makin dominan
    k = _ss(tg / max(1.0, TOTAL_DETIK))
    if SUN:
        SUN.data.energy = _lerp(2.6, 1.9, k)
        SUN.data.color = (1.0, _lerp(0.58, 0.48, k),
                          _lerp(0.32, 0.26, k))
    _bg.inputs[0].default_value = (_lerp(0.24, 0.16, k),
                                   _lerp(0.28, 0.20, k),
                                   _lerp(0.55, 0.46, k), 1)
    _bg.inputs[1].default_value = _lerp(0.52, 0.44, k)
    for idx, (o, base, amp) in enumerate(DAUN):
        fase = idx * 2.39996
        hembus = 0.65 + 0.35 * math.sin(tg * 0.45 + fase * 0.13)
        g = (math.sin(tg * 1.35 + fase) * amp
             + math.sin(tg * 2.6 + fase * 1.7) * amp * 0.4) * hembus
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7,
                            base[2] + g * 0.35)
    for i, (o, base) in enumerate(JEMURAN):
        o.rotation_euler = (base[0] + math.sin(tg * 1.6 + i * 1.31)
                            * 0.07, base[1], base[2])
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
        sapu.rotation_euler = (
            rot[0] + math.sin(tg * 2 * math.pi / 1.44) * 0.10,
            rot[1],
            rot[2] + math.sin(tg * 2 * math.pi / 1.44) * 0.16)
    for o, x0, y0, z0, fase in KUNANG:
        o.location = (x0 + 0.55 * math.sin(tg * 0.37 + fase),
                      y0 + 0.55 * math.cos(tg * 0.29 + fase * 1.7),
                      z0 + 0.28 * math.sin(tg * 0.83 + fase))
        kelip = 0.5 + 0.5 * math.sin(tg * 2.4 + fase * 3.1)
        s = 0.006 + 0.008 * kelip
        o.scale = (s, s, s)
    for r, x0 in AWAN:
        r.location.x = -55 + ((x0 + 55 + tg * 0.35) % 110)
    for i, o in enumerate(DAUN_JATUH):
        jatuh = (tg * 0.13 + i * 0.29) % 1.0
        o.location = (3.0 + math.sin(tg * 1.7 + i * 2.4) * 1.0
                      + i * 0.3,
                      -11.5 + math.cos(tg * 1.1 + i) * 1.4
                      + jatuh * 1.1,
                      3.0 - jatuh * 2.85)
        o.rotation_euler = (tg * 2.3 + i, tg * 1.8, i * 1.3)

# ---------- kamera: gerak kecil kontinu, hard cut ----------
GETAR = {"07a_rina_kaget_sadar"}
def kamera_anim(gerak_cam, u, loc, target, lens, nama, tg, dur):
    loc, target = Vector(loc), Vector(target)
    e = 0.18 * u + 0.82 * _ss(u)
    pos, tgt, ln = loc.copy(), target.copy(), lens
    if gerak_cam == "zoom_out":
        pos = Vector((-0.9, -17.2, 3.4)).lerp(
            Vector((-2.4, -23.5, 7.8)), e)
        tgt = Vector((3.0, -3.0, 0.9)).lerp(
            Vector((2.9, -2.6, 0.8)), e)
        ln = 34 - 3 * e
    elif gerak_cam == "tracking":
        # kamera menyamping mengikuti anak (utara->selatan di 05b,
        # anak lari di 12b): geser sejajar jalur anak
        geser = Vector((0.12 * e, -1.70 * e, 0.05 * e)) \
            if nama.startswith("05b") else \
            Vector((0.35 * e, 0.85 * e, 0.08 * e))
        pos = loc + geser
        tgt = target + geser * 0.92
    elif gerak_cam == "pan_atas":
        pos = loc + Vector((0.22 * e, 0, 0.42 * e))
        tgt = target + Vector((0, 0.25 * e, 0.62 * e))
    elif gerak_cam == "pan_kanan":
        pos = loc + Vector((0.65 * e, 0.22 * e, 0.10 * e))
        tgt = target + Vector((0.40 * e, 0, 0))
    elif gerak_cam == "orbit_cu":
        ang = (e - 0.5) * math.radians(16)
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca,
                               rel.z + 0.10 * e))
    else:   # dolly / dolly_cu: dorong pelan terus, tidak diam
        arah = target - loc; arah.normalize()
        sisi = Vector((-arah.y, arah.x, 0))
        jauh = 0.85 if gerak_cam == "dolly" else 0.5
        pos = (loc - arah * (jauh * (1 - e))
               + sisi * (0.26 * (1 - e))
               + Vector((0, 0, 0.13 * (1 - e))))
    if nama in GETAR and u * dur < 0.32:
        env = (1 - (u * dur) / 0.32) ** 1.5
        pos = pos + Vector((math.sin(tg * 95) * 0.022 * env, 0,
                            math.cos(tg * 83) * 0.014 * env))
    cam.location = pos; cam.data.lens = ln
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    if nama in GETAR and u * dur < 0.32:
        env = (1 - (u * dur) / 0.32) ** 1.5
        cam.rotation_euler.z += math.sin(tg * 90) * 0.011 * env
    return pos

# sembunyikan objek jauh per shot (render ringan, seperti still)
_KHUSUS = ("AM_", "RM_", "SL_", "sl_", "DS_", "WL_", "PJ_", "HANTU_",
           "beringin", "Kamera")
_CULL = []
for _o in bpy.data.objects:
    _anc, _khusus = _o, False
    while _anc:
        if _anc.name.startswith(_KHUSUS):
            _khusus = True; break
        _anc = _anc.parent
    if _khusus:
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
            _sembunyi(o, hide_awal or (pos - tgt).length > 46)

# ---------- siapkan satu frame ----------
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
    hanya(cast)
    # lip-sync dialog SETELAH pose tiap frame; di luar cast amp=0
    for _n in (RINA, WIRYO, SALIM, MIRA):
        G.set_lipsync(AM[_n],
                      amp_lipsync(_n, tg) if _n in cast else 0.0)
    lampu_update(tg)
    hewan_update(tg, jenis)
    pos = kamera_anim(gc, u, loc, target, lens, nama, tg,
                      (s1 - s0 + 1) / FPS)
    return nama, jenis, cast, pos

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
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

# ---------- audit anti-tembus + kamera + kedip + lip-sync ----------
def _bbox_dunia(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts),
                 min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts),
                 max(p.z for p in pts)))
    return lo, hi

def _segmen_masuk_kotak(a, b, lo, hi):
    """True bila segmen a-b memotong kotak (slab test)."""
    t0, t1 = 0.0, 1.0
    for i in range(3):
        d = b[i] - a[i]
        if abs(d) < 1e-9:
            if a[i] < lo[i] or a[i] > hi[i]:
                return False
        else:
            ta = (lo[i] - a[i]) / d
            tb = (hi[i] - a[i]) / d
            if ta > tb:
                ta, tb = tb, ta
            t0, t1 = max(t0, ta), min(t1, tb)
            if t0 > t1:
                return False
    return True

def audit():
    tl = timeline(); aktif = [None]
    # kotak statis besar dekat koridor: dinding/atap/awning/kanopi
    # pohon/los/warung (kamera tidak boleh masuk/memotong, margin
    # 0,18 m; pelajaran Joyo frame hitam menembus dinding)
    kotak, pohon = [], []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.parent is not None:
            continue
        n = o.name.lower()
        if any(k in n for k in ("dinding", "atap", "awning",
                                "los_01_meja", "warung_meja",
                                "meja_warung")):
            lo, hi = _bbox_dunia(o)
            if hi.z < 0.5 or lo.z > 9:
                continue
            m = Vector((0.18, 0.18, 0.18))
            kotak.append((o.name, lo - m, hi + m))
        elif "island" in n or "kanopi" in n:
            # bbox pohon mencakup ruang kosong di bawah kanopi;
            # diuji BVH jarak terdekat kamera ke mesh asli
            lo, hi = _bbox_dunia(o)
            pohon.append((o, lo, hi))
    print("AUDIT_KOTAK_STATIS", len(kotak),
          [k[0] for k in kotak][:24], flush=True)
    # 1) kamera SEMUA frame: posisi + segmen antar-frame vs kotak
    tembus_cam = []
    for nama, jenis, cast, loc, target, lens, gc, s0, s1 in tl:
        prev = None
        for f in range(s0, s1 + 1):
            u = (f - s0) / max(1, (s1 - s0))
            pos = kamera_anim(gc, u, loc, target, lens, nama,
                              f / FPS, (s1 - s0 + 1) / FPS)
            for kn, lo, hi in kotak:
                if lo.x <= pos.x <= hi.x and lo.y <= pos.y <= hi.y \
                        and lo.z <= pos.z <= hi.z:
                    tembus_cam.append((f, nama, kn, "di-dalam"))
                elif prev is not None and _segmen_masuk_kotak(
                        prev, pos, lo, hi):
                    tembus_cam.append((f, nama, kn, "memotong"))
            prev = pos.copy()
    print("AUDIT_KAMERA_TEMBUS", len(tembus_cam), tembus_cam[:20],
          flush=True)
    # 1b) kamera vs kanopi pohon: BVH jarak terdekat pada frame
    # kamera di dalam bbox pohon (sampel tiap 4 frame)
    from mathutils.bvhtree import BVHTree as _BVH
    pohon_bvh = []
    for o, lo, hi in pohon:
        me = o.data
        mw = o.matrix_world
        pohon_bvh.append((o.name, lo, hi, _BVH.FromPolygons(
            [mw @ v.co for v in me.vertices],
            [tuple(p.vertices) for p in me.polygons])))
    dekat_pohon, jarak_pohon_min = [], 99.0
    for nama, jenis, cast, loc, target, lens, gc, s0, s1 in tl:
        for f in range(s0, s1 + 1, 4):
            u = (f - s0) / max(1, (s1 - s0))
            pos = kamera_anim(gc, u, loc, target, lens, nama,
                              f / FPS, (s1 - s0 + 1) / FPS)
            for kn, lo, hi, bvh in pohon_bvh:
                if lo.x <= pos.x <= hi.x and lo.y <= pos.y <= hi.y \
                        and lo.z <= pos.z <= hi.z:
                    hasil = bvh.find_nearest(pos)
                    if hasil and hasil[3] is not None:
                        jarak_pohon_min = min(jarak_pohon_min,
                                              hasil[3])
                        if hasil[3] < 0.25:
                            dekat_pohon.append(
                                (f, nama, kn, round(hasil[3], 3)))
    print("AUDIT_KAMERA_POHON_DEKAT", len(dekat_pohon),
          dekat_pohon[:20], "jarak_min",
          round(jarak_pohon_min, 3), flush=True)
    # 2) raycast kamera->target shot dekat bangunan (tiap 6 frame):
    # hit pertama tidak boleh < 0,35 m (kamera di dalam objek)
    dg = bpy.context.evaluated_depsgraph_get()
    ray_dekat = []
    for nama, jenis, cast, loc, target, lens, gc, s0, s1 in tl:
        if max(loc) > 6 and nama not in ("14a_dua_gang_berkedip",
                                         "15c_penutup_atas_gang"):
            continue
        for f in range(s0, s1 + 1, 6):
            siapkan(f, tl, aktif)
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            asal = cam.matrix_world.translation.copy()
            arah = (Vector(target) - asal).normalized()
            hit, pos_hit, *_ = scene.ray_cast(dg, asal, arah,
                                              distance=30)
            if hit and (pos_hit - asal).length < 0.35:
                ray_dekat.append((f, nama,
                                  round((pos_hit - asal).length, 3)))
    print("AUDIT_RAYCAST_KAMERA_DEKAT", len(ray_dekat),
          ray_dekat[:20], flush=True)
    # 3) per shot: jarak antar-aktor cast, gigi/sarung, gerak kamera
    for x in tl:
        nama, jenis, cast = x[0], x[1], x[2]
        fmid = (x[7] + x[8]) // 2
        pos = siapkan(fmid, tl, aktif)[3]
        pos2 = siapkan(min(fmid + 5, x[8]), tl, aktif)[3]
        siapkan(fmid, tl, aktif)
        titik = [(n, AM[n].location.xy) for n in cast if n in AM
                 and n not in SEMBUNYI_SELALU]
        dmin, pasangan = 99.0, ""
        for i in range(len(titik)):
            for j in range(i + 1, len(titik)):
                d = (Vector(titik[i][1])
                     - Vector(titik[j][1])).length
                if d < dmin:
                    dmin, pasangan = d, f"{titik[i][0]}~{titik[j][0]}"
        gigi_tampil = sum(1 for o in bpy.data.objects
                          if o.name.split('.')[0] == "gigi"
                          and not o.hide_render)
        sarung_tampil = sum(1 for o in bpy.data.objects
                            if o.name.split('.')[0].startswith("sarung")
                            and not o.hide_render)
        print(f"AUDIT {nama} jarak_min={dmin:.2f} {pasangan} "
              f"cam_gerak_5f={(pos2 - pos).length:.3f} "
              f"gigi={gigi_tampil} sarung={sarung_tampil} "
              f"lampu_salim={faktor_lampu('salim', fmid / FPS):.2f} "
              f"lampu_mira={faktor_lampu('mira', fmid / FPS):.2f}",
              flush=True)
    # 4) aktor vs tiang lampu/saklar/bangku (sampel tiap 12 frame):
    # root tidak boleh lebih dekat dari 0,50 m ke tiang (kepala
    # r0,44), 0,42 m ke pusat bangku gang
    statis_titik = [("tiang_salim", Vector((2.95, -10.8)), 0.50),
                    ("tiang_mira", Vector((2.95, 4.6)), 0.50),
                    ("bangku_gang", Vector((4.55, -12.6)), 0.42)]
    dekat_statis = []
    for f in range(1, TOTAL_FRAME + 1, 12):
        nama, jenis, cast, _ = siapkan(f, tl, aktif)
        for n in cast:
            if n not in AM or n in SEMBUNYI_SELALU:
                continue
            p = Vector(AM[n].location.xy)
            for sn, sp, rmin in statis_titik:
                d = (p - sp).length
                if d < rmin:
                    dekat_statis.append((f, nama, n, sn, round(d, 2)))
    print("AUDIT_AKTOR_DEKAT_STATIS", len(dekat_statis),
          dekat_statis[:20], flush=True)
    # 5) BVH jilbab lawan baju/badan/lengan/rok pada frame tengah
    # shot cast berjilbab (bentuk pertama bawah lemas anti-tembus)
    from mathutils.bvhtree import BVHTree
    def pohon(obj, dg_):
        ev = obj.evaluated_get(dg_)
        me = ev.to_mesh()
        mw = ev.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        return BVHTree.FromPolygons(verts, polys)
    LAWAN = ("torso", "torso_garis", "kancing", "bahu",
             "lengan_atas_stick", "lengan_bawah_stick", "tangan",
             "siku_bola", "rok", "rok_pinggang", "rok_lis_bawah")
    tembus_jilbab = []
    diperiksa = 0
    for x in tl:
        nama, cast = x[0], x[2]
        fmid = (x[7] + x[8]) // 2
        siapkan(fmid, tl, aktif)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        for n in cast:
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
            pohon_j = {o.name: pohon(o, dg) for o in jilbab}
            for o in lawan:
                t = pohon(o, dg)
                for j in jilbab:
                    cnt = len(pohon_j[j.name].overlap(t))
                    if cnt:
                        tembus_jilbab.append(
                            (nama, n, j.name, o.name, cnt))
    print("AUDIT_JILBAB_DIPERIKSA", diperiksa,
          "TEMBUS", len(tembus_jilbab), tembus_jilbab[:20],
          flush=True)
    # 6) kedip tepat tiga kali per peristiwa (hitung celupan
    # faktor < 0,35 per frame dalam jendela kedip)
    for lampu, shot_nama, u0, u1, terang in KEDIP:
        a, b = T(shot_nama, u0), T(shot_nama, u1)
        celupan, di_dalam = 0, False
        f = int(a * FPS)
        while f <= int(b * FPS):
            rendah = faktor_lampu(lampu, f / FPS) < 0.35
            if rendah and not di_dalam:
                celupan += 1
            di_dalam = rendah
            f += 1
        print(f"KEDIP {lampu} {shot_nama} celupan={celupan} "
              f"jendela={a:.2f}-{b:.2f}s", flush=True)
    # 7) pakaian tokoh + lip-sync
    for n in (SALIM, RINA, MIRA, WIRYO, N1, N2):
        kids = [c.name.split('.')[0]
                for c in AM[n].children_recursive]
        grup = [g for g in ("celana_grup", "rok_grup", "sarung_grup")
                if g in kids]
        print(f"PAKAIAN {n} {AM[n].get('pakaian')} {grup} "
              f"jilbab={any(k.startswith('jilbab') for k in kids)}",
              flush=True)
    print("LIPSYNC_MODE", LIPSYNC_MODE, flush=True)
    for n, shots_dialog in DIALOG.items():
        aktif_frame = sum(
            1 for f in range(1, TOTAL_FRAME + 1)
            if amp_lipsync(n, f / FPS) > 0.07)
        print(f"LIPSYNC {n} shot_dialog={shots_dialog} "
              f"frame_aktif={aktif_frame}", flush=True)
    # bukti mulut: frame dialog amp tinggi vs narasi amp 0
    contoh = []
    for n in DIALOG:
        for f in range(1, TOTAL_FRAME + 1):
            if amp_lipsync(n, f / FPS) > 0.6:
                contoh.append((n, f)); break
    for n, f in contoh:
        nama_f, jenis_f, cast_f, _ = siapkan(f, tl, aktif)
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
