"""Animasi video Beringin V2 — RENDER ULANG PENUH (keputusan Yang Mulia
12 Des 08:52 WIB). V1 ditolak: kamera one-take lambat "seperti siput",
close-up aspal retak/longsor tidak ada, karakter diam membeku.

ATURAN V2 RONDE 2 (arahan Yang Mulia 12 Des 11:08 WIB):
  - Efek perpindahan kamera ronde 1 disukai, TAPI jangan terlalu banyak
    zoom in. Tiap shot LANGSUNG dibuka pada framing close-up objeknya
    (hard cut), lalu kamera hanya ngeslide CEPAT menyamping/mengikuti
    objek yang disebut narator pada jarak yang nyaris tetap. Tidak ada
    push-in/zoom-in mendekat dan tidak ada drift lambat.
  - Begitu narator menyebut objek, kamera sudah close-up di objek itu
    (timing kata dari transkripsi faster-whisper vo-full.wav):
    meretakkan aspal 11,44 | menyumbat saluran 14,68 | hujan deras 28,10 |
    longsor 36,50 | tetap utuh 41,02 | menahan tebing 46,52 |
    longsor 58,44 | tidak retak 62,72 | 15 juta 67,68 | 75 juta 72,78 |
    modalnya nol 75,28.
  - Karakter EKSPRESIF dan bergerak nyaris terus-menerus di SEMUA beat
    (gaya referensi RibutApaSih/Cerita Cerdas): gestur besar terbaca,
    transisi 5 frame, pantulan gestur di antara pose, berjalan/berpindah
    posisi, kaget/menunjuk berulang/menggeleng/angguk/angkat tangan.
    Tidak ada yang berdiri diam.
  - Beat hujan: langit gelap sungguhan, hujan rapat miring, cipratan,
    riak saluran + jalan, permukaan jalan basah mengkilap.
  - Bumbu kehidupan: kanopi bergoyang lebih hidup, daun jatuh, burung
    melintas, asap warung, ayam latar, debu/angin ringan, air mengalir.
    Semua bergerak kecuali bangunan/infrastruktur.
  - Properti aspal retak ADA di tepi jalan dekat akar (beat 2 close-up);
    longsor close-up penuh + bergerak meluncur (beat 3 + 4).

Penggunaan:
  blender -b --python beringin_video_v3.py -- stills  # still semua shot
  blender -b --python beringin_video_v3.py -- frame 287
  blender -b --python beringin_video_v3.py -- render  # HANYA setelah
      still disetujui Yang Mulia + antrean CPU (frame ke frames-v3/)
"""
import sys
import os
import math
import time
import json
import random
import bpy

BASE = os.environ.get("IKAN_HOME", "/home/hatch/workspace/ikan-sawah/")
FRAMES_DIR = os.environ.get("IKAN_FRAMES", BASE + "frames/")
STILLS_DIR = BASE + "stills/"
FPS = 24
TOTAL = 2400
# Batas beat terkunci dari VO (sama v1).
BEATS = [(0,239),(240,719),(720,1199),(1200,1799),(1800,2399)]

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "stills"
ARG_FRAME = int(argv[1]) if MODE == "frame" and len(argv) > 1 else None

bpy.ops.wm.open_mainfile(filepath=os.environ.get("IKAN_BLEND", "/home/hatch/workspace/desa-tetap/desa.blend"))

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.cycles.transmission_bounces = 1
scene.cycles.transparent_max_bounces = 2
scene.cycles.volume_bounces = 0
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.fps = FPS
scene.render.use_persistent_data = True
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.frame_start = 0
scene.frame_end = TOTAL - 1

random.seed(7)


def action_fcurves(action):
    if action is None:
        return []
    if hasattr(action, "fcurves"):
        return list(action.fcurves)
    out = []
    for _layer in action.layers:
        for _strip in _layer.strips:
            for _cb in getattr(_strip, "channelbags", []):
                out.extend(_cb.fcurves)
    return out


def find_fcurve(action, path, index):
    for _fc in action_fcurves(action):
        if _fc.data_path == path and _fc.array_index == index:
            return _fc
    return None

# ------------------------------------------------------------------
# V3 GAYA TETAP (disetujui Yang Mulia 12 Des 12:25 WIB): karakter 3D
# warna-warni visual 2.5D, dunia desa-tetap lebih cerah kartun.
# Warna sehidup still tes gaya-baru2-2b.png / gaya-baru2-angle2.png.
# ------------------------------------------------------------------
_residents = {o.name[:-5] for o in bpy.data.objects
              if o.name.endswith("_base")}
for o in bpy.data.objects:
    if o.name.split("_")[0] in _residents:
        o.hide_render = True  # kartu datar lama disembunyikan semua

_w = scene.world
if _w and _w.use_nodes:
    for _n in _w.node_tree.nodes:
        if _n.type == 'BACKGROUND':
            _n.inputs["Strength"].default_value = 0.85
for _o in bpy.data.objects:
    if _o.type == 'LIGHT' and _o.data.type == 'SUN':
        _o.data.energy = max(_o.data.energy, 3.2)
        _o.data.color = (1.0, 0.96, 0.88)

# Fill lembut dari selatan (arah kamera), tanpa bayangan — kulit tidak
# menggelap kecoklatan di bawah naungan kanopi.
FILL = bpy.data.lights.new("fill_karakter_v3", 'SUN')
FILL.energy = 0.9
FILL.color = (1.0, 0.94, 0.86)
FILL.use_shadow = False
_fo = bpy.data.objects.new("fill_karakter_v3", FILL)
scene.collection.objects.link(_fo)
_fo.rotation_euler = (math.radians(55), 0, math.radians(180))

# Saturasi dunia lewat compositor node group (konsisten tiap frame,
# bukan pasca-proses per gambar). Diredam saat hujan lewat sky_key.
_comp = bpy.data.node_groups.new("SaturasiV3", "CompositorNodeTree")
_comp.interface.new_socket(name="Image", in_out='INPUT',
                           socket_type='NodeSocketColor')
_comp.interface.new_socket(name="Image", in_out='OUTPUT',
                           socket_type='NodeSocketColor')
_cin = _comp.nodes.new("NodeGroupInput")
_cout = _comp.nodes.new("NodeGroupOutput")
SAT_NODE = _comp.nodes.new("CompositorNodeHueSat")
SAT_NODE.inputs["Saturation"].default_value = 1.15
SAT_NODE.inputs["Value"].default_value = 1.02
_comp.links.new(_cin.outputs[0], SAT_NODE.inputs["Image"])
_comp.links.new(SAT_NODE.outputs["Image"], _cout.inputs[0])
scene.compositing_node_group = _comp
Z0 = {"tarmi": 0.12, "darto": 0.12, "yati": 0.12}

# ------------------------------------------------------------------
# KARAKTER 3D WARNA-WARNI VISUAL 2.5D (gaya tetap desa-tetap,
# disetujui Yang Mulia 12 Des 12:25 WIB). Pembangun + palet warna
# hidup dari tes-gaya-25d/tes_gaya_warna2.py, dibuat berartikulasi:
# lengan/kaki dua ruas digerakkan per keyframe, badan condong dari
# pinggul, kepala bisa goyang/menoleh, wajah ekspresif (alis +
# mulut senyum/kaget/teriak-terbuka).
# Aturan ekspresi Yang Mulia (12 Des 12:26 WIB):
#   TERTAWA  = mulut terbuka, kepala sedikit goyang, tangan terangkat
#              ke atas, perut bergoyang mengembang-mengempis.
#   MENANGIS = kedua tangan ke arah mata seperti mengusap air mata,
#              bahu sedikit terguncang.
# Koordinat pose: lokal karakter, menghadap -Y (kamera selatan),
# z dari tanah. kanan = sisi +X, kiri = sisi -X.
# ------------------------------------------------------------------
import bmesh
from mathutils import Vector


def char_mat(name, rgb, emit=0.58):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85
    em = nodes.new('ShaderNodeEmission')
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = 1.12
    mix = nodes.new('ShaderNodeMixShader')
    mix.inputs["Fac"].default_value = emit
    links.new(bsdf.outputs[0], mix.inputs[1])
    links.new(em.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    return m


def _outline_mat():
    m = bpy.data.materials.new("outline_25d_v3")
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    nodes.remove(nodes["Principled BSDF"])
    geo = nodes.new('ShaderNodeNewGeometry')
    transp = nodes.new('ShaderNodeBsdfTransparent')
    diff = nodes.new('ShaderNodeBsdfDiffuse')
    diff.inputs["Color"].default_value = (0.015, 0.015, 0.02, 1.0)
    mix = nodes.new('ShaderNodeMixShader')
    links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    links.new(diff.outputs[0], mix.inputs[1])
    links.new(transp.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    return m


OUTLINE = _outline_mat()
HITAM = char_mat("hitam_25d_v3", (0.02, 0.02, 0.025), emit=0.15)
KULIT = char_mat("kulit_25d_v3", (1.0, 0.74, 0.50), emit=0.66)
PIPI = char_mat("pipi_25d_v3", (1.0, 0.42, 0.42), emit=0.55)
MULUT_M = char_mat("mulut_25d_v3", (0.62, 0.06, 0.08), emit=0.35)

IDENT = {
    "tarmi":  dict(badan=(1.00, 0.45, 0.05), lengan=(0.90, 0.32, 0.02),
                   kaki=(0.58, 0.26, 0.04), kepala_tipe="jilbab"),
    "darto":  dict(badan=(0.22, 0.98, 0.08), lengan=(0.12, 0.80, 0.04),
                   kaki=(0.58, 0.26, 0.04), kepala_tipe="peci"),
    "yati":   dict(badan=(0.78, 0.14, 1.00), lengan=(0.62, 0.08, 0.85),
                   kaki=(0.58, 0.26, 0.04), kepala_tipe="sanggul"),
}


def _part(name, kind, mat, loc, scale=(1, 1, 1), rot=(0, 0, 0),
          outline=0.016, parent=None):
    bm = bmesh.new()
    if kind == 'sphere':
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
    elif kind == 'cyl':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20,
                              radius1=1.0, radius2=1.0, depth=2.0)
    elif kind == 'cone':
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24,
                              radius1=1.0, radius2=0.12, depth=2.0)
    elif kind == 'box':
        bmesh.ops.create_cube(bm, size=2.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = kind != 'box'
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    me.materials.append(mat)
    if outline:
        me.materials.append(OUTLINE)
        mod = o.modifiers.new("outline", 'SOLIDIFY')
        mod.thickness = outline
        mod.offset = 1.0
        mod.use_flip_normals = True
        mod.material_offset = 1
    o.location = loc
    o.rotation_euler = rot
    o.scale = scale
    if parent:
        o.parent = parent
    return o


def _empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


CHARS = {}


def build_char(nama):
    idn = IDENT[nama]
    m_badan = char_mat(f"badan_{nama}_v3", idn["badan"])
    m_lengan = char_mat(f"lengan_{nama}_v3", idn["lengan"])
    m_kaki = char_mat(f"kaki_{nama}_v3", idn["kaki"])
    root = _empty(f"{nama}3d_root")
    upper = _empty(f"{nama}3d_upper", (0, 0, 0.62), parent=root)
    U = lambda x, y, z: (x, y, z - 0.62)
    c = {"root": root, "upper": upper}

    for side in ("kanan", "kiri"):
        for seg in ("paha", "betis"):
            o = _part(f"{nama}3d_{seg}_{side}", 'cyl', m_kaki, (0, 0, 0.3),
                      scale=(0.08, 0.08, 0.15), parent=root)
            o.rotation_mode = 'QUATERNION'
            c[f"{seg}_{side}"] = o
        c[f"sepatu_{side}"] = _part(f"{nama}3d_sepatu_{side}", 'sphere',
                                    HITAM, (0, 0, 0.055),
                                    scale=(0.085, 0.14, 0.055), parent=root)

    c["badan"] = _part(f"{nama}3d_badan", 'sphere', m_badan, U(0, 0, 0.90),
                       scale=(0.275, 0.215, 0.31), parent=upper,
                       outline=0.022)
    for i, z in enumerate((1.06, 0.93, 0.80)):
        _part(f"{nama}3d_kancing{i}", 'sphere', HITAM, U(0, -0.205, z),
              scale=(0.028, 0.018, 0.028), outline=0, parent=upper)

    for side in ("kanan", "kiri"):
        for seg in ("lengan", "lenganb"):
            o = _part(f"{nama}3d_{seg}_{side}", 'cyl', m_lengan,
                      (0, 0, 0.4), scale=(0.06, 0.06, 0.15), parent=upper)
            o.rotation_mode = 'QUATERNION'
            c[f"{seg}_{side}"] = o
        c[f"tangan_{side}"] = _part(f"{nama}3d_tangan_{side}", 'sphere',
                                    KULIT, (0, 0, 0.2),
                                    scale=(0.080, 0.080, 0.080),
                                    parent=upper)
        o = _part(f"{nama}3d_jari_{side}", 'cyl', KULIT, (0, 0, 0.2),
                  scale=(0.026, 0.026, 0.08), outline=0.008, parent=upper)
        o.rotation_mode = 'QUATERNION'
        c[f"jari_{side}"] = o

    head = _empty(f"{nama}3d_kepala_grp", U(0, 0, 1.44), parent=upper)
    c["kepala_grp"] = head
    H = lambda x, y, z: (x, y, z - 1.44)
    _part(f"{nama}3d_kepala", 'sphere', KULIT, H(0, 0, 1.44),
          scale=(0.27, 0.255, 0.27), parent=head, outline=0.022)
    c["alis"] = {}
    for sx, nm in ((1, "kanan"), (-1, "kiri")):
        _part(f"{nama}3d_mata_{nm}", 'sphere', HITAM,
              H(0.098 * sx, -0.238, 1.48), scale=(0.034, 0.020, 0.046),
              outline=0, parent=head)
        _part(f"{nama}3d_pipi_{nm}", 'sphere', PIPI,
              H(0.165 * sx, -0.205, 1.37), scale=(0.040, 0.018, 0.028),
              outline=0, parent=head)
        c["alis"][nm] = _part(f"{nama}3d_alis_{nm}", 'box', HITAM,
                              H(0.10 * sx, -0.245, 1.565),
                              scale=(0.058, 0.014, 0.016), outline=0,
                              parent=head)
    _part(f"{nama}3d_hidung", 'sphere', KULIT, H(0, -0.262, 1.415),
          scale=(0.030, 0.030, 0.030), outline=0, parent=head)
    c["mulut"] = {
        "teriak": _part(f"{nama}3d_mulut_teriak", 'sphere', MULUT_M,
                        H(0, -0.242, 1.315), scale=(0.052, 0.022, 0.072),
                        outline=0, parent=head),
        "kaget": _part(f"{nama}3d_mulut_kaget", 'sphere', MULUT_M,
                       H(0, -0.248, 1.325), scale=(0.040, 0.020, 0.048),
                       outline=0, parent=head),
        "senyum": _part(f"{nama}3d_mulut_senyum", 'sphere', MULUT_M,
                        H(0, -0.250, 1.325), scale=(0.068, 0.018, 0.022),
                        outline=0, parent=head),
    }

    tipe = idn["kepala_tipe"]
    if tipe == "peci":
        _part(f"{nama}3d_peci", 'cyl', HITAM, H(0, 0.01, 1.655),
              scale=(0.235, 0.235, 0.085), rot=(0.05, 0, 0.04), parent=head)
    elif tipe == "caping":
        m_caping = char_mat("caping_v3", (1.0, 0.40, 0.00))
        m_abu = char_mat("rambut_abu_v3", (0.55, 0.55, 0.60))
        _part(f"{nama}3d_caping", 'cone', m_caping, H(0, 0.03, 1.705),
              scale=(0.47, 0.47, 0.11), rot=(-0.09, 0, -0.03), parent=head)
        for sx in (1, -1):
            _part(f"{nama}3d_rambut{sx}", 'sphere', m_abu,
                  H(0.24 * sx, 0.14, 1.40), scale=(0.070, 0.10, 0.11),
                  parent=head)
        _part(f"{nama}3d_rambut_b", 'sphere', m_abu, H(0, 0.21, 1.42),
              scale=(0.20, 0.10, 0.16), parent=head)
    elif tipe == "jilbab":
        m_jilbab = char_mat("jilbab_v3", (0.00, 0.72, 0.78))
        # Kerudung = cangkang bola dengan BUKAAN WAJAH di depan (boolean),
        # membingkai wajah seperti kerudung sungguhan — bukan bola penuh
        # yang menelan wajah (cacat ronde 1, ditegur 12 Des 13:40 WIB).
        jil = _part(f"{nama}3d_jilbab", 'sphere', m_jilbab,
                    H(0, 0.045, 1.455), scale=(0.305, 0.30, 0.315),
                    outline=0, parent=head)
        cutter = _part(f"{nama}3d_jilbab_cutter", 'sphere', m_jilbab,
                       H(0, -0.30, 1.43), scale=(0.24, 0.24, 0.27),
                       outline=0, parent=head)
        cutter.hide_render = True
        cutter.display_type = 'WIRE'
        bool_mod = jil.modifiers.new("bukaan_wajah", 'BOOLEAN')
        bool_mod.operation = 'DIFFERENCE'
        bool_mod.solver = 'EXACT'
        bool_mod.object = cutter
        jil.data.materials.append(OUTLINE)
        sol = jil.modifiers.new("outline", 'SOLIDIFY')
        sol.thickness = 0.022
        sol.offset = 1.0
        sol.use_flip_normals = True
        sol.material_offset = 1
        # Juntaian menutup leher/dada atas, digeser ke belakang agar
        # tidak menutup dagu/mulut dari angle kamera rendah.
        _part(f"{nama}3d_jilbab_drape", 'cone', m_jilbab, U(0, 0.07, 1.13),
              scale=(0.35, 0.27, 0.24), rot=(math.pi, 0, 0), parent=upper)
    elif tipe == "sanggul":
        m_rambut = char_mat("rambut_yati_v3", (0.16, 0.09, 0.06))
        _part(f"{nama}3d_rambut", 'sphere', m_rambut, H(0, 0.055, 1.475),
              scale=(0.29, 0.285, 0.29), parent=head, outline=0.022)
        _part(f"{nama}3d_sanggul", 'sphere', m_rambut, H(0, 0.26, 1.60),
              scale=(0.13, 0.13, 0.13), parent=head)

    root.scale = (0.94, 0.94, 0.94)
    CHARS[nama] = c
    return c


for _n in ("tarmi", "darto", "yati"):
    build_char(_n)

# ------------------------------------------------------------------
# Pose ekspresif: side -> (siku, tangan, jari_menunjuk)
# condong=(x,z) badan, kepala=(x,z), alis (+kaget/-marah), mulut.
# ------------------------------------------------------------------
def _pose(kanan, kiri, condong=(0.0, 0.0), kepala=(0.0, 0.0),
          alis=0.15, mulut="senyum"):
    return {"kanan": kanan, "kiri": kiri, "condong": condong,
            "kepala": kepala, "alis": alis, "mulut": mulut}


def _mir(p):
    (e, h, f) = p
    return ((-e[0], e[1], e[2]), (-h[0], h[1], h[2]), f)


_R_TEGAK = ((0.42, -0.06, 0.88), (0.38, -0.16, 0.62), False)
_R_PINGGANG = ((0.52, 0.02, 0.92), (0.28, -0.10, 0.78), False)
_R_ANGKAT = ((0.48, -0.10, 1.18), (0.62, -0.24, 1.54), False)
_R_KAGET = ((0.54, -0.16, 1.06), (0.70, -0.34, 1.34), False)
_R_TERTAWA = ((0.50, -0.08, 1.22), (0.66, -0.20, 1.62), False)
_R_MENANGIS = ((0.46, -0.26, 1.02), (0.13, -0.34, 1.46), False)

POSE_TEGAK = _pose(_R_TEGAK, _mir(_R_TEGAK))
POSE_PINGGANG = _pose(_R_PINGGANG, _mir(_R_PINGGANG), alis=0.1)
POSE_SILANG = _pose(((0.40, -0.20, 0.92), (-0.18, -0.30, 0.98), False),
                    ((-0.40, -0.20, 0.88), (0.18, -0.32, 1.04), False),
                    condong=(-0.05, 0.04), alis=-0.45)
POSE_TUNJUK_KANAN = _pose(((0.46, -0.18, 1.04), (0.72, -0.34, 1.22), True),
                          _mir(_R_TEGAK), condong=(0.08, -0.06),
                          kepala=(0.0, 0.35), alis=0.3, mulut="kaget")
POSE_TUNJUK_KIRI = _pose(_R_TEGAK,
                         ((-0.46, -0.18, 1.04), (-0.72, -0.34, 1.22), True),
                         condong=(0.08, 0.06), kepala=(0.0, -0.35),
                         alis=0.3, mulut="kaget")
POSE_TUNJUK_MARAH = _pose(_R_PINGGANG,
                          ((-0.46, -0.18, 1.04), (-0.72, -0.34, 1.22), True),
                          condong=(0.18, 0.08), kepala=(-0.06, -0.38),
                          alis=-0.6, mulut="teriak")
POSE_TUNJUK_BAWAH = _pose(((0.48, -0.22, 0.92), (0.62, -0.44, 0.52), True),
                          _mir(_R_PINGGANG), condong=(0.30, -0.05),
                          kepala=(0.38, 0.25), alis=0.35, mulut="kaget")
POSE_TUNJUK_BAWAH_KIRI = _pose(_R_PINGGANG,
                               ((-0.48, -0.22, 0.92), (-0.62, -0.44, 0.52), True),
                               condong=(0.30, 0.05), kepala=(0.38, -0.25),
                               alis=0.35, mulut="kaget")
POSE_ANGKAT = _pose(_R_ANGKAT, _mir(_R_ANGKAT), condong=(-0.06, 0.0),
                    kepala=(-0.08, 0.0), alis=0.45, mulut="kaget")
POSE_KAGET = _pose(_R_KAGET, _mir(_R_KAGET), condong=(-0.12, 0.0),
                   kepala=(-0.12, 0.0), alis=0.6, mulut="kaget")
POSE_HITUNG = _pose(((0.44, -0.24, 1.00), (0.40, -0.52, 1.26), True),
                    ((-0.42, -0.14, 0.90), (-0.30, -0.42, 0.96), False),
                    condong=(0.10, -0.04), kepala=(0.20, 0.18), alis=0.3)
POSE_TENANG = _pose(((0.48, -0.18, 0.94), (0.44, -0.50, 1.14), False),
                    ((-0.48, -0.18, 0.94), (-0.44, -0.50, 1.14), False),
                    condong=(0.06, 0.0), alis=0.3)
POSE_BUNGKUK = _pose(((0.40, -0.30, 0.72), (0.36, -0.58, 0.34), False),
                     ((-0.38, -0.26, 0.74), (-0.28, -0.52, 0.40), False),
                     condong=(0.62, 0.0), kepala=(0.25, 0.0))
POSE_SAPU = _pose(((0.46, -0.30, 0.78), (0.58, -0.62, 0.38), False),
                  ((-0.40, -0.28, 0.80), (-0.44, -0.58, 0.44), False),
                  condong=(0.45, 0.06), kepala=(0.30, 0.15))
POSE_JALAN_A = _pose(((0.42, 0.10, 0.92), (0.36, 0.32, 0.74), False),
                     ((-0.40, -0.22, 0.94), (-0.34, -0.48, 0.88), False),
                     condong=(0.16, 0.03), alis=0.2)
POSE_JALAN_B = _pose(((0.40, -0.22, 0.94), (0.34, -0.48, 0.88), False),
                     ((-0.42, 0.10, 0.92), (-0.36, 0.32, 0.74), False),
                     condong=(0.16, -0.03), alis=0.2)
# TERTAWA: tangan ke atas, mulut terbuka lebar (aturan Yang Mulia).
POSE_TERTAWA = _pose(_R_TERTAWA, _mir(_R_TERTAWA), condong=(-0.08, 0.0),
                     kepala=(-0.16, 0.0), alis=0.5, mulut="teriak")
# MENANGIS: kedua tangan ke arah mata (aturan Yang Mulia).
POSE_MENANGIS = _pose(_R_MENANGIS, _mir(_R_MENANGIS), condong=(0.24, 0.0),
                      kepala=(0.32, 0.0), alis=0.55, mulut="kaget")


def _segment(obj, p1, p2, r, frame):
    a, b = Vector(p1), Vector(p2)
    d = b - a
    obj.location = tuple((a + b) / 2)
    obj.rotation_quaternion = d.to_track_quat('Z', 'Y')
    obj.scale = (r, r, d.length / 2)
    obj.keyframe_insert("location", frame=frame)
    obj.keyframe_insert("rotation_quaternion", frame=frame)
    obj.keyframe_insert("scale", frame=frame)


_LAST_POSE = {}


def set_pose(char, pose, frame, _hold=True):
    if _hold and char in _LAST_POSE:
        pf, ppose = _LAST_POSE[char]
        if frame - pf > 12:
            set_pose(char, ppose, frame - 5, _hold=False)
    _LAST_POSE[char] = (frame, pose)
    c = CHARS[char]
    for side, sx in (("kanan", 1), ("kiri", -1)):
        elbow, hand, finger = pose[side]
        sh = (0.235 * sx, 0, 1.10 - 0.62)
        el = (elbow[0], elbow[1], elbow[2] - 0.62)
        ha = (hand[0], hand[1], hand[2] - 0.62)
        _segment(c[f"lengan_{side}"], sh, el, 0.068, frame)
        _segment(c[f"lenganb_{side}"], el, ha, 0.058, frame)
        t = c[f"tangan_{side}"]
        t.location = ha
        t.keyframe_insert("location", frame=frame)
        j = c[f"jari_{side}"]
        if finger:
            d = Vector(ha) - Vector(el)
            d.normalize()
            _segment(j, ha, tuple(Vector(ha) + d * 0.17), 0.026, frame)
        else:
            j.location = ha
            j.scale = (0.001, 0.001, 0.001)
            j.keyframe_insert("location", frame=frame)
            j.keyframe_insert("scale", frame=frame)
    cx, cz = pose["condong"]
    c["upper"].rotation_euler = (cx, 0, cz)
    c["upper"].keyframe_insert("rotation_euler", frame=frame)
    kx, kz = pose["kepala"]
    c["kepala_grp"].rotation_euler = (kx, 0, kz)
    c["kepala_grp"].keyframe_insert("rotation_euler", frame=frame)
    for nm, sx in (("kanan", 1), ("kiri", -1)):
        a = c["alis"][nm]
        a.rotation_euler = (0, pose["alis"] * sx, 0)
        a.keyframe_insert("rotation_euler", frame=frame)
    for nm, o in c["mulut"].items():
        o.hide_render = nm != pose["mulut"]
        o.keyframe_insert("hide_render", frame=frame)
    c["badan"].scale = (0.275, 0.215, 0.31)
    c["badan"].keyframe_insert("scale", frame=frame)


TRANSITION = 5  # transisi pose sangat cepat (0,21 dtk), gaya referensi


def _pose_bounce(pose, lift=0.17):
    """Gestur membesar di antara pose: tangan kanan terangkat lebih
    tinggi, kiri menyusul — lengan tidak pernah membeku."""
    out = dict(pose)
    for side in ("kanan", "kiri"):
        e, h, f = pose[side]
        w = lift if side == "kanan" else lift * 0.45
        out[side] = (e, (h[0] * 1.10, h[1] - 0.03, h[2] + w), f)
    cx, cz = pose["condong"]
    out["condong"] = (cx, cz + 0.045)
    kx, kz = pose["kepala"]
    out["kepala"] = (kx - 0.05, kz + 0.07)
    return out


def apply_timeline(char, timeline):
    for i, (f, pose) in enumerate(timeline):
        if i > 0:
            pf, ppose = timeline[i - 1]
            gap = f - pf
            if gap >= 18:
                bf = pf + 9
                while bf < f - TRANSITION:
                    set_pose(char, _pose_bounce(ppose), bf)
                    if bf + 9 < f - TRANSITION:
                        set_pose(char, ppose, bf + 9)
                    bf += 18
            if ppose != pose and gap >= TRANSITION:
                set_pose(char, ppose, f - TRANSITION)
        set_pose(char, pose, f)


STANCE = {"kanan": (0.17, -0.04, 0.05), "kiri": (-0.17, 0.05, 0.05)}


def set_legs(char, foot_r, foot_l, frame):
    c = CHARS[char]
    for side, sx, foot in (("kanan", 1, foot_r), ("kiri", -1, foot_l)):
        hip = (0.11 * sx, 0, 0.64)
        knee = ((hip[0] + foot[0]) / 2, (hip[1] + foot[1]) / 2 - 0.04,
                (hip[2] + foot[2]) / 2)
        _segment(c[f"paha_{side}"], hip, knee, 0.085, frame)
        _segment(c[f"betis_{side}"], knee, foot, 0.070, frame)
        sp = c[f"sepatu_{side}"]
        sp.location = (foot[0], foot[1] - 0.05, max(foot[2], 0.055))
        sp.keyframe_insert("location", frame=frame)


_LAST_POS = {}
_WALKING = set()


def move_base(char, frame, x, y, z=None):
    root = CHARS[char]["root"]
    if char not in _WALKING and char in _LAST_POS:
        pf, (px, py, pz) = _LAST_POS[char]
        if frame - pf > 1 and math.hypot(x - px, y - py) > 0.3:
            root.location = (px, py, pz)
            root.keyframe_insert("location", frame=frame - 1)
    _LAST_POS[char] = (frame, (x, y, Z0[char] if z is None else z))
    root.location = (x, y, Z0[char] if z is None else z)
    root.keyframe_insert("location", frame=frame)
    if frame == 0:
        set_legs(char, STANCE["kanan"], STANCE["kiri"], 0)
        set_pose(char, POSE_TEGAK, 0)


def _face_key(char, frame, rot_z):
    root = CHARS[char]["root"]
    root.rotation_euler = (0, 0, rot_z)
    root.keyframe_insert("rotation_euler", frame=frame)


def walk(char, f0, f1, p0, p1, bob=0.075, step=5):
    """Berjalan/berlari cepat: badan menghadap arah jalan (dibatasi
    3/4 profil agar wajah tetap terbaca), kaki melangkah bergantian,
    lengan berayun, bob langkah."""
    _WALKING.add(char)
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    rot = max(-1.15, min(1.15, math.atan2(dx, -dy))) if (dx or dy) else 0.0
    _face_key(char, f0, rot)
    _face_key(char, f1, rot)
    n = max(2, (f1 - f0) // step)
    for i in range(n + 1):
        f = f0 + round(i * (f1 - f0) / n)
        t = i / n
        x = p0[0] + dx * t
        y = p0[1] + dy * t
        z = Z0[char] + (bob if i % 2 else 0.0)
        move_base(char, f, x, y, z=z)
        if i % 2 == 0:
            set_legs(char, (0.15, -0.36, 0.17), (-0.15, 0.30, 0.05), f)
        else:
            set_legs(char, (0.15, 0.30, 0.05), (-0.15, -0.36, 0.17), f)
    tl = []
    for i in range(n + 1):
        f = f0 + round(i * (f1 - f0) / n)
        tl.append((f, POSE_JALAN_A if i % 2 == 0 else POSE_JALAN_B))
    apply_timeline(char, tl)
    set_legs(char, STANCE["kanan"], STANCE["kiri"], min(f1 + 4, TOTAL - 1))
    _WALKING.discard(char)


def nod(char, f0, x, y, times=2, dip=0.075):
    for i in range(times):
        move_base(char, f0 + i * 16, x, y, z=Z0[char] - dip)
        move_base(char, f0 + i * 16 + 8, x, y, z=Z0[char])


def shake(char, f0, x, y, times=3, amp=0.10):
    # menggeleng: kepala goyang kiri-kanan + badan bergeser kecil
    c = CHARS[char]
    for i in range(times * 2 + 1):
        f = f0 + i * 6
        move_base(char, f, x + (amp if i % 2 else -amp), y)
        c["kepala_grp"].rotation_euler = (0.05, 0, 0.30 if i % 2 else -0.30)
        c["kepala_grp"].keyframe_insert("rotation_euler", frame=f)
    move_base(char, f0 + (times * 2 + 1) * 6, x, y)
    c["kepala_grp"].rotation_euler = (0, 0, 0)
    c["kepala_grp"].keyframe_insert("rotation_euler",
                                    frame=f0 + (times * 2 + 1) * 6)


def laugh(char, f0, f1, x, y):
    """TERTAWA (aturan Yang Mulia): mulut terbuka, tangan ke atas,
    kepala goyang kecil seirama, perut bergoyang mengembang-mengempis,
    badan memantul ringan. Pose TERTAWA harus sudah di timeline."""
    c = CHARS[char]
    f = f0
    i = 0
    while f <= f1:
        up = i % 2 == 0
        pose = _pose_bounce(POSE_TERTAWA, lift=0.10) if up else POSE_TERTAWA
        set_pose(char, pose, f)
        c["kepala_grp"].rotation_euler = (-0.20 if up else -0.04, 0,
                                          0.13 if up else -0.13)
        c["kepala_grp"].keyframe_insert("rotation_euler", frame=f)
        s = 1.13 if up else 0.96
        c["badan"].scale = (0.275 * s, 0.215 * s, 0.31 * (2 - s) ** 0.5)
        c["badan"].keyframe_insert("scale", frame=f)
        move_base(char, f, x, y, z=Z0[char] + (0.035 if up else 0.0))
        f += 4
        i += 1
    c["badan"].scale = (0.275, 0.215, 0.31)
    c["badan"].keyframe_insert("scale", frame=min(f1 + 4, TOTAL - 1))
    move_base(char, min(f1 + 4, TOTAL - 1), x, y)


def cry(char, f0, f1):
    """MENANGIS (aturan Yang Mulia): tangan ke mata, bahu terguncang
    kecil, kepala menunduk goyang pelan. Pose MENANGIS di timeline."""
    c = CHARS[char]
    f = f0
    i = 0
    while f <= f1:
        up = i % 2 == 0
        c["upper"].rotation_euler = (0.30 if up else 0.20, 0,
                                     0.05 if up else -0.05)
        c["upper"].keyframe_insert("rotation_euler", frame=f)
        c["kepala_grp"].rotation_euler = (0.38 if up else 0.28, 0,
                                          0.08 if up else -0.08)
        c["kepala_grp"].keyframe_insert("rotation_euler", frame=f)
        f += 5
        i += 1


def hide_key(obj, frame, hide):
    obj.hide_render = hide
    obj.keyframe_insert("hide_render", frame=frame)



# ===== IKAN DI SAWAH (MINA PADI) — scene + animasi =====
# Aturan teks: tanpa caption kata kunci besar; hanya subtitle mengalir
# mengikuti narasi (dibakar saat mux) + teks perhitungan payoff.
def hide_key(obj, frame, hide):
    obj.hide_render = hide
    obj.keyframe_insert("hide_render", frame=frame)
    for ch in obj.children_recursive:
        ch.hide_render = hide
        ch.keyframe_insert("hide_render", frame=frame)

SHOTS = [
    ("1a_ember_ikan", 0, 119, 70),
    ("1b_ikan_masuk_air", 120, 239, 190),
    ("2a_darto_tertawa", 240, 359, 310),
    ("2b_yati_menertawakan", 360, 479, 430),
    ("2c_tarmi_tenang", 480, 719, 620),
    ("3a_keong_mas", 720, 839, 790),
    ("3b_darto_sedih", 840, 959, 910),
    ("3c_ikan_sambar_keong", 960, 1079, 1030),
    ("3d_burung_menyambar", 1080, 1199, 1132),
    ("4a_ikan_makan_hama", 1200, 1319, 1215),
    ("4b_pupuk_kotoran_ikan", 1320, 1439, 1390),
    ("4c_lumpur_teraduk", 1440, 1559, 1510),
    ("4d_yati_kaget", 1560, 1799, 1700),
    ("5a_panen_ikan", 1800, 1919, 1870),
    ("5b_darto_kaget", 1920, 2039, 1990),
    ("5c_tertawa_payoff", 2040, 2219, 2150),
    ("5d_penutup_wide", 2220, 2399, 2330),
]

# --- sembunyikan padi dewasa di petak panggung, tanam padi muda ---
for o in bpy.data.objects:
    if o.name.startswith("padi") and -21.5 < o.location.x < -13.6 \
            and -3.5 < o.location.y < 11.5:
        o.hide_render = True

def flat_mat(name, rgb, rough=0.8, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        m.surface_render_method = 'DITHERED'
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1.0)
        b.inputs["Emission Strength"].default_value = emit
    return m

M_AIR = flat_mat("air_sawah_ikan", (0.08, 0.58, 0.66), rough=0.12, alpha=0.72, emit=0.28)
M_LUMPUR = flat_mat("lumpur_sawah", (0.32, 0.22, 0.13), rough=0.95)
M_PEMATANG = flat_mat("pematang", (0.45, 0.34, 0.20), rough=0.95)
M_RUMPUT = flat_mat("rumput_pematang", (0.14, 0.55, 0.12), rough=0.9)
M_PADI = char_mat("padi_muda", (0.05, 0.48, 0.08), emit=0.30)
M_PADI2 = char_mat("padi_muda2", (0.14, 0.62, 0.10), emit=0.30)
M_IKAN = char_mat("ikan_mas", (1.00, 0.55, 0.05), emit=0.45)
M_IKAN2 = char_mat("ikan_mas2", (1.00, 0.78, 0.10), emit=0.45)
M_PERUT = char_mat("perut_ikan", (1.00, 0.90, 0.62), emit=0.4)
M_KEONG = char_mat("keong_mas", (1.00, 0.38, 0.45), emit=0.4)
M_EMBER = char_mat("ember", (0.05, 0.45, 0.95), emit=0.35)
M_KAYU = flat_mat("kayu_keranjang", (0.62, 0.42, 0.20), rough=0.9)
M_KARUNG = char_mat("karung_gabah", (0.95, 0.80, 0.45), emit=0.3)
M_BURUNG = char_mat("burung", (0.95, 0.95, 0.98), emit=0.35)
M_RIAK = flat_mat("riak", (0.90, 0.99, 1.0), rough=0.15, alpha=0.70, emit=0.55)

def ring_part(name, mat, loc, parent=None):
    """Cincin riak sungguhan (torus pipih), bukan cakram padat."""
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.022,
                                     major_segments=40, minor_segments=8,
                                     location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o

def box(name, mat, loc, scale, rot=(0, 0, 0), parent=None, outline=0.0):
    return _part(name, 'box', mat, loc, scale=scale, rot=rot,
                 outline=outline, parent=parent)

# lumpur + air petak + pematang timur (panggung karakter)
box("lumpur_petak", M_LUMPUR, (-17.2, 4.0, -0.02), (3.1, 5.6, 0.05))
box("air_petak", M_AIR, (-17.2, 4.0, 0.045), (3.1, 5.6, 0.012))
box("pematang_timur", M_PEMATANG, (-13.65, 4.0, 0.03), (0.55, 5.6, 0.09))
box("rumput_pematang", M_RUMPUT, (-13.65, 4.0, 0.115), (0.55, 5.6, 0.012))
box("pematang_barat", M_PEMATANG, (-20.6, 4.0, 0.03), (0.4, 5.6, 0.09))

# --- rumpun padi muda: helai daun melengkung, bergoyang angin+riak ---
random.seed(11)
RUMPUN = []
for ix, x in enumerate((-19.4, -18.3, -17.2, -16.1, -15.0)):
    for iy in range(10):
        y = -0.6 + iy * 1.02 + (0.25 if ix % 2 else 0.0)
        root = _empty(f"rumpun_{ix}_{iy}", (x, y, 0.02))
        for b in range(15):
            ang = b / 15 * math.tau + random.uniform(-0.2, 0.2)
            tilt = random.uniform(0.10, 0.30)
            h = random.uniform(0.50, 0.78)
            blade = _part(f"helai_{ix}_{iy}_{b}", 'cone',
                          M_PADI if b % 2 else M_PADI2,
                          (math.cos(ang) * 0.05, math.sin(ang) * 0.05, h / 2),
                          scale=(0.011, 0.011, h / 2),
                          rot=(math.sin(ang) * tilt, -math.cos(ang) * tilt, 0),
                          outline=0, parent=root)
        RUMPUN.append((root, ix, iy))
# goyangan: angin lembut + menguat saat riak ikan (beat 4c)
for root, ix, iy in RUMPUN:
    ph = (ix * 1.3 + iy * 0.9)
    for f in range(0, TOTAL, 24):
        amp = 0.035 + (0.075 if 1440 <= f <= 1560 else 0.0)
        root.rotation_euler = (math.sin(f / 24 * 1.7 + ph) * amp,
                               math.cos(f / 24 * 1.3 + ph) * amp, 0)
        root.keyframe_insert("rotation_euler", frame=f)

# --- ikan mas sungguhan: badan pipih, sirip, ekor bergoyang ---
def build_fish(name, mat, scale=1.0):
    root = _empty(name)
    body = _part(name + "_badan", 'sphere', mat, (0, 0, 0),
                 scale=(0.085, 0.26, 0.115), parent=root, outline=0.010)
    _part(name + "_perut", 'sphere', M_PERUT, (0, -0.02, -0.055),
          scale=(0.070, 0.21, 0.075), parent=root, outline=0)
    tail = _empty(name + "_ekor_grp", (0, 0.24, 0), parent=root)
    _part(name + "_ekor", 'cone', mat, (0, 0.13, 0),
          scale=(0.012, 0.11, 0.10), rot=(math.pi / 2, 0, 0),
          parent=tail, outline=0.006)
    _part(name + "_sirip_punggung", 'cone', mat, (0, 0.02, 0.13),
          scale=(0.010, 0.13, 0.07), parent=root, outline=0)
    for sx in (1, -1):
        _part(name + f"_sirip{sx}", 'cone', mat, (0.10 * sx, -0.08, -0.03),
              scale=(0.09, 0.05, 0.012), rot=(0, 0, -0.7 * sx),
              parent=root, outline=0)
        _part(name + f"_mata{sx}", 'sphere', HITAM, (0.062 * sx, -0.19, 0.035),
              scale=(0.020, 0.020, 0.020), parent=root, outline=0)
    _part(name + "_mulut", 'sphere', MULUT_M, (0, -0.255, -0.01),
          scale=(0.030, 0.018, 0.024), parent=root, outline=0)
    root.scale = (scale, scale, scale)
    return root, tail

FISH = []
lanes = (-18.85, -17.75, -16.65, -15.55)
for i in range(12):
    root, tail = build_fish(f"ikan{i}", M_IKAN if i % 2 else M_IKAN2,
                            scale=random.uniform(0.55, 0.72))
    FISH.append((root, tail, lanes[i % 4], i * 0.83))
for root, tail, lane, ph in FISH:
    for f in range(0, TOTAL, 12):
        t = f / FPS
        y = 3.6 + math.sin(t * 0.55 + ph) * 3.1
        x = lane + math.sin(t * 1.4 + ph * 2) * 0.16
        dy = math.cos(t * 0.55 + ph)
        root.location = (x, y, 0.078 + math.sin(t * 2.2 + ph) * 0.012)
        root.rotation_euler = (0, 0, 0 if dy >= 0 else math.pi)
        # menghadap arah renang (kepala -Y lokal)
        root.rotation_euler = (0, 0, math.pi if dy >= 0 else 0)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        tail.rotation_euler = (0, 0, math.sin(t * 9 + ph) * 0.55)
        tail.keyframe_insert("rotation_euler", frame=f)

# riak cincin mengikuti beberapa ikan (cincin mengembang di permukaan)
for i in range(6):
    ring = ring_part(f"riak{i}", M_RIAK, (0, 0, 0.062))
    ring.scale = (0.3, 0.3, 0.35)
    root, tail, lane, ph = FISH[i * 2]
    for f in range(0, TOTAL, 12):
        t = f / FPS
        y = 3.6 + math.sin(t * 0.55 + ph) * 3.1
        cyc = (t * 0.8 + ph) % 1.0
        s = 0.18 + cyc * 0.55
        ring.location = (lane, y, 0.062)
        ring.scale = (s, s, 0.35)
        ring.keyframe_insert("location", frame=f)
        ring.keyframe_insert("scale", frame=f)

# cipratan + cincin riak besar saat ikan dilepas masuk air (beat 1b)
for i in range(3):
    for k in range(2):
        ring = ring_part(f"riak_lepas{i}_{k}", M_RIAK,
                         (-15.55, 3.05 + i * 0.4, 0.065))
        for f in range(0, 260, 6):
            cyc = ((f - 90 - i * 14) / 54.0 + k * 0.5) % 1.0
            s = 0.10 + cyc * 0.85
            ring.scale = (s, s, 0.35)
            ring.keyframe_insert("scale", frame=f)
        hide_key(ring, 0, True)
        hide_key(ring, 88 + i * 14, False)
        hide_key(ring, 255, True)
    for d in range(7):
        drop = _part(f"cipratan{i}_{d}", 'sphere', M_RIAK, (0, 0, -1),
                     scale=(0.022, 0.022, 0.032), outline=0)
        ang = d / 7 * math.tau
        for f in range(0, 260, 6):
            tt = (f - 90 - i * 14) / 30.0
            if 0 <= tt <= 1:
                drop.location = (-15.55 + math.cos(ang) * tt * 0.30,
                                 3.05 + i * 0.4 + math.sin(ang) * tt * 0.30,
                                 0.07 + math.sin(tt * math.pi) * 0.30)
            else:
                drop.location = (-15.55, 3.05 + i * 0.4, -1)
            drop.keyframe_insert("location", frame=f)
        hide_key(drop, 0, True)
        hide_key(drop, 88 + i * 14, False)
        hide_key(drop, 255, True)

# ikan meluncur dari ember (beat 1) — 3 ikan lompat masuk air
for i in range(3):
    root, tail = build_fish(f"ikan_lompat{i}", M_IKAN2, scale=0.55)
    for f in range(0, 260, 6):
        if f < 55 + i * 14:
            root.location = (-14.05, 2.55, 0.62)
            root.rotation_euler = (0, 0, -0.5)
        elif f < 95 + i * 14:
            tt = (f - 55 - i * 14) / 40
            root.location = (-14.05 - tt * 1.5, 2.55 + tt * 0.5,
                             0.62 + math.sin(tt * math.pi) * 0.45 - tt * 0.55)
            root.rotation_euler = (tt * 1.2 - 0.4, 0, -0.5)
        else:
            root.location = (-15.55, 3.05 + i * 0.4, 0.055)
            root.rotation_euler = (0, 0, math.pi)
        root.keyframe_insert("location", frame=f)
        root.keyframe_insert("rotation_euler", frame=f)
        tail.rotation_euler = (0, 0, math.sin(f / 2.2 + i) * 0.6)
        tail.keyframe_insert("rotation_euler", frame=f)
    hide_key(root, 0, False); hide_key(root, 255, True)

# --- keong mas di batang padi (beat 3), dimakan ikan satu-satu ---
KEONG = []
for i in range(8):
    g = _empty(f"keong{i}", (-16.1 + (i % 3) * 0.55, 2.6 + i * 0.42, 0.17))
    _part(f"keong{i}_cangkang", 'sphere', M_KEONG, (0, 0, 0),
          scale=(0.085, 0.085, 0.075), parent=g, outline=0.008)
    _part(f"keong{i}_pusar", 'sphere', M_PERUT, (0.05, -0.05, 0.03),
          scale=(0.04, 0.04, 0.04), parent=g, outline=0)
    _part(f"keong{i}_badan", 'sphere', M_KEONG, (0, -0.07, -0.07),
          scale=(0.05, 0.09, 0.04), parent=g, outline=0)
    KEONG.append(g)
    hide_key(g, 0, True); hide_key(g, 715, False)
    hide_key(g, 975 + i * 12, True)   # tersambar ikan bergantian

# partikel pupuk kotoran ikan turun ke akar (beat 4b)
for i in range(14):
    p = _part(f"pupuk{i}", 'sphere', M_LUMPUR,
              (-16.65 + random.uniform(-0.3, 0.3), 3.4 + random.uniform(-0.6, 0.6), 0.1),
              scale=(0.022, 0.022, 0.022), outline=0)
    hide_key(p, 0, True); hide_key(p, 1315, False); hide_key(p, 1445, True)
    for f in range(1320, 1440, 12):
        tt = ((f - 1320) / 120 + i / 14) % 1.0
        p.location = (p.location.x, p.location.y, 0.10 - tt * 0.09)
        p.keyframe_insert("location", frame=f)

# --- ember, keranjang panen, karung gabah ---
ember = _empty("ember_grp", (-14.05, 2.55, 0.42))
_part("ember_badan", 'cyl', M_EMBER, (0, 0, 0), scale=(0.24, 0.24, 0.20),
      parent=ember, outline=0.012)
_part("ember_air", 'cyl', M_AIR, (0, 0, 0.17), scale=(0.21, 0.21, 0.02),
      parent=ember, outline=0)
for f, rz in ((0, 0), (50, 0), (80, -0.85), (150, -0.85), (200, 0), (239, 0)):
    ember.rotation_euler = (0, rz, 0)
    ember.keyframe_insert("rotation_euler", frame=f)
hide_key(ember, 0, False); hide_key(ember, 480, True)

keranjang = _empty("keranjang_grp", (-14.55, 4.45, 0.12))
_part("keranjang_badan", 'cyl', M_KAYU, (0, 0, 0.22), scale=(0.42, 0.42, 0.22),
      parent=keranjang, outline=0.014)
hide_key(keranjang, 0, True); hide_key(keranjang, 1795, False)
for i in range(4):
    root, tail = build_fish(f"ikan_panen{i}", M_IKAN if i % 2 else M_IKAN2,
                            scale=1.05)
    root.parent = keranjang
    root.location = (random.uniform(-0.18, 0.18), random.uniform(-0.18, 0.18), 0.48)
    root.rotation_euler = (0.3, 0, i * 1.5)
    hide_key(root, 0, True); hide_key(root, 1795, False)
    for f in range(1800, TOTAL, 8):
        tail.rotation_euler = (0, 0, math.sin(f / 2.0 + i * 2) * 0.7)
        tail.keyframe_insert("rotation_euler", frame=f)
        root.location.z = 0.48 + abs(math.sin(f / 5.0 + i)) * 0.07
        root.keyframe_insert("location", frame=f)
karung = _part("karung_gabah", 'sphere', M_KARUNG, (-14.25, 5.95, 0.38),
               scale=(0.34, 0.30, 0.42), outline=0.014)
hide_key(karung, 0, True); hide_key(karung, 1795, False)

# --- burung melintas + menyambar (beat 3d), daun jatuh, kilau ---
def build_bird(name):
    root = _empty(name)
    _part(name + "_badan", 'sphere', M_BURUNG, (0, 0, 0),
          scale=(0.10, 0.24, 0.09), parent=root, outline=0.008)
    _part(name + "_kepala", 'sphere', M_BURUNG, (0, -0.24, 0.06),
          scale=(0.085, 0.085, 0.085), parent=root, outline=0.008)
    _part(name + "_paruh", 'cone', M_IKAN2, (0, -0.38, 0.05),
          scale=(0.03, 0.10, 0.03), rot=(-math.pi / 2, 0, 0),
          parent=root, outline=0)
    wings = []
    for sx in (1, -1):
        w = _empty(name + f"_sayap{sx}", (0.08 * sx, 0, 0.05), parent=root)
        _part(name + f"_sayapmesh{sx}", 'box', M_BURUNG, (0.30 * sx, 0, 0),
              scale=(0.30, 0.13, 0.012), parent=w, outline=0.006)
        wings.append((w, sx))
    return root, wings

burung, sayap = build_bird("burung1")
for f in range(0, TOTAL, 12):
    t = f / FPS
    if 1080 <= f <= 1200:      # menyambar turun ke sawah lalu naik lagi
        tt = (f - 1080) / 120
        burung.location = (-20 + tt * 7, 5.5 - tt * 1.5,
                           3.2 - math.sin(tt * math.pi) * 2.5)
    else:
        burung.location = (-22 + (t * 0.9) % 16, 8.5, 3.4 + math.sin(t) * 0.3)
    burung.rotation_euler = (0, 0, -math.pi / 2)
    burung.keyframe_insert("location", frame=f)
    burung.keyframe_insert("rotation_euler", frame=f)
    for w, sx in sayap:
        w.rotation_euler = (0, math.sin(t * 14) * 0.75 * sx, 0)
        w.keyframe_insert("rotation_euler", frame=f)

for i in range(10):
    d = _part(f"daun_jatuh{i}", 'box', M_PADI2, (0, 0, 2),
              scale=(0.035, 0.020, 0.004), outline=0)
    x0, y0 = -15 - i * 0.5, 1 + i * 0.8
    for f in range(0, TOTAL, 24):
        tt = ((f / FPS) * 0.14 + i / 10) % 1.0
        d.location = (x0 + math.sin(tt * 9 + i) * 0.4, y0, 2.4 - tt * 2.3)
        d.rotation_euler = (tt * 7, tt * 5, i)
        d.keyframe_insert("location", frame=f)
        d.keyframe_insert("rotation_euler", frame=f)

# ===== BAWAH AIR JELAS + BERIAK (arahan Yang Mulia 12 Des 19:27) =====
# Shot 3c/4a: permukaan air TERLIHAT dari bawah (bidang biru-hijau
# tembus cahaya bergelombang + cincin riak mengembang + kilau),
# gelembung naik dari mulut ikan/keong, sinar menembus air, latar
# teal menutup langit, batang padi menembus permukaan.
M_TEAL = flat_mat("teal_bawah_air", (0.03, 0.44, 0.54), rough=1.0, emit=0.38)
M_PERMUKAAN = flat_mat("permukaan_air", (0.15, 0.72, 0.78), rough=0.08,
                       alpha=0.20, emit=0.30)
M_GELEMBUNG = flat_mat("gelembung", (0.85, 0.97, 1.0), rough=0.05,
                       alpha=0.38, emit=0.5)
M_SINAR = flat_mat("sinar_air", (0.75, 0.95, 0.95), rough=1.0,
                   alpha=0.13, emit=0.7)
_bawah = _empty("set_bawah_air")
# permukaan air bergelombang (grid + shape key gelombang berjalan)
bpy.ops.mesh.primitive_grid_add(x_subdivisions=56, y_subdivisions=56,
                                size=2.0, location=(-17.2, 4.0, 0.30))
_permukaan = bpy.context.object
_permukaan.name = "permukaan_air_bergelombang"
_permukaan.scale = (3.15, 5.65, 1.0)
_permukaan.data.materials.append(M_PERMUKAAN)
_permukaan.parent = _bawah
_basis = _permukaan.shape_key_add(name="Basis")
_gelombang = _permukaan.shape_key_add(name="Gelombang")
for _v in _gelombang.data:
    _v.co.z = (math.sin(_v.co.x * 14.0) * 0.016
               + math.cos(_v.co.y * 11.0) * 0.016)
for _f in range(955, 1330, 12):
    _gelombang.value = 0.5 + 0.5 * math.sin(_f / 6.0)
    _gelombang.keyframe_insert("value", frame=_f)
# cincin riak mengembang di permukaan, di atas ikan pahlawan
for _k in range(3):
    _ring = ring_part(f"riak_permukaan{_k}", M_RIAK, (-16.65, 3.45, 0.318),
                      parent=_bawah)
    for _f in range(955, 1330, 8):
        _cyc = ((_f - 955) / 72.0 + _k / 3.0) % 1.0
        _s = 0.12 + _cyc * 0.95
        _ring.scale = (_s, _s, 0.4)
        _ring.keyframe_insert("scale", frame=_f)
# kilau cahaya di permukaan (berkedip)
random.seed(23)
for _i in range(26):
    _kilau = _part(f"kilau_air{_i}", 'sphere', M_RIAK,
                   (random.uniform(-19.6, -14.9), random.uniform(0.2, 7.8),
                    0.312),
                   scale=(0.07, 0.028, 0.006), outline=0, parent=_bawah)
    for _f in range(955, 1330, 12):
        _tw = 0.55 + 0.45 * math.sin(_f / 5.0 + _i * 1.7)
        _kilau.scale = (0.07 * _tw, 0.028 * _tw, 0.006)
        _kilau.keyframe_insert("scale", frame=_f)
# gelembung naik dari mulut ikan pahlawan + keong ke permukaan
for _i in range(20):
    _r = random.uniform(0.010, 0.024)
    _b = _part(f"gelembung{_i}", 'sphere', M_GELEMBUNG, (0, 0, -1),
               scale=(_r, _r, _r), outline=0, parent=_bawah)
    _ox = random.uniform(-0.16, 0.16)
    _oy = random.uniform(-0.30, 0.05)
    for _f in range(955, 1330, 8):
        _tt = ((_f - 955) / 56.0 + _i / 20.0) % 1.0
        _b.location = (-16.70 + _ox + math.sin(_tt * 9 + _i) * 0.03,
                       3.30 + _oy, 0.10 + _tt * 0.19)
        _b.keyframe_insert("location", frame=_f)
hide_key(_bawah, 0, True); hide_key(_bawah, 955, False)
hide_key(_bawah, 1325, True)
for _o in (bpy.data.objects.get("air_petak"),
           bpy.data.objects.get("air_sawah")):
    if _o is None:
        continue
    hide_key(_o, 0, False)
    hide_key(_o, 955, True)
    hide_key(_o, 1325, False)
# ikan pahlawan bawah air: makan keong dari dekat (shot 3c/4a)
_hero, _hero_tail = build_fish("ikan_pahlawan", M_IKAN, scale=1.30)
_hero.location = (-16.65, 3.55, 0.20)
_hero.rotation_euler = (0.12, 0, 0.35)
hide_key(_hero, 0, True); hide_key(_hero, 955, False); hide_key(_hero, 1325, True)
for _f in range(960, 1320, 8):
    _hero.location = (-16.65 + math.sin(_f / 9) * 0.05,
                      3.55 + math.sin(_f / 13) * 0.10,
                      0.20 + math.sin(_f / 7) * 0.02)
    _hero.keyframe_insert("location", frame=_f)
    _hero_tail.rotation_euler = (0, 0, math.sin(_f / 2.4) * 0.6)
    _hero_tail.keyframe_insert("rotation_euler", frame=_f)
_keong_hero = _empty("keong_pahlawan", (-16.50, 3.16, 0.26))
_part("keong_pahlawan_cangkang", 'sphere', M_KEONG, (0, 0, 0),
      scale=(0.10, 0.10, 0.09), parent=_keong_hero, outline=0.008)
_part("keong_pahlawan_pusar", 'sphere', M_PERUT, (0.06, -0.06, 0.04),
      scale=(0.045, 0.045, 0.045), parent=_keong_hero, outline=0)
hide_key(_keong_hero, 0, True); hide_key(_keong_hero, 955, False)
hide_key(_keong_hero, 1325, True)

# --- karakter: posisi, hadap, timeline ekspresif ---
POS = {"tarmi": (-13.70, 3.15), "darto": (-13.70, 5.30), "yati": (-13.70, 1.35)}
for nm, (x, y) in POS.items():
    move_base(nm, 0, x, y)
    _face_key(nm, 0, 0.42)
    _face_key(nm, 2035, 0.42)
    _face_key(nm, 2045, 0.15)
    set_legs(nm, STANCE["kanan"], STANCE["kiri"], 0)
    for s in SHOTS:
        set_legs(nm, STANCE["kanan"], STANCE["kiri"], s[1])

apply_timeline("tarmi", [
    (0, POSE_BUNGKUK), (60, POSE_TUNJUK_BAWAH_KIRI), (150, POSE_ANGKAT),
    (240, POSE_TENANG), (420, POSE_PINGGANG), (540, POSE_TUNJUK_KIRI),
    (700, POSE_TENANG), (900, POSE_TUNJUK_BAWAH_KIRI), (1100, POSE_KAGET),
    (1250, POSE_TUNJUK_BAWAH_KIRI), (1500, POSE_TENANG),
    (1650, POSE_TUNJUK_KIRI), (1850, POSE_HITUNG), (2050, POSE_TERTAWA),
    (2240, POSE_ANGKAT), (2330, POSE_TENANG)])
apply_timeline("darto", [
    (0, POSE_SILANG), (240, POSE_TERTAWA), (420, POSE_TUNJUK_KIRI),
    (600, POSE_SILANG), (760, POSE_KAGET), (850, POSE_MENANGIS),
    (1000, POSE_KAGET), (1150, POSE_TUNJUK_KIRI), (1350, POSE_PINGGANG),
    (1600, POSE_SILANG), (1850, POSE_TUNJUK_BAWAH_KIRI),
    (1930, POSE_KAGET), (2050, POSE_TERTAWA), (2240, POSE_ANGKAT),
    (2330, POSE_TENANG)])
apply_timeline("yati", [
    (0, POSE_PINGGANG), (240, POSE_TERTAWA), (380, POSE_TUNJUK_KIRI),
    (600, POSE_SILANG), (900, POSE_KAGET), (1100, POSE_TUNJUK_KIRI),
    (1400, POSE_PINGGANG), (1580, POSE_KAGET), (1750, POSE_TENANG),
    (1900, POSE_TUNJUK_BAWAH_KIRI), (2050, POSE_TERTAWA),
    (2240, POSE_ANGKAT), (2330, POSE_TENANG)])
laugh("darto", 252, 350, *POS["darto"])
laugh("yati", 252, 350, *POS["yati"])
cry("darto", 858, 950)
laugh("tarmi", 2058, 2200, *POS["tarmi"])
laugh("darto", 2058, 2200, *POS["darto"])
laugh("yati", 2058, 2200, *POS["yati"])
nod("tarmi", 560, *POS["tarmi"], times=3)
shake("darto", 620, *POS["darto"], times=3)

# --- kamera: hard cut + slide cepat menyamping, tanpa zoom in ---
CAM = {
    "1a_ember_ikan": ((-10.33, -0.67, 1.71), (-13.9, 2.9, 0.55), 36),
    "1b_ikan_masuk_air": ((-13.2, -1.9, 1.05), (-15.8, 3.0, 0.10), 45),
    "2a_darto_tertawa": ((-10.29, 2.35, 1.73), (-13.7, 5.3, 0.95), 45),
    "2b_yati_menertawakan": ((-10.45, -1.81, 1.63), (-13.7, 1.6, 0.95), 38),
    "2c_tarmi_tenang": ((-9.64, -0.01, 2.15), (-14.6, 3.4, 0.7), 40),
    "3a_keong_mas": ((-14.29, 0.50, 1.06), (-16.0, 3.6, 0.32), 50),
    "3b_darto_sedih": ((-10.29, 2.67, 1.73), (-13.7, 5.3, 0.95), 45),
    "3c_ikan_sambar_keong": ((-15.05, 1.95, 1.18), (-16.60, 3.50, 0.14), 45),
    "3d_burung_menyambar": ((-10.45, -1.29, 2.54), (-16.5, 4.6, 0.6), 38),
    "4a_ikan_makan_hama": ((-15.05, 1.95, 1.18), (-16.60, 3.50, 0.14), 45),
    "4b_pupuk_kotoran_ikan": ((-14.38, 1.57, 1.07), (-16.7, 3.9, 0.1), 52),
    "4c_lumpur_teraduk": ((-14.85, 0.85, 1.05), (-16.8, 4.4, 0.25), 42),
    "4d_yati_kaget": ((-10.23, -1.52, 1.82), (-13.8, 2.2, 0.95), 42),
    "5a_panen_ikan": ((-15.7, 1.5, 1.25), (-14.55, 4.45, 0.45), 45),
    "5b_darto_kaget": ((-10.29, 2.51, 1.73), (-13.7, 5.3, 0.95), 45),
    "5c_tertawa_payoff": ((-9.77, -0.27, 2.16), (-13.8, 3.3, 0.9), 34),
    "5d_penutup_wide": ((-13.5, -3.5, 9.5), (-16.3, 4.6, 0.0), 32),
}
cam_data = bpy.data.cameras.new("kamera_ikan")
cam_data.clip_start = 0.01
cam = bpy.data.objects.new("kamera_ikan", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
tgt = _empty("kamera_target")
con = cam.constraints.new('TRACK_TO')
con.target = tgt
con.track_axis = 'TRACK_NEGATIVE_Z'
con.up_axis = 'UP_Y'

ORBIT = {  # derajat sapuan orbit mengelilingi target shot
    "1b_ikan_masuk_air": 55,    # "ikan" close-up mengitari
    "3a_keong_mas": 70,         # "keong" prop kecil diorbit
    "3c_ikan_sambar_keong": 30,
    "4b_pupuk_kotoran_ikan": 55,
    "2c_tarmi_tenang": 90,      # tanpa objek: orbit 90 derajat karakter
    "4d_yati_kaget": 90,
}
prev_end = None
for name, f0, f1, fs in SHOTS:
    loc, tl, lens = CAM[name]
    if prev_end is not None and f0 > 0:
        pl, pt, plens = prev_end
        cam.location = pl; tgt.location = pt; cam_data.lens = plens
        cam.keyframe_insert("location", frame=f0 - 1)
        tgt.keyframe_insert("location", frame=f0 - 1)
        cam_data.keyframe_insert("lens", frame=f0 - 1)
    # slide cepat menyamping 8 frame masuk framing akhir (jarak tetap)
    cam.location = (loc[0] + 1.15, loc[1] - 0.35, loc[2])
    tgt.location = (tl[0] + 0.8, tl[1], tl[2])
    cam_data.lens = lens
    cam.keyframe_insert("location", frame=f0)
    tgt.keyframe_insert("location", frame=f0)
    cam_data.keyframe_insert("lens", frame=f0)
    cam.location = loc; tgt.location = tl
    cam.keyframe_insert("location", frame=f0 + 8)
    tgt.keyframe_insert("location", frame=f0 + 8)
    if name in ORBIT:
        # kamera mengitari target pada radius tetap (tanpa zoom in)
        import math as _m
        dx, dy = loc[0] - tl[0], loc[1] - tl[1]
        r = _m.hypot(dx, dy); a0 = _m.atan2(dy, dx)
        sweep = -_m.radians(ORBIT[name])  # orbit ke sisi air, menjauhi pematang
        for fr, tt in ((f0 + 8, 0.0), ((f0 + f1) // 2, 0.5), (f1, 1.0)):
            a = a0 + sweep * tt
            cam.location = (tl[0] + r * _m.cos(a), tl[1] + r * _m.sin(a),
                            loc[2] + tt * (0.0 if loc[2] < 0 else 0.25))
            cam.keyframe_insert("location", frame=fr)
        tgt.location = tl
        tgt.keyframe_insert("location", frame=f1)
    else:
        cam.location = (loc[0] - 0.12, loc[1] + 0.18, loc[2])
        tgt.location = (tl[0] - 0.10, tl[1] + 0.15, tl[2])
        cam.keyframe_insert("location", frame=f1)
        tgt.keyframe_insert("location", frame=f1)
    if name == "1b_ikan_masuk_air":
        cam.location = (-11.1, 0.1, 1.65); tgt.location = (-14.3, 3.3, 0.85)
        cam_data.lens = 36
        cam.keyframe_insert("location", frame=f1)
        tgt.keyframe_insert("location", frame=f1)
        cam_data.keyframe_insert("lens", frame=f1)
    prev_end = (cam.location[:], tgt.location[:], cam_data.lens)

# --- render still / frame / penuh ---
os.makedirs(STILLS_DIR, exist_ok=True)
if MODE == "stills":
    _only = set(argv[1].split(",")) if len(argv) > 1 else None
    for name, f0, f1, fs in SHOTS:
        if _only and name not in _only:
            continue
        scene.frame_set(fs)
        scene.render.filepath = STILLS_DIR + name + ".png"
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"STILL {name} f{fs} {time.time()-t0:.0f}s", flush=True)
elif MODE == "frame":
    scene.frame_set(ARG_FRAME)
    scene.render.filepath = STILLS_DIR + f"frame_{ARG_FRAME}.png"
    bpy.ops.render.render(write_still=True)
elif MODE == "render":
    os.makedirs(FRAMES_DIR, exist_ok=True)
    scene.frame_start = 0; scene.frame_end = TOTAL - 1
    scene.render.filepath = FRAMES_DIR + "frame_"
    bpy.ops.render.render(animation=True)
elif MODE == "render-range":
    os.makedirs(FRAMES_DIR, exist_ok=True)
    scene.frame_start = int(argv[1]); scene.frame_end = int(argv[2])
    scene.render.filepath = FRAMES_DIR + "f_"
    bpy.ops.render.render(animation=True)
print("IKAN_SAWAH_DONE", MODE)
