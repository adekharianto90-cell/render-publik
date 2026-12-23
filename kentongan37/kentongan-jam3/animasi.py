#!/usr/bin/env python3
"""Animasi Kentongan Jam 3 — Desa Sei Rotan, style editing konon.

Fondasi produksi tahap A (23 Des 2026): modul gerak bersama teruji di
bukti_gerak.py + kerangka 42 shot mengikuti naskah-shotlist.md (durasi
shot list, kamera dari still revisi 02/05/08/09/11/15 dan still lain).
Belum VO final: timing memakai durasi shot list; subtitle karaoke
dihitung proporsional per kata dari teks shot (hook `subtitle_karaoke`),
nanti diganti timing VO asli tanpa mengubah staging.

Jalan: blender -b desa_gaya_asalmula.blend --python kentongan-jam3/animasi.py
Env: SHOT=2 (atau 2,28,29) FPS=24 SAMPLES=16 RES=720x1280
     OUT=kentongan-jam3/frames  FRAME_AWAL=0 FRAME_AKHIR=9999
     AUDIT=1 (hanya audit gerak numerik, tanpa render)

Aturan gerak (standar konon 23 Des + logika fisik 22 Des):
- pose-to-pose, transisi halus 0,45 dtk smootherstep, tidak patah-patah
- anti-tembus: pemukul kontak hanya menyentuh permukaan kentongan,
  tidak menembus; sesudah digantung lurus tidak ada kontak
- logika fisik: kontak pemukul hanya karena tergantung miring + angin;
  kelelawar hinggap di tali, bobotnya memiringkan kentongan
- jalan ~1 langkah/detik, kaki bergantian, kecepatan maju sebanding
  langkah (~0,58 m/dtk), posisi kontinu antar-shot
- tertawa: tangan ke atas, perut bergoyang, mulut terbuka berlubang
  lidah merah muda tanpa gigi/blush (pose_tertawa gaya_asalmula)
- dialog: mulut bergerak mengikuti amplitudo; narasi mulut tertutup
- siku polos, tekukan terkunci -22..0 derajat (G.kunci_siku)
- jilbab membingkai wajah tanpa menutup pipi (aset blend, tidak diubah)
"""
import math, os, sys
import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import gaya_asalmula as G

TRANSISI = 0.45          # detik, smootherstep antar-pose
LANGKAH_PER_DETIK = 1.0  # jalan ~1 langkah/detik
KECEPATAN_JALAN = 0.58   # m/dtk, sebanding ayunan kaki 32 derajat

# ---------------------------------------------------------------- util
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def smootherstep(x):
    x = clamp(x)
    return x * x * x * (x * (x * 6 - 15) + 10)

def lerp(a, b, s):
    return a + (b - a) * s

def lerp3(a, b, s):
    return tuple(lerp(a[i], b[i], s) for i in range(3))

def envelope(t, t0, t1, masuk=TRANSISI, keluar=TRANSISI):
    """0 sebelum t0, naik smootherstep, 1, turun smootherstep sesudah t1."""
    if t < t0 or t > t1 + keluar:
        return 0.0
    if t < t0 + masuk:
        return smootherstep((t - t0) / masuk)
    if t > t1:
        return 1.0 - smootherstep((t - t1) / keluar)
    return 1.0

# ---------------------------------------------------------------- dunia
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = int(os.environ.get("SAMPLES", "16"))
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.04
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
_res = os.environ.get("RES", "720x1280").split("x")
scene.render.resolution_x, scene.render.resolution_y = int(_res[0]), int(_res[1])
scene.view_settings.view_transform = 'Standard'
if scene.render.use_persistent_data:
    scene.render.use_persistent_data = False

def wajib(nama):
    o = bpy.data.objects.get(nama)
    if o is None:
        raise RuntimeError(
            f"{nama} tidak ada — pakai desa_gaya_asalmula.blend yang sudah "
            "digabung aset Aset_Kentongan_Jam3 (23 Des 2026)")
    return o

PAPAN = wajib("KJ3_papan_kapur"); JAM = wajib("KJ3_jam_pos")
TALI = wajib("KJ3_tali_kentongan"); KELELAWAR = wajib("KJ3_kelelawar")
PEMUKUL_MIRING = wajib("KJ3_pemukul_miring")
PEMUKUL_LURUS = wajib("KJ3_pemukul_lurus")
LAMPU_BARU = wajib("KJ3_lampu_baru"); KOPI = wajib("KJ3_kopi_ronda")
KENTONGAN = wajib("RM_kentongan")
DAUN = [wajib(f"KJ3_daun{i}") for i in range(7)]
TALLY = [wajib(f"KJ3_tally{i+1}") for i in range(3)]
CORET = wajib("KJ3_coretan_aman")
SAYAP = {s: (wajib(f"KJ3_sayap_{s}"), wajib(f"KJ3_sayap_{s}_engsel"))
         for s in ("kiri", "kanan")}

# celah/ring/simpul ikut bergoyang bersama badan kentongan (posisi dunia
# dipertahankan saat reparent); tali utama tetap di tiang.
for _o in list(bpy.data.objects):
    if _o.name.startswith(("KJ3_kentongan_celah", "KJ3_kentongan_ring")) \
            or _o.name == "KJ3_simpul":
        _m = _o.matrix_world.copy()
        _o.parent = KENTONGAN
        _o.matrix_parent_inverse = KENTONGAN.matrix_world.inverted()
        _o.matrix_world = _m
KENTONGAN_POS0 = tuple(KENTONGAN.location)

# pivot pemukul di titik gantung talinya: ayunan = rotasi pivot,
# kepala pemukul menyapu busur wajar, bukan bergeser lurus.
def buat_pivot(root, titik_gantung, nama):
    piv = bpy.data.objects.new(nama, None)
    scene.collection.objects.link(piv)
    piv.location = titik_gantung
    bpy.context.view_layer.update()
    for c in list(root.children):
        m = c.matrix_world.copy()
        c.parent = piv
        c.matrix_parent_inverse = piv.matrix_world.inverted()
        c.matrix_world = m
    return piv

PIVOT_MIRING = buat_pivot(PEMUKUL_MIRING, (-3.72, -15.45, 2.30), "KJ3_pivot_pemukul_miring")
PIVOT_LURUS = buat_pivot(PEMUKUL_LURUS, (-3.52, -15.45, 2.30), "KJ3_pivot_pemukul_lurus")
KEPALA_MIRING = wajib("KJ3_pemukul_miring_kepala")
KEPALA_LURUS = wajib("KJ3_pemukul_lurus_kepala")
# permukaan timur badan kentongan (x) pada ketinggian kepala pemukul
KENTONGAN_X_TIMUR = -3.81
R_KEPALA_PEMUKUL = 0.065

# ---- cahaya (sama dengan builder still; malam biru + lampu kuning) ----
w = scene.world or bpy.data.worlds.new("World"); scene.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
_geo = nt.nodes.new('ShaderNodeNewGeometry'); _sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(_geo.outputs['Incoming'], _sep.inputs[0])
_ramp = nt.nodes.new('ShaderNodeValToRGB'); _mz = nt.nodes.new('ShaderNodeMath')
_mz.operation = 'MULTIPLY_ADD'; _mz.inputs[1].default_value = -0.5; _mz.inputs[2].default_value = 0.5
nt.links.new(_sep.outputs['Z'], _mz.inputs[0]); nt.links.new(_mz.outputs[0], _ramp.inputs[0])
_bg = nt.nodes.new('ShaderNodeBackground'); nt.links.new(_ramp.outputs[0], _bg.inputs[0])
_out = nt.nodes.new('ShaderNodeOutputWorld'); nt.links.new(_bg.outputs[0], _out.inputs[0])

def langit(bawah, tengah, atas, kuat):
    # 3 elemen dulu, baru set per indeks terurut (urutan lama
    # meninggalkan warna atas siang pada panggilan kedua)
    if len(_ramp.color_ramp.elements) < 3:
        _ramp.color_ramp.elements.new(0.57)
    for el, pos, warna in zip(_ramp.color_ramp.elements,
                              (0.44, 0.57, 0.74), (bawah, tengah, atas)):
        el.position = pos; el.color = (*warna, 1)
    _bg.inputs[1].default_value = kuat

SUN = next((o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN'), None)

def matahari(energi, warna, arah):
    if SUN:
        SUN.data.energy = energi; SUN.data.color = warna
        SUN.data.angle = math.radians(4)
        SUN.rotation_euler = Vector(arah).normalized().to_track_quat("-Z", "Y").to_euler()

def titik(nama, pos, energi, warna=(1.0, 0.72, 0.38)):
    o = bpy.data.objects.get(nama)
    if not o:
        o = bpy.data.objects.new(nama, bpy.data.lights.new(nama, 'POINT'))
        scene.collection.objects.link(o)
    o.location = pos; o.data.energy = energi; o.data.color = warna
    o.data.shadow_soft_size = 0.25
    return o

LAMP_POS = titik("KJ3_cahaya_pos", (-3.25, -16.50, 2.30), 0)
LAMP_GANG = titik("KJ3_cahaya_gang", (-2.70, -20.0, 3.10), 0)

def siang():
    langit((0.99, 0.82, 0.58), (0.55, 0.75, 1.0), (0.20, 0.47, 0.96), 1.10)
    matahari(5.2, (1.0, 0.86, 0.64), (-0.55, 0.42, -0.72))
    LAMP_POS.data.energy = 0; LAMP_GANG.data.energy = 0

def pagi():
    langit((1.0, 0.72, 0.42), (0.65, 0.78, 1.0), (0.25, 0.50, 0.96), 1.05)
    matahari(4.6, (1.0, 0.76, 0.50), (-0.70, 0.35, -0.62))
    LAMP_POS.data.energy = 6; LAMP_GANG.data.energy = 0

def malam(lampu_pos=48):
    langit((0.16, 0.20, 0.38), (0.08, 0.13, 0.32), (0.03, 0.06, 0.20), 1.15)
    matahari(0.75, (0.55, 0.65, 0.95), (0.4, -0.3, -0.85))
    LAMP_POS.data.energy = lampu_pos; LAMP_GANG.data.energy = 48
    LAMP_POS.location = (-3.25, -16.50, 2.30); LAMP_GANG.location = (-2.70, -20.0, 3.10)

def malam_gelap(lampu_pos=48):
    """Langit dilihat dari bawah (shot kelelawar): biru gelap segelap
    malam lain, bukan biru siang — perbaikan still 09."""
    langit((0.045, 0.06, 0.12), (0.025, 0.04, 0.10), (0.006, 0.012, 0.04), 1.0)
    matahari(0.35, (0.55, 0.65, 0.95), (0.4, -0.3, -0.85))
    LAMP_POS.data.energy = lampu_pos; LAMP_GANG.data.energy = 48

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam; cam.data.clip_end = 400; cam.data.clip_start = 0.05

def bidik(pos, target, lens=42):
    cam.location = pos; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()

def kamera_bergerak(t, dur, pos0, pos1, tgt0, tgt1, lens):
    """Gerak kamera pelan di dalam shot (dolly/pan), smootherstep."""
    s = smootherstep(t / dur) if dur > 0 else 0.0
    bidik(lerp3(pos0, pos1, s), lerp3(tgt0, tgt1, s), lens)

# sembunyikan aset cerita lain + mesh jauh (sama dengan builder still)
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.name.startswith(("KJ3_", "AM_", "RM_")):
        p = o.matrix_world.translation
        if (p.x + 4) ** 2 + (p.y + 16) ** 2 > 42 ** 2:
            o.hide_render = True
    if "kunang" in o.name.lower() or o.name.startswith(
            ("HANTU_", "HE_", "HE2_", "HE3_", "HE4_", "HE5_")):
        o.hide_render = True
for cn in ("Aset_Horor_Ep1", "Aset_Horor_Ep2", "Aset_Horor_Ep3", "Aset_Horor_Ep4",
           "Aset_Horor_Ep5", "Aset_Hantu_Desa", "Aset_Pemakaman_Tua",
           "Aset_Lilis_Tikar", "Aset_Tarno_Sapu", "Aset_Lapangan_Bola"):
    c = bpy.data.collections.get(cn)
    if c:
        for o in c.objects:
            o.hide_render = True

KARTO = wajib("AM_mbah_karto"); RINA = wajib("AM_bu_rina")
MIRA = wajib("AM_bu_mira"); SALIM = wajib("AM_pak_salim")
LURAH = wajib("AM_lurah"); ANAK = wajib("AM_anak_ngaji1")
ANAK2 = wajib("AM_anak_ngaji2"); WULAN = wajib("AM_bu_wulan")
SEMUA_AM = [o for o in bpy.data.objects if o.name.startswith("AM_") and o.parent is None]

# cache anak: children_recursive O(n^2) di scene desa (terukur staging
# 11 dtk/frame lokal, tampil 9 dtk) — cache sekali, staging <0,1 dtk
_ANAK = {}
def anak(root):
    if root.name not in _ANAK:
        _ANAK[root.name] = list(root.children_recursive)
    return _ANAK[root.name]

_PARTS = {}
def _parts_cache(root):
    if root.name not in _PARTS:
        _PARTS[root.name] = {c.name.split('.')[0]: c for c in anak(root)}
    return _PARTS[root.name]
G._parts = _parts_cache

_EXPR_TERAKHIR = {}
def _set_expr_cache(root, expr):
    if _EXPR_TERAKHIR.get(root.name) == expr:
        return
    _EXPR_TERAKHIR[root.name] = expr
    for c in anak(root):
        if c.name.startswith("wajah_"):
            on = c.name.split('.')[0] == "wajah_" + expr
            for o in [c] + anak(c):
                o.hide_render = not on; o.hide_viewport = not on
G.set_expr = _set_expr_cache

_MULUT = {}
def _pastikan_cache(root):
    if root.name not in _MULUT:
        _MULUT[root.name] = G.pastikan_lipsync(root)
        _ANAK.pop(root.name, None)  # mulut baru masuk daftar anak
    return _MULUT[root.name]

def _set_lipsync_cache(root, amp):
    amp = max(0.0, min(1.0, float(amp or 0.0)))
    mulut = _pastikan_cache(root)
    if mulut is None:
        return 0.0
    lidah = None; wajah_aktif = None; statis = []
    for c in anak(root):
        nm = c.name.split('.')[0]
        if nm == "lidah_lipsync":
            lidah = c
        elif nm.startswith("wajah_") and not c.hide_render:
            wajah_aktif = nm[6:]
        elif nm.startswith("mulut_") and nm != "mulut_lipsync":
            statis.append(c)
    if wajah_aktif in ("tertawa", "menangis"):
        amp = 0.0
    aktif = amp > 0.07
    mulut.hide_render = mulut.hide_viewport = not aktif
    if aktif:
        mulut.scale = (0.078 - 0.018 * amp, 0.085, 0.012 + 0.058 * amp)
        mulut.location = (0, -0.305, -0.145 - 0.010 * amp)
    if lidah is not None:
        lidah.hide_render = lidah.hide_viewport = not (aktif and amp > 0.35)
        if aktif:
            lidah.scale = (0.040 + 0.012 * amp, 0.040, 0.008 + 0.014 * amp)
            lidah.location = (0, -0.345, -0.168 - 0.018 * amp)
    for c in statis:
        grup = c.parent.name.split('.')[0] if c.parent else ""
        tampil_statis = (not aktif) and grup == "wajah_" + str(wajah_aktif)
        c.hide_render = c.hide_viewport = not tampil_statis
    return amp if aktif else 0.0
G.set_lipsync = _set_lipsync_cache

_TAMPIL_TERAKHIR = [None]
def tampil(daftar):
    kunci = frozenset(o.name for o in daftar)
    if _TAMPIL_TERAKHIR[0] == kunci:
        for o in daftar:
            G.set_lipsync(o, 0.0)
        return
    sebelum = _TAMPIL_TERAKHIR[0] or frozenset()
    _TAMPIL_TERAKHIR[0] = kunci
    for o in SEMUA_AM:
        on = o in daftar
        if (o.name in sebelum) == on and sebelum:
            continue  # keadaan sama, jangan sentuh hide_render ribuan objek
        for x in [o] + anak(o):
            if on:
                p, wajah = x, False
                while p is not None:
                    if p.name.startswith("wajah_"):
                        wajah = True; break
                    p = p.parent
                if wajah:
                    continue
            x.hide_render = not on
    for o in daftar:
        G.set_lipsync(o, 0.0)

def taruh(root, x, y, rotdeg, z=0.04):
    root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(rotdeg))

def lengan(root, kiri, kanan, siku=(-12, -12)):
    d = G._parts(root)
    d["lengan_kiri"].rotation_euler = tuple(math.radians(a) for a in kiri)
    d["lengan_kanan"].rotation_euler = tuple(math.radians(a) for a in kanan)
    G.kunci_siku(root, kiri=siku[0], kanan=siku[1])

def kepala(root, x=0, z=0):
    G._parts(root)["kepala"].rotation_euler = (math.radians(x), 0, math.radians(z))

def badan(root, x=0):
    G._parts(root)["badan"].rotation_euler = (math.radians(x), 0, 0)

_ASET_TERAKHIR = {}
def aset(root, on):
    if _ASET_TERAKHIR.get(root.name) == on:
        return
    _ASET_TERAKHIR[root.name] = on
    for x in [root] + anak(root):
        x.hide_render = not on

def keadaan(tally_n=0, aman=False, miring=True, bat=False, lampu_baru=False):
    for i, t in enumerate(TALLY):
        t.hide_render = i >= tally_n
    aset(CORET, aman); aset(PEMUKUL_MIRING, miring); aset(PEMUKUL_LURUS, not miring)
    aset(KELELAWAR, bat); aset(LAMPU_BARU, lampu_baru)
    KENTONGAN.rotation_euler = (0, 0, 0); KENTONGAN.location = KENTONGAN_POS0
    PIVOT_MIRING.rotation_euler = (0, 0, 0); PIVOT_LURUS.rotation_euler = (0, 0, 0)

def daun_di(daftar):
    for i, d in enumerate(DAUN):
        if i < len(daftar):
            d.location = daftar[i][:3]; d.scale = (2.2, 2.2, 2.2)
            d.rotation_euler = tuple(math.radians(a) for a in daftar[i][3:6])
            aset(d, True)
        else:
            aset(d, False)

def sayap_pose(lipat, kepak=0.0):
    """lipat 0=terbentang terbang, 1=melipat membungkus badan.
    kepak: tambahan sudut kepak sayap (derajat, dua ruas berlawanan fase)."""
    for sisi, sgn in (("kiri", -1), ("kanan", 1)):
        wgt, uj = SAYAP[sisi]
        # lipat: ujung sayap turun membungkus badan (tanda negatif),
        # bukan naik menembus atap pos
        wgt.rotation_euler = (math.radians(sgn * (8 - 78 * lipat + kepak)), 0,
                              math.radians(sgn * 10 * lipat))
        uj.rotation_euler = (math.radians(sgn * (14 - 60 * lipat - 0.7 * kepak)), 0, 0)

# ---------------------------------------------------------------- gerak
def kentongan_goyang(t, miring_dasar=0.0, amp=2.2, frek=0.85, fase=0.0):
    """Kentongan tergantung: miring dasar (bobot kelelawar) + goyang
    angin pelan. Rotasi y = miring timur-barat, x kecil utara-selatan."""
    goyang = amp * math.sin(2 * math.pi * frek * t + fase)
    KENTONGAN.rotation_euler = (math.radians(0.6 * math.sin(2 * math.pi * frek * t + fase + 1.2)),
                                math.radians(miring_dasar + goyang), 0)
    KENTONGAN.location = (KENTONGAN_POS0[0] + 0.005 * math.sin(2 * math.pi * frek * t + fase),
                          KENTONGAN_POS0[1], KENTONGAN_POS0[2])

def sudut_pemukul_kontak(t, t_mulai=0.15, periode=0.6, amp_derajat=8.0):
    """Sudut ayun pemukul miring (derajat, <=0 = menjauh ke timur).
    Angin menggoyang pemukul yang tergantung miring: kontak (sudut 0,
    kepala menyentuh permukaan) tiga kali pada t_mulai+periode/2,
    +periode, +2*periode... Amplop smootherstep 0,45 dtk di awal/akhir
    supaya tidak patah-patah. Tidak pernah positif = tidak menembus."""
    s = envelope(t, t_mulai - TRANSISI, t_mulai + 2.5 * periode)
    gelombang = 0.5 + 0.5 * math.sin(2 * math.pi * (t - t_mulai) / periode - math.pi / 2)
    # gelombang 0 pada t=t_mulai, t_mulai+periode, ... (kontak),
    # 1 di antaranya (menjauh tertiup angin)
    return -(amp_derajat * s * gelombang + 6.0 * (1.0 - s))

def pemukul_ayun(t, kontak=True, t_mulai=0.15, periode=0.6):
    """kontak=True: pemukul miring menyentuh tiga kali (angin).
    kontak=False: pemukul lurus tergantung menjauh, diam (jarak audit
    membuktikan tidak ada kontak)."""
    if kontak:
        PIVOT_MIRING.rotation_euler = (0, math.radians(
            sudut_pemukul_kontak(t, t_mulai, periode)), 0)
    else:
        # sisa angin sangat pelan, jauh dari badan kentongan
        PIVOT_LURUS.rotation_euler = (0, math.radians(
            1.2 * math.sin(2 * math.pi * 0.5 * t)), 0)

def celah_pemukul(kepala_obj):
    """Celah permukaan kepala pemukul ke permukaan timur kentongan (m).
    0 = kontak, negatif = menembus (tidak boleh), positif = menjauh.
    Memperhitungkan miring kentongan pada ketinggian kepala."""
    bpy.context.view_layer.update()
    p = kepala_obj.matrix_world.translation
    miring = KENTONGAN.rotation_euler.y
    x_permukaan = KENTONGAN_X_TIMUR + math.tan(miring) * (p.z - KENTONGAN_POS0[2]) \
        + (KENTONGAN.location.x - KENTONGAN_POS0[0])
    return (p.x - R_KEPALA_PEMUKUL) - x_permukaan

PERCH = (-3.86, -15.58, 2.04)          # cakar di tali kentongan
PERCH_ROT = (math.radians(28), 0.0, 0.0)  # badan miring ke utara, cakar di tali, kentongan+pemukul selatan terbaca

def kelelawar_terbang(t, dur=2.6, dari=(-1.35, -13.55, 3.85),
                      rot_dari=(math.radians(30), 0, math.radians(70))):
    """Terbang turun dari gelap lalu hinggap menggantung di tali.
    Posisi smootherstep (melambat saat hinggap), sayap mengepak dua
    ruas, melipat pada 0,45 dtk terakhir. Mengembalikan 0..1 kemajuan
    hinggap (untuk memiringkan kentongan oleh bobotnya)."""
    s = smootherstep(t / dur)
    pos = lerp3(dari, PERCH, s)
    # lengkung turun: sedikit meninggi di tengah lalu menukik
    pos = (pos[0], pos[1], pos[2] + 0.35 * math.sin(math.pi * clamp(t / dur)) * (1 - s))
    KELELAWAR.location = pos
    KELELAWAR.rotation_euler = lerp3(rot_dari, PERCH_ROT, s)
    lipat = smootherstep((t - (dur - TRANSISI)) / TRANSISI)
    kepak = 26.0 * math.sin(2 * math.pi * 2.1 * t) * (1.0 - lipat)
    sayap_pose(0.05 + 0.87 * lipat, kepak=kepak)
    return lipat

def kelelawar_pergi(t, dur=1.6, ke=(-1.10, -13.20, 4.10)):
    s = smootherstep(t / dur)
    KELELAWAR.location = lerp3(PERCH, ke, s)
    KELELAWAR.rotation_euler = lerp3(PERCH_ROT,
                                     (math.radians(30), 0, math.radians(55)), s)
    lipat = 1.0 - smootherstep(t / TRANSISI)
    kepak = 26.0 * math.sin(2 * math.pi * 2.1 * t) * (1.0 - lipat)
    sayap_pose(0.05 + 0.87 * lipat, kepak=kepak)
    return 1.0 - s

def jalan(root, t, dari, ke, rotdeg, expr="senyum", fase0=0.0):
    """Jalan melangkah nyata: kaki bergantian ~1 langkah/detik,
    lengan berlawanan, badan bob. Kecepatan maju harus sebanding
    KECEPATAN_JALAN; pemanggil memilih dari/ke/durasi yang cocok."""
    jarak = math.dist(dari, ke)
    dur = jarak / KECEPATAN_JALAN if jarak > 0 else 1.0
    s = clamp(t / dur)
    x, y = lerp(dari[0], ke[0], s), lerp(dari[1], ke[1], s)
    taruh(root, x, y, rotdeg)
    if t >= dur:
        G.gerak_diam_hidup(root, t, expr)
    else:
        G.gerak_jalan(root, t + fase0 / math.pi, LANGKAH_PER_DETIK, expr)
    G.kunci_siku(root)
    return s

def tertawa(root, t, fase0=0.0):
    """Tertawa: tangan ke atas, perut bergoyang, kepala bob.
    Mulut terbuka berlubang + lidah, tanpa gigi/blush (wajah_tertawa)."""
    G.pose_tertawa(root)
    d = G._parts(root)
    denyut = math.sin(2 * math.pi * 2.0 * t + fase0)
    d["badan"].scale = (1.06 + 0.035 * denyut, 1.06 + 0.035 * denyut,
                        0.96 - 0.025 * denyut)
    d["kepala"].rotation_euler = (math.radians(-10 + 5 * denyut), 0,
                                  math.radians(6 + 3 * math.cos(2 * math.pi * 2.0 * t + fase0)))
    d["lengan_kiri"].rotation_euler = (math.radians(-14), math.radians(138 + 7 * denyut), 0)
    d["lengan_kanan"].rotation_euler = (math.radians(-14), math.radians(-138 - 7 * denyut), 0)
    G.kunci_siku(root)

def dialog(root, t, teks, dur, expr="senyum"):
    """Mulut bergerak mengikuti kata (amplitudo per suku kata kasar);
    di luar dialog panggil G.set_lipsync(root, 0) — mulut tertutup."""
    G.set_expr(root, expr)
    kata = max(1, len(teks.split()))
    fase_kata = clamp(t / dur) * kata
    dalam_kata = fase_kata - math.floor(fase_kata)
    amp = 0.75 * math.sin(math.pi * clamp(dalam_kata)) if t < dur else 0.0
    G.set_lipsync(root, amp)
    return amp

def tangkap_pose(root):
    d = G._parts(root)
    return {k: (tuple(d[k].rotation_euler), tuple(d[k].location), tuple(d[k].scale))
            for k in ("lengan_kiri", "lengan_kanan", "kaki_kiri", "kaki_kanan",
                      "kepala", "badan") if k in d}

def campur_pose(root, a, b, s):
    """Transisi pose-to-pose smootherstep 0,45 dtk (s dari pemanggil)."""
    s = smootherstep(s)
    d = G._parts(root)
    for k in a:
        if k not in d or k not in b:
            continue
        d[k].rotation_euler = lerp3(a[k][0], b[k][0], s)
        d[k].location = lerp3(a[k][1], b[k][1], s)
        d[k].scale = lerp3(a[k][2], b[k][2], s)
    G.kunci_siku(root)

def sudut_siku(root):
    d = G._parts(root)
    return tuple(round(math.degrees(d[f"siku_{s}"].rotation_euler.x), 1)
                 for s in ("kiri", "kanan") if f"siku_{s}" in d)

def subtitle_karaoke(teks, t, dur):
    """Kata yang sedang diucapkan pada t (sorotan kuning). Timing
    proporsional sebelum VO final; ganti dengan timing VO nanti."""
    kata = teks.split()
    if not kata:
        return ""
    i = min(len(kata) - 1, int(clamp(t / dur) * len(kata)))
    return kata[i]


# ---- timing VO nyata + karaoke (tahap B) ----
import json as _json
_DIR = os.path.dirname(os.path.abspath(__file__))
TIMING = {}
KATA_DIALOG = {}
try:
    with open(os.path.join(_DIR, "vo", "timing.json")) as _f:
        _tj = _json.load(_f)
    TIMING = {s["shot"]: (s["start"], s["end"], s["dur"]) for s in _tj["shots"]}
    with open(os.path.join(_DIR, "vo", "karaoke.json")) as _f:
        _kj = _json.load(_f)
    for _w in _kj["words"]:
        if _w.get("jenis") == "dialog":
            KATA_DIALOG.setdefault(_w["penutur"], []).append(_w)
except Exception as _e:
    print("TIMING_VO_TIDAK_TERBACA", _e, flush=True)

def dialog_vo(root, t_global, penutur, expr="senyum"):
    """Mulut bergerak mengikuti timestamp kata dialog nyata;
    di luar kata amp=0 (mulut tertutup)."""
    G.set_expr(root, expr)
    amp = 0.0
    for w in KATA_DIALOG.get(penutur, []):
        if w["start"] - 0.03 <= t_global <= w["end"] + 0.03:
            u = clamp((t_global - w["start"]) / max(0.05, w["end"] - w["start"]))
            amp = 0.35 + 0.6 * math.sin(math.pi * u)
            break
    G.set_lipsync(root, amp)
    return amp

# ---- IK tangan ke target (dari builder still), cache solusi ----
_IK_CACHE = {}
_IK_FILE = os.path.join(_DIR, "ik_cache.json")
try:
    with open(_IK_FILE) as _f:
        _IK_CACHE = _json.load(_f)
except Exception:
    _IK_CACHE = {}

def _solusi_tangan(root, side, target, siku=-12):
    kunci = "|".join([root.name, side,
                      ",".join(f"{v:.3f}" for v in root.location),
                      f"{math.degrees(root.rotation_euler.z):.1f}",
                      ",".join(f"{v:.3f}" for v in target), str(siku)])
    if kunci in _IK_CACHE:
        return _IK_CACHE[kunci]
    d = G._parts(root); arm = d["lengan_" + side]; elb = d["siku_" + side]
    elb.rotation_euler = (math.radians(siku), 0, 0)
    hand = [c for c in elb.children if c.name.split('.')[0] == "tangan"][0]
    tgt = Vector(target); best = None
    # scene kecil khusus karakter: update depsgraph 1000x lebih cepat
    # daripada scene desa penuh (terukur 0,08 vs ~80 dtk/solusi lokal)
    sc = bpy.data.scenes.get("KJ3_IK") or bpy.data.scenes.new("KJ3_IK")
    for o in [root] + list(root.children_recursive):
        if o.name not in sc.collection.objects:
            try:
                sc.collection.objects.link(o)
            except Exception:
                pass
    win = bpy.context.window; scene_lama = win.scene; win.scene = sc
    def _dist():
        dg = bpy.context.evaluated_depsgraph_get()
        return (hand.evaluated_get(dg).matrix_world.translation - tgt).length
    try:
        for x in range(-170, 31, 10):
            for y in range(-150, 151, 10):
                arm.rotation_euler = (math.radians(x), math.radians(y), 0)
                dist = _dist()
                if best is None or dist < best[0]:
                    best = (dist, x, y)
        _, bx, by = best
        for step in (2.0, 0.5, 0.1):
            improved = True
            while improved:
                improved = False
                for dx, dy in ((step, 0), (-step, 0), (0, step), (0, -step)):
                    arm.rotation_euler = (math.radians(bx + dx), math.radians(by + dy), 0)
                    dist = _dist()
                    if dist < best[0] - 1e-6:
                        best = (dist, bx + dx, by + dy); bx, by = bx + dx, by + dy
                        improved = True
    finally:
        win.scene = scene_lama
    _IK_CACHE[kunci] = [bx, by, siku]
    try:
        with open(_IK_FILE, "w") as _f:
            _json.dump(_IK_CACHE, _f)
    except Exception:
        pass
    return _IK_CACHE[kunci]

def tangan_gerak(root, side, t, keys):
    """keys=[(t, target, siku)]; interpolasi smootherstep antar-solusi
    IK (pose-to-pose 0,45 dtk terasa di kunci yang rapat)."""
    sols = [(k[0], _solusi_tangan(root, side, k[1], k[2] if len(k) > 2 else -12))
            for k in keys]
    if t <= sols[0][0]:
        bx, by, siku = sols[0][1]
    elif t >= sols[-1][0]:
        bx, by, siku = sols[-1][1]
    else:
        bx = by = siku = 0.0
        for (t0, s0), (t1, s1) in zip(sols, sols[1:]):
            if t0 <= t <= t1:
                u = smootherstep((t - t0) / max(0.01, t1 - t0))
                bx, by, siku = (lerp(s0[i], s1[i], u) for i in range(3))
                break
    d = G._parts(root)
    d["lengan_" + side].rotation_euler = (math.radians(bx), math.radians(by), 0)
    G.kunci_siku(root, **{side: siku})

# ---- prop in-memory tahap B (kapur, jarum detik, uap kopi, tali baru) ----
def _mat_sederhana(nama, warna, emit=0.0, alpha=1.0):
    m = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    m.use_nodes = True
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Base Color"].default_value = (*G.C(warna), 1)
    bs.inputs["Alpha"].default_value = alpha
    if emit:
        bs.inputs["Emission Color"].default_value = (*G.C(warna), 1)
        bs.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        try:
            m.surface_render_method = 'DITHERED'
        except Exception:
            pass
    return m

def _prop(nama):
    o = bpy.data.objects.get(nama)
    if o:
        for x in [o] + list(o.children_recursive):
            if x.name in bpy.data.objects:
                bpy.data.objects.remove(x, do_unlink=True)
    return None

_prop("KJ3B_kapur"); _prop("KJ3B_jarum_detik"); _prop("KJ3B_uap"); _prop("KJ3B_tali_baru")
KAPUR_PEGANG = G.cyl("KJ3B_kapur", None, (0, 0, -5), 0.016, 0.11,
                     _mat_sederhana("KJ3B_KapurPutih", (0.97, 0.96, 0.90), emit=0.3))
KAPUR_PEGANG.rotation_euler = (0, math.radians(90), 0)
JARUM_DETIK = G.box("KJ3B_jarum_detik", JAM, (0.075, 0, 0.09), (0.012, 0.012, 0.18),
                    _mat_sederhana("KJ3B_MerahDetik", (0.85, 0.16, 0.12), emit=0.3))
JARUM_MENIT = wajib("KJ3_jarum_menit"); JARUM_JAM = wajib("KJ3_jarum_jam")
UAP = G.empty("KJ3B_uap", None, (0, 0, -5))
for _i in range(3):
    G.sphere(f"KJ3B_uap{_i}", UAP, (0, 0, _i * 0.07), (0.030, 0.030, 0.045),
             _mat_sederhana("KJ3B_UapKopi", (0.92, 0.94, 0.97), alpha=0.35), 10)
TALI_BARU = G.empty("KJ3B_tali_baru", None, (0, 0, -5))
for _i in range(3):
    _tor = G.cyl(f"KJ3B_gulungan{_i}", TALI_BARU, (0, 0, _i * 0.035), 0.085 - _i * 0.012,
                 0.028, _mat_sederhana("KJ3B_TaliBaru", (0.78, 0.64, 0.38)))

def jarum_jam(menit_derajat, detik_derajat=None):
    """Jarum menit/jam bergerak nyata; 0 derajat = tepat jam 3.
    Menit dari 12 searah jarum jam, jam tangan tetap di angka 3."""
    a = math.radians(menit_derajat)
    JARUM_MENIT.location = (0.065, 0.10 * math.sin(a), 0.10 * math.cos(a))
    JARUM_MENIT.rotation_euler = (-a, 0, 0)
    b = math.radians(90 + menit_derajat / 12.0)
    JARUM_JAM.location = (0.065, 0.075 * math.sin(b), 0.075 * math.cos(b))
    JARUM_JAM.rotation_euler = (-b, 0, 0)
    if detik_derajat is not None:
        c = math.radians(detik_derajat)
        JARUM_DETIK.location = (0.075, 0.09 * math.sin(c), 0.09 * math.cos(c))
        JARUM_DETIK.rotation_euler = (-c, 0, 0)
        JARUM_DETIK.hide_render = False
    else:
        JARUM_DETIK.hide_render = True

def kapur_di(pos, tampilkan=True):
    KAPUR_PEGANG.location = pos
    KAPUR_PEGANG.hide_render = not tampilkan

def hidup(root, t, expr="senyum", kepala_z=0.0, kepala_x=0.0):
    """Diam tapi hidup (napas/goyang) + arah kepala shot."""
    G.gerak_diam_hidup(root, t, expr)
    d = G._parts(root)
    d["kepala"].rotation_euler = (math.radians(kepala_x + 2.5 * math.sin(t * 0.7 + 1.0)),
                                  0, math.radians(kepala_z + 4.0 * math.sin(t * 0.55)))
    G.kunci_siku(root)

def kaget_pose(root, t, expr="kaget"):
    """Lonjak kaget tegas lalu mengalir ke diam-hidup (0,45 dtk)."""
    G.gerak_kaget(root, t)
    if expr != "kaget":
        G.set_expr(root, expr)
    G.kunci_siku(root)


# ---------------------------------------------------------------- 42 shot
# kamera: (pos, target, lens) dari still revisi; gerak kamera pelan
# di dalam shot ditambah tahap berikutnya (kamera_bergerak).
KAM = {
    "papan":   (( -0.30, -16.35, 1.40), (-3.62, -16.80, 1.08), 40),
    "kentongan": ((-1.15, -16.35, 1.70), (-3.88, -15.62, 1.52), 52),   # still 02 revisi
    "kentongan2": ((-0.85, -16.70, 1.50), (-3.86, -15.62, 1.45), 46),  # still 11 revisi
    "mbah":    ((1.15, -15.00, 1.60), (-2.40, -17.50, 1.02), 36),
    "jam":     ((-1.90, -17.28, 2.06), (-3.78, -17.50, 1.92), 46),
    "topdown": ((3.00, -13.35, 5.60), (-2.55, -16.85, 0.15), 40),      # still 05 revisi
    "diskusi": ((1.25, -15.40, 1.72), (-3.00, -17.00, 1.02), 34),
    "anak":    ((0.40, -14.05, 1.52), (-2.95, -15.25, 0.92), 40),
    "intip":   ((2.30, -14.55, 2.00), (-2.70, -18.30, 0.95), 34),      # still 08 revisi
    "kelelawar": ((-0.15, -18.30, 0.85), (-2.90, -15.30, 2.55), 40),   # still 09 revisi
    "lurah":   ((1.35, -14.60, 1.72), (-2.95, -17.00, 1.22), 34),
    "ganti":   ((0.75, -14.40, 1.85), (-3.50, -16.50, 1.45), 36),
    "tenang":  ((0.80, -13.65, 1.68), (-3.05, -16.35, 1.08), 38),
    "penutup": ((2.70, -13.40, 2.20), (-2.85, -17.70, 1.00), 30),      # still 15 revisi
}
# no, durasi, kamera, cahaya, teks narasi/dialog shot itu
SHOTS = [
    (1, 4.5, "papan", "siang", "Jam tiga pagi, kentongan ini berbunyi sendiri."),
    (2, 2.0, "kentongan", "malam", "Tok, tok, tok."),
    (3, 1.5, "mbah", "malam", "Mbah Karto terbangun, tapi pos ronda kosong."),
    (4, 2.0, "jam", "malam", "Jam dinding tepat menunjuk angka tiga."),
    (5, 1.4, "mbah", "malam", "Bu Rina membuka pintu, tidak ada siapa-siapa."),
    (6, 2.0, "topdown", "malam", "Warga keluar ke gang, anak-anak menutup telinga."),
    (7, 1.6, "anak", "malam", "menutup telinga"),
    (8, 2.2, "diskusi", "malam", "Kentongannya diam, talinya saja bergoyang pelan."),
    (9, 2.0, "mbah", "malam", "Siapa yang ronda?"),
    (10, 1.5, "kentongan", "malam", "bergoyang pelan"),
    (11, 3.2, "diskusi", "pagi", "Pagi harinya warga menulis satu garis kapur: malam pertama."),
    (12, 1.6, "diskusi", "pagi", "Kok bisa bunyi sendiri?"),
    (13, 2.4, "anak", "siang", "Anak-anak jadi takut lewat gang."),
    (14, 2.4, "anak", "siang", "Tenang, besok kita cari sebabnya."),
    (15, 1.4, "penutup", "malam", "Malam kedua,"),
    (16, 2.0, "kentongan2", "malam", "tok, tok, tok, bunyi lagi tepat jam tiga."),
    (17, 1.3, "mbah", "malam", "Pak Salim kaget,"),
    (18, 1.5, "mbah", "malam", "Bu Rina melotot,"),
    (19, 2.2, "topdown", "malam", "warga keluar bersama."),
    (20, 2.0, "diskusi", "malam", "Pos tetap kosong, kopi ronda masih utuh."),
    (21, 3.4, "diskusi", "pagi", "Pagi harinya garis kapur jadi dua."),
    (22, 2.4, "lurah", "pagi", "Malam ini kita tunggu diam-diam."),
    (23, 1.6, "mbah", "pagi", "mengangguk"),
    (24, 2.4, "intip", "malam", "Malam ketiga, warga bersembunyi di balik pagar."),
    (25, 1.5, "jam", "malam", "Jam tiga tepat,"),
    (26, 2.0, "topdown", "malam", "angin malam lewat, daun-daun beterbangan."),
    (27, 2.6, "kelelawar", "malam_gelap", "Lalu dari gelap, seekor kelelawar besar terbang turun"),
    (28, 3.6, "kentongan2", "malam", "dan hinggap di tali kentongan. Bobotnya menarik kentongan miring,"),
    (29, 2.4, "kentongan2", "malam", "dan pemukul yang tergantung miring ikut bergoyang tertiup angin. Tok, tok, tok."),
    (30, 1.4, "lurah", "malam", "serempak kaget"),
    (31, 2.4, "lurah", "malam", "Itu pelakunya!"),
    (32, 3.2, "kentongan2", "malam", "Talinya sudah melar, pemukulnya tergantung miring, tinggal menunggu angin."),
    (33, 2.0, "lurah", "malam", "Kelelawar itu terbang pergi, warga tertawa lega."),
    (34, 3.0, "ganti", "pagi", "Pagi harinya tali diganti baru,"),
    (35, 2.4, "ganti", "pagi", "lampu kecil dipasang di pos."),
    (36, 1.6, "kentongan2", "pagi", "pemukul digantung lurus menjauh,"),
    (37, 2.2, "tenang", "malam", "Malam berikutnya, kentongan diam."),
    (38, 1.5, "tenang", "malam", "Anak-anak berani lewat gang lagi sambil melambai."),
    (39, 2.0, "tenang", "malam", "Akhirnya tidur nyenyak."),
    (40, 2.4, "penutup", "pagi", "warga tertawa bersama"),
    (41, 3.4, "papan", "pagi", "Tulisan kapur pun dicoret: sudah aman."),
    (42, 3.0, "penutup", "pagi", "Sekarang kentongan Sei Rotan hanya berbunyi kalau ada bahaya sungguhan."),
]
TOTAL_DURASI = (max(v[1] for v in TIMING.values()) if TIMING else sum(s[1] for s in SHOTS))

def _reset_prop():
    scene.view_settings.exposure = 0.0
    kapur_di((0, 0, -5), False)
    aset(UAP, False); aset(TALI_BARU, False)
    jarum_jam(0.0, None)
    for i, t in enumerate(TALLY):
        t.scale = (0.02, 0.035, 0.20)
        t.location = (0.055, -0.55 + i * 0.16, 0.62)
    CORET.scale = (1, 1, 1)

def _tally_tumbuh(idx, u):
    u = clamp(u)
    TALLY[idx].hide_render = u <= 0.02
    TALLY[idx].scale = (0.02, 0.035, 0.20 * max(0.02, u))
    TALLY[idx].location = (0.055, -0.55 + idx * 0.16, 0.72 - 0.10 * u)

def staging_shot(no, t, dur):
    """Staging penuh 42 shot tahap B, timing VO nyata (TIMING).
    Sub-shot visual di shot panjang (11/21/27/28/29/32/33/34/42)
    lewat kamera_shot + beat staging, ritme konon terjaga."""
    tg = TIMING.get(no, (0, dur, dur))[0] + t
    _reset_prop()
    tally = 0 if no < 11 else 1 if no < 21 else 2 if no < 41 else 3
    keadaan(tally_n=tally, aman=no >= 42, miring=no < 35,
            bat=27 <= no <= 33, lampu_baru=no >= 35)
    aset(KOPI, no == 20)
    daun_di([])
    cahaya = next(s[3] for s in SHOTS if s[0] == no)
    {"siang": siang, "pagi": pagi, "malam": malam,
     "malam_gelap": malam_gelap}[cahaya]()

    if no == 1:  # hook: tangan menunjuk baris kapur demi baris
        tampil([KARTO]); taruh(KARTO, -2.78, -17.85, 112)
        hidup(KARTO, t, "senyum", kepala_z=10, kepala_x=-4)
        tangan_gerak(KARTO, "kanan", t, [
            (0.0, (-3.48, -17.20, 1.42), -10), (1.15, (-3.48, -17.20, 1.42), -10),
            (1.60, (-3.48, -17.20, 1.13), -10), (2.55, (-3.48, -17.20, 1.13), -10),
            (3.00, (-3.48, -17.20, 0.85), -10), (dur, (-3.48, -17.20, 0.85), -10)])
        lengan(KARTO, (-24, 0, 30),
               tuple(math.degrees(a) for a in G._parts(KARTO)["lengan_kanan"].rotation_euler),
               siku=(-12, -10))
        kepala(KARTO, -6 + 7 * clamp(t / dur), 10)
    elif no == 2:  # tok-tok-tok selaras kata VO 4,08/4,78/5,37
        tampil([])
        kentongan_goyang(t, miring_dasar=5.0)
        pemukul_ayun(t, kontak=True, t_mulai=0.15, periode=0.65)
    elif no == 3:  # Mbah terbangun kaget menoleh ke kentongan
        tampil([KARTO]); taruh(KARTO, -2.00, -17.90, 125)
        kaget_pose(KARTO, t)
        kepala(KARTO, -8, -18 + 10 * smootherstep(t / dur))
        kentongan_goyang(t, miring_dasar=5.0, amp=1.2)
        PIVOT_MIRING.rotation_euler = (0, math.radians(-5.0), 0)
    elif no == 4:  # jam tepat 3, jarum menit+detik bergerak
        tampil([])
        u = smootherstep(t / dur)
        jarum_jam(-16 + 16 * u, -140 + 140 * u)
        kentongan_goyang(t, amp=0.7, frek=0.5)
    elif no == 5:  # Bu Rina melongok ke gang, tidak ada siapa-siapa
        tampil([RINA])
        if t < 0.95:
            jalan(RINA, t, (-1.65, -18.35), (-2.00, -17.90), 122, "kaget")
        else:
            taruh(RINA, -2.00, -17.90, 122); hidup(RINA, t, "kaget")
        kepala(RINA, -4, 16 * math.sin(2 * math.pi * 0.55 * t))
        badan(RINA, -6)
        tangan_gerak(RINA, "kanan", t, [(0.0, (-2.35, -17.45, 1.15), -14),
                                        (dur, (-2.35, -17.45, 1.15), -14)])
    elif no in (6, 19):  # warga keluar menuju pos (top-down 05)
        tampil([RINA, SALIM, MIRA, ANAK])
        jalan(RINA, t, (-0.55, -14.95), (-1.55, -15.35), 238, "kaget")
        jalan(SALIM, t, (0.15, -16.85), (-0.85, -16.55), 252, "kaget", fase0=1.7)
        jalan(MIRA, t, (-0.35, -17.85), (-1.35, -17.55), 244, "kaget", fase0=3.1)
        jalan(ANAK, t, (-1.15, -16.75), (-2.05, -16.45), 232, "kaget", fase0=0.9)
        lengan(ANAK, (-118, -24, 0), (-118, 24, 0), siku=(-10, -10))
    elif no == 7:  # anak menutup telinga
        tampil([ANAK, MIRA])
        taruh(ANAK, -2.35, -14.65, 96); hidup(ANAK, t, "kaget")
        lengan(ANAK, (-118, -24, 0), (-118, 24, 0), siku=(-10, -10))
        kepala(ANAK, 6, 8 * math.sin(2 * math.pi * 1.6 * t))
        taruh(MIRA, -2.95, -15.55, 78); hidup(MIRA, t, "kaget", kepala_z=-8)
    elif no == 8:  # warga mengelilingi pos kosong, saling pandang
        tampil([KARTO, MIRA, LURAH])
        taruh(KARTO, -2.82, -17.80, 110); hidup(KARTO, t, "kaget")
        tangan_gerak(KARTO, "kanan", t, [(0.0, (-3.45, -16.60, 1.45), -8),
                                         (dur, (-3.45, -16.60, 1.45), -8)])
        taruh(MIRA, -2.30, -15.75, 82); hidup(MIRA, t, "kaget",
                                              kepala_z=14 * math.sin(2 * math.pi * 0.7 * t))
        taruh(LURAH, -1.90, -18.35, 104); hidup(LURAH, t, "kaget",
                                                kepala_z=-14 * math.sin(2 * math.pi * 0.7 * t + 1.5))
        kentongan_goyang(t, amp=0.6, frek=0.5)
    elif no == 9:  # DIALOG Mbah: Siapa yang ronda?
        tampil([KARTO, MIRA])
        taruh(KARTO, -2.00, -17.90, 125); hidup(KARTO, t, "kaget")
        tangan_gerak(KARTO, "kanan", t, [(0.0, (-3.10, -17.10, 0.95), -8),
                                         (dur, (-3.10, -17.10, 0.95), -8)])
        dialog_vo(KARTO, tg, "Mbah Karto", "kaget")
        taruh(MIRA, -1.55, -18.60, 100); hidup(MIRA, t, "kaget", kepala_z=-10)
    elif no == 10:  # kentongan diam, tali bergoyang pelan
        tampil([])
        kentongan_goyang(t, amp=0.8, frek=0.5)
        PIVOT_MIRING.rotation_euler = (0, math.radians(-6.0 + 1.2 * math.sin(2 * math.pi * 0.5 * t)), 0)
        daun_di([(-2.9 + 0.25 * t, -16.2, 1.9 - 0.15 * t, 20 + 40 * t, 40, 70 + 30 * t)])
    elif no == 11:  # pagi: garis kapur pertama ditulis, lalu diskusi
        tampil([KARTO, MIRA, LURAH])
        taruh(KARTO, -2.82, -17.80, 110); hidup(KARTO, t, "senyum", kepala_z=8)
        u = clamp((t - 0.35) / 1.5)
        _tally_tumbuh(0, u)
        hz = 0.72 - 0.20 * smootherstep(u)
        tangan_gerak(KARTO, "kanan", t, [(0.0, (-3.48, -17.33, 0.78), -10),
                                         (0.35, (-3.48, -17.33, 0.72), -10),
                                         (1.85, (-3.48, -17.33, 0.52), -10),
                                         (2.40, (-3.30, -17.20, 0.85), -12),
                                         (dur, (-3.30, -17.20, 0.85), -12)])
        kapur_di((-3.50, -17.33, hz), t < 2.4)
        taruh(MIRA, -2.30, -15.75, 82); hidup(MIRA, t, "kaget", kepala_z=-8)
        lengan(MIRA, (-14, 104, 0), (-30, 0, -40), siku=(-8, -14))
        taruh(LURAH, -1.90, -18.35, 104); hidup(LURAH, t, "senyum", kepala_z=10)
        kepala(LURAH, 6 * math.sin(2 * math.pi * 0.8 * t), 10)
    elif no == 12:  # DIALOG Bu Mira: Kok bisa bunyi sendiri?
        tampil([MIRA, KARTO, LURAH])
        taruh(MIRA, -2.30, -15.75, 82); hidup(MIRA, t, "kaget", kepala_z=-8)
        lengan(MIRA, (-14, 104 + 8 * math.sin(2 * math.pi * 1.4 * t), 0),
               (-30, 0, -40), siku=(-8, -14))
        dialog_vo(MIRA, tg, "Bu Mira", "kaget")
        taruh(KARTO, -2.82, -17.80, 110); hidup(KARTO, t, "netral", kepala_z=8)
        taruh(LURAH, -1.90, -18.35, 104); hidup(LURAH, t, "netral", kepala_z=10)
    elif no == 13:  # anak ragu melangkah di mulut gang
        tampil([ANAK, MIRA])
        if t < 0.85:
            jalan(ANAK, t, (-1.90, -14.30), (-2.35, -14.65), 96, "kaget")
        else:
            taruh(ANAK, -2.35, -14.65, 96); hidup(ANAK, t, "kaget")
            lengan(ANAK, (-52, 0, 30), (-52, 0, -30), siku=(-16, -16))
        kepala(ANAK, 10, -8 * math.sin(2 * math.pi * 0.6 * t))
        taruh(MIRA, -2.95, -15.55, 78); hidup(MIRA, t, "netral", kepala_z=-8)
    elif no == 14:  # DIALOG Bu Mira menenangkan anak sejajar
        tampil([ANAK, MIRA])
        taruh(ANAK, -2.35, -14.65, 96)
        hidup(ANAK, t, "senyum" if t > 1.2 else "kaget")
        lengan(ANAK, (-30, 0, 34), (-30, 0, -34), siku=(-14, -14))
        taruh(MIRA, -2.95, -15.55, 78, z=0.02)
        G.pose_duduk(MIRA, 0.28); G.set_expr(MIRA, "senyum")
        kepala(MIRA, 8, -8); badan(MIRA, -7)
        tangan_gerak(MIRA, "kanan", t, [(0.0, (-2.48, -14.80, 0.92), -12),
                                        (dur, (-2.48, -14.80, 0.92), -12)])
        dialog_vo(MIRA, tg, "Bu Mira", "senyum")
        G.kunci_siku(MIRA)
    elif no == 15:  # transisi sore ke malam, lampu gang menyala
        u = smootherstep(t / dur)
        langit(lerp3((0.85, 0.55, 0.35), (0.16, 0.20, 0.38), u),
               lerp3((0.45, 0.55, 0.85), (0.08, 0.13, 0.32), u),
               lerp3((0.18, 0.35, 0.80), (0.03, 0.06, 0.20), u), 1.12)
        matahari(lerp(3.2, 0.75, u), (1.0, 0.72, 0.48), (-0.6, 0.3, -0.6))
        LAMP_POS.data.energy = 48 * smootherstep((u - 0.45) / 0.4)
        LAMP_GANG.data.energy = 48 * smootherstep((u - 0.45) / 0.4)
        tampil([KARTO, LURAH])
        jalan(KARTO, t, (-0.90, -18.60), (-1.45, -18.35), 245, "netral")
        jalan(LURAH, t, (-0.60, -17.20), (-1.15, -16.95), 245, "netral", fase0=2.0)
    elif no == 16:  # bunyi lagi, sudut berlawanan, kontak selaras VO
        tampil([])
        kentongan_goyang(t, miring_dasar=5.0)
        pemukul_ayun(t, kontak=True, t_mulai=0.20, periode=0.55)
    elif no == 17:  # Pak Salim kaget, tangan terangkat
        tampil([SALIM]); taruh(SALIM, -2.00, -17.90, 122)
        kaget_pose(SALIM, t)
        kepala(SALIM, -8, -14 + 8 * smootherstep(t / dur))
    elif no == 18:  # Bu Rina melotot memegang kusen
        tampil([RINA]); taruh(RINA, -2.00, -17.90, 122)
        kaget_pose(RINA, t)
        tangan_gerak(RINA, "kanan", t, [(0.0, (-2.35, -17.45, 1.20), -14),
                                        (dur, (-2.35, -17.45, 1.20), -14)])
        kepala(RINA, -6, 10 * math.sin(2 * math.pi * 0.8 * t))
    elif no == 20:  # bangku kosong, kopi utuh, uap tipis
        tampil([])
        aset(UAP, True)
        UAP.location = (-4.80, -16.85, 0.95 + 0.05 * math.sin(2 * math.pi * 0.7 * t))
        UAP.rotation_euler = (0, 0, 0.6 * t)
        kentongan_goyang(t, amp=0.6, frek=0.5)
        daun_di([(-3.2 + 0.2 * t, -15.8, 1.6, 30 + 50 * t, 20, 40)])
    elif no == 21:  # garis kapur kedua + Pak Lurah datang
        tampil([KARTO, LURAH, MIRA])
        taruh(KARTO, -2.82, -17.80, 110); hidup(KARTO, t, "senyum", kepala_z=8)
        u = clamp((t - 0.25) / 1.0)
        _tally_tumbuh(1, u)
        hz = 0.72 - 0.20 * smootherstep(u)
        tangan_gerak(KARTO, "kanan", t, [(0.0, (-3.48, -17.17, 0.78), -10),
                                         (0.25, (-3.48, -17.17, 0.72), -10),
                                         (1.25, (-3.48, -17.17, 0.52), -10),
                                         (1.70, (-3.30, -17.05, 0.85), -12),
                                         (dur, (-3.30, -17.05, 0.85), -12)])
        kapur_di((-3.50, -17.17, hz), t < 1.7)
        jalan(LURAH, t, (-0.85, -19.15), (-1.90, -18.35), 248, "senyum", fase0=0.6)
        taruh(MIRA, -2.30, -15.75, 82); hidup(MIRA, t, "netral", kepala_z=-8)
    elif no == 22:  # DIALOG Pak Lurah: tunggu diam-diam
        tampil([LURAH, KARTO, MIRA])
        taruh(LURAH, -2.60, -16.55, 102); hidup(LURAH, t, "senyum")
        lengan(LURAH, (-24, 0, 34),
               (-20, -150 + 7 * math.sin(2 * math.pi * 1.3 * t), 0), siku=(-12, -8))
        kepala(LURAH, -6, -8)
        dialog_vo(LURAH, tg, "Pak Lurah", "senyum")
        taruh(KARTO, -2.85, -18.45, 98); hidup(KARTO, t, "netral", kepala_z=-6)
        kepala(KARTO, 6 * math.sin(2 * math.pi * 0.9 * t + 1.0), -6)
        taruh(MIRA, -1.50, -18.05, 88); hidup(MIRA, t, "netral", kepala_z=6)
        kepala(MIRA, 6 * math.sin(2 * math.pi * 0.9 * t + 2.2), 6)
    elif no == 23:  # Mbah mengangguk setuju
        tampil([KARTO, LURAH])
        taruh(KARTO, -2.00, -17.90, 118); hidup(KARTO, t, "senyum")
        kepala(KARTO, 4 + 9 * abs(math.sin(math.pi * 1.5 * t)), 4)
        tangan_gerak(KARTO, "kanan", t, [(0.0, (-2.45, -17.55, 0.55), -10),
                                         (dur, (-2.45, -17.55, 0.55), -10)])
        taruh(LURAH, -1.55, -18.70, 104); hidup(LURAH, t, "senyum", kepala_z=-8)
    elif no == 24:  # bersembunyi mengintip (still 08 revisi)
        tampil([LURAH, KARTO, RINA, ANAK2])
        taruh(LURAH, -1.95, -18.90, 118); hidup(LURAH, t, "netral", kepala_z=-14)
        lengan(LURAH, (-96, 0, 18), (-24, 0, -34), siku=(-16, -12))
        taruh(KARTO, -2.35, -19.90, 106); hidup(KARTO, t, "kaget", kepala_z=-12, kepala_x=-4)
        taruh(RINA, -1.50, -17.70, 126); hidup(RINA, t, "kaget", kepala_z=-16)
        taruh(ANAK2, -2.25, -17.50, 112); hidup(ANAK2, t, "kaget", kepala_z=-12, kepala_x=-6)
        kentongan_goyang(t, amp=0.7, frek=0.5)
    elif no == 25:  # jam mendekati tiga
        tampil([])
        u = smootherstep(t / dur)
        jarum_jam(-26 + 23 * u, -160 + 160 * u)
    elif no == 26:  # angin malam, daun beterbangan
        tampil([])
        daun_di([(-1.6 - 0.55 * t + 0.18 * i, -14.6 - 0.35 * i + 0.22 * t * (1 if i % 2 else -1),
                  2.3 - 0.16 * i + 0.18 * math.sin(2 * math.pi * (0.9 * t + i * 0.37)),
                  30 * t + 40 * i, 50 * t, 70 * t + 25 * i) for i in range(7)])
        kentongan_goyang(t, amp=2.6, frek=0.9)
        PIVOT_MIRING.rotation_euler = (0, math.radians(-7.0 + 3.0 * math.sin(2 * math.pi * 0.9 * t)), 0)
        LAMP_GANG.data.energy = 48 + 7 * math.sin(2 * math.pi * 2.3 * t)
    elif no == 27:  # kelelawar terbang turun dari gelap
        LAMP_GANG.location = (-1.85, -16.30, 2.55); LAMP_GANG.data.energy = 42
        tampil([])
        daun_di([(-2.9 + 0.3 * t, -15.2, 2.1 - 0.2 * t, 20 + 60 * t, 40, 70),
                 (-3.3 + 0.25 * t, -17.8, 1.6, 60, 10 + 40 * t, 30)])
        kelelawar_terbang(t, dur=dur + 1.6, dari=(-1.90, -14.30, 3.45))
        kentongan_goyang(t, amp=1.0, frek=0.6)
    elif no == 28:  # REVEAL hinggap, kentongan miring oleh bobot
        tampil([]); LAMP_POS.location = (-3.15, -15.05, 2.15)
        bobot = kelelawar_terbang(t + 2.2, dur=3.2)
        kentongan_goyang(t, miring_dasar=7.0 * bobot, amp=1.4)
        PIVOT_MIRING.rotation_euler = (0, math.radians(-6.0 + 2.0 * math.sin(2 * math.pi * 0.8 * t)), 0)
    elif no == 29:  # pemukul miring tertiup angin, kontak pada kata tok
        tampil([]); LAMP_POS.location = (-3.15, -15.05, 2.15)
        KELELAWAR.location = PERCH; KELELAWAR.rotation_euler = PERCH_ROT
        sayap_pose(0.92, kepak=1.5 * math.sin(2 * math.pi * 0.8 * t))
        kentongan_goyang(t, miring_dasar=7.0, amp=1.6)
        pemukul_ayun(t, kontak=True, t_mulai=3.22, periode=0.45)
        daun_di([(-2.8 - 0.3 * t, -16.4, 2.0 - 0.12 * t, 40 * t, 30, 60 * t)])
    elif no == 30:  # warga serempak kaget
        tampil([LURAH, KARTO, MIRA])
        KELELAWAR.location = PERCH; KELELAWAR.rotation_euler = PERCH_ROT
        sayap_pose(0.92); kentongan_goyang(t, miring_dasar=7.0, amp=1.2)
        taruh(LURAH, -2.60, -16.55, 102); kaget_pose(LURAH, t)
        taruh(KARTO, -2.85, -18.45, 98); kaget_pose(KARTO, max(0.0, t - 0.08))
        taruh(MIRA, -1.50, -18.05, 88); kaget_pose(MIRA, max(0.0, t - 0.16))
    elif no == 31:  # DIALOG Pak Lurah: Itu pelakunya!
        tampil([LURAH, KARTO, MIRA])
        KELELAWAR.location = PERCH; KELELAWAR.rotation_euler = PERCH_ROT
        sayap_pose(0.92, kepak=2.0 * math.sin(2 * math.pi * 1.1 * t))
        kentongan_goyang(t, miring_dasar=7.0, amp=1.2)
        taruh(LURAH, -2.60, -16.55, 102); hidup(LURAH, t, "kaget")
        kepala(LURAH, -12, -10)
        lengan(LURAH, (-24, 0, 34), (-92 + 5 * math.sin(2 * math.pi * 1.4 * t), 0, -6),
               siku=(-12, -8))
        dialog_vo(LURAH, tg, "Pak Lurah", "kaget")
        taruh(KARTO, -2.85, -18.45, 98); hidup(KARTO, t, "kaget", kepala_z=-8, kepala_x=-10)
        lengan(KARTO, (-58, 0, 36), (-58, 0, -36), siku=(-14, -14))
        taruh(MIRA, -1.50, -18.05, 88); hidup(MIRA, t, "kaget", kepala_z=6, kepala_x=-10)
        lengan(MIRA, (-30, 0, 42), (-30, 0, -42), siku=(-14, -14))
    elif no == 32:  # penjelasan: tali melar lalu pemukul miring ditunjuk
        tampil([LURAH])
        KELELAWAR.location = PERCH; KELELAWAR.rotation_euler = PERCH_ROT
        sayap_pose(0.92, kepak=1.2 * math.sin(2 * math.pi * 0.7 * t))
        kentongan_goyang(t, miring_dasar=7.0, amp=1.0)
        PIVOT_MIRING.rotation_euler = (0, math.radians(-6.5 + 1.8 * math.sin(2 * math.pi * 0.7 * t)), 0)
        taruh(LURAH, -2.15, -17.70, 102); hidup(LURAH, t, "senyum")
        kepala(LURAH, -10, -10)
        lengan(LURAH, (-24, 0, 34), (-88 + 5 * math.sin(2 * math.pi * 1.2 * t), 0, -6), siku=(-12, -8))
        tangan_gerak(LURAH, "kiri", t, [
            (0.0, (-3.72, -15.80, 2.12), -8), (2.05, (-3.72, -15.80, 2.12), -8),
            (2.55, (-3.62, -15.80, 1.52), -8), (dur, (-3.62, -15.80, 1.52), -8)])
    elif no == 33:  # kelelawar pergi, warga tertawa lega
        tampil([LURAH, KARTO, MIRA])
        sisa = kelelawar_pergi(t, dur=1.7)
        kentongan_goyang(t, miring_dasar=7.0 * sisa, amp=1.2)
        taruh(LURAH, -2.60, -16.55, 102)
        taruh(KARTO, -2.85, -18.45, 98)
        taruh(MIRA, -1.50, -18.05, 88)
        if t < 1.1:
            hidup(LURAH, t, "kaget", kepala_x=-12)
            G.gerak_melambai(KARTO, t, "senyum"); G.kunci_siku(KARTO)
            hidup(MIRA, t, "senyum", kepala_x=-10)
        else:
            tertawa(LURAH, t - 1.1); tertawa(KARTO, t - 1.1, fase0=1.3)
            tertawa(MIRA, t - 1.1, fase0=2.6)
    elif no == 34:  # pagi: mengikat tali baru, pemukul jadi lurus
        if t >= 3.3:
            keadaan(tally_n=2, miring=False, lampu_baru=False)
        tampil([KARTO, LURAH])
        aset(TALI_BARU, True); TALI_BARU.location = (-3.05, -16.35, 0.78)
        taruh(KARTO, -3.02, -16.30, 108); hidup(KARTO, t, "senyum")
        kepala(KARTO, -10, -6)
        ikat = [(0.0, (-3.68, -15.88, 1.92), -10), (0.55, (-3.78, -15.72, 1.80), -12),
                (1.10, (-3.62, -15.92, 1.86), -10), (1.65, (-3.76, -15.70, 1.96), -12),
                (2.20, (-3.66, -15.90, 1.82), -10), (2.90, (-3.72, -15.80, 1.90), -10),
                (dur, (-3.45, -16.10, 1.35), -12)]
        tangan_gerak(KARTO, "kanan", t, ikat)
        tangan_gerak(KARTO, "kiri", t, [(k[0], (k[1][0] - 0.06, k[1][1] - 0.14, k[1][2] - 0.16), -14)
                                        for k in ikat])
        taruh(LURAH, -2.45, -18.15, 96); hidup(LURAH, t, "senyum", kepala_z=8, kepala_x=-8)
        lengan(LURAH, (-26, 0, 32), (-14, -112, 0), siku=(-12, -8))
        kentongan_goyang(t, amp=0.5, frek=0.5)
        if t >= 3.3:
            pemukul_ayun(t, kontak=False)
    elif no == 35:  # lampu kecil dipasang dan dinyalakan tes
        tampil([KARTO, LURAH])
        taruh(LURAH, -2.45, -18.15, 96); hidup(LURAH, t, "senyum", kepala_x=-10)
        tangan_gerak(LURAH, "kanan", t, [(0.0, (-3.55, -16.90, 2.10), -10),
                                         (0.75, (-3.72, -16.55, 2.32), -10),
                                         (dur, (-3.72, -16.55, 2.32), -10)])
        taruh(KARTO, -2.75, -17.60, 104); hidup(KARTO, t, "senyum", kepala_x=-12, kepala_z=-6)
        nyala = smootherstep((t - 0.75) / 0.45)
        LAMP_POS.location = (-3.80, -16.50, 2.32)
        LAMP_POS.data.energy = 6 + 52 * nyala * (0.92 + 0.08 * math.sin(2 * math.pi * 7 * t) * (1 - nyala))
    elif no == 36:  # pemukul lurus menjauh, angin lewat tanpa kontak
        tampil([])
        kentongan_goyang(t, amp=0.9, frek=0.7)
        pemukul_ayun(t, kontak=False)
        daun_di([(-2.6 - 0.45 * t, -16.1, 1.85 - 0.1 * t, 50 * t, 30, 70 * t),
                 (-2.4 - 0.4 * t, -15.3, 2.25, 40 * t, 60, 50 * t)])
    elif no == 37:  # malam berikutnya tenang, kentongan diam
        LAMP_POS.location = (-3.80, -16.50, 2.32); LAMP_POS.data.energy = 40
        tampil([KARTO])
        taruh(KARTO, -1.95, -17.55, 104); hidup(KARTO, t, "senyum", kepala_z=6)
        kentongan_goyang(t, amp=0.35, frek=0.4)
        pemukul_ayun(t, kontak=False)
        daun_di([(-2.9 + 0.18 * t, -16.0, 2.0 - 0.08 * t, 25 * t, 40, 45 * t)])
    elif no == 38:  # anak berani lewat sambil melambai
        LAMP_POS.location = (-3.80, -16.50, 2.32); LAMP_POS.data.energy = 40
        tampil([ANAK, MIRA])
        jalan(ANAK, t, (-1.55, -14.75), (-2.15, -15.45), 72, "senyum")
        lengan(ANAK, (-14, 116 + 10 * math.sin(2 * math.pi * 2 * t), 0),
               (-26, 0, -30), siku=(-8, -12))
        kepala(ANAK, -4, 10)
        taruh(MIRA, -1.55, -17.85, 96); hidup(MIRA, t, "senyum", kepala_z=-8)
        lengan(MIRA, (-14, 112, 0), (-24, 0, -34), siku=(-8, -12))
    elif no == 39:  # DIALOG Bu Mira lega, tangan di dada
        LAMP_POS.location = (-3.80, -16.50, 2.32); LAMP_POS.data.energy = 40
        tampil([MIRA, ANAK])
        taruh(MIRA, -2.00, -16.95, 96); hidup(MIRA, t, "senyum")
        tangan_gerak(MIRA, "kanan", t, [(0.0, (-1.82, -16.82, 1.02), -16),
                                        (dur, (-1.82, -16.82, 1.02), -16)])
        kepala(MIRA, -5, 6)
        dialog_vo(MIRA, tg, "Bu Mira", "senyum")
        taruh(ANAK, -2.30, -15.70, 84); hidup(ANAK, t, "senyum", kepala_z=10)
        G.gerak_melambai(ANAK, t, "senyum"); G.kunci_siku(ANAK)
    elif no == 40:  # tertawa bersama di depan pos
        tampil([KARTO, MIRA, LURAH, ANAK, WULAN])
        taruh(KARTO, -2.20, -18.70, 100); tertawa(KARTO, t)
        taruh(MIRA, -1.80, -17.95, 86); tertawa(MIRA, t, fase0=1.1)
        taruh(LURAH, -1.65, -17.20, 94); tertawa(LURAH, t, fase0=2.0)
        taruh(ANAK, -2.00, -16.95, 84); tertawa(ANAK, t, fase0=2.2)
        taruh(WULAN, -1.45, -18.95, 90); hidup(WULAN, t, "tertawa")
        lengan(WULAN, (-60, 0, 36), (-60, 0, -36), siku=(-16, -16))
        kepala(WULAN, -10 + 4 * math.sin(2 * math.pi * 2 * t), 6)
    elif no == 41:  # mencoret tulisan, SUDAH AMAN muncul
        tampil([KARTO])
        taruh(KARTO, -2.78, -17.85, 112); hidup(KARTO, t, "senyum", kepala_z=10)
        u = clamp(t / (dur * 0.72))
        aset(CORET, True)
        CORET.scale = (1, max(0.03, smootherstep(u)), 1)
        _tally_tumbuh(2, clamp((t - dur * 0.55) / (dur * 0.4)))
        tangan_gerak(KARTO, "kanan", t, [
            (0.0, (-3.48, -17.35, 1.42), -10), (dur * 0.30, (-3.48, -16.30, 1.13), -10),
            (dur * 0.55, (-3.48, -17.35, 0.85), -10), (dur * 0.80, (-3.48, -16.45, 0.62), -10),
            (dur, (-3.40, -16.85, 0.95), -12)])
        kapur_di((-3.50, -17.35 + 1.0 * u, 1.42 - 0.75 * u), True)
    elif no == 42:  # penutup melambai, dolly keluar, fade gelap singkat
        tampil([KARTO, MIRA, LURAH, ANAK, WULAN])
        taruh(KARTO, -2.20, -18.70, 100); G.gerak_melambai(KARTO, t, "senyum"); G.kunci_siku(KARTO)
        taruh(MIRA, -1.80, -17.95, 86); tertawa(MIRA, t, fase0=1.1)
        taruh(LURAH, -1.65, -17.20, 94); G.gerak_melambai(LURAH, t + 0.4, "senyum"); G.kunci_siku(LURAH)
        taruh(ANAK, -2.00, -16.95, 84); tertawa(ANAK, t, fase0=2.2)
        taruh(WULAN, -1.45, -18.95, 90); hidup(WULAN, t, "senyum")
        lengan(WULAN, (-14, 112 + 9 * math.sin(2 * math.pi * 2 * t), 0),
               (-24, 0, -34), siku=(-8, -12))
        kepala(WULAN, -6, 6)
        scene.view_settings.exposure = -2.4 * smootherstep((t - (dur - 0.75)) / 0.75)
    else:
        tampil([KARTO]); taruh(KARTO, -2.65, -18.60, 100); hidup(KARTO, t)

KAM_TAMBAH = {
    "papan_dekat": ((-0.55, -16.85, 1.15), (-3.60, -16.85, 0.88), 42),
    "rehat": ((1.10, -15.40, 1.60), (-2.25, -17.70, 1.05), 36),
    "kopi": ((-4.05, -17.35, 1.08), (-4.80, -16.85, 0.85), 38),  # re-QA 23 Des: kamera lama tertutup papan kapur
    "angin": ((1.60, -14.20, 2.20), (-3.00, -16.80, 1.20), 36),
    "kelelawar_samping": ((-0.40, -17.60, 1.60), (-3.50, -15.80, 2.00), 38),
    "tali_atas": ((-0.85, -16.70, 1.90), (-3.85, -15.62, 2.02), 46),
    "lebar": ((3.60, -12.60, 2.60), (-2.70, -17.70, 1.00), 30),
    "langit": ((2.60, -12.50, 2.40), (-2.90, -17.60, 1.40), 30),
}
KAM.update(KAM_TAMBAH)
KAM_SHOT = {1: "papan", 2: "kentongan", 3: "mbah", 4: "jam", 5: "rehat",
            6: "topdown", 7: "anak", 8: "diskusi", 9: "mbah", 10: "kentongan",
            11: "papan_dekat", 12: "diskusi", 13: "anak", 14: "anak",
            15: "langit", 16: "kentongan2", 17: "rehat", 18: "rehat",
            19: "topdown", 20: "kopi", 21: "papan_dekat", 22: "lurah",
            23: "rehat", 24: "intip", 25: "jam", 26: "angin", 27: "kelelawar",
            28: "tali_atas", 29: "kentongan2", 30: "lurah", 31: "lurah",
            32: "tali_atas", 33: "lurah", 34: "ganti", 35: "ganti",
            36: "kentongan2", 37: "tenang", 38: "tenang", 39: "tenang",
            40: "penutup", 41: "papan_dekat", 42: "penutup"}
# sub-shot: (t_mulai, kamera) hard cut visual di shot panjang
SUBSHOT = {11: [(2.30, "diskusi")], 21: [(1.25, "diskusi")],
           27: [(1.80, "kelelawar_samping")], 28: [(1.90, "kentongan")],
           29: [(2.20, "kentongan")], 32: [(2.30, "kentongan2")],
           33: [(1.70, "diskusi")], 34: [(2.90, "diskusi")],
           42: [(2.30, "lebar")]}

def kamera_shot(no, t, dur):
    nama = KAM_SHOT[no]; t0 = 0.0; t1 = dur
    for ts, nm in SUBSHOT.get(no, []):
        if t >= ts:
            nama, t0 = nm, ts
        else:
            t1 = ts; break
    kam = KAM[nama]
    s = smootherstep((t - t0) / max(0.01, t1 - t0))
    # dolly pelan masuk 6% (shot penutup lebar: dolly keluar)
    arah = -0.10 if nama == "lebar" else 0.06
    pos = lerp3(kam[0], lerp3(kam[0], kam[1], arah), s)
    if no == 26:  # pan mengikuti daun
        pos = (pos[0], pos[1] - 0.55 * s, pos[2])
    bidik(pos, kam[1], kam[2])

def render_shot(no, fps=24, out=None, frame_awal=0, frame_akhir=10 ** 9):
    dur = TIMING.get(no, (0, 0, next(s[1] for s in SHOTS if s[0] == no)))[2]
    n = int(round(dur * fps))
    for f in range(n):
        if f < frame_awal or f > frame_akhir:
            continue
        t = f / fps
        staging_shot(no, t, dur)
        kamera_shot(no, t, dur)
        scene.render.filepath = os.path.join(out, f"shot{no:02d}_{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"FRAME shot{no:02d} {f}/{n}", flush=True)

def render_global(fps=24, out=None, frame_awal=0, frame_akhir=10 ** 9):
    """Render rentang frame global 0..TOTAL-1 (chunk paralel).
    Batas shot dari TIMING VO, frame kumulatif dibulatkan."""
    batas = []
    for no in range(1, 43):
        st, en, dur = TIMING[no]
        batas.append((no, int(round(st * fps)), int(round(en * fps)), dur))
    total = batas[-1][2]
    for gf in range(max(0, frame_awal), min(total - 1, frame_akhir) + 1):
        no, f0, f1, dur = next(b for b in batas if b[1] <= gf < b[2])
        t = (gf - f0) / fps
        staging_shot(no, t, dur)
        kamera_shot(no, t, dur)
        scene.render.filepath = os.path.join(out, f"frame_{gf:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"FRAME_GLOBAL {gf}/{total} shot{no:02d}", flush=True)
    print("TOTAL_FRAME", total, flush=True)


def audit():
    """Audit numerik gerak tanpa render."""
    print(f"TOTAL_DURASI {TOTAL_DURASI:.1f} dtk, {len(SHOTS)} shot")
    malam(); keadaan(); tampil([])
    celah = []
    for i in range(49):
        t = i * 0.05
        kentongan_goyang(t, miring_dasar=7.0, amp=1.6)
        pemukul_ayun(t, kontak=True, t_mulai=0.55, periode=0.55)
        celah.append((round(t, 2), round(celah_pemukul(KEPALA_MIRING), 4)))
    kontak = [t for t, c in celah if c <= 0.02]  # menyentuh visual, tidak menembus
    print("CELAH_PEMUKUL_MIRING min", min(c for _, c in celah),
          "kontak_pada", kontak)
    keadaan(miring=False)
    celah_lurus = []
    for i in range(41):
        t = i * 0.05
        kentongan_goyang(t, amp=0.5, frek=0.5)
        pemukul_ayun(t, kontak=False)
        celah_lurus.append(celah_pemukul(KEPALA_LURUS))
    print("CELAH_PEMUKUL_LURUS min", round(min(celah_lurus), 4),
          "maks", round(max(celah_lurus), 4))
    tampil([MIRA]); taruh(MIRA, -1.5, -17.0, 90)
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        jalan(MIRA, t, (-0.5, -17.0), (-1.66, -17.0), 270, "senyum")
        d = G._parts(MIRA)
        print("JALAN t", t, "kaki_kiri", round(math.degrees(d['kaki_kiri'].rotation_euler.x), 1),
              "kaki_kanan", round(math.degrees(d['kaki_kanan'].rotation_euler.x), 1),
              "siku", sudut_siku(MIRA))
    tertawa(MIRA, 0.3)
    print("TERTAWA siku", sudut_siku(MIRA),
          "badan_scale", tuple(round(v, 3) for v in G._parts(MIRA)['badan'].scale))

if __name__ == "__main__" or os.environ.get("JALAN_ANIMASI") == "1":
    if os.environ.get("AUDIT") == "1":
        audit()
    elif os.environ.get("QA_FRAMES"):
        out = os.environ.get("OUT", os.path.join(BASE, "kentongan-jam3", "qa"))
        os.makedirs(out, exist_ok=True)
        batas = [(no, int(round(TIMING[no][0] * 24)), int(round(TIMING[no][1] * 24)), TIMING[no][2])
                 for no in range(1, 43)]
        for gf in [int(x) for x in os.environ["QA_FRAMES"].split(",")]:
            no, f0, f1, dur = next(b for b in batas if b[1] <= gf < b[2])
            staging_shot(no, (gf - f0) / 24, dur)
            kamera_shot(no, (gf - f0) / 24, dur)
            scene.render.filepath = os.path.join(out, f"qa_{gf:04d}_shot{no:02d}.png")
            bpy.ops.render.render(write_still=True)
            print(f"QA_FRAME {gf} shot{no:02d}", flush=True)
        print("SELESAI_QA", out)
    elif os.environ.get("FRAME_GLOBAL_AWAL") is not None:
        out = os.environ.get("OUT", os.path.join(BASE, "kentongan-jam3", "frames"))
        os.makedirs(out, exist_ok=True)
        render_global(fps=int(os.environ.get("FPS", "24")), out=out,
                      frame_awal=int(os.environ["FRAME_GLOBAL_AWAL"]),
                      frame_akhir=int(os.environ.get("FRAME_GLOBAL_AKHIR", "99999")))
        print("SELESAI_RENDER_GLOBAL", out)
    elif os.environ.get("SHOT"):
        out = os.environ.get("OUT", os.path.join(BASE, "kentongan-jam3", "frames"))
        os.makedirs(out, exist_ok=True)
        for no in [int(x) for x in os.environ["SHOT"].split(",")]:
            render_shot(no, fps=int(os.environ.get("FPS", "24")), out=out,
                        frame_awal=int(os.environ.get("FRAME_AWAL", "0")),
                        frame_akhir=int(os.environ.get("FRAME_AKHIR", "9999")))
        print("SELESAI_RENDER", out)
    else:
        print(f"animasi.py: {len(SHOTS)} shot, total {TOTAL_DURASI:.1f} dtk. "
              "Set SHOT=.. untuk render, AUDIT=1 untuk audit.")
