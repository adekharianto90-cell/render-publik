#!/usr/bin/env python3
"""Kenapa Bebek Pak Wiryo Selalu Pulang Lewat Jalan Belakang? (tanpa payoff)
Animasi penuh dari desa_gaya_asalmula.blend gaya Asal Mula, sore hari.
Adaptasi terbukti sawah-pematang/animasi.py: posisi + fase langkah fungsi
waktu absolut kontinu antar-shot (tidak reset/berulang; satu-satunya
lompatan waktu = penutup "sejak hari itu"), wajah ekspresif terbaca
medium, riak air asli menyebar-pecah-memudar terbawa arus (bukan
bulatan), daun pisang/singkong/padi/rumput bergoyang fase beda, awan,
burung, kupu-kupu, anjing tidur bernapas, bebek melangkah kaki
bergantian + main air mengapung + cipratan.
Gerak diikat ke batas shot bernama di timeline.json (bobot_detik), jadi
timeline VO boleh menimpa placeholder tanpa menggeser cerita.
REVISI 20 Des 2026 (penilaian Yang Mulia: tembus, slow, scene kosong,
kamera tidak seperti Bebek V2): kamera dinamis menempel subjek rapat
(CU objek disebut, slide cepat lalu hold, orbit prop kecil, menyamping
~80-90 derajat shot dialog tanpa objek, lanskap zoom-out tetap ada
hewan/karakter besar), tiap shot ada karakter/hewan besar, lane
manusia terpisah lateral >=1,2 m dari lane bebek, jarak Lastri-Wiryo
>=1,35 m, jarak bebek >=0,85 m, jalur diperpanjang ke barat agar
pengikut tidak bertumpuk di titik awal, cadence/amplitudo gestur dan
jalan dinaikkan (lugas wajar manusia nyata, tidak berlari/berjoget).
Mode:
  blender -b <blend> --python animasi.py -- slim
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- total
gaya_asalmula.py dicari di folder script ini lalu ~/workspace/desa-tetap.
"""
import json, math, os, random, sys
import bpy
from mathutils import Vector, Quaternion

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
sys.path.insert(0, os.path.expanduser("~/workspace/desa-tetap"))
import gaya_asalmula as G

# genangan sawah lebih rendah dari rumput/tanah (Yang Mulia 19 Des
# 19:32 WIB); idempoten, aman di blend lama maupun yang sudah diperbaiki
G.perbaiki_genangan_sawah()

FPS = 24
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.use_adaptive_sampling = True
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.transparent_max_bounces = 8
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

# ---------- air saluran mengalir tembus pandang (dari Sawah) ----------
PERMUKAAN_AIR = 0.06   # air_saluran asli x -10,85..-9,15 z 0,06
def material_air_mengalir():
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
    mp.inputs["Scale"].default_value = (1.5, 0.32, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 120)
    noise.inputs["Scale"].default_value = 2.0
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.75
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-220, 120)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.30, 0.62, 0.60, 1)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.52, 0.80, 0.74, 1)
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.location = (-480, -180)
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs["Scale"].default_value = 7.0
    ramp2 = nt.nodes.new("ShaderNodeValToRGB"); ramp2.location = (-220, -180)
    ramp2.color_ramp.elements[0].position = 0.0
    ramp2.color_ramp.elements[0].color = (0.85, 0.97, 0.94, 1)
    ramp2.color_ramp.elements[1].position = 0.16
    ramp2.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.location = (60, 60)
    mix.blend_type = 'ADD'; mix.inputs[0].default_value = 0.10
    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (120, -220)
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.06
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.location = (380, -220)
    transp.inputs["Color"].default_value = (0.82, 0.95, 0.92, 1)
    mixsh = nt.nodes.new("ShaderNodeMixShader"); mixsh.location = (520, 0)
    mixsh.inputs[0].default_value = 0.30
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
    L(transp.outputs["BSDF"], mixsh.inputs[1])
    L(bs.outputs["BSDF"], mixsh.inputs[2])
    L(mixsh.outputs["Shader"], out.inputs["Surface"])
    return mp

ARUS = material_air_mengalir()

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

# objek prosedural sesi slim lama dibuang, dibuat baru yang benar
for _o in list(bpy.data.objects):
    if _o.name.startswith(("busa_arus", "awan_", "awan_gumpal", "daun_jatuh",
                           "kupu_", "cipratan_", "riak_air_asli")):
        bpy.data.objects.remove(_o, do_unlink=True)

# ---------- busa hanyut di saluran (arus terlihat mata) ----------
BUSA = []
rng = random.Random(11)
m_busa = mat_simple("AM_BusaArus", (0.62, 0.85, 0.83), 0.25, 0.03)
for i in range(18):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6,
        location=(-10.0 + rng.uniform(-0.55, 0.55), rng.uniform(-20, 0), 0.065))
    o = bpy.context.object; o.name = f"busa_arus_{i:02d}"
    o.scale = (rng.uniform(0.005, 0.011), rng.uniform(0.028, 0.065), 0.004)
    o.data.materials.append(m_busa)
    BUSA.append((o, o.location.x, o.location.y, rng.uniform(0.28, 0.48)))

# ---------- awan jalan ----------
AWAN = []
m_awan = mat_simple("AM_AwanSore", (0.98, 0.92, 0.88), 1.0, 0.12)
for i in range(6):
    root_a = bpy.data.objects.new(f"awan_{i}", None)
    scene.collection.objects.link(root_a)
    root_a.location = (-34 + i * 13, 30 + (i % 3) * 10, 24 + (i % 2) * 4)
    for j in range(4):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8,
            location=(j * 1.5 - 2.2, rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.3)))
        o = bpy.context.object; o.name = f"awan_gumpal_{i}_{j}"
        o.scale = (1.7, 1.0, 0.55); o.data.materials.append(m_awan)
        o.parent = root_a
        o.location = (j * 1.5 - 2.2, rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.3))
    AWAN.append((root_a, root_a.location.x))

# ---------- daun jatuh berputar dekat saluran ----------
DAUN = []
m_daun = mat_simple("AM_DaunJatuh", (0.30, 0.55, 0.18), 0.8)
for i in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5,
        location=(-10, -13, 2))
    o = bpy.context.object; o.name = f"daun_jatuh_{i}"
    o.scale = (0.035, 0.01, 0.05); o.data.materials.append(m_daun)
    DAUN.append(o)

# ---------- kupu-kupu mengepak (singkong + tepi saluran) ----------
KUPU = []
for i, warna in enumerate(((0.98, 0.62, 0.12), (0.55, 0.40, 0.95))):
    kr = bpy.data.objects.new(f"kupu_{i}", None)
    scene.collection.objects.link(kr)
    m_sayap = mat_simple(f"AM_KupuSayap{i}", warna, 0.7, 0.05)
    sayap = []
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6,
            location=(0.075 * sx, 0, 0))
        o = bpy.context.object; o.name = f"kupu_sayap_{i}_{sx}"
        o.scale = (0.085, 0.06, 0.008); o.data.materials.append(m_sayap)
        o.parent = kr; o.location = (0.075 * sx, 0, 0)
        sayap.append((o, sx))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5, location=(0, 0, 0))
    badan_k = bpy.context.object; badan_k.name = f"kupu_badan_{i}"
    badan_k.scale = (0.018, 0.07, 0.018)
    badan_k.data.materials.append(mat_simple("AM_KupuBadan", (0.15, 0.12, 0.10), 0.8))
    badan_k.parent = kr; badan_k.location = (0, 0, 0)
    KUPU.append((kr, sayap))

# ---------- cipratan air bebek minum/main air ----------
CIPRATAN = []
m_ciprat = mat_simple("AM_Cipratan", (0.85, 0.96, 0.94), 0.15, 0.10)
for i in range(28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5,
        location=(-10, -16, 0.1))
    o = bpy.context.object; o.name = f"cipratan_{i:02d}"
    o.scale = (0.014, 0.014, 0.02); o.data.materials.append(m_ciprat)
    o.hide_render = True
    CIPRATAN.append(o)

# ---------- tanaman bergoyang fase beda (wilayah cerita) ----------
def _dekat(o, x0=-22, x1=2, y0=-27, y1=3):
    p = o.matrix_world.translation
    return x0 < p.x < x1 and y0 < p.y < y1

PADI = [(o, tuple(o.rotation_euler), o.matrix_world.translation.x,
         o.matrix_world.translation.y)
        for o in bpy.data.objects
        if o.name.startswith("padi") and o.type == 'MESH' and _dekat(o)]
RUMPUT = [(o, tuple(o.rotation_euler), o.matrix_world.translation.x,
           o.matrix_world.translation.y)
          for o in bpy.data.objects
          if (o.name.startswith("grass") or o.name.startswith("flower"))
          and o.type == 'MESH' and _dekat(o)]
# daun pisang bergoyang, bentuk daun TIDAK diubah (perintah Yang Mulia)
PISANG_DAUN = [(o, tuple(o.rotation_euler), o.matrix_world.translation.x,
                o.matrix_world.translation.y)
               for o in bpy.data.objects
               if "pisang" in o.name.lower() and o.type == 'MESH' and _dekat(o)
               and any(sl.material and "Daun" in sl.material.name
                       for sl in o.material_slots)]
SINGKONG_DAUN = bpy.data.objects.get("singkong_daun_menjari")
BERINGIN_KANOPI = bpy.data.objects.get("beringin_kanopi_am")
# koridor jalur bebek di petak dibersihkan: bebek tidak tertutup/
# menembus rumpun padi (penilaian Yang Mulia scene kosong/tembus)
for _o, _b, _x, _y in PADI:
    if -20.5 < _x < -10.8 and abs(_y + 14.35) < 0.95:
        _o.hide_render = True
print("GOYANG padi", len(PADI), "rumput/bunga", len(RUMPUT),
      "pisang", len(PISANG_DAUN), flush=True)

KUNANG = []
kr2 = bpy.data.objects.get("kunang_senja_sawah")
if kr2:
    KUNANG = [(o, tuple(o.location), tuple(o.scale)) for o in kr2.children]
BURUNG = bpy.data.objects.get("burung_sore_sawah")
SAYAP = [o for o in bpy.data.objects if o.name.startswith("burung_sayap")]
SAYAP_BASE = [(o, tuple(o.rotation_euler)) for o in SAYAP]

# riak statis lama + ikan sawah tidak dipakai cerita ini
for _o in bpy.data.objects:
    if _o.name.startswith(("riak_selokan", "riak_cincin", "ikan_")) or \
            _o.name in ("riak_saluran", "ikan_kecil_saluran"):
        _o.hide_render = True

# ---------- riak air asli multi-pusat (bebek main air + arus batu) ----
# Mesh permukaan bergelombang: paket gelombang menyebar dari tiap bebek
# di air, cincin tidak sempurna/pecah (modulasi sudut), melebar sambil
# memudar, terbawa arus ke selatan. Bukan bulatan buatan.
import numpy as _np
_RIAK_X0, _RIAK_X1, _RIAK_Y0, _RIAK_Y1, _RIAK_D = -10.82, -9.18, -19.2, -8.8, 0.04
_RIAK_NX = int(round((_RIAK_X1 - _RIAK_X0) / _RIAK_D)) + 1
_RIAK_NY = int(round((_RIAK_Y1 - _RIAK_Y0) / _RIAK_D)) + 1
_rxs = _RIAK_X0 + _np.arange(_RIAK_NX) * _RIAK_D
_rys = _RIAK_Y0 + _np.arange(_RIAK_NY) * _RIAK_D
_RIAK_GX, _RIAK_GY = _np.meshgrid(_rxs, _rys)
_RIAK_FX, _RIAK_FY = _RIAK_GX.ravel(), _RIAK_GY.ravel()
_rverts = [(float(x), float(y), PERMUKAAN_AIR + 0.004)
           for x, y in zip(_RIAK_FX, _RIAK_FY)]
_rfaces = []
for _j in range(_RIAK_NY - 1):
    for _i in range(_RIAK_NX - 1):
        _a = _j * _RIAK_NX + _i
        _rfaces.append((_a, _a + 1, _a + _RIAK_NX + 1, _a + _RIAK_NX))
_rme = bpy.data.meshes.new("riak_air_asli_mesh")
_rme.from_pydata(_rverts, [], _rfaces); _rme.update()
for _pol in _rme.polygons:
    _pol.use_smooth = True
_rca = _rme.color_attributes.new(name="riak_alpha", type='FLOAT_COLOR',
                                 domain='POINT')
_mr = bpy.data.materials.new("AM_RiakAirAsli"); _mr.use_nodes = True
_nt = _mr.node_tree; _nt.nodes.clear()
_out = _nt.nodes.new("ShaderNodeOutputMaterial")
_vc = _nt.nodes.new("ShaderNodeVertexColor"); _vc.layer_name = "riak_alpha"
_bs = _nt.nodes.new("ShaderNodeBsdfPrincipled")
_bs.inputs["Roughness"].default_value = 0.07
_bs.inputs["Specular IOR Level"].default_value = 0.65
_tr = _nt.nodes.new("ShaderNodeBsdfTransparent")
_tr.inputs["Color"].default_value = (0.85, 0.96, 0.94, 1)
_mx = _nt.nodes.new("ShaderNodeMixShader")
_nt.links.new(_vc.outputs["Color"], _bs.inputs["Base Color"])
_nt.links.new(_vc.outputs["Alpha"], _mx.inputs[0])
_nt.links.new(_tr.outputs["BSDF"], _mx.inputs[1])
_nt.links.new(_bs.outputs["BSDF"], _mx.inputs[2])
_nt.links.new(_mx.outputs["Shader"], _out.inputs["Surface"])
_rme.materials.append(_mr)
RIAK_ASLI = bpy.data.objects.new("riak_air_asli", _rme)
scene.collection.objects.link(RIAK_ASLI)

def riak_asli_update(tg, pusat_list):
    """pusat_list: [(x, y, kekuatan, vx, vy)] bebek di air / batu arus."""
    h = 0.0016 * _np.sin(_RIAK_FX * 34.0 + _RIAK_FY * 21.0 + tg * 5.2) \
        + 0.0012 * _np.sin(_RIAK_FY * 47.0 - tg * 7.0 + _RIAK_FX * 13.0)
    for ci, (px, py, kekuatan, vx, vy) in enumerate(pusat_list):
        if kekuatan <= 0:
            continue
        for k in range(6):
            umur = ((tg * 2.2222 + ci * 0.37) % 1.0 + k) / 2.2222
            cx = px - vx * umur
            cy = py - vy * umur - 0.16 * umur   # terbawa arus ke selatan
            dx, dy = _RIAK_FX - cx, _RIAK_FY - cy
            r = _np.sqrt(dx * dx + dy * dy) + 1e-6
            rad = 0.38 * umur
            lebar = 0.045 + 0.11 * umur
            env = _np.exp(-((r - rad) / lebar) ** 2) \
                * _np.exp(-umur * 1.15) * _np.exp(-r * 0.55)
            th = _np.arctan2(dy, dx)
            mod = 0.30 + 0.70 * _np.maximum(0.0,
                    _np.sin(3 * th + k * 2.71 + ci + umur * 2.3)) ** 1.5 \
                * (0.55 + 0.45 * _np.sin(5 * th - k * 1.37 + umur * 3.1))
            h = h + 0.030 * kekuatan * env * mod \
                * _np.sin(6.28318 * (r - rad) / 0.12)
    tepi = _np.clip((_RIAK_FX - _RIAK_X0) / 0.18, 0, 1) \
        * _np.clip((_RIAK_X1 - _RIAK_FX) / 0.18, 0, 1)
    alpha = _np.clip(_np.abs(h) * 95.0, 0.0, 0.85) * tepi
    terang = _np.clip(0.42 + h * 110.0, 0.0, 1.0)
    warna = _np.empty((len(h), 4), dtype=_np.float32)
    warna[:, 0] = 0.55 + 0.40 * terang
    warna[:, 1] = 0.78 + 0.20 * terang
    warna[:, 2] = 0.76 + 0.22 * terang
    warna[:, 3] = alpha
    co = _np.empty((len(h), 3), dtype=_np.float32)
    co[:, 0], co[:, 1] = _RIAK_FX, _RIAK_FY
    co[:, 2] = PERMUKAAN_AIR + 0.004 + h
    _rme.vertices.foreach_set("co", co.ravel())
    _rca.data.foreach_set("color", warna.ravel())
    _rme.update()

# ---------- aktor & pose ----------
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
    tampil(root("wiryo"), "wiryo" in aktor)
    for nama in ("ikan_kecil_saluran", "riak_saluran"):
        r = bpy.data.objects.get(nama)
        if r:
            for o in [r] + list(r.children_recursive):
                o.hide_render = True

def aset(burung=False, kunang=False):
    for nama, on in (("burung_sore_sawah", burung),
                     ("kunang_senja_sawah", kunang)):
        r = bpy.data.objects.get(nama)
        if r:
            for o in [r] + list(r.children_recursive):
                o.hide_render = not on
    RIAK_ASLI.hide_render = False

# wajah ditegaskan agar emosi terbaca shot medium (dari Sawah):
# mata/alis/mulut diperbesar, blush pipi senyum+tertawa
def tegaskan_wajah():
    m_blush = mat_simple("AM_BlushPipi", (0.96, 0.55, 0.52), 0.9, 0.05)
    m_putih = mat_simple("AM_TitikCahayaMata", (1, 1, 1), 0.3, 0.35)
    for nama in ("lastri", "wiryo"):
        r = bpy.data.objects.get("AM_" + nama)
        if not r:
            continue
        for g in r.children_recursive:
            if not g.name.startswith("wajah_"):
                continue
            expr = g.name.split('.')[0][6:]
            for o in list(g.children):
                dasar = o.name.split('.')[0]
                if dasar == "mata":
                    k = 1.75 if expr == "kaget" else 1.45
                    o.scale = (o.scale.x * k, o.scale.y, o.scale.z * (k + 0.12))
                    bpy.ops.mesh.primitive_uv_sphere_add(
                        segments=10, ring_count=6, location=(0, 0, 0))
                    titik = bpy.context.object
                    titik.name = "titik_cahaya_mata"
                    titik.parent = g
                    titik.location = (o.location.x - 0.016,
                                      o.location.y - 0.030,
                                      o.location.z + 0.030)
                    titik.scale = (0.014, 0.008, 0.014)
                    titik.data.materials.append(m_putih)
                elif dasar == "alis":
                    o.scale = (o.scale.x * 1.35, o.scale.y, o.scale.z * 1.7)
                    if expr == "kaget":
                        o.location.z += 0.040
                        o.rotation_euler.z *= 1.7
                    elif expr == "senyum":
                        o.location.z += 0.018
                    elif expr == "netral":
                        o.location.z -= 0.012
                elif dasar == "mulut_senyum":
                    o.scale = (1.38, 1.0, 1.45); o.data.bevel_depth *= 1.7
                elif dasar == "mulut_o":
                    o.scale = (o.scale.x * 1.55, o.scale.y, o.scale.z * 1.55)
                elif dasar == "mulut_tertawa":
                    o.scale = (o.scale.x * 1.28, o.scale.y, o.scale.z * 1.22)
                elif dasar in ("gigi", "lidah"):
                    o.scale = (o.scale.x * 1.22, o.scale.y, o.scale.z * 1.18)
                elif dasar == "mata_pejam":
                    o.scale = (1.18, 1.0, 1.18); o.data.bevel_depth *= 1.8
                elif dasar in ("mulut_sedih", "mulut_datar"):
                    o.scale = (1.32, 1.0, 1.25); o.data.bevel_depth *= 1.7
                elif dasar == "hidung":
                    o.scale = tuple(v * 1.25 for v in o.scale)
            if expr in ("senyum", "tertawa"):
                for sx in (-1, 1):
                    bpy.ops.mesh.primitive_uv_sphere_add(
                        segments=12, ring_count=8, location=(0, 0, 0))
                    pipi = bpy.context.object
                    pipi.name = "blush_pipi"
                    pipi.parent = g
                    pipi.location = (0.215 * sx, -0.318, -0.075)
                    pipi.scale = (0.075, 0.020, 0.048)
                    pipi.data.materials.append(m_blush)
tegaskan_wajah()

# ---------- envelope gestur + gerak lugas manusia nyata ----------
def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def bump(u, c, w=0.30):
    # envelope cepat: naik tegas, tahan sebentar, turun tegas (tidak slow)
    return _ss((u - (c - w)) / (w * 0.45)) * (1 - _ss((u - (c + w * 0.25)) / (w * 0.45)))

def kepala(r, tunduk=0, miring=0, toleh=0):
    G._parts(r)["kepala"].rotation_euler = (
        math.radians(tunduk), 0, math.radians(miring + toleh))

def condong(r, derajat):
    G._parts(r)["badan"].rotation_euler.x = math.radians(derajat)

def napas(r, t, amp=1.0):
    d = G._parts(r)
    d["badan"].location.z = 0.55 + math.sin(t * 3.1) * 0.018 * amp
    d["kepala"].rotation_euler.z += math.sin(t * 1.4) * 0.035 * amp

def tangan_dada(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-58 * k), math.radians(-32 * k), 0)

def tangan_mulut(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-128 * k), math.radians(-20 * k), 0)

def garuk_kepala(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-168 * k), math.radians(-40 * k), 0)

def angkat_tangan(r, k=1.0, sisi="kanan"):
    d = G._parts(r); sx = 1 if sisi == "kanan" else -1
    d["lengan_" + sisi].rotation_euler = (math.radians(-152 * k), math.radians(-16 * sx * k), 0)

def angkat_dua_tangan(r, k=1.0):
    d = G._parts(r)
    for sisi, sx in (("kiri", -1), ("kanan", 1)):
        d["lengan_" + sisi].rotation_euler = (
            math.radians(-14 * k), math.radians(-128 * sx * k), 0)

def bahu_angkat(r, k=1.0):
    d = G._parts(r)
    for sisi, sx in (("kiri", -1), ("kanan", 1)):
        d["lengan_" + sisi].rotation_euler = (
            math.radians(-28 * k), math.radians(-58 * sx * k), 0)

def tunjuk(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-88 * k), math.radians(-6 * k), 0)

def lambai(r, t, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (
        math.radians(-14 * k), math.radians(-138 * k) + math.sin(t * 7.6) * 0.48 * k, 0)

def tangan_dahi(r, k=1.0):
    """Mengintip: tangan kanan menaungi mata memandang jauh."""
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-142 * k), math.radians(-34 * k), 0)

def tertawa_besar(r, t, k=1.0):
    """Mulut terbuka, tangan terangkat, kepala goyang, perut bergoyang."""
    G.set_expr(r, "tertawa")
    angkat_dua_tangan(r, k * (0.92 + 0.14 * math.sin(t * 2 * math.pi * 3.2)))
    kepala(r, tunduk=-11 * k, miring=11 * math.sin(t * 7.2) * k)
    d = G._parts(r)
    g = math.sin(t * 2 * math.pi * 3.2)
    d["badan"].scale = (1 + (0.075 + 0.045 * g) * k, 1 + (0.075 + 0.045 * g) * k,
                        1 - (0.055 + 0.040 * g) * k)
    d["badan"].location.z = 0.55 + abs(g) * 0.034 * k
    condong(r, (-6 + 5 * g) * k)

# ---------- interpolasi monoton (PCHIP): kecepatan kontinu, tanpa mundur
def pchip(keys):
    """keys [(t, s)] naik -> fungsi s(t) monoton, turunan kontinu.
    Dipakai posisi absolut: tidak reset, tidak berulang antar-shot."""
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
    Heading dihaluskan sampel s+-0,25 agar belokan tidak patah."""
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

# lintasan rombongan (geografi koreksi 19 Des 13:29): petak sawah
# gembala barat -> pematang barat -> titik pilihan pintas setapak
# (anjing tidur di aspal mulut setapak) -> memutar selatan pematang
# pinggir saluran -> main air/berenang -> menyeberang saluran +
# aspal di selatan anjing -> halaman -> kandang samping rumah Lastri
JALUR_BEBEK = Jalur([
    (-25.5, -14.7, -0.085), (-22.0, -14.55, -0.085),  # petak cekung barat (pengikut tidak bertumpuk)
    (-18.5, -14.4, -0.085), (-15.4, -13.9, -0.07),    # keluar petak ke pematang
    (-13.75, -12.15, -0.02), (-12.3, -12.7, 0.04),    # tepi selatan kebun singkong
    (-11.45, -13.70, 0.10),                           # titik pilihan jalan pintas
    (-10.95, -14.20, 0.04), (-11.0, -14.80, 0.08),    # belokan membulat ke tepi saluran
    (-11.2, -15.20, 0.10),                            # memutar jalan belakang
    (-10.85, -15.6, 0.02), (-10.0, -16.2, -0.13),     # turun main air
    (-10.0, -17.3, -0.13), (-9.4, -17.75, -0.13),     # berenang menyeberang
    (-8.8, -17.8, 0.10),                              # naik pematang timur
    (0.0, -17.9, 0.02),                               # aspal selatan anjing
    (3.2, -16.95, 0.02),                              # halaman, utara tanaman besar
    (6.45, -17.55, 0.04),                             # gerbang barat kandang
    (7.0, -17.60, 0.06), (7.3, -17.95, 0.06),
    (7.3, -18.55, 0.06),                              # dalam kandang berbaris
])
S_BERHENTI = JALUR_BEBEK.cum[6]
S_AIR0, S_AIR1 = JALUR_BEBEK.cum[10], JALUR_BEBEK.cum[14]

# ---------- shot list: (nama, jenis, setup, kamera loc/target/lens) ----------
SHOTS = []
def shot(nama, jenis, setup, loc, target, lens=42):
    SHOTS.append((nama, jenis, setup, loc, target, lens))

def s_rombongan():
    hanya(set()); aset(burung=True)
def s_singkong():
    hanya({"lastri", "wiryo"}); aset(burung=True)
def s_saluran():
    hanya({"lastri", "wiryo"}); aset()
def s_lastri():
    hanya({"lastri"}); aset()
def s_wiryo():
    hanya({"wiryo", "lastri"}); aset()
def s_mengikuti():
    hanya({"lastri", "wiryo"}); aset(burung=True)
def s_anjing():
    hanya(set()); aset()
def s_tua():
    hanya({"lastri", "wiryo"}); aset()
def s_main_air():
    hanya({"lastri", "wiryo"}); aset()
def s_kandang():
    hanya({"wiryo", "lastri"}); aset()
def s_kaget():
    hanya({"lastri", "wiryo"}); aset()
def s_penutup():
    hanya({"lastri", "wiryo"}); aset(burung=True, kunang=True)

# kamera kata pemicu Bebek V2: objek disebut -> langsung CU rapat,
# slide cepat lalu hold, prop kecil dikitari, dialog tanpa objek
# menyamping ~80-90 derajat, lanskap zoom-out tetap ada subjek besar.
# loc/target di sini perkiraan tengah shot (culling); posisi persis
# dihitung dinamis menempel subjek di kamera_anim().
shot("01a_sawah_gembala_sore", "rombongan", s_rombongan, (-14.0, -18.5, 1.7), (-16.5, -14.3, 0.25), 52)
shot("01b_bebek_keluar_petak", "rombongan", s_rombongan, (-16.5, -17.5, 1.4), (-14.8, -14.0, 0.25), 54)
shot("01c_bebek_baris_cu", "bebek_cu", s_rombongan, (-12.5, -16.5, 1.2), (-14.5, -13.9, 0.25), 56)
shot("02a_singkong", "singkong", s_singkong, (-14.5, -16.5, 1.6), (-13.8, -11.8, 0.35), 50)
shot("02b_daun_singkong_cu", "singkong_cu", s_singkong, (-15.5, -14.0, 1.3), (-13.7, -11.7, 0.35), 56)
shot("03a_saluran", "saluran", s_saluran, (-8.6, -15.5, 1.4), (-11.4, -13.9, 0.2), 54)
shot("03b_riak_saluran_cu", "saluran_orbit", s_saluran, (-9.2, -16.2, 1.2), (-11.3, -13.9, 0.15), 56)
shot("04a_lastri_heran", "lastri_heran", s_lastri, (-7.3, -14.2, 1.6), (-8.45, -11.2, 0.85), 50)
shot("04b_lastri_tertawa", "lastri_tertawa", s_lastri, (-7.3, -14.2, 1.6), (-8.45, -11.2, 0.85), 50)
shot("05a_wiryo_senyum", "wiryo_senyum", s_wiryo, (-5.2, -14.6, 1.7), (-8.5, -12.0, 0.85), 48)
shot("05b_wiryo_diam_lastri_tanya", "wiryo_diam", s_wiryo, (-5.6, -15.0, 1.7), (-8.5, -12.0, 0.85), 48)
shot("06a_lastri_mengikuti", "mengikuti", s_mengikuti, (-6.2, -16.8, 1.8), (-8.45, -13.6, 0.8), 52)
shot("06b_lastri_mengintip", "mengintip", s_mengikuti, (-7.2, -16.6, 1.6), (-8.45, -13.9, 0.85), 52)
shot("07a_anjing_tidur_aspal", "anjing", s_anjing, (-1.6, -17.0, 1.25), (0.0, -14.2, 0.25), 56)
shot("07b_pilihan_jalan_pintas", "pilihan", s_mengikuti, (-1.8, -17.4, 1.7), (0.0, -14.2, 0.3), 52)
shot("08a_bebek_tua_berhenti", "tua_berhenti", s_tua, (-9.6, -16.6, 1.3), (-11.2, -13.9, 0.3), 56)
shot("08b_bebek_tua_menoleh_anjing", "tua_menoleh", s_tua, (-8.6, -15.2, 1.25), (-11.2, -13.9, 0.3), 56)
shot("08c_rombongan_memutar_belakang", "membelok", s_tua, (-8.6, -17.6, 1.7), (-11.0, -14.9, 0.3), 52)
shot("09a_bebek_main_air", "main_air", s_main_air, (-7.6, -18.6, 1.5), (-10.0, -16.4, 0.2), 54)
shot("09b_bebek_berenang_riak_orbit", "minum_orbit", s_main_air, (-7.8, -18.8, 1.2), (-9.9, -17.1, 0.15), 56)
shot("09c_bebek_naik_pematang", "naik_pematang", s_main_air, (-5.8, -20.2, 1.5), (-7.6, -17.85, 0.3), 54)
shot("10a_menyeberang_saluran_selatan", "menyeberang", s_kandang, (-1.8, -20.0, 1.6), (-5.2, -17.9, 0.3), 52)
shot("10b_setapak_aspal_selatan", "setapak", s_kandang, (0.6, -20.2, 1.6), (-2.8, -17.9, 0.3), 52)
shot("10c_kandang_seng_bambu_cu", "kandang_cu", s_kandang, (-3.2, -20.6, 1.8), (2.5, -17.7, 0.5), 50)
shot("11a_antre_halaman", "antre", s_kandang, (-0.6, -20.8, 1.7), (3.0, -17.7, 0.4), 52)
shot("11b_menuju_gerbang", "masuk", s_kandang, (1.6, -20.6, 1.7), (5.2, -17.65, 0.4), 52)
shot("11c_masuk_berbaris", "dalam_kandang", s_kandang, (4.4, -20.9, 2.3), (7.0, -17.8, 0.35), 52)
shot("12a_lastri_kaget", "kaget", s_kaget, (3.4, -22.6, 1.7), (4.6, -19.9, 0.85), 48)
shot("12b_lastri_tertawa_besar", "tertawa_besar", s_kaget, (3.2, -22.8, 1.7), (4.6, -19.9, 0.85), 48)
shot("13a_sejak_hari_itu_teras", "menunggu", s_penutup, (1.8, -24.6, 1.8), (4.4, -20.6, 0.7), 52)
shot("13b_bebek_pulang_halaman", "lewat_sore", s_penutup, (1.2, -22.8, 1.9), (4.8, -19.2, 0.5), 52)
shot("13c_penutup_rumah_sore", "penutup_atas", s_penutup, (2.6, -25.6, 3.2), (5.6, -19.6, 0.4), 48)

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

TL = {x[0]: (x[6], x[7]) for x in timeline()}
def T(nama, frac=0.0):
    """Detik absolut batas shot bernama (frac 0=awal, 1=akhir)."""
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# ---------- perjalanan absolut (kontinu antar-shot) ----------
# s pemimpin bebek di akhir shot bernama; kecepatan jalan ~0,33 m/dtk,
# melambat saat heran/mengikuti, berhenti di 08, membelok-main air-
# kandang, diam di dalam. Penutup 13 = lompatan waktu "sejak hari itu".
_S_KEYS = [
    (T("01a_sawah_gembala_sore"), 7.0),
    (T("01c_bebek_baris_cu", 1), 10.2),
    (T("02b_daun_singkong_cu", 1), 12.9),
    (T("03b_riak_saluran_cu", 1), 14.9),
    (T("04b_lastri_tertawa", 1), S_BERHENTI),
    (T("06b_lastri_mengintip", 1), S_BERHENTI),
    (T("08b_bebek_tua_menoleh_anjing", 1), S_BERHENTI),
    (T("08c_rombongan_memutar_belakang", 1), 17.6),
    (T("09a_bebek_main_air", 1), 19.5),
    (T("09b_bebek_berenang_riak_orbit", 1), 20.9),
    (T("09c_bebek_naik_pematang", 1), 22.7),
    (T("10a_menyeberang_saluran_selatan", 1), 25.0),
    (T("10b_setapak_aspal_selatan", 1), 27.3),
    (T("10c_kandang_seng_bambu_cu", 1), 29.6),
    (T("11a_antre_halaman", 1), 31.9),
    (T("11b_menuju_gerbang", 1), 34.2),
    (T("11c_masuk_berbaris", 1), 36.9),
    (T("12a_lastri_kaget", 1), 37.8),
    (T("12b_lastri_tertawa_besar", 1), JALUR_BEBEK.total),
]
_s_bebek = pchip(_S_KEYS)
_S13_KEYS = [
    (T("13a_sejak_hari_itu_teras"), 29.8),
    (T("13a_sejak_hari_itu_teras", 1), 32.3),
    (T("13b_bebek_pulang_halaman", 1), 35.3),
    (T("13c_penutup_rumah_sore", 1), 37.9),
]
_s_bebek13 = pchip(_S13_KEYS)
T13 = T("13a_sejak_hari_itu_teras")

def s_pemimpin(tg):
    return _s_bebek13(tg) if tg >= T13 else _s_bebek(tg)

# jarak antar bebek memampat saat berhenti/antre/masuk (tidak tumpang tindih)
_JARAK_KEYS = [
    (T("01a_sawah_gembala_sore"), 0.94),
    (T("07a_anjing_tidur_aspal"), 0.94),
    (T("08b_bebek_tua_menoleh_anjing", 1), 0.96),
    (T("09c_bebek_naik_pematang", 1), 0.94),
    (T("11c_masuk_berbaris", 1), 0.90),
    (T("12b_lastri_tertawa_besar", 1), 0.90),
]
_jarak = pchip(_JARAK_KEYS)
def jarak_bebek(tg):
    return 0.92 if tg >= T13 else _jarak(tg)

# Lastri + Wiryo mengikuti rombongan: pematang timur kering ke selatan,
# lalu setapak selatan menyeberang aspal (di selatan anjing) ke halaman
# kandang samping rumah Lastri. Posisi fungsi waktu absolut kontinu.
JALUR_LASTRI = Jalur([
    (-8.45, -11.2, 0.10), (-8.45, -16.9, 0.10),
    (-6.5, -19.05, 0.02), (0.0, -19.15, 0.02),
    (3.2, -19.35, 0.02), (5.05, -19.55, 0.02),
])
_LASTRI_KEYS = [
    (T("01a_sawah_gembala_sore"), 0.0),
    (T("04b_lastri_tertawa", 1), 0.0),
    (T("06a_lastri_mengikuti"), 0.2),
    (T("06b_lastri_mengintip", 1), 2.6),
    (T("08c_rombongan_memutar_belakang", 1), 7.9),
    (T("09c_bebek_naik_pematang", 1), 10.4),
    (T("10b_setapak_aspal_selatan", 1), 11.6),
    (T("11c_masuk_berbaris", 1), 14.2),
    (T("12a_lastri_kaget", 1), 17.8),
    (T("12b_lastri_tertawa_besar", 1), JALUR_LASTRI.total),
]
_s_lastri = pchip(_LASTRI_KEYS)
JALUR_WIRYO = Jalur([
    (-8.55, -12.75, 0.10), (-8.55, -18.4, 0.10),
    (-6.0, -20.35, 0.02), (0.0, -20.5, 0.02), (3.65, -20.35, 0.02),
])
_WIRYO_KEYS = [
    (T("01a_sawah_gembala_sore"), 0.0),
    (T("05b_wiryo_diam_lastri_tanya", 1), 0.0),
    (T("06b_lastri_mengintip", 1), 1.4),
    (T("08c_rombongan_memutar_belakang", 1), 4.6),
    (T("09c_bebek_naik_pematang", 1), 6.9),
    (T("10b_setapak_aspal_selatan", 1), 9.6),
    (T("11c_masuk_berbaris", 1), 12.6),
    (T("12a_lastri_kaget", 1), 16.0),
    (T("12b_lastri_tertawa_besar", 1), JALUR_WIRYO.total),
]
_s_wiryo = pchip(_WIRYO_KEYS)
_WIRYO_X_KEYS = [   # menepi jauh ke timur saat Lastri melewatinya (>=1,35 m)
    (T("01a_sawah_gembala_sore"), 0.0),
    (T("05b_wiryo_diam_lastri_tanya", 1), 0.0),
    (T("06a_lastri_mengikuti", 0.45), 1.35),
    (T("08c_rombongan_memutar_belakang", 1), 1.35),
    (T("09c_bebek_naik_pematang", 1), 0.0),
    (T("10b_setapak_aspal_selatan", 1), 0.0),
    (T("12b_lastri_tertawa_besar", 1), 0.0),
]
_x_wiryo = pchip(_WIRYO_X_KEYS)

def _turunan(f, tg):
    return (f(tg + 0.05) - f(tg - 0.05)) / 0.1

# ---------- bebek: langkah bergantian, goyang wajar, main air ----------
BESEK = []
for i in range(8):
    r = bpy.data.objects[f"bebek_{i+1:02d}"]
    r.rotation_mode = 'QUATERNION'
    anak = {c.name.split('.')[0]: c for c in r.children}
    sayap = [c for c in r.children if c.name.startswith("bebek_sayap")]
    BESEK.append((r, anak["bebek_kepala"], tuple(anak["bebek_kepala"].location),
                  anak["bebek_kaki_kiri"], anak["bebek_kaki_kanan"], sayap))
KEPALA_TUA_YAW = [0.0]   # diisi gerak() shot menoleh (derajat ke timur/anjing)
KEPAK_SAYAP = [0.0]      # diisi gerak(): 0..1 kepak sayap rombongan
LEWATI_RIAK = [False]    # mode cek jarak: riak tidak perlu dihitung
POS_BEBEK = [(0.0, 0.0)] * 8
DI_AIR = [False] * 8

def bebek_update(tg):
    s_lead = s_pemimpin(tg)
    v_lead = _turunan(s_pemimpin, tg)
    jarak = jarak_bebek(tg)
    pusat_riak = []
    for i, (r, kepala_b, kepala_base, kaki_l, kaki_r, sayap_b) in enumerate(BESEK):
        s_i = s_lead - i * jarak
        (x, y, z), heading = JALUR_BEBEK.pos(s_i)
        # selang-seling lateral kecil seperti baris still (tidak tumpang tindih)
        lat = 0.11 if i % 2 else -0.09
        if s_i > JALUR_BEBEK.cum[16]:
            lat *= 0.35   # antre gerbang lebih rapat ke tengah, tidak kena pagar
        a = math.radians(heading)
        x += lat * math.cos(a); y += lat * math.sin(a)
        di_air = S_AIR0 + 0.35 < s_i < S_AIR1 - 0.35
        DI_AIR[i] = di_air
        POS_BEBEK[i] = (x, y)
        # fase langkah dari jarak tempuh: stride cocok kecepatan,
        # tidak berlari, tidak mengulang titik yang sama
        fase = math.pi * s_i / 0.28
        amp = min(1.0, abs(v_lead) / 0.50)
        if di_air:
            amp *= 0.18   # kaki mengayuh pelan di bawah air
        ayun = math.radians(42) * math.sin(fase) * amp
        kaki_l.rotation_euler = (ayun, 0, 0)
        kaki_r.rotation_euler = (-ayun, 0, 0)
        # badan goyang wajar (roll) + angguk kecil; mengapung naik-turun
        roll = math.sin(fase) * 0.095 * amp
        pitch = math.sin(fase * 2) * 0.038 * amp
        bob = abs(math.cos(fase)) * 0.017 * amp
        if di_air:
            bob += math.sin(tg * 2.2 + i * 1.7) * 0.012
            roll += math.sin(tg * 1.9 + i * 2.3) * 0.03
            pitch += math.sin(tg * 2.6 + i) * 0.025
        r.location = (x, y, z + bob)
        r.rotation_quaternion = (Quaternion((0, 0, 1), a)
                                 @ Quaternion((0, 1, 0), roll)
                                 @ Quaternion((1, 0, 0), pitch))
        # kepala: angguk mengikuti langkah; minum = menunduk berkala di
        # air/tepi; pemimpin menoleh ke anjing jalan depan di 08b
        celup = 0.0
        if di_air or S_AIR0 - 0.4 < s_i < S_AIR1 + 0.4:
            cyc = (tg * 0.62 + i * 0.37) % 1.0
            celup = bump(cyc, 0.5, 0.34)
        elif abs(v_lead) < 0.08:
            # menunggu/berhenti: mematuk tanah + menoleh, tidak diam membeku
            cyc = (tg * 0.55 + i * 0.43) % 1.0
            celup = bump(cyc, 0.5, 0.30) * 0.85
        yaw = math.sin(tg * 1.35 + i * 2.1) * 13
        if i == 0:
            yaw += KEPALA_TUA_YAW[0]
        kepala_b.rotation_euler = (
            math.radians(11 * math.sin(fase + i) * amp + 44 * celup),
            0, math.radians(yaw))
        kepala_b.location = (kepala_base[0],
                             kepala_base[1] - 0.035 * math.sin(fase) * amp
                             - 0.06 * celup,
                             kepala_base[2] - 0.12 * celup)
        kepak = KEPAK_SAYAP[0] * bump((tg * 0.5 + i * 0.21) % 1.0, 0.5, 0.32)
        for sw in sayap_b:
            sisi = 1 if sw.location.x > 0 else -1
            sw.rotation_euler = (0, sisi * kepak * 0.30 * math.sin(tg * 13 + i), 0)
        if di_air:
            pusat_riak.append((x, y, 0.85 + 0.7 * celup,
                               math.sin(a) * v_lead, -math.cos(a) * v_lead))
    # riak arus menghantam batu saluran (shot saluran + latar)
    pusat_riak.append((-10.25, -14.0, 0.55, 0.0, -0.16))
    if not LEWATI_RIAK[0]:
        riak_asli_update(tg, pusat_riak)
    # cipratan di sekitar bebek yang menunduk minum/main air
    air_idx = [i for i in range(8) if DI_AIR[i]]
    for j, o in enumerate(CIPRATAN):
        if not air_idx:
            o.hide_render = True
            continue
        i = air_idx[j % len(air_idx)]
        x, y = POS_BEBEK[i]
        cyc = (tg * 1.5 + j * 0.618) % 1.0
        ang = j * 2.39996
        rad = 0.10 + 0.22 * cyc
        o.hide_render = cyc > 0.82
        o.location = (x + rad * math.cos(ang), y + rad * math.sin(ang) - 0.18,
                      PERMUKAAN_AIR + 0.02 + 0.16 * math.sin(cyc * math.pi))
        sk = 1.0 - 0.55 * cyc
        o.scale = (0.008 * sk, 0.008 * sk, 0.012 * sk)

# ---------- anjing tidur: napas + telinga gerak kecil ----------
ANJING = bpy.data.objects["anjing_kampung"]
ANJING.location = (0.0, -14.2, 0.08)   # tengah aspal di mulut setapak pintas
ANJING.rotation_euler = (0, 0, math.radians(24))
_anjing_badan = [c for c in ANJING.children
                 if c.name.startswith("anjing_badan")][0]
_anjing_badan_base = tuple(_anjing_badan.scale)
_anjing_telinga = [(c, tuple(c.rotation_euler))
                   for c in ANJING.children_recursive
                   if c.name.startswith("anjing_telinga")]
_anjing_kepala = [c for c in ANJING.children
                  if c.name.startswith("anjing_kepala")][0]

_anjing_ekor = [c for c in ANJING.children if c.name.startswith("anjing_ekor")]
def anjing_update(tg):
    napas_a = math.sin(tg * 2.1)           # napas tidur terbaca
    _anjing_badan.scale = (_anjing_badan_base[0] * (1 + 0.030 * napas_a),
                           _anjing_badan_base[1],
                           _anjing_badan_base[2] * (1 + 0.075 * napas_a))
    _anjing_kepala.rotation_euler = (math.sin(tg * 2.1 + 0.4) * 0.035, 0,
                                     math.sin(tg * 0.5) * 0.05)
    for ek in _anjing_ekor:   # ekor mengibas pelan dalam tidur
        ek.rotation_euler = (0, 0, math.sin(tg * 2.6) * 0.22)
    for k, (o, base) in enumerate(_anjing_telinga):
        # kedutan telinga sesekali (envelope sempit berkala)
        kedut = bump((tg * 0.22 + k * 0.47) % 1.0, 0.5, 0.12)
        o.rotation_euler = (base[0] + math.sin(tg * 30 + k) * 0.26 * kedut,
                            base[1], base[2])

# ---------- manusia: jalan santai kontinu, fase dari jarak ----------
def manusia_pose(r, s, v, tg):
    """Pose dasar berdiri/jalan; gestur ditimpa gerak() sesudahnya.
    Cadence = v/stride 0,27 m (~1,6 langkah/dtk saat v 0,43, lugas).
    Gerak luwes gaya pepaya Asal Mula (Yang Mulia 19 Des 20:15 WIB,
    prinsip gerak_* gaya_asalmula.py): lengan berayun berlawanan kaki,
    badan condong + bob, kepala bergoyang dengan jeda; diam pun hidup
    (napas + goyang halus). Pivot lengan tetap di bahu menyatu."""
    G.pose_berdiri(r); d = G._parts(r)
    amp = min(1.0, abs(v) / 0.42)
    if amp > 0.03:
        ph = math.pi * s / 0.27
        fase, kos = math.sin(ph), math.cos(ph)
        d["kaki_kiri"].rotation_euler = (math.radians(42 * fase * amp), 0, 0)
        d["kaki_kanan"].rotation_euler = (math.radians(-42 * fase * amp), 0, 0)
        d["lengan_kiri"].rotation_euler = (math.radians(-38 * fase * amp), 0, math.radians(9))
        d["lengan_kanan"].rotation_euler = (math.radians(38 * fase * amp), 0, math.radians(-9))
        d["badan"].location = (0, 0, 0.55 + (0.048 * abs(kos) - 0.016) * amp)
        d["badan"].rotation_euler = (math.radians(9 * amp), 0,
                                     math.radians(6 * fase * amp))
        d["kepala"].rotation_euler = (
            math.radians(-4 * amp + 5 * math.sin(ph - 0.7) * amp), 0,
            math.radians(-7.5 * fase * amp))
    else:  # diam hidup: napas, goyang halus, lengan ikut bernapas
        napas_ = math.sin(tg * 2 * math.pi * 0.42)
        d["badan"].location = (0, 0, 0.55 + 0.015 * napas_)
        d["badan"].scale = (1 + 0.020 * napas_, 1 + 0.020 * napas_,
                            1 - 0.016 * napas_)
        d["badan"].rotation_euler = (0, 0, math.radians(3.2 * math.sin(tg * 1.5)))
        d["kepala"].rotation_euler = (
            math.radians(4.5 * math.sin(tg * 1.15 + 1.0)), 0,
            math.radians(7.5 * math.sin(tg * 0.95)))
        ayun = math.sin(tg * 2 * math.pi * 0.42 + 0.6)
        d["lengan_kiri"].rotation_euler = (math.radians(10 * ayun), 0, math.radians(6))
        d["lengan_kanan"].rotation_euler = (math.radians(-10 * ayun), 0, math.radians(-6))
    return amp

def manusia_update(tg):
    """Posisi absolut Lastri + Wiryo di jalur masing-masing."""
    lastri, wiryo = root("lastri"), root("wiryo")
    if tg >= T13:   # sejak hari itu: Lastri menunggu teras rumahnya
        lastri.location = (4.95, -21.6, 0.02)
        wiryo.location = (3.35, -20.25, 0.02)
        manusia_pose(lastri, 0.0, 0.0, tg)
        manusia_pose(wiryo, 0.0, 0.0, tg)
        return 0.0, 0.0
    s_l, v_l = _s_lastri(tg), _turunan(_s_lastri, tg)
    s_w, v_w = _s_wiryo(tg), _turunan(_s_wiryo, tg)
    (x_l, y_l, z_l), head_l = JALUR_LASTRI.pos(s_l)
    (x_w, y_w, z_w), head_w = JALUR_WIRYO.pos(s_w)
    geser = _x_wiryo(tg)   # Wiryo menepi memberi jalan di pematang
    lastri.location = (x_l, y_l, z_l)
    wiryo.location = (x_w + geser, y_w, z_w - 0.10 * _ss(geser / 1.35))
    amp_l = manusia_pose(lastri, s_l, v_l, tg)
    amp_w = manusia_pose(wiryo, s_w, v_w, tg)
    # arah hadap jalan mengikuti jalur; diam menonton diatur gerak()
    if v_l > 0.05:
        lastri.rotation_euler = (0, 0, math.radians(head_l))
    if v_w > 0.05:
        wiryo.rotation_euler = (0, 0, math.radians(head_w))
    return amp_l, amp_w

# ---------- hidup global per frame ----------
def hidup(tg):
    if ARUS:
        ARUS.inputs["Location"].default_value = (0.0, tg * 0.85, 0.0)
    for o, x0, y0, v in BUSA:
        y = ((y0 - tg * v + 20) % 20) - 20
        o.location = (x0 + math.sin(tg * 1.7 + y0) * 0.05, y,
                      0.065 + math.sin(tg * 3.1 + y0 * 2) * 0.003)
    for o, base, x, y in PADI:
        g = math.sin(tg * 2.7 + x * 0.55 + y * 0.38) * 0.068 \
            + math.sin(tg * 5.1 + x * 1.3) * 0.024
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    for o, base, x, y in RUMPUT:
        g = math.sin(tg * 3.2 + x * 0.9 + y * 0.7) * 0.046 \
            + math.sin(tg * 5.6 + x * 1.7) * 0.016
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    for i, (o, base, x, y) in enumerate(PISANG_DAUN):
        g = math.sin(tg * 2.3 + i * 0.83 + x * 0.4 + y * 0.3) * 0.026 \
            + math.sin(tg * 4.0 + i * 1.71) * 0.012
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7, base[2])
    if SINGKONG_DAUN:   # daun menjari bergoyang halus sepoi-sepoi
        SINGKONG_DAUN.rotation_euler = (
            math.sin(tg * 2.1) * 0.014 + math.sin(tg * 3.8) * 0.006,
            math.sin(tg * 1.7 + 1.2) * 0.014, 0)
    if BERINGIN_KANOPI:
        BERINGIN_KANOPI.rotation_euler = (math.sin(tg * 0.9) * 0.006,
                                          math.sin(tg * 0.7 + 1) * 0.006, 0)
    for r, x0 in AWAN:
        r.location.x = -40 + ((x0 + 40 + tg * 0.9) % 84)
    for i, o in enumerate(DAUN):
        jatuh = (tg * 0.24 + i * 0.31) % 1.0
        o.location = (-9.6 + math.sin(tg * 1.8 + i * 2.4) * 1.1 + i * 0.3,
                      -12.5 + math.cos(tg * 1.2 + i) * 1.4 + jatuh * 1.2,
                      2.7 - jatuh * 2.55)
        o.rotation_euler = (tg * 2.4 + i, tg * 1.9, i * 1.3)
    # kupu-kupu: satu di kebun singkong, satu di tepi saluran
    for i, (kr, sayap) in enumerate(KUPU):
        cx, cy, cz = ((-13.2, -6.0, 1.25) if i == 0 else (-9.1, -13.4, 0.85))
        kr.location = (cx + math.sin(tg * 0.53 + i * 2.4) * 1.5,
                       cy + math.cos(tg * 0.41 + i * 1.7) * 1.8,
                       cz + math.sin(tg * 1.9 + i) * 0.22)
        kr.rotation_euler = (0, 0, math.sin(tg * 0.53 + i * 2.4) * 0.9)
        kepak = math.sin(tg * 22 + i * 2.0) * 0.95
        for o, sx in sayap:
            o.rotation_euler = (0, kepak * sx, 0)
    for i, (o, base, bs) in enumerate(KUNANG):
        o.location = (base[0] + math.sin(tg * 0.8 + i * 2.1) * 0.35,
                      base[1] - 17.5 + math.cos(tg * 0.63 + i * 1.7) * 0.35,
                      base[2] + math.sin(tg * 1.4 + i) * 0.16)
        s = 0.38 + 0.25 * (0.5 + 0.5 * math.sin(tg * 2.6 + i * 1.9))
        o.scale = (bs[0] * s, bs[1] * s, bs[2] * s)
    if BURUNG and not BURUNG.hide_render:
        BURUNG.location = (-26 + ((tg * 2.4) % 46), -4 + math.sin(tg * 0.5) * 2,
                           7.5 + math.sin(tg * 1.1) * 0.4)
        BURUNG.rotation_euler = (0, 0, math.radians(-90))
    for i, (o, base) in enumerate(SAYAP_BASE):
        flap = math.sin(tg * 12 + i) * 0.55
        o.rotation_euler = (base[0], base[1] + flap * (1 if i % 2 == 0 else -1), base[2])

# ---------- ekspresi + gestur per shot (terbaca medium) ----------
def gerak(jenis, t, u, nama, tg):
    lastri, wiryo = root("lastri"), root("wiryo")
    KEPALA_TUA_YAW[0] = 0.0
    KEPAK_SAYAP[0] = 1.0 if jenis in ("membelok", "main_air", "naik_pematang") else 0.0
    # arah hadap dasar diam menonton = 3/4 ke kamera; saat berjalan
    # arah jalur dari manusia_update dipertahankan untuk jenis jalan
    if jenis not in ("mengikuti", "mengintip", "menyeberang", "setapak"):
        lastri.rotation_euler = (0, 0, math.radians(24))
        wiryo.rotation_euler = (0, 0, math.radians(20))
    if jenis == "wiryo_diam":
        # kamera menyamping ~80 derajat: badan ikut berputar sebagian
        yaw_k = 24 - 62 * _ss(min(1.0, u * 1.15))
        lastri.rotation_euler = (0, 0, math.radians(yaw_k))
        wiryo.rotation_euler = (0, 0, math.radians(yaw_k - 6))
        # langkah kecil gelisah bertanya (jarak antar karakter tetap >=1,35 m)
        lastri.location.x += math.sin(u * math.pi * 3) * 0.13
        lastri.location.z += abs(math.sin(u * math.pi * 3)) * 0.035
    G.set_expr(lastri, "senyum"); G.set_expr(wiryo, "senyum")
    if jenis == "lastri_heran":
        # heran: alis naik mulut O, garuk kepala -> tangan ke mulut
        G.set_expr(lastri, "kaget")
        if u < 0.5:
            garuk_kepala(lastri, _ss(u * 3))
            kepala(lastri, tunduk=2, miring=13, toleh=-6)
        elif u < 0.78:
            tangan_mulut(lastri, bump(u, 0.64, 0.20))
            kepala(lastri, tunduk=4, miring=-12, toleh=-8)
        else:
            tunjuk(lastri, _ss((u - 0.78) * 4.5))
            kepala(lastri, tunduk=6, miring=8, toleh=-24)
        condong(lastri, 7 * bump(u, 0.55)); napas(lastri, t)
    elif jenis == "lastri_tertawa":
        if u < 0.72:
            tertawa_besar(lastri, t, bump(u, 0.36, 0.40))
            kepala(lastri, tunduk=-9, miring=11 * math.sin(t * 7.2), toleh=-14)
        else:
            G.set_expr(lastri, "senyum"); tunjuk(lastri, _ss((u - 0.72) * 3.5))
            kepala(lastri, tunduk=6, toleh=-26)
    elif jenis == "wiryo_senyum":
        lastri.rotation_euler = (0, 0, math.radians(48))
        wiryo.rotation_euler = (0, 0, math.radians(44))
        # bahagia senyum lebar + blush, diam tidak menjawab, angguk pelan
        tangan_dada(wiryo, 0.55 + 0.45 * bump(u, 0.5))
        kepala(wiryo, tunduk=5 + 11 * bump(u, 0.42, 0.20) + 11 * bump(u, 0.72, 0.20),
               miring=7, toleh=-14)
        lastri.location.x += math.sin(u * math.pi * 2) * 0.12
        lastri.location.z += abs(math.sin(u * math.pi * 2)) * 0.03
        napas(wiryo, t, 0.7)
        G.set_expr(lastri, "kaget" if u < 0.45 else "senyum")
        kepala(lastri, tunduk=2, miring=-11, toleh=18)
        if bump(u, 0.7) > 0.05:
            bahu_angkat(lastri, bump(u, 0.7, 0.22) * 0.8)
    elif jenis == "wiryo_diam":
        # Lastri bertanya, Wiryo tetap senyum diam mengangguk
        G.set_expr(lastri, "kaget" if u < 0.55 else "senyum")
        angkat_tangan(lastri, 0.65 + 0.35 * bump(u, 0.45))
        kepala(lastri, tunduk=-8 + 8 * bump(u, 0.75), miring=-9, toleh=16)
        condong(lastri, 8 * bump(u, 0.45))
        tangan_dada(wiryo, 0.7)
        kepala(wiryo, tunduk=6 + 10 * bump(u, 0.68), miring=5, toleh=-18)
        napas(wiryo, t, 0.7)
    elif jenis in ("mengikuti", "mengintip"):
        pass   # arah hadap jalur dipertahankan
        if jenis == "mengikuti":
            G.set_expr(lastri, "kaget" if u < 0.35 else "senyum")
            tangan_dahi(lastri, bump(u, 0.55, 0.34))
            kepala(lastri, tunduk=4, miring=-7, toleh=-24)
            condong(lastri, 9 * bump(u, 0.5))
        else:
            G.set_expr(lastri, "kaget")
            tangan_dahi(lastri, 0.85)
            kepala(lastri, tunduk=7, miring=10, toleh=-26)
            condong(lastri, 12)
        # Wiryo menepi senyum, melambai kecil membiarkan Lastri lewat
        kepala(wiryo, tunduk=4 + 8 * bump(u, 0.6), miring=6, toleh=-10)
        if bump(u, 0.55) > 0.05:
            lambai(wiryo, t, bump(u, 0.55) * 0.7)
    elif jenis in ("tua_berhenti", "tua_menoleh", "membelok"):
        if jenis == "tua_berhenti":
            KEPALA_TUA_YAW[0] = 28 * _ss((u - 0.55) / 0.45)
            G.set_expr(lastri, "kaget")
            tangan_mulut(lastri, bump(u, 0.55, 0.34))
            kepala(lastri, tunduk=5, miring=-9, toleh=-22)
        elif jenis == "tua_menoleh":
            # bebek tua menoleh ke anjing di jalan depan (timur laut)
            KEPALA_TUA_YAW[0] = 28 + 60 * _ss((u - 0.12) / 0.38) \
                - 51 * _ss((u - 0.78) / 0.22)
            G.set_expr(lastri, "kaget" if u < 0.6 else "senyum")
            tangan_dahi(lastri, bump(u, 0.45, 0.36))
            kepala(lastri, tunduk=3, miring=11, toleh=-18)
        else:
            KEPALA_TUA_YAW[0] = 37 * (1 - _ss(u / 0.5))
            if 0.3 < u < 0.78:
                tertawa_besar(lastri, t, bump(u, 0.54, 0.30) * 0.85)
            else:
                G.set_expr(lastri, "senyum"); tunjuk(lastri, bump(u, 0.2, 0.24))
            kepala(lastri, tunduk=8, toleh=-24)
        condong(lastri, 8 * bump(u, 0.5))
    elif jenis in ("main_air", "minum_orbit", "naik_pematang"):
        if jenis == "main_air":
            if 0.25 < u < 0.8:
                tertawa_besar(lastri, t, bump(u, 0.52, 0.34))
            else:
                G.set_expr(lastri, "senyum"); tunjuk(lastri, bump(u, 0.15, 0.2))
        elif jenis == "minum_orbit":
            G.set_expr(lastri, "senyum")
            tangan_dada(lastri, bump(u, 0.55, 0.36))
            kepala(lastri, tunduk=12 + 8 * bump(u, 0.7), miring=7, toleh=-20)
        else:
            G.set_expr(lastri, "senyum")
            lambai(lastri, t, bump(u, 0.55, 0.34) * 0.8)
            kepala(lastri, tunduk=6 + 9 * bump(u, 0.75), toleh=-22)
        if jenis == "main_air":
            kepala(lastri, tunduk=10, toleh=-24)
        condong(lastri, 7 * bump(u, 0.5))
    elif jenis == "pilihan":
        # pilihan jalan terbaca: pintas aspal terhalang anjing tidur
        # vs memutar pematang; Lastri heran, Wiryo senyum diam
        G.set_expr(lastri, "kaget")
        tangan_dahi(lastri, bump(u, 0.5, 0.38))
        kepala(lastri, tunduk=3, miring=-10, toleh=-24 + 30 * _ss(u))
        condong(lastri, 8 * bump(u, 0.5))
        tangan_dada(wiryo, 0.65)
        kepala(wiryo, tunduk=5 + 8 * bump(u, 0.65), miring=6, toleh=-18)
        napas(wiryo, t, 0.7)
    elif jenis in ("menyeberang", "setapak"):
        # mengikuti rombongan menyeberang saluran/aspal selatan anjing
        G.set_expr(lastri, "senyum")
        tangan_dada(lastri, 0.5 + 0.5 * bump(u, 0.5, 0.36))
        kepala(lastri, tunduk=8, miring=-7, toleh=-20)
        kepala(wiryo, tunduk=6 + 8 * bump(u, 0.65), miring=5, toleh=-16)
    elif jenis in ("kandang_cu", "antre", "masuk", "dalam_kandang"):
        # Wiryo senyum mengantar bebek masuk, Lastri bahagia menonton
        kepala(wiryo, tunduk=8 + 10 * bump(u, 0.6), miring=5, toleh=-20)
        if jenis == "masuk":
            lambai(wiryo, t, bump(u, 0.5, 0.38) * 0.85)
        elif jenis == "kandang_cu":
            tunjuk(wiryo, bump(u, 0.45, 0.36) * 0.85)
        else:
            tangan_dada(wiryo, 0.6 + 0.4 * bump(u, 0.55))
        napas(wiryo, t, 0.7)
        G.set_expr(lastri, "senyum")
        tangan_dada(lastri, bump(u, 0.6, 0.36))
        kepala(lastri, tunduk=9 + 9 * bump(u, 0.72), miring=-7, toleh=-22)
        napas(lastri, t, 0.8)
    elif jenis == "kaget":
        # kaget: alis naik mulut O, tangan ke mulut, badan mundur;
        # frame bergetar +-0,3 dtk di kamera_anim (hanya momen ini)
        if u < 0.68:
            G.set_expr(lastri, "kaget")
            # lompat kaget kecil + dua tangan terangkat, lalu tangan ke mulut
            lastri.location.z += bump(u, 0.20, 0.16) * 0.15
            if u < 0.34:
                angkat_dua_tangan(lastri, _ss(u * 5))
            else:
                tangan_mulut(lastri, _ss((u - 0.34) * 4))
            kepala(lastri, tunduk=-12, miring=-10, toleh=-12)
            condong(lastri, -12 * _ss(u * 3))
        else:
            G.set_expr(lastri, "senyum")
            tangan_dada(lastri, _ss((u - 0.68) * 3))
            kepala(lastri, tunduk=4, miring=9, toleh=-10)
        tangan_dada(wiryo, 0.65)
        kepala(wiryo, tunduk=5 + 9 * bump(u, 0.75), miring=6, toleh=-16)
    elif jenis == "tertawa_besar":
        tertawa_besar(lastri, t, 0.35 + 0.65 * bump(u, 0.45, 0.48))
        kepala(lastri, tunduk=-9, miring=11 * math.sin(t * 7.2), toleh=-8)
        if 0.2 < u < 0.75:   # Wiryo ikut tertawa kecil
            k = bump(u, 0.48, 0.34)
            G.set_expr(wiryo, "tertawa"); angkat_tangan(wiryo, k)
            kepala(wiryo, tunduk=-7 * k, miring=9 * math.sin(t * 6.8) * k, toleh=-12)
            d = G._parts(wiryo)
            d["badan"].scale = (1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.03 * k)
        else:
            G.set_expr(wiryo, "senyum"); tangan_dada(wiryo, 0.7)
            kepala(wiryo, tunduk=6 + 9 * bump(u, 0.88, 0.16), miring=5, toleh=-14)
    elif jenis in ("menunggu", "lewat_sore", "penutup_atas"):
        if jenis == "menunggu":
            G.set_expr(lastri, "senyum")
            tangan_dahi(lastri, bump(u, 0.5, 0.38))
            kepala(lastri, tunduk=2, miring=8, toleh=-30 + 18 * _ss(u))
            napas(lastri, t, 0.8)
        elif jenis == "lewat_sore":
            if 0.35 < u < 0.85:
                tertawa_besar(lastri, t, bump(u, 0.6, 0.32) * 0.9)
            else:
                G.set_expr(lastri, "senyum"); lambai(lastri, t, bump(u, 0.2, 0.24))
            kepala(lastri, tunduk=6, toleh=-26 + 30 * _ss(u))
        else:
            G.set_expr(lastri, "senyum")
            tangan_dada(lastri, bump(u, 0.55, 0.36))
            kepala(lastri, tunduk=8, miring=7, toleh=-18)
        kepala(wiryo, tunduk=5 + 8 * bump(u, 0.65), miring=6, toleh=-16)
        if jenis == "lewat_sore":
            lambai(wiryo, t, bump(u, 0.55, 0.36) * 0.8)
        else:
            tangan_dada(wiryo, 0.6)
        napas(wiryo, t, 0.7)

# ---------- kamera kata pemicu Bebek V2 ----------
GETAR_KAGET = {"12a_lastri_kaget": 0.20}   # hanya momen kaget, +-0,45 dtk

def _titik_bebek(i):
    x, y = POS_BEBEK[i]
    return Vector((x, y, 0.30))

def _titik_manusia(nama):
    lp = root(nama).location
    return Vector((lp.x, lp.y, 0.85))

def _campur(a, b, k):
    return a.lerp(b, k)

# jenis -> (anchor, sudut kamera derajat, jarak, tinggi kamera)
# sudut 0 = kamera di selatan subjek, +90 = di timur, -90 = di barat.
# Slide cepat: 22% pertama shot sudut menyapu 34 derajat + jarak
# menyusut 1,30x -> 1,0x, sesudah itu hold (tracking subjek bergerak).
# Orbit prop kecil: sudut menyapu 75-85 derajat sepanjang shot.
_KAMERA = {
    "bebek_cu":      ("bebek1", 55, 4.6, 3.60, "orbit"),
    "singkong":      ("bebek0", 48, 5.2, 3.80, "slide"),
    "singkong_cu":   ("bebek1", 48, 4.8, 3.60, "orbit"),
    "saluran":       ("bebek0", 62, 3.4, 1.35, "slide"),
    "saluran_orbit": ("bebek0", 92, 2.8, 1.15, "orbit"),
    "lastri_heran":  ("lastri", 20, 3.6, 1.60, "slide"),
    "lastri_tertawa": ("lastri", 20, 3.6, 1.60, "slide"),
    "wiryo_senyum":  ("berdua", 18, 6.4, 1.90, "slide"),
    "wiryo_diam":    ("berdua", -38, 6.4, 1.90, "samping"),
    "mengikuti":     ("lastri", -52, 5.6, 1.95, "slide"),
    "mengintip":     ("lastri", -48, 5.2, 1.85, "slide"),
    "anjing":        ("anjing", 38, 3.0, 1.20, "orbit"),
    "tua_berhenti":  ("bebek0", 36, 3.0, 1.25, "slide"),
    "tua_menoleh":   ("bebek0", 96, 2.9, 1.20, "orbit"),
    "membelok":      ("bebek2", 52, 4.3, 1.70, "slide"),
    "main_air":      ("bebek1", 24, 3.8, 1.45, "slide"),
    "minum_orbit":   ("bebek0", -18, 3.1, 1.30, "orbit"),
    "naik_pematang": ("bebek0", -48, 5.2, 1.90, "slide"),
    "menyeberang":   ("bebek0", 35, 7.0, 2.10, "slide"),
    "setapak":       ("bebek0", 35, 7.2, 2.10, "slide"),
    "antre":         ("bebek0", -30, 5.0, 2.00, "slide"),
    "masuk":         ("bebek0", -30, 4.8, 2.00, "slide"),
    "dalam_kandang": ("bebek0", -58, 3.4, 2.30, "slide"),
    "kaget":         ("berdua_lastri", 16, 5.4, 1.75, "slide"),
    "tertawa_besar": ("berdua_lastri", 16, 5.4, 1.75, "slide"),
}

def kamera_anim(jenis, u, loc, target, lens, nama, tg, dur):
    if nama == "01a_sawah_gembala_sore":
        anchor, sudut, jarak, tinggi, mode = _titik_bebek(2), 42, 5.6, 4.60, "slide"
    elif nama == "01b_bebek_keluar_petak":
        anchor, sudut, jarak, tinggi, mode = _titik_bebek(0), 42, 5.2, 4.20, "slide"
    elif jenis == "pilihan":
        # perbandingan Bebek V2: bebek tua CU -> slide cepat ke anjing
        # tidur di aspal jalan depan -> hold anjing besar di frame
        k = _ss((u - 0.14) / 0.24)
        anchor = _campur(_titik_bebek(0), Vector((0.0, -14.2, 0.30)), k)
        sudut, jarak, tinggi, mode = 34, 3.6, 1.60, "slide"
    elif jenis == "kandang_cu":
        # bebek besar foreground, kandang seng/bambu tujuan di belakangnya
        anchor = _titik_bebek(0)
        sudut, jarak, tinggi, mode = -30, 6.8, 2.70, "slide"
    elif jenis == "menunggu":
        # Lastri teras besar + rombongan pulang di halaman belakangnya
        anchor = _campur(_titik_manusia("lastri"), _titik_bebek(0), 0.38)
        sudut, jarak, tinggi, mode = -28, 6.5, 2.10, "slide"
    elif jenis == "lewat_sore":
        anchor = _campur(_titik_bebek(0), _titik_manusia("lastri"), 0.34)
        sudut, jarak, tinggi, mode = -40, 6.5, 2.20, "slide"
    elif jenis == "penutup_atas":
        # lanskap sore zoom-out dari atas, manusia+bebek tetap besar
        anchor = Vector((5.5, -19.7, 0.45))
        e = _ss(u)
        sudut, jarak, tinggi, mode = -26, 5.0 + 2.0 * e, 2.1 + 1.5 * e, "hold"
    else:
        kunci, sudut, jarak, tinggi, mode = _KAMERA[jenis]
        if kunci.startswith("bebek"):
            anchor = _titik_bebek(int(kunci[-1]))
        elif kunci == "lastri":
            anchor = _titik_manusia("lastri")
        elif kunci == "anjing":
            anchor = Vector((0.0, -14.2, 0.30))
        elif kunci == "berdua":
            anchor = _campur(_titik_manusia("lastri"),
                             _titik_manusia("wiryo"), 0.5)
        else:   # berdua_lastri: Lastri dominan, Wiryo tetap masuk frame
            anchor = _campur(_titik_manusia("lastri"),
                             _titik_manusia("wiryo"), 0.36)
    if mode == "orbit":        # prop kecil dikitari ~80 derajat
        e = _ss(u)
        sudut_now = sudut - 80 * (1 - e)
        jarak_now = jarak * (1.16 - 0.16 * e)
    elif mode == "samping":    # tanpa objek: menyamping ~84 derajat lalu hold
        e = _ss(min(1.0, u * 1.15))
        sudut_now = sudut - 60 * (1 - e)
        jarak_now = jarak * (1.14 - 0.14 * e)
    elif mode == "slide":      # slide cepat 22% pertama lalu hold/tracking
        e = 1 - (1 - min(1.0, u / 0.22)) ** 3
        sudut_now = sudut - 34 * (1 - e)
        jarak_now = jarak * (1.30 - 0.30 * e)
    else:
        sudut_now, jarak_now = sudut, jarak
    a = math.radians(sudut_now)
    pos = anchor + Vector((math.sin(a) * jarak_now,
                           -math.cos(a) * jarak_now, 0))
    pos.z = tinggi
    target = anchor
    if nama in GETAR_KAGET:
        dt = (u - GETAR_KAGET[nama]) * dur
        if abs(dt) < 0.22:
            env = (1 - abs(dt) / 0.22) ** 1.5
            pos = pos + Vector((math.sin(tg * 95) * 0.034 * env, 0,
                                math.cos(tg * 83) * 0.022 * env))
    cam.location = pos; cam.data.lens = lens
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
    if nama in GETAR_KAGET:
        dt = (u - GETAR_KAGET[nama]) * dur
        if abs(dt) < 0.22:
            env = (1 - abs(dt) / 0.22) ** 1.5
            cam.rotation_euler.z += math.sin(tg * 90) * 0.016 * env

# sembunyikan objek jauh per shot (render ringan, seperti still)
_HIDE_AWAL = {o.name: o.hide_render for o in bpy.data.objects}
_KHUSUS = ("AM_", "bebek_", "anjing_", "kandang_", "selokan_",
           "kebun_singkong", "singkong_", "jalan_belakang", "burung",
           "kunang", "riak_air_asli", "busa_arus", "awan", "daun_jatuh",
           "kupu_", "cipratan_", "ikan_", "riak_")
def culling(loc):
    for o in bpy.data.objects:
        anc, khusus = o, False
        while anc:
            if anc.name.startswith(_KHUSUS):
                khusus = True; break
            anc = anc.parent
        if khusus:
            continue
        if o.type == 'MESH':
            d = (o.matrix_world.translation - Vector(loc)).length
            o.hide_render = _HIDE_AWAL.get(o.name, False) or (
                d > 48 and 'gunung' not in o.name.lower()
                and 'tanah' not in o.name.lower())

# ---------- slim blend mandiri untuk release GitHub ----------
def slim():
    simpan_aktor = ("AM_lastri", "AM_wiryo")
    for o in list(bpy.data.objects):
        if o.name.startswith("AM_"):
            anc, keep = o, False
            while anc:
                if anc.name in simpan_aktor:
                    keep = True; break
                anc = anc.parent
            if not keep:
                bpy.data.objects.remove(o, do_unlink=True); continue
        if o.name == "Kamera_AM" or "gunung" in o.name.lower():
            continue
        d = math.hypot(o.location.x + 2, o.location.y + 14)
        if d > 58 and o.type == 'MESH' and not o.name.startswith("tanah"):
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
    tujuan = os.path.join(BASE, "slim_desa_bebek.blend")
    bpy.ops.wm.save_as_mainfile(filepath=tujuan, compress=True)
    print("SLIM", tujuan, os.path.getsize(tujuan),
          "objek", len(bpy.data.objects), flush=True)

# ---------- render ----------
def _render_satu(f, tl, aktif_ref, outdir):
    nama, jenis, setup, loc, target, lens, s0, s1 = next(
        x for x in tl if x[6] <= f <= x[7])
    if nama != aktif_ref[0]:
        aktif_ref[0] = nama; setup(); culling(loc)
        print("SHOT", nama, s0, s1, flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS
    tg = f / FPS
    hidup(tg)
    manusia_update(tg)
    gerak(jenis, t, u, nama, tg)
    setup()   # set_expr di gerak tidak boleh memunculkan aktor tersembunyi
    bebek_update(tg)
    anjing_update(tg)
    kamera_anim(jenis, u, loc, target, lens, nama, tg, (s1 - s0 + 1) / FPS)
    scene.frame_set(f)
    scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
    bpy.ops.render.render(write_still=True)
    print("FRAME", f, nama, flush=True)

def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = lebar, int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][7]
    print("TOTAL_FRAME", total, flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        _render_satu(f, tl, aktif, outdir)

def render_frames(daftar, outdir, samples=8, lebar=540):
    """Render frame uji tersebar (QA lokal), urutan bebas."""
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = lebar, int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline()
    aktif = [None]
    for f in sorted(set(daftar)):
        _render_satu(f, tl, aktif, outdir)

def cek_jarak():
    """Bukti anti-tembus: jarak minimum antar aktor sepanjang timeline.
    Matematika jalur/kunci yang sama dengan animasi (tanpa pose/render)."""
    tl = timeline()
    min_ll = (9e9, 0); min_lb = (9e9, 0); min_bb = (9e9, 0)
    for nama, jenis, setup, loc, target, lens, s0, s1 in tl:
        for f in range(s0, s1 + 1, 4):
            u = (f - s0) / max(1, (s1 - s0)); tg = f / FPS
            if tg >= T13:
                lp = (4.95, -21.6); wp = (3.35, -20.25)
            else:
                (lx, ly, _z), _h = JALUR_LASTRI.pos(_s_lastri(tg))
                (wx, wy, _z), _h = JALUR_WIRYO.pos(_s_wiryo(tg))
                if jenis == "wiryo_diam":
                    lx += math.sin(u * math.pi * 3) * 0.13
                if jenis == "wiryo_senyum":
                    lx += math.sin(u * math.pi * 2) * 0.12
                lp = (lx, ly); wp = (wx + _x_wiryo(tg), wy)
            d = math.hypot(lp[0] - wp[0], lp[1] - wp[1])
            if d < min_ll[0]:
                min_ll = (d, f)
            s_lead = s_pemimpin(tg); jarak = jarak_bebek(tg)
            pos = []
            for i in range(8):
                s_i = s_lead - i * jarak
                (x, y, _z), heading = JALUR_BEBEK.pos(s_i)
                lat = 0.11 if i % 2 else -0.09
                if s_i > JALUR_BEBEK.cum[16]:
                    lat *= 0.35
                a = math.radians(heading)
                pos.append((x + lat * math.cos(a), y + lat * math.sin(a)))
            for i in range(8):
                for hx, hy in (lp, wp):
                    d = math.hypot(pos[i][0] - hx, pos[i][1] - hy)
                    if d < min_lb[0]:
                        min_lb = (d, f)
                for j in range(i + 1, 8):
                    d = math.hypot(pos[i][0] - pos[j][0],
                                   pos[i][1] - pos[j][1])
                    if d < min_bb[0]:
                        min_bb = (d, f)
    print("CEK_JARAK lastri_wiryo %.3f @f%d manusia_bebek %.3f @f%d "
          "bebek_bebek %.3f @f%d" % (min_ll[0], min_ll[1], min_lb[0],
          min_lb[1], min_bb[0], min_bb[1]), flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "slim":
    slim()
elif args and args[0] == "render":
    render(int(args[1]), int(args[2]), args[3],
           int(args[4]) if len(args) > 4 else 16,
           int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "frames":
    render_frames([int(x) for x in args[4].split(",")], args[1],
                  int(args[2]), int(args[3]))
elif args and args[0] == "cek":
    cek_jarak()
elif args and args[0] == "total":
    print("TOTAL_FRAME", timeline()[-1][7])
print("ANIMASI_SELESAI")
