#!/usr/bin/env python3
"""Kenapa Setiap Jam 9 Malam Lampu Rumah Pak Wiryo Selalu Padam 10 Detik?
Animasi penuh dari desa_gaya_asalmula.blend (25 penduduk ramai gaya
Asal Mula TANPA gigi + aset ramai RM_ + aset cerita WL_ dari
still_wiryo_lampu.py yang terbukti). Malam hangat: langit biru gelap,
lampu kuning warung/gerobak/pos/jalan, bintang+bulan+kunang bergerak.

Pola sawit-tandan-terakhir/animasi.py + pose-to-pose referensi
rqLAvldtd6A (perintah 20 Des): pose kunci DITAHAN 0,4-1,0 dtk lalu
pindah TEGAS (transisi 0,14 dtk), ekspresi swap 1 frame, kamera
dolly/pan/orbit lambat KONTINU (tidak pernah diam total) lalu hard
cut antar-shot, framing Bebek rapat (objek disebut langsung CU).
Posisi + fase langkah fungsi waktu absolut kontinu antar-shot (jalan
tidak reset; lompatan waktu hanya antar-malam sesuai naskah).
Anti-tembus: semua jalur/post diaudit jaraknya (mode audit), lengan
hanya dirotasi dari pivot bahu menyatu (tidak pernah digeser), daun
sepoi batang kokoh (batang/akar tidak ikut bergoyang), frame getar
HANYA kaget 11a, tertawa tanpa gigi mata lengkung + blush (objek
gigi yatim dipaksa sembunyi tiap frame + dibuang di slim).
Lampu Wiryo padam TEPAT frame pertama shot padam (02c/06c/10a/15a
dan shot gelap sesudahnya) dan menyala lagi tepat 07b/13a/15b.
Jam dinding: jarum bergerak mendekati 9, tepat 9 saat padam.

Gerak diikat nama shot timeline.json bobot_detik (32 shot persis
SHOTS.md); bila timeline belum ada dipakai bobot placeholder merata
3,4375 dtk/shot (~110 dtk) dan timeline final boleh menimpa tanpa
menggeser cerita. File asli desa TIDAK pernah disimpan/ditimpa.
Mode:
  blender -b <blend> --python animasi.py -- slim
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- total
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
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

# ---------- malam hangat (persis still yang terbukti) ----------
w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True; w.node_tree.nodes.clear()
_bg = w.node_tree.nodes.new('ShaderNodeBackground')
_bg.inputs[0].default_value = (0.012, 0.025, 0.08, 1)   # langit biru gelap
_bg.inputs[1].default_value = 0.9
_out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
w.node_tree.links.new(_bg.outputs[0], _out.inputs[0])
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        o.data.energy = 0.5; o.data.color = (0.55, 0.68, 1.0)  # cahaya bulan
        o.data.angle = math.radians(4)
        o.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized(
            ).to_track_quat("-Z", "Y").to_euler()
    if o.name.startswith("DS_") or o.name.split('.')[0] == "gigi":
        o.hide_render = True     # aset cerita Darto + gigi yatim: tidak tampil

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
    """Offset fase stabil antar-proses (hash() Python acak per run,
    chunk render harus deterministik)."""
    return (sum(ord(c) * (i + 3) for i, c in enumerate(nama)) % 97) / 97.0

GIGI = [o for o in bpy.data.objects if o.name.split('.')[0] == "gigi"]

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

# ---------- uap dandang bakso + awan malam tipis (prosedural sesi ini) ----------
rng = random.Random(21)
UAP = []
_m_uap = mat_simple("WL_UapBakso", (0.85, 0.88, 0.95), 1.0, 0.0, alpha=0.22)
for i in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=7,
                                         location=(3.1, -5.05, 2.0))
    o = bpy.context.object; o.name = f"wl_uap_{i}"
    o.data.materials.append(_m_uap); UAP.append(o)
AWAN = []
_m_awan = mat_simple("WL_AwanMalam", (0.10, 0.14, 0.28), 1.0, 0.06, alpha=0.45)
for i in range(4):
    r = bpy.data.objects.new(f"wl_awan_{i}", None)
    scene.collection.objects.link(r)
    r.location = (-40 + i * 22, -34 + (i % 2) * 9, 26 + (i % 3) * 3)
    for j in range(4):
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=12, ring_count=8,
            location=(j * 2.4 - 3.6, rng.uniform(-0.7, 0.7), rng.uniform(-0.3, 0.3)))
        o = bpy.context.object; o.name = f"wl_awan_gumpal_{i}_{j}"
        o.scale = (2.8, 1.5, 0.65); o.data.materials.append(_m_awan)
        o.parent = r
        o.location = (j * 2.4 - 3.6, rng.uniform(-0.7, 0.7), rng.uniform(-0.3, 0.3))
    AWAN.append((r, r.location.x))
DAUN_JATUH = []
_m_daun = mat_simple("WL_DaunJatuh", (0.22, 0.45, 0.16), 0.9)
for i in range(6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5,
                                         location=(0, -12, 2))
    o = bpy.context.object; o.name = f"wl_daun_jatuh_{i}"
    o.scale = (0.018, 0.006, 0.027); o.data.materials.append(_m_daun)
    DAUN_JATUH.append(o)

# ---------- aktor: 25 penduduk, post/jalur anti-tembus ----------
AM = {o.name[3:]: o for o in bpy.data.objects
      if o.parent is None and o.name.startswith("AM_")}
def root(n):
    return AM[n]

def _ancestors(o):
    p = o.parent
    while p:
        yield p; p = p.parent

def tampil(root_obj, on=True):
    for o in [root_obj] + list(root_obj.children_recursive):
        if any(a.name.startswith("wajah_") for a in [o] + list(_ancestors(o))):
            if not on:
                o.hide_render = True
            continue
        o.hide_render = not on

# post tetap (x, y, z, hadap_derajat, duduk_tinggi|None) dari still terbukti;
# darto/yati/budi/lastri digeser keluar dari dalam gerobak/rumah tetangga.
POST = {
    "bu_ani": (4.5, 0.8, 0.02, -95, None),        # menyapu depan warung
    "pak_bambang": (3.6, -0.75, 0.47, 160, 0.45),  # duduk kursi warung
    "yati": (4.45, -2.75, 0.02, -120, None),      # antri warung
    "budi": (3.04, -2.44, 0.47, 25, 0.45),        # duduk kursi warung
    "pak_jumadi": (3.35, -7.25, 0.02, -35, None),  # penjual di ujung gerobak
    "rina": (2.55, -7.55, 0.02, 35, None),        # anak antri bakso
    "anak_ngaji1": (3.35, -8.7, 0.02, -30, None),
    "anak_ngaji2": (4.05, -9.05, 0.02, -55, None),
    "bu_wulan": (4.15, 3.2, 0.02, -90, None),     # jemuran
    "anak_bima": (-5.6, 11.6, 0.02, 120, None),   # bola
    "anak_sinta": (-4.3, 12.4, 0.02, -130, None),
    "mbah_karto": (-4.6, -16.15, 0.52, 90, 0.72),  # duduk pos ronda
    "wati": (-3.6, -7.0, 0.02, -70, None),
    "rahmat": (-12.0, 3.7, 0.02, 35, None),
    "joko": (-13.0, 7.5, 0.02, 50, None),
    "agus": (0.8, 14.0, 0.02, 180, None),
    "lurah": (9.8, 26.2, 0.02, -25, None),
    "haji": (7.0, 35.6, 0.02, -40, None),
}
# tidak pernah tampil (di dalam rumah jauh / kebun sawit cerita lain)
SEMBUNYI_SELALU = {"kardi", "slamet"}
RAMAI = [n for n in AM if n not in SEMBUNYI_SELALU]

def hanya(aktor):
    for n, r in AM.items():
        tampil(r, n in aktor and n not in SEMBUNYI_SELALU)

# ---------- interpolasi monoton (PCHIP) + jalur (pola sawit) ----------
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
    """Lintasan polyline (x, y, z); pos(s) -> posisi + heading derajat."""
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

# ---------- shot list 32 (nama persis SHOTS.md) ----------
# (nama, jenis, cast, lampu_wiryo_nyala, kamera loc, target, lens, gerak_kamera)
# kamera dari still_wiryo_lampu.py yang terbukti; CU rapat objek disebut.
NEIGH = {"sari", "bu_rina", "darto"}
RAMAI_SET = set(RAMAI)
SHOTS = []
def shot(nama, jenis, cast, nyala, loc, target, lens, gerak_cam):
    SHOTS.append((nama, jenis, set(cast), nyala, loc, target, lens, gerak_cam))

shot("01a_atas_desa_malam", "atas_desa", RAMAI_SET, True,
     (-8, -24, 11), (5.2, -11.8, 0.6), 36, "zoom_rumah")
shot("01b_warung_bakso_ramai", "warung_bakso",
     {"pak_jumadi", "pak_bambang", "yati", "budi", "rina", "darto",
      "anak_ngaji1", "anak_ngaji2", "bu_ani"}, True,
     (-1.9, -8.4, 2.2), (3.9, -3.6, 1.0), 42, "pan_kanan")
shot("02a_rumah_wiryo_lampu", "rumah_wiryo", {"wiryo", "sari"}, True,
     (1.2, -15.2, 1.9), (5.5, -11.6, 1.25), 46, "orbit_cu")
shot("02b_jam_sembilan_cu", "jam_cu", {"wiryo"}, True,
     (3.3, -13.9, 2.05), (5.6, -12.15, 1.95), 52, "dolly_cu")
shot("02c_lampu_padam", "padam", {"wiryo", "sari"}, False,
     (0.6, -17.0, 2.6), (5.4, -11.6, 1.2), 42, "dolly_cu")
shot("03a_sari_kaget", "sari_kaget", {"sari"}, False,
     (1.9, -15.6, 1.6), (3.85, -13.6, 1.05), 50, "dolly_cu")
shot("03b_rumah_gelap_cu", "rumah_gelap", {"wiryo"}, False,
     (2.0, -14.8, 1.7), (5.6, -11.9, 1.25), 48, "orbit_cu")
shot("04a_tetangga_berbisik", "berbisik", NEIGH, False,
     (0.2, -17.6, 1.9), (3.8, -13.6, 0.95), 42, "pan_kanan")
shot("04b_wajah_penasaran_cu", "penasaran_cu", {"sari", "bu_rina"}, False,
     (2.1, -15.9, 1.55), (3.85, -13.65, 1.08), 52, "dolly_cu")
shot("05a_sari_curiga", "sari_curiga", {"sari", "wiryo"},
     True, (1.1, -16.7, 1.75), (4.0, -13.7, 1.0), 44, "pan_kanan")
shot("05b_pagar_bambu", "sari_ke_pagar", {"sari", "wiryo"}, True,
     (1.8, -16.2, 1.8), (4.1, -13.2, 1.0), 46, "orbit_pagar")
shot("06a_sari_mengintip", "mengintip", {"sari"}, True,
     (2.2, -15.3, 1.55), (4.25, -13.0, 1.0), 50, "dolly_cu")
shot("06b_jam_bergerak_sembilan", "jam_cu", {"wiryo"}, True,
     (3.3, -13.9, 2.05), (5.6, -12.15, 1.95), 52, "dolly_cu")
shot("06c_padam_pertama", "padam", {"wiryo", "sari"}, False,
     (1.6, -15.6, 1.9), (5.4, -11.9, 1.2), 44, "dolly_cu")
shot("07a_gelap_sepuluh_detik", "gelap_kunang", {"sari", "wiryo"}, False,
     (1.5, -16.3, 1.5), (5.2, -11.7, 1.5), 44, "pan_atas")
shot("07b_lampu_menyala_lagi", "menyala_lagi", {"wiryo", "sari"}, True,
     (1.8, -15.4, 1.8), (5.2, -11.7, 1.2), 46, "dolly_cu")
shot("08a_sari_heran", "sari_heran", {"sari"}, True,
     (2.0, -15.5, 1.6), (3.95, -13.2, 1.05), 50, "dolly_cu")
shot("08b_pintu_tetap_tertutup", "pintu_cu", set(), True,
     (2.6, -13.8, 1.6), (5.7, -11.27, 1.1), 50, "orbit_cu")
shot("09a_tetangga_mengintip_ramai", "ramai_mengintip",
     NEIGH | {"lastri"}, True,
     (-0.2, -18.2, 2.1), (3.7, -13.7, 1.0), 42, "pan_kanan")
shot("09b_kucing_anjing_menoleh", "hewan_menoleh", set(), True,
     (0.55, -15.7, 0.95), (3.15, -13.55, 0.3), 40, "dolly_cu")
shot("09c_semua_menatap_rumah", "semua_menatap",
     NEIGH | {"lastri", "wiryo"}, True,
     (0.2, -17.8, 2.0), (4.4, -12.6, 1.1), 42, "dolly_cu")
shot("10a_padam_kedua", "padam", NEIGH | {"lastri", "wiryo"}, False,
     (0.7, -17.2, 2.1), (5.2, -12.0, 1.2), 42, "dolly_cu")
shot("10b_bayangan_wiryo_jendela", "wiryo_jendela", {"wiryo"}, False,
     (2.7, -12.9, 1.45), (5.35, -10.7, 1.25), 46, "dolly_cu")
shot("11a_sari_melihat_wiryo", "sari_kaget_getar", {"sari"}, False,
     (2.0, -15.5, 1.6), (3.95, -13.0, 1.05), 50, "dolly_cu")
shot("11b_langit_atas_rumah", "pan_langit", set(), False,
     (2.0, -14.5, 1.5), (5.4, -11.8, 1.8), 42, "pan_langit")
shot("12a_sari_menatap_langit", "menatap_langit", {"sari", "wiryo"}, False,
     (1.5, -15.6, 1.5), (4.7, -11.9, 1.3), 44, "pan_atas")
shot("12b_bulan_bintang_kunang", "bulan_cu", set(), False,
     (2.0, -14.0, 1.5), (-14, -26, 16), 40, "dolly_cu")
shot("13a_wiryo_bicara_haru", "wiryo_bicara", {"wiryo"}, True,
     (1.95, -15.5, 1.7), (5.0, -12.2, 1.25), 46, "dolly_cu")
shot("13b_jendela_bintang", "jendela_bintang", {"wiryo"}, False,
     (2.15, -13.9, 1.55), (5.45, -10.85, 2.05), 44, "orbit_cu")
shot("14a_sari_tertawa", "sari_tertawa", {"sari", "wiryo"}, True,
     (2.0, -15.4, 1.6), (3.95, -12.9, 1.05), 50, "dolly_cu")
shot("14b_sari_menunjuk_bintang", "tunjuk_bintang", {"sari", "wiryo"}, True,
     (1.7, -15.8, 1.7), (4.2, -12.8, 1.2), 46, "pan_atas")
shot("15a_lampu_padam_bersama", "padam_bersama",
     NEIGH | {"lastri", "wiryo"}, False,
     (0.0, -18.0, 2.2), (4.2, -12.7, 1.2), 42, "pan_atas")
shot("15b_penutup_desa_ramai", "penutup", RAMAI_SET, True,
     (-5.0, -19.0, 6.5), (3.8, -8.5, 0.8), 36, "zoom_out")

PLACEHOLDER_BOBOT = 3.4375   # merata ~110 dtk / 32 shot
def timeline():
    tj = os.path.join(BASE, "timeline.json")
    bobot = {}
    if os.path.exists(tj):
        bobot = json.load(open(tj)).get("bobot_detik", {})
    hasil, f = [], 1
    for nama, jenis, cast, nyala, loc, target, lens, gc in SHOTS:
        n = max(24, int(round(bobot.get(nama, PLACEHOLDER_BOBOT) * FPS)))
        hasil.append((nama, jenis, cast, nyala, loc, target, lens, gc,
                      f, f + n - 1))
        f += n
    return hasil

TL = {x[0]: (x[8], x[9]) for x in timeline()}
TOTAL_DETIK = timeline()[-1][9] / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# ---------- perjalanan absolut kontinu antar-shot ----------
# Sari: jalan masuk saat rumah Wiryo diperkenalkan -> kaget/berbisik di
# pagar -> mundur curiga -> jalan ke pagar bambu mengintip -> menatap
# langit. x <= 4,0 (pagar x4,55; kepala+jilbab r0,44 tidak menembus).
JALUR_SARI = Jalur([(3.6, -15.3, 0.02), (3.85, -13.6, 0.02),
                    (3.75, -14.15, 0.02), (4.0, -13.15, 0.02),
                    (4.0, -12.55, 0.02)])
_s_sari = pchip([
    (T("01a_atas_desa_malam"), 0.0),
    (T("02a_rumah_wiryo_lampu"), 0.0),
    (T("02c_lampu_padam", 0.2), JALUR_SARI.cum[1]),
    (T("05a_sari_curiga", 0.25), JALUR_SARI.cum[1]),
    (T("05a_sari_curiga", 0.8), JALUR_SARI.cum[2]),
    (T("05b_pagar_bambu", 0.85), JALUR_SARI.cum[3]),
    (T("11b_langit_atas_rumah", 0.15), JALUR_SARI.cum[3]),
    (T("11b_langit_atas_rumah", 0.9), JALUR_SARI.cum[4]),
    (T("12b_bulan_bintang_kunang", 0.2), JALUR_SARI.cum[4]),
    (T("12b_bulan_bintang_kunang", 0.9), JALUR_SARI.cum[3]),
    (T("14a_sari_tertawa", 0.82), JALUR_SARI.cum[3]),
    (T("14b_sari_menunjuk_bintang", 0.25), JALUR_SARI.cum[4]),
    (T("15b_penutup_desa_ramai"), JALUR_SARI.cum[4]),
])
# Wiryo: teras pintu <-> dekat jam/foto <-> jendela utara menatap langit.
# x <= 5,15 (fasad x5,8; caping r0,58 tidak menembus dinding).
JALUR_WIRYO = Jalur([(5.0, -11.3, 0.02), (4.95, -12.0, 0.02),
                     (5.15, -10.55, 0.02), (4.9, -12.15, 0.02)])
_s_wiryo = pchip([
    (T("01a_atas_desa_malam"), 0.0),
    (T("02b_jam_sembilan_cu", 0.3), 0.0),
    (T("02b_jam_sembilan_cu", 0.9), JALUR_WIRYO.cum[1]),
    (T("03b_rumah_gelap_cu", 0.8), JALUR_WIRYO.cum[1]),
    (T("05a_sari_curiga", 0.5), 0.0),
    (T("09c_semua_menatap_rumah", 0.6), 0.0),
    (T("10b_bayangan_wiryo_jendela", 0.35), JALUR_WIRYO.cum[2]),
    (T("12b_bulan_bintang_kunang", 1), JALUR_WIRYO.cum[2]),
    (T("13a_wiryo_bicara_haru", 0.45), JALUR_WIRYO.cum[3]),
    (T("13b_jendela_bintang", 0.4), JALUR_WIRYO.cum[3]),
    (T("13b_jendela_bintang", 0.95), JALUR_WIRYO.cum[2]),
    (T("14a_sari_tertawa", 0.5), 0.0),
    (T("15a_lampu_padam_bersama", 0.45), JALUR_WIRYO.cum[2]),
    (T("15b_penutup_desa_ramai", 0.5), 0.0),
    (T("15b_penutup_desa_ramai", 1), 0.0),
])
# Bu Rina: rumah selatan -> pagar berbisik -> tetap tetangga penasaran.
JALUR_RINA = Jalur([(4.1, -16.6, 0.02), (3.7, -15.8, 0.02),
                    (3.3, -15.1, 0.02)])
_s_rina = pchip([
    (T("01a_atas_desa_malam"), 0.0),
    (T("03b_rumah_gelap_cu", 0.2), 0.0),
    (T("04a_tetangga_berbisik", 0.2), JALUR_RINA.cum[2]),
    (T("15b_penutup_desa_ramai"), JALUR_RINA.cum[2]),
])
# Darto: pembeli bakso -> jalan ke selatan ikut berbisik di pagar.
JALUR_DARTO = Jalur([(2.25, -5.9, 0.02), (1.9, -8.2, 0.02),
                     (2.6, -11.2, 0.02), (3.3, -12.7, 0.02)])
_s_darto = pchip([
    (T("01a_atas_desa_malam"), 0.0),
    (T("01b_warung_bakso_ramai", 0.75), 0.0),
    (T("04a_tetangga_berbisik", 0.25), JALUR_DARTO.cum[3]),
    (T("15b_penutup_desa_ramai"), JALUR_DARTO.cum[3]),
])
# Lastri: jalan dari selatan ikut mengintip malam kedua.
JALUR_LASTRI = Jalur([(0.6, -20.5, 0.02), (2.2, -18.5, 0.02),
                      (2.85, -16.15, 0.02)])
_s_lastri = pchip([
    (T("01a_atas_desa_malam"), 0.0),
    (T("08a_sari_heran", 0.2), 0.0),
    (T("09a_tetangga_mengintip_ramai", 0.7), JALUR_LASTRI.cum[2]),
    (T("15b_penutup_desa_ramai"), JALUR_LASTRI.cum[2]),
])
PERJALANAN = {"sari": (JALUR_SARI, _s_sari), "wiryo": (JALUR_WIRYO, _s_wiryo),
              "bu_rina": (JALUR_RINA, _s_rina), "darto": (JALUR_DARTO, _s_darto),
              "lastri": (JALUR_LASTRI, _s_lastri)}

def _turunan(f, tg):
    return (f(tg + 0.05) - f(tg - 0.05)) / 0.1

# ---------- manusia: jalan santai kontinu, fase dari jarak ----------
def manusia_pose(r, s, v, tg):
    """Pose dasar berdiri/jalan; gestur pose-to-pose ditimpa gerak().
    Cadence v/stride 0,34 m (~1 langkah/dtk), lengan berayun
    berlawanan kaki dari pivot bahu menyatu, diam pun napas hidup."""
    G.pose_berdiri(r); d = G._parts(r)
    amp = min(1.0, abs(v) / 0.34)
    if amp > 0.03:
        ph = math.pi * s / 0.34
        fase, kos = math.sin(ph), math.cos(ph)
        d["kaki_kiri"].rotation_euler = (math.radians(30 * fase * amp), 0, 0)
        d["kaki_kanan"].rotation_euler = (math.radians(-30 * fase * amp), 0, 0)
        d["lengan_kiri"].rotation_euler = (math.radians(-26 * fase * amp), 0,
                                           math.radians(7))
        d["lengan_kanan"].rotation_euler = (math.radians(26 * fase * amp), 0,
                                            math.radians(-7))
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
        d["lengan_kiri"].rotation_euler = (math.radians(5 * ayun), 0,
                                           math.radians(4))
        d["lengan_kanan"].rotation_euler = (math.radians(-5 * ayun), 0,
                                            math.radians(-4))
    return amp

# arah hadap diam per jenis (derajat; 0=selatan ke kamera, -90=barat,
# 90=timur ke rumah Wiryo). Jalan: hadap mengikuti jalur.
HADAP = {
    "atas_desa": {"wiryo": -80, "sari": -35},
    "warung_bakso": {"darto": -55},
    "rumah_wiryo": {"wiryo": -75, "sari": 40},
    "jam_cu": {"wiryo": -55},
    "padam": {"wiryo": -80, "sari": -35, "bu_rina": -25, "darto": -45,
              "lastri": -30},
    "sari_kaget": {"sari": -35},
    "rumah_gelap": {"wiryo": -80},
    "berbisik": {"sari": -40, "bu_rina": -15, "darto": -55},
    "penasaran_cu": {"sari": -35, "bu_rina": -10},
    "sari_curiga": {"sari": -20, "wiryo": -70, "bu_rina": -15, "darto": -45},
    "sari_ke_pagar": {"sari": -40, "wiryo": -75},
    "mengintip": {"sari": -45},
    "gelap_kunang": {"sari": -40, "wiryo": -80},
    "menyala_lagi": {"wiryo": -70, "sari": -35},
    "sari_heran": {"sari": -30},
    "ramai_mengintip": {"sari": -40, "bu_rina": -25, "darto": -50,
                        "lastri": -30},
    "hewan_menoleh": {"sari": -40},
    "semua_menatap": {"sari": -25, "bu_rina": -20, "darto": -40,
                      "lastri": -25, "wiryo": -80},
    "wiryo_jendela": {"wiryo": -95},
    "sari_kaget_getar": {"sari": -30},
    "menatap_langit": {"sari": -55, "wiryo": -95},
    "wiryo_bicara": {"wiryo": -60, "sari": 35},
    "jendela_bintang": {"wiryo": -95},
    "sari_tertawa": {"sari": -35, "wiryo": -70},
    "tunjuk_bintang": {"sari": -45, "wiryo": -80},
    "padam_bersama": {"sari": -50, "bu_rina": -35, "darto": -30,
                      "lastri": -35, "wiryo": -95},
    "penutup": {"wiryo": -80, "sari": -40},
}

def manusia_update(tg, jenis):
    for n, r in AM.items():
        if n in PERJALANAN:
            jalur, fs = PERJALANAN[n]
            s, v = fs(tg), _turunan(fs, tg)
            (x, y, z), heading = jalur.pos(s)
            r.location = (x, y, z)
            manusia_pose(r, s, v, tg + _fase(n) * 7)
            if v > 0.05:
                r.rotation_euler = (0, 0, math.radians(heading))
            else:
                r.rotation_euler = (0, 0, math.radians(
                    HADAP.get(jenis, {}).get(n, -45 if n == "wiryo" else 30)))
        elif n in POST:
            x, y, z, hadap, duduk = POST[n]
            r.location = (x, y, z)
            r.rotation_euler = (0, 0, math.radians(hadap))
            manusia_pose(r, 0.0, 0.0, tg + _fase(n) * 4.07)
            if duduk:
                G.pose_duduk(r, duduk)
        else:   # kardi/slamet tersembunyi: parkir jauh dari koridor
            r.location = (-33.8, -27.6, 0.02) if n == "kardi" else (10.4, -19.6, 0.02)
            manusia_pose(r, 0.0, 0.0, tg)

# ---------- pose-to-pose: pose kunci tahan lalu pindah tegas ----------
# params: (ekspresi, lengan_kiri(x,y), lengan_kanan(x,y),
#          kepala(tunduk,miring), condong) derajat.
# Lengan hanya rotasi pivot bahu menyatu; ekspresi swap 1 frame di
# tengah transisi 0,14 dtk; tahan tiap pose 0,4-1,0 dtk.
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
    G.set_expr(r, expr)
    d = G._parts(r)
    for sisi, idx in (("lengan_kiri", 1), ("lengan_kanan", 2)):
        x = a[idx][0] + (b[idx][0] - a[idx][0]) * k
        y = a[idx][1] + (b[idx][1] - a[idx][1]) * k
        d[sisi].rotation_euler = (math.radians(x), math.radians(y), 0)
    tunduk = a[3][0] + (b[3][0] - a[3][0]) * k
    miring = a[3][1] + (b[3][1] - a[3][1]) * k
    # napas mikro agar pose tahan tetap hidup, tidak mengubah pose kunci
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

# kosakata pose (lengan x negatif = angkat ke depan; y = angkat samping)
P_DIAM = ("senyum", (-8, 10), (-8, -10), (2, 4), 2)
P_TUNJUK = ("kaget", (-20, 18), (-92, -6), (0, -8), 7)
P_TUNJUK_SENYUM = ("senyum", (-20, 18), (-92, -6), (-6, -6), 5)
P_TANGAN_MULUT = ("kaget", (-30, 30), (-128, -22), (-6, -10), 4)
P_TANGAN_DADA = ("senyum", (-58, 32), (-58, -32), (6, 8), 4)
P_GARUK = ("kaget", (-25, 25), (-168, -42), (8, -12), 5)
P_BAHU_ANGKAT = ("netral", (-28, 58), (-28, -58), (2, -8), 2)
P_ANGKAT_SATU = ("senyum", (-18, 16), (-152, -18), (-10, -8), 3)
P_ANGKAT_DUA = ("senyum", (-16, 128), (-16, -128), (-10, 6), 2)
P_TERTAWA = ("tertawa", (-20, 125), (-20, -125), (-13, 7), -3)
P_LANGIT = ("senyum", (-14, 14), (-14, -14), (-24, 0), -4)
P_LANGIT_TUNJUK = ("senyum", (-16, 18), (-138, -14), (-26, -6), -4)
P_MENGINTIP = ("kaget", (-62, 52), (-62, -52), (10, 14), 14)
P_BERBISIK_KIRI = ("kaget", (-118, 38), (-35, -25), (6, 18), 10)
P_BERBISIK_KANAN = ("kaget", (-35, 25), (-118, -38), (6, -18), 10)
P_BICARA = ("senyum", (-30, 22), (-62, -20), (4, -7), 6)
P_BICARA2 = ("senyum", (-58, 26), (-28, -24), (7, 7), 6)
P_HARU = ("senyum", (-52, 30), (-40, -28), (9, 10), 5)
P_KAGET_LONJAK = ("kaget", (-35, 105), (-35, -105), (-14, -6), -6)
P_NETRAL_DIAM = ("netral", (-8, 10), (-8, -10), (3, -5), 2)
P_SAPU_A = ("senyum", (-48, 18), (-30, -14), (16, 6), 12)
P_SAPU_B = ("senyum", (-28, 14), (-50, -18), (16, -6), 12)
P_JEMUR_A = ("senyum", (-132, 24), (-70, -20), (-12, 6), 2)
P_JEMUR_B = ("senyum", (-70, 20), (-132, -24), (-12, -6), 2)
P_LAYANI_A = ("senyum", (-66, 16), (-40, -16), (10, 5), 8)
P_LAYANI_B = ("senyum", (-40, 16), (-78, -12), (6, -6), 8)
P_TENDANG = ("tertawa", (-30, 55), (-30, -55), (4, 8), 6)

SEQ = {
    # aktor utama per jenis shot: [(tahan_detik, pose), ...]
    "sari_kaget": {"sari": [(0.55, P_NETRAL_DIAM), (0.85, P_TANGAN_MULUT),
                            (0.8, P_TUNJUK), (0.7, P_TANGAN_MULUT)]},
    "sari_kaget_getar": {"sari": [(0.8, P_KAGET_LONJAK),
                                  (0.75, P_TANGAN_MULUT),
                                  (0.8, P_LANGIT_TUNJUK)]},
    "berbisik": {
        "sari": [(0.7, P_BERBISIK_KANAN), (0.65, P_TANGAN_MULUT),
                 (0.7, P_BERBISIK_KIRI)],
        "bu_rina": [(0.65, P_TANGAN_MULUT), (0.7, P_BERBISIK_KIRI),
                    (0.65, P_BAHU_ANGKAT)],
        "darto": [(0.7, P_BAHU_ANGKAT), (0.65, P_BERBISIK_KANAN),
                  (0.7, P_TANGAN_DADA)]},
    "penasaran_cu": {
        "sari": [(0.75, P_TANGAN_MULUT), (0.7, P_GARUK),
                 (0.75, P_TUNJUK)],
        "bu_rina": [(0.7, P_BERBISIK_KIRI), (0.75, P_TANGAN_MULUT),
                    (0.7, P_BAHU_ANGKAT)]},
    "sari_curiga": {
        "sari": [(0.8, P_TUNJUK), (0.7, P_BAHU_ANGKAT),
                 (0.8, P_TUNJUK_SENYUM)],
        "wiryo": [(0.9, P_TANGAN_DADA), (0.8, P_DIAM)],
        "bu_rina": [(0.8, P_BERBISIK_KIRI), (0.8, P_TANGAN_MULUT)],
        "darto": [(0.8, P_BAHU_ANGKAT), (0.8, P_BERBISIK_KANAN)]},
    "mengintip": {"sari": [(0.95, P_MENGINTIP), (0.7, P_TANGAN_MULUT),
                           (0.95, P_MENGINTIP)]},
    "sari_heran": {"sari": [(0.8, P_GARUK), (0.7, P_BAHU_ANGKAT),
                            (0.8, P_TUNJUK_SENYUM)]},
    "ramai_mengintip": {
        "sari": [(0.85, P_MENGINTIP), (0.65, P_BERBISIK_KANAN)],
        "bu_rina": [(0.7, P_BERBISIK_KIRI), (0.8, P_MENGINTIP)],
        "darto": [(0.8, P_TANGAN_DADA), (0.7, P_BERBISIK_KANAN)],
        "lastri": [(0.75, P_TANGAN_MULUT), (0.8, P_MENGINTIP)]},
    "semua_menatap": {
        "sari": [(0.95, P_TUNJUK), (0.8, P_TANGAN_MULUT)],
        "bu_rina": [(0.9, P_TANGAN_MULUT), (0.8, P_BAHU_ANGKAT)],
        "darto": [(0.9, P_BAHU_ANGKAT), (0.85, P_TANGAN_DADA)],
        "lastri": [(0.85, P_MENGINTIP), (0.8, P_TANGAN_MULUT)],
        "wiryo": [(0.95, P_LANGIT), (0.85, P_DIAM)]},
    "padam": {
        "wiryo": [(0.95, P_LANGIT), (0.85, P_DIAM)],
        "sari": [(0.8, P_TANGAN_MULUT), (0.85, P_TUNJUK)],
        "bu_rina": [(0.8, P_TANGAN_MULUT), (0.8, P_BERBISIK_KIRI)],
        "darto": [(0.85, P_BAHU_ANGKAT), (0.8, P_TANGAN_DADA)],
        "lastri": [(0.8, P_TANGAN_MULUT), (0.85, P_MENGINTIP)]},
    "padam_bersama": {
        "sari": [(0.95, P_LANGIT), (0.8, P_LANGIT_TUNJUK)],
        "bu_rina": [(0.9, P_LANGIT), (0.85, P_TANGAN_DADA)],
        "darto": [(0.9, P_LANGIT), (0.85, P_DIAM)],
        "lastri": [(0.9, P_LANGIT), (0.85, P_TANGAN_DADA)],
        "wiryo": [(0.95, P_LANGIT), (0.85, P_HARU)]},
    "menatap_langit": {
        "sari": [(0.95, P_LANGIT), (0.8, P_TANGAN_DADA)],
        "wiryo": [(0.95, P_LANGIT), (0.85, P_HARU)]},
    "wiryo_jendela": {"wiryo": [(0.95, P_LANGIT), (0.85, P_HARU)]},
    "jendela_bintang": {"wiryo": [(0.95, P_LANGIT), (0.85, P_DIAM)]},
    "wiryo_bicara": {
        "wiryo": [(0.85, P_BICARA), (0.8, P_HARU), (0.85, P_BICARA2),
                  (0.8, P_LANGIT)],
        "sari": [(0.9, P_TANGAN_DADA), (0.85, P_TANGAN_MULUT)]},
    "sari_tertawa": {
        "sari": [(0.85, P_TERTAWA), (0.6, P_ANGKAT_DUA),
                 (0.85, P_TERTAWA)],
        "wiryo": [(0.9, P_TANGAN_DADA), (0.85, P_DIAM)]},
    "tunjuk_bintang": {
        "sari": [(0.9, P_LANGIT_TUNJUK), (0.75, P_TERTAWA),
                 (0.85, P_LANGIT_TUNJUK)],
        "wiryo": [(0.9, P_LANGIT), (0.85, P_TANGAN_DADA)]},
    "menyala_lagi": {
        "wiryo": [(0.9, P_TANGAN_DADA), (0.85, P_DIAM)],
        "sari": [(0.8, P_TANGAN_MULUT), (0.85, P_TANGAN_DADA)]},
    "gelap_kunang": {
        "sari": [(0.95, P_MENGINTIP), (0.85, P_TANGAN_MULUT)],
        "wiryo": [(0.95, P_LANGIT), (0.85, P_DIAM)]},
    "rumah_wiryo": {
        "wiryo": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
        "sari": [(0.85, P_DIAM), (0.8, P_TANGAN_DADA)]},
    "rumah_gelap": {"wiryo": [(0.95, P_LANGIT), (0.85, P_DIAM)]},
    "jam_cu": {"wiryo": [(0.85, P_TUNJUK_SENYUM), (0.8, P_TANGAN_DADA)],
               "sari": [(0.9, P_MENGINTIP), (0.8, P_TANGAN_MULUT)]},
    "sari_ke_pagar": {
        "sari": [(0.85, P_TUNJUK), (0.8, P_MENGINTIP)],
        "wiryo": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)]},
    "hewan_menoleh": {"sari": [(0.9, P_MENGINTIP), (0.8, P_TANGAN_MULUT)]},
}
# ambient ramai: siklus pose-to-pose per post, offset fase beda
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
    "mbah_karto": [(0.9, P_DIAM), (0.85, P_BICARA), (0.9, P_LANGIT)],
    "wati": [(0.85, P_TANGAN_DADA), (0.8, P_BICARA)],
    "rahmat": [(0.9, P_DIAM), (0.85, P_BICARA)],
    "joko": [(0.8, P_ANGKAT_SATU), (0.85, P_TERTAWA)],
    "agus": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
    "lurah": [(0.9, P_BICARA), (0.9, P_DIAM)],
    "haji": [(0.95, P_TANGAN_DADA), (0.9, P_DIAM)],
    "bu_rina": [(0.85, P_DIAM), (0.8, P_BICARA)],
    "darto": [(0.85, P_DIAM), (0.8, P_BICARA2)],
    "lastri": [(0.85, P_DIAM), (0.8, P_TANGAN_DADA)],
    "sari": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
    "wiryo": [(0.9, P_DIAM), (0.85, P_TANGAN_DADA)],
}
BOB_JENIS = {"sari_tertawa": {"sari": 1.0}, "tunjuk_bintang": {"sari": 0.7}}

def gerak(jenis, t, u, nama, tg, cast):
    seqs = SEQ.get(jenis, {})
    for n in cast:
        if n in SEMBUNYI_SELALU or n not in AM:
            continue
        r = AM[n]
        # aktor sedang jalan: lengan ayun jalan dipertahankan, hanya
        # ekspresi + kepala dari pose (tidak melawan langkah)
        v = abs(_turunan(PERJALANAN[n][1], tg)) if n in PERJALANAN else 0.0
        if n in seqs:
            seq = seqs[n]
            if v > 0.08:
                a, b, k = _pose_at(seq, t)
                G.set_expr(r, b[0] if k >= 0.5 else a[0])
                d = G._parts(r)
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
    # gigi yatim tidak pernah tampil (tertawa tanpa gigi)
    for o in GIGI:
        o.hide_render = True

# ---------- hewan hidup (kucing anjing ayam bebek kambing burung) ----------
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

def _anak(root_obj, potongan):
    return [c for c in root_obj.children_recursive
            if potongan in c.name] if root_obj else []

def _pose_scalar(seq, t):
    """Pose-to-pose skalar: tahan lalu pindah tegas (hewan)."""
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

# kucing berdiri jalan dari barat warung ke pagar; anjing dari pos ronda
# ke pagar; keduanya berhenti dan menoleh ke rumah Wiryo (09b).
JALUR_KUCING = Jalur([(-3.6, -3.2, 0.02), (-1.5, -6.5, 0.02),
                      (1.0, -10.0, 0.02), (3.55, -11.35, 0.02)])
_s_kucing = pchip([(T("01a_atas_desa_malam"), 0.0),
                   (T("05b_pagar_bambu", 0.3), 0.0),
                   (T("09b_kucing_anjing_menoleh", 0.35), JALUR_KUCING.total),
                   (T("15b_penutup_desa_ramai"), JALUR_KUCING.total)])
JALUR_ANJING = Jalur([(-5.3, -20.6, 0.02), (-2.5, -17.8, 0.02),
                      (1.2, -14.8, 0.02), (2.45, -13.1, 0.02)])
_s_anjing = pchip([(T("01a_atas_desa_malam"), 0.0),
                   (T("07b_lampu_menyala_lagi", 0.3), 0.0),
                   (T("09b_kucing_anjing_menoleh", 0.4), JALUR_ANJING.total),
                   (T("15b_penutup_desa_ramai"), JALUR_ANJING.total)])

def hewan_update(tg, jenis):
    # kucing duduk di dalam pagar: menoleh pose-to-pose + ekor bergerak
    k1 = _rm("RM_kucing_1")
    if k1:
        loc, rot = HEWAN_BASE["RM_kucing_1"]
        toleh = _pose_scalar([(0.85, 0.0), (0.8, 0.55), (0.85, -0.3)], tg)
        k1.location = loc
        k1.rotation_euler = (0, 0, rot[2] + toleh)
        for j, e in enumerate(_anak(k1, "_ekor")):
            e.rotation_euler.z = math.sin(tg * 2.2 + j) * 0.12
    # kucing jalan -> berhenti menoleh ke rumah (kepala/badan tegas)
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
    # anjing jalan -> berhenti, ekor bergoyang, menoleh ke rumah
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
    # ayam mematuk pose-to-pose + jalan kecil melingkar di tempatnya
    for i, n in enumerate(("RM_ayam_1", "RM_ayam_2", "RM_ayam_3")):
        o = _rm(n)
        if not o:
            continue
        loc, rot = HEWAN_BASE[n]
        patuk = _pose_scalar([(0.7, 0.0), (0.55, 1.0), (0.7, 0.15),
                              (0.55, 1.0)], tg + i * 0.83)
        ang = tg * 0.22   # formasi sefase: jarak antar-ayam tetap
        o.location = (loc[0] + 0.22 * math.cos(ang),
                      loc[1] + 0.22 * math.sin(ang),
                      loc[2] + 0.02 * patuk)
        o.rotation_euler = (math.radians(13 * patuk), 0,
                            rot[2] + 0.5 * math.sin(tg * 0.45 + i * 2.0))
    # bebek bergoyang jalan kecil (waddle) berkelompok, tidak saling tembus
    for i, n in enumerate(("RM_bebek_1", "RM_bebek_2", "RM_bebek_3")):
        o = _rm(n)
        if not o:
            continue
        loc, rot = HEWAN_BASE[n]
        ang = tg * 0.30   # formasi sefase: jarak antar-bebek tetap
        o.location = (loc[0] + 0.30 * math.cos(ang),
                      loc[1] + 0.30 * math.sin(ang),
                      loc[2] + 0.012 * abs(math.sin(tg * 5.0 + i * 2.0)))
        o.rotation_euler = (0, math.radians(7 * math.sin(tg * 5.0 + i * 2.0)),
                            rot[2] + 0.45 * math.sin(tg * 0.30))
    # kambing makan: badan menunduk pose-to-pose, ekor + telinga bergerak
    for i, n in enumerate(("RM_kambing_1", "RM_kambing_2")):
        o = _rm(n)
        if not o:
            continue
        loc, rot = HEWAN_BASE[n]
        makan = _pose_scalar([(0.95, 1.0), (0.8, 0.1), (0.95, 0.85)],
                             tg + i * 1.37)
        o.location = (loc[0], loc[1], loc[2] + 0.015 * makan)
        o.rotation_euler = (math.radians(9 * makan), 0,
                            rot[2] + 0.18 * math.sin(tg * 0.4 + i * 2.4))
        for e in _anak(o, "_ekor"):
            e.rotation_euler.z = math.sin(tg * 4.2 + i) * 0.20
    # burung di kabel: bob, menoleh, kepak kecil berkala; satu melompat
    # sepanjang kabel mengikuti lengkung sag kabel listrik.
    for i in range(5):
        o = _rm(f"RM_burung_kabel_{i}")
        if not o:
            continue
        loc, rot = HEWAN_BASE[f"RM_burung_kabel_{i}"]
        kepak = _pose_scalar([(1.6, 0.0), (0.45, 1.0), (1.6, 0.0)],
                             tg + i * 1.13)
        x, y, z = loc
        if i == 2:   # melompat di kabel y-9 -> -7,2 -> kembali
            u = _pose_scalar([(1.4, 0.0), (0.9, 1.0), (1.4, 0.0)], tg)
            y = loc[1] + 1.8 * u
            z = 4.45 + 0.21 * ((y + 6.0) / 6.0) ** 2 + 0.10 * math.sin(u * math.pi)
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

# ---------- hidup global: kunang bintang bulan daun jemuran bola uap ----------
KUNANG = []
_kunang_root = _rm("WL_kunang_kunang")
if _kunang_root:
    KUNANG = [(o, tuple(o.location)) for o in _kunang_root.children]
BINTANG = []
_langit = _rm("WL_langit_malam")
BULAN = None
if _langit:
    for o in _langit.children:
        if o.name.startswith("WL_bintang"):
            BINTANG.append((o, tuple(o.scale)))
        elif o.name.startswith("WL_bulan"):
            BULAN = (o, tuple(o.location))
# daun sepoi: kanopi beringin + akar gantung + rumput/bunga koridor +
# semak ramai. Batang/akar asli beringin TIDAK dirotasi (kokoh).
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
        p = o.matrix_world.translation
        if -14 < p.x < 14 and -28 < p.y < 18:
            DAUN.append((o, tuple(o.rotation_euler), 0.030))
for i in range(4):
    o = _rm(f"RM_semak_ramai_{i}")
    if o:
        DAUN.append((o, tuple(o.rotation_euler), 0.010))
print("GOYANG daun/rumput/semak", len(DAUN), "kunang", len(KUNANG),
      "bintang", len(BINTANG), flush=True)
JEMURAN = []
for _n in ("RM_jemuran_1", "RM_jemuran_2"):
    _r = _rm(_n)
    if _r:
        for o in _r.children_recursive:
            if "_baju" in o.name:
                JEMURAN.append((o, tuple(o.rotation_euler)))

def hidup(tg):
    for i, (o, base) in enumerate(KUNANG):
        o.location = (base[0] + 0.40 * math.sin(tg * 0.53 + i * 2.1),
                      base[1] + 0.40 * math.cos(tg * 0.41 + i * 1.7),
                      base[2] + 0.22 * math.sin(tg * 0.83 + i * 2.7))
        s = 0.021 * (0.45 + 0.55 * (0.5 + 0.5 * math.sin(tg * 2.4 + i * 1.93)))
        o.scale = (s, s, s)
    for i, (o, base) in enumerate(BINTANG):
        k = 0.75 + 0.45 * (0.5 + 0.5 * math.sin(tg * 1.9 + i * 2.39))
        o.scale = (base[0] * k, base[1] * k, base[2] * k)
    if BULAN:
        o, base = BULAN
        o.location = (base[0] + 0.018 * tg, base[1], base[2] + 0.006 * tg)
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
    # bola anak memantul bolak-balik Bima <-> Sinta, berputar sebanding
    bola = _rm("RM_bola_anak")
    if bola:
        u = 0.5 + 0.5 * math.sin(tg * 2 * math.pi / 2.3)
        a, b = Vector((-5.35, 11.75, 0.16)), Vector((-4.55, 12.25, 0.16))
        p = a.lerp(b, u)
        p.z += 0.38 * math.sin(u * math.pi)
        bola.location = p
        bola.rotation_euler = (tg * 2.6, 0, tg * 1.1)
    sapu = _rm("RM_sapu_bu_ani")
    if sapu:
        loc, rot = HEWAN_BASE["RM_sapu_bu_ani"]
        sapu.rotation_euler = (rot[0] + math.sin(tg * 2 * math.pi / 1.44) * 0.10,
                               rot[1], rot[2] + math.sin(tg * 2 * math.pi / 1.44) * 0.16)
    for i, o in enumerate(UAP):
        u = (tg * 0.32 + i / len(UAP)) % 1.0
        o.location = (3.1 + 0.16 * math.sin(tg * 1.3 + i * 2.2) * u,
                      -5.05 + 0.10 * u, 1.95 + 0.95 * u)
        s = 0.045 + 0.10 * u
        o.scale = (s, s, s * 0.8)
        o.hide_render = u > 0.92
    for r, x0 in AWAN:
        r.location.x = -55 + ((x0 + 55 + tg * 0.35) % 95)
    for i, o in enumerate(DAUN_JATUH):
        jatuh = (tg * 0.13 + i * 0.29) % 1.0
        o.location = (0.2 + math.sin(tg * 1.7 + i * 2.4) * 1.1 + i * 0.35,
                      -14.8 + math.cos(tg * 1.1 + i) * 1.5 + jatuh * 1.2,
                      3.1 - jatuh * 2.95)
        o.rotation_euler = (tg * 2.3 + i, tg * 1.8, i * 1.3)

# ---------- lampu Wiryo + jam dinding 9 ----------
_CAHAYA_WIRYO = _rm("WL_cahaya_teras_wiryo")
def lampu_wiryo(nyala):
    for o in bpy.data.objects:
        if o.name.startswith(("WL_cahaya_jendela", "WL_bohlam_teras")):
            o.hide_render = not nyala
    if _CAHAYA_WIRYO:
        _CAHAYA_WIRYO.hide_render = not nyala
        _CAHAYA_WIRYO.data.energy = 18 if nyala else 0

# pivot jarum di poros jam agar jarum berputar tepat di pusat muka jam
JARUM = {}
_jam = _rm("WL_jam_dinding")
if _jam:
    bpy.context.view_layer.update()
    for kunci, nama in (("panjang", "WL_jarum_panjang"),
                        ("pendek", "WL_jarum_pendek")):
        jarum = _rm(nama)
        if not jarum:
            continue
        pivot = bpy.data.objects.new(f"wl_pivot_jarum_{kunci}", None)
        scene.collection.objects.link(pivot)
        pivot.parent = _jam
        pivot.location = (-0.06, 0, 0)
        bpy.context.view_layer.update()
        mw = jarum.matrix_world.copy()
        jarum.parent = pivot
        jarum.matrix_parent_inverse = pivot.matrix_world.inverted()
        jarum.matrix_world = mw
        JARUM[kunci] = pivot
# sudut jarum panjang dari angka 12 (derajat, negatif = sebelum jam 9):
# mendekati 0, tepat 0 saat padam, lewat sesudah menyala; antar-malam
# kembali mendekati 9 sesuai naskah.
JAM_SUDUT = {
    "01a_atas_desa_malam": (-26, -18), "01b_warung_bakso_ramai": (-18, -12),
    "02a_rumah_wiryo_lampu": (-12, -8), "02b_jam_sembilan_cu": (-14, 0),
    "02c_lampu_padam": (0, 3), "03a_sari_kaget": (3, 6),
    "03b_rumah_gelap_cu": (6, 8), "04a_tetangga_berbisik": (8, 11),
    "04b_wajah_penasaran_cu": (11, 13), "05a_sari_curiga": (-30, -24),
    "05b_pagar_bambu": (-24, -18), "06a_sari_mengintip": (-18, -14),
    "06b_jam_bergerak_sembilan": (-14, 0), "06c_padam_pertama": (0, 3),
    "07a_gelap_sepuluh_detik": (3, 6), "07b_lampu_menyala_lagi": (6, 9),
    "08a_sari_heran": (9, 12), "08b_pintu_tetap_tertutup": (12, 15),
    "09a_tetangga_mengintip_ramai": (-16, -10),
    "09b_kucing_anjing_menoleh": (-10, -5), "09c_semua_menatap_rumah": (-5, -2),
    "10a_padam_kedua": (0, 3), "10b_bayangan_wiryo_jendela": (3, 6),
    "11a_sari_melihat_wiryo": (6, 8), "11b_langit_atas_rumah": (8, 10),
    "12a_sari_menatap_langit": (-4, -1), "12b_bulan_bintang_kunang": (-1, 2),
    "13a_wiryo_bicara_haru": (2, 5), "13b_jendela_bintang": (5, 7),
    "14a_sari_tertawa": (7, 10), "14b_sari_menunjuk_bintang": (10, 12),
    "15a_lampu_padam_bersama": (0, 3), "15b_penutup_desa_ramai": (3, 7),
}
def jam_update(nama, u):
    a, b = JAM_SUDUT.get(nama, (0, 0))
    sudut = a + (b - a) * u
    if "panjang" in JARUM:
        JARUM["panjang"].rotation_euler = (math.radians(sudut), 0, 0)
    if "pendek" in JARUM:   # jarum pendek tepat ke 9 saat sudut 0
        JARUM["pendek"].rotation_euler = (math.radians(sudut / 12.0), 0, 0)
    return sudut

# ---------- kamera pose-to-pose: gerak lambat kontinu, hard cut ----------
GETAR = {"11a_sari_melihat_wiryo"}   # frame getar HANYA kaget ini
def kamera_anim(gerak_cam, u, loc, target, lens, nama, tg, dur):
    loc, target = Vector(loc), Vector(target)
    e = 0.18 * u + 0.82 * _ss(u)     # tidak pernah diam total
    pos, tgt, ln = loc.copy(), target.copy(), lens
    if gerak_cam == "zoom_rumah":
        pos = Vector((-10.5, -27.5, 13.5)).lerp(Vector((-7.2, -22.5, 10.0)), e)
        tgt = Vector((4.2, -9.5, 0.6)).lerp(Vector((4.9, -11.4, 0.9)), e)
        ln = 34 + 5 * e
    elif gerak_cam == "zoom_out":
        pos = Vector((-5.0, -19.0, 6.5)).lerp(Vector((-9.5, -24, 9.5)), e)
        tgt = Vector((3.8, -8.5, 0.8)).lerp(Vector((3.2, -9.5, 0.8)), e)
        ln = 36 - 2 * e
    elif gerak_cam == "pan_langit":
        pos = loc + Vector((0, 0.8 * e, 0.6 * e))
        tgt = target.lerp(Vector((-12, -25, 15)), e)
    elif gerak_cam == "pan_atas":
        pos = loc + Vector((0.25 * e, 0, 0.30 * e))
        tgt = target + Vector((0, 0, 0.95 * e))
    elif gerak_cam == "pan_kanan":
        pos = loc + Vector((0.75 * e, 0.25 * e, 0.10 * e))
        tgt = target + Vector((0.45 * e, 0, 0))
    elif gerak_cam == "orbit_pagar":
        pos = Vector((1.8, -16.2, 1.8)).lerp(Vector((1.3, -12.2, 1.65)), e)
        pos.x -= math.sin(e * math.pi) * 0.35
        tgt = target + Vector((0.15 * e, 0.3 * e, 0))
    elif gerak_cam == "orbit_cu":
        ang = (e - 0.5) * math.radians(15)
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
    cam.location = pos; cam.data.lens = ln
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    if nama in GETAR and u * dur < 0.32:
        env = (1 - (u * dur) / 0.32) ** 1.5
        cam.rotation_euler.z += math.sin(tg * 90) * 0.011 * env
    return pos

# sembunyikan objek jauh per shot (render ringan, seperti still)
_HIDE_AWAL = {o.name: o.hide_render for o in bpy.data.objects}
_KHUSUS = ("AM_", "RM_", "WL_", "wl_", "DS_", "beringin", "Kamera")
def culling(target):
    for o in bpy.data.objects:
        anc, khusus = o, False
        while anc:
            if anc.name.startswith(_KHUSUS):
                khusus = True; break
            anc = anc.parent
        if khusus:
            if o.name.startswith("DS_") or o.name.split('.')[0] == "gigi":
                o.hide_render = True
            continue
        if o.type == 'MESH':
            d = (o.matrix_world.translation - Vector(target)).length
            o.hide_render = _HIDE_AWAL.get(o.name, False) or (
                d > 44 and 'gunung' not in o.name.lower()
                and 'tanah' not in o.name.lower())

# ---------- slim blend mandiri untuk release GitHub ----------
def slim():
    """Sejalan slim_wiryo.py: simpan 25 penduduk + RM_ + WL_ + tanah/
    gunung/jalan + koridor desa x[-24,24] y[-36,24]; buang DS_, gigi,
    kebun sawit/padi jauh. File asli tidak disentuh."""
    keep_prefix = ("AM_", "RM_", "WL_", "tanah", "gunung", "jalan_utama",
                   "beringin")
    keep_name = {"Matahari_Hangat", "Kamera", "Target", "Kamera_AM"}
    for o in list(bpy.data.objects):
        if o.name.startswith("DS_") or o.name.split('.')[0] == "gigi":
            bpy.data.objects.remove(o, do_unlink=True); continue
        if o.name in keep_name or o.type == 'LIGHT':
            continue
        anc, keep = o, False
        while anc:
            if anc.name.startswith(keep_prefix):
                keep = True; break
            anc = anc.parent
        if keep:
            continue
        if o.type in ('MESH', 'CURVE'):
            p = o.matrix_world.translation
            if not (-24 <= p.x <= 24 and -36 <= p.y <= 24):
                bpy.data.objects.remove(o, do_unlink=True)
    for img in bpy.data.images:
        if img.size[0] > 512 or img.size[1] > 512:
            img.scale(min(512, img.size[0]), min(512, img.size[1]))
    for mesh in list(bpy.data.meshes):
        if len(mesh.polygons) <= 40000:
            continue
        salinan = mesh.copy()
        tmp = bpy.data.objects.new("tmp_decimate", salinan)
        scene.collection.objects.link(tmp)
        mod = tmp.modifiers.new("ramping", "DECIMATE")
        mod.ratio = max(0.05, 40000 / len(mesh.polygons))
        bpy.context.view_layer.objects.active = tmp
        try:
            bpy.ops.object.modifier_apply(modifier=mod.name)
            for o in bpy.data.objects:
                if o.type == "MESH" and o.data == mesh:
                    o.data = salinan
            print("DECIMATE", mesh.name, len(salinan.polygons), flush=True)
        except Exception as e:
            print("DECIMATE_GAGAL", mesh.name, e, flush=True)
        bpy.data.objects.remove(tmp, do_unlink=True)
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True,
                                       do_recursive=True)
    bpy.ops.file.pack_all()
    tujuan = os.path.join(BASE, "slim_desa_wiryo.blend")
    bpy.ops.wm.save_as_mainfile(filepath=tujuan, compress=True)
    print("SLIM", tujuan, os.path.getsize(tujuan),
          "objek", len(bpy.data.objects), flush=True)

# ---------- siapkan satu frame (dipakai render + audit) ----------
def siapkan(f, tl, aktif=[None]):
    nama, jenis, cast, nyala, loc, target, lens, gc, s0, s1 = next(
        x for x in tl if x[8] <= f <= x[9])
    if nama != aktif[0]:
        aktif[0] = nama; culling(target)
        print("SHOT", nama, s0, s1, "lampu", "NYALA" if nyala else "PADAM",
              flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS; tg = f / FPS
    hanya(cast)
    hidup(tg)
    manusia_update(tg, jenis)
    gerak(jenis, t, u, nama, tg, cast)
    hanya(cast)   # set_expr gerak tidak boleh memunculkan aktor tersembunyi
    hewan_update(tg, jenis)
    lampu_wiryo(nyala)
    sudut = jam_update(nama, u)
    pos = kamera_anim(gc, u, loc, target, lens, nama, tg, (s1 - s0 + 1) / FPS)
    return nama, jenis, cast, nyala, sudut, pos

def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = lebar, int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][9]
    print("TOTAL_FRAME", total, "TIMELINE",
          "final" if os.path.exists(os.path.join(BASE, "timeline.json"))
          else "placeholder-merata", flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        nama = siapkan(f, tl, aktif)[0]
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

def audit():
    """Bukti terukur: jarak antar-aktor/hewan tampil (anti-tembus),
    lampu per shot, sudut jam, gerak kamera kontinu, pivot bahu,
    gigi tampil. Tanpa render."""
    tl = timeline(); aktif = [None]
    hewan = ["RM_kucing_1", "RM_kucing_2", "RM_anjing_jaga", "RM_ayam_1",
             "RM_ayam_2", "RM_ayam_3", "RM_bebek_1", "RM_bebek_2",
             "RM_bebek_3", "RM_kambing_1", "RM_kambing_2"]
    for x in tl:
        nama, jenis, cast, nyala = x[0], x[1], x[2], x[3]
        fmid = (x[8] + x[9]) // 2
        _, _, _, _, sudut, pos = siapkan(fmid, tl, aktif)
        pos2 = siapkan(min(fmid + 5, x[9]), tl, aktif)[5]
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
        gigi_tampil = sum(1 for o in bpy.data.objects
                          if o.name.split('.')[0] == "gigi"
                          and not o.hide_render)
        bahu = []
        for n in ("sari", "wiryo"):
            d = G._parts(AM[n])
            bahu.append(tuple(round(v, 3) for v in d["lengan_kiri"].location)
                        + tuple(round(v, 3) for v in d["lengan_kanan"].location))
        print(f"AUDIT {nama} lampu={'NYALA' if nyala else 'PADAM'} "
              f"jam_sudut={sudut:.1f} jarak_min={dmin:.2f} {pasangan} "
              f"cam_gerak_5f={(pos2 - pos).length:.3f} gigi={gigi_tampil} "
              f"bahu_sari={bahu[0]} bahu_wiryo={bahu[1]}", flush=True)
    print("AUDIT_TOTAL_FRAME", tl[-1][9], "SHOT", len(tl), flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "slim":
    slim()
elif args and args[0] == "render":
    render(int(args[1]), int(args[2]), args[3],
           int(args[4]) if len(args) > 4 else 16,
           int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "qa":
    # qa OUTDIR SAMPLES LEBAR FRAME... : frame uji tersebar
    for fr in [int(x) for x in args[4:]]:
        render(fr, fr, args[1], int(args[2]), int(args[3]))
elif args and args[0] == "audit":
    audit()
elif args and args[0] == "total":
    tl = timeline()
    print("TOTAL_FRAME", tl[-1][9], "SHOT", len(tl), "TIMELINE",
          "final" if os.path.exists(os.path.join(BASE, "timeline.json"))
          else "placeholder-merata")
    for x in tl:
        print("SHOTRANGE", x[0], x[8], x[9],
              "NYALA" if x[3] else "PADAM")
print("ANIMASI_SELESAI")
