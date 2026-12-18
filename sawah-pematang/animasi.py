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

# ---------- air mengalir: material arus bergerak ----------
def material_air_mengalir():
    """Ganti AM_AirHijauKeruh jadi air berarus TEMBUS PANDANG (koreksi
    Yang Mulia 19 Des: ikan di bawah permukaan tapi tetap terlihat):
    pita noise memanjang searah saluran (Y) yang digeser tiap frame
    (mapping), kilau voronoi ikut bergerak, riak halus dari bump noise,
    lalu dicampur Transparent BSDF dominan agar ikan terendam terbaca
    jelas dari atas/samping. Arus ke selatan (-Y)."""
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
    ramp.color_ramp.elements[0].color = (0.30, 0.62, 0.60, 1)   # teal jernih
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.52, 0.80, 0.74, 1)   # hijau jernih terang
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.location = (-480, -180)
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs["Scale"].default_value = 7.0
    ramp2 = nt.nodes.new("ShaderNodeValToRGB"); ramp2.location = (-220, -180)
    ramp2.color_ramp.elements[0].position = 0.0
    ramp2.color_ramp.elements[0].color = (0.85, 0.97, 0.94, 1)  # kilau tepi sel
    ramp2.color_ramp.elements[1].position = 0.16
    ramp2.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1)
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.location = (60, 60)
    mix.blend_type = 'ADD'; mix.inputs[0].default_value = 0.10
    bump = nt.nodes.new("ShaderNodeBump"); bump.location = (120, -220)
    bump.inputs["Strength"].default_value = 0.16
    bump.inputs["Distance"].default_value = 0.06
    # tembus pandang: fac MixShader 0,30 = 70% shader pertama
    # (transparan), 30% permukaan berarus berkilau, jadi ikan di
    # bawah permukaan tetap terbaca bentuk + geraknya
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

# ---------- saluran diperdalam: ikan terendam penuh di bawah permukaan --
# Permukaan air saluran z=0,06, dasar lama z atas 0,02 (kedalaman cuma
# 4 cm) sehingga ikan lama z 0,10-0,11 melayang DI ATAS air. Dasar
# diturunkan 0,26 (atas -0,24), tepi pematang dipanjangkan ke bawah
# (atas tetap 0,10, bawah -0,26), batu gugus cerita ikut turun agar
# tidak melayang; ikan berenang z sekitar -0,11 (sirip atas 0,045,
# di bawah permukaan 0,06) dan terlihat lewat air tembus pandang.
PERMUKAAN_AIR = 0.06
IKAN_Z = -0.10
_dasar = bpy.data.objects.get("dasar_saluran")
if _dasar:
    _dasar.location.z -= 0.26
for _nama in ("pematang_saluran", "pematang_saluran.001"):
    _p = bpy.data.objects.get(_nama)
    if _p:
        _p.scale.z *= 3.29            # tinggi 0,14 -> 0,46
        _p.location.z = -0.03         # atas 0,20, bawah -0,26
for _nama in ("pematang_sawah", "pematang_sawah.001"):
    _p = bpy.data.objects.get(_nama)
    if _p:
        _p.scale.z *= 1.44            # tinggi 0,18 -> 0,26
        _p.location.z = 0.11          # atas 0,24, bawah -0,02
Z_PEMATANG = 0.20                     # kaki karakter menapak pematang
# bidang tanah_desa z=0 menutupi saluran yang diperdalam + ikan di
# bawahnya: lubangi strip saluran (boolean) agar ikan terendam terlihat
_tanah = bpy.data.objects.get("tanah_desa")
if _tanah:
    bpy.ops.mesh.primitive_cube_add(location=(-10.0, 3.0, 0.0))
    _cut = bpy.context.object; _cut.name = "pemotong_saluran"
    _cut.scale = (0.95, 29.0, 0.3)
    bpy.context.view_layer.objects.active = _tanah
    _mod = _tanah.modifiers.new("lubang_saluran", "BOOLEAN")
    _mod.operation = 'DIFFERENCE'; _mod.object = _cut
    try:
        _mod.solver = 'EXACT'
    except Exception:
        pass
    bpy.ops.object.modifier_apply(modifier=_mod.name)
    bpy.data.objects.remove(_cut, do_unlink=True)
for _o in bpy.data.objects:
    if _o.name.startswith("batu_scan") and _o.type == 'MESH':
        _c = _o.matrix_world.translation
        if -12.0 < _c.x < -8.5 and 2.0 < _c.y < 6.5:
            _o.location.z -= 0.26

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

# slim blend menyimpan busa/awan/daun dari sesi slim (busa lama besar
# seperti bilah putih diam di air) — hapus, buat baru yang benar
for _o in list(bpy.data.objects):
    if _o.name.startswith(("busa_arus", "awan_", "awan_gumpal", "daun_jatuh")):
        bpy.data.objects.remove(_o, do_unlink=True)
BUSA = []
rng = random.Random(11)
m_busa = mat_simple("AM_BusaArus", (0.62, 0.85, 0.83), 0.25, 0.03)
for i in range(18):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6,
        location=(-10.0 + rng.uniform(-0.55, 0.55), rng.uniform(-8, 16), 0.065))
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

# daun pisang bergoyang sepoi-sepoi (koreksi Yang Mulia 19 Des): semua
# mesh pisang bermaterial daun, origin di pangkal rumpun, rotasi halus
# fase berbeda per daun. Batang/jantung/buah tetap.
PISANG_DAUN = []
for _o in bpy.data.objects:
    if "pisang" in _o.name.lower() and _o.type == 'MESH' and any(
            sl.material and "Daun" in sl.material.name
            for sl in _o.material_slots):
        PISANG_DAUN.append((_o, tuple(_o.rotation_euler),
                            _o.matrix_world.translation.x,
                            _o.matrix_world.translation.y))
print("PISANG_DAUN_GOyang", len(PISANG_DAUN), flush=True)

ikan = bpy.data.objects["ikan_kecil_saluran"]
# ikan dicerahkan agar terbaca di bawah air tembus pandang (tidak
# tersamar warna dasar saluran): perak terang, punggung teal cerah,
# garis/sirip oranye menyala tipis
for _nama_mat, _warna, _emit in (
        ("AM_IkanPerak", (0.78, 0.88, 0.86), 0.06),
        ("AM_IkanPunggung", (0.10, 0.45, 0.50), 0.05),
        ("AM_IkanOranye", (1.0, 0.48, 0.08), 0.22),
        ("AM_IkanSirip", (1.0, 0.58, 0.16), 0.18)):
    _m = bpy.data.materials.get(_nama_mat)
    if _m and _m.use_nodes:
        for _nd in _m.node_tree.nodes:
            if _nd.type == 'BSDF_PRINCIPLED':
                _nd.inputs["Base Color"].default_value = (*_warna, 1)
                _nd.inputs["Emission Color"].default_value = (*_warna, 1)
                _nd.inputs["Emission Strength"].default_value = _emit
            if _nd.type == 'VALTORGB':
                _nd.color_ramp.elements[0].color = (*_warna, 1)
                _nd.color_ramp.elements[1].color = (
                    min(1, _warna[0] * 1.15), min(1, _warna[1] * 1.15),
                    min(1, _warna[2] * 1.15), 1)
riak = bpy.data.objects["riak_saluran"]
RIAK_CINCIN = list(riak.children)
# cincin bulat buatan lama TIDAK dipakai lagi (koreksi Yang Mulia
# 19 Des 05:32: riak harus seperti air asli, bukan bulatan begitu
# saja). Diganti mesh permukaan air bergelombang: paket gelombang
# menyebar dari gerakan ikan, cincin tidak sempurna/bergelombang
# tidak beraturan, melebar sambil memudar dan pecah (modulasi sudut
# membuat celah), terbawa arus ke selatan, terang berubah mengikuti
# tinggi gelombang + pantulan cahaya permukaan.
for _c in RIAK_CINCIN:
    _c.hide_render = True
for _o in list(bpy.data.objects):
    if _o.name.startswith("riak_air_asli"):
        bpy.data.objects.remove(_o, do_unlink=True)
import numpy as _np
_RIAK_X0, _RIAK_X1, _RIAK_Y0, _RIAK_Y1, _RIAK_D = -11.02, -9.48, -1.0, 7.5, 0.03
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

def riak_asli_update(tg, pusat, kekuatan, vel=(0.0, 0.0)):
    """Paket gelombang dari ikan: tiap 0,45 dtk ikan melepas paket
    yang menyebar 0,38 m/dtk, panjang gelombang 0,085 m, amplitudo
    memudar dgn umur+jarak, modulasi sudut tak beraturan membuat
    cincin pecah/bercelah, pusat paket terbawa arus ke selatan
    0,16 m/dtk. Alpha+terang vertex mengikuti tinggi gelombang."""
    h = 0.0016 * _np.sin(_RIAK_FX * 34.0 + _RIAK_FY * 21.0 + tg * 5.2) \
        + 0.0012 * _np.sin(_RIAK_FY * 47.0 - tg * 7.0 + _RIAK_FX * 13.0)
    if kekuatan > 0:
        for k in range(9):
            umur = ((tg * 2.2222) % 1.0 + k) / 2.2222
            cx = pusat[0] - vel[0] * umur
            cy = pusat[1] - vel[1] * umur - 0.16 * umur   # terbawa arus
            dx, dy = _RIAK_FX - cx, _RIAK_FY - cy
            r = _np.sqrt(dx * dx + dy * dy) + 1e-6
            rad = 0.38 * umur
            lebar = 0.045 + 0.11 * umur
            env = _np.exp(-((r - rad) / lebar) ** 2) \
                * _np.exp(-umur * 1.15) * _np.exp(-r * 0.55)
            th = _np.arctan2(dy, dx)
            mod = 0.30 + 0.70 * _np.maximum(0.0,
                    _np.sin(3 * th + k * 2.71 + umur * 2.3)) ** 1.5 \
                * (0.55 + 0.45 * _np.sin(5 * th - k * 1.37 + umur * 3.1))
            h = h + 0.021 * kekuatan * env * mod \
                * _np.sin(6.28318 * (r - rad) / 0.12)
    tepi = _np.clip((_RIAK_FX - _RIAK_X0) / 0.18, 0, 1) \
        * _np.clip((_RIAK_X1 - _RIAK_FX) / 0.18, 0, 1)
    alpha = _np.clip(_np.abs(h) * 68.0, 0.0, 0.78) * tepi
    terang = _np.clip(0.42 + h * 85.0, 0.0, 1.0)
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

def aset(ikan_on=False, burung=False, kunang=False, riak_on=None):
    for nama, on in (("ikan_kecil_saluran", ikan_on),
                     ("burung_sore_sawah", burung), ("kunang_senja_sawah", kunang)):
        r = bpy.data.objects[nama]
        for o in [r] + list(r.children_recursive):
            o.hide_render = not on
    for o in [riak] + list(riak.children_recursive):
        o.hide_render = True    # bulatan cincin lama tidak dipakai
    RIAK_ASLI.hide_render = not (ikan_on if riak_on is None else riak_on)

def taruh(r, x, y, rotz_deg, z=0.20):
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

# Wajah diperbesar/ditegaskan agar emosi terbaca di shot medium:
# mata lebih besar (kaget paling besar + titik cahaya), alis lebih
# tebal dan naik/turun jelas, mulut lebih lebar/tebal per emosi,
# pipi blush di senyum/tertawa. Berlaku Rahmat, Joko, Sari.
def tegaskan_wajah():
    m_blush = mat_simple("AM_BlushPipi", (0.96, 0.55, 0.52), 0.9, 0.05)
    m_putih = mat_simple("AM_TitikCahayaMata", (1, 1, 1), 0.3, 0.35)
    for nama in ("rahmat", "joko", "sari"):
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

# cangkul bersandar di pematang dekat Rahmat (disebut narator beat 9),
# hanya tampil shot 09a-09c
def buat_cangkul():
    root_c = bpy.data.objects.new("cangkul_rahmat", None)
    scene.collection.objects.link(root_c)
    root_c.location = (-11.08, 4.32, Z_PEMATANG)
    root_c.rotation_euler = (math.radians(24), 0, math.radians(-20))
    m_kayu = mat_simple("AM_KayuCangkul", (0.45, 0.30, 0.16), 0.85)
    m_besi = mat_simple("AM_BesiCangkul", (0.32, 0.34, 0.38), 0.45)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=1.05,
                                        location=(0, 0, 0.52))
    gagang = bpy.context.object; gagang.name = "cangkul_gagang"
    gagang.data.materials.append(m_kayu); gagang.parent = root_c
    gagang.location = (0, 0, 0.52)
    bpy.ops.mesh.primitive_cube_add(location=(0, -0.10, 1.02))
    mata = bpy.context.object; mata.name = "cangkul_mata"
    mata.scale = (0.11, 0.16, 0.015)
    mata.rotation_euler = (math.radians(38), 0, 0)
    mata.data.materials.append(m_besi); mata.parent = root_c
    mata.location = (0, -0.10, 1.02)
    return root_c
CANGKUL = buat_cangkul()

# ---------- shot list: (nama, jenis, setup, kamera loc/target/lens) ----------
# jenis animasi karakter/ikan: jalan, diam, sari, joko_tanya, tunjuk,
# ikan_muncul, ikan_putar, berdua, pulang, penutup, sawah_atas, saluran_cu
SHOTS = []
def shot(nama, jenis, setup, loc, target, lens=42):
    SHOTS.append((nama, jenis, setup, loc, target, lens))

def s_jalan_awal():
    hanya({"rahmat"}); aset(burung=True)
    taruh(root("rahmat"), -11.2, 6.2, 0)
def s_sawah_atas():
    hanya({"rahmat"}); aset(burung=True)
    taruh(root("rahmat"), -11.2, 6.74, 0)
def s_padi_cu():
    hanya({"rahmat"}); aset()
    taruh(root("rahmat"), -11.2, 4.6, 0)
def s_berhenti():
    hanya({"rahmat"}); aset(kunang=True)
    taruh(root("rahmat"), *RAHMAT, 90); pose_diam(root("rahmat"))
def s_saluran_cu():
    hanya({"rahmat"}); aset(kunang=True, riak_on=True)
    taruh(root("rahmat"), *RAHMAT, 90); pose_diam(root("rahmat"))
def s_sari():
    hanya({"rahmat", "sari"}); aset()
    taruh(root("rahmat"), *RAHMAT, 90); pose_diam(root("rahmat"))
    s = root("sari"); taruh(s, -13.15, 0.1, 100, z=0.04); pose_bingung(s)
def s_sari_cu():
    hanya({"sari"}); aset()
    s = root("sari"); taruh(s, -13.15, 0.1, -25, z=0.04); pose_bingung(s)  # 3/4 ke kamera, ekspresi heran terbaca
def s_joko_datang():
    hanya({"rahmat", "joko"}); aset()
    taruh(root("rahmat"), *RAHMAT, 90); pose_diam(root("rahmat"))
    taruh(root("joko"), -11.2, 2.07, 180)
def s_joko_tanya():
    hanya({"rahmat", "joko"}); aset()
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_diam(r)
    G._parts(r)["kepala"].rotation_euler = (math.radians(6), 0, math.radians(-42))
    j = root("joko"); taruh(j, *JOKO, 100); pose_bertanya(j)  # wajah 3/4 ke kamera, posisi akhir jalan Joko (kontinu)
def s_tunjuk():
    hanya({"rahmat", "joko"}); aset(ikan_on=True)
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_menunjuk(r)
    j = root("joko"); taruh(j, *JOKO, 90); pose_diam(j)
def s_ikan():
    hanya(set()); aset(ikan_on=True)
def s_batu():
    hanya(set()); aset(riak_on=True)   # batu + air beriak arus, ikan belum muncul
def s_warga():
    hanya({"rahmat", "joko", "sari"}); aset(ikan_on=True, kunang=True)
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_diam(r)
    j = root("joko"); taruh(j, *JOKO, 90); pose_diam(j)
    taruh(root("sari"), -8.8, 5.9, 0)   # warga lewat pematang timur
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
    taruh(root("rahmat"), *RAHMAT, 0)
    j = root("joko"); taruh(j, *JOKO, 0); pose_melambai(j)
def s_penutup():
    hanya({"rahmat", "joko"}); aset(burung=True, kunang=True)
    r = root("rahmat"); taruh(r, *RAHMAT, 90); pose_diam(r)
    j = root("joko"); taruh(j, *JOKO, 90); pose_diam(j)

# chunk 01: sawah/pematang/padi/air disebut -> zoom out sawah, jalan, padi CU
shot("01a_sawah_atas", "jalan", s_sawah_atas, (-7.5, -9.5, 9.0), (-15, 5.5, 0), 34)
shot("01b_rahmat_jalan", "jalan", s_jalan_awal, (-7.1, 0.6, 2.35), (-11.6, 5.2, 0.7), 40)
shot("01c_padi_air", "jalan", s_padi_cu, (-8.4, 1.2, 1.6), (-11.6, 4.3, 0.3), 44)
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
shot("05b_batu_cu", "saluran_cu", s_batu, (-8.8, 1.65, 1.35), (-10.3, 3.35, 0.08), 46)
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
shot("09b_sawah_muda", "sawah_pan", s_sawah_atas, (-8.6, -7.2, 5.6), (-13.9, 4.5, 0), 36)
shot("09c_rahmat_senyum", "tunjuk", s_tunjuk, (-9.0, 5.9, 1.6), (-11.2, 3.4, 0.85), 44)
shot("10a_air_bersih", "ikan_tunggu", s_ikan, (-8.8, 1.65, 1.35), (-10.3, 3.35, 0.08), 46)
shot("10b_berdua_senyum", "berdua", s_berdua, (-6.6, 1.15, 2.05), (-11.1, 3.2, 0.8), 42)
# chunk 11: berdua menunggu, air mengalir beriak
shot("11a_berdua", "berdua", s_berdua, (-6.6, 1.15, 2.05), (-11.1, 3.2, 0.8), 42)
shot("11b_air_riak_cu", "ikan_tunggu", s_ikan, (-9.1, 5.2, 1.2), (-10.25, 3.25, 0.05), 48)
shot("11c_berdua_sisi", "berdua", s_berdua, (-14.8, 0.6, 2.0), (-11.0, 3.2, 0.8), 42)
# chunk 12: ikan lagi berputar riak, Rahmat senyum pulang
shot("12a_ikan_putar", "ikan_putar", s_ikan_putar, (-8.1, 0.8, 1.85), (-10.7, 3.3, 0.3), 44)
shot("12b_pulang", "pulang", s_pulang, (-14.6, -0.4, 2.1), (-11.2, 2.9, 0.8), 42)
shot("12c_joko_lambai", "pulang", s_pulang, (-8.2, 0.2, 1.7), (-11.3, 2.4, 0.8), 44)
# chunk 13-14: penutup
shot("13a_dua_sosok", "penutup", s_penutup, (-8.4, -7.8, 4.4), (-12.8, 4.2, 0.4), 34)
shot("13b_warga_lewat", "berdua", s_warga, (-14.8, 0.6, 2.0), (-11.0, 3.2, 0.8), 42)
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
                      0.065 + math.sin(t * 3.1 + y0 * 2) * 0.003)
    # padi bergoyang sepoi-sepoi, fase beda per rumpun (gelombang angin)
    for o, base, x, y in PADI:
        g = math.sin(t * 1.9 + x * 0.55 + y * 0.38) * 0.045 \
            + math.sin(t * 3.7 + x * 1.3) * 0.016
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    # daun pisang bergoyang kena angin sepoi-sepoi, fase beda per daun
    for i, (o, base, x, y) in enumerate(PISANG_DAUN):
        g = math.sin(t * 1.6 + i * 0.83 + x * 0.4 + y * 0.3) * 0.016 \
            + math.sin(t * 2.9 + i * 1.71) * 0.007
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7, base[2])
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
    # riak air asli diperbarui di ikan_gerak (paket gelombang ikan)

def napas(r, t, amp=1.0):
    d = G._parts(r)
    d["badan"].location.z = 0.55 + math.sin(t * 2.3) * 0.012 * amp
    d["kepala"].rotation_euler.z += math.sin(t * 0.9) * 0.02 * amp

def ikan_pos(jenis, u, tg):
    """Posisi ikan kontinu antar-shot (tidak reset mengulang):
    muncul dari bawah batu ke utara -> mengitari batu -> hilang di
    bawah pematang; di luar itu berenang menunggu dgn fase global."""
    if jenis == "ikan_muncul":
        e = min(1.0, u * 1.15); e = e * e * (3 - 2 * e)
        return (-10.3 + math.sin(u * 7) * 0.08, 2.45 + e * 1.15,
                IKAN_Z - 0.05 + e * 0.05, 180 + math.sin(tg * 5.0) * 16)
    if jenis == "ikan_orbit":
        # lanjut dari titik akhir muncul (utara batu), mengitari batu
        ang = math.pi / 2 - u * 2.2
        x = -10.20 + math.cos(ang) * 0.42
        y = 3.32 + math.sin(ang) * 0.34
        return (x, y, IKAN_Z + math.sin(tg * 1.7) * 0.01,
                math.degrees(-ang) + math.sin(tg * 5.0) * 10)
    if jenis == "ikan_hilang":
        # lanjut dari titik akhir orbit, hilang di bawah pematang barat
        e = min(1.0, u * 1.25); e = e * e * (3 - 2 * e)
        x0 = -10.20 + math.cos(math.pi / 2 - 2.2) * 0.42
        y0 = 3.32 + math.sin(math.pi / 2 - 2.2) * 0.34
        return (x0 + (-11.35 - x0) * e, y0 + (3.42 - y0) * e,
                IKAN_Z - e * 0.04, 90 + math.sin(tg * 5.0) * 14)
    if jenis == "ikan_putar":
        ang = tg * 1.35     # fase global, tidak loncat antar-shot
        return (-10.25 + math.sin(ang) * 0.30, 3.30 + math.cos(ang) * 0.30,
                IKAN_Z + math.sin(tg * 2.1) * 0.01,
                math.degrees(-ang) + 90)
    # menunggu / shot dialog: tetap berenang pelan di antara batu
    return (-10.25 + math.sin(tg * 0.7) * 0.07,
            3.30 + math.sin(tg * 0.53 + 1.0) * 0.16,
            IKAN_Z + math.sin(tg * 1.7) * 0.012,
            180 + math.sin(tg * 2.2) * 13)

def ikan_gerak(jenis, t, u, nama, tg=0.0):
    """Ikan DI BAWAH permukaan (z IKAN_Z), terlihat tembus pandang;
    riak permukaan air asli menyebar dari gerakannya."""
    x, y, z, heading = ikan_pos(jenis, u, tg)
    ikan.location = (x, y, z)
    ikan.rotation_euler = (0, 0, math.radians(heading))
    riak.location = (x, y, PERMUKAAN_AIR + 0.01)
    if not RIAK_ASLI.hide_render:
        if nama in ("02b_saluran_riak", "05b_batu_cu"):
            # riak arus menghantam batu, ikan belum muncul
            riak_asli_update(tg, (-10.25, 3.35), 0.45)
        else:
            kuat = 1.0 if jenis in ("ikan_muncul", "ikan_orbit",
                                    "ikan_putar", "ikan_hilang") else 0.55
            x2, y2, _, _ = ikan_pos(jenis, max(0.0, u - 0.03), tg - 0.1)
            vel = ((x - x2) / 0.1, (y - y2) / 0.1)
            riak_asli_update(tg, (x, y), kuat, vel)

# ---------- gerak ekspresif seperti Bebek + jalan santai ----------
# Koreksi Yang Mulia 19 Des 01:32-01:33: karakter terlihat berlari
# cepat dan harus ekspresif seperti video Bebek. Jalan: cadence santai
# ~1 langkah/detik, ayunan wajar, maju sebanding panjang langkah.
# Rahmat kaki 0,55 m, ayun 22 derajat -> langkah 0,41 m, fase
# sin(t*3,14) = 1 langkah/dtk, maju 0,41 m/dtk. Joko skala 0,68,
# langkah 0,28 m, fase sin(t*3,6) = 1,15 langkah/dtk, maju 0,32.
# Ekspresif: ekspresi berubah per beat, gestur bermakna ber-envelope
# (muncul-tahan-turun mengikuti kata narator), tidak diam membeku,
# tidak berjoget/goyang ritmis terus.
def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def bump(u, c, w=0.30):
    """Envelope gestur: naik halus, tahan, turun halus di sekitar c."""
    return _ss((u - (c - w)) / (w * 0.7)) * (1 - _ss((u - (c + w * 0.3)) / (w * 0.7)))

def pose_jalan_santai(r, fase, ayun_kaki=17, ayun_lengan=13):
    G.pose_berdiri(r); d = G._parts(r)
    d["kaki_kiri"].rotation_euler = (math.radians(ayun_kaki * fase), 0, 0)
    d["kaki_kanan"].rotation_euler = (math.radians(-ayun_kaki * fase), 0, 0)
    d["lengan_kiri"].rotation_euler = (math.radians(-ayun_lengan * fase), 0, math.radians(6))
    d["lengan_kanan"].rotation_euler = (math.radians(ayun_lengan * fase), 0, math.radians(-6))
    d["badan"].location = (0, 0, 0.55 + 0.008 * abs(fase))
    d["badan"].rotation_euler = (math.radians(3), 0, math.radians(1.8 * fase))

def kepala(r, tunduk=0, miring=0, toleh=0):
    G._parts(r)["kepala"].rotation_euler = (
        math.radians(tunduk), 0, math.radians(miring + toleh))

def condong(r, derajat):
    G._parts(r)["badan"].rotation_euler.x = math.radians(derajat)

def tangan_dada(r, k=1.0):
    """Tangan kanan ke dada (haru/terharu), k = kekuatan envelope."""
    d = G._parts(r)
    d["lengan_kanan"].location = (0.27 - 0.09 * k, -0.16 * k, 0.38 + 0.05 * k)
    d["lengan_kanan"].rotation_euler = (math.radians(-58 * k), math.radians(-32 * k), 0)

def tangan_mulut(r, k=1.0):
    """Tangan kanan ke mulut (kaget/heran)."""
    d = G._parts(r)
    d["lengan_kanan"].location = (0.27 - 0.11 * k, -0.28 * k, 0.38 + 0.14 * k)
    d["lengan_kanan"].rotation_euler = (math.radians(-128 * k), math.radians(-20 * k), 0)

def garuk_kepala(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].location = (0.27 + 0.03 * k, -0.10 * k, 0.38 + 0.06 * k)
    d["lengan_kanan"].rotation_euler = (math.radians(-168 * k), math.radians(-40 * k), 0)

def angkat_tangan(r, k=1.0, sisi="kanan"):
    """Tangan terangkat bertanya/menyapa."""
    d = G._parts(r); sx = 1 if sisi == "kanan" else -1
    d["lengan_" + sisi].location = (0.27 * sx + 0.03 * sx * k, -0.12 * k, 0.38 + 0.04 * k)
    d["lengan_" + sisi].rotation_euler = (math.radians(-152 * k), math.radians(-16 * sx * k), 0)

def angkat_dua_tangan(r, k=1.0):
    """Dua tangan terangkat senang/tertawa (aturan Bebek)."""
    d = G._parts(r)
    for sisi, sx in (("kiri", -1), ("kanan", 1)):
        d["lengan_" + sisi].location = (0.30 * sx, -0.06 * k, 0.38 + 0.02 * k)
        d["lengan_" + sisi].rotation_euler = (
            math.radians(-14 * k), math.radians(128 * sx * k), 0)

def bahu_angkat(r, k=1.0):
    """Mengangkat bahu heran: dua lengan terbuka ke samping."""
    d = G._parts(r)
    for sisi, sx in (("kiri", -1), ("kanan", 1)):
        d["lengan_" + sisi].rotation_euler = (
            math.radians(-28 * k), math.radians(58 * sx * k), 0)

def tunjuk_air(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].location = (0.27 + 0.01 * k, -0.10 * k, 0.38 + 0.02 * k)
    d["lengan_kanan"].rotation_euler = (math.radians(-74 * k), math.radians(-6 * k), 0)

def lambai(r, t, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].location = (0.30, -0.06 * k, 0.38 + 0.04 * k)
    d["lengan_kanan"].rotation_euler = (
        math.radians(-14 * k), math.radians(-138 * k) + math.sin(t * 5.2) * 0.30 * k, 0)

# KONTINUITAS POSISI (koreksi Yang Mulia 19 Des 05:31 "masih
# berlari cepat dan berulang"): posisi + fase langkah adalah fungsi
# waktu absolut video (tg), BUKAN t per shot. Setup per shot tidak
# lagi me-reset karakter ke titik awal, jadi ia tidak mengulang
# melewati batu/titik yang sama di shot berikutnya.
# Cadence santai: Rahmat 0,8 langkah/dtk (omega pi*0,8), ayun kaki
# 17 derajat -> langkah 0,32 m -> maju 0,257 m/dtk sebanding.
# Joko 0,9 langkah/dtk skala 0,68 -> langkah 0,23 m -> 0,208 m/dtk.
OMEGA_R, V_R = math.pi * 0.8, 0.257
OMEGA_J, V_J = math.pi * 0.9, 0.208
T_TIBA_R = 297 / FPS        # akhir 01c: Rahmat tiba di titik berhenti
T_PULANG = 2144 / FPS       # awal 12b: melanjutkan pulang ke selatan
T_TIBA_J = 783 / FPS        # akhir 04a: Joko tiba di samping Rahmat
T_WARGA = 2421 / FPS        # awal 13b: Sari lewat pematang timur

def y_rahmat(tg):
    if tg <= T_TIBA_R:
        return RAHMAT[1] + V_R * (T_TIBA_R - tg)
    if tg < T_PULANG:
        return RAHMAT[1]
    return RAHMAT[1] - V_R * (tg - T_PULANG)

def jalan_rahmat(r, tg, amp=1.0):
    fase = math.sin(OMEGA_R * tg) * amp
    pose_jalan_santai(r, fase)
    r.location = (-11.2, y_rahmat(tg),
                  Z_PEMATANG + abs(math.cos(OMEGA_R * tg)) * 0.008 * amp)
    r.rotation_euler = (0, 0, 0)

def jalan_joko(j, tg, amp=1.0):
    fase = math.sin(OMEGA_J * tg) * amp
    pose_jalan_santai(j, fase, ayun_kaki=18, ayun_lengan=14)
    j.location = (-11.2, JOKO[1] - V_J * max(0.0, T_TIBA_J - tg),
                  Z_PEMATANG + abs(math.cos(OMEGA_J * tg)) * 0.007 * amp)
    j.rotation_euler = (0, 0, math.radians(180))

def gerak(jenis, t, u, nama="", tg=0.0):
    r, j, s = root("rahmat"), root("joko"), root("sari")
    if jenis == "jalan":
        amp = 1.0
        if nama == "01a_sawah_atas":
            amp = 0.35 + 0.65 * _ss(u * 2.2)
        elif nama == "01c_padi_air":
            amp = 1.0 - 0.95 * _ss((u - 0.5) / 0.5)   # melambat berhenti
        jalan_rahmat(r, tg, amp)
        G.set_expr(r, "senyum")
        # menoleh melihat sawah/padi/air bergantian, santai
        if nama == "01a_sawah_atas":
            kepala(r, tunduk=4, toleh=-26 * bump(u, 0.35) + 20 * bump(u, 0.8))
        elif nama == "01c_padi_air":
            kepala(r, tunduk=14 * bump(u, 0.45), toleh=24 * bump(u, 0.45))
            if bump(u, 0.5) > 0.05:   # tangan menyapu ke arah padi
                d = G._parts(r)
                k = bump(u, 0.5)
                d["lengan_kanan"].rotation_euler = (
                    math.radians(-46 * k), math.radians(-24 * k), 0)
        else:
            kepala(r, tunduk=6, toleh=-18 * bump(u, 0.5))
    elif jenis == "joko_jalan":
        jalan_joko(j, tg, 1.0 - 0.9 * _ss((u - 0.62) / 0.38))
        G.set_expr(j, "kaget" if u < 0.35 else "senyum")
        kepala(j, tunduk=-6, miring=-8 * bump(u, 0.6))
        if bump(u, 0.55) > 0.05:      # melambai menyapa sekali
            lambai(j, tg, bump(u, 0.55))
        pose_diam(r); napas(r, t)
        G.set_expr(r, "kaget" if u < 0.3 else "senyum")
        kepala(r, tunduk=8, toleh=-38 * _ss(u * 2.2))   # menoleh ke Joko
        if bump(u, 0.75) > 0.05:
            angguk = bump(u, 0.75)
            kepala(r, tunduk=8 + 10 * angguk, toleh=-38)
    elif jenis == "pulang":
        # Rahmat melanjutkan pulang ke selatan dari titik berhenti,
        # kontinu 12b -> 12c (tidak reset); Joko menepi ke rumput
        # barat memberi jalan sambil melambai, Rahmat melewatinya.
        amp = 0.25 + 0.75 * _ss(min(1.0, (tg - T_PULANG) / 0.9))
        jalan_rahmat(r, tg, amp)
        G.set_expr(r, "senyum")
        kepala(r, tunduk=2, toleh=-30 * bump(u, 0.4) + 12 * bump(u, 0.85))
        if bump(u, 0.4) > 0.05:       # melambai balik sebentar
            lambai(r, tg, bump(u, 0.4) * 0.85)
        pose_melambai(j)
        G.set_expr(j, "tertawa" if 0.25 < u < 0.7 else "senyum")
        lambai(j, tg, 1.0)
        kepala(j, tunduk=-4, miring=-7 * bump(u, 0.5))
        condong(j, 5 * bump(u, 0.5))
        geser = _ss(min(1.0, max(0.0, (tg - T_PULANG - 0.3) / 2.2)))
        j.location = (JOKO[0] - 0.62 * geser, JOKO[1],
                      Z_PEMATANG - 0.14 * geser)
        # Joko menghadap Rahmat yang datang dari utara, lalu berputar
        # mengikuti saat Rahmat melewatinya ke selatan
        putar = _ss(min(1.0, max(0.0, (tg - T_PULANG - 3.4) / 1.6)))
        j.rotation_euler = (0, 0, math.radians(165 - 145 * putar))
    elif jenis == "sari":
        pose_bingung(s)
        if nama == "03b_sari_cu":
            # heran: garuk kepala -> tangan ke mulut -> geleng pelan
            if u < 0.45:
                G.set_expr(s, "kaget"); garuk_kepala(s, _ss(u * 3))
                kepala(s, tunduk=2, miring=13)
            elif u < 0.75:
                G.set_expr(s, "kaget"); tangan_mulut(s, bump(u, 0.6, 0.22))
                kepala(s, tunduk=4, miring=-10)
            else:
                G.set_expr(s, "netral"); bahu_angkat(s, bump(u, 0.88, 0.2))
                kepala(s, tunduk=6, toleh=14 * math.sin((u - 0.75) * 12))
        else:
            G.set_expr(s, "kaget")
            garuk_kepala(s, 0.55 + 0.45 * bump(u, 0.5))
            kepala(s, tunduk=2, miring=12 - 6 * bump(u, 0.7))
            condong(s, 6 * bump(u, 0.55))
        napas(s, t)
        if not r.hide_render:
            pose_diam(r); napas(r, t)
            G.set_expr(r, "senyum")
            kepala(r, tunduk=16, toleh=10 * bump(u, 0.6))
            if bump(u, 0.65) > 0.05:
                tangan_dada(r, bump(u, 0.65))
    elif jenis == "joko_tanya":
        pose_bertanya(j)
        if nama == "08a_joko_kaget":
            # kaget -> heran garuk kepala -> bertanya lagi
            if u < 0.35:
                G.set_expr(j, "kaget"); tangan_mulut(j, _ss(u * 3.5))
                kepala(j, tunduk=-8, miring=-9); condong(j, 9)
            elif u < 0.7:
                G.set_expr(j, "kaget"); garuk_kepala(j, bump(u, 0.52, 0.24))
                kepala(j, tunduk=4, miring=12)
            else:
                G.set_expr(j, "senyum"); angkat_tangan(j, _ss((u - 0.7) * 3.5))
                kepala(j, tunduk=-6, miring=-7)
        else:
            G.set_expr(j, "kaget" if u < 0.6 else "senyum")
            angkat_tangan(j, 0.65 + 0.35 * bump(u, 0.45))
            kepala(j, tunduk=-10 + 8 * bump(u, 0.7), miring=-9 + 5 * bump(u, 0.8))
            condong(j, 8 * bump(u, 0.4))
            if bump(u, 0.82) > 0.05:
                bahu_angkat(j, bump(u, 0.82, 0.18) * 0.8)
        j.location.z = Z_PEMATANG
        pose_diam(r); napas(r, t, 0.6)
        if nama == "08a_joko_kaget":
            # Rahmat tertawa lembut: mulut terbuka, tangan terangkat,
            # kepala goyang, perut bergoyang (aturan Bebek)
            if 0.3 < u < 0.72:
                k = bump(u, 0.51, 0.26)
                G.set_expr(r, "tertawa"); angkat_dua_tangan(r, k)
                kepala(r, tunduk=-9 * k, miring=6 * math.sin(t * 5.0) * k)
                d = G._parts(r)
                d["badan"].scale = (1 + 0.06 * k, 1 + 0.06 * k, 1 - 0.04 * k)
                d["badan"].location.z = 0.55 + abs(math.sin(t * 5.0)) * 0.016 * k
            else:
                G.set_expr(r, "senyum")
                kepala(r, tunduk=6, toleh=-34)
                if u >= 0.72:
                    tangan_dada(r, _ss((u - 0.72) * 3.5))
        else:
            G.set_expr(r, "senyum")
            kepala(r, tunduk=6 + 11 * bump(u, 0.55), toleh=-40 + 8 * bump(u, 0.85))
            if bump(u, 0.8) > 0.05:
                tunjuk_air(r, bump(u, 0.8))
    elif jenis == "tunjuk":
        pose_menunjuk(r); napas(r, t, 0.6)
        if nama == "06a_rahmat_bicara":
            # bicara: gestur tangan terbuka bergantian, bukan ritmis
            G.set_expr(r, "senyum")
            if u < 0.5:
                tunjuk_air(r, 1.0)
                kepala(r, tunduk=14, toleh=-16 * bump(u, 0.3))
            else:
                k = _ss((u - 0.5) * 3)
                bahu_angkat(r, k * 0.75)
                kepala(r, tunduk=4, toleh=-30 * k)
                condong(r, 5 * k)
        elif nama == "09a_rahmat_cerita":
            # bercerita haru: tangan di dada, tunduk, lalu senyum
            if u < 0.55:
                G.set_expr(r, "netral" if u < 0.3 else "senyum")
                tangan_dada(r, _ss(u * 3))
                kepala(r, tunduk=18 - 8 * bump(u, 0.45), toleh=-14)
            else:
                G.set_expr(r, "senyum")
                tunjuk_air(r, _ss((u - 0.55) * 3))
                kepala(r, tunduk=12, toleh=6 * bump(u, 0.8))
        elif nama == "09c_rahmat_senyum":
            G.set_expr(r, "senyum")
            tunjuk_air(r, 0.8 + 0.2 * bump(u, 0.4))
            kepala(r, tunduk=12 + 10 * bump(u, 0.65), toleh=-18 * bump(u, 0.85))
            if bump(u, 0.88) > 0.05:
                tangan_dada(r, bump(u, 0.88, 0.16))
        else:
            G.set_expr(r, "senyum")
            tunjuk_air(r, 0.75 + 0.25 * bump(u, 0.45))
            kepala(r, tunduk=18, toleh=-20 * bump(u, 0.7))
            condong(r, 6 * bump(u, 0.45))
        if not j.hide_render:
            pose_diam(j); napas(j, t)
            if nama == "09a_rahmat_cerita":
                G.set_expr(j, "senyum")
                kepala(j, tunduk=10 + 10 * bump(u, 0.6), toleh=22)
                if bump(u, 0.7) > 0.05:
                    tangan_dada(j, bump(u, 0.7))
            elif nama == "06a_rahmat_bicara":
                G.set_expr(j, "kaget" if u < 0.4 else "senyum")
                kepala(j, tunduk=12, toleh=26 - 10 * bump(u, 0.75))
                condong(j, 9 * bump(u, 0.5))
                if bump(u, 0.8) > 0.05:
                    kepala(j, tunduk=12 + 11 * bump(u, 0.8), toleh=16)
            else:
                G.set_expr(j, "kaget" if u < 0.55 else "senyum")
                kepala(j, tunduk=16, toleh=8 * bump(u, 0.6))
                condong(j, 10 * bump(u, 0.45))
                if bump(u, 0.75) > 0.05:
                    tangan_mulut(j, bump(u, 0.75) * 0.9)
    elif jenis in ("berdua", "penutup"):
        pose_diam(r); napas(r, t, 0.7)
        pose_diam(j); napas(j, t + 1.3, 0.7)
        if nama == "10b_berdua_senyum":
            G.set_expr(r, "senyum"); G.set_expr(j, "senyum")
            kepala(r, tunduk=12 + 10 * bump(u, 0.5), toleh=-16 * bump(u, 0.8))
            kepala(j, tunduk=10 + 12 * bump(u, 0.45), toleh=20)  # angguk paham
            if bump(u, 0.75) > 0.05:
                tangan_dada(j, bump(u, 0.75))
            if bump(u, 0.85) > 0.05:
                tangan_dada(r, bump(u, 0.85, 0.18))
        elif nama == "11c_berdua_sisi":
            G.set_expr(r, "senyum")
            G.set_expr(j, "kaget" if 0.35 < u < 0.65 else "senyum")
            kepala(r, tunduk=15, toleh=8 * bump(u, 0.6))
            kepala(j, tunduk=14 - 8 * bump(u, 0.5), miring=-8 * bump(u, 0.5))
            if bump(u, 0.5) > 0.05:   # Joko menunjuk ikan muncul
                tunjuk_air(j, bump(u, 0.5))
                condong(j, 10 * bump(u, 0.5))
            if bump(u, 0.8) > 0.05:
                kepala(r, tunduk=15 + 10 * bump(u, 0.8))
        elif nama == "13b_warga_lewat":
            G.set_expr(r, "senyum"); G.set_expr(j, "senyum")
            kepala(r, tunduk=6, toleh=-34 * bump(u, 0.45) + 10 * bump(u, 0.85))
            kepala(j, tunduk=4, toleh=-30 * bump(u, 0.5))
            if bump(u, 0.55) > 0.05:   # melambai kecil ke warga lewat
                lambai(j, t, bump(u, 0.55) * 0.8)
            if bump(u, 0.7) > 0.05:
                kepala(r, tunduk=6 + 10 * bump(u, 0.7), toleh=-20)
            if not s.hide_render:   # warga lewat pematang timur
                fase_s = math.sin(OMEGA_R * tg)
                pose_jalan_santai(s, fase_s)
                G.set_expr(s, "senyum")
                s.location = (-8.8, 5.9 - V_R * (tg - T_WARGA),
                              Z_PEMATANG + abs(math.cos(OMEGA_R * tg)) * 0.008)
                s.rotation_euler = (0, 0, 0)
                kepala(s, tunduk=4, toleh=26 * bump(u, 0.55))
                if bump(u, 0.55) > 0.05:
                    lambai(s, tg, bump(u, 0.55) * 0.85)
        elif nama in ("13a_dua_sosok", "14b_penutup_sawah"):
            G.set_expr(r, "senyum"); G.set_expr(j, "senyum")
            kepala(r, tunduk=14 + 8 * bump(u, 0.6), toleh=6 * bump(u, 0.85))
            kepala(j, tunduk=13, miring=-6 * bump(u, 0.5))
            if bump(u, 0.45) > 0.05:
                tunjuk_air(j, bump(u, 0.45) * 0.85)
            if bump(u, 0.8) > 0.05:
                tangan_dada(r, bump(u, 0.8, 0.2))
                lambai(j, t, bump(u, 0.85, 0.18) * 0.7)
        else:  # 11a menunggu berdua, diam tapi ekspresif
            G.set_expr(r, "senyum")
            G.set_expr(j, "kaget" if u < 0.3 else "senyum")
            kepala(r, tunduk=16, toleh=9 * bump(u, 0.55))
            kepala(j, tunduk=15 - 7 * bump(u, 0.7), miring=-7 * bump(u, 0.4))
            condong(j, 9 * bump(u, 0.45))
            if bump(u, 0.72) > 0.05:   # Joko berbisik, tangan ke mulut
                tangan_mulut(j, bump(u, 0.72) * 0.85)
                kepala(j, tunduk=8, toleh=24 * bump(u, 0.72))
    elif jenis == "sawah_pan":
        pose_diam(r); napas(r, t, 0.7)
        r.location = (RAHMAT[0], RAHMAT[1], Z_PEMATANG)
        r.rotation_euler = (0, 0, math.radians(90))
        G.set_expr(r, "senyum")
        kepala(r, tunduk=5, toleh=-22 * bump(u, 0.4) + 16 * bump(u, 0.82))
        if bump(u, 0.6) > 0.05:       # tangan menyapu hamparan sawah
            k = bump(u, 0.6)
            d = G._parts(r)
            d["lengan_kanan"].rotation_euler = (
                math.radians(-52 * k), math.radians(-30 * k), 0)
    else:  # diam / saluran_cu / ikan_*
        if not r.hide_render:
            pose_diam(r); napas(r, t, 0.7)
            if nama == "02a_berhenti":
                G.set_expr(r, "netral" if u < 0.55 else "senyum")
                kepala(r, tunduk=10 + 9 * _ss(u * 1.6), toleh=8 * bump(u, 0.7))
                condong(r, 5 * _ss(u * 1.6))
            elif nama == "02c_diam_dekat":
                G.set_expr(r, "senyum")
                kepala(r, tunduk=15, toleh=-12 * bump(u, 0.5))
                if bump(u, 0.55) > 0.05:
                    tangan_dada(r, bump(u, 0.55))
            elif nama == "03c_rahmat_diam":
                G.set_expr(r, "netral" if u < 0.4 else "senyum")
                kepala(r, tunduk=14 + 10 * bump(u, 0.6), toleh=10 * bump(u, 0.85))
                if bump(u, 0.8) > 0.05:
                    tangan_dada(r, bump(u, 0.8, 0.2))
            else:
                G.set_expr(r, "senyum")
                kepala(r, tunduk=16, toleh=9 * bump(u, 0.55))
                if bump(u, 0.7) > 0.05:
                    tunjuk_air(r, bump(u, 0.7) * 0.8)
        if not j.hide_render and jenis.startswith("ikan"):
            pose_bertanya(j); napas(j, t)
            j.location.z = Z_PEMATANG
            if nama == "07c_ikan_hilang":
                G.set_expr(j, "kaget")
                tangan_mulut(j, 0.5 + 0.5 * bump(u, 0.45))
                kepala(j, tunduk=8, miring=-9)
                condong(j, 11 * bump(u, 0.45))
            elif nama in ("12a_ikan_putar", "14a_penutup_ikan"):
                if 0.3 < u < 0.75:
                    k = bump(u, 0.52, 0.28)
                    G.set_expr(j, "tertawa"); angkat_dua_tangan(j, k)
                    kepala(j, tunduk=-8 * k, miring=6 * math.sin(t * 5.0) * k)
                    d = G._parts(j)
                    d["badan"].scale = (1 + 0.06 * k, 1 + 0.06 * k, 1 - 0.04 * k)
                else:
                    G.set_expr(j, "senyum")
                    kepala(j, tunduk=12, toleh=14 * bump(u, 0.85))
                    if u >= 0.75:
                        tangan_dada(j, _ss((u - 0.75) * 3.5))
            else:
                G.set_expr(j, "kaget" if u < 0.5 else "senyum")
                kepala(j, tunduk=13, miring=-8 * bump(u, 0.5))
                condong(j, 9 * bump(u, 0.5))
    ikan_gerak(jenis, t, u, nama, tg)


# momen kaget: frame bergetar halus ~0,32 dtk lalu stabil
# (penekanan komedi Bebek, hanya saat kaget)
GETAR_KAGET = {"03b_sari_cu": 0.10, "04a_joko_datang": 0.12,
               "07c_ikan_hilang": 0.10, "08a_joko_kaget": 0.14}

def kamera_anim(jenis, u, loc, target, lens, nama="", tg=0.0, dur=3.0):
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
        ee = _ss(u)
        pos = loc + Vector((0, ee * 1.8, ee * 1.0))
    elif jenis in ("jalan", "joko_jalan", "pulang"):
        # kamera steady seperti Bebek: karakter jalan santai melewati
        # frame, kamera tidak slide mendekat ke karakter yang mendekat
        pos = loc + Vector((0, 0, 0.06 * _ss(min(1.0, u * 1.5))))
    elif jenis in ("berdua", "penutup"):
        # tidak ada objek disebut: kamera menyamping mengitari karakter
        # pelan terbatas (busur ~20 derajat) lalu berhenti
        ang = (u - 0.5) * math.radians(20) * _ss(min(1.0, u * 1.4))
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca, rel.z))
    else:
        sisi = Vector((-arah.y, arah.x, 0)) * (0.5 * (1 - e))
        pos = loc - arah * (0.9 * (1 - e)) + sisi + Vector((0, 0, 0.25 * (1 - e)))
    if nama in GETAR_KAGET:
        dt = (u - GETAR_KAGET[nama]) * dur
        if abs(dt) < 0.16:
            env = (1 - abs(dt) / 0.16) ** 1.5
            pos = pos + Vector((math.sin(tg * 95) * 0.020 * env, 0,
                                math.cos(tg * 83) * 0.013 * env))
    cam.location = pos; cam.data.lens = lens
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
    if nama in GETAR_KAGET:
        dt = (u - GETAR_KAGET[nama]) * dur
        if abs(dt) < 0.16:
            env = (1 - abs(dt) / 0.16) ** 1.5
            cam.rotation_euler.z += math.sin(tg * 90) * 0.010 * env

# sembunyikan objek jauh per shot (render ringan, seperti still)
_HIDE_AWAL = {o.name: o.hide_render for o in bpy.data.objects}
def culling(loc):
    for o in bpy.data.objects:
        anc, khusus = o, False
        while anc:
            if anc.name.startswith("AM_") or anc.name in (
                    "ikan_kecil_saluran", "riak_saluran", "burung_sore_sawah",
                    "kunang_senja_sawah", "riak_air_asli") or anc.name.startswith(("busa_arus", "awan", "daun_jatuh")):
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
            for _o in [CANGKUL] + list(CANGKUL.children_recursive):
                _o.hide_render = nama not in (
                    "09a_rahmat_cerita", "09b_sawah_muda", "09c_rahmat_senyum")
            print("SHOT", nama, s0, s1, flush=True)
        u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS
        hidup(f / FPS)
        gerak(jenis, t, u, nama, f / FPS)
        kamera_anim(jenis, u, loc, target, lens, nama, f / FPS, (s1 - s0 + 1) / FPS)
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
