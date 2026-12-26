#!/usr/bin/env python3
"""Episode 8 horor Desa Sei Rotan (pembuka musim 2): Pocong Melompat
di Lapangan Bola Jam 12. 40 shot / 10 adegan @24fps 720x1280.
Cast/kamera/pose dari still_episode8.py yang disetujui (lapangan
bola pusat (-3,-54), alas z=0,05, gawang barat x=-14/timur x=8,
bangku selatan y=-62,6, papan utara). Karung goni anyaman Claude
(karung_goni_claude.py terpaten) mode dipakai/lemas, shape key
jongkok/lompat/goyang, tangan pegang tepi karung, dasar karung
menyentuh alas z=0,05 tiap mendarat, terangkat hanya saat udara.
Gerak cekatan paten: RangkaianCekatan antisipasi -> easing 'back'
overshoot + terapkan_cekatan (siku menyatu 0..-100 polos, condong
pinggang, overlay jalan/tawa/napas). Dialog berhadapan mulut
bergerak envelope VO (qa/envelope_lipsync.json bila ada, fallback
pola suku kata), narasi mulut tertutup, tertawa tangan atas perut
goyang mulut berlubang lidah tanpa gigi/blush, jalan melangkah
nyata kontinu antar-shot. Shot 10: bola menggelinding sendiri ke
gawang timur lalu CUT pocong+kuntilanak asli di beringin asli
(-4,-2) seperti penutup Ep7. Framing konon kecuali karakter
(hard cut, objek disebut = close-up), lampu horor berkedip,
hukum dunia 10 poin, anti-tembus audit.
Timeline: produksi-ep8/timeline.json bila ada, else dummy naskah
(akan disesuaikan sesudah VO). Teks EPISODE 8 0-3 dtk urusan
assemble, tidak dibakar ke frame.
Mode: render S E OUT [samples] [lebar] | qa OUT SAMPLES LEBAR F...
      audit | total
"""
import json, math, os, sys
import bpy
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
for _p in (BASE, os.path.dirname(BASE),
           os.path.dirname(os.path.dirname(BASE)),
           os.path.expanduser("~/workspace/desa-tetap/horor-sei-rotan"),
           os.path.expanduser("~/workspace/desa-tetap")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import gaya_asalmula as G
import karung_goni_claude as KG
try:
    import anti_tembus as AT
except Exception:
    AT = None

FPS = 24
ALAS = 0.05  # alas tanah lapangan bola
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.use_persistent_data = False
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.use_light_tree = False
scene.cycles.max_bounces = 3
scene.cycles.transparent_max_bounces = 6
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

# --- karung goni Claude per pemakai (pola still_episode8) ---
def buat_karung_goni(nama):
    akar = G.empty(nama, None, (0, -90, 0))
    dipakai = KG.buat_karung("dipakai", nama + "_dipakai", parent=akar)
    lemas = KG.buat_karung("lemas", nama + "_lemas", parent=akar)
    # cangkang outline Solidify menutup anyaman jadi blob gelap di
    # Cycles (terbukti still ronde 1): lepas, anyaman GONI terbaca
    for ob in (dipakai, lemas):
        for mod in list(ob.modifiers):
            if mod.name == "outline":
                ob.modifiers.remove(mod)
    lemas.hide_render = True
    return akar

KARUNG = [buat_karung_goni("HE8_karung_%d" % i) for i in range(4)]

# --- rampingkan seperti still_episode8 (blend tidak disimpan) ---
AKTOR = {"AM_anak_bima", "AM_wiryo", "AM_sari", "AM_darto",
         "AM_anak_sinta"}
_hapus = []
for o in list(bpy.data.objects):
    if o.parent is None and o.name.startswith("AM_") and o.name not in AKTOR:
        _hapus += [o] + list(o.children_recursive)
for x in _hapus:
    try:
        bpy.data.objects.remove(x, do_unlink=True)
    except ReferenceError:
        pass
print("DIRAMPINGKAN", len(_hapus), flush=True)

for _m in bpy.data.materials:
    if not _m.use_nodes:
        continue
    _bs = [n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    if not _bs:
        continue
    for _n in list(_m.node_tree.nodes):
        if _n.type == 'TEX_IMAGE' and _n.image and not _n.image.packed_file:
            if not os.path.exists(bpy.path.abspath(_n.image.filepath)):
                for _l in list(_m.node_tree.links):
                    if _l.from_node == _n:
                        _m.node_tree.links.remove(_l)
                _bs[0].inputs["Base Color"].default_value = \
                    (*G.C((0.46, 0.32, 0.20)), 1)

def _bangun_ulang_hijab():
    n = 0
    for root in [o for o in bpy.data.objects
                 if o.parent is None and o.name.startswith("AM_")]:
        lama = [c for c in root.children_recursive
                if c.name.split('.')[0] in ("jilbab", "jilbab_dada")]
        if not lama:
            continue
        mat = None
        for c in lama:
            if c.type == 'MESH' and c.data.materials:
                mat = c.data.materials[0]; break
        for c in lama:
            bpy.data.objects.remove(c, do_unlink=True)
        d = G._parts(root)
        G.buat_jilbab(d["kepala"], d["badan"], root.name, mat)
        G.pasang_driver_jilbab(root); n += 1
    print("HIJAB_CLAUDE_V2 pemakai=", n, flush=True)
    return n
HIJAB_N = _bangun_ulang_hijab()

for _o in list(bpy.data.objects):
    if _o.parent is None and _o.name.startswith(
            ("HE_", "HE2_", "HE3_", "HE4_", "HE5_", "HE6_", "HE7_",
             "DS_", "WL_", "BL_", "BL2_", "KJ3_", "MB", "RM_")):
        for x in [_o] + list(_o.children_recursive):
            x.hide_render = True
for _o in bpy.data.objects:
    if _o.name.startswith(("RM_lampu_jalan", "RM_bohlam_jalan",
                           "RM_kap_lampu", "RM_lengan_lampu",
                           "palang_tiang_listrik",
                           "penyangga_palang_listrik",
                           "klem_tiang_listrik",
                           "papan_nomor_tiang_listrik",
                           "batang_tiang_listrik", "kabel",
                           "isolator", "meter_listrik", "trafo")):
        _o.hide_render = True
    if _o.type == 'ARMATURE':
        _o.hide_render = True
    if _o.name.split('.')[0] == "gigi" or "blush" in _o.name.lower():
        _o.hide_render = True
    # koridor lapangan (selatan) s/d beringin asli (utara)
    if _o.type == 'MESH' and not _o.name.startswith(("AM_", "HE8_", "HANTU_")):
        p = _o.matrix_world.translation
        if not (-27 <= p.x <= 21 and -79 <= p.y <= 9) \
                and 'tanah' not in _o.name.lower() \
                and 'gunung' not in _o.name.lower():
            _o.hide_render = True
_tanah = bpy.data.objects.get("tanah_desa")
if _tanah and _tanah.data.materials:
    _tanah.data.materials[0] = G.mat_grass()

w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True
def dunia_gradasi(atas, bawah, kuat):
    w.node_tree.nodes.clear()
    tc = w.node_tree.nodes.new('ShaderNodeTexCoord')
    sep = w.node_tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = w.node_tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = -0.02
    ramp.color_ramp.elements[0].color = (*bawah, 1)
    ramp.color_ramp.elements[1].position = 0.38
    ramp.color_ramp.elements[1].color = (*atas, 1)
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[1].default_value = kuat
    out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(tc.outputs["Normal"], sep.inputs[0])
    w.node_tree.links.new(sep.outputs["Z"], ramp.inputs[0])
    w.node_tree.links.new(ramp.outputs[0], bg.inputs[0])
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])

matahari = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        matahari = o
    if o.type == 'LIGHT' and o.data.type != 'SUN':
        o.data.energy = 0

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    ld.use_shadow = False
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
lampu_adegan = cahaya("HE8_lampu_adegan", (-3, -50, 3), 45)
lampu_senter = cahaya("HE8_lampu_senter", (-3, -60, 1.6), 0,
                      (1.0, 0.85, 0.55))
lampu_hantu = cahaya("HE8_lampu_hantu", (-5, -62, 1.8), 0,
                     (0.62, 0.78, 1.0))

def _kedip(t, kuat=0.16):
    """Faktor lampu horor berkedip: denyut tak beraturan, sesekali
    jatuh dalam (dropout) seperti lampu lapangan tua."""
    n = (math.sin(t * 23.7) + 0.6 * math.sin(t * 41.3 + 1.7)
         + 0.4 * math.sin(t * 7.9)) / 2.0
    drop = 0.55 if math.sin(t * 2.3 + 0.9) > 0.93 else 1.0
    return (1.0 + kuat * n) * drop

def malam():
    dunia_gradasi((0.002, 0.006, 0.040), (0.030, 0.045, 0.14), 0.85)
    if matahari:
        matahari.data.energy = 0.85
        matahari.data.color = (0.55, 0.68, 1.0)
        matahari.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized(
            ).to_track_quat("-Z", "Y").to_euler()
    lampu_senter.data.energy = 0; lampu_hantu.data.energy = 0
def magrib():
    dunia_gradasi((0.10, 0.18, 0.52), (0.99, 0.42, 0.16), 1.15)
    if matahari:
        matahari.data.energy = 2.0
        matahari.data.color = (1.0, 0.58, 0.30)
        matahari.rotation_euler = Vector((-0.9, -0.25, -0.28)).normalized(
            ).to_track_quat("-Z", "Y").to_euler()
    lampu_senter.data.energy = 0; lampu_hantu.data.energy = 0
def pagi():
    dunia_gradasi((0.22, 0.52, 1.0), (0.92, 0.78, 0.52), 0.9)
    if matahari:
        matahari.data.energy = 2.9
        matahari.data.color = (1.0, 0.88, 0.66)
        matahari.rotation_euler = Vector((-0.55, 0.3, -0.8)).normalized(
            ).to_track_quat("-Z", "Y").to_euler()
    lampu_senter.data.energy = 0; lampu_hantu.data.energy = 0

def ambil(nama):
    o = bpy.data.objects.get("AM_" + nama)
    assert o, "penduduk tidak ada: " + nama
    return o
bima = ambil("anak_bima"); wiryo = ambil("wiryo"); sari = ambil("sari")
darto = ambil("darto"); sinta = ambil("anak_sinta")
SEMUA_AM = [o for o in bpy.data.objects
            if o.name.startswith("AM_") and o.parent is None]
AKTOR_MAP = {"anak_bima": bima, "wiryo": wiryo, "sari": sari,
             "darto": darto, "anak_sinta": sinta}
pocong = bpy.data.objects.get("HANTU_pocong")
kunti = bpy.data.objects.get("HANTU_kuntilanak")
bola = bpy.data.objects.get("bola_pertandingan")
BOLA_ASAL = tuple(bola.location) if bola else None
BOLA_ROT_ASAL = tuple(bola.rotation_euler) if bola else (0, 0, 0)

def tampil_root(root, on):
    if root is None:
        return
    for x in [root] + list(root.children_recursive):
        if x.name.startswith("wajah_"):
            continue
        x.hide_render = not on

def tampil(daftar):
    for i, o in enumerate(SEMUA_AM):
        tampil_root(o, o in daftar)
        if o not in daftar:
            o.location = (-30 + i * 3.0, -90, 0)

def taruh(root, x, y, rotdeg, z=ALAS):
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, math.radians(rotdeg))

def hadap_deg(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))

def maju_vec(rotdeg):
    r = math.radians(rotdeg)
    return (math.sin(r), -math.cos(r))

def karung_reset():
    for i, k in enumerate(KARUNG):
        k.location = (0, -90 - i * 3, 0)
        k.rotation_euler = (0, 0, 0)
        k.scale = (1, 1, 1)
        tampil_root(k, False)

def karung_set(idx, x, y, rotdeg, z, skala=1.0, mode="dipakai",
               jongkok=0.0, lompat=0.65, goyang_y=0.4, goyang_x=0.0,
               miring_x=0.0):
    """z = tinggi dasar karung; z=ALAS berarti dasar menapak tanah.
    Dipakai diperbesar 1,18 (mulut ke pinggang-dada anak, tangan
    menggenggam tepi) + lebar ekstra 1,14 anti sepatu tembus kain,
    persis still disetujui."""
    k = KARUNG[idx]
    k.location = (x, y, z)
    k.rotation_euler = (math.radians(miring_x), 0, math.radians(rotdeg))
    f = skala * (1.18 if mode == "dipakai" else 1.0)
    wd = f * (1.14 if mode == "dipakai" else 1.0)
    k.scale = (wd, wd, f)
    tampil_root(k, True)
    for c in k.children:
        c.hide_render = not c.name.endswith("_" + mode)
        if c.name.endswith("_dipakai") and c.data.shape_keys:
            kb = c.data.shape_keys.key_blocks
            kb["jongkok"].value = jongkok
            kb["lompat"].value = lompat
            kb["goyang_y"].value = goyang_y
            kb["goyang_x"].value = goyang_x
    return k

def hantu_tampil(pocong_on=False, kunti_on=False):
    tampil_root(pocong, pocong_on)
    tampil_root(kunti, kunti_on)
    if not pocong_on and pocong:
        pocong.location = (-40, -90, 0)
    if not kunti_on and kunti:
        kunti.location = (-36, -90, 0)

def bola_taruh(x=None, y=None, putar_y=0.0):
    if bola and BOLA_ASAL:
        if x is None:
            bola.location = BOLA_ASAL
            bola.rotation_euler = BOLA_ROT_ASAL
        else:
            # pusat bola 0,16 di atas alas: menyentuh tanah, tidak
            # melayang/tenggelam (hukum 4)
            bola.location = (x, y, ALAS + 0.16)
            bola.rotation_euler = (BOLA_ROT_ASAL[0],
                                   BOLA_ROT_ASAL[1] + putar_y,
                                   BOLA_ROT_ASAL[2])

# ---------- pose cekatan (dari still disetujui) ----------
POSE_KAGET = {"expr": "kaget", "badan_rot": (-7, 0, 0),
              "badan_loc": (0, 0, 0.60), "kepala_rot": (-14, 0, 5),
              "lengan_kiri_rot": (-38, 52, 0),
              "lengan_kanan_rot": (-38, -52, 0),
              "siku_kiri": -88, "siku_kanan": -88,
              "kaki_kiri_rot": (12, 0, 0), "kaki_kanan_rot": (-9, 0, 0),
              "lutut_kiri": 18, "lutut_kanan": 10}
POSE_KAGET_HIJAB = {"expr": "kaget", "badan_rot": (-6, 0, 0),
                    "badan_loc": (0, 0, 0.58), "kepala_rot": (-12, 0, 5),
                    "lengan_kiri_rot": (-20, 13, 0),
                    "lengan_kanan_rot": (-20, -13, 0),
                    "siku_kiri": -34, "siku_kanan": -34,
                    "lutut_kiri": 16, "lutut_kanan": 10}
POSE_TUNJUK_KAGET = {"expr": "kaget", "badan_rot": (11, 0, -9),
                     "kepala_rot": (-4, -12, 0),
                     "lengan_kanan_rot": (-94, -8, 0), "siku_kanan": -7,
                     "lengan_kiri_rot": (16, 30, 0), "siku_kiri": -42,
                     "kaki_kiri_rot": (14, 0, 0),
                     "kaki_kanan_rot": (-12, 0, 0),
                     "lutut_kiri": 22, "lutut_kanan": 8}
POSE_TUNJUK_SENYUM = dict(POSE_TUNJUK_KAGET, expr="senyum")
POSE_TAWA = {"expr": "tertawa", "tawa_w": 1.0,
             "badan_rot": (-6, 0, 0), "badan_scale": (1.12, 1.12, 0.92),
             "kepala_rot": (-17, 0, 7),
             "lengan_kiri_rot": (-22, 122, 0),
             "lengan_kanan_rot": (-22, -122, 0),
             "siku_kiri": -12, "siku_kanan": -12}
POSE_SORAK = {"expr": "tertawa", "tawa_w": 0.7,
              "badan_rot": (-4, 0, 0), "badan_loc": (0, 0, 0.60),
              "kepala_rot": (-14, 0, 5),
              "lengan_kiri_rot": (-150, 30, 0),
              "lengan_kanan_rot": (-150, -30, 0),
              "siku_kiri": -16, "siku_kanan": -16,
              "lutut_kiri": 14, "lutut_kanan": 14}
POSE_DIAM_SENYUM = {"expr": "senyum", "badan_rot": (4, 0, 0),
                    "kepala_rot": (-3, 0, 0),
                    "lengan_kiri_rot": (-10, 18, 0),
                    "lengan_kanan_rot": (-10, -18, 0),
                    "siku_kiri": -26, "siku_kanan": -26}

def cek(root, aksi, t, u, antisipasi=None, fase=0.0, denyut=1.0):
    """Antisipasi -> aksi easing 'back' (overshoot) dalam 35% awal
    shot, lalu tahan hidup: denyut badan/kepala/lengan kecil supaya
    tidak pernah beku (overlay napas/jalan/tawa di terapkan)."""
    if antisipasi is None:
        antisipasi = {}
    r = G.RangkaianCekatan([(0.0, antisipasi, "linear"),
                            (1.0, aksi, "back")])
    k = 0.12 + 0.88 * min(1.0, u / 0.35)
    p = r.sample(k)
    g = math.sin(t * 2 * math.pi * 1.35 + fase)
    g2 = math.sin(t * 2 * math.pi * 0.9 + fase * 1.7)
    loc = list(p["badan_loc"]); loc[2] += denyut * 0.012 * abs(g)
    p["badan_loc"] = tuple(loc)
    kep = list(p["kepala_rot"]); kep[2] += denyut * 3.0 * g2
    kep[0] += denyut * 2.0 * g
    p["kepala_rot"] = tuple(kep)
    for nama, tanda in (("lengan_kiri_rot", 1), ("lengan_kanan_rot", -1)):
        lr = list(p[nama]); lr[0] += denyut * 4.0 * g * tanda
        p[nama] = tuple(lr)
    return G.terapkan_cekatan(root, p, t, langkah_per_detik=1.6,
                              fase_jalan=fase)

def bicara(root, pose, t, u, amp_v, fase=0.0):
    """Dialog: pose cekatan + anggukan bicara + mulut envelope.
    Berhadapan diatur pemanggil (hadap_deg ke lawan + kepala
    menoleh sebagian ke kamera, hukum 10)."""
    cek(root, pose, t, u, fase=fase, denyut=0.7)
    d = G._parts(root)
    angguk = math.sin(t * 2 * math.pi * 2.2 + fase) * (2.0 + 5.0 * amp_v)
    kr = d["kepala"].rotation_euler
    d["kepala"].rotation_euler = (kr.x + math.radians(angguk), kr.y, kr.z)
    G.set_lipsync(root, amp_v)

# ---------- lompat karung ----------
# kunci fase lompat: jongkok antisipasi -> lepas -> puncak ->
# turun -> mendarat jongkok (dasar karung kembali ke ALAS)
def _pose_lompat(expr, pitch, locz, lutut, kaki):
    return {"expr": expr, "badan_rot": (pitch, 0, 0),
            "badan_loc": (0, 0, locz), "kepala_rot": (-11, 0, 0),
            "lengan_kiri_rot": (-58, 30, 0),
            "lengan_kanan_rot": (-58, -30, 0),
            "siku_kiri": -74, "siku_kanan": -74,
            "kaki_kiri_rot": (kaki, 0, 0), "kaki_kanan_rot": (kaki, 0, 0),
            "lutut_kiri": lutut, "lutut_kanan": lutut}

def lompat_karung(idx, root, p0, p1, u, t, expr="senyum", skala=1.0,
                  fase=0.0, tinggi=0.26):
    """Melompat dari p0 ke p1 selama shot: jarak per lompat ~0,45 m,
    fase dari jarak tempuh (kontinu, mendarat = dasar karung di
    ALAS). Tangan tetap pegang tepi karung di semua kunci."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    jarak = math.hypot(dx, dy)
    n = max(1, round(jarak / 0.45))
    prog = u * n + fase
    ph = prog % 1.0
    x, y = p0[0] + dx * u, p0[1] + dy * u
    rot = hadap_deg(p0[0], p0[1], p1[0], p1[1]) if jarak > 0.01 else 180
    if ph < 0.22:
        zjump = 0.0
        jongkok = 0.55 + 0.45 * (ph / 0.22)
        lompat_sk = 0.15
    elif ph < 0.78:
        s = (ph - 0.22) / 0.56
        zjump = tinggi * math.sin(math.pi * s)
        jongkok = 0.45 * (1 - math.sin(math.pi * s))
        lompat_sk = 0.35 + 0.65 * math.sin(math.pi * s)
    else:
        zjump = 0.0
        jongkok = 0.6 + 0.4 * math.sin(math.pi * (ph - 0.78) / 0.22)
        lompat_sk = 0.2
    z = ALAS + zjump
    taruh(root, x, y, rot, z)
    r = G.RangkaianCekatan([
        (0.0, _pose_lompat(expr, 24, 0.46, 80, 18), "linear"),
        (0.22, _pose_lompat(expr, 18, 0.55, 66, 24), "out"),
        (0.50, _pose_lompat(expr, 15, 0.60, 62, 26), "inout"),
        (0.78, _pose_lompat(expr, 19, 0.52, 72, 20), "in"),
        (0.90, _pose_lompat(expr, 25, 0.44, 84, 16), "back"),
        (1.0, _pose_lompat(expr, 24, 0.46, 80, 18), "inout")])
    G.terapkan_cekatan(root, r.sample(ph), t, langkah_per_detik=1.6)
    karung_set(idx, x, y, rot, z, skala=skala, mode="dipakai",
               jongkok=jongkok, lompat=lompat_sk,
               goyang_y=0.55 * math.sin(2 * math.pi * ph - 0.8),
               goyang_x=0.28 * math.sin(2 * math.pi * ph + 0.6))
    return ph, z

def jalan(root, p0, p1, u, t, pose, fase=0.0):
    """Jalan melangkah nyata kontinu p0->p1 (overlay jalan cekatan,
    kaki bergantian terangkat-menapak, bukan bergeser)."""
    x = p0[0] + (p1[0] - p0[0]) * u
    y = p0[1] + (p1[1] - p0[1]) * u
    rot = hadap_deg(p0[0], p0[1], p1[0], p1[1])
    taruh(root, x, y, rot, ALAS)
    p = dict(pose); p["jalan_w"] = pose.get("jalan_w", 1.0)
    cek(root, p, t, min(1.0, u * 3), fase=fase, denyut=0.4)
    return x, y, rot

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
def bidik(pos, target, lens=36, energi=50, u=0.0):
    # dolly-in halus 5% berhenti di 75% shot (hard cut antar shot)
    k = min(u / 0.75, 1.0); k = k * k * k * (k * (k * 6 - 15) + 10)
    p = tuple(pos[i] + (target[i] - pos[i]) * 0.05 * k for i in range(3))
    cam.location = p; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(p)).to_track_quat(
        "-Z", "Y").to_euler()
    lampu_adegan.location = (p[0] * 0.55 + target[0] * 0.45,
                             p[1] * 0.55 + target[1] * 0.45,
                             max(p[2], target[2]) + 1.5)
    lampu_adegan.data.energy = energi

# ---------- timeline + envelope ----------
# dummy dari naskah Episode 8 (seri-horor-sei-rotan.md): 40 shot,
# dialog = aktor bicara (envelope/fallback), selain itu narasi.
_DUMMY = [
    ("01a_sosok_putih_lompat_tengah_lapangan", 3.0, None,
     "Malam Jumat jam dua belas sosok putih melompat di lapangan gelap."),
    ("01b_lompat_menuju_gawang_barat", 2.5, None,
     "Lompat lompat lompat dari tengah lapangan menuju gawang."),
    ("01c_wiryo_dialog_pocong_penunggu", 3.0, "wiryo",
     "Itu pocong penunggu lapangan!"),
    ("01d_garis_kapur_baru_pagi", 2.5, None,
     "Pagi harinya garis kapur putih baru muncul di tanah lapangan."),
    ("02a_warga_takut_tepi_utara", 3.0, None,
     "Warga menunjuk sosok putih dan garis kapur baru."),
    ("02b_kaki_mundur_garis_kapur_cu", 2.5, None,
     "Tidak ada yang berani masuk malam-malam."),
    ("02c_anak_tidak_berani_main_bola", 2.5, None,
     "Sejak itu anak-anak tidak berani main bola lagi."),
    ("02d_bima_santai_warga_heran", 2.5, None,
     "Anehnya hanya Bima yang santai."),
    ("03a_bima_mengukur_langkah_sore", 3.0, None,
     "Setiap sore Bima mengukur lapangan pakai langkah."),
    ("03b_bima_dialog_menghitung", 2.5, "anak_bima",
     "Satu dua tiga"),
    ("03c_sinta_heran_menunjuk", 2.5, None,
     "Sinta heran menonton Bima menghitung langkah."),
    ("03d_bima_ukur_lanjut_papan", 2.5, None,
     "Bima mengukur sampai ujung lapangan."),
    ("04a_bima_pulang_peluk_karung", 3.0, None,
     "Bima pulang diam-diam membawa karung goni putih."),
    ("04b_wiryo_intai_balik_papan", 2.5, None,
     "Pak Wiryo mengintai dari balik papan lapangan bola."),
    ("04c_bima_menoleh_waspada", 3.0, None,
     "Bima menoleh waspada memeluk karungnya."),
    ("04d_wiryo_kaget_menunjuk_cu", 2.5, None,
     "Pak Wiryo kaget melihat karung itu."),
    ("05a_intai_balik_bangku_malam", 3.0, None,
     "Warga mengintai dari balik bangku penonton."),
    ("05b_sosok_melompat_makin_dekat", 3.0, None,
     "Jam dua belas sosok putih datang lagi melompat makin dekat."),
    ("05c_warga_jongkok_cahaya_berkedip", 2.5, None,
     "Warga jongkok ketakutan cahaya berkedip."),
    ("05d_senter_wiryo_menyala", 2.5, None,
     "Lalu senter Pak Wiryo menyala!"),
    ("06a_reveal_bima_dalam_karung", 3.0, None,
     "Ternyata sosok putih itu Bima sendiri dalam karung goni."),
    ("06b_wiryo_kaget_reveal", 2.5, None,
     "Pak Wiryo kaget melihat wajah Bima."),
    ("06c_tangan_pegang_tepi_karung_cu", 3.0, None,
     "Tangannya memegang tepi karung erat-erat sampai dada."),
    ("06d_bima_berhenti_wajah_jelas", 2.5, None,
     "Dari jauh terlihat seperti pocong melompat."),
    ("07a_bima_dialog_malu", 3.5, "anak_bima",
     "Saya malu Pak tahun lalu saya kalah lomba lompat karung."),
    ("07b_bima_dialog_latihan_malam", 3.5, "anak_bima",
     "Saya latihan tengah malam garis kapur itu start dan finish saya."),
    ("07c_wiryo_dialog_tidak_memalukan", 3.0, "wiryo",
     "Latihan itu tidak memalukan Nak."),
    ("07d_wiryo_dialog_berhenti_mencoba", 3.0, "wiryo",
     "Yang memalukan itu berhenti mencoba."),
    ("08a_latihan_bersama_pagi", 3.0, None,
     "Sejak pagi itu warga melatih Bima bersama."),
    ("08b_sari_sorak_sinta_ikut_lompat", 2.5, None,
     "Bu Sari menyoraki Sinta ikut melompat."),
    ("08c_darto_menghitung_finish", 2.5, None,
     "Pak Darto menghitung sampai finish."),
    ("08d_semua_tertawa_latihan", 2.5, None,
     "Lapangan ramai lagi warga tertawa."),
    ("09a_lomba_antar_gang_start", 2.5, None,
     "Hari lomba antar-gang tiba lapangan penuh lagi."),
    ("09b_lomba_bima_di_depan", 3.0, None,
     "Bima melompat melompat di depan peserta lain."),
    ("09c_bima_finish_garis_kapur", 3.0, None,
     "Bima sampai garis finish semua bersorak."),
    ("09d_bima_tertawa_tangan_tinggi", 2.5, None,
     "Bima tertawa tangannya terangkat tinggi."),
    ("10a_lapangan_kosong_bola_diam", 2.5, None,
     "Malam sesudah lomba lapangan kosong dan gelap."),
    ("10b_bola_menggelinding_sendiri", 3.0, None,
     "Bola di tengah lapangan menggelinding pelan ke gawang."),
    ("10c_beringin_pocong_kuntilanak_asli", 3.0, None,
     "Di bawah beringin pocong dan kuntilanak asli berdiri diam."),
    ("10d_beringin_gelap_penutup", 2.5, None,
     "Siapa yang menggelindingkan bola itu jam dua belas malam?"),
]

def _timeline():
    cand = os.path.join(BASE, "timeline.json")
    if os.path.exists(cand):
        tl = json.load(open(cand))
        return tl["shots"], tl["total_frame"], "timeline.json"
    shots, f = [], 0
    for sid, detik, aktor, teks in _DUMMY:
        n = int(round(detik * FPS))
        shots.append({"id": sid, "start_frame": f, "end_frame": f + n,
                      "frame_count": n, "dialog": aktor is not None,
                      "aktor": aktor or "narator", "teks_vo": teks})
        f += n
    return shots, f, "dummy-naskah"

SHOTS_TL, TOTAL, TL_SRC = _timeline()

def _envelope():
    for cand in (os.path.join(BASE, "qa", "envelope_lipsync.json"),
                 os.path.join(BASE, "envelope_lipsync.json")):
        if os.path.exists(cand):
            return json.load(open(cand)), cand
    return {}, "fallback-pola"
ENV, ENV_SRC = _envelope()

def amp(nama, frame, shot=None):
    """Envelope VO asli bila ada (format Ep7 {aktor:[[mulai,digit]]});
    fallback pola suku kata hanya pada shot dialog aktor itu.
    Narasi selalu 0 (mulut tertutup)."""
    for kunci in (nama, "AM_" + nama, nama.replace("anak_", ""),
                  "pak_" + nama):  # envelope asli: pak_wiryo
        for mulai, digit in ENV.get(kunci, ()):
            if mulai <= frame < mulai + len(digit):
                return int(digit[frame - mulai]) / 9.0
    if ENV:
        return 0.0
    if shot is not None and shot.get("dialog") \
            and shot.get("aktor") == nama:
        lokal = frame - shot["start_frame"]
        # pola suku kata: gerbang buka-tutup + amplitudo berdenyut
        gerbang = 1.0 if (lokal // 3) % 4 != 3 else 0.12
        return gerbang * (0.35 + 0.6 * abs(math.sin(lokal * 0.85)))
    return 0.0

# ---------- adegan ----------
def adegan01(sid, t, u, frame):
    malam(); tampil([bima, wiryo, sari]); hantu_tampil(); bola_taruh()
    if sid.startswith("01d"):  # pagi: garis kapur baru, warga menunjuk
        pagi()
        taruh(wiryo, -2.3, -52.7, hadap_deg(-2.3, -52.7, -3.5, -54.9))
        cek(wiryo, POSE_TUNJUK_KAGET, t, u)
        taruh(sari, -4.7, -52.8, hadap_deg(-4.7, -52.8, -3.5, -54.9))
        cek(sari, POSE_KAGET_HIJAB, t, u, fase=1.3)
        tampil([wiryo, sari])
        # QA final: posisi lama +-2,2m = di luar frame portrait
        bidik((-3.5, -46.4, 1.85), (-3.5, -54.6, 0.35), 27, 48, u)
        return
    # Bima dalam karung melompat tengah -> gawang barat (siluet pocong)
    lompat_karung(0, bima, (-2.4, -55.6), (-4.8, -55.6), u, t,
                  expr="senyum")
    if sid.startswith("01c"):  # dialog Wiryo berhadapan Sari
        taruh(wiryo, -1.15, -52.9,
              hadap_deg(-1.15, -52.9, -2.75, -52.9) - 28)
        bicara(wiryo, {"expr": "kaget", "badan_rot": (10, 0, -6),
                       "kepala_rot": (2, 34, 0),
                       "lengan_kanan_rot": (-72, -20, 0), "siku_kanan": -46,
                       "lengan_kiri_rot": (10, 28, 0), "siku_kiri": -40},
               t, u, amp("wiryo", frame, _SHOT[0]))
        taruh(sari, -2.75, -52.9,
              hadap_deg(-2.75, -52.9, -1.15, -52.9) + 28)
        cek(sari, dict(POSE_KAGET_HIJAB, kepala_rot=(-8, -30, 0)),
            t, u, fase=1.3)
        bidik((-1.95, -47.2, 1.70), (-2.0, -53.4, 0.85), 34, 52, u)
    elif sid.startswith("01b"):  # profil lompat menuju gawang
        taruh(wiryo, -1.4, -54.6, hadap_deg(-0.9, -54.6, -3.5, -54.9))
        cek(wiryo, POSE_TUNJUK_KAGET, t, u)
        taruh(sari, -5.6, -54.7, hadap_deg(-6.1, -54.7, -3.5, -54.9))
        cek(sari, POSE_KAGET_HIJAB, t, u, fase=1.3)
        bidik((-3.6, -62.6, 1.95), (-3.7, -54.8, 0.75), 27, 48, u)  # QA: warga tepi
    else:  # 01a hook still 01
        taruh(wiryo, -1.4, -54.6, hadap_deg(-0.9, -54.6, -3.5, -54.9))
        cek(wiryo, POSE_TUNJUK_KAGET, t, u)
        taruh(sari, -5.6, -54.7, hadap_deg(-6.1, -54.7, -3.5, -54.9))
        cek(sari, POSE_KAGET_HIJAB, t, u, fase=1.3)
        bidik((-3.4, -46.7, 2.05), (-3.5, -54.7, 0.78), 26, 46, u)
    lampu_adegan.data.energy *= _kedip(t, 0.13)

def adegan02(sid, t, u, frame):
    malam(); hantu_tampil(); bola_taruh()
    if sid.startswith("02e"):  # final: lapangan kosong, tak berani masuk
        tampil([])
        bola_taruh(-3.4, -53.6)
        bidik((-3.6, -46.8, 2.0), (-3.6, -55.0, 0.5), 30, 44, u)
        lampu_adegan.data.energy *= _kedip(t, 0.22)
        return
    if sid.startswith("02c"):  # anak tidak berani main bola
        tampil([sinta, bima, darto])
        bola_taruh(-3.4, -53.6)
        taruh(sinta, -4.6, -52.6, hadap_deg(-4.6, -52.6, -3.4, -53.6))
        cek(sinta, POSE_KAGET, t, u, fase=0.7)
        taruh(darto, -2.2, -52.4, hadap_deg(-2.2, -52.4, -3.4, -53.6))
        cek(darto, POSE_TUNJUK_KAGET, t, u, fase=2.1)
        taruh(bima, -5.9, -54.4, hadap_deg(-5.9, -54.4, -3.4, -53.6))
        cek(bima, POSE_DIAM_SENYUM, t, u, fase=3.4)
        bidik((-3.7, -46.6, 1.9), (-3.9, -53.9, 0.7), 26, 50, u)  # QA: cast tepi
        lampu_adegan.data.energy *= _kedip(t, 0.12)
        return
    if sid.startswith("02d"):  # Bima santai vs warga heran
        tampil([bima, wiryo, sari])
        taruh(bima, -4.3, -53.8, hadap_deg(-4.3, -53.8, -2.6, -52.6))
        cek(bima, dict(POSE_DIAM_SENYUM, badan_rot=(6, 0, 6),
                       kepala_rot=(-4, -18, 0)), t, u, fase=3.4)
        taruh(wiryo, -2.6, -52.6, hadap_deg(-2.6, -52.6, -4.3, -53.8))
        cek(wiryo, POSE_TUNJUK_KAGET, t, u)
        taruh(sari, -1.2, -53.4, hadap_deg(-1.2, -53.4, -4.3, -53.8))
        cek(sari, POSE_KAGET_HIJAB, t, u, fase=1.3)
        bidik((-3.1, -48.2, 1.7), (-3.2, -53.6, 0.8), 36, 50, u)
        lampu_adegan.data.energy *= _kedip(t, 0.12)
        return
    tampil([bima, wiryo, sari, darto])
    lompat_karung(0, bima, (-4.2, -55.6), (-6.2, -55.6), u, t)
    taruh(wiryo, 0.2, -49.3, hadap_deg(0.2, -49.3, -4.9, -55.6))
    cek(wiryo, POSE_TUNJUK_KAGET, t, u)
    taruh(sari, 1.8, -50.1, hadap_deg(1.8, -50.1, -4.9, -55.6))
    cek(sari, POSE_KAGET_HIJAB, t, u, fase=1.3)
    taruh(darto, -1.5, -49.0, hadap_deg(-1.5, -49.0, -4.9, -55.6))
    cek(darto, POSE_KAGET, t, u, fase=2.1)
    if sid.startswith("02b"):  # CU garis kapur + kaki mundur warga
        bidik((-3.2, -51.6, 1.15), (-2.6, -55.2, 0.25), 38, 50, u)
    else:  # 02a still 02
        bidik((-6.9, -58.6, 2.05), (0.4, -50.2, 0.85), 32, 50, u)
    lampu_adegan.data.energy *= _kedip(t, 0.12)

def adegan03(sid, t, u, frame):
    magrib(); tampil([bima, sinta]); hantu_tampil(); bola_taruh()
    pose_ukur = {"expr": "netral", "jalan_w": 1.0,
                 "badan_rot": (20, 0, 0), "kepala_rot": (30, 0, 0),
                 "lengan_kanan_rot": (-42, -14, 0), "siku_kanan": -18,
                 "lengan_kiri_rot": (-30, 20, 0), "siku_kiri": -30}
    # jalur ukur kontinu ke timur 03a->03b->03d
    jalur = {"03a": ((-6.4, -52.4), (-5.2, -52.4)),
             "03b": ((-5.2, -52.4), (-4.1, -52.4)),
             "03c": ((-4.6, -52.4), (-3.9, -52.4)),
             "03d": ((-4.1, -52.4), (-2.6, -52.4))}
    p0, p1 = jalur.get(sid[:3], jalur["03a"])
    x, y, rot = jalan(bima, p0, p1, u, t, pose_ukur)
    if sid.startswith("03b"):  # dialog menghitung, badan 3/4 kamera
        bima.rotation_euler.z += math.radians(25)
        d = G._parts(bima)
        d["kepala"].rotation_euler = (math.radians(14), 0,
                                      math.radians(18))
        G.set_lipsync(bima, amp("anak_bima", frame, _SHOT[0]))
    taruh(sinta, -3.4, -50.8, hadap_deg(-3.4, -50.8, x, y))
    cek(sinta, {"expr": "kaget", "badan_rot": (9, 0, -8),
                "kepala_rot": (-2, -10, 6),
                "lengan_kanan_rot": (-80, -10, 0), "siku_kanan": -14,
                "lengan_kiri_rot": (10, 26, 0), "siku_kiri": -50},
        t, u, fase=0.7)
    if sid.startswith("03b"):
        bidik((-4.4, -48.4, 1.45), (-4.6, -52.6, 0.6), 40, 52, u)
    elif sid.startswith("03c"):
        bidik((-2.2, -47.9, 1.6), (-4.2, -52.0, 0.7), 36, 52, u)
    elif sid.startswith("03d"):  # QA final: jalur ke timur, kamera ikut
        bidik((-3.3, -57.9, 1.95), (-3.5, -51.6, 0.68), 34, 50, u)
    else:  # 03a still 03
        bidik((-4.1, -57.9, 1.95), (-4.7, -51.6, 0.68), 34, 50, u)

def adegan04(sid, t, u, frame):
    magrib(); tampil([bima, wiryo]); hantu_tampil(); bola_taruh()
    pose_peluk = {"expr": "kaget", "jalan_w": 0.85,
                  "badan_rot": (13, 0, 10), "kepala_rot": (2, 38, 0),
                  "lengan_kiri_rot": (-72, 34, 0),
                  "lengan_kanan_rot": (-72, -34, 0),
                  "siku_kiri": -96, "siku_kanan": -96}
    jalur = {"04a": ((-2.3, -49.6), (-1.5, -47.9)),
             "04b": ((-1.5, -47.9), (-1.1, -46.9)),
             "04c": ((-1.1, -46.9), (-0.6, -45.6)),
             "04d": ((-0.6, -45.6), (-0.3, -44.8))}
    p0, p1 = jalur.get(sid[:3], jalur["04a"])
    x, y, rot = jalan(bima, p0, p1, u, t, pose_peluk)
    fx, fy = maju_vec(rot)
    bob = 0.03 * abs(math.sin(t * 2 * math.pi * 1.6))
    karung_set(0, x + fx * 0.30, y + fy * 0.30, rot, 0.30 + bob,
               skala=1.15, mode="lemas", miring_x=14)
    taruh(wiryo, 0.7, -47.6, hadap_deg(0.7, -47.6, x, y))
    cek(wiryo, {"expr": "kaget", "badan_rot": (16, 0, -10),
                "badan_loc": (0, 0, 0.48), "kepala_rot": (-6, -14, 0),
                "lengan_kanan_rot": (-88, -8, 0), "siku_kanan": -10,
                "lengan_kiri_rot": (12, 28, 0), "siku_kiri": -44,
                "lutut_kiri": 42, "lutut_kanan": 42}, t, u, fase=1.1)
    if sid.startswith("04b"):  # Wiryo intai balik papan utara
        bidik((2.6, -44.6, 1.8), (-0.2, -48.2, 0.8), 36, 52, u)
    elif sid.startswith("04d"):
        bidik((-0.7, -43.6, 1.6), (0.1, -47.6, 0.85), 40, 52, u)
    else:  # 04a/04c still 04
        bidik((-0.7, -42.4, 1.95), (-0.7, -48.3, 0.82), 28, 52, u)

def adegan05(sid, t, u, frame):
    malam(); tampil([bima, wiryo, darto, sari]); hantu_tampil()
    bola_taruh()
    # sosok putih melompat mendekat ke bangku selatan (kontinu)
    jalur = {"05a": ((-3.6, -53.2), (-3.6, -55.2)),
             "05b": ((-3.6, -55.2), (-3.6, -57.7)),
             "05c": ((-3.6, -57.7), (-3.55, -58.6)),
             "05d": ((-3.55, -58.6), (-3.5, -59.3))}
    p0, p1 = jalur.get(sid[:3], jalur["05a"])
    if sid.startswith("05a"):
        # final 05a: warga mengintai, sosok BELUM datang (chunk 11)
        tampil([wiryo, darto, sari])
    else:
        lompat_karung(0, bima, p0, p1, u, t)
    jongkok = {"badan_loc": (0, 0, 0.46), "lutut_kiri": 48,
               "lutut_kanan": 48}
    taruh(wiryo, -5.3, -61.4, hadap_deg(-5.3, -61.4, p1[0], p1[1]))
    cek(wiryo, dict(POSE_TUNJUK_KAGET, **jongkok), t, u)
    taruh(darto, -3.7, -61.6, hadap_deg(-3.7, -61.6, p1[0], p1[1]))
    cek(darto, dict(POSE_KAGET, **jongkok), t, u, fase=2.1)
    taruh(sari, -2.1, -61.3, hadap_deg(-2.1, -61.3, p1[0], p1[1]))
    cek(sari, dict(POSE_KAGET_HIJAB, **jongkok), t, u, fase=1.3)
    lampu_senter.location = (-3.4, -60.4, 1.35)
    if sid.startswith("05d"):  # senter menyala penuh
        lampu_senter.data.energy = 42
    elif sid.startswith("05c"):  # berkedip redup horor
        lampu_senter.data.energy = 13 * _kedip(t, 0.45)
    else:
        lampu_senter.data.energy = 8 * _kedip(t, 0.35)
    if sid.startswith("05b"):
        bidik((-9.6, -64.2, 2.2), (-3.6, -58.6, 0.8), 32, 46, u)
    elif sid.startswith("05d"):
        bidik((-6.2, -66.4, 2.4), (-3.6, -58.8, 0.80), 30, 50, u)  # QA: sosok segaris belakang Wiryo
    else:  # 05a/05c still 05 profil dari timur
        bidik((-9.9, -65.9, 2.25), (-3.1, -59.3, 0.80), 30, 46, u)
    lampu_adegan.data.energy *= _kedip(t, 0.18)

def adegan06(sid, t, u, frame):
    malam(); tampil([bima, wiryo]); hantu_tampil(); bola_taruh()
    if sid.startswith("06d"):  # berhenti dalam karung, Wiryo mendekat
        taruh(bima, -3.3, -54.7, hadap_deg(-3.3, -54.7, -0.8, -51.0),
              ALAS)
        cek(bima, dict(_pose_lompat("kaget", 14, 0.52, 58, 14)), t, u)
        karung_set(0, -3.3, -54.7, hadap_deg(-3.3, -54.7, -0.8, -51.0),
                   ALAS, jongkok=0.35, lompat=0.25, goyang_y=0.15)
        jalan(wiryo, (-5.7, -56.7), (-4.7, -55.9), u, t,
              dict(POSE_KAGET, jalan_w=0.8), fase=1.1)
        bidik((-0.8, -50.9, 1.60), (-3.45, -55.0, 0.92), 39, 50, u)
    else:
        lompat_karung(0, bima, (-4.3, -55.7), (-3.3, -54.7), u, t,
                      expr="kaget")
        taruh(wiryo, -5.7, -56.7, hadap_deg(-5.7, -56.7, -0.8, -51.0))
        cek(wiryo, POSE_KAGET, t, u, fase=1.1)
        if sid.startswith("06b"):
            bidik((-0.6, -52.0, 1.7), (-4.3, -55.5, 0.9), 36, 50, u)  # QA: wajah Wiryo kaget
        elif sid.startswith("06c"):  # CU tangan pegang tepi karung
            bidik((-1.5, -52.3, 1.35), (-3.6, -55.2, 0.75), 44, 54, u)
        else:  # 06a still 06 reveal dekat senter
            bidik((-0.8, -50.9, 1.60), (-3.45, -55.0, 0.92), 39, 50, u)
    lampu_senter.location = (-1.4, -51.8, 1.7)
    lampu_senter.data.energy = 42 * _kedip(t, 0.10)
    lampu_adegan.data.energy *= _kedip(t, 0.10)

def adegan07(sid, t, u, frame):
    malam(); tampil([bima, wiryo]); hantu_tampil(); bola_taruh()  # QA: dialog masih malam jam 12
    # dialog berhadapan profil still 07, kepala menoleh ke kamera
    taruh(bima, -4.05, -53.4,
          hadap_deg(-4.05, -53.4, -2.35, -53.4) + 28)
    taruh(wiryo, -2.35, -53.4,
          hadap_deg(-2.35, -53.4, -4.05, -53.4) - 28)
    pose_bima = {"expr": "senyum", "badan_rot": (11, 0, 4),
                 "kepala_rot": (7, -38, 0),
                 "lengan_kiri_rot": (-46, 26, 0),
                 "lengan_kanan_rot": (-58, -22, 0),
                 "siku_kiri": -64, "siku_kanan": -78}
    pose_wiryo = {"expr": "senyum", "badan_rot": (12, 0, -6),
                  "kepala_rot": (3, 38, 0),
                  "lengan_kanan_rot": (-64, -24, 0), "siku_kanan": -52,
                  "lengan_kiri_rot": (8, 24, 0), "siku_kiri": -38}
    if sid.startswith(("07a", "07b")):
        bicara(bima, pose_bima, t, u, amp("anak_bima", frame, _SHOT[0]))
        cek(wiryo, dict(pose_wiryo, expr="senyum"), t, u, fase=1.1,
            denyut=0.6)
    else:
        bicara(wiryo, pose_wiryo, t, u, amp("wiryo", frame, _SHOT[0]),
               fase=1.1)
        cek(bima, pose_bima, t, u, fase=0.4, denyut=0.6)
    karung_set(0, -3.2, -54.75, 204, ALAS, skala=1.25, mode="lemas")
    if sid.startswith(("07b", "07d")):
        bidik((-3.2, -48.8, 1.55), (-3.2, -53.8, 0.85), 37, 52, u)  # QA: kepala Wiryo tepi
    else:
        bidik((-3.2, -48.5, 1.45), (-3.2, -53.8, 0.85), 39, 52, u)

def adegan08(sid, t, u, frame):
    pagi(); tampil([bima, wiryo, sari, sinta, darto]); hantu_tampil()
    bola_taruh()
    lompat_karung(0, bima, (-5.4, -54.8), (-3.2, -54.8), u, t,
                  expr="tertawa")
    if sid.startswith("08b"):  # Sinta ikut lompat karung
        lompat_karung(1, sinta, (-5.9, -56.6), (-4.6, -56.6), u, t,
                      expr="tertawa", skala=0.95, fase=0.45)
    else:
        taruh(sinta, -5.2, -56.6, hadap_deg(-6.6, -56.5, -3.8, -60.6))
        cek(sinta, POSE_TAWA, t, u, fase=0.7)
    taruh(wiryo, -1.9, -52.8, hadap_deg(-1.5, -52.6, -3.8, -60.6))
    if sid.startswith("08c"):  # Darto menghitung, Wiryo menunjuk garis
        cek(wiryo, POSE_TUNJUK_SENYUM, t, u)
    else:
        cek(wiryo, {"expr": "senyum", "badan_rot": (12, 0, -10),
                    "kepala_rot": (-3, -12, 0),
                    "lengan_kanan_rot": (-96, -8, 0), "siku_kanan": -6,
                    "lengan_kiri_rot": (14, 30, 0), "siku_kiri": -44,
                    "kaki_kiri_rot": (16, 0, 0),
                    "kaki_kanan_rot": (-13, 0, 0),
                    "lutut_kiri": 24, "lutut_kanan": 10}, t, u)
    taruh(sari, -5.9, -52.9, hadap_deg(-6.4, -52.7, -3.8, -60.6))
    cek(sari, POSE_TAWA, t, u, fase=1.3)
    taruh(darto, -2.4, -56.7, hadap_deg(-1.2, -56.8, -3.8, -60.6))
    if sid.startswith("08c"):
        cek(darto, POSE_TUNJUK_SENYUM, t, u, fase=2.1)
    elif sid.startswith("08d"):
        cek(darto, POSE_SORAK, t, u, fase=2.1)
    else:
        cek(darto, POSE_TAWA, t, u, fase=2.1)
    if sid.startswith("08b"):
        bidik((-4.6, -62.6, 2.2), (-4.8, -55.2, 0.8), 34, 50, u)
    elif sid.startswith("08c"):
        bidik((-0.6, -61.4, 2.1), (-3.4, -55.4, 0.8), 34, 50, u)
    else:  # 08a/08d still 08 dari selatan
        bidik((-3.8, -61.9, 2.30), (-3.9, -53.9, 0.80), 28, 50, u)

def adegan09(sid, t, u, frame):
    pagi(); tampil([bima, sinta, darto, wiryo, sari]); hantu_tampil()
    bola_taruh(-14.8, -58.0)
    if sid.startswith("09d"):  # finis: Bima tertawa tangan tinggi
        taruh(bima, 2.6, -53.2, hadap_deg(2.6, -53.2, 6.5, -49.7))
        cek(bima, POSE_TAWA, t, u)  # QA: tertawa tangan ke atas
        karung_set(0, 2.1, -54.3, 200, ALAS, skala=1.2, mode="lemas")
        taruh(sinta, 0.6, -55.0, hadap_deg(0.6, -55.0, 6.5, -49.7))
        cek(sinta, POSE_TAWA, t, u, fase=0.7)
        karung_set(1, 0.6, -55.0, hadap_deg(0.6, -55.0, 9.0, -55.0),
                   ALAS, skala=0.95, jongkok=0.5, lompat=0.2)
        taruh(darto, 0.3, -56.8, hadap_deg(0.3, -56.8, 6.5, -49.7))
        cek(darto, POSE_TAWA, t, u, fase=2.1)
        karung_set(2, 0.3, -56.8, hadap_deg(0.3, -56.8, 9.0, -56.8),
                   ALAS, skala=1.38, jongkok=0.5, lompat=0.2)
    elif sid.startswith("09a"):  # start: jongkok antisipasi di garis
        for idx, root, pos, skala in (
                (0, bima, (-1.2, -53.2), 1.0),
                (1, sinta, (-1.2, -55.0), 0.95),
                (2, darto, (-1.2, -56.8), 1.38)):
            rot = hadap_deg(pos[0], pos[1], 9.0, pos[1])
            taruh(root, pos[0], pos[1], rot, ALAS)
            cek(root, _pose_lompat("senyum", 24, 0.46, 80, 18), t, u,
                fase=idx * 0.9, denyut=0.5)
            karung_set(idx, pos[0], pos[1], rot, ALAS, skala=skala,
                       jongkok=0.85, lompat=0.1, goyang_y=0.1)
    else:  # 09b lomba / 09c Bima finis di depan (still 09)
        lompat_karung(0, bima, (-0.4, -53.2), (2.6, -53.2), u, t,
                      expr="tertawa")
        lompat_karung(1, sinta, (-0.8, -55.0), (0.6, -55.0), u, t,
                      skala=0.95, fase=0.45)
        lompat_karung(2, darto, (-0.9, -56.8), (0.3, -56.8), u, t,
                      skala=1.38, fase=0.7)
    taruh(wiryo, -2.7, -57.9, hadap_deg(-2.7, -57.9, 6.5, -49.7))
    cek(wiryo, POSE_TAWA if not sid.startswith("09c") else POSE_SORAK,
        t, u, fase=1.1)
    taruh(sari, -1.0, -58.5, hadap_deg(-1.0, -58.5, 6.5, -49.7))
    cek(sari, POSE_TAWA if not sid.startswith("09c") else POSE_SORAK,
        t, u, fase=1.3)
    if sid.startswith("09a"):
        bidik((3.4, -48.9, 2.2), (-1.6, -55.0, 0.8), 34, 50, u)
    elif sid.startswith("09d"):
        bidik((6.8, -48.6, 2.2), (1.2, -54.4, 0.85), 36, 50, u)
    elif sid.startswith("09c"):  # final 09a lomba penuh, rapat
        bidik((5.8, -50.2, 2.3), (0.1, -55.3, 0.80), 37, 50, u)
    else:  # 09b still 09
        bidik((6.5, -49.7, 2.35), (0.1, -55.3, 0.80), 32, 50, u)

def adegan10(sid, t, u, frame):
    malam(); tampil([])
    if sid.startswith(("10a", "10b", "10e")):
        # bola tengah lapangan menggelinding sendiri ke gawang timur
        hantu_tampil()
        if sid.startswith("10a"):
            bola_taruh(-3.0, -54.0)
            bidik((0.9, -48.1, 1.85), (-3.4, -55.6, 0.6), 34, 44, u)
        elif sid.startswith("10e"):
            # final 10d: bola berhenti di gawang gelap (sesudah cut
            # beringin 10c), lampu makin redup berkedip
            bola_taruh(6.9, -54.0, putar_y=-9.9 / 0.16)
            bidik((3.2, -49.6, 1.5), (7.2, -54.2, 0.55), 36, 40, u)
            lampu_adegan.data.energy *= (1 - 0.45 * u)
        else:
            x = -3.0 + 7.5 * (u * u * (3 - 2 * u))  # pelan lalu jalan
            bola_taruh(x, -54.0, putar_y=-(x + 3.0) / 0.16)
            bidik((x + 1.8, -49.8, 1.6), (x, -54.3, 0.50), 38, 44, u)  # QA: kamera ikuti bola persis
        lampu_adegan.data.energy *= _kedip(t, 0.20)
        return
    # CUT ke beringin asli seperti penutup Ep7: pocong+kuntilanak
    # asli berdiri diam menatap desa
    bola_taruh()
    hantu_tampil(pocong_on=True, kunti_on=True)
    taruh(pocong, -4.90, -4.90, hadap_deg(-4.90, -4.90, 0.2, -11.6), 0.02)
    pocong.scale = (1.28, 1.28, 1.28)
    G.gerak_pocong(pocong, t * 0.35)
    pocong.location.z = 0.02 + 0.03 * abs(math.sin(t * math.pi * 0.5))
    taruh(kunti, -2.35, -5.05, hadap_deg(-2.70, -4.60, 0.2, -11.6),
          0.38 + 0.05 * math.sin(t * 1.4))
    kunti.scale = (1.16, 1.16, 1.16)
    G.gerak_kuntilanak(kunti, t)
    lampu_hantu.location = (-4.0, -6.2, 2.0)
    lampu_hantu.data.energy = 34
    if sid.startswith("10d"):  # makin gelap penutup
        lampu_hantu.data.energy = 34 * (1 - 0.75 * u)
        bidik((0.35, -10.1, 1.9), (-4.2, -2.9, 1.4), 36, 34, u)
    else:
        bidik((0.20, -11.60, 2.10), (-4.30, -2.80, 1.40), 32, 42, u)
    lampu_adegan.data.energy *= _kedip(t, 0.12)

# --- peta shot timeline FINAL -> cabang visual dummy ---
# Timeline final 26 Des (40 shot) membagi adegan beda dari dummy
# naskah 25 Des yang jadi cabang adegan01..10. Tanpa peta ini
# visual salah shot (01c final lompat-ke-gawang terbaca dialog,
# 07c-07e Bima bicara terbaca Wiryo, 10d final bola-di-gawang
# terbaca beringin). Shot tak terdaftar = cabang se-prefix.
PETA_VISUAL = {
    "01c": "01b",  # lompat ke gawang = profil lompat
    "02b": "01c",  # dialog Wiryo pocong
    "02c": "01d",  # garis kapur pagi
    "02d": "02b",  # CU garis kapur
    "02f": "02c",  # anak tidak main bola
    "03c": "03d",  # hitung satu dua = ukur lanjut
    "07c": "07a", "07d": "07b", "07e": "07a",  # Bima bicara
    "07f": "07c",  # Wiryo tersenyum (narasi, mulut tertutup)
    "07g": "07c", "07h": "07d",  # Wiryo bicara
    "09a": "09c",  # lomba lapangan penuh bersorak
    "09b": "09a",  # masuk karung napas = start jongkok
    "09c": "09b",  # lompat sampai finish
    "09e": "08d",  # lapangan paling ramai wide pagi
    "10d": "10e",  # bola berhenti di gawang gelap
}
_SHOT = [None]
def siapkan(frame):
    f0 = frame - 1
    shot = None
    for s in SHOTS_TL:
        if s["start_frame"] <= f0 < s["end_frame"]:
            shot = s; break
    if shot is None:
        shot = SHOTS_TL[-1]
    _SHOT[0] = shot
    t = f0 / FPS
    u = (f0 - shot["start_frame"]) / max(1, shot["frame_count"] - 1)
    sid = PETA_VISUAL.get(shot["id"][:3], shot["id"])
    kind = sid[:2]
    karung_reset()
    fn = {"01": adegan01, "02": adegan02, "03": adegan03,
          "04": adegan04, "05": adegan05, "06": adegan06,
          "07": adegan07, "08": adegan08, "09": adegan09,
          "10": adegan10}.get(kind)
    if fn is None:
        raise RuntimeError("adegan tidak dikenal: " + sid)
    fn(sid, t, u, f0)
    if not shot.get("dialog"):
        for r in SEMUA_AM:  # narasi mulut tertutup
            try:
                G.set_lipsync(r, 0.0)
            except Exception:
                pass
    bpy.context.view_layer.update()
    return shot

def render_range(f0, f1, outdir, samples=16, lebar=720):
    os.makedirs(outdir, exist_ok=True)
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    scene.render.image_settings.file_format = 'PNG'
    for f in range(f0, f1 + 1):
        shot = siapkan(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, shot["id"], "TL", TL_SRC, "ENV", ENV_SRC,
              flush=True)

def audit():
    masalah_total = []
    at = None
    if AT and os.environ.get("AUDIT_ANTI", "1") != "0":
        at = AT.AntiTembus(abaikan=("HE8_", "HE7_", "HE6_", "HE_",
                                    "HE2_", "HE3_", "HE4_", "HE5_",
                                    "KJ3_"))
        for root, rad in ((wiryo, 0.40), (sari, 0.40), (darto, 0.40),
                          (bima, 0.29), (sinta, 0.28)):
            at.daftar(root, radius=rad, tinggi=1.65, nama=root.name)
        if pocong:
            at.daftar(pocong, radius=0.36, tinggi=1.7, nama="HANTU_pocong")
        if kunti:
            at.daftar(kunti, radius=0.36, tinggi=1.7,
                      nama="HANTU_kuntilanak")
    langkah = max(1, int(os.environ.get("AUDIT_STEP", "1")))
    diam = 0; prev = None; siku_maks = 0.0
    lip = {}; lip_narasi = 0
    karung_z_min = 99.0; karung_z_maks = 0.0; karung_menapak = 0
    karung_tampil_n = 0; bola_x_min = 99.0; bola_x_maks = -99.0
    for f in range(1, TOTAL + 1, langkah):
        shot = siapkan(f)
        for nama in AKTOR_MAP:
            if amp(nama, f - 1, shot) > 0:
                lip[nama] = lip.get(nama, 0) + 1
                if not shot.get("dialog"):
                    lip_narasi += 1
        kunci_bagian = []
        for r in SEMUA_AM:
            if r.hide_render:
                continue
            d = G._parts(r)
            for k in ("siku_kiri", "siku_kanan"):
                if k in d:
                    siku_maks = max(
                        siku_maks,
                        abs(math.degrees(d[k].rotation_euler.x)))
            kunci_bagian.append(
                (r.name, tuple(round(v, 3) for v in r.location),
                 tuple(round(v, 3) for v in d["badan"].rotation_euler),
                 tuple(round(v, 3) for v in d["kepala"].rotation_euler)))
        kunci = tuple(kunci_bagian)
        if kunci == prev:
            diam += 1
        prev = kunci
        for k in KARUNG:
            if not k.hide_render:
                karung_tampil_n += 1
                karung_z_min = min(karung_z_min, k.location.z)
                karung_z_maks = max(karung_z_maks, k.location.z)
                if k.location.z <= ALAS + 0.001:
                    karung_menapak += 1
        if bola and shot["id"].startswith("10b"):
            bola_x_min = min(bola_x_min, bola.location.x)
            bola_x_maks = max(bola_x_maks, bola.location.x)
        if at and f % 24 == 1:
            m = at.audit()
            if m:
                masalah_total.append((f, shot["id"], m[:3]))
        if f % 240 < langkah:
            print("AUDIT_PROGRESS", f, "/", TOTAL, flush=True)
    gigi = [o.name for o in bpy.data.objects
            if o.name.split('.')[0] == "gigi" and not o.hide_render]
    blush = [o.name for o in bpy.data.objects
             if "blush" in o.name.lower() and not o.hide_render]
    print(f"AUDIT total={TOTAL} step={langkah} shot={len(SHOTS_TL)} "
          f"timeline={TL_SRC} "
          f"diam={diam} siku_maks={siku_maks:.1f} lip={lip} "
          f"lip_narasi={lip_narasi} gigi_tampil={len(gigi)} "
          f"blush_tampil={len(blush)} hijab={HIJAB_N} "
          f"envelope={ENV_SRC}", flush=True)
    print(f"AUDIT_KARUNG tampil_frame={karung_tampil_n} "
          f"z_min={karung_z_min:.3f} z_maks={karung_z_maks:.3f} "
          f"menapak_frame={karung_menapak} alas={ALAS}", flush=True)
    if bola_x_maks > bola_x_min:
        print(f"AUDIT_BOLA10B x {bola_x_min:.2f}..{bola_x_maks:.2f} "
              f"jarak={bola_x_maks - bola_x_min:.2f}m", flush=True)
    else:
        print("AUDIT_BOLA10B tidak ada sampel 10b", flush=True)
    print("AUDIT_ANTI_TEMBUS_SAMPEL", masalah_total[:10], flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "render":
    render_range(int(args[1]), int(args[2]), args[3],
                 int(args[4]) if len(args) > 4 else 16,
                 int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "qa":
    out, samples, lebar = args[1], int(args[2]), int(args[3])
    if os.environ.get("QA_ENGINE") == "WORKBENCH":
        # QA geometri/framing massal cepat; render final tetap Cycles
        scene.render.engine = 'BLENDER_WORKBENCH'
        sh = scene.display.shading
        sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'
        sh.show_cavity = True
        scene.render.use_persistent_data = True
        # pohon 316rb poli x banyak = biang lambat QA; latar saja,
        # anti-tembus tetap diaudit, Cycles subset pohon utuh
        for _o in bpy.data.objects:
            if _o.name.startswith(("pohon_", "batu_scan")):
                _o.hide_render = True
    os.makedirs(out, exist_ok=True)
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    for a in args[4:]:
        f = int(a); shot = siapkan(f)
        scene.render.filepath = os.path.join(out, f"qa{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("QA", f, shot["id"], flush=True)
elif args and args[0] == "audit":
    audit()
elif args and args[0] == "total":
    print("TOTAL", TOTAL, "SHOT", len(SHOTS_TL), "TIMELINE", TL_SRC,
          "ENVELOPE", ENV_SRC)
else:
    print("TOTAL", TOTAL, "SHOT", len(SHOTS_TL), "TIMELINE", TL_SRC)
