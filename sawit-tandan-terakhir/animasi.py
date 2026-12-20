#!/usr/bin/env python3
"""Kenapa Pak Kardi Selalu Meninggalkan Satu Tandan Sawit di Bawah
Pohon Terakhir? (tanpa payoff)
Animasi penuh dari desa_gaya_asalmula.blend gaya Asal Mula, kebun
sawit barat-daya, sore-magrib. Pola terbukti bebek-jalan-belakang/
animasi.py: posisi + fase langkah fungsi waktu absolut kontinu
antar-shot (tidak reset/berulang; satu-satunya lompatan waktu =
penutup "sejak itu"), gerak_* gaya_asalmula luwes lugas ekspresif
lengan menyatu bahu, wajah terbaca medium, burung kepak turun +
patuk menunduk makan brondolan, musang melangkah keluar semak,
riak parit gelombang nyata menyebar-pecah-memudar terbawa arus
(bukan cincin rapi) di air lebih rendah dari tanah/rumput, pelepah
sawit/daun/rumput/padi bergoyang fase beda, awan, kupu-kupu,
kunang senja. Tandan bentuk TBS disepakati V2-V6 tidak diubah.
Gerak diikat ke batas shot bernama di timeline.json (bobot_detik),
jadi timeline VO final boleh menimpa placeholder tanpa menggeser
cerita. Mode:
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

# ---------- cahaya sore-magrib (sama still yang disetujui) ----------
# sore hangat -> magrib ungu lebih dalam mengikuti waktu absolut
w = scene.world; w.use_nodes = True
BG = [n for n in w.node_tree.nodes if n.type == 'BACKGROUND']
SUN = [o for o in bpy.data.objects if o.type == 'LIGHT' and o.data.type == 'SUN']
for o in SUN:
    o.data.angle = math.radians(5)
    o.rotation_euler = Vector((0.85, -0.15, -0.35)).normalized().to_track_quat("-Z", "Y").to_euler()

def cahaya(tg, total_detik):
    u = max(0.0, min(1.0, tg / max(1.0, total_detik)))
    if BG:
        BG[0].inputs[0].default_value = (0.55 - 0.13 * u, 0.40 - 0.10 * u,
                                         0.58 - 0.02 * u, 1)
        BG[0].inputs[1].default_value = 0.60 - 0.14 * u
    for o in SUN:
        o.data.energy = 3.2 - 0.8 * u
        o.data.color = (1.0, 0.72 - 0.12 * u, 0.45 - 0.13 * u)

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam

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

# objek prosedural sesi lama dibuang, dibuat baru yang benar
for _o in list(bpy.data.objects):
    if _o.name.startswith(("busa_parit", "awan_", "awan_gumpal", "daun_jatuh",
                           "kupu_", "kunang_sawit", "riak_parit_asli",
                           "gerobak_besi", "semak_nyata", "rumpun_nyata",
                           "parit_berliku")):
        bpy.data.objects.remove(_o, do_unlink=True)
# riak statis lama di parit diganti gelombang nyata animasi
for _o in bpy.data.objects:
    if _o.name.startswith("riak_parit") and not _o.name.startswith("riak_parit_asli"):
        _o.hide_render = True

# ---------- air parit mengalir v2 (permukaan z0,035, di bawah bund rumput z~0,12; koreksi kayu di rumput 20 Des) --
PERMUKAAN_AIR = 0.035
def material_air_parit():
    m = bpy.data.materials.get("AM_AirParit")
    if not m:
        return None
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); out.location = (600, 0)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled"); bs.location = (380, 0)
    bs.inputs["Roughness"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.location = (-900, 0)
    mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "ArusParitMapping"
    mp.location = (-720, 0)
    mp.inputs["Scale"].default_value = (1.6, 0.30, 1.0)
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.location = (-480, 120)
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.75
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.location = (-220, 120)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.10, 0.34, 0.36, 1)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.38, 0.66, 0.62, 1)
    vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.location = (-480, -180)
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs["Scale"].default_value = 7.0
    ramp2 = nt.nodes.new("ShaderNodeValToRGB"); ramp2.location = (-220, -180)
    ramp2.color_ramp.elements[0].position = 0.0
    ramp2.color_ramp.elements[0].color = (0.80, 0.94, 0.90, 1)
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
    mixsh.inputs[0].default_value = 0.28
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

ARUS = material_air_parit()

# ---------- gerobak besi nyata (20 Des 09:17): roda berjari-jari,
# tumpukan tandan TBS asli; diam saat parkir, bergerak hanya
# didorong Kardi tangan di pegangan (gerobak_karung_update) ----------
GEROBAK, GEROBAK_RODA, R_RODA = G.buat_gerobak_nyata("gerobak_besi")
GEROBAK_PARKIR = (-34.55, -29.4, 0.0)   # barat koridor, depan -Y

# ---------- semak nyata + parit berliku landai (20 Des 09:17-09:19) --
# Bola hijau semak_rumpun/parit_rumpun + box parit lurus disembunyikan,
# diganti daun asli berlapis + pinggiran berliku profil landai.
for _o in bpy.data.objects:
    if _o.name.startswith(("semak_rumpun", "parit_rumpun")):
        _o.hide_render = True
    if _o.name.startswith(("parit_air", "parit_dasar", "parit_tebing",
                           "parit_bund")):
        _o.hide_render = True
PARIT_BERLIKU, PARIT_AIR_BARU = G.buat_parit_berliku()
# batu loncatan/tepi mengikuti liku parit
for _o in bpy.data.objects:
    if _o.name.startswith(("parit_batu_loncatan", "parit_batu_tepi")):
        _o.location.x += G.parit_pusat_x(_o.location.y) - (-32.4)
SEMAK_NYATA = []
# semak besar: musang keluar dari tepi selatan semak a (tidak menembus
# pusat), semak c digeser barat agar jalur pulang Kardi bebas
for _nama, _loc, _r, _h, _seed in (
        ("semak_nyata_a", (G.parit_pusat_x(-25.0) + 1.42, -24.92, 0.0), 0.58, 0.80, 11),
        ("semak_nyata_b", (G.parit_pusat_x(-29.8) + 1.42, -29.8, 0.0), 0.58, 0.80, 12),
        ("semak_nyata_c", (-34.42, -29.15, 0.0), 0.52, 0.72, 13)):
    SEMAK_NYATA.append(G.buat_semak_nyata(_nama, _loc, _r, _h, _seed, daun=260))
# rumpun daun kecil di lereng bund mengikuti liku (bukan bola, tidak
# di koridor jalan karakter x~-33,5: barat di lereng x pusat-0,62)
_rng_r = random.Random(31)
for _i in range(56):
    _y = -38.2 + _i * (12.2 / 55) + _rng_r.uniform(-0.08, 0.08)
    _sisi = -1 if _i % 2 == 0 else 1
    _x = G.parit_pusat_x(_y) + _sisi * _rng_r.uniform(0.58, 0.72)
    SEMAK_NYATA.append(G.buat_semak_nyata(
        f"rumpun_nyata_{_i:02d}", (_x, _y, 0.02),
        _rng_r.uniform(0.16, 0.24), _rng_r.uniform(0.24, 0.36),
        100 + _i, daun=64))

# ---------- busa hanyut di parit (arus terlihat mata) ----------
BUSA = []
rng = random.Random(23)
m_busa = mat_simple("AM_BusaParit", (0.62, 0.85, 0.83), 0.25, 0.03)
for i in range(16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6,
        location=(-32.4 + rng.uniform(-0.30, 0.30), rng.uniform(-38, -25), 0.042))
    o = bpy.context.object; o.name = f"busa_parit_{i:02d}"
    o.scale = (rng.uniform(0.005, 0.010), rng.uniform(0.03, 0.07), 0.004)
    o.data.materials.append(m_busa)
    BUSA.append((o, o.location.x - (-32.4), o.location.y, rng.uniform(0.25, 0.45)))

# ---------- awan jalan ----------
AWAN = []
m_awan = mat_simple("AM_AwanMagrib", (0.98, 0.85, 0.80), 1.0, 0.12)
for i in range(6):
    root_a = bpy.data.objects.new(f"awan_{i}", None)
    scene.collection.objects.link(root_a)
    root_a.location = (-70 + i * 14, 26 + (i % 3) * 10, 25 + (i % 2) * 4)
    for j in range(4):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8,
            location=(j * 1.5 - 2.2, rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.3)))
        o = bpy.context.object; o.name = f"awan_gumpal_{i}_{j}"
        o.scale = (1.7, 1.0, 0.55); o.data.materials.append(m_awan)
        o.parent = root_a
        o.location = (j * 1.5 - 2.2, rng.uniform(-0.5, 0.5), rng.uniform(-0.2, 0.3))
    AWAN.append((root_a, root_a.location.x))

# ---------- daun jatuh berputar dekat parit ----------
DAUN = []
m_daun = mat_simple("AM_DaunJatuhSawit", (0.30, 0.55, 0.18), 0.8)
for i in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5,
        location=(-33, -28, 2))
    o = bpy.context.object; o.name = f"daun_jatuh_{i}"
    o.scale = (0.035, 0.01, 0.05); o.data.materials.append(m_daun)
    DAUN.append(o)

# ---------- kupu-kupu mengepak tepi parit ----------
KUPU = []
for i, warna in enumerate(((0.98, 0.62, 0.12), (0.55, 0.40, 0.95))):
    kr = bpy.data.objects.new(f"kupu_{i}", None)
    scene.collection.objects.link(kr)
    m_sayap = mat_simple(f"AM_KupuSayapSawit{i}", warna, 0.7, 0.05)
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
    badan_k.data.materials.append(mat_simple("AM_KupuBadanSawit", (0.15, 0.12, 0.10), 0.8))
    badan_k.parent = kr; badan_k.location = (0, 0, 0)
    KUPU.append((kr, sayap))

# ---------- kunang senja tepi parit ----------
KUNANG = []
m_kunang = mat_simple("AM_KunangSawit", (0.95, 0.90, 0.45), 0.5, 0.9)
for i in range(14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=5,
        location=(-32.6, -28, 0.6))
    o = bpy.context.object; o.name = f"kunang_sawit_{i:02d}"
    o.scale = (0.02, 0.02, 0.02); o.data.materials.append(m_kunang)
    KUNANG.append(o)

# ---------- tanaman bergoyang fase beda (wilayah cerita) ----------
def _dekat(o, x0=-48, x1=-22, y0=-48, y1=-18):
    p = o.matrix_world.translation
    return x0 < p.x < x1 and y0 < p.y < y1

# pelepah sawit: mesh sawit_kebun per pelepah, origin di mahkota;
# goyang kecil fase beda per pelepah (bentuk tidak diubah)
# HANYA pelepah berdaun yang bergoyang sepoi; batang sawit
# (material AM_BataMerah, tinggi 4 m+) dan TBS pohon TIDAK ikut
# bergoyang (teguran Yang Mulia 20 Des 09:17: batang bergoyang
# karena dulu semua mesh sawit_kebun dirotasi).
PELEPAH = [(o, tuple(o.rotation_euler), o.matrix_world.translation.x,
            o.matrix_world.translation.y)
           for o in bpy.data.objects
           if o.name.startswith("sawit_kebun") and o.type == 'MESH'
           and any(m and "Daun" in m.name for m in o.data.materials)
           and math.hypot(o.matrix_world.translation.x + 34,
                          o.matrix_world.translation.y + 30) < 24]
PADI = [(o, tuple(o.rotation_euler), o.matrix_world.translation.x,
         o.matrix_world.translation.y)
        for o in bpy.data.objects
        if o.name.startswith("padi") and o.type == 'MESH' and _dekat(o)]
RUMPUT = [(o, tuple(o.rotation_euler), o.matrix_world.translation.x,
           o.matrix_world.translation.y)
          for o in bpy.data.objects
          if (o.name.startswith("grass") or o.name.startswith("flower"))
          and o.type == 'MESH' and _dekat(o)]
SEMAK = [(o, (0.0, 0.0, 0.0), o.location.x, o.location.y)
         for o in SEMAK_NYATA]
print("GOYANG pelepah", len(PELEPAH), "padi", len(PADI),
      "rumput/bunga", len(RUMPUT), "semak", len(SEMAK), flush=True)

# ---------- riak parit asli multi-pusat ----------
# Mesh permukaan bergelombang: paket gelombang menyebar dari titik
# arus/burung minum, cincin tidak sempurna/pecah (modulasi sudut),
# melebar sambil memudar, terbawa arus ke selatan. Bukan bulatan.
import numpy as _np
_RIAK_X0, _RIAK_X1, _RIAK_Y0, _RIAK_Y1, _RIAK_D = -0.40, 0.40, -37.5, -24.8, 0.04
_RIAK_NX = int(round((_RIAK_X1 - _RIAK_X0) / _RIAK_D)) + 1
_RIAK_NY = int(round((_RIAK_Y1 - _RIAK_Y0) / _RIAK_D)) + 1
_rxs = _RIAK_X0 + _np.arange(_RIAK_NX) * _RIAK_D   # offset dari pusat liku
_rys = _RIAK_Y0 + _np.arange(_RIAK_NY) * _RIAK_D
_RIAK_GX, _RIAK_GY = _np.meshgrid(_rxs, _rys)
_RIAK_GX = _RIAK_GX + _np.array([G.parit_pusat_x(float(y)) for y in _rys])[:, None]
_RIAK_FX, _RIAK_FY = _RIAK_GX.ravel(), _RIAK_GY.ravel()
_rverts = [(float(x), float(y), PERMUKAAN_AIR + 0.004)
           for x, y in zip(_RIAK_FX, _RIAK_FY)]
_rfaces = []
for _j in range(_RIAK_NY - 1):
    for _i in range(_RIAK_NX - 1):
        _a = _j * _RIAK_NX + _i
        _rfaces.append((_a, _a + 1, _a + _RIAK_NX + 1, _a + _RIAK_NX))
_rme = bpy.data.meshes.new("riak_parit_asli_mesh")
_rme.from_pydata(_rverts, [], _rfaces); _rme.update()
for _pol in _rme.polygons:
    _pol.use_smooth = True
_rca = _rme.color_attributes.new(name="riak_alpha", type='FLOAT_COLOR',
                                 domain='POINT')
_mr = bpy.data.materials.new("AM_RiakParitAsli"); _mr.use_nodes = True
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
RIAK_ASLI = bpy.data.objects.new("riak_parit_asli", _rme)
scene.collection.objects.link(RIAK_ASLI)

def riak_asli_update(tg, pusat_list):
    """pusat_list: [(x, y, kekuatan)] arus menghantam tebing/akar."""
    h = 0.0016 * _np.sin(_RIAK_FX * 34.0 + _RIAK_FY * 21.0 + tg * 5.2) \
        + 0.0012 * _np.sin(_RIAK_FY * 47.0 - tg * 7.0 + _RIAK_FX * 13.0)
    for ci, (px, py, kekuatan) in enumerate(pusat_list):
        if kekuatan <= 0:
            continue
        for k in range(6):
            umur = ((tg * 2.2222 + ci * 0.37) % 1.0 + k) / 2.2222
            cx = px + 0.03 * math.sin(tg + ci)
            cy = py - 0.20 * umur   # terbawa arus ke selatan
            dx, dy = _RIAK_FX - cx, _RIAK_FY - cy
            r = _np.sqrt(dx * dx + dy * dy) + 1e-6
            rad = 0.34 * umur
            lebar = 0.045 + 0.11 * umur
            env = _np.exp(-((r - rad) / lebar) ** 2) \
                * _np.exp(-umur * 1.15) * _np.exp(-r * 0.55)
            th = _np.arctan2(dy, dx)
            mod = 0.30 + 0.70 * _np.maximum(0.0,
                    _np.sin(3 * th + k * 2.71 + ci + umur * 2.3)) ** 1.5 \
                * (0.55 + 0.45 * _np.sin(5 * th - k * 1.37 + umur * 3.1))
            h = h + 0.028 * kekuatan * env * mod \
                * _np.sin(6.28318 * (r - rad) / 0.12)
    _off = _RIAK_FX - _np.array([G.parit_pusat_x(float(y)) for y in _RIAK_FY])
    tepi = _np.clip((_off - _RIAK_X0) / 0.14, 0, 1) \
        * _np.clip((_RIAK_X1 - _off) / 0.14, 0, 1)
    alpha = _np.clip(_np.abs(h) * 95.0, 0.0, 0.85) * tepi
    terang = _np.clip(0.42 + h * 110.0, 0.0, 1.0)
    warna = _np.empty((len(h), 4), dtype=_np.float32)
    warna[:, 0] = 0.50 + 0.42 * terang
    warna[:, 1] = 0.76 + 0.22 * terang
    warna[:, 2] = 0.74 + 0.24 * terang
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
    for nama in ("wiryo", "kardi"):
        if bpy.data.objects.get("AM_" + nama):
            tampil(root(nama), nama in aktor)
    # aset cerita lain (bebek/sawah) tidak tampil di cerita ini
    for nama in ("bebek_01", "anjing_kampung", "kandang_bebek",
                 "ikan_kecil_saluran", "riak_saluran", "burung_sore_sawah",
                 "kunang_senja_sawah"):
        r = bpy.data.objects.get(nama)
        if r:
            for o in [r] + list(r.children_recursive):
                o.hide_render = True
    for i in range(2, 9):
        r = bpy.data.objects.get(f"bebek_{i:02d}")
        if r:
            for o in [r] + list(r.children_recursive):
                o.hide_render = True

def aset_tampil(nama, on=True):
    r = bpy.data.objects.get(nama)
    if r:
        for o in [r] + list(r.children_recursive):
            o.hide_render = not on

def aset(burung=0, musang=False, tandan_slamet=False, gerobak=True):
    for i in range(12):
        aset_tampil(f"burung_sawit_{i+1:02d}", i < burung)
    aset_tampil("musang_kecil", musang)
    aset_tampil("tandan_slamet", tandan_slamet)
    for o in [GEROBAK] + list(GEROBAK.children_recursive):
        o.hide_render = not gerobak
    RIAK_ASLI.hide_render = False

# wajah ditegaskan agar emosi terbaca shot medium (pola bebek):
# mata/alis/mulut diperbesar, blush pipi senyum+tertawa
def tegaskan_wajah():
    m_blush = mat_simple("AM_BlushPipiSawit", (0.96, 0.55, 0.52), 0.9, 0.05)
    m_putih = mat_simple("AM_TitikCahayaMataSawit", (1, 1, 1), 0.3, 0.35)
    for nama in ("slamet", "kardi"):
        r = bpy.data.objects.get("AM_" + nama)
        if not r or r.get("wajah_ditegaskan"):
            continue   # idempoten: slim sudah ditegaskan, jangan dobel
        r["wajah_ditegaskan"] = 1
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
    return _ss((u - (c - w)) / (w * 0.7)) * (1 - _ss((u - (c + w * 0.3)) / (w * 0.7)))

def kepala(r, tunduk=0, miring=0, toleh=0):
    G._parts(r)["kepala"].rotation_euler = (
        math.radians(tunduk), 0, math.radians(miring + toleh))

def condong(r, derajat):
    G._parts(r)["badan"].rotation_euler.x = math.radians(derajat)

def napas(r, t, amp=1.0):
    d = G._parts(r)
    d["badan"].location.z = 0.55 + math.sin(t * 2.3) * 0.012 * amp
    d["kepala"].rotation_euler.z += math.sin(t * 0.9) * 0.02 * amp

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
        math.radians(-14 * k), math.radians(-138 * k) + math.sin(t * 5.2) * 0.30 * k, 0)

def tangan_dahi(r, k=1.0):
    d = G._parts(r)
    d["lengan_kanan"].rotation_euler = (math.radians(-142 * k), math.radians(-34 * k), 0)

def tertawa_besar(r, t, k=1.0):
    """Mulut terbuka, tangan terangkat, kepala goyang, perut bergoyang."""
    G.set_expr(r, "tertawa"); angkat_dua_tangan(r, k)
    kepala(r, tunduk=-9 * k, miring=7 * math.sin(t * 5.0) * k)
    d = G._parts(r)
    g = math.sin(t * 2 * math.pi * 2.6)
    d["badan"].scale = (1 + (0.05 + 0.03 * g) * k, 1 + (0.05 + 0.03 * g) * k,
                        1 - (0.04 + 0.03 * g) * k)
    d["badan"].location.z = 0.55 + abs(g) * 0.018 * k
    condong(r, (-4 + 3 * g) * k)

# ---------- interpolasi monoton (PCHIP): kecepatan kontinu ----------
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

# ---------- shot list: (nama, jenis, setup, kamera loc/target/lens) ----------
# Kamera dari selatan/barat koridor kebun-parit (posisi still disetujui);
# timur tertutup sekolah + gubuk, jangan taruh kamera di sana.
SHOTS = []
def shot(nama, jenis, setup, loc, target, lens=42):
    SHOTS.append((nama, jenis, setup, loc, target, lens))

def s_panen():
    hanya({"kardi"}); aset()
def s_tandan():
    hanya({"kardi"}); aset()
def s_tandan_bersih():
    hanya(set()); aset()
def s_dialog():
    hanya({"slamet", "kardi"}); aset()
def s_slamet():
    hanya({"slamet"}); aset()
def s_menunggu():
    hanya({"slamet"}); aset()
def s_burung():
    hanya(set()); aset(burung=12)
def s_musang():
    hanya(set()); aset(burung=10, musang=True)
def s_kaget():
    hanya({"slamet", "kardi"}); aset(burung=10, musang=True)
def s_duduk():
    hanya({"kardi", "slamet"}); aset(burung=10, musang=True)
def s_penutup():
    hanya({"kardi", "slamet"}); aset(burung=12, musang=True,
                                     tandan_slamet=True, gerobak=False)

# kamera kata pemicu: objek disebut -> langsung CU, hard cut 2,5-3,5 dtk
shot("01a_panen_tandan_matang", "panen", s_panen, (-32.0, -39.2, 2.6), (-34.3, -33.4, 0.7), 42)
shot("01b_angkut_gerobak_besi", "gerobak_cu", s_panen, (-32.4, -32.6, 1.7), (-34.3, -29.7, 0.6), 44)
shot("02a_semua_tandan_dipanen", "tumpukan_cu", s_tandan_bersih, (-32.2, -33.2, 1.9), (-34.4, -29.6, 0.75), 46)
shot("02b_tandan_merah_cu", "tandan_orbit", s_tandan, (-32.6, -29.4, 1.5), (-34.1, -26.2, 0.35), 48)
shot("02c_pohon_terakhir_parit", "ditinggal", s_tandan, (-32.5, -33.0, 2.4), (-34.1, -26.8, 0.45), 42)
shot("03a_slamet_menunjuk_tertawa", "slamet_heran", s_dialog, (-33.2, -32.6, 1.9), (-33.3, -28.3, 0.85), 44)
shot("03b_tandan_pohon_ujung_cu", "tandan_orbit", s_tandan_bersih, (-32.6, -29.6, 1.6), (-34.1, -26.2, 0.35), 48)
shot("04a_slamet_tertawa", "slamet_tertawa", s_dialog, (-33.4, -34.2, 2.2), (-33.7, -27.9, 0.8), 42)
shot("04b_kardi_senyum_diam", "kardi_senyum", s_dialog, (-33.3, -32.2, 1.85), (-33.8, -27.9, 0.95), 46)
shot("05a_slamet_tanya_busuk", "slamet_tanya", s_dialog, (-33.1, -32.8, 1.9), (-33.2, -28.4, 0.85), 44)
shot("06a_kardi_geleng_senyum", "kardi_geleng", s_dialog, (-33.3, -32.4, 1.85), (-33.8, -28.0, 0.95), 46)
shot("06b_gerobak_pulang_tandan_tinggal", "dorong_pulang", s_tandan, (-31.8, -34.6, 2.2), (-34.2, -30.4, 0.6), 42)
shot("07a_slamet_curiga", "slamet_curiga", s_slamet, (-33.1, -32.6, 1.9), (-32.9, -28.5, 0.9), 44)
shot("07b_slamet_rencana_sore", "slamet_ide", s_slamet, (-33.3, -33.2, 2.0), (-33.0, -28.2, 0.85), 44)
shot("08a_slamet_mengintip_semak", "menunggu", s_menunggu, (-34.6, -33.8, 2.3), (-33.2, -27.5, 0.6), 42)
shot("08b_langit_oranye_sore", "langit", s_menunggu, (-32.9, -33.8, 1.6), (-34.6, -27.0, 3.4), 42)
shot("08c_tandan_masih_di_sana", "parit_cu", s_tandan, (-35.2, -29.6, 1.7), (-34.2, -26.8, 0.2), 48)
shot("09a_kepak_burung_turun", "burung_turun", s_burung, (-32.6, -32.4, 2.6), (-34.2, -26.4, 1.0), 42)
shot("09b_burung_mematuk_brondolan_cu", "burung_makan", s_burung, (-32.7, -30.6, 1.7), (-34.1, -26.3, 0.3), 46)
shot("09c_tandan_ramai_burung", "burung_orbit", s_burung, (-32.9, -29.2, 1.3), (-34.1, -26.2, 0.3), 48)
shot("10a_musang_keluar_semak", "musang_keluar", s_musang, (-32.6, -31.2, 1.9), (-33.4, -25.8, 0.35), 44)
shot("10b_musang_ikut_makan_cu", "musang_makan", s_musang, (-32.2, -29.2, 1.8), (-33.5, -25.6, 0.3), 46)
shot("11a_slamet_kaget", "kaget", s_kaget, (-33.2, -32.4, 1.9), (-32.4, -27.8, 0.9), 46)
shot("11b_slamet_sadar_tertawa", "tertawa_besar", s_kaget, (-33.4, -34.0, 2.2), (-33.6, -28.0, 0.85), 42)
shot("12a_kardi_bawa_karung_kosong", "kardi_datang", s_duduk, (-33.6, -34.6, 2.3), (-32.8, -28.4, 0.6), 42)
shot("12b_kardi_duduk_menonton_pulang", "kardi_duduk_pulang", s_duduk, (-33.9, -34.6, 2.0), (-33.3, -27.8, 0.5), 42)
shot("13a_kardi_bicara_senyum", "kardi_bicara", s_kaget, (-33.3, -32.6, 1.9), (-33.4, -28.6, 0.9), 44)
shot("14a_slamet_tertawa_besar", "slamet_tertawa_besar", s_kaget, (-33.3, -33.4, 2.1), (-33.3, -28.4, 0.85), 44)
shot("14b_slamet_berjanji", "slamet_janji", s_penutup, (-33.1, -32.8, 1.9), (-32.9, -28.6, 0.9), 44)
shot("15a_dua_orang_tepi_parit", "penutup", s_penutup, (-34.2, -35.8, 2.8), (-33.2, -28.4, 0.5), 40)
shot("15b_burung_makan_cu_senja", "burung_senja_cu", s_penutup, (-31.85, -24.9, 1.7), (-34.1, -26.3, 0.3), 46)
shot("15c_tandan_tak_dipanen_ramai", "penutup_atas", s_penutup, (-31.2, -24.8, 5.5), (-33.8, -28.2, 0.5), 40)

def timeline():
    tj = os.path.join(BASE, "timeline.json")
    bobot = {}
    if os.path.exists(tj):
        bobot = json.load(open(tj))["bobot_detik"]
    hasil, f = [], 1
    for nama, jenis, setup, loc, target, lens in SHOTS:
        n = max(24, int(round(bobot.get(nama, 3.25) * FPS)))
        hasil.append((nama, jenis, setup, loc, target, lens, f, f + n - 1))
        f += n
    return hasil

TL = {x[0]: (x[6], x[7]) for x in timeline()}
TOTAL_DETIK = timeline()[-1][7] / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# ---------- perjalanan absolut (kontinu antar-shot) ----------
# Kardi: panen di tumpukan -> jalan ke pohon terakhir (dialog) ->
# dorong gerobak pulang ke selatan -> sore datang lagi bawa karung ->
# duduk tepi parit -> berdiri pulang pelan, berhenti bicara.
# Tanah kering koridor x~-33,4, tidak masuk parit (x -32,4), tidak
# menembus tandan (-34,1,-26,2) / semak / karung.
JALUR_KARDI = Jalur([
    (-33.9, -33.2, 0.0), (-33.7, -30.6, 0.0), (-33.8, -28.1, 0.0),
    (-34.55, -27.68, 0.0),          # ambil pegangan gerobak parkir
    (-34.55, -32.4, 0.0),           # dorong gerobak ke selatan
    (-34.0, -32.0, 0.0), (-33.5, -29.6, 0.0), (-33.45, -28.6, 0.05),
    (-33.5, -29.8, 0.0), (-33.3, -30.7, 0.0),          # pulang pelan
])
_KARDI_KEYS = [
    (T("01a_panen_tandan_matang"), 0.0),
    (T("01a_panen_tandan_matang", 1), 0.0),
    (T("02c_pohon_terakhir_parit", 1), JALUR_KARDI.cum[2]),
    (T("06a_kardi_geleng_senyum", 1), JALUR_KARDI.cum[2]),
    (T("06b_gerobak_pulang_tandan_tinggal", 1), JALUR_KARDI.cum[4]),
    (T("12a_kardi_bawa_karung_kosong"), JALUR_KARDI.cum[4]),
    (T("12a_kardi_bawa_karung_kosong", 1), JALUR_KARDI.cum[7]),
    (T("12b_kardi_duduk_menonton_pulang", 0.55), JALUR_KARDI.cum[7]),
    (T("13a_kardi_bicara_senyum"), JALUR_KARDI.total),
    (T("15a_dua_orang_tepi_parit"), JALUR_KARDI.total),
]
_s_kardi = pchip(_KARDI_KEYS)
# Slamet: dialog dekat tandan -> menunggu balik semak tepi parit ->
# kaget berdiri -> mendekat dengar Kardi.
JALUR_SLAMET = Jalur([
    (-32.9, -28.7, 0.0), (-33.2, -28.3, 0.03), (-33.45, -27.9, 0.05),
    (-33.1, -28.4, 0.03), (-32.7, -28.8, 0.0),
])
_SLAMET_KEYS = [
    (T("01a_panen_tandan_matang"), 0.0),
    (T("07b_slamet_rencana_sore", 1), 0.0),
    (T("08a_slamet_mengintip_semak", 0.7), JALUR_SLAMET.cum[2]),
    (T("11a_slamet_kaget", 1), JALUR_SLAMET.cum[2]),
    (T("12b_kardi_duduk_menonton_pulang", 1), JALUR_SLAMET.cum[3]),
    (T("13a_kardi_bicara_senyum", 1), JALUR_SLAMET.total),
    (T("15a_dua_orang_tepi_parit"), JALUR_SLAMET.total),
]
_s_slamet = pchip(_SLAMET_KEYS)
T15 = T("15a_dua_orang_tepi_parit")

def _turunan(f, tg):
    return (f(tg + 0.05) - f(tg - 0.05)) / 0.1

# ---------- manusia: jalan santai kontinu, fase dari jarak ----------
def manusia_pose(r, s, v, tg):
    """Pose dasar berdiri/jalan; gestur ditimpa gerak() sesudahnya.
    Cadence = v/stride 0,34 m (~1 langkah/dtk). Lengan berayun
    berlawanan kaki dari pivot bahu menyatu, badan condong + bob,
    kepala bergoyang dengan jeda; diam pun hidup (napas)."""
    G.pose_berdiri(r); d = G._parts(r)
    amp = min(1.0, abs(v) / 0.34)
    if amp > 0.03:
        ph = math.pi * s / 0.34
        fase, kos = math.sin(ph), math.cos(ph)
        d["kaki_kiri"].rotation_euler = (math.radians(30 * fase * amp), 0, 0)
        d["kaki_kanan"].rotation_euler = (math.radians(-30 * fase * amp), 0, 0)
        d["lengan_kiri"].rotation_euler = (math.radians(-26 * fase * amp), 0, math.radians(7))
        d["lengan_kanan"].rotation_euler = (math.radians(26 * fase * amp), 0, math.radians(-7))
        d["badan"].location = (0, 0, 0.55 + (0.028 * abs(kos) - 0.010) * amp)
        d["badan"].rotation_euler = (math.radians(6 * amp), 0,
                                     math.radians(3.5 * fase * amp))
        d["kepala"].rotation_euler = (
            math.radians(-3 * amp + 3 * math.sin(ph - 0.7) * amp), 0,
            math.radians(-4.5 * fase * amp))
    else:
        napas_ = math.sin(tg * 2 * math.pi * 0.28)
        d["badan"].location = (0, 0, 0.55 + 0.008 * napas_)
        d["badan"].scale = (1 + 0.012 * napas_, 1 + 0.012 * napas_,
                            1 - 0.010 * napas_)
        d["badan"].rotation_euler = (0, 0, math.radians(1.6 * math.sin(tg * 0.9)))
        d["kepala"].rotation_euler = (
            math.radians(2.5 * math.sin(tg * 0.7 + 1.0)), 0,
            math.radians(4.0 * math.sin(tg * 0.55)))
        ayun = math.sin(tg * 2 * math.pi * 0.28 + 0.6)
        d["lengan_kiri"].rotation_euler = (math.radians(5 * ayun), 0, math.radians(4))
        d["lengan_kanan"].rotation_euler = (math.radians(-5 * ayun), 0, math.radians(-4))
    return amp

DUDUK = {"kardi": False, "slamet": False}
def manusia_update(tg, jenis):
    kardi, slamet = root("kardi"), root("slamet")
    DUDUK["kardi"] = jenis in ("penutup", "penutup_atas", "burung_senja_cu") or \
        (jenis == "kardi_duduk_pulang" and tg < T("12b_kardi_duduk_menonton_pulang", 0.55))
    DUDUK["slamet"] = jenis in ("penutup", "penutup_atas", "burung_senja_cu")
    if tg >= T15:   # sejak itu: dua orang duduk tepi parit
        kardi.location = (-33.45, -27.9, 0.05)
        kardi.rotation_euler = (0, 0, math.radians(-18))
        slamet.location = (-33.45, -29.9, 0.05)
        slamet.rotation_euler = (0, 0, math.radians(-14))
        for r in (kardi, slamet):
            G.pose_duduk(r, 0.02)
        return
    s_k, v_k = _s_kardi(tg), _turunan(_s_kardi, tg)
    s_s, v_s = _s_slamet(tg), _turunan(_s_slamet, tg)
    (x_k, y_k, z_k), head_k = JALUR_KARDI.pos(s_k)
    (x_s, y_s, z_s), head_s = JALUR_SLAMET.pos(s_s)
    kardi.location = (x_k, y_k, z_k)
    slamet.location = (x_s, y_s, z_s)
    manusia_pose(kardi, s_k, v_k, tg)
    manusia_pose(slamet, s_s, v_s, tg + 1.7)
    if DUDUK["kardi"]:
        G.pose_duduk(kardi, 0.02)
    # arah hadap jalan mengikuti jalur; diam diatur gerak()
    if v_k > 0.05:
        kardi.rotation_euler = (0, 0, math.radians(head_k))
    if v_s > 0.05:
        slamet.rotation_euler = (0, 0, math.radians(head_s))

# ---------- burung: kepak turun, patuk menunduk makan brondolan ----
BURUNG = []
for i in range(12):
    r = bpy.data.objects[f"burung_sawit_{i+1:02d}"]
    sayap = {}
    for c in r.children:
        if c.name.startswith("burung_sayap_kiri"):
            sayap["kiri"] = c
        elif c.name.startswith("burung_sayap_kanan"):
            sayap["kanan"] = c
    BURUNG.append((r, sayap))
# titik makan di tanah kering sekitar tandan (tidak di parit/tandan)
_rng_b = random.Random(9)
TITIK_MAKAN = []
for i in range(12):
    cx, cy = (-34.1, -26.2) if i < 8 else (-34.2, -30.6)
    ang = i * math.tau / 8 + _rng_b.uniform(-0.25, 0.25)
    rr = _rng_b.uniform(0.58, 0.98)
    TITIK_MAKAN.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang),
                        math.degrees(math.atan2(math.cos(ang), -math.sin(ang))) + 180))
T_TURUN0, T_TURUN1 = T("09a_kepak_burung_turun"), T("09a_kepak_burung_turun", 0.92)

def burung_update(tg):
    for i, (r, sayap) in enumerate(BURUNG):
        mx, my, hadap = TITIK_MAKAN[i]
        if tg >= T15:
            # penutup: 6 di tandan terakhir, 4 di tandan Slamet, 2 terbang
            if i >= 10:
                ang = tg * 0.55 + i * 2.4
                r.location = (-34.0 + 1.6 * math.cos(ang), -28.4 + 1.6 * math.sin(ang),
                              1.7 + 0.3 * math.sin(tg * 1.3 + i))
                r.rotation_euler = (math.radians(10), 0, -ang)
                kepak = math.sin(tg * 16 + i * 2.0) * 0.95
            else:
                patuk = max(0.0, math.sin(tg * 3.4 + i * 1.93)) ** 2
                r.location = (mx, my, 0.09 + 0.012 * math.sin(tg * 6.8 + i * 1.93))
                r.rotation_euler = (math.radians(14 + 30 * patuk), 0,
                                    math.radians(hadap + 9 * math.sin(tg * 0.9 + i)))
                kepak = -0.66 + 0.08 * math.sin(tg * 3.4 + i)
            sayap["kiri"].rotation_euler = (0, kepak, 0)
            sayap["kanan"].rotation_euler = (0, -kepak, 0)
            continue
        # turun berputar dari pelepah (09a) lalu makan di tanah
        u = _ss((tg - T_TURUN0 - i * 0.16) / max(0.1, (T_TURUN1 - T_TURUN0)))
        if u < 1.0:
            ang = i * 2.39996 + (1 - u) * 4.2 + tg * 0.7
            rr = 0.4 + 2.0 * (1 - u)
            cx = mx + rr * math.cos(ang) * (1 - u * 0.55)
            cy = my + rr * math.sin(ang) * (1 - u * 0.55)
            cz = 0.09 + (3.1 - 0.09) * (1 - u) ** 1.35 + 0.25 * math.sin(tg * 2.2 + i)
            r.location = (cx, cy, cz)
            r.rotation_euler = (math.radians(16 * (1 - u) + 6), 0,
                                -ang + math.radians(hadap) * u)
            kepak = math.sin(tg * 17 + i * 2.1) * 1.0
        else:
            # makan: patuk menunduk berkala, sesekali kepak kecil + lompat
            patuk = max(0.0, math.sin(tg * 3.6 + i * 1.93)) ** 2
            lompat = bump((tg * 0.22 + i * 0.37) % 1.0, 0.5, 0.10)
            r.location = (mx + 0.05 * math.sin(tg * 0.8 + i * 2.2),
                          my + 0.05 * math.cos(tg * 0.7 + i),
                          0.09 + 0.012 * math.sin(tg * 7.2 + i * 1.93)
                          + 0.16 * lompat)
            r.rotation_euler = (math.radians(14 + 32 * patuk - 12 * lompat), 0,
                                math.radians(hadap + 10 * math.sin(tg * 0.9 + i * 1.3)))
            kepak = -0.66 + 0.08 * math.sin(tg * 3.6 + i) + 1.15 * lompat \
                * math.sin(tg * 19 + i)
        sayap["kiri"].rotation_euler = (0, kepak, 0)
        sayap["kanan"].rotation_euler = (0, -kepak, 0)

# ---------- musang: melangkah keluar semak, mengendus, makan -------
MUSANG = bpy.data.objects["musang_kecil"]
_musang_kepala = [c for c in MUSANG.children
                  if c.name.startswith("musang_kepala")][0]
_musang_kaki = [c for c in MUSANG.children if c.name.startswith("musang_kaki")]
_musang_ekor = [c for c in MUSANG.children_recursive
                if c.name.startswith("musang_ekor")][0]
JALUR_MUSANG = Jalur([
    (-31.0, -25.3, 0.08), (-32.4, -25.2, 0.07), (-33.2, -25.3, 0.0),
])
_MUSANG_KEYS = [
    (T("10a_musang_keluar_semak"), 0.0),
    (T("10a_musang_keluar_semak", 1), JALUR_MUSANG.total),
    (T("15a_dua_orang_tepi_parit"), JALUR_MUSANG.total),
]
_s_musang = pchip(_MUSANG_KEYS)

def musang_update(tg):
    if tg >= T15:
        MUSANG.location = (-33.3, -29.7, 0.0)
        MUSANG.rotation_euler = (0, 0, math.radians(40))
        s_m, v_m = JALUR_MUSANG.total, 0.0
    else:
        s_m, v_m = _s_musang(tg), _turunan(_s_musang, tg)
        (x, y, z), heading = JALUR_MUSANG.pos(s_m)
        MUSANG.location = (x, y, z + 0.012 * abs(math.sin(math.pi * s_m / 0.16))
                           * min(1.0, abs(v_m) / 0.3))
        if v_m > 0.04:
            MUSANG.rotation_euler = (0, 0, math.radians(heading + 90))
        elif tg >= T("10a_musang_keluar_semak", 1):
            MUSANG.rotation_euler = (0, 0, math.radians(52))
    amp = min(1.0, abs(v_m) / 0.3)
    fase = math.pi * s_m / 0.16
    for j, kaki in enumerate(_musang_kaki):
        # kaki diagonal bergantian melangkah (tidak meluncur)
        sgn = 1 if j in (0, 3) else -1
        kaki.rotation_euler = (math.radians(26 * sgn * math.sin(fase) * amp), 0, 0)
    if amp > 0.05:
        # mengendus sambil jalan: kepala rendah bergoyang
        _musang_kepala.rotation_euler = (
            math.radians(18 + 7 * math.sin(tg * 3.1)), 0,
            math.radians(9 * math.sin(tg * 2.3)))
    else:
        # makan brondolan: kepala menunduk mematuk-mengunyah berkala
        kunyah = max(0.0, math.sin(tg * 2.9)) ** 2
        _musang_kepala.rotation_euler = (
            math.radians(16 + 22 * kunyah), 0,
            math.radians(6 * math.sin(tg * 1.7)))
    _musang_ekor.rotation_euler = (0, 0, math.sin(tg * 1.9) * 0.10)

# ---------- gerobak + karung mengikuti cerita secara kontinu ------
KARUNG = bpy.data.objects.get("karung_sawit")
S_AMBIL = JALUR_KARDI.cum[3]     # Kardi tiba di pegangan
S_DORONG_AKHIR = JALUR_KARDI.cum[4]
JARAK_PEGANGAN = 1.72            # pusat gerobak di depan Kardi, tangan di ujung pegangan
def gerobak_karung_update(tg):
    """Gerobak TIDAK bergeser sendiri (20 Des 09:20): diam persis di
    tempat parkir sampai Kardi tiba dan tangannya menyentuh
    pegangan, lalu bergerak hanya selama didorong (pusat gerobak
    1,72 m di depan Kardi searah jalan), sesudahnya diam di tempat
    parkir akhir. Roda berputar sebanding jarak dorong / jari-jari,
    arah benar (depan lokal -Y), posisi kontinu tidak melompat."""
    kardi = root("kardi")
    s_k = _s_kardi(tg)
    if s_k <= S_AMBIL:
        GEROBAK.location = GEROBAK_PARKIR
        GEROBAK.rotation_euler = (0, 0, 0)
        jarak_dorong = 0.0
    elif s_k <= S_DORONG_AKHIR:
        # segmen dorong lurus ke selatan: gerobak persis di depan
        # Kardi, tidak ikut tikungan jalur pulang sesudahnya
        (x, y, z), heading = JALUR_KARDI.pos(s_k)
        GEROBAK.location = (-34.55, y - JARAK_PEGANGAN, 0.0)
        GEROBAK.rotation_euler = (0, 0, 0)
        jarak_dorong = s_k - S_AMBIL
    else:
        GEROBAK.location = (-34.55, -32.4 - JARAK_PEGANGAN, 0.0)
        GEROBAK.rotation_euler = (0, 0, 0)
        jarak_dorong = S_DORONG_AKHIR - S_AMBIL
    for pivot in GEROBAK_RODA:
        pivot.rotation_euler = (jarak_dorong / R_RODA, 0, 0)
    if KARUNG:
        if tg < T("12a_kardi_bawa_karung_kosong"):
            KARUNG.location = (-35.35, -28.55, 0.0)
        elif tg < T("12b_kardi_duduk_menonton_pulang"):
            KARUNG.location = (kardi.location.x - 0.55, kardi.location.y + 0.15,
                               0.12 + 0.03 * math.sin(tg * 6.0))
        elif tg >= T15:
            KARUNG.location = (-33.9, -28.7, 0.05)
        else:
            KARUNG.location = (-33.9, -28.15, 0.05)

# ---------- hidup global per frame ----------
def hidup(tg):
    cahaya(tg, TOTAL_DETIK)
    if ARUS:
        ARUS.inputs["Location"].default_value = (0.0, tg * 0.55, 0.0)
    for o, x0, y0, v in BUSA:
        y = -38 + ((y0 + 38 - tg * v) % 13)
        o.location = (G.parit_pusat_x(y) + x0 + math.sin(tg * 1.7 + y0) * 0.04, y,
                      0.042 + math.sin(tg * 3.1 + y0 * 2) * 0.003)
    for idx, (o, base, x, y) in enumerate(PELEPAH):
        # daun sawit bergoyang kena angin sepoi (Yang Mulia 20 Des
        # 01:47): tiap pelepah fase + amplitudo berbeda wajar,
        # hembusan pelan berkala, tidak kaku tidak liar
        fase = idx * 2.39996 + x * 0.55 + y * 0.42
        amp = 0.016 + 0.010 * (0.5 + 0.5 * math.sin(idx * 1.71))
        hembus = 0.65 + 0.35 * math.sin(tg * 0.45 + x * 0.2 + y * 0.15)
        g = (math.sin(tg * 1.35 + fase) * amp
             + math.sin(tg * 2.6 + fase * 1.7) * amp * 0.4) * hembus
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7,
                            base[2] + g * 0.35)
    for o, base, x, y in PADI:
        g = math.sin(tg * 1.9 + x * 0.55 + y * 0.38) * 0.045 \
            + math.sin(tg * 3.7 + x * 1.3) * 0.016
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    for o, base, x, y in RUMPUT:
        g = math.sin(tg * 2.3 + x * 0.9 + y * 0.7) * 0.030 \
            + math.sin(tg * 4.1 + x * 1.7) * 0.010
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    for o, base, x, y in SEMAK:
        g = math.sin(tg * 1.8 + x * 1.4 + y) * 0.012
        o.rotation_euler = (base[0] + g, base[1] + g * 0.6, base[2])
    for r, x0 in AWAN:
        r.location.x = -76 + ((x0 + 76 + tg * 0.55) % 90)
    for i, o in enumerate(DAUN):
        jatuh = (tg * 0.16 + i * 0.31) % 1.0
        o.location = (-33.4 + math.sin(tg * 1.8 + i * 2.4) * 1.0 + i * 0.25,
                      -27.6 + math.cos(tg * 1.2 + i) * 1.3 + jatuh * 1.1,
                      2.9 - jatuh * 2.75)
        o.rotation_euler = (tg * 2.4 + i, tg * 1.9, i * 1.3)
    for i, (kr, sayap) in enumerate(KUPU):
        cx, cy, cz = ((-32.2, -27.0, 0.95) if i == 0 else (-33.8, -31.5, 1.05))
        kr.location = (cx + math.sin(tg * 0.53 + i * 2.4) * 1.2,
                       cy + math.cos(tg * 0.41 + i * 1.7) * 1.5,
                       cz + math.sin(tg * 1.9 + i) * 0.22)
        kr.rotation_euler = (0, 0, math.sin(tg * 0.53 + i * 2.4) * 0.9)
        kepak = math.sin(tg * 17 + i * 2.0) * 0.85
        for o, sx in sayap:
            o.rotation_euler = (0, kepak * sx, 0)
    magrib = _ss((tg - T("08a_slamet_mengintip_semak")) / 12.0)
    for i, o in enumerate(KUNANG):
        o.location = (-32.7 + math.sin(tg * 0.8 + i * 2.1) * 0.8,
                      -28.6 + math.cos(tg * 0.63 + i * 1.7) * 2.2,
                      0.55 + math.sin(tg * 1.4 + i) * 0.28)
        s = magrib * (0.5 + 0.5 * math.sin(tg * 2.6 + i * 1.9))
        o.scale = (0.02 * s + 0.001,) * 3
        o.hide_render = s < 0.06
    # riak arus menghantam tebing/akar parit (pusat tetap + tandan)
    riak_asli_update(tg, [(G.parit_pusat_x(-26.4) - 0.15, -26.4, 0.8),
                          (G.parit_pusat_x(-28.9) + 0.1, -28.9, 0.65),
                          (G.parit_pusat_x(-31.8) - 0.2, -31.8, 0.75),
                          (G.parit_pusat_x(-34.6) + 0.05, -34.6, 0.6)])

# ---------- ekspresi + gestur per shot (terbaca medium) ----------
def gerak(jenis, t, u, nama, tg):
    slamet, kardi = root("slamet"), root("kardi")
    if jenis not in ("dorong_pulang", "kardi_datang", "kardi_pulang",
                     "penutup", "penutup_atas", "kardi_duduk_pulang", "burung_senja_cu"):
        # arah hadap dasar diam = 3/4 ke kamera selatan
        slamet.rotation_euler = (0, 0, math.radians(18))
        kardi.rotation_euler = (0, 0, math.radians(-6))
    if jenis == "kardi_duduk_pulang":
        kardi.rotation_euler = (0, 0, math.radians(-20))
        slamet.rotation_euler = (0, 0, math.radians(14))
    G.set_expr(slamet, "senyum"); G.set_expr(kardi, "senyum")
    if jenis == "panen":
        # membungkuk memanen, meraih tandan bergantian (gerak_*)
        G.gerak_membungkuk(kardi, tg, 0.85, "senyum")
        kepala(kardi, tunduk=24, miring=6 * math.sin(tg * 2.2))
    elif jenis in ("tumpukan_cu", "gerobak_cu"):
        if jenis == "tumpukan_cu":
            G.gerak_membungkuk(kardi, tg, 0.7, "senyum")
        else:
            # berjalan membawa tandan ke gerobak: lengan ke depan
            d = G._parts(kardi)
            for sisi, sx in (("kiri", -1), ("kanan", 1)):
                d["lengan_" + sisi].rotation_euler = (
                    math.radians(-62), math.radians(-14 * sx), 0)
            kepala(kardi, tunduk=10, toleh=-8)
            condong(kardi, 8)
    elif jenis == "ditinggal":
        # Kardi berjalan pergi, tandan tertinggal; sesekali menoleh
        kepala(kardi, tunduk=4, toleh=-24 * bump(u, 0.6, 0.3))
        lambai(kardi, tg, bump(u, 0.25, 0.2) * 0.5)
    elif jenis == "tandan_orbit":
        kepala(kardi, tunduk=8, toleh=-16)
        tangan_dada(kardi, 0.5 + 0.4 * bump(u, 0.55))
        napas(kardi, tg, 0.7)
    elif jenis == "slamet_heran":
        G.set_expr(slamet, "kaget")
        if u < 0.45:
            tunjuk(slamet, _ss(u * 3.2))
            kepala(slamet, tunduk=2, miring=12, toleh=-20)
        else:
            garuk_kepala(slamet, bump(u, 0.72, 0.26))
            kepala(slamet, tunduk=4, miring=-11, toleh=-8)
        condong(slamet, 7 * bump(u, 0.5)); napas(slamet, t)
        tangan_dada(kardi, 0.6); kepala(kardi, tunduk=5, miring=6, toleh=14)
    elif jenis == "slamet_tertawa":
        if u < 0.74:
            tertawa_besar(slamet, tg, bump(u, 0.37, 0.42))
            kepala(slamet, tunduk=-9, miring=7 * math.sin(tg * 5.0), toleh=-12)
        else:
            G.set_expr(slamet, "senyum"); tunjuk(slamet, _ss((u - 0.74) * 3.8))
            kepala(slamet, tunduk=6, toleh=-24)
        tangan_dada(kardi, 0.65); kepala(kardi, tunduk=5, miring=6, toleh=12)
        napas(kardi, tg, 0.7)
    elif jenis in ("kardi_senyum", "kardi_geleng"):
        # bahagia senyum lebar + blush, diam tidak menjawab / menggeleng
        tangan_dada(kardi, 0.55 + 0.45 * bump(u, 0.5))
        geleng = 16 * math.sin(tg * 2.6) if jenis == "kardi_geleng" else 0
        kepala(kardi, tunduk=5 + 9 * bump(u, 0.62), miring=6,
               toleh=12 + geleng)
        napas(kardi, tg, 0.7)
        if jenis == "kardi_senyum":
            G.set_expr(slamet, "kaget" if u < 0.45 else "senyum")
            kepala(slamet, tunduk=2, miring=-11, toleh=-16)
            bahu_angkat(slamet, bump(u, 0.7, 0.22) * 0.8)
        else:
            G.set_expr(slamet, "kaget" if u < 0.55 else "senyum")
            tangan_mulut(slamet, bump(u, 0.45, 0.3))
            kepala(slamet, tunduk=3, miring=-10, toleh=-14)
    elif jenis == "slamet_tanya":
        # "busuk itu, Pak?" bicara ekspresif + bahu angkat + tertawa
        if u < 0.62:
            G.gerak_bicara(slamet, tg, 1.15)
            kepala(slamet, tunduk=3, miring=-9, toleh=-16)
            if bump(u, 0.4, 0.22) > 0.05:
                bahu_angkat(slamet, bump(u, 0.4, 0.22) * 0.85)
        else:
            tertawa_besar(slamet, tg, bump(u, 0.82, 0.24))
            kepala(slamet, tunduk=-8, toleh=-12)
        tangan_dada(kardi, 0.65); kepala(kardi, tunduk=5, miring=6, toleh=12)
    elif jenis == "dorong_pulang":
        # awal shot: jalan mengambil pegangan (lengan ayun jalan);
        # sesudah tangan menyentuh pegangan baru pose mendorong
        k_dorong = _ss((u - 0.13) / 0.10)
        if k_dorong > 0.01:
            d = G._parts(kardi)
            for sisi, sx in (("kiri", -1), ("kanan", 1)):
                d["lengan_" + sisi].rotation_euler = (
                    math.radians(-52 * k_dorong), math.radians(-10 * sx * k_dorong), 0)
        condong(kardi, 13 * k_dorong)
        kepala(kardi, tunduk=8, toleh=-18 * bump(u, 0.3, 0.25))
    elif jenis in ("slamet_curiga", "slamet_ide"):
        if jenis == "slamet_curiga":
            G.set_expr(slamet, "kaget" if u < 0.5 else "senyum")
            garuk_kepala(slamet, bump(u, 0.45, 0.34))
            kepala(slamet, tunduk=4, miring=12, toleh=-14)
            condong(slamet, 8 * bump(u, 0.5))
        else:
            # ide: angkat tangan lalu tangan dahi memandang tandan
            if u < 0.45:
                angkat_tangan(slamet, _ss(u * 3.2))
                kepala(slamet, tunduk=-8, miring=-8, toleh=-10)
            else:
                tangan_dahi(slamet, _ss((u - 0.45) * 3.2))
                kepala(slamet, tunduk=4, miring=8, toleh=-24)
            condong(slamet, 9 * bump(u, 0.6))
        napas(slamet, t)
    elif jenis in ("menunggu", "parit_cu", "langit"):
        # menunggu diam-diam merunduk balik semak, mata ke tandan
        G.set_expr(slamet, "kaget")
        d = G._parts(slamet)
        d["badan"].rotation_euler = (math.radians(-16), 0, 0)
        d["badan"].location.z = 0.47 + math.sin(tg * 2.3) * 0.008
        kepala(slamet, tunduk=6, miring=-14, toleh=-26)
        tangan_dahi(slamet, 0.8)
        if jenis == "parit_orbit":
            kepala(slamet, tunduk=10, miring=-10, toleh=-20)
    elif jenis in ("burung_turun", "burung_makan", "burung_orbit",
                   "musang_keluar", "musang_makan"):
        # Slamet mengintip kaget dari semak (latar), tangan ke mulut
        G.set_expr(slamet, "kaget")
        d = G._parts(slamet)
        d["badan"].rotation_euler = (math.radians(-13), 0, 0)
        d["badan"].location.z = 0.49
        tangan_mulut(slamet, 0.75 + 0.25 * bump(u, 0.5))
        kepala(slamet, tunduk=5, miring=-12, toleh=-24)
    elif jenis == "kaget":
        # kaget: alis naik mulut O, tangan ke mulut, badan mundur;
        # frame bergetar +-0,3 dtk di kamera_anim (hanya momen ini)
        if u < 0.68:
            G.set_expr(slamet, "kaget")
            tangan_mulut(slamet, _ss(u * 4))
            kepala(slamet, tunduk=-10, miring=-8, toleh=-14)
            condong(slamet, -9 * _ss(u * 3))
            angkat_tangan(slamet, _ss(u * 4) * 0.7, "kiri")
        else:
            G.set_expr(slamet, "senyum")
            tangan_dada(slamet, _ss((u - 0.68) * 3))
            kepala(slamet, tunduk=4, miring=9, toleh=-12)
        tangan_dada(kardi, 0.6); kepala(kardi, tunduk=5, miring=6, toleh=10)
    elif jenis == "tertawa_besar":
        tertawa_besar(slamet, tg, 0.35 + 0.65 * bump(u, 0.45, 0.48))
        kepala(slamet, tunduk=-9, miring=7 * math.sin(tg * 5.0), toleh=-10)
        tangan_dada(kardi, 0.65); kepala(kardi, tunduk=5, miring=6, toleh=10)
        napas(kardi, tg, 0.7)
    elif jenis == "kardi_datang":
        # datang membawa karung kosong: lengan kiri memegang karung
        d = G._parts(kardi)
        d["lengan_kiri"].rotation_euler = (math.radians(-38), math.radians(24), 0)
        kepala(kardi, tunduk=7, toleh=-16)
        G.set_expr(slamet, "kaget" if u < 0.5 else "senyum")
        tangan_mulut(slamet, bump(u, 0.45, 0.34))
        kepala(slamet, tunduk=4, miring=-10, toleh=-18)
    elif jenis == "kardi_duduk_pulang":
        # duduk tepi parit menonton burung+musang, senyum tenang
        G.set_expr(kardi, "senyum")
        d = G._parts(kardi)
        d["lengan_kiri"].rotation_euler = (math.radians(-30), math.radians(18), 0)
        d["lengan_kanan"].rotation_euler = (math.radians(-30), math.radians(-18), 0)
        kepala(kardi, tunduk=8 + 6 * bump(u, 0.65), miring=6, toleh=-14)
        G.set_expr(slamet, "kaget" if u < 0.45 else "senyum")
        tangan_dahi(slamet, bump(u, 0.55, 0.36))
        kepala(slamet, tunduk=5, miring=-9, toleh=-20)
    elif jenis == "kardi_pulang_tak_terpakai":
        # pulang tanpa mengambil tandan; melambai kecil ke burung
        lambai(kardi, tg, bump(u, 0.35, 0.3) * 0.8)
        kepala(kardi, tunduk=6, toleh=-20)
        G.set_expr(slamet, "senyum")
        tangan_dada(slamet, bump(u, 0.6, 0.36))
        kepala(slamet, tunduk=6, miring=-8, toleh=-16)
    elif jenis == "kardi_bicara":
        # "Yang terakhir itu jatah mereka, Met." bicara + tunjuk tandan
        if u < 0.55:
            G.gerak_bicara(kardi, tg, 0.8)
            kepala(kardi, tunduk=4, miring=6, toleh=14)
        else:
            tunjuk(kardi, _ss((u - 0.55) * 3.2))
            kepala(kardi, tunduk=8, miring=5, toleh=22)
        G.set_expr(slamet, "kaget" if u < 0.4 else "senyum")
        kepala(slamet, tunduk=3, miring=-10, toleh=-14)
        napas(slamet, t, 0.8)
    elif jenis == "slamet_dengar":
        G.set_expr(slamet, "senyum")
        tangan_dada(slamet, 0.5 + 0.5 * bump(u, 0.55))
        kepala(slamet, tunduk=5 + 11 * bump(u, 0.68), miring=-8, toleh=-14)
        napas(slamet, t, 0.8)
        tangan_dada(kardi, 0.65); kepala(kardi, tunduk=5, miring=6, toleh=12)
    elif jenis == "slamet_tertawa_besar":
        tertawa_besar(slamet, tg, 0.35 + 0.65 * bump(u, 0.45, 0.48))
        kepala(slamet, tunduk=-9, miring=7 * math.sin(tg * 5.0), toleh=-10)
        tangan_dada(kardi, 0.65); kepala(kardi, tunduk=5, miring=6, toleh=12)
        napas(kardi, tg, 0.7)
    elif jenis == "slamet_janji":
        if u < 0.5:
            tertawa_besar(slamet, tg, bump(u, 0.26, 0.34))
            kepala(slamet, tunduk=-9, toleh=-10)
        else:
            G.set_expr(slamet, "senyum")
            angkat_tangan(slamet, _ss((u - 0.5) * 3.2))
            kepala(slamet, tunduk=-6, miring=-7, toleh=-16)
            condong(slamet, 7 * bump(u, 0.75))
        tangan_dada(kardi, 0.65); kepala(kardi, tunduk=5, miring=6, toleh=12)
    elif jenis == "tandan2_orbit_tak_terpakai":
        G.set_expr(slamet, "senyum"); tunjuk(slamet, bump(u, 0.5, 0.4))
        kepala(slamet, tunduk=9, toleh=-22)
        tangan_dada(kardi, 0.6); kepala(kardi, tunduk=6, miring=6, toleh=10)
    elif jenis in ("penutup", "penutup_atas", "burung_senja_cu"):
        # dua orang duduk menonton; Slamet tertawa kecil, Kardi senyum
        for r, expr in ((kardi, "senyum"), (slamet, "tertawa")):
            G.set_expr(r, expr)
            d = G._parts(r)
            d["lengan_kiri"].rotation_euler = (math.radians(-30), math.radians(18), 0)
            d["lengan_kanan"].rotation_euler = (math.radians(-30), math.radians(-18), 0)
        kepala(kardi, tunduk=8 + 6 * bump(u, 0.6), miring=6, toleh=-12)
        g = math.sin(tg * 2 * math.pi * 2.2)
        kepala(slamet, tunduk=-5 + 4 * g, miring=7 * math.sin(tg * 4.6), toleh=-10)
        d = G._parts(slamet)
        d["badan"].scale = (1.04 + 0.02 * g, 1.04 + 0.02 * g, 0.97 - 0.02 * g)

# ---------- kamera kata pemicu ----------
GETAR_KAGET = {"11a_slamet_kaget": 0.16}   # hanya momen kaget, +-0,3 dtk

def kamera_anim(jenis, u, loc, target, lens, nama, tg, dur):
    loc, target = Vector(loc), Vector(target)
    if jenis == "panen":
        # shot pembuka (20 Des 09:21): dari atas perkebunan sawit
        # luas lalu zoom/menukik halus ke Pak Kardi sesuai narasi,
        # berakhir framing rapat; jalur dari tenggara di atas koridor
        # kebun dari barat daya, tidak menembus pelepah/atap sekolah.
        e = _ss(min(1.0, u / 0.78))
        pos_awal = Vector((-30.5, -49.0, 16.0))
        tgt_awal = Vector((-37.0, -30.5, 0.5))
        pos = pos_awal.lerp(loc, e)
        pos.z = pos_awal.z + (loc.z - pos_awal.z) * e * e \
            + math.sin(e * math.pi) * 1.4
        pos.x += math.sin(e * math.pi) * 2.4   # lengkung timur, hindari mahkota
        target = tgt_awal.lerp(target, e)
        cam.location = pos; cam.data.lens = 34 + (lens - 34) * e
        cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
        return
    if jenis in ("kaget", "tertawa_besar"):
        lp = root("slamet").location
        target = Vector((lp.x - 0.2, lp.y + 0.1, 0.85))
        skala = 1.14 - 0.14 * _ss(min(1.0, u * 1.6))
        pos = target + Vector((-0.3 * skala, -4.3 * skala, 1.05))
    elif jenis in ("tandan_orbit", "burung_orbit", "parit_orbit",
                   "burung_senja_cu", "musang_makan"):
        ang = (u - 0.5) * math.radians(30)   # prop kecil dikitari aman
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca, rel.z))
        pos = pos.lerp(loc, 0.25)
    elif jenis == "langit":
        e = _ss(u)   # kamera naik menatap langit oranye di atas pelepah
        pos = loc + Vector((0, 1.2 * e, 1.5 * e))
        target = target.lerp(Vector((-35.2, -24.5, 5.2)), e)
    elif jenis == "kardi_duduk_pulang":
        e = _ss(max(0.0, (u - 0.55) / 0.45))   # pan mengikuti pulang
        pos = loc + Vector((0.4 * e, -0.8 * e, 0.2 * e))
        target = target.lerp(Vector((-33.2, -29.6, 0.6)), e)
    elif jenis == "penutup_atas":
        e = _ss(u)   # lanskap magrib: zoom out dari atas
        pos = loc + Vector((2.0 * e, 2.5 * e, 2.5 * e))
        target = target.lerp(Vector((-33.2, -28.2, 0.2)), e)
    elif jenis in ("ditinggal", "dorong_pulang", "kardi_datang",
                   "kardi_pulang", "burung_turun", "musang_keluar"):
        # steady shot: aktor/hewan melewati frame, gerak pelan terbatas
        pos = loc + Vector((0, 0, 0.06 * _ss(min(1.0, u * 1.5))))
    elif jenis in ("slamet_janji",):
        # tak ada objek disebut: kamera menyamping pelan lalu berhenti
        ang = (u - 0.5) * math.radians(20) * _ss(min(1.0, u * 1.4))
        rel = loc - target
        ca, sa = math.cos(ang), math.sin(ang)
        pos = target + Vector((rel.x * ca - rel.y * sa,
                               rel.x * sa + rel.y * ca, rel.z))
    else:
        # objek disebut: langsung CU, slide cepat lalu hold
        arah = target - loc; arah.normalize()
        e = 1 - (1 - min(1.0, u * 1.6)) ** 3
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
_KHUSUS = ("AM_", "tandan_", "brondolan", "burung_sawit", "musang_",
           "parit_", "riak_parit", "karung_", "egrek_", "semak_",
           "tumpukan_tandan", "gerobak_besi", "busa_parit", "awan",
           "daun_jatuh", "kupu_", "kunang_sawit", "gubuk_",
           "rumpun_nyata")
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
                d > 46 and 'gunung' not in o.name.lower()
                and 'tanah' not in o.name.lower())

# ---------- slim blend mandiri untuk release GitHub ----------
def slim():
    simpan_aktor = ("AM_slamet", "AM_kardi")
    # aset cerita lain tidak dipakai: buang agar slim ringan
    buang_prefix = ("bebek_", "anjing_", "kandang_bebek", "ikan_",
                    "riak_saluran", "burung_sore", "kunang_senja",
                    "selokan_", "kebun_singkong", "singkong_",
                    "jalan_belakang", "busa_arus", "cipratan_",
                    "riak_air_asli", "riak_selokan", "riak_cincin")
    for o in list(bpy.data.objects):
        if o.name.startswith(buang_prefix):
            bpy.data.objects.remove(o, do_unlink=True); continue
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
        # hanya objek tampil wilayah cerita + latar jauh gunung/tanah
        d = math.hypot(o.location.x + 34, o.location.y + 30)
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
    tujuan = os.path.join(BASE, "slim_desa_sawit.blend")
    bpy.ops.wm.save_as_mainfile(filepath=tujuan, compress=True)
    print("SLIM", tujuan, os.path.getsize(tujuan),
          "objek", len(bpy.data.objects), flush=True)
    for img in bpy.data.images:
        if img.size[0]:
            print("SLIM_IMG", img.name, tuple(img.size),
                  "packed", bool(img.packed_file), flush=True)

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
        tg = f / FPS
        hidup(tg)
        manusia_update(tg, jenis)
        gerak(jenis, t, u, nama, tg)
        setup()   # set_expr di gerak tidak boleh memunculkan aktor tersembunyi
        burung_update(tg)
        musang_update(tg)
        gerobak_karung_update(tg)
        kamera_anim(jenis, u, loc, target, lens, nama, tg, (s1 - s0 + 1) / FPS)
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
elif args and args[0] == "qa":
    # qa OUTDIR SAMPLES WIDTH FRAME... : frame uji dari slim
    outdir = args[1]
    for fr in [int(x) for x in args[4:]]:
        render(fr, fr, outdir, int(args[2]), int(args[3]))
elif args and args[0] == "total":
    tl = timeline()
    print("TOTAL_FRAME", tl[-1][7], "SHOT", len(tl))
    for x in tl:
        print("SHOTRANGE", x[0], x[6], x[7])
print("ANIMASI_SELESAI")
