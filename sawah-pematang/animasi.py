#!/usr/bin/env python3
"""Kenapa Pak Rahmat Selalu Berhenti di Tengah Pematang Sawah?
Animasi penuh dari desa_gaya_asalmula.blend (casting langsung dunia desa).
Hidup: air saluran MENGALIR (tekstur arus bergerak + garis busa hanyut)
dan BERIAK (cincin membesar dari ikan/batu, kilau bergerak), padi
bergoyang angin sepoi-sepoi tidak seragam, rumput/daun bergoyang, awan
jalan, burung lewat mengepak, kunang-kunang senja, daun jatuh berputar,
ikan berenang melawan arus lalu berputar dan hilang di bawah pematang,
karakter berjalan melangkah bergantian + gestur ekspresif mengikuti narasi.
Mode:
  blender -b <blend> --python animasi.py -- slim
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- total
Env SAWAH_BLEND tidak perlu: blend dibuka lewat argumen -b blender.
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
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 3
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

# ---------- cahaya sore hangat (sama still yang disetujui) ----------
w = scene.world; w.use_nodes = True
bg = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND']
if bg:
    bg[0].inputs[0].default_value = (0.42, 0.34, 0.62, 1)
    bg[0].inputs[1].default_value = 0.55
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        o.data.energy = 3.1; o.data.color = (1.0, 0.72, 0.45)
        o.data.angle = math.radians(5)
        o.rotation_euler = Vector((0.82, -0.18, -0.42)).normalized().to_track_quat("-Z", "Y").to_euler()

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam

# ---------- air mengalir: material arus bergerak ----------
def material_air_mengalir():
    """Ganti AM_AirHijauKeruh jadi air berarus: pita noise memanjang
    searah saluran (Y) yang digeser tiap frame (mapping), kilau voronoi
    ikut bergerak, riak halus dari bump noise. Arus ke selatan (-Y)."""
    m = bpy.data.materials.get("AM_AirHijauKeruh")
    if not m:
        return None
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (380, 0)
    bs.inputs["Roughness"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "ArusMapping"
    mp.location = (-720, 0)
    # skala: rapat melintang (X), memanjang searah arus (Y)
    mp.inputs["Scale"].default_value = (1.5, 0.32, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 120)
    noise.inputs["Scale"].default_value = 2.0
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.75
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-220, 120)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.14, 0.42, 0.42, 1)   # teal dalam
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.27, 0.60, 0.57, 1)   # hijau keruh terang
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.location = (-480, -180)
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs["Scale"].default_value = 7.0
    ramp2 = nt.nodes.new("ShaderNodeValToRGB"); ramp2.location = (-220, -180)
    ramp2.color_ramp.elements[0].position = 0.0
    ramp2.color_ramp.elements[0].color = (0.85, 0.97, 0.94, 1)  # kilau tepi sel
    ramp2.color_ramp.elements[1].position = 0.16
    ramp2.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.location = (60, 60)
    mix.blend_type = 'ADD'; mix.inputs[0].default_value = 0.14
    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (120, -220)
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.06
    L = nt.links.new
    L(tc.outputs["Object"], mp.inputs["Vector"])
    L(mp.outputs["Vector"], noise.inputs["Vector"])
    L(mp.outputs["Vector"], vor.inputs["Vector"])
    L(noise.outputs["Fac"], ramp.inputs["Fac"])
    L(vor.outputs["Distance"], ramp2.inputs["Fac"])
    L(ramp.outputs["Color"], mix.inputs[1])
    L(ramp2.outputs["Color"], mix.inputs[2])
    L(mix.outputs["Color"], bs.inputs["Base Color"])
    L(noise.outputs["Fac"], bump.inputs["Height"])
    L(bump.outputs["Normal"], bs.inputs["Normal"])
    L(bs.outputs["BSDF"], out.inputs["Surface"])
    return mp

ARUS = material_air_mengalir()

# ---------- garis busa hanyut di saluran (arus terlihat mata) ----------
def mat_simple(nama, warna, rough=0.4, emit=0.0):
    m = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    m.use_nodes = True
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Base Color"].default_value = (*warna, 1)
    bs.inputs["Roughness"].default_value = rough
    if emit:
        bs.inputs["Emission Color"].default_value = (*warna, 1)
        bs.inputs["Emission Strength"].default_value = emit
    return m

BUSA = []
rng = random.Random(11)
m_busa = mat_simple("AM_BusaArus", (0.62, 0.85, 0.83), 0.25, 0.03)
for i in range(18):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6,
        location=(-10.0 + rng.uniform(-0.55, 0.55), rng.uniform(-8, 16), 0.085))
    o = bpy.context.object; o.name = f"busa_arus_{i:02d}"
    o.scale = (rng.uniform(0.005, 0.011), rng.uniform(0.028, 0.065), 0.004)
    o.data.materials.append(m_busa)
    BUSA.append((o, o.location.x, o.location.y, rng.uniform(0.28, 0.48)))

# ---------- awan jalan ----------
AWAN = []
m_awan = mat_simple("AM_AwanSore", (0.98, 0.92, 0.88), 1.0, 0.12)
for i in range(6):
    root = bpy.data.objects.new(f"awan_{i}", None)
    scene.collection.objects.link(root)
    root.location = (-34 + i * 13, 42 + (i % 3) * 10, 24 + (i % 2) * 4)
    for j in range(4):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8,
            location=(j * 1.5 - 2.2, rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.3)))
        o = bpy.context.object; o.name = f"awan_gumpal_{i}_{j}"
        o.scale = (1.7, 1.0, 0.55); o.data.materials.append(m_awan)
        o.parent = root
        o.location = (j * 1.5 - 2.2, rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.3))
    AWAN.append((root, root.location.x))

# ---------- daun jatuh berputar dekat pematang ----------
DAUN = []
m_daun = mat_simple("AM_DaunJatuh", (0.30, 0.55, 0.18), 0.8)
for i in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5,
        location=(-11, 3, 2))
    o = bpy.context.object; o.name = f"daun_jatuh_{i}"
    o.scale = (0.035, 0.01, 0.05); o.data.materials.append(m_daun)
    DAUN.append(o)

# ---------- padi bergoyang: rumpun dekat lokasi cerita ----------
PADI = []
for o in bpy.data.objects:
    if o.name.startswith("padi") and o.type == 'MESH':
        x, y = o.matrix_world.translation.x, o.matrix_world.translation.y
        if -24 < x < -7 and -12 < y < 18:
            PADI.append((o, tuple(o.rotation_euler), x, y))
print("PADI_GOyang", len(PADI), flush=True)

# kunang + burung: posisi dasar anak
KUNANG = []
kr = bpy.data.objects.get("kunang_senja_sawah")
if kr:
    KUNANG = [(o, tuple(o.location), tuple(o.scale)) for o in kr.children]
BURUNG = bpy.data.objects.get("burung_sore_sawah")
SAYAP = [o for o in bpy.data.objects if o.name.startswith("burung_sayap")]
SAYAP_BASE = [(o, tuple(o.rotation_euler)) for o in SAYAP]
BERINGIN_KANOPI = bpy.data.objects.get("beringin_kanopi_am")

ikan = bpy.data.objects["ikan_kecil_saluran"]
riak = bpy.data.objects["riak_saluran"]
RIAK_CINCIN = list(riak.children)

# ---------- aktor & pose (dari still yang disetujui) ----------
def root(n):
    return bpy.data.objects["AM_" + n]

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

def hanya(aktor):
    for c in G.CHARACTERS:
        if bpy.data.objects.get("AM_" + c["nama"]):
            tampil(root(c["nama"]), c["nama"] in aktor)

def aset(ikan_on=False, burung=False, kunang=False):
    for nama, on in (("ikan_kecil_saluran", ikan_on), ("riak_saluran", ikan_on),
                     ("burung_sore_sawah", burung), ("kunang_senja_sawah", kunang)):
        r = bpy.data.objects[nama]
        for o in [r] + list(r.children_recursive):
            o.hide_render = not on

def taruh(r, x, y, rotz_deg, z=0.10):
    r.location = (x, y, z); r.rotation_euler = (0, 0, math.radians(rotz_deg))

def pose_diam(r):
    G.pose_berdiri(r); d = G._parts(r); G.set_expr(r, "netral")
    d["kepala"].rotation_euler = (math.radians(16), 0, 0)
    d["lengan_kiri"].rotation_euler = (math.radians(38), 0, math.radians(10))
    d["lengan_kanan"].rotation_euler = (math.radians(38), 0, math.radians(-10))

def pose_bingung(r):
    G.pose_berdiri(r); d = G._parts(r); G.set_expr(r, "kaget")
    d["kepala"].rotation_euler = (0, 0, math.radians(10))
    d["lengan_kanan"].location = (0.30, -0.10, 0.44)
    d["lengan_kanan"].rotation_euler = (math.radians(-165), math.radians(-38), 0)
    d["lengan_kiri"].rotation_euler = (0, 0, math.radians(22))

def pose_bertanya(r):
    G.pose_berdiri(r); d = G._parts(r); G.set_expr(r, "kaget")
    d["kepala"].rotation_euler = (math.radians(-12), 0, math.radians(-8))
    d["lengan_kanan"].location = (0.30, -0.12, 0.42)
    d["lengan_kanan"].rotation_euler = (math.radians(-150), math.radians(-18), 0)
    d["lengan_kiri"].rotation_euler = (math.radians(-20), 0, math.radians(18))

def pose_menunjuk(r):
    G.pose_berdiri(r); d = G._parts(r); G.set_expr(r, "senyum")
    d["kepala"].rotation_euler = (math.radians(20), 0, 0)
    d["lengan_kanan"].location = (0.28, -0.10, 0.40)
    d["lengan_kanan"].rotation_euler = (math.radians(-72), math.radians(-6), 0)
    d["lengan_kiri"].rotation_euler = (math.radians(30), 0, math.radians(10))

def pose_melambai(r):
    G.pose_berdiri(r); d = G._parts(r); G.set_expr(r, "senyum")
    d["lengan_kanan"].location = (0.30, -0.06, 0.42)
    d["lengan_kanan"].rotation_euler = (math.radians(-14), math.radians(-140), 0)
    d["kepala"].rotation_euler = (0, 0, math.radians(-6))

RAHMAT = (-11.2, 3.55); JOKO = (-11.2, 2.62)

# ---------- shot list: (nama, jenis, setup, kamera loc/target/lens) ----------
# jenis animasi karakter/ikan: jalan, diam, sari, joko_tanya, tunjuk,
# ikan_muncul, ikan_putar, berdua, pulang, penutup, sawah_atas, saluran_cu
SHOTS = []
def shot(nama, jenis, setup, loc, target, lens=42):
    SHOTS.append((nama, jenis, setup, loc, target, lens))

def s_jalan_awal():
    hanya({"rahmat"}); aset(burung=True)
    taruh(root("rahmat"), -11.2, 7.6, 0)
def s_sawah_atas():
    hanya({"rahmat"}); aset(burung=True)
    taruh(root("rahmat"), -11.2, 6.4, 0)
def s_padi_cu():
    hanya({"rahmat"}); aset()
    taruh(root("rahmat"), -11.2, 5.2, 0)
def s_berhenti():
    hanya({"rahmat"}); aset(kunang=True)
    taruh(root("rahmat"), *RAHMAT, 90); pose_diam(root("rahmat"))
def s_saluran_cu():
    hanya({"rahmat"}); aset(kunang=True)
    taruh(root("rahmat"), *RAHMAT, 90); pose_diam(root("rahmat"))
def s_sari():
    hanya({"rahmat", "sari"}); aset()
    taruh(root("rahmat"), *RAHMAT, 90); pose_diam(root("rahmat"))
    s = root("sari"); taruh(s, -13.15, 0.1, 100, z=0.0); pose_bingung(s)
def s_sari_cu():
    hanya({"sari"}); aset()
    s = root("sari"); taruh(s, -13.15, 0.1, 55, z=0.0); pose_bingung(s)
def s_joko_datang():
    hanya({"rahmat", "joko"}); aset()
    taruh(root("rahmat"), *RAHMAT, 90); pose_diam(root("rahmat"))
    taruh(root("joko"), -11.2, 0.9, 180)
def s_joko_tanya():
    hanya({"rahmat", "joko"}); aset()
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_diam(r)
    G._parts(r)["kepala"].rotation_euler = (math.radians(6), 0, math.radians(-42))
    j = root("joko"); taruh(j, -11.2, 2.15, 145); pose_bertanya(j)
def s_tunjuk():
    hanya({"rahmat", "joko"}); aset(ikan_on=True)
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_menunjuk(r)
    j = root("joko"); taruh(j, *JOKO, 90); pose_diam(j)
def s_ikan():
    hanya(set()); aset(ikan_on=True)
def s_ikan_joko():
    hanya({"rahmat", "joko"}); aset(ikan_on=True, kunang=True)
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_menunjuk(r)
    j = root("joko"); taruh(j, *JOKO, 90); pose_bertanya(j)
def s_berdua():
    hanya({"rahmat", "joko"}); aset(ikan_on=True, burung=True, kunang=True)
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_diam(r)
    j = root("joko"); taruh(j, *JOKO, 90); pose_diam(j); G.set_expr(j, "senyum")
def s_ikan_putar():
    hanya({"rahmat", "joko"}); aset(ikan_on=True, kunang=True)
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_menunjuk(r)
    j = root("joko"); taruh(j, *JOKO, 90); pose_bertanya(j)
def s_pulang():
    hanya({"rahmat", "joko"}); aset(kunang=True)
    taruh(root("rahmat"), -11.2, 3.3, 0)
    j = root("joko"); taruh(j, -11.2, 3.9, 0); pose_melambai(j)
def s_penutup():
    hanya({"rahmat", "joko"}); aset(burung=True, kunang=True)
    r = root("rahmat"); taruh(r, -11.02, 3.55, 90); pose_diam(r)
    j = root("joko"); taruh(j, -11.42, 2.62, 90); pose_diam(j)

# chunk 01: sawah/pematang/padi/air disebut -> zoom out sawah, jalan, padi CU
shot("01a_sawah_atas", "jalan", s_sawah_atas, (-4.5, -6.5, 9.5), (-16, 6, 0), 34)
shot("01b_rahmat_jalan", "jalan", s_jalan_awal, (-7.1, 1.1, 2.35), (-11.7, 6.6, 0.7), 40)
shot("01c_padi_air", "jalan", s_padi_cu, (-8.6, 2.2, 1.5), (-12.6, 5.6, 0.5), 44)
# chunk 02: berhenti, pematang CU, saluran CU beriak
shot("02a_berhenti", "diam", s_berhenti, (-6.9, 1.3, 2.0), (-11.3, 3.65, 0.85), 42)
shot("02b_saluran_riak", "saluran_cu", s_saluran_cu, (-8.7, 0.9, 1.25), (-10.2, 3.6, 0.05), 46)
shot("02c_diam_dekat", "diam", s_berhenti, (-8.9, 5.6, 1.7), (-11.2, 3.55, 0.9), 44)
# chunk 03: Sari heran
shot("03a_sari_jauh", "sari", s_sari, (-14.5, -3.6, 2.45), (-10.8, 3.55, 0.8), 38)
shot("03b_sari_cu", "sari", s_sari_cu, (-15.6, -1.7, 1.55), (-13.15, 0.1, 0.85), 44)
shot("03c_rahmat_diam", "diam", s_berhenti, (-7.4, 6.3, 2.1), (-11.2, 3.55, 0.85), 42)
# chunk 04: Joko datang + bertanya
shot("04a_joko_datang", "joko_jalan", s_joko_datang, (-7.6, -0.6, 2.0), (-11.2, 2.4, 0.8), 42)
shot("04b_joko_tanya", "joko_tanya", s_joko_tanya, (-7.3, 0.4, 1.95), (-11.2, 3.2, 0.85), 42)
# chunk 05-06: menunjuk batu/saluran, dialog Rahmat
shot("05a_tunjuk", "tunjuk", s_tunjuk, (-7.9, 1.7, 1.75), (-10.8, 3.55, 0.55), 44)
shot("05b_batu_cu", "ikan_tunggu", s_ikan, (-8.8, 1.65, 1.35), (-10.3, 3.35, 0.08), 46)
shot("06a_rahmat_bicara", "tunjuk", s_tunjuk, (-9.0, 5.9, 1.6), (-11.2, 3.4, 0.85), 44)
# chunk 07: ikan muncul melawan arus berputar hilang
shot("07a_ikan_muncul", "ikan_muncul", s_ikan, (-8.8, 1.65, 1.35), (-10.3, 3.35, 0.08), 46)
shot("07b_ikan_orbit", "ikan_orbit", s_ikan, (-8.4, 5.4, 1.5), (-10.25, 3.25, 0.08), 46)
shot("07c_ikan_hilang", "ikan_hilang", s_ikan_joko, (-7.9, 0.7, 2.2), (-10.8, 3.35, 0.45), 42)
# chunk 08: Joko kaget bertanya
shot("08a_joko_kaget", "joko_tanya", s_joko_tanya, (-8.6, 0.9, 1.5), (-11.2, 2.5, 0.8), 46)
# chunk 09-10: Rahmat bercerita, sawah + air bersih
shot("09a_rahmat_cerita", "tunjuk", s_tunjuk, (-7.9, 1.7, 1.75), (-10.8, 3.55, 0.55), 44)
# kamera lama (-6,-3,5.5) di dalam kanopi beringin (-4,-2, r~5.5, z s.d. 7.5)
# -> hitam; pindah ke selatan kanopi, pan naik melewati atas kanopi
shot("09b_sawah_muda", "sawah_pan", s_sawah_atas, (-11.0, -9.0, 6.5), (-19, 6, 0), 36)
shot("09c_rahmat_senyum", "tunjuk", s_tunjuk, (-9.0, 5.9, 1.6), (-11.2, 3.4, 0.85), 44)
shot("10a_air_bersih", "ikan_tunggu", s_ikan, (-8.8, 1.65, 1.35), (-10.3, 3.35, 0.08), 46)
shot("10b_berdua_senyum", "berdua", s_berdua, (-6.6, 1.15, 2.05), (-11.1, 3.2, 0.8), 42)
# chunk 11: berdua menunggu, air mengalir beriak
shot("11a_berdua", "berdua", s_berdua, (-6.6, 1.15, 2.05), (-11.1, 3.2, 0.8), 42)
shot("11b_air_riak_cu", "ikan_tunggu", s_ikan, (-9.1, 5.2, 1.2), (-10.25, 3.25, 0.05), 48)
shot("11c_berdua_sisi", "berdua", s_berdua, (-14.8, 0.6, 2.0), (-11.0, 3.2, 0.8), 42)
# chunk 12: ikan lagi berputar riak, Rahmat senyum pulang
shot("12a_ikan_putar", "ikan_putar", s_ikan_putar, (-7.9, 0.7, 2.2), (-10.8, 3.35, 0.45), 42)
shot("12b_pulang", "pulang", s_pulang, (-14.6, 0.0, 2.1), (-11.1, 3.05, 0.8), 42)
shot("12c_joko_lambai", "pulang", s_pulang, (-8.2, 0.8, 1.7), (-11.2, 3.2, 0.8), 44)
# chunk 13-14: penutup
shot("13a_dua_sosok", "penutup", s_penutup, (-8.4, -7.8, 4.4), (-12.8, 4.2, 0.4), 34)
shot("13b_warga_lewat", "berdua", s_berdua, (-6.6, 1.15, 2.05), (-11.1, 3.2, 0.8), 42)
shot("14a_penutup_ikan", "ikan_putar", s_ikan_putar, (-8.8, 1.65, 1.35), (-10.3, 3.35, 0.08), 46)
shot("14b_penutup_sawah", "penutup", s_penutup, (-5.5, -9.5, 6.5), (-14, 5, 0), 32)

def timeline():
    tj = os.path.join(BASE, "timeline.json")
    bobot = {}
    if os.path.exists(tj):
        bobot = json.load(open(tj))["bobot_detik"]
    hasil, f = [], 1
    for nama, jenis, setup, loc, target, lens in SHOTS:
        n = max(24, int(round(bobot.get(nama, 3.0) * FPS)))
        hasil.append((nama, jenis, setup, loc, target, lens, f, f + n - 1))
        f += n
    return hasil

# ---------- hidup global per frame ----------
def hidup(t):
    # air mengalir: geser tekstur arus ke selatan + busa hanyut
    if ARUS:
        ARUS.inputs["Location"].default_value = (0.0, t * 0.55, 0.0)
    for o, x0, y0, v in BUSA:
        y = ((y0 - t * v + 8) % 24) - 8
        o.location = (x0 + math.sin(t * 1.7 + y0) * 0.05, y,
                      0.085 + math.sin(t * 3.1 + y0 * 2) * 0.006)
    # padi bergoyang sepoi-sepoi, fase beda per rumpun (gelombang angin)
    for o, base, x, y in PADI:
        g = math.sin(t * 1.9 + x * 0.55 + y * 0.38) * 0.045 \
            + math.sin(t * 3.7 + x * 1.3) * 0.016
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    # kanopi beringin bergoyang halus
    if BERINGIN_KANOPI:
        BERINGIN_KANOPI.rotation_euler = (math.sin(t * 0.9) * 0.006,
                                          math.sin(t * 0.7 + 1) * 0.006, 0)
    # awan jalan pelan ke timur
    for r, x0 in AWAN:
        r.location.x = -40 + ((x0 + 40 + t * 0.55) % 84)
    # daun jatuh berputar dekat pematang
    for i, o in enumerate(DAUN):
        jatuh = (t * 0.16 + i * 0.31) % 1.0
        o.location = (-12.6 + math.sin(t * 1.8 + i * 2.4) * 1.1 + i * 0.35,
                      2.2 + math.cos(t * 1.2 + i) * 1.4 + jatuh * 1.2,
                      2.7 - jatuh * 2.55)
        o.rotation_euler = (t * 2.4 + i, t * 1.9, i * 1.3)
    # kunang-kunang melayang + berkelip (skala)
    for i, (o, base, bs) in enumerate(KUNANG):
        o.location = (base[0] + math.sin(t * 0.8 + i * 2.1) * 0.35,
                      base[1] + math.cos(t * 0.63 + i * 1.7) * 0.35,
                      base[2] + math.sin(t * 1.4 + i) * 0.16)
        s = 0.38 + 0.25 * (0.5 + 0.5 * math.sin(t * 2.6 + i * 1.9))
        o.scale = (bs[0]*s, bs[1]*s, bs[2]*s)
    # burung lewat + sayap mengepak
    if BURUNG and not BURUNG.hide_render:
        BURUNG.location = (-26 + ((t * 2.4) % 46), 10 + math.sin(t * 0.5) * 2,
                           7.5 + math.sin(t * 1.1) * 0.4)
        BURUNG.rotation_euler = (0, 0, math.radians(-90))
    for i, (o, base) in enumerate(SAYAP_BASE):
        flap = math.sin(t * 9 + i) * 0.45
        o.rotation_euler = (base[0], base[1] + flap * (1 if i % 2 == 0 else -1), base[2])
    # riak melingkar membesar berulang dari titik ikan
    if not riak.hide_render:
        for i, cincin in enumerate(RIAK_CINCIN):
            ph = (t * 0.55 + i / max(1, len(RIAK_CINCIN))) % 1.0
            s = 0.40 + ph * 0.85
            cincin.scale = (s, s, 0.35)

def napas(r, t, amp=1.0):
    d = G._parts(r)
    d["badan"].location.z = 0.55 + math.sin(t * 2.3) * 0.012 * amp
    d["kepala"].rotation_euler.z += math.sin(t * 0.9) * 0.02 * amp

def ikan_gerak(jenis, t, u):
    """Ikan berenang melawan arus (ke utara +Y), berputar, hilang."""
    if jenis == "ikan_tunggu":
        # melayang di antara batu, ekor bergoyang, sesekali maju-mundur
        ikan.location = (-10.25 + math.sin(t * 1.3) * 0.06,
                         3.25 + math.sin(t * 0.9) * 0.14, 0.10)
        ikan.rotation_euler = (0, 0, math.radians(180) + math.sin(t * 2.2) * 0.22)
    elif jenis in ("ikan_muncul", "ikan_orbit"):
        # muncul dari bawah batu selatan, berenang ke utara melawan arus
        e = min(1.0, u * 1.25); e = e * e * (3 - 2 * e)
        ikan.location = (-10.3 + math.sin(u * 9) * 0.10,
                         2.45 + e * 1.15, 0.045 + e * 0.06)
        ikan.rotation_euler = (0, 0, math.radians(180) + math.sin(t * 6) * 0.30)
    elif jenis == "ikan_putar":
        ang = u * math.tau * 1.15
        ikan.location = (-10.25 + math.sin(ang) * 0.34,
                         3.25 + math.cos(ang) * 0.34 - 0.1, 0.11)
        ikan.rotation_euler = (0, 0, -ang + math.radians(90))
    elif jenis == "ikan_hilang":
        e = min(1.0, u * 1.3); e = e * e
        ikan.location = (-10.25 - e * 0.95, 3.25 + e * 0.3, 0.11 - e * 0.10)
        ikan.rotation_euler = (0, 0, math.radians(90) + math.sin(t * 6) * 0.25)
    else:
        ikan.location = (-10.25, 3.25, 0.10)
        ikan.rotation_euler = (0, 0, math.radians(180) + math.sin(t * 2.2) * 0.2)
    riak.location = (ikan.location.x, ikan.location.y, 0.075)

def gerak(jenis, t, u):
    r, j, s = root("rahmat"), root("joko"), root("sari")
    if jenis == "jalan":
        fase = math.sin(t * 5.4)
        G.pose_jalan(r, fase); G.set_expr(r, "senyum")
        r.location.y -= t * 0.62
        r.location.z = 0.10 + abs(math.cos(t * 5.4)) * 0.025
        G._parts(r)["kepala"].rotation_euler = (math.radians(6), 0, math.sin(t * 0.8) * 0.08)
    elif jenis == "joko_jalan":
        fase = math.sin(t * 6.2)
        G.pose_jalan(j, fase); G.set_expr(j, "kaget")
        j.location.y += t * 0.55
        j.location.z = 0.10 + abs(math.cos(t * 6.2)) * 0.03
        pose_diam(r); napas(r, t)
    elif jenis == "pulang":
        fase = math.sin(t * 5.4)
        G.pose_jalan(r, fase); G.set_expr(r, "senyum")
        r.location.y -= t * 0.60
        r.location.z = 0.10 + abs(math.cos(t * 5.4)) * 0.025
        G._parts(r)["kepala"].rotation_euler = (0, 0, math.radians(-20) + math.sin(t * 1.2) * 0.06)
        pose_melambai(j)
        G._parts(j)["lengan_kanan"].rotation_euler.y = math.radians(-140) + math.sin(t * 7) * 0.35
    elif jenis == "sari":
        pose_bingung(s)
        G._parts(s)["kepala"].rotation_euler.z = math.radians(10) + math.sin(t * 1.6) * 0.10
        G._parts(s)["lengan_kanan"].rotation_euler.x = math.radians(-165) + math.sin(t * 3.2) * 0.14
        napas(s, t)
        if not r.hide_render:
            pose_diam(r); napas(r, t)
    elif jenis == "joko_tanya":
        pose_bertanya(j)
        j.location.z = 0.10 + abs(math.sin(t * 4.4)) * 0.035
        G._parts(j)["lengan_kanan"].rotation_euler.x = math.radians(-150) + math.sin(t * 4.4) * 0.18
        pose_diam(r)
        G._parts(r)["kepala"].rotation_euler = (math.radians(6), 0, math.radians(-42) + math.sin(t * 1.1) * 0.05)
        napas(r, t, 0.6)
    elif jenis == "tunjuk":
        pose_menunjuk(r)
        G._parts(r)["lengan_kanan"].rotation_euler.x = math.radians(-72) + math.sin(t * 2.0) * 0.07
        G._parts(r)["kepala"].rotation_euler.x = math.radians(20) + math.sin(t * 1.4) * 0.05
        napas(r, t, 0.6)
        if not j.hide_render:
            pose_diam(j); G.set_expr(j, "kaget"); napas(j, t)
    elif jenis in ("berdua", "penutup"):
        pose_diam(r); napas(r, t, 0.7)
        pose_diam(j); G.set_expr(j, "senyum"); napas(j, t + 1.3, 0.7)
        G._parts(j)["kepala"].rotation_euler.x = math.radians(16) + math.sin(t * 1.1) * 0.06
    elif jenis == "sawah_pan":
        fase = math.sin(t * 5.4)
        G.pose_jalan(r, fase); G.set_expr(r, "senyum")
        r.location.y -= t * 0.62
    else:  # diam / saluran_cu / ikan_*
        if not r.hide_render:
            pose_diam(r); napas(r, t, 0.7)
        if not j.hide_render and jenis.startswith("ikan"):
            pose_bertanya(j)
            j.location.z = 0.10 + abs(math.sin(t * 4.4)) * 0.03
    ikan_gerak(jenis, t, u)

def kamera_anim(jenis, u, loc, target, lens):
    """Slide cepat lalu hold; ikan kecil dikitari; sawah zoom out atas."""
    loc, target = Vector(loc), Vector(target)
    arah = target - loc; jarak = arah.length; arah.normalize()
    e = 1 - (1 - min(1.0, u * 1.6)) ** 3
    if jenis in ("ikan_orbit", "ikan_putar"):
        ang = (u - 0.5) * math.radians(52)
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa, rel.x * sa + rel.y * ca, rel.z))
        pos = pos.lerp(loc, 0.25)
    elif jenis == "sawah_pan":
        pos = loc + Vector((0, u * 3.5, u * 2.2))
    else:
        sisi = Vector((-arah.y, arah.x, 0)) * (0.5 * (1 - e))
        pos = loc - arah * (0.9 * (1 - e)) + sisi + Vector((0, 0, 0.25 * (1 - e)))
    cam.location = pos; cam.data.lens = lens
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()

# sembunyikan objek jauh per shot (render ringan, seperti still)
_HIDE_AWAL = {o.name: o.hide_render for o in bpy.data.objects}
def culling(loc):
    for o in bpy.data.objects:
        anc, khusus = o, False
        while anc:
            if anc.name.startswith("AM_") or anc.name in (
                    "ikan_kecil_saluran", "riak_saluran", "burung_sore_sawah",
                    "kunang_senja_sawah") or anc.name.startswith(("busa_arus", "awan", "daun_jatuh")):
                khusus = True; break
            anc = anc.parent
        if khusus:
            continue
        if o.type == 'MESH':
            d = (o.matrix_world.translation - Vector(loc)).length
            o.hide_render = _HIDE_AWAL.get(o.name, False) or (
                d > 48 and 'gunung' not in o.name.lower()
                and 'tanah' not in o.name.lower())

# ---------- slim ----------
def slim():
    simpan_aktor = ("AM_rahmat", "AM_sari", "AM_joko")
    for o in list(bpy.data.objects):
        if o.name.startswith("AM_") and not any(
                o.name == a or o.parent and o.parent.name.startswith(simpan_aktor)
                for a in simpan_aktor):
            # hapus penduduk lain beserta anaknya dicek lewat leluhur
            anc, keep = o, False
            while anc:
                if anc.name in simpan_aktor:
                    keep = True; break
                anc = anc.parent
            if not keep:
                bpy.data.objects.remove(o, do_unlink=True); continue
        if o.name == "Kamera_AM":
            continue
        if "gunung" in o.name.lower():
            continue
        d = math.hypot(o.location.x + 11, o.location.y - 3)
        if d > 52 and o.type == 'MESH' and not o.name.startswith(("padi", "tanah")):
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
    tujuan = os.path.join(BASE, "slim_desa_sawah.blend")
    bpy.ops.wm.save_as_mainfile(filepath=tujuan, compress=True)
    print("SLIM", tujuan, os.path.getsize(tujuan), "objek", len(bpy.data.objects), flush=True)

# ---------- render ----------
def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = lebar, int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][7]
    print("TOTAL_FRAME", total, flush=True)
    aktif = None
    for f in range(f0, min(f1, total) + 1):
        nama, jenis, setup, loc, target, lens, s0, s1 = next(
            x for x in tl if x[6] <= f <= x[7])
        if nama != aktif:
            aktif = nama; setup(); culling(loc)
            print("SHOT", nama, s0, s1, flush=True)
        u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS
        hidup(f / FPS)
        gerak(jenis, t, u)
        kamera_anim(jenis, u, loc, target, lens)
        scene.frame_set(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "slim":
    slim()
elif args and args[0] == "render":
    render(int(args[1]), int(args[2]), args[3],
           int(args[4]) if len(args) > 4 else 16,
           int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "total":
    print("TOTAL_FRAME", timeline()[-1][7])
print("ANIMASI_SELESAI")
