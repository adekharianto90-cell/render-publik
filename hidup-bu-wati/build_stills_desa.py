#!/usr/bin/env python3
"""Hidup Bu Wati — still LANGSUNG casting dari dunia desa-tetap asli.
Perintah pengguna 16 Des 09:50-09:51 WIB: pohon jangan beda dari desa
tetap; still langsung dari desa tetap, objek kurang langsung ditambahkan.
Membuka desa_realistis.blend (TIDAK disimpan ulang/diubah), menambahkan
objek yang belum ada di salinan kerja ini: interior kamar+dapur di
rumah_03, layar HP/TV UI generik, angkot di jalan utama, TV+bangku di
warung Bu Yati, lampu malam, pose takut. Lokasi/pohon/rumah/jalan/
sawah/pasar/balai semuanya asli desa-tetap.
Jalankan: blender -b --factory-startup -noaudio --python build_stills_desa.py -- [shot...]
"""
import math, os, sys
import bpy
from mathutils import Vector

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/workspace/desa-tetap"))
from karakter_realistis import pose_penduduk, aim, lengan, reset_pose

bpy.ops.wm.open_mainfile(
    filepath=os.path.expanduser("~/workspace/desa-tetap/desa_realistis.blend"))
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 8
scene.cycles.use_denoising = True
scene.cycles.device = "CPU"
scene.render.resolution_x, scene.render.resolution_y = 540, 960
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"
scene.view_settings.exposure = 0.0
WORLD_SIANG = scene.world
world_malam = bpy.data.worlds.new("MalamWati"); world_malam.use_nodes = True
world_malam.node_tree.nodes["Background"].inputs[0].default_value = (0.012, 0.018, 0.045, 1)
world_malam.node_tree.nodes["Background"].inputs[1].default_value = 1.2
SUN = bpy.data.objects.get("Matahari_Hangat")

wati = bpy.data.objects["wati_rig"]
lurah = bpy.data.objects["lurah_rig"]
for _rig in (wati, lurah):
    for _c in list(_rig.constraints):
        _rig.constraints.remove(_c)
TOPI = [o for o in bpy.data.objects if o.name.startswith("wati_topi")]
PENDUDUK_LAIN = ("agus_", "budi_", "darto_", "haji_", "joko_", "lastri_",
                 "rahmat_", "rina_", "sari_", "slamet_", "yati_")

# ---------- material + builder objek tambahan ----------
def mat(nama, rgb, rough=0.85, emit=None, emit_str=1.0):
    m = bpy.data.materials.new("wati_" + nama); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_str
    return m

M = {
 "lantai": mat("lantai", (0.23, 0.16, 0.11)), "dinding": mat("dinding", (0.42, 0.38, 0.44)),
 "dinding2": mat("dinding2", (0.36, 0.33, 0.42)), "kayu": mat("kayu", (0.30, 0.19, 0.10)),
 "kasur": mat("kasur", (0.55, 0.58, 0.66)), "selimut": mat("selimut", (0.16, 0.28, 0.55)),
 "bantal": mat("bantal", (0.85, 0.85, 0.88)), "hitam": mat("hitam", (0.02, 0.02, 0.03), 0.4),
 "putih": mat("putih", (0.9, 0.9, 0.9)), "merah": mat("merah", (0.55, 0.08, 0.06)),
 "hijau": mat("hijau", (0.10, 0.35, 0.12)), "tembok": mat("tembok", (0.72, 0.66, 0.55)),
 "biru": mat("biru", (0.08, 0.25, 0.65), 0.35), "kuning": mat("kuning", (0.85, 0.62, 0.10)),
 "logam": mat("logam", (0.45, 0.47, 0.50), 0.35), "kaca": mat("kaca", (0.10, 0.16, 0.24), 0.15),
 "lampu": mat("lampu", (1, 0.85, 0.55), emit=(1, 0.78, 0.45), emit_str=6),
 "bulan": mat("bulan", (0.55, 0.65, 0.9), emit=(0.45, 0.55, 0.95), emit_str=1.1),
}

GRUP = {}   # nama grup -> [objek tambahan]
def _reg(grup, o):
    GRUP.setdefault(grup, []).append(o); return o

def box(grup, nama, loc, dim, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0))
    o = bpy.context.object; o.name = "tambah_" + nama; o.dimensions = dim
    bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = rot
    if material: o.data.materials.append(material)
    return _reg(grup, o)

def cyl(grup, nama, loc, r, depth, material, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.object; o.name = "tambah_" + nama
    if material: o.data.materials.append(material)
    return _reg(grup, o)

def bola(grup, nama, loc, skala, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc)
    o = bpy.context.object; o.name = "tambah_" + nama; o.scale = skala
    for p in o.data.polygons: p.use_smooth = True
    if material: o.data.materials.append(material)
    return _reg(grup, o)

def lampu(grup, loc, warna, energi):
    ld = bpy.data.lights.new("LampuWati", "POINT"); ld.energy = energi; ld.color = warna
    o = bpy.data.objects.new("tambah_lampu", ld); o.location = loc
    scene.collection.objects.link(o); return _reg(grup, o)

def layar_tex(nama_file):
    path = os.path.join(BASE, "ui", nama_file)
    img = bpy.data.images.get(nama_file) or bpy.data.images.load(path)
    m = bpy.data.materials.new("layar_" + nama_file); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.15
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m

def bidang_layar(grup, nama, loc, w, h, texfile, rot):
    bpy.ops.mesh.primitive_plane_add(location=(0, 0, 0))
    o = bpy.context.object; o.name = "tambah_" + nama; o.dimensions = (w, h, 0)
    bpy.ops.object.transform_apply(scale=True)
    o.location = loc; o.rotation_euler = rot
    o.data.materials.append(layar_tex(texfile))
    return _reg(grup, o)

# ---------- interior rumah_03 (7.5,-12) — objek kurang ditambahkan ----------
# Kamar+dapur satu ruang di dalam footprint rumah_03; dinding rumah asli
# disembunyikan hanya pada shot interior/jendela (atap asli tetap).
RX, RY = 7.5, -12.0
box("interior", "lantai", (RX, RY, 0.01), (4.6, 3.6, 0.04), M["lantai"])
box("interior", "dinding_timur", (RX + 2.3, RY, 1.3), (0.12, 3.6, 2.6), M["dinding"])
box("interior", "dinding_utara", (RX, RY + 1.8, 1.3), (4.6, 0.12, 2.6), M["dinding2"])
box("interior", "dinding_selatan", (RX, RY - 1.8, 1.3), (4.6, 0.12, 2.6), M["dinding2"])
# dinding barat dengan lubang jendela dapur (y -13.3..-12.3, z 0.9..2.0)
box("interior", "dinding_barat_a", (RX - 2.3, RY + 1.05, 1.3), (0.12, 1.5, 2.6), M["dinding"])
box("interior", "dinding_barat_b", (RX - 2.3, RY - 1.55, 1.3), (0.12, 0.5, 2.6), M["dinding"])
box("interior", "dinding_barat_c", (RX - 2.3, RY - 0.8, 0.45), (0.12, 1.0, 0.9), M["dinding"])
box("interior", "dinding_barat_d", (RX - 2.3, RY - 0.8, 2.3), (0.12, 1.0, 0.6), M["dinding"])
for fy in (-1.32, -0.28):
    box("interior", "bingkai_jendela", (RX - 2.3, RY + fy, 1.45), (0.16, 0.08, 1.18), M["kayu"])
box("interior", "bingkai_jendela_t", (RX - 2.3, RY - 0.8, 2.02), (0.16, 1.12, 0.08), M["kayu"])
box("interior", "bingkai_jendela_b", (RX - 2.3, RY - 0.8, 0.88), (0.16, 1.12, 0.08), M["kayu"])
box("interior", "jeruji_jendela", (RX - 2.3, RY - 0.8, 1.45), (0.06, 0.05, 1.1), M["kayu"])
# ranjang sisi timur-utara
box("interior", "ranjang", (RX + 1.45, RY + 0.75, 0.0625), (1.5, 2.1, 0.125), M["kayu"])
box("interior", "kasur", (RX + 1.45, RY + 0.75, 0.205), (1.4, 2.0, 0.16), M["kasur"])
box("interior", "bantal", (RX + 1.45, RY + 1.5, 0.32), (0.85, 0.45, 0.08), M["bantal"])
box("interior", "selimut", (RX + 1.45, RY + 0.35, 0.305), (1.42, 1.2, 0.04), M["selimut"])
box("interior", "kepala_ranjang", (RX + 1.45, RY + 1.82, 0.60), (1.5, 0.08, 1.0), M["kayu"])
box("interior", "meja_kecil", (RX + 0.35, RY + 1.45, 0.30), (0.55, 0.45, 0.6), M["kayu"])
cyl("interior", "lampu_tidur", (RX + 0.35, RY + 1.45, 0.76), 0.09, 0.20, M["lampu"])
box("interior", "poster1", (RX + 2.22, RY - 0.2, 1.8), (0.04, 0.7, 0.95), M["kuning"])
box("interior", "lemari", (RX - 1.75, RY + 1.35, 0.95), (0.95, 0.55, 1.9), M["kayu"])
# dapur sisi selatan: meja makan dekat jendela + kompor timur
box("interior", "meja_makan", (RX - 1.45, RY - 0.85, 0.55), (1.4, 0.9, 0.08), M["kayu"])
for sx, sy in ((-0.6, -0.36), (0.6, -0.36), (-0.6, 0.36), (0.6, 0.36)):
    box("interior", "kaki_meja", (RX - 1.45 + sx, RY - 0.85 + sy, 0.255), (0.07, 0.07, 0.51), M["kayu"])
cyl("interior", "mangkuk", (RX - 1.55, RY - 0.95, 0.635), 0.13, 0.09, M["putih"])
bola("interior", "nasi", (RX - 1.55, RY - 0.95, 0.675), (0.11, 0.11, 0.05), M["putih"])
box("interior", "kursi", (RX - 0.35, RY - 0.85, 0.295), (0.46, 0.48, 0.06), M["kayu"])
for sx, sy in ((-0.18, -0.19), (0.18, -0.19), (-0.18, 0.19), (0.18, 0.19)):
    box("interior", "kaki_kursi", (RX - 0.35 + sx, RY - 0.85 + sy, 0.1325), (0.05, 0.05, 0.265), M["kayu"])
box("interior", "sandaran_kursi", (RX - 0.10, RY - 0.85, 0.60), (0.05, 0.48, 0.55), M["kayu"])
box("interior", "meja_dapur", (RX + 1.55, RY - 1.35, 0.45), (1.5, 0.8, 0.9), M["tembok"])
box("interior", "kompor", (RX + 1.3, RY - 1.35, 0.95), (0.7, 0.6, 0.12), M["hitam"])
cyl("interior", "panci", (RX + 1.3, RY - 1.35, 1.18), 0.21, 0.30, M["logam"])
cyl("interior", "tutup_panci", (RX + 1.3, RY - 1.35, 1.35), 0.22, 0.04, M["logam"])
for i, jm in enumerate([M["merah"], M["kuning"], M["hijau"]]):
    cyl("interior", f"toples{i}", (RX + 1.95, RY - 1.6 + i * 0.28, 1.08), 0.09, 0.34, jm)
lampu("interior", (RX + 0.35, RY + 1.1, 1.0), (1, 0.75, 0.45), 40)
lampu("interior", (RX - 0.6, RY - 0.6, 2.35), (1, 0.82, 0.55), 70)
bola("interior", "bohlam", (RX - 0.6, RY - 0.6, 2.48), (0.07, 0.07, 0.09), M["lampu"])

# ---------- angkot di jalan utama (belum ada di desa — ditambahkan) ----------
AX, AY = 1.25, -17.5   # tepi timur jalan utama, menghadap utara
box("angkot", "badan", (AX, AY, 0.95), (1.55, 3.4, 1.35), M["kuning"])
box("angkot", "kabin", (AX, AY - 0.2, 1.82), (1.45, 2.9, 0.55), M["kuning"])
box("angkot", "kaca_samping", (AX + 0.74, AY - 0.2, 1.82), (0.04, 2.7, 0.45), M["kaca"])
box("angkot", "kaca_samping_kiri", (AX - 0.74, AY - 0.2, 1.82), (0.04, 2.7, 0.45), M["kaca"])
box("angkot", "kaca_depan", (AX, AY + 1.72, 1.55), (1.35, 0.04, 0.8), M["kaca"])
# Pintu geser penumpang KEDUA sisi (koreksi pengguna 16 Des 11:46 WIB
# "Tambahkan pintu pada bus" — pintu lama hitam di x=AX+0.74 tertanam di
# dalam bodi (permukaan bodi AX+0.775) sehingga tidak terlihat sama sekali).
# Sekarang panel kuning menonjol keluar bodi: rangka tepi hitam, jendela
# kaca di separuh atas, garis biru menyambung garis bodi, gagang, rel
# geser horizontal + roller, pijakan bawah. Pusat pintu AY-0.15 agar
# terlihat utuh di shot 12 (Bu Wati berjalan di AY-1.1, tidak tertutup).
for sisi, sx in (("kanan", 1), ("kiri", -1)):
    px = AX + sx * 0.795            # permukaan panel di luar bodi (0.775)
    py = AY - 0.15
    # rangka tepi hitam (sedikit lebih besar, di belakang panel)
    box("angkot", f"pintu_rangka_{sisi}", (AX + sx * 0.785, py, 1.175),
        (0.04, 0.98, 1.72), M["hitam"])
    # panel pintu kuning menyatu warna bodi
    box("angkot", f"pintu_panel_{sisi}", (px, py, 1.175),
        (0.045, 0.90, 1.64), M["kuning"])
    # jendela pintu separuh atas + bingkai
    box("angkot", f"pintu_jendela_bingkai_{sisi}", (AX + sx * 0.82, py, 1.70),
        (0.03, 0.74, 0.62), M["hitam"])
    box("angkot", f"pintu_jendela_{sisi}", (AX + sx * 0.832, py, 1.70),
        (0.025, 0.66, 0.54), M["kaca"])
    # garis biru menyambung garis bodi melintasi pintu
    box("angkot", f"pintu_garis_{sisi}", (AX + sx * 0.825, py, 0.62),
        (0.03, 0.90, 0.16), M["biru"])
    # gagang pintu (horizontal, dekat tepi depan/utara pintu)
    box("angkot", f"pintu_gagang_{sisi}", (AX + sx * 0.845, py + 0.32, 1.22),
        (0.04, 0.22, 0.045), M["hitam"])
    box("angkot", f"pintu_gagang_kaki_{sisi}", (AX + sx * 0.828, py + 0.32, 1.22),
        (0.03, 0.05, 0.09), M["logam"])
    # rel geser horizontal dari pintu ke belakang (selatan) + roller
    box("angkot", f"pintu_rel_{sisi}", (AX + sx * 0.79, py - 0.85, 1.32),
        (0.035, 1.15, 0.05), M["hitam"])
    cyl("angkot", f"pintu_roller_{sisi}", (AX + sx * 0.815, py - 0.38, 1.32),
        0.045, 0.04, M["logam"], rot=(0, math.radians(90), 0))
    # pijakan bawah pintu
    box("angkot", f"pintu_pijakan_{sisi}", (AX + sx * 0.88, py, 0.30),
        (0.24, 0.85, 0.05), M["hitam"])
box("angkot", "garis", (AX + 0.79, AY, 0.62), (0.03, 3.42, 0.16), M["biru"])
for wy in (-1.15, 1.15):
    cyl("angkot", "roda", (AX + 0.78, AY + wy, 0.34), 0.34, 0.12, M["hitam"],
        rot=(0, math.radians(90), 0))
    cyl("angkot", "velg", (AX + 0.85, AY + wy, 0.34), 0.16, 0.03, M["logam"],
        rot=(0, math.radians(90), 0))
    cyl("angkot", "roda_kiri", (AX - 0.78, AY + wy, 0.34), 0.34, 0.12, M["hitam"],
        rot=(0, math.radians(90), 0))

# ---------- TV + bangku di warung Bu Yati (6.5,-4) — ditambahkan ----------
# TV di dinding barat warung menghadap jalan; bangku di depannya.
box("tvwarung", "tv_badan", (5.12, -4.0, 1.80), (0.09, 1.85, 1.10), M["hitam"])
TV_LAYAR = bidang_layar("tvwarung", "tv_layar", (5.06, -4.0, 1.80), 1.72, 0.98,
                        "ui_tv_katalog.png", rot=(math.radians(90), 0, math.radians(-90)))
box("tvwarung", "bangku", (3.85, -4.0, 0.285), (0.45, 2.2, 0.08), M["kayu"])
for sy in (-0.95, 0.95):
    box("tvwarung", "kaki_bangku", (3.85, -4.0 + sy, 0.1225), (0.4, 0.08, 0.245), M["kayu"])
box("tvwarung", "meja_kopi", (4.55, -5.60, 0.325), (0.7, 0.7, 0.07), M["kayu"])
cyl("tvwarung", "gelas_kopi", (4.55, -5.60, 0.415), 0.05, 0.11, M["putih"])
lampu("tvwarung", (4.6, -4.0, 2.45), (1, 0.8, 0.5), 60)
bola("tvwarung", "bohlam_warung", (4.6, -4.0, 2.58), (0.07, 0.07, 0.09), M["lampu"])
lampu("tvwarung", (4.7, -4.0, 1.80), (0.65, 0.72, 1), 30)  # cahaya TV

# lampu teras rumah ujung desa (rumah_06) untuk shot 15
lampu("teras06", (5.0, 30.0, 2.2), (1, 0.8, 0.5), 55)
bola("teras06", "bohlam_teras", (5.0, 30.0, 2.32), (0.07, 0.07, 0.09), M["lampu"])

# HP di tangan
HP = box("hp", "hp_tangan", (0, -60, 0), (0.075, 0.012, 0.155), M["hitam"])
HP_LAYAR = bidang_layar("hp", "hp_tangan_layar", (0, -60.008, 0), 0.066, 0.145,
                        "ui_analytics.png", rot=(math.radians(90), 0, 0))

def set_hp_tex(f):
    HP_LAYAR.data.materials.clear(); HP_LAYAR.data.materials.append(layar_tex(f))
def set_tv(f):
    TV_LAYAR.data.materials.clear(); TV_LAYAR.data.materials.append(layar_tex(f))

def hp_di_tangan(sisi="R", miring=-0.5, skala=1.7):
    bpy.context.view_layer.update()
    w = wati.matrix_world @ wati.pose.bones[f"wrist.{sisi}"].head
    fwd = Vector((math.sin(wati.rotation_euler.z), -math.cos(wati.rotation_euler.z), 0))
    HP.location = w + fwd * 0.17 + Vector((0, 0, 0.13))
    HP.scale = (skala,) * 3; HP_LAYAR.scale = (skala,) * 3
    HP.rotation_euler = (miring, 0, wati.rotation_euler.z)
    HP_LAYAR.location = HP.location + fwd * 0.010 + Vector((0, 0, 0.004))
    HP_LAYAR.rotation_euler = (math.radians(90) + miring, 0, wati.rotation_euler.z)
    HP.hide_render = HP_LAYAR.hide_render = False

def sembunyi_hp():
    HP.hide_render = HP_LAYAR.hide_render = True

# ---------- pose takut (sama seperti still sebelumnya) ----------
def pose_takut_mulut():
    reset_pose(wati)
    lengan(wati, "R", (0.55, -0.55, -0.45), (-0.55, -0.45, 0.95))
    lengan(wati, "L", (0.30, -0.35, -0.85), (0.18, -0.55, -0.55))
    aim(wati, "spine01", (0, 0.10, 1.0)); aim(wati, "head", (0, 0.16, 1.0))

def pose_pegang_kepala():
    reset_pose(wati)
    lengan(wati, "R", (0.80, -0.20, 0.18), (-0.92, -0.12, 0.62))
    lengan(wati, "L", (0.35, -0.45, -0.75), (0.15, -0.60, -0.45))
    aim(wati, "head", (0.12, -0.18, 1.0)); aim(wati, "spine01", (0, -0.10, 1.0))

def pose_membeku():
    reset_pose(wati)
    lengan(wati, "L", (0.16, -0.06, -1.0), (0.10, -0.14, -1.0))
    lengan(wati, "R", (0.16, -0.06, -1.0), (0.10, -0.14, -1.0))
    aim(wati, "head", (0, 0.10, 1.0))

# Duduk benar (koreksi pengguna 16 Des 11:17, karakter 1,44 m):
# paha horizontal, betis vertikal; rig z=-0.327 -> sandal menapak tanah
# (zmin 0,002), pantat/pakaian bawah z=0,325 -> permukaan duduk 0,325 m.
Z_DUDUK = -0.327
def _duduk_kaki():
    for s in ("L", "R"):
        aim(wati, f"upperleg01.{s}", (0.06 if s == "L" else -0.06, -1.0, 0.0))
        aim(wati, f"upperleg02.{s}", (0.06 if s == "L" else -0.06, -1.0, 0.0))
        aim(wati, f"lowerleg01.{s}", (0.03 if s == "L" else -0.03, 0.0, -1.0))
        aim(wati, f"lowerleg02.{s}", (0.03 if s == "L" else -0.03, 0.0, -1.0))

def pose_duduk_bangku():
    reset_pose(wati); _duduk_kaki()
    lengan(wati, "L", (0.28, -0.30, -0.90), (0.16, -0.55, -0.55))
    lengan(wati, "R", (0.28, -0.30, -0.90), (0.16, -0.55, -0.55))
    aim(wati, "spine01", (0, -0.14, 1.0)); aim(wati, "head", (0, -0.30, 1.0))

def pose_jalan():
    reset_pose(wati)
    aim(wati, "upperleg01.L", (0.05, -0.55, -0.85)); aim(wati, "upperleg02.L", (0.05, -0.55, -0.85))
    aim(wati, "lowerleg01.L", (0.03, -0.15, -1.0)); aim(wati, "lowerleg02.L", (0.03, -0.15, -1.0))
    aim(wati, "upperleg01.R", (-0.05, 0.42, -0.90)); aim(wati, "upperleg02.R", (-0.05, 0.42, -0.90))
    aim(wati, "lowerleg01.R", (-0.03, 0.55, -0.85)); aim(wati, "lowerleg02.R", (-0.03, 0.55, -0.85))
    lengan(wati, "L", (0.24, 0.38, -0.90), (0.14, 0.10, -0.95))
    lengan(wati, "R", (0.24, -0.42, -0.88), (0.14, -0.55, -0.70))
    aim(wati, "head", (0, -0.05, 1.0))

def pose_sarapan():
    reset_pose(wati); _duduk_kaki()
    lengan(wati, "R", (0.38, -0.65, -0.65), (-0.10, -0.55, 0.55))
    lengan(wati, "L", (0.32, -0.55, -0.75), (0.14, -0.70, -0.45))
    aim(wati, "head", (0, -0.22, 1.0))

POSE = {"tegak": lambda: pose_penduduk(wati, "tegak"),
        "silang": lambda: pose_penduduk(wati, "silang"),
        "takut": pose_takut_mulut, "kepala": pose_pegang_kepala,
        "beku": pose_membeku, "duduk": pose_duduk_bangku,
        "jalan": pose_jalan, "sarapan": pose_sarapan}

cam_data = bpy.data.cameras.new("KameraWati"); cam_data.lens = 42
cam = bpy.data.objects.new("KameraWati", cam_data); scene.collection.objects.link(cam)
scene.camera = cam

def kamera(pos, target, lens=42):
    cam.location = pos; cam_data.lens = lens
    arah = Vector(target) - Vector(pos)
    cam.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()

def tempatkan(x, y, z=0, rotz=0, topi=False, rotx=0):
    wati.location = (x, y, z)
    wati.rotation_euler = (rotx, 0, rotz)
    for o in TOPI: o.hide_render = not topi
    bpy.context.view_layer.update()

# ---------- visibilitas: cull jauh + grup tambahan + penduduk lain ----------
SELALU = ("tanah", "jalan", "gunung", "langit", "air_sawah", "pematang",
          "saluran", "sungai", "jembatan")
def atur_visibilitas(pusat, grup_tampil, radius=30.0, lurah_tampil=False,
                     sembunyi_rumah03=False):
    px, py = pusat
    tambahan = {id(o) for g in grup_tampil for o in GRUP.get(g, [])}
    semua_tambahan = {id(o) for objs in GRUP.values() for o in objs}
    for o in bpy.data.objects:
        if id(o) in semua_tambahan:
            o.hide_render = id(o) not in tambahan
            continue
        n = o.name
        if n.startswith(PENDUDUK_LAIN) or (n.startswith("lurah_") and not lurah_tampil):
            o.hide_render = True; continue
        if n.startswith(("wati_", "lurah_")):
            o.hide_render = False; continue
        if sembunyi_rumah03 and n.startswith(("rumah_03_dinding", "rumah_03_pintu",
                                              "rumah_03_jendela")):
            o.hide_render = True; continue
        if "gunung" in n:
            o.hide_render = False; continue
        if any(k in n for k in SELALU):
            dx, dy = o.location.x - px, o.location.y - py
            o.hide_render = (dx * dx + dy * dy) > (radius * 3) ** 2
            continue
        dx, dy = o.location.x - px, o.location.y - py
        o.hide_render = (dx * dx + dy * dy) > radius * radius
    for o in TOPI:
        pass  # topi diatur tempatkan()

def siang():
    scene.world = WORLD_SIANG
    if SUN: SUN.hide_render = False
    scene.view_settings.exposure = 0.0

def malam(exposure=0.35):
    scene.world = world_malam
    if SUN: SUN.hide_render = True
    scene.view_settings.exposure = exposure

# ---------- shot (casting lokasi asli desa-tetap) ----------
def kamar_setup():
    malam(); atur_visibilitas((RX, RY), ("interior", "hp"), radius=16,
                              sembunyi_rumah03=True)

def s_layar(tex):
    def f():
        kamar_setup()
        tempatkan(RX + 0.72, RY + 0.72, Z_DUDUK, rotz=math.radians(-38)); POSE["duduk"]()
        lengan(wati, "R", (0.45, -0.70, -0.35), (0.10, -0.85, 0.30))
        lengan(wati, "L", (0.45, -0.70, -0.35), (0.10, -0.85, 0.30))
        aim(wati, "head", (0, -0.30, 1.0))
        set_hp_tex(tex)
        # HP eksplisit di depan Wati, layar menghadap kamera barat-daya
        hp_pos = Vector((RX + 0.08, RY + 0.08, 1.02))
        HP.location = hp_pos; HP.scale = (2.6,) * 3
        HP.rotation_euler = (-0.18, 0, math.radians(-38))
        HP_LAYAR.location = hp_pos + Vector((-0.010, -0.013, 0.003))
        HP_LAYAR.scale = (2.6,) * 3
        HP_LAYAR.rotation_euler = (math.radians(90) - 0.18, 0, math.radians(-38))
        HP.hide_render = HP_LAYAR.hide_render = False
    return f
def s_layar_k():
    kamera((RX - 0.72, RY - 0.72, 1.14), (RX + 0.08, RY + 0.08, 1.02), 44)

def s03():
    kamar_setup()
    tempatkan(RX + 0.85, RY + 0.55, Z_DUDUK, rotz=math.radians(-52)); POSE["duduk"]()
    lengan(wati, "R", (0.50, -0.60, -0.40), (-0.78, -0.32, 0.85))
    lengan(wati, "L", (0.45, -0.65, -0.55), (0.20, -0.80, -0.10))
    aim(wati, "head", (0, -0.05, 1.0))
    set_hp_tex("ui_analytics.png"); hp_di_tangan("L", -0.35)
def s03k(): kamera((RX - 1.25, RY - 1.75, 1.32), (RX + 0.80, RY + 0.50, 0.75), 44)

def s06():
    kamar_setup(); sembunyi_hp()
    bpy.data.objects["rumah_03_atap"].hide_render = True
    tempatkan(RX + 1.45, RY + 0.30, 0.315, rotx=math.radians(-88)); POSE["beku"]()
def s06k(): kamera((RX - 1.35, RY - 1.25, 2.05), (RX + 1.45, RY + 0.85, 0.55), 38)

def s07():
    kamar_setup()
    tempatkan(RX - 0.15, RY + 0.25, 0, rotz=math.radians(18)); POSE["kepala"]()
    set_hp_tex("ui_video_tidur.png"); hp_di_tangan("L", -0.4)
def s07k(): kamera((RX - 0.95, RY - 1.30, 1.55), (RX - 0.05, RY + 0.3, 1.10), 46)

def s08():
    malam(); atur_visibilitas((RX, RY), ("interior",), radius=18,
                              sembunyi_rumah03=True)
    sembunyi_hp()
    tempatkan(RX - 0.30, RY - 0.85, Z_DUDUK, rotz=math.radians(-90)); POSE["sarapan"]()
def s08k(): kamera((RX - 3.55, RY - 1.22, 1.55), (RX - 0.55, RY - 0.82, 0.85), 46)

def s09():
    siang(); atur_visibilitas((11.5, 26), (), radius=30, lurah_tampil=True)
    sembunyi_hp()
    tempatkan(10.15, 24.55, 0, rotz=math.radians(-38)); POSE["takut"]()
    lurah.location = (10.95, 25.35, 0); lurah.rotation_euler = (0, 0, math.radians(48))
    pose_penduduk(lurah, "silang")
def s09k(): kamera((6.9, 20.9, 1.75), (10.7, 25.1, 1.02), 42)

def s10():
    siang(); atur_visibilitas((-4.5, -8), (), radius=30)
    sembunyi_hp()
    tempatkan(-3.55, -8.1, 0, rotz=math.radians(-72), topi=True); POSE["jalan"]()
def s10k(): kamera((-0.6, -12.8, 1.75), (-4.6, -7.6, 1.02), 42)

def s11():
    siang(); atur_visibilitas((-14, 2), (), radius=32)
    sembunyi_hp()
    tempatkan(-12.55, 1.6, 0.10, rotz=math.radians(-78), topi=True); POSE["jalan"]()
def s11k(): kamera((-9.3, -1.6, 1.75), (-13.2, 2.2, 0.92), 42)

def s12():
    siang(); atur_visibilitas((1.5, -17), ("angkot",), radius=30)
    sembunyi_hp()
    tempatkan(2.75, -18.6, 0, rotz=math.radians(24), topi=True); POSE["jalan"]()
def s12k(): kamera((5.1, -20.9, 1.85), (1.7, -17.2, 1.10), 40)

def s15():
    malam(); atur_visibilitas((6, 29), ("teras06", "hp"), radius=26)
    tempatkan(4.15, 27.75, 0, rotz=math.radians(-145)); POSE["beku"]()
    lengan(wati, "R", (0.40, -0.55, -0.70), (0.15, -0.75, -0.30))
    aim(wati, "head", (0, -0.35, 1.0))
    set_hp_tex("ui_profil_baru.png"); hp_di_tangan("R", -0.25)
def s15k(): kamera((0.9, 24.9, 1.65), (4.9, 28.6, 1.08), 44)

def s16():
    malam(); atur_visibilitas((4.5, -4), ("tvwarung",), radius=26)
    sembunyi_hp(); set_tv("ui_tv_katalog.png")
    tempatkan(3.92, -4.35, Z_DUDUK, rotz=math.radians(90)); POSE["duduk"]()
    aim(wati, "head", (0, 0.22, 1.0))
def s16k(): kamera((0.35, -7.9, 2.35), (4.65, -3.95, 1.12), 40)

def s17():
    malam(); atur_visibilitas((4.5, -4), ("tvwarung",), radius=20)
    sembunyi_hp(); set_tv("ui_tv_live.png")
    tempatkan(3.85, -6.4, 0, rotz=math.radians(90)); POSE["beku"]()  # luar bingkai
def s17k(): kamera((1.45, -4.0, 1.72), (5.1, -4.0, 1.72), 38)

def s18():
    malam(); atur_visibilitas((4.5, -4), ("tvwarung",), radius=26)
    sembunyi_hp(); set_tv("ui_tv_live.png")
    tempatkan(3.28, -4.0, 0, rotz=math.radians(90)); POSE["beku"]()
def s18k(): kamera((5.0, -4.95, 1.62), (3.28, -4.0, 0.78), 44)

SHOTS = [
 ("01_chat_ai", s_layar("ui_chat.png"), s_layar_k),
 ("02_grid_nol", s_layar("ui_grid0.png"), s_layar_k),
 ("03_bangun_kaget", s03, s03k),
 ("04_analytics_10jt", s_layar("ui_analytics.png"), s_layar_k),
 ("05_video_tidur_hp", s_layar("ui_video_tidur.png"), s_layar_k),
 ("06_tidur_kamar", s06, s06k), ("07_pegang_kepala", s07, s07k),
 ("08_dapur_jendela", s08, s08k), ("09_lapor_rt", s09, s09k),
 ("10_pasar", s10, s10k), ("11_sawah", s11, s11k),
 ("12_angkot", s12, s12k),
 ("13_tutup_saluran", s_layar("ui_tutup.png"), s_layar_k),
 ("14_profil_baru", s_layar("ui_profil_baru.png"), s_layar_k),
 ("15_rumah_ujung_desa", s15, s15k), ("16_warung_tv_katalog", s16, s16k),
 ("17_tv_live", s17, s17k), ("18_membeku_akhir", s18, s18k),
]

pilih = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if pilih == ["__aset__"]:
    # Aset tetap dunia desa (arahan pengguna 16 Des 11:47 WIB): simpan
    # SEMUA objek tambahan sebagai koleksi per grup di file terpisah
    # desa-tetap/aset_tambahan.blend. desa_realistis.blend TIDAK diubah;
    # objek dunia asli dibuang dari salinan ini, tekstur UI di-pack.
    for grup, objs in GRUP.items():
        kol = bpy.data.collections.new("aset_" + grup)
        scene.collection.children.link(kol)
        for o in objs:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            kol.objects.link(o)
    for o in list(bpy.data.objects):
        if not o.name.startswith("tambah_"):
            bpy.data.objects.remove(o, do_unlink=True)
    for kol in list(bpy.data.collections):
        if not kol.name.startswith("aset_"):
            bpy.data.collections.remove(kol)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True,
                                   do_recursive=True)
    bpy.ops.file.pack_all()
    tujuan = os.path.expanduser("~/workspace/desa-tetap/aset_tambahan.blend")
    bpy.ops.wm.save_as_mainfile(filepath=tujuan)
    print("ASET_TETAP", tujuan,
          {g: len(o) for g, o in GRUP.items()}, flush=True)
    sys.exit(0)
outdir = os.path.join(BASE, "stills-desa")
os.makedirs(outdir, exist_ok=True)
for nama, setup, kam in SHOTS:
    if pilih and nama not in pilih: continue
    setup(); kam()
    print("DBG", nama, "HP", tuple(round(v, 2) for v in HP.location),
          HP.hide_render, "layar", tuple(round(v, 2) for v in HP_LAYAR.location),
          HP_LAYAR.hide_render, "cam", tuple(round(v, 2) for v in cam.location),
          flush=True)
    scene.render.filepath = os.path.join(outdir, nama + ".png")
    print("RENDER", nama, flush=True)
    bpy.ops.render.render(write_still=True)
print("SELESAI")
