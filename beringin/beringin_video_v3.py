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

BASE = os.environ.get("BERINGIN_HOME", "/home/hatch/workspace/beringin-jalan/")
if not BASE.endswith("/"):
    BASE += "/"
FRAMES_DIR = os.environ.get("BERINGIN_FRAMES", BASE + "frames-v3/")
STILLS_DIR = BASE + "stills-v3/"
FPS = 24
TOTAL = 1987
# Batas beat terkunci dari VO (sama v1).
BEATS = [(0, 218), (219, 649), (650, 1054), (1055, 1533), (1534, 1986)]

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MODE = argv[0] if argv else "stills"
ARG_FRAME = int(argv[1]) if MODE == "frame" and len(argv) > 1 else None

bpy.ops.wm.open_mainfile(filepath=os.environ.get(
    "BERINGIN_BLEND", "/home/hatch/workspace/desa-tetap/desa.blend"))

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
Z0 = {"rahmat": 0.0, "sari": 0.0, "darto": 0.0, "yati": 0.0}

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
    "rahmat": dict(badan=(0.00, 0.72, 0.20), lengan=(0.00, 0.55, 0.14),
                   kaki=(0.58, 0.26, 0.04), kepala_tipe="caping"),
    "sari":   dict(badan=(0.00, 0.88, 0.95), lengan=(0.00, 0.70, 0.80),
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
        m_jilbab = char_mat("jilbab_v3", (0.52, 0.08, 1.00))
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


for _n in ("rahmat", "sari", "darto", "yati"):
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


# Arah hadap berdiri per shot (+ = menghadap timur, - = barat,
# 0 = ke kamera). Wajah selalu terbaca, tidak membelakangi kamera.
FACE_KEYS = {
    "rahmat": [(0, -0.35), (96, -0.55), (341, -0.70), (421, -0.30),
               (576, 0.35), (694, -0.50), (741, -0.65), (951, -0.40),
               (1055, -0.45), (1151, -0.40), (1431, 0.20), (1534, 0.15),
               (1881, 0.0)],
    "sari": [(56, -0.55), (263, -0.60), (373, -0.35), (421, -0.50),
             (501, -0.40), (708, 0.30), (781, -0.65), (951, -0.55),
             (1055, -0.35), (1238, -0.45), (1431, -0.35), (1534, -0.15),
             (1881, 0.0)],
    "darto": [(0, -0.45), (219, -0.50), (291, -0.62), (421, -0.60),
              (533, -0.75), (576, -0.55), (700, -0.30), (846, -0.80),
              (1038, -0.30), (1281, -0.80), (1534, -0.20), (1881, 0.0)],
    "yati": [(0, 0.25), (421, -0.65), (576, 0.25), (650, 0.20),
             (1431, -0.30), (1534, 0.10), (1881, 0.0)],
}


WALK_SPANS = {
    "sari": [(0, 48), (341, 365), (650, 700), (741, 773), (1151, 1230)],
    "darto": [(263, 283), (501, 525), (650, 692), (884, 908), (965, 1030)],
    "rahmat": [(650, 686)],
    "yati": [],
}
SHOT_STARTS = [0, 96, 219, 263, 341, 421, 501, 576, 650, 741, 846, 951,
               1055, 1151, 1281, 1431, 1534, 1641, 1781, 1881]


def apply_facing():
    for char, keys in FACE_KEYS.items():
        prev = None
        for f, rot in keys:
            if prev is not None and f - prev[0] > 12:
                _face_key(char, f - 6, prev[1])
            _face_key(char, f, rot)
            prev = (f, rot)
    # kaki stance di awal tiap shot (kecuali sedang berjalan) agar
    # tidak ada interpolasi langkah melayang antar-shot
    for char, spans in WALK_SPANS.items():
        for f in SHOT_STARTS:
            if any(a <= f <= b for a, b in spans):
                continue
            set_legs(char, STANCE["kanan"], STANCE["kiri"], f)
        for a, b in spans:
            if a > 5:
                set_legs(char, STANCE["kanan"], STANCE["kiri"], a - 5)


def hide_key(obj, frame, hide):
    obj.hide_render = hide
    obj.keyframe_insert("hide_render", frame=frame)



# ------------------------------------------------------------------
# SHOT LIST V3 (sama v2 ronde 2) — (nama, f_awal, f_akhir, frame_still)
# Slide kamera 10 frame di awal tiap shot masuk ke framing akhir.
# ------------------------------------------------------------------
SHOTS = [
    ("1a_beringin_raksasa", 0, 95, 60),
    ("1b_tak_berani_nebang", 96, 218, 180),
    ("2a_darto_kesal", 219, 262, 245),
    ("2b_aspal_retak", 263, 340, 302),       # "meretakkan aspal" f275-287
    ("2c_sumbat_saluran", 341, 420, 375),    # "menyumbat saluran" f352-365
    ("2d_kanopi_matahari", 421, 500, 465),
    ("2e_buat_apa", 501, 575, 545),
    ("2f_rahmat_senyum", 576, 649, 620),
    ("3a_hujan_deras", 650, 740, 692),       # "hujan deras" f674-687
    ("3b_air_meluap", 741, 845, 800),
    ("3c_longsor", 846, 950, 895),           # "longsor" f876
    ("3d_tebing_utuh", 951, 1054, 1000),     # "tetap utuh" f987
    ("4a_akar_menahan", 1055, 1150, 1120),   # "menahan tebing" f1118
    ("4b_akar_menyebar", 1151, 1280, 1245),
    ("4c_tanpa_akar_longsor", 1281, 1430, 1415),  # "longsor" f1403
    ("4d_aspal_tak_retak", 1431, 1533, 1510),     # "tidak retak" f1505
    ("5a_15_juta", 1534, 1640, 1628),        # "15 juta" f1624
    ("5b_75_juta", 1641, 1780, 1755),        # "75 juta" f1747
    ("5c_modal_nol", 1781, 1880, 1825),      # "modalnya nol" f1807
    ("5d_melindungi", 1881, 1986, 1950),
]
S = {name: (a, b) for name, a, b, _ in SHOTS}

# ------------------------------------------------------------------
# STAGING + GERAKAN KARAKTER per shot (cepat, lugas, pose-ke-pose)
# ------------------------------------------------------------------
# --- Beat 1 ---
# Rahmat bekerja di tepi saluran lalu berdiri menunjuk; Sari berjalan
# masuk menunjuk beringin; Darto silang di jalan; Yati melambai warung.
move_base("rahmat", 0, -2.0, -4.5)
apply_timeline("rahmat", [(0, POSE_BUNGKUK), (36, POSE_SAPU),
                          (72, POSE_TEGAK), (96, POSE_TUNJUK_KANAN),
                          (140, POSE_PINGGANG), (180, POSE_TUNJUK_KANAN),
                          (218, POSE_PINGGANG)])
walk("sari", 0, 48, (-6.2, -5.2), (-5.3, -4.3))
apply_timeline("sari", [(56, POSE_TUNJUK_KANAN), (96, POSE_ANGKAT),
                        (132, POSE_TUNJUK_KANAN), (170, POSE_PINGGANG),
                        (205, POSE_TUNJUK_KANAN), (218, POSE_PINGGANG)])
move_base("sari", 96, -5.3, -4.3)
move_base("darto", 0, 2.8, -6.5)
apply_timeline("darto", [(0, POSE_SILANG), (60, POSE_PINGGANG),
                         (110, POSE_SILANG), (160, POSE_TUNJUK_KIRI),
                         (200, POSE_SILANG), (218, POSE_SILANG)])
shake("darto", 165, 2.8, -6.5, times=2)
move_base("yati", 0, 5.5, -5.5)
apply_timeline("yati", [(0, POSE_TEGAK), (40, POSE_ANGKAT),
                        (80, POSE_TEGAK), (130, POSE_PINGGANG),
                        (180, POSE_TEGAK), (218, POSE_PINGGANG)])

# --- Beat 2 ---
# 2a Darto kesal close: silang -> pinggang -> tunjuk marah.
move_base("darto", 219, 2.8, -6.5)
apply_timeline("darto", [(219, POSE_SILANG), (235, POSE_PINGGANG),
                         (250, POSE_TUNJUK_MARAH), (262, POSE_PINGGANG)])
nod("darto", 238, 2.8, -6.5, times=1, dip=0.07)
# 2b Darto melangkah ke tepi jalan, menunjuk retakan aspal ke bawah.
walk("darto", 263, 283, (2.8, -6.5), (0.95, -4.15))
apply_timeline("darto", [(291, POSE_TUNJUK_BAWAH_KIRI), (312, POSE_TUNJUK_MARAH),
                         (330, POSE_TUNJUK_BAWAH_KIRI), (340, POSE_PINGGANG)])
move_base("sari", 263, -4.6, -3.4)
apply_timeline("sari", [(263, POSE_TUNJUK_KANAN), (300, POSE_KAGET),
                        (330, POSE_TUNJUK_BAWAH_KIRI), (340, POSE_PINGGANG)])
# 2c Sari di tepi saluran menunjuk sumbatan daun, menyapu; Rahmat bantu.
walk("sari", 341, 365, (-4.6, -3.4), (-8.0, -1.4))
apply_timeline("sari", [(373, POSE_TUNJUK_BAWAH), (392, POSE_SAPU),
                        (408, POSE_TUNJUK_BAWAH), (420, POSE_PINGGANG)])
move_base("rahmat", 341, -7.6, -3.6)
apply_timeline("rahmat", [(341, POSE_BUNGKUK), (368, POSE_SAPU),
                          (392, POSE_BUNGKUK), (412, POSE_TEGAK),
                          (420, POSE_PINGGANG)])
# 2d Yati di tepi jalan menunjuk kanopi lalu menggeleng; jalan basah.
move_base("yati", 421, 2.7, -6.6)
move_base("rahmat", 421, -3.4, -4.8)
move_base("sari", 421, -6.4, -4.4)
apply_timeline("yati", [(421, POSE_TUNJUK_KIRI), (448, POSE_ANGKAT),
                        (472, POSE_PINGGANG), (492, POSE_TUNJUK_KIRI),
                        (500, POSE_PINGGANG)])
shake("yati", 455, 2.7, -6.6, times=2)
move_base("darto", 421, 1.2, -4.8)
apply_timeline("darto", [(421, POSE_PINGGANG), (450, POSE_TUNJUK_KIRI),
                         (478, POSE_SILANG), (500, POSE_PINGGANG)])
# 2e Darto protes: langkah maju + tunjuk beringin berulang.
walk("darto", 501, 525, (1.2, -4.8), (0.2, -4.2))
apply_timeline("darto", [(533, POSE_TUNJUK_MARAH), (550, POSE_ANGKAT),
                         (565, POSE_TUNJUK_MARAH), (575, POSE_PINGGANG)])
nod("darto", 536, 0.2, -4.2, times=2, dip=0.06)
move_base("sari", 501, -5.6, -4.6)
apply_timeline("sari", [(501, POSE_PINGGANG), (530, POSE_TUNJUK_KANAN),
                        (555, POSE_PINGGANG), (575, POSE_TEGAK)])
# 2f Rahmat senyum tenang, geleng tegas, tangan menenangkan; Darto silang.
move_base("rahmat", 576, -2.0, -4.5)
move_base("yati", 576, 5.5, -5.5)
apply_timeline("rahmat", [(576, POSE_TENANG), (600, POSE_TEGAK),
                         (622, POSE_TENANG), (649, POSE_PINGGANG)])
shake("rahmat", 604, -2.0, -4.5, times=2, amp=0.05)
move_base("darto", 576, 1.6, -5.6)
apply_timeline("darto", [(576, POSE_SILANG), (605, POSE_PINGGANG),
                         (630, POSE_SILANG), (649, POSE_SILANG)])

# --- Beat 3 (hujan) ---
# 3a Semua lari berteduh: Sari+Darto ke warung, Rahmat ke bawah beringin.
walk("sari", 650, 700, (-4.8, -3.2), (3.6, -5.9), bob=0.08, step=5)
apply_timeline("sari", [(708, POSE_KAGET), (726, POSE_PINGGANG),
                        (740, POSE_TEGAK)])
walk("darto", 650, 692, (1.6, -5.6), (4.4, -6.3), bob=0.08, step=5)
apply_timeline("darto", [(700, POSE_SILANG), (722, POSE_PINGGANG),
                         (740, POSE_SILANG)])
walk("rahmat", 650, 686, (-2.0, -4.5), (-3.6, -3.2), bob=0.08, step=5)
apply_timeline("rahmat", [(694, POSE_TUNJUK_KANAN), (718, POSE_PINGGANG),
                          (740, POSE_TEGAK)])
move_base("yati", 650, 5.5, -5.5)
apply_timeline("yati", [(650, POSE_ANGKAT), (682, POSE_TENANG),
                        (712, POSE_PINGGANG), (740, POSE_TEGAK)])
# 3b Rahmat+Sari di tepi saluran menunjuk air meluap, mundur selangkah.
move_base("rahmat", 741, -8.4, -4.4)
apply_timeline("rahmat", [(741, POSE_TUNJUK_BAWAH), (772, POSE_KAGET),
                         (800, POSE_TUNJUK_KANAN), (828, POSE_PINGGANG),
                         (845, POSE_TEGAK)])
walk("sari", 741, 773, (3.6, -5.9), (-7.6, -5.6), bob=0.08, step=5)
apply_timeline("sari", [(781, POSE_TUNJUK_BAWAH), (808, POSE_KAGET),
                        (832, POSE_PINGGANG), (845, POSE_TEGAK)])
# 3c Longsor close-up: Darto di ujung saluran kaget mundur.
move_base("darto", 846, -6.8, 15.6)
apply_timeline("darto", [(846, POSE_TUNJUK_BAWAH), (880, POSE_KAGET),
                         (908, POSE_ANGKAT), (924, POSE_MENANGIS),
                         (944, POSE_TEGAK), (950, POSE_PINGGANG)])
cry("darto", 924, 944)  # sedih melihat longsor: tangan ke mata
walk("darto", 884, 908, (-6.8, 15.6), (-6.2, 15.0), bob=0.07, step=5)
# 3d Tebing utuh di bawah beringin: Rahmat+Sari menunjuk, Darto jalan
# menyeberangi jalan yang tetap bisa dilewati.
move_base("rahmat", 951, -4.4, -3.4)
apply_timeline("rahmat", [(951, POSE_TUNJUK_BAWAH), (985, POSE_TUNJUK_KANAN),
                          (1015, POSE_PINGGANG), (1040, POSE_ANGKAT),
                          (1054, POSE_PINGGANG)])
move_base("sari", 951, -6.8, -3.6)
apply_timeline("sari", [(951, POSE_TUNJUK_KANAN), (982, POSE_ANGKAT),
                        (1012, POSE_PINGGANG), (1054, POSE_TEGAK)])
walk("darto", 965, 1030, (-1.6, -6.8), (1.8, -3.4), bob=0.06, step=6)
apply_timeline("darto", [(1038, POSE_PINGGANG), (1054, POSE_TEGAK)])

# --- Beat 4 ---
# 4a Rahmat menunjuk akar yang menahan tebing (close akar).
move_base("rahmat", 1055, -3.4, -5.8)
apply_timeline("rahmat", [(1055, POSE_TUNJUK_KIRI), (1085, POSE_TUNJUK_BAWAH),
                          (1112, POSE_TUNJUK_KIRI), (1136, POSE_PINGGANG),
                          (1150, POSE_TEGAK)])
move_base("sari", 1055, -7.6, -3.4)
apply_timeline("sari", [(1055, POSE_PINGGANG), (1090, POSE_TUNJUK_KANAN),
                        (1122, POSE_ANGKAT), (1150, POSE_PINGGANG)])
# 4b Sari berjalan mengikuti akar dari jalan ke saluran, menunjuk terus.
walk("sari", 1151, 1230, (-1.8, -4.0), (-7.8, -2.8), bob=0.06, step=6)
apply_timeline("sari", [(1238, POSE_TUNJUK_BAWAH), (1262, POSE_ANGKAT),
                        (1280, POSE_PINGGANG)])
move_base("rahmat", 1151, -3.4, -5.8)
apply_timeline("rahmat", [(1151, POSE_TEGAK), (1190, POSE_TUNJUK_KIRI),
                          (1230, POSE_PINGGANG), (1262, POSE_TENANG),
                          (1280, POSE_TEGAK)])
# 4c Tanpa akar: longsor lagi, Darto kaget + geleng.
move_base("darto", 1281, -6.8, 15.6)
apply_timeline("darto", [(1281, POSE_PINGGANG), (1330, POSE_TUNJUK_BAWAH),
                         (1375, POSE_KAGET), (1408, POSE_ANGKAT),
                         (1430, POSE_PINGGANG)])
shake("darto", 1412, -6.8, 15.6, times=2)
# 4d Aspal utuh teduh: Yati angkat tangan lega, Sari menunjuk aspal mulus.
move_base("yati", 1431, -0.4, -1.8)
move_base("rahmat", 1431, -4.6, -5.2)
apply_timeline("yati", [(1431, POSE_ANGKAT), (1465, POSE_TENANG),
                        (1498, POSE_TUNJUK_KIRI), (1533, POSE_PINGGANG)])
move_base("sari", 1431, -1.4, -0.8)
apply_timeline("sari", [(1431, POSE_TUNJUK_BAWAH), (1470, POSE_PINGGANG),
                        (1502, POSE_ANGKAT), (1533, POSE_TEGAK)])

# --- Beat 5 ---
# Grup di jalan depan beringin: Rahmat menghitung, semua bereaksi.
move_base("rahmat", 1534, -0.5, -5.6)
apply_timeline("rahmat", [(1534, POSE_HITUNG), (1572, POSE_TUNJUK_KIRI),
                          (1605, POSE_HITUNG), (1632, POSE_ANGKAT),
                          (1640, POSE_PINGGANG)])
move_base("darto", 1534, 0.7, -6.3)
apply_timeline("darto", [(1534, POSE_SILANG), (1580, POSE_PINGGANG),
                         (1618, POSE_KAGET), (1640, POSE_SILANG)])
move_base("sari", 1534, -1.8, -4.9)
apply_timeline("sari", [(1534, POSE_PINGGANG), (1585, POSE_TUNJUK_KANAN),
                        (1618, POSE_TERTAWA), (1640, POSE_PINGGANG)])
laugh("sari", 1618, 1640, -1.8, -4.9)
move_base("yati", 1534, 1.7, -5.3)
apply_timeline("yati", [(1534, POSE_TEGAK), (1590, POSE_PINGGANG),
                        (1622, POSE_TERTAWA), (1640, POSE_TEGAK)])
laugh("yati", 1622, 1640, 1.7, -5.3)
# 5b 75 juta: semua angkat tangan, Darto angguk-angguk.
apply_timeline("rahmat", [(1641, POSE_ANGKAT), (1690, POSE_HITUNG),
                          (1728, POSE_TERTAWA), (1762, POSE_ANGKAT),
                          (1780, POSE_PINGGANG)])
laugh("rahmat", 1728, 1762, -0.5, -5.6)
apply_timeline("sari", [(1641, POSE_ANGKAT), (1700, POSE_TUNJUK_KANAN),
                        (1732, POSE_TERTAWA), (1766, POSE_ANGKAT),
                        (1780, POSE_PINGGANG)])
laugh("sari", 1732, 1766, -1.8, -4.9)
apply_timeline("yati", [(1641, POSE_ANGKAT), (1705, POSE_TENANG),
                        (1736, POSE_TERTAWA), (1770, POSE_ANGKAT),
                        (1780, POSE_TEGAK)])
laugh("yati", 1736, 1770, 1.7, -5.3)
apply_timeline("darto", [(1641, POSE_KAGET), (1700, POSE_PINGGANG),
                         (1740, POSE_TERTAWA), (1774, POSE_ANGKAT),
                         (1780, POSE_PINGGANG)])
laugh("darto", 1740, 1774, 0.7, -6.3)
nod("darto", 1710, 0.7, -6.3, times=3, dip=0.06)
# 5c Modal nol: Darto geleng tak percaya lalu tunjuk beringin.
apply_timeline("darto", [(1781, POSE_KAGET), (1812, POSE_TUNJUK_KIRI),
                         (1845, POSE_ANGKAT), (1880, POSE_PINGGANG)])
shake("darto", 1790, 0.7, -6.3, times=3)
apply_timeline("rahmat", [(1781, POSE_TENANG), (1822, POSE_TUNJUK_KIRI),
                          (1858, POSE_PINGGANG), (1880, POSE_TEGAK)])
apply_timeline("sari", [(1781, POSE_PINGGANG), (1830, POSE_ANGKAT),
                        (1880, POSE_TEGAK)])
apply_timeline("yati", [(1781, POSE_TEGAK), (1835, POSE_ANGKAT),
                        (1880, POSE_PINGGANG)])
# 5d Penutup wide: semua pose hidup bergantian sampai akhir.
apply_timeline("rahmat", [(1881, POSE_TUNJUK_KIRI), (1930, POSE_ANGKAT),
                          (1986, POSE_PINGGANG)])
apply_timeline("sari", [(1881, POSE_ANGKAT), (1935, POSE_TUNJUK_KANAN),
                        (1986, POSE_PINGGANG)])
apply_timeline("darto", [(1881, POSE_PINGGANG), (1925, POSE_TUNJUK_KIRI),
                         (1965, POSE_ANGKAT), (1986, POSE_PINGGANG)])
apply_timeline("yati", [(1881, POSE_TUNJUK_KIRI), (1940, POSE_ANGKAT),
                        (1986, POSE_TEGAK)])
apply_facing()
print("GERAKAN KARAKTER SELESAI", flush=True)

# ------------------------------------------------------------------
# KAMERA V2 RONDE 2: hard cut LANGSUNG ke close-up objek. Kamera hanya
# ngeslide cepat MENYAMPING (jarak ke objek nyaris tetap) selama 8 frame,
# lalu lanjut meluncur menyamping perlahan-cepat mengikuti objek.
# TIDAK ada zoom-in/push-in mendekat. Argumen from_* hanya menentukan
# arah datang slide dari ronde 1.
# cam_slide(shot, dari_loc, dari_tgt, ke_loc, ke_tgt, lens)
# ------------------------------------------------------------------
cam = bpy.data.objects["Kamera"]
tgt = bpy.data.objects["Target"]


def cam_key(f, loc, tloc, lens=None):
    cam.location = loc
    cam.keyframe_insert("location", frame=f)
    tgt.location = tloc
    tgt.keyframe_insert("location", frame=f)
    if lens is not None:
        cam.data.lens = lens
        cam.data.keyframe_insert("lens", frame=f)


def cam_slide(name, from_loc, from_tgt, to_loc, to_tgt, lens,
              slide=8, drift=None):
    """Slide menyamping pada jarak tetap — bukan zoom/push-in.

    Shot dibuka SUDAH close-up: posisi awal digeser menyamping dari
    framing akhir sejauh 1,25 m tegak lurus garis pandang, target tetap
    objek yang disebut narator. Kamera meluncur menyamping 8 frame ke
    framing akhir, lalu terus bergeser menyamping 0,18 m sampai shot
    berakhir. Jarak kamera-objek praktis tidak berubah.
    """
    a, b = S[name]
    vx, vy = to_tgt[0] - to_loc[0], to_tgt[1] - to_loc[1]
    vl = math.hypot(vx, vy) or 1.0
    px, py = -vy / vl, vx / vl  # tegak lurus garis pandang (menyamping)
    # arah datang mengikuti sisi from_loc ronde 1
    side = 1.0 if ((from_loc[0] - to_loc[0]) * px +
                   (from_loc[1] - to_loc[1]) * py) >= 0 else -1.0
    start_loc = (to_loc[0] + px * 1.25 * side,
                 to_loc[1] + py * 1.25 * side,
                 to_loc[2])
    end_loc = (to_loc[0] - px * 0.18 * side,
               to_loc[1] - py * 0.18 * side,
               to_loc[2])
    cam_key(a, start_loc, to_tgt, lens)
    cam_key(a + slide, to_loc, to_tgt, lens)
    cam_key(b, end_loc, to_tgt, lens)


# 1a slide menyusuri jalan masuk ke beringin raksasa + Rahmat/Sari.
cam_slide("1a_beringin_raksasa", (1.5, -14, 2.2), (-4, -2, 3.2),
          (0.5, -10.5, 2.8), (-3.6, -2.2, 2.6), 28)
# 1b cut lebih dekat: Sari+Rahmat menunjuk, kanopi dominan.
cam_slide("1b_tak_berani_nebang", (0.2, -10.6, 2.0), (-4.2, -2.8, 1.6),
          (-0.4, -9.8, 1.9), (-4.2, -2.8, 1.5), 28)
# 2a Darto close kesal.
cam_slide("2a_darto_kesal", (1.2, -9.8, 1.7), (2.8, -6.5, 1.0),
          (1.5, -9.1, 1.6), (2.8, -6.5, 1.0), 38)
# 2b CLOSE-UP ASPAL RETAK di tepi jalan (akar mengangkat lempeng retak),
# Darto menunjuk dari kanan frame. Kamera tiba sebelum kata "aspal".
cam_slide("2b_aspal_retak", (3.0, -8.2, 2.2), (-0.8, -3.1, 0.3),
          (2.3, -7.2, 1.95), (-1.05, -2.9, 0.2), 34)
# 2c CLOSE-UP sumbatan daun di saluran, Sari menunjuk.
cam_slide("2c_sumbat_saluran", (-4.0, -6.6, 1.8), (-9.2, -1.2, 0.3),
          (-4.8, -5.6, 1.55), (-9.3, -1.1, 0.25), 36)
# 2d Kanopi menutupi matahari: sudut rendah dari jalan basah ke kanopi,
# Yati di warung kanan frame.
cam_slide("2d_kanopi_matahari", (3.4, -9.6, 1.2), (-3.2, -2.2, 3.2),
          (2.9, -8.9, 1.15), (-3.2, -2.2, 3.3), 26)
# 2e Darto protes menunjuk beringin (medium, beringin latar kiri).
cam_slide("2e_buat_apa", (3.4, -8.4, 1.8), (-1.0, -3.6, 1.6),
          (2.9, -7.7, 1.7), (-1.2, -3.6, 1.7), 30)
# 2f Rahmat close senyum tenang, Darto latar kanan.
cam_slide("2f_rahmat_senyum", (0.6, -8.8, 1.7), (-1.6, -4.6, 1.0),
          (0.2, -8.1, 1.6), (-1.7, -4.6, 1.0), 38)
# 3a Hujan deras: langit gelap, karakter lari berteduh.
cam_slide("3a_hujan_deras", (0.8, -12.8, 2.8), (-2.0, -3.6, 1.5),
          (0.6, -11.6, 2.6), (-2.0, -3.6, 1.5), 27)
# 3b Air saluran meluap close: kamera rendah menyusuri saluran.
cam_slide("3b_air_meluap", (-4.4, -7.8, 1.65), (-9.0, -2.2, 0.3),
          (-5.2, -6.6, 1.5), (-9.0, -2.2, 0.3), 34)
# 3c CLOSE-UP LONGSOR penuh frame di ujung saluran, lumpur+aspal
# meluncur masuk saluran; Darto kecil di kanan kaget.
cam_slide("3c_longsor", (-3.2, 10.6, 2.0), (-9.2, 17.6, 0.3),
          (-4.2, 12.2, 1.5), (-9.2, 17.7, 0.3), 36)
# 3d Tebing utuh bawah beringin + Darto menyeberang jalan.
cam_slide("3d_tebing_utuh", (1.8, -10.8, 2.4), (-5.0, -2.8, 0.9),
          (1.2, -9.8, 2.2), (-5.0, -2.8, 0.9), 28)
# 4a CLOSE akar menahan tebing: pangkal batang + akar mencengkeram.
cam_slide("4a_akar_menahan", (0.2, -8.8, 1.25), (-5.2, -3.0, 0.45),
          (-0.6, -7.9, 1.1), (-5.2, -3.0, 0.45), 34)
# 4b Slide mengikuti Sari berjalan sepanjang akar jalan->saluran.
a, b = S["4b_akar_menyebar"]
# langsung close-up akar/Sari, kamera ngeslide menyamping mengikuti Sari
cam_key(a, (1.0, -7.0, 1.8), (-2.6, -3.8, 0.7), 30)
cam_key(b, (-2.6, -7.2, 1.7), (-7.2, -3.0, 0.7), 30)
# 4c Longsor lagi (tanpa akar) close-up, Darto kaget.
cam_slide("4c_tanpa_akar_longsor", (-3.0, 10.4, 1.95), (-9.2, 17.6, 0.3),
          (-4.0, 12.0, 1.45), (-9.2, 17.7, 0.3), 36)
# 4d Aspal mulus teduh close-up lalu slide naik ke kanopi.
a, b = S["4d_aspal_tak_retak"]
# langsung close-up aspal mulus; slide menyamping, lalu pan cepat ke
# kanopi tanpa kamera mundur / tanpa ganti lensa (bukan zoom out)
cam_key(a, (2.9, -4.9, 1.4), (-1.0, -1.0, 0.5), 30)
cam_key(a + 8, (2.2, -4.6, 1.4), (-1.0, -1.0, 0.5), 30)
cam_key(1518, (1.7, -4.7, 1.35), (-1.0, -1.0, 0.5), 30)
cam_key(1530, (1.4, -4.9, 1.35), (-3.4, -2.0, 3.8), 30)
cam_key(b, (1.2, -5.0, 1.35), (-3.4, -2.0, 3.8), 30)
# 5a Rahmat menghitung 15 juta, grup medium.
cam_slide("5a_15_juta", (2.2, -11.4, 2.2), (-0.4, -4.9, 1.1),
          (1.8, -10.6, 2.1), (0.0, -5.0, 1.1), 30)
# 5b 75 juta: langsung framing grup+beringin, slide menyamping saja
# (tidak melebar/zoom out), semua angkat tangan.
a, b = S["5b_75_juta"]
cam_key(a, (0.6, -10.8, 2.1), (-0.5, -4.6, 1.3), 30)
cam_key(a + 8, (1.8, -10.6, 2.1), (-0.5, -4.6, 1.3), 30)
cam_key(b, (2.5, -10.5, 2.15), (-0.6, -4.6, 1.3), 30)
# 5c Modal nol: Darto close geleng -> tunjuk beringin.
cam_slide("5c_modal_nol", (3.4, -10.2, 1.8), (1.2, -5.6, 1.1),
          (2.6, -9.8, 1.7), (0.55, -6.0, 1.1), 36)
# 5d Penutup: hard cut LANGSUNG wide beringin+jalan+saluran+warung+grup,
# lalu slide menyamping (bukan slide-out/zoom-out).
a, b = S["5d_melindungi"]
cam_key(a, (6.8, -16.2, 4.6), (-2.2, -3.0, 1.8), 25)
cam_key(a + 8, (5.5, -16.5, 4.6), (-2.2, -3.0, 1.8), 25)
cam_key(b, (4.4, -16.7, 4.7), (-2.2, -3.0, 1.8), 25)
print("KAMERA V3 SELESAI", flush=True)

# Interpolasi kamera: BEZIER (ease slide) — default; pastikan tidak
# ada fcurve kamera yang LINEAR lambat merayap.
for ob in (cam, tgt):
    if ob.animation_data and ob.animation_data.action:
        for fc in action_fcurves(ob.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = 'AUTO_CLAMPED'
                kp.handle_right_type = 'AUTO_CLAMPED'

# ------------------------------------------------------------------
# Kanopi bergoyang + air mengalir (sama v1, terbukti)
# ------------------------------------------------------------------
def sway(obj_name, f0, amp_x, amp_z, phase=0):
    o = bpy.data.objects[obj_name]
    for i, f in enumerate(range(f0, f0 + 241, 48)):
        o.rotation_euler = (amp_x * (1 if i % 2 == 0 else -1),
                            0, amp_z * (1 if (i + phase) % 2 == 0 else -1))
        o.keyframe_insert("rotation_euler", frame=f)
    for fc in action_fcurves(o.animation_data.action):
        if fc.data_path == "rotation_euler":
            mod = fc.modifiers.new(type='CYCLES')
            mod.mode_before = 'REPEAT'
            mod.mode_after = 'REPEAT'


sway("beringin", 0, 0.042, 0.024)
sway("beringin.001", 0, 0.042, 0.024, 1)
sway("beringin.003", 0, 0.016, 0.010, 1)

air_mat = bpy.data.materials["air_saluran"]
map_node = air_mat.node_tree.nodes["Mapping"]
map_loc = map_node.inputs["Location"]
S3S, S3E = BEATS[2]


def flow_key(f, v):
    map_loc.default_value = (0.0, v, 0.0)
    map_loc.keyframe_insert("default_value", frame=f)


v_s3 = 2.0 * S3S / TOTAL
v_e3 = v_s3 + 5.0 * (S3E - S3S) / TOTAL
v_end = v_e3 + 2.0 * (TOTAL - 1 - S3E) / TOTAL
flow_key(0, 0.0)
flow_key(S3S, v_s3)
flow_key(S3E, v_e3)
flow_key(TOTAL - 1, v_end)
for fc in action_fcurves(map_node.id_data.animation_data.action):
    if fc.data_path == 'nodes["Mapping"].inputs[1].default_value':
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
print("KANOPI + AIR SELESAI", flush=True)


def flat_mat(name, rgb, rough=0.8, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        m.blend_method = 'BLEND'
    return m


# ------------------------------------------------------------------
# PROPERTI V2 — dibuat via data API (mesh bersama), BUKAN bpy.ops
# berulang (terlalu lambat di scene desa besar).
# ------------------------------------------------------------------
import bmesh


def _mesh_cube():
    m = bpy.data.meshes.new("unit_cube")
    v = [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
         (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]
    f = [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    m.from_pydata(v, [], f)
    m.update()
    return m


def _mesh_cyl(r=1.0, depth=2.0, seg=12):
    m = bpy.data.meshes.new("unit_cyl")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg,
                          radius1=r, radius2=r, depth=depth)
    bm.to_mesh(m)
    bm.free()
    return m


def _mesh_sphere(seg=16, ring=10):
    m = bpy.data.meshes.new("unit_sphere")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1.0)
    bm.to_mesh(m)
    bm.free()
    return m


def _mesh_torus():
    m = bpy.data.meshes.new("unit_torus")
    bm = bmesh.new()
    # torus sederhana: cincin datar dari cone tipis (cukup untuk riak)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32,
                          radius1=0.12, radius2=0.12, depth=0.008)
    bm.to_mesh(m)
    bm.free()
    return m


MESH_CUBE = _mesh_cube()
MESH_CYL = _mesh_cyl()
MESH_SPHERE = _mesh_sphere()
MESH_TORUS = _mesh_torus()
MESH_PLANE = _mesh_cube()  # diskala sangat tipis


def make_obj(name, mesh, mat, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    if mat is not None:
        # slot material per-OBJEK (mesh dipakai bersama antar objek)
        if len(o.material_slots) == 0:
            o.data.materials.append(None)
        slot = o.material_slots[0]
        slot.link = 'OBJECT'
        slot.material = mat
    o.location = loc
    o.rotation_euler = rot
    o.scale = scale
    return o


aspal_m = flat_mat("aspal_retak_v2", (0.17, 0.17, 0.18), 0.92)
retak_m = flat_mat("garis_retak", (0.01, 0.01, 0.01), 1.0)
akar_m = flat_mat("akar_permukaan", (0.32, 0.22, 0.13), 0.95)
lumpur_m = flat_mat("lumpur_longsor_v2", (0.34, 0.23, 0.12), 0.95)
daun_m = flat_mat("daun_sumbat", (0.36, 0.34, 0.12), 0.95)
basah_m = flat_mat("jalan_basah", (0.07, 0.08, 0.10), 0.22, alpha=0.55)

# 1) ASPAL RETAK di tepi jalan barat dekat akar (x -2..-0.6, y -3.6..-1.8):
# lempeng aspal terangkat miring + garis retak zigzag + akar permukaan.
# Tampil sejak beat 2.
retak_objs = []
for i, (x, y, rz, rx) in enumerate(((-1.55, -2.9, 0.15, 0.16),
                                    (-1.15, -2.35, -0.35, -0.22),
                                    (-1.70, -2.05, 0.55, 0.28),
                                    (-0.95, -3.15, 0.9, -0.14))):
    retak_objs.append(make_obj(f"lempeng_retak_{i}", MESH_CUBE, aspal_m,
                               (x, y, 0.17), (rx, 0.06, rz),
                               (0.55, 0.42, 0.045)))
crack_pts = [(-0.55, -3.5), (-0.95, -3.05), (-0.70, -2.65), (-1.15, -2.25),
             (-0.85, -1.85), (-1.25, -1.55)]
for i in range(len(crack_pts) - 1):
    (x1, y1), (x2, y2) = crack_pts[i], crack_pts[i + 1]
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    L = math.hypot(x2 - x1, y2 - y1)
    retak_objs.append(make_obj(
        f"garis_retak_{i}", MESH_CUBE, retak_m, (mx, my, 0.095),
        (0, 0, math.atan2(y2 - y1, x2 - x1)), (L / 2, 0.045, 0.016)))
for i, (x, y, rz) in enumerate(((-2.3, -2.7, 0.25), (-2.15, -2.15, -0.15))):
    retak_objs.append(make_obj(
        f"akar_permukaan_{i}", MESH_CYL, akar_m, (x, y, 0.10),
        (math.radians(90), 0, rz + math.radians(90)), (0.11, 0.85, 0.06)))
for i, (x, y, r) in enumerate(((-1.45, -2.7, 0.55), (-1.1, -2.2, 0.45),
                               (-1.65, -3.2, 0.48))):
    retak_objs.append(make_obj(f"tanah_retak_{i}", MESH_SPHERE, lumpur_m,
                               (x, y, 0.05), scale=(r, r * 0.85, r * 0.32)))
for o in retak_objs:
    hide_key(o, 218, True)
    hide_key(o, 219, False)
print("ASPAL RETAK SELESAI", flush=True)

# 2) SUMBATAN DAUN di saluran (x=-10, y=-1), hanyut saat meluap.
sumbat_objs = []
for i in range(14):
    x = -10 + random.uniform(-0.55, 0.55)
    y = -1.0 + random.uniform(-0.45, 0.45)
    r = random.uniform(0.16, 0.30)
    sumbat_objs.append(make_obj(f"sumbat_daun_{i}", MESH_SPHERE, daun_m,
                                (x, y, 0.22), scale=(r, r, r * 0.55)))
for o in sumbat_objs:
    hide_key(o, 340, True)
    hide_key(o, 341, False)
    hide_key(o, 800, False)
    hide_key(o, 801, True)
print("SUMBATAN DAUN SELESAI", flush=True)

# 3) JALAN BASAH di bawah kanopi (beat 2d).
basah = make_obj("jalan_basah_v2", MESH_PLANE, basah_m,
                 (-0.9, -2.4, 0.085), scale=(1.15, 2.6, 0.004))
hide_key(basah, 420, True)
hide_key(basah, 421, False)
hide_key(basah, 500, False)
hide_key(basah, 501, True)

# 4) LONGSOR ujung saluran (y=18): gundukan lumpur + lempeng aspal patah,
# MELUNCUR masuk saluran tepat kata "longsor" (f876, lagi f1403).
longsor_objs = []
for i, (x, y, r) in enumerate(((-9.7, 17.2, 0.85), (-9.0, 17.9, 0.95),
                               (-8.4, 17.4, 0.80), (-9.4, 18.6, 0.75),
                               (-8.7, 18.2, 0.85), (-9.9, 18.1, 0.65))):
    longsor_objs.append(make_obj(f"longsor_v2_{i}", MESH_SPHERE, lumpur_m,
                                 (x, y, 0.16), scale=(r, r * 0.85, r * 0.5)))
for i, (x, y, rz, rx) in enumerate(((-8.3, 17.6, 0.5, 0.45),
                                    (-8.1, 18.5, -0.7, -0.35),
                                    (-8.45, 18.1, 1.1, 0.6))):
    longsor_objs.append(make_obj(f"aspal_longsor_{i}", MESH_CUBE, aspal_m,
                                 (x, y, 0.48), (rx, 0.1, rz),
                                 (0.48, 0.36, 0.04)))
for o in longsor_objs:
    hide_key(o, 845, True)
    hide_key(o, 846, False)
    x0, y0, z0 = o.location
    o.location = (x0 + 0.55, y0, z0 + 0.16)
    o.keyframe_insert("location", frame=868)
    o.location = (x0, y0, z0)
    o.keyframe_insert("location", frame=892)
    o.location = (x0 + 0.55, y0, z0 + 0.16)
    o.keyframe_insert("location", frame=1395)
    o.location = (x0, y0, z0)
    o.keyframe_insert("location", frame=1419)
print("LONGSOR V3 SELESAI", flush=True)

# ------------------------------------------------------------------
# HUJAN beat 3: langit gelap + garis hujan + riak
# ------------------------------------------------------------------
wbg = scene.world.node_tree.nodes["Background"].inputs["Strength"]
sun = bpy.data.objects["Matahari_Hangat"]
base_strength = wbg.default_value
base_sun = sun.data.energy
# Node HueSaturation HDRI: saat hujan saturasi + value diturunkan keras
# supaya langit benar-benar gelap kelabu, bukan biru senja (catatan r1).
_hue_node = next((n for n in scene.world.node_tree.nodes
                  if n.bl_idname == "ShaderNodeHueSaturation"), None)
base_sat = _hue_node.inputs["Saturation"].default_value if _hue_node else 1.0
base_val = _hue_node.inputs["Value"].default_value if _hue_node else 1.0


def sky_key(f, strength, sun_energy, sat=None, val=None):
    wbg.default_value = strength
    wbg.keyframe_insert("default_value", frame=f)
    sun.data.energy = sun_energy
    sun.data.keyframe_insert("energy", frame=f)
    hujan = sat is not None
    FILL.energy = 0.22 if hujan else 0.9
    FILL.keyframe_insert("energy", frame=f)
    SAT_NODE.inputs["Saturation"].default_value = 1.0 if hujan else 1.15
    SAT_NODE.inputs["Saturation"].keyframe_insert("default_value", frame=f)
    if _hue_node is not None:
        _hue_node.inputs["Saturation"].default_value = base_sat if sat is None else sat
        _hue_node.inputs["Saturation"].keyframe_insert("default_value", frame=f)
        _hue_node.inputs["Value"].default_value = base_val if val is None else val
        _hue_node.inputs["Value"].keyframe_insert("default_value", frame=f)


sky_key(max(0, S3S - 12), base_strength, base_sun)
sky_key(S3S + 8, base_strength * 0.13, base_sun * 0.11, sat=0.32, val=0.52)
sky_key(S3E - 8, base_strength * 0.13, base_sun * 0.11, sat=0.32, val=0.52)
sky_key(min(TOTAL - 1, S3E + 12), base_strength, base_sun)

hujan_m = flat_mat("hujan_v2", (0.78, 0.85, 0.92), 0.35, alpha=0.68)
for i in range(720):
    x = random.uniform(-13.5, 5.5)
    y = random.uniform(-8.5, 20.5)
    o = make_obj(f"hujan_v2_{i:03d}", MESH_CYL, hujan_m,
                 (x, y, 6.5), (-0.34, 0.10, 0), (0.0085, 0.0085, 0.30))
    start = S3S + (i % 13)
    o.location = (x + 0.85, y, 6.5)
    o.keyframe_insert("location", frame=start)
    o.location = (x, y, 0.0)
    o.keyframe_insert("location", frame=start + 13)
    for idx in (0, 2):
        fc = find_fcurve(o.animation_data.action, "location", idx)
        mod = fc.modifiers.new(type='CYCLES')
        mod.mode_before = 'REPEAT'
        mod.mode_after = 'REPEAT'
    hide_key(o, S3S - 1, True)
    hide_key(o, S3S, False)
    hide_key(o, S3E, False)
    hide_key(o, S3E + 1, True)

RIPPLE_N = 76
RIPPLE_CYCLE = 12
for i in range(RIPPLE_N):
    if i % 3 == 2:  # riak juga di jalan basah, bukan hanya saluran
        rx = random.uniform(-1.2, 2.4)
        ry = random.uniform(-8.0, 18.0)
    else:
        rx = random.uniform(-10.7, -9.3)
        ry = random.uniform(-6.0, 20.0)
    rm = flat_mat(f"riak_v2_{i:02d}", (0.88, 0.94, 1.0), 0.25, alpha=0.0)
    ro = make_obj(f"riak_v2_{i:02d}", MESH_TORUS, rm, (rx, ry, 0.07),
                  scale=(1.0, 1.0, 0.2))
    rstart = S3S + (i * 13) % 90
    ralpha = rm.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
    ro.scale = (1.0, 1.0, 0.2)
    ro.keyframe_insert("scale", frame=rstart)
    ralpha.default_value = 0.78
    ralpha.keyframe_insert("default_value", frame=rstart)
    ro.scale = (3.4, 3.4, 0.2)
    ro.keyframe_insert("scale", frame=rstart + RIPPLE_CYCLE)
    ralpha.default_value = 0.0
    ralpha.keyframe_insert("default_value", frame=rstart + RIPPLE_CYCLE)
    for fc in action_fcurves(ro.animation_data.action):
        if fc.data_path == "scale":
            mod = fc.modifiers.new(type='CYCLES')
            mod.mode_before = 'REPEAT'
            mod.mode_after = 'REPEAT'
    for fc in action_fcurves(rm.node_tree.animation_data.action):
        mod = fc.modifiers.new(type='CYCLES')
        mod.mode_before = 'REPEAT'
        mod.mode_after = 'REPEAT'
    hide_key(ro, S3S - 1, True)
    hide_key(ro, S3S, False)
    hide_key(ro, S3E, False)
    hide_key(ro, S3E + 1, True)
# Cipratan hujan di saluran + jalan: titik air kecil memantul berdenyut.
ciprat_m = flat_mat("cipratan_hujan", (0.82, 0.90, 0.98), 0.2, alpha=0.45)
for i in range(100):
    if i % 2:
        cx, cy = random.uniform(-10.7, -9.3), random.uniform(-6.0, 20.0)
    else:
        cx, cy = random.uniform(-1.2, 2.4), random.uniform(-8.0, 18.0)
    co = make_obj(f"ciprat_{i:03d}", MESH_SPHERE, ciprat_m,
                  (cx, cy, 0.10), scale=(0.035, 0.035, 0.02))
    cstart = S3S + (i * 7) % 60
    co.location = (cx, cy, 0.08)
    co.scale = (0.02, 0.02, 0.012)
    co.keyframe_insert("location", frame=cstart)
    co.keyframe_insert("scale", frame=cstart)
    co.location = (cx + random.uniform(-0.05, 0.05), cy, 0.22)
    co.scale = (0.030, 0.030, 0.045)
    co.keyframe_insert("location", frame=cstart + 6)
    co.keyframe_insert("scale", frame=cstart + 6)
    co.location = (cx, cy, 0.08)
    co.scale = (0.02, 0.02, 0.012)
    co.keyframe_insert("location", frame=cstart + 12)
    co.keyframe_insert("scale", frame=cstart + 12)
    for fc in action_fcurves(co.animation_data.action):
        mod = fc.modifiers.new(type='CYCLES')
        mod.mode_before = 'REPEAT'
        mod.mode_after = 'REPEAT'
    hide_key(co, S3S - 1, True)
    hide_key(co, S3S, False)
    hide_key(co, S3E, False)
    hide_key(co, S3E + 1, True)

# Overlay jalan basah mengkilap sepanjang jalan selama beat hujan.
basah_hujan = make_obj("jalan_basah_hujan", MESH_PLANE, basah_m,
                       (0.6, 3.0, 0.092), scale=(1.75, 14.0, 0.004))
hide_key(basah_hujan, S3S - 1, True)
hide_key(basah_hujan, S3S, False)
hide_key(basah_hujan, S3E, False)
hide_key(basah_hujan, S3E + 1, True)
print("HUJAN V3 SELESAI", flush=True)

# ------------------------------------------------------------------
# BUMBU KEHIDUPAN RONDE 2 — daun jatuh, burung, asap warung, ayam,
# debu angin, kilau air. Semua bergerak; bangunan/infrastruktur diam.
# ------------------------------------------------------------------
def _cycles(obj, paths=("location", "rotation_euler", "scale")):
    if obj.animation_data and obj.animation_data.action:
        for fc in action_fcurves(obj.animation_data.action):
            if fc.data_path in paths:
                mod = fc.modifiers.new(type='CYCLES')
                mod.mode_before = 'REPEAT'
                mod.mode_after = 'REPEAT'


# 1) Daun beringin jatuh sesekali dari kanopi, berputar + melayang.
daun_jatuh_mats = [flat_mat("daun_jatuh_hijau", (0.25, 0.55, 0.12), 0.9),
                   flat_mat("daun_jatuh_kuning", (0.75, 0.62, 0.15), 0.9)]
for i in range(36):
    x0 = random.uniform(-8.0, 0.5)
    y0 = random.uniform(-6.0, 2.0)
    z0 = random.uniform(4.2, 6.2)
    o = make_obj(f"daun_jatuh_{i:02d}", MESH_SPHERE,
                 daun_jatuh_mats[i % 2], (x0, y0, z0),
                 scale=(0.055, 0.032, 0.008))
    start = (i * 37) % 240
    for k in range(5):
        f = start + k * 18
        o.location = (x0 + math.sin(k * 1.7 + i) * 0.45 + k * 0.16,
                      y0 + k * 0.10, z0 - k * (z0 - 0.12) / 4)
        o.rotation_euler = (k * 1.3 + i, k * 0.7, k * 1.9)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
    _cycles(o)

# 2) Burung melintas di langit (berteduh saat hujan beat 3).
burung_m = flat_mat("burung_latar", (0.08, 0.09, 0.12), 0.9)
for i in range(5):
    yb = -16.0 + i * 2.6
    zb = 8.2 + (i % 3) * 0.9
    start = (i * 173) % 500
    parts = []
    body = make_obj(f"burung_{i}_badan", MESH_SPHERE, burung_m,
                    (-14, yb, zb), scale=(0.24, 0.08, 0.07))
    parts.append((body, (0, 0, 0)))
    for side, sgn in (("kiri", -1), ("kanan", 1)):
        wing = make_obj(f"burung_{i}_sayap_{side}", MESH_CUBE, burung_m,
                        (-14, yb + sgn * 0.24, zb + 0.04),
                        scale=(0.11, 0.24, 0.014))
        parts.append((wing, (0, sgn * 0.24, 0.04)))
    for obj, (ox, oy, oz) in parts:
        for f, x in ((start, -14.0), (start + 240, 11.0)):
            obj.location = (x + ox, yb + oy, zb + oz + math.sin(f / 31.0 + i) * 0.18)
            obj.keyframe_insert("location", frame=f)
        _cycles(obj, paths=("location",))
        hide_key(obj, S3S - 1, False)
        hide_key(obj, S3S, True)
        hide_key(obj, S3E, True)
        hide_key(obj, S3E + 1, False)
    # kepakan sayap cepat
    for wing, _off in parts[1:]:
        for k in range(9):
            wing.rotation_euler = (0.75 if k % 2 else -0.55, 0, 0)
            wing.keyframe_insert("rotation_euler", frame=start + k * 6)
        _cycles(wing, paths=("rotation_euler",))

# 3) Asap tipis dapur warung naik + membesar + hanyut angin.
asap_m = flat_mat("asap_warung", (0.88, 0.90, 0.92), 1.0, alpha=0.26)
for i in range(14):
    o = make_obj(f"asap_warung_{i:02d}", MESH_SPHERE, asap_m,
                 (6.6, -3.8, 3.45), scale=(0.18, 0.18, 0.14))
    start = (i * 29) % 120
    for k in range(4):
        f = start + k * 32
        o.location = (6.6 + k * 0.34, -3.8 + k * 0.10, 3.45 + k * 0.62)
        sc = 0.18 + k * 0.15
        o.scale = (sc, sc, sc * 0.78)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("scale", frame=f)
    _cycles(o)

# 4) Ayam latar dekat warung/rumput: jalan kecil + mematuk bergantian.
ayam_mats = [flat_mat("ayam_putih", (0.92, 0.90, 0.84), 0.9),
             flat_mat("ayam_coklat", (0.55, 0.34, 0.16), 0.9)]
paruh_m = flat_mat("paruh_ayam", (0.95, 0.55, 0.08), 0.8)
kaki_m = flat_mat("kaki_ayam", (0.75, 0.55, 0.20), 0.9)
ayam_paths = [
    [(4.6, -6.9), (4.0, -6.4), (4.5, -5.9), (5.1, -6.5)],
    [(5.6, -7.4), (5.0, -6.9), (5.5, -6.3), (6.0, -7.0)],
    [(3.8, -7.5), (4.4, -7.0), (3.9, -6.5), (3.3, -7.1)],
    [(6.1, -6.2), (5.5, -5.7), (6.0, -5.2), (6.5, -5.8)],
]
for i, path in enumerate(ayam_paths):
    mat = ayam_mats[i % 2]
    # (nama, mesh, mat, offset lokal, skala, rotasi)
    spec = [
        ("badan", MESH_SPHERE, mat, (0, 0, 0.20), (0.115, 0.155, 0.10), (0, 0, 0)),
        ("kepala", MESH_SPHERE, mat, (0, -0.16, 0.33), (0.065, 0.065, 0.065), (0, 0, 0)),
        ("paruh", MESH_CYL, paruh_m, (0, -0.24, 0.32), (0.024, 0.024, 0.05),
         (math.radians(90), 0, 0)),
        ("ekor", MESH_CUBE, mat, (0, 0.17, 0.31), (0.035, 0.11, 0.13),
         (-0.7, 0, 0)),
        ("kaki_kiri", MESH_CYL, kaki_m, (-0.05, 0, 0.07), (0.013, 0.013, 0.07), (0, 0, 0)),
        ("kaki_kanan", MESH_CYL, kaki_m, (0.05, 0, 0.07), (0.013, 0.013, 0.07), (0, 0, 0)),
    ]
    start = (i * 61) % 160
    for nm, mesh, m, (ox, oy, oz), sc, rot in spec:
        o = make_obj(f"ayam_{i}_{nm}", mesh, m,
                     (path[0][0] + ox, path[0][1] + oy, oz), rot, sc)
        for k in range(9):
            px, py = path[k % len(path)]
            dip = -0.09 if (nm in ("kepala", "paruh") and k % 2 == 1) else 0.0
            bob = 0.025 if k % 2 else 0.0
            o.location = (px + ox, py + oy, oz + dip + bob)
            o.keyframe_insert("location", frame=start + k * 24)
        _cycles(o, paths=("location",))

# 5) Debu/angin ringan melintas rendah (diganti hujan saat beat 3).
debu_m = flat_mat("debu_angin", (0.95, 0.92, 0.80), 1.0, alpha=0.30)
for i in range(42):
    y0 = random.uniform(-8.5, 6.0)
    z0 = random.uniform(0.3, 1.5)
    o = make_obj(f"debu_angin_{i:02d}", MESH_SPHERE, debu_m,
                 (-7, y0, z0), scale=(0.035, 0.02, 0.02))
    start = (i * 23) % 90
    o.location = (-7.0, y0, z0)
    o.keyframe_insert("location", frame=start)
    o.location = (5.0, y0 + 0.7, z0 + 0.25)
    o.keyframe_insert("location", frame=start + 66)
    _cycles(o, paths=("location",))
    hide_key(o, S3S - 1, False)
    hide_key(o, S3S, True)
    hide_key(o, S3E, True)
    hide_key(o, S3E + 1, False)

# 6) Kilau/cipratan kecil air saluran di luar hujan (air terasa mengalir).
kilau_m = flat_mat("kilau_saluran", (0.90, 0.96, 1.0), 0.15, alpha=0.55)
for i in range(28):
    kx = random.uniform(-10.6, -9.4)
    ky = random.uniform(-7.0, 19.0)
    o = make_obj(f"kilau_air_{i:02d}", MESH_SPHERE, kilau_m,
                 (kx, ky, 0.09), scale=(0.10, 0.045, 0.012))
    start = (i * 17) % 72
    for k in range(4):
        o.location = (kx, ky - k * 0.55, 0.09)
        sc = 0.07 + 0.05 * (k % 2)
        o.scale = (sc, sc * 0.45, 0.012)
        o.keyframe_insert("location", frame=start + k * 18)
        o.keyframe_insert("scale", frame=start + k * 18)
    _cycles(o)
print("BUMBU KEHIDUPAN SELESAI", flush=True)

print("ANIMASI V3 LENGKAP — MODE:", MODE, flush=True)

# ------------------------------------------------------------------
# MODE JALAN
# ------------------------------------------------------------------
if MODE == "stills":
    os.makedirs(STILLS_DIR, exist_ok=True)
    only = argv[1].split(",") if len(argv) > 1 else None
    for name, a, b, sf in SHOTS:
        if only and not any(o in name for o in only):
            continue
        t0 = time.time()
        scene.frame_set(sf)
        scene.render.filepath = STILLS_DIR + name + ".png"
        bpy.ops.render.render(write_still=True)
        print(f"STILL {name} frame {sf}: {time.time() - t0:.1f}s", flush=True)
    print("STILLS V3 DONE", flush=True)

elif MODE == "frame":
    f = ARG_FRAME if ARG_FRAME is not None else 0
    os.makedirs(STILLS_DIR, exist_ok=True)
    scene.frame_set(f)
    scene.render.filepath = STILLS_DIR + f"frame_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} DONE", flush=True)

elif MODE == "render-range":
    # GitHub Actions: render-range <start> <end-inklusif>
    r_start, r_end = int(argv[1]), int(argv[2])
    os.makedirs(FRAMES_DIR, exist_ok=True)
    t_start = time.time()
    for f in range(r_start, r_end + 1):
        out = f"{FRAMES_DIR}f_{f:04d}.png"
        if os.path.exists(out):
            continue
        t0 = time.time()
        scene.frame_set(f)
        scene.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print(f"FRAME {f} {time.time() - t0:.1f}s", flush=True)
    print(f"RENDER-RANGE {r_start}-{r_end} DONE "
          f"elapsed={(time.time() - t_start) / 60:.1f}m", flush=True)

elif MODE == "render":
    os.makedirs(FRAMES_DIR, exist_ok=True)
    t_start = time.time()
    done = 0
    for f in range(0, TOTAL):
        out = f"{FRAMES_DIR}f_{f:04d}.png"
        if os.path.exists(out):
            continue
        scene.frame_set(f)
        scene.render.filepath = out
        bpy.ops.render.render(write_still=True)
        done += 1
        if done % 10 == 0:
            print(f"RENDER V3 f={f} done={done} "
                  f"elapsed={(time.time() - t_start) / 60:.1f}m", flush=True)
    print(f"RENDER V3 DONE total={done}", flush=True)

else:
    print("MODE TIDAK DIKENAL:", MODE, flush=True)
