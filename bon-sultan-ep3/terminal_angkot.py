# -*- coding: utf-8 -*-
"""
TERMINAL ANGKOT KECIL INDONESIA - 3D chibi, video vertikal 720x1280
Blender 4.5 (Eevee). Prosedural penuh, tanpa file eksternal.

Contoh:
  blender -b -P terminal_angkot.py -- --mode siang --render hasil_siang.png
  blender -b -P terminal_angkot.py -- --mode malam --camera CAM_DIALOG --karakter --render dialog.png
  blender -b -P terminal_angkot.py -- --mode siang --anim frame_siang/
  blender -b -P terminal_angkot.py -- --mode siang --blend terminal.blend
"""
import bpy
import bmesh
import math
import random
import sys
from mathutils import Vector

FPS = 24
FRAME_END = 240          # 10 detik
R_RODA = 0.32            # jari-jari roda angkot (m)
JALUR_Y = -0.8           # garis tengah jalur manuver
random.seed(7)

# --------------------------------------------------------------------------
# Argumen
# --------------------------------------------------------------------------
def baca_argumen():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opsi = {"mode": "siang", "camera": "CAM_UTAMA", "render": None, "anim": None,
            "blend": None, "karakter": False, "frame": 112, "samples": 48}
    i = 0
    while i < len(a):
        k = a[i].lstrip("-")
        if k == "karakter":
            opsi[k] = True
            i += 1
            continue
        if k not in opsi or i + 1 >= len(a):
            raise SystemExit("Argumen tidak dikenal / kurang nilai: " + a[i])
        opsi[k] = int(a[i + 1]) if k in ("frame", "samples") else a[i + 1]
        i += 2
    if opsi["mode"] not in ("siang", "malam"):
        raise SystemExit("--mode harus siang atau malam")
    return opsi

# --------------------------------------------------------------------------
# Material
# --------------------------------------------------------------------------
MAT = {}

def srgb_ke_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

def mat(hexa, rough=0.65, metal=0.0, alpha=1.0, emisi=0.0, nama=None):
    kunci = nama or "M_%s_%d_%d_%d_%d" % (hexa, rough * 100, metal * 100, alpha * 100, emisi * 100)
    if kunci in MAT:
        return MAT[kunci]
    h = hexa.lstrip("#")
    rgb = [srgb_ke_linear(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
    m = bpy.data.materials.new(kunci)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = emisi
    if alpha < 1 and hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    MAT[kunci] = m
    return m

# Material yang menyala saat malam: (nama, warna, kekuatan emisi malam)
LAMPU = [("LAMPU_BOHLAM", "#FFE9A8", 9.0), ("LAMPU_JENDELA", "#FFD27A", 2.2),
         ("LAMPU_PAPAN", "#FFF6D8", 0.55), ("LAMPU_DEPAN", "#FFF3C4", 6.0),
         ("LAMPU_BELAKANG", "#E02A20", 3.0)]

def siapkan_lampu_material(malam):
    for nama, warna, e in LAMPU:
        if nama == "LAMPU_JENDELA" and not malam:
            mat("#8FB8CC", 0.25, nama=nama)
        else:
            mat(warna, 0.4, emisi=e if malam else 0.0, nama=nama)

# --------------------------------------------------------------------------
# Pembuat bentuk dasar (koordinat lokal terhadap parent)
# --------------------------------------------------------------------------
def pasang(obj, parent=None):
    bpy.context.scene.collection.objects.link(obj)
    if parent:
        obj.parent = parent
    return obj

def grup(nama, loc=(0, 0, 0), rz=0.0, parent=None):
    e = bpy.data.objects.new(nama, None)
    e.empty_display_size = 0.3
    e.location = loc
    e.rotation_euler.z = rz
    return pasang(e, parent)

def mesh_dari_bm(bm, nama, m, parent, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, halus=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    if halus:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    o.location = loc
    o.rotation_euler = rot
    if bevel > 0:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 3
        md.limit_method = "ANGLE"
    return pasang(o, parent)

def kotak(nama, dim, loc, m, parent=None, bevel=0.0, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(dim), verts=bm.verts)
    bevel = min(bevel, min(dim) * 0.45)
    return mesh_dari_bm(bm, nama, m, parent, loc, rot, bevel)

def silinder(nama, r, tinggi, loc, m, parent=None, rot=(0, 0, 0), seg=20, r2=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r,
                          radius2=r if r2 is None else r2, depth=tinggi)
    return mesh_dari_bm(bm, nama, m, parent, loc, rot, bevel)

def bola(nama, r, loc, m, parent=None, skala=(1, 1, 1), sub=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=Vector(skala), verts=bm.verts)
    return mesh_dari_bm(bm, nama, m, parent, loc, halus=True)

def batang(nama, p1, p2, r, m, parent=None):
    a, b = Vector(p1), Vector(p2)
    d = b - a
    o = silinder(nama, r, d.length, (a + b) / 2, m, parent, seg=10)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o

def prisma_xz(nama, titik, y0, y1, m, parent=None, bevel=0.0):
    """Poligon pada bidang XZ diekstrusi sepanjang Y."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in titik]
    b = [bm.verts.new((x, y1, z)) for x, z in titik]
    n = len(titik)
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], b[i], b[j], a[j]))
    return mesh_dari_bm(bm, nama, m, parent, bevel=bevel)

def teks(nama, isi, ukuran, loc, m, parent=None, rot=(math.pi / 2, 0, 0), lebar_maks=None):
    cu = bpy.data.curves.new(nama, "FONT")   # font bawaan Blender
    cu.body = isi
    cu.size = ukuran
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = 0.004
    cu.materials.append(m)
    o = bpy.data.objects.new(nama, cu)
    o.location = loc
    o.rotation_euler = rot
    pasang(o, parent)
    if lebar_maks:
        bpy.context.view_layer.update()
        lebar = o.dimensions.x
        if lebar > lebar_maks:
            o.scale.x = o.scale.y = lebar_maks / lebar
    return o

# --------------------------------------------------------------------------
# Lahan terminal
# --------------------------------------------------------------------------
def buat_lahan():
    g = grup("LAHAN")
    kotak("tanah_luar", (60, 70, 0.2), (0, -5, -0.13), mat("#B8AC98", 0.95), g)
    kotak("aspal_terminal", (16, 20, 0.2), (0, 0.25, -0.1), mat("#1A1A1C", 0.92), g)
    for s in (-1, 1):
        kotak("aspal_jalan_%d" % s, (14, 3.2, 0.2), (s * 15, JALUR_Y, -0.1), mat("#1A1A1C", 0.92), g)
    putih, kuning = mat("#E8E8E0", 0.8), mat("#F2B824", 0.8)
    # trotoar paving + kanstin di depan terminal
    for i in range(-10, 11):
        for k in range(6):
            kotak("paving", (0.96, 0.96, 0.03), (i * 1.0 + (0.5 if k % 2 else 0), -10.55 - k, -0.025),
                  mat("#A89F91" if (i + k) % 2 else "#9C9385", 0.95), g, 0.008)
    for i in range(16):
        kotak("kanstin", (0.98, 0.22, 0.16), (-7.5 + i, -9.86, 0.05), mat("#E8E8E0" if i % 2 else "#2B2D31"), g, 0.02)
    # kotak parkir
    for i, cx in enumerate((-3.0, 3.0)):
        for x in (cx - 2.3, cx + 2.3):
            kotak("marka_parkir_sisi", (0.1, 3.0, 0.006), (x, 5.0, 0.003), putih, g)
        kotak("marka_parkir_ujung", (4.7, 0.1, 0.006), (cx, 6.55, 0.003), putih, g)
        teks("marka_nomor_%d" % i, str(i + 1), 0.7, (cx, 3.55, 0.008), putih, g, rot=(0, 0, 0))
    # tepi jalur manuver (putus-putus)
    for k in range(-10, 11):
        for y in (-2.35, 0.75):
            kotak("marka_jalur", (0.8, 0.09, 0.006), (k * 1.5, y, 0.003), kuning, g)
    for x in (-5.8, 5.8):   # panah arah ke kiri
        prisma = [(x - 0.5, JALUR_Y), (x, JALUR_Y + 0.35), (x, JALUR_Y + 0.12),
                  (x + 0.6, JALUR_Y + 0.12), (x + 0.6, JALUR_Y - 0.12),
                  (x, JALUR_Y - 0.12), (x, JALUR_Y - 0.35)]
        o = prisma_xz("marka_panah", [(a, b - JALUR_Y) for a, b in prisma], 0, 0.006, putih, g)
        o.rotation_euler.x = math.pi / 2
        o.location = (0, JALUR_Y, 0.006)

# --------------------------------------------------------------------------
# Karakter chibi (tinggi berdiri 1,1 m). Menghadap -Y lokal.
# --------------------------------------------------------------------------
def chibi(nama, loc, rz, baju, celana="#34415E", pose="berdiri", topi=None,
          kulit="#D99A6C", parent=None, lambai=False):
    g = grup(nama, loc, rz, parent)
    mk, mb, mc = mat(kulit, 0.6), mat(baju), mat(celana)
    sepatu, rambut = mat("#2A211C"), mat("#1C1512", 0.5)
    duduk = pose == "duduk"
    hip = 0.0 if duduk else 0.31        # pose duduk: titik asal = muka dudukan
    for s in (-1, 1):
        x = s * 0.09
        if duduk:
            kotak("paha", (0.13, 0.30, 0.12), (x, -0.13, 0.065), mc, g, 0.05)
            kotak("betis", (0.12, 0.12, 0.30), (x, -0.34, -0.085), mc, g, 0.05)
            kotak("sepatu", (0.14, 0.22, 0.09), (x, -0.37, -0.275), sepatu, g, 0.04)
        else:
            kotak("kaki", (0.12, 0.13, 0.28), (x, 0, 0.21), mc, g, 0.05)
            kotak("sepatu", (0.14, 0.21, 0.09), (x, -0.035, 0.045), sepatu, g, 0.04)
    kotak("badan", (0.36, 0.24, 0.34), (0, 0, hip + 0.16), mb, g, 0.11)
    bahu = hip + 0.28
    for s in (-1, 1):
        piv = grup("bahu", (s * 0.21, 0, bahu), 0, g)
        batang("lengan", (0, 0, 0), (s * 0.05, -0.03, -0.24), 0.05, mb, piv)
        bola("tangan", 0.055, (s * 0.055, -0.035, -0.27), mk, piv)
        if lambai and s == 1:
            for f in range(1, FRAME_END + 2, 12):
                piv.rotation_euler.y = -2.2 if (f // 12) % 2 else -1.8
                piv.keyframe_insert("rotation_euler", index=1, frame=f)
    kz = hip + 0.55
    bola("kepala", 0.235, (0, 0, kz), mk, g)
    bola("rambut", 0.245, (0, 0.035, kz + 0.035), rambut, g, (1, 0.95, 0.95))
    for s in (-1, 1):
        bola("mata", 0.028, (s * 0.08, -0.222, kz), mat("#111111", 0.2), g, (1, 0.6, 1.3))
        bola("pipi", 0.032, (s * 0.13, -0.19, kz - 0.06), mat("#E0766A"), g, (1, 0.45, 0.7))
    kotak("mulut", (0.07, 0.02, 0.018), (0, -0.228, kz - 0.085), mat("#7A2E2A"), g, 0.008)
    if topi:
        silinder("topi", 0.2, 0.09, (0, 0, kz + 0.25), mat(topi), g, bevel=0.03)
        kotak("lidah_topi", (0.22, 0.15, 0.025), (0, -0.22, kz + 0.215), mat(topi), g, 0.01)
    return g

# --------------------------------------------------------------------------
# Angkot (lokal: depan = +X, sisi pintu penumpang / kiri = +Y)
# --------------------------------------------------------------------------
def lengkung_roda(cx, r=0.40, z_bawah=0.36):
    a0 = math.asin((z_bawah - R_RODA) / r)
    return [(cx + r * math.cos(a), R_RODA + r * math.sin(a))
            for a in [a0 + (math.pi - 2 * a0) * (1 - i / 10) for i in range(11)]]

def roda(nama, x, y, parent):
    p = grup(nama, (x, y, R_RODA), 0, parent)
    rx = (math.pi / 2, 0, 0)
    sisi = 1 if y > 0 else -1
    silinder("ban", R_RODA, 0.22, (0, 0, 0), mat("#141416", 0.9), p, rx, 32, bevel=0.05)
    silinder("velg", 0.19, 0.02, (0, sisi * 0.115, 0), mat("#C9CDD2", 0.3, 0.8), p, rx)
    silinder("as_roda", 0.055, 0.03, (0, sisi * 0.135, 0), mat("#55595F", 0.4, 0.6), p, rx)
    for k in range(5):          # lubang velg, membuat putaran terlihat
        a = k * math.tau / 5
        silinder("lubang_velg", 0.035, 0.008, (0.115 * math.cos(a), sisi * 0.128, 0.115 * math.sin(a)),
                 mat("#222428"), p, rx, 10)
    return p

def angkot(nama, warna, nomor, jurusan, loc, rz):
    g = grup(nama, loc, rz)
    cat, gelap = mat(warna, 0.35), mat("#26282C", 0.6)
    krem, jok = mat("#E9E4D6", 0.7), mat("#7A2F2A", 0.6)
    putih, krom = mat("#F4F4EE", 0.5), mat("#C9CDD2", 0.3, 0.8)

    # sisi kanan (utuh) dan sisi kiri (ada bukaan pintu x -0.75..0.45)
    kanan = [(-2.0, 0.36)] + lengkung_roda(-1.25) + lengkung_roda(1.35) + [(1.95, 0.36), (1.95, 1.05), (-2.0, 1.05)]
    prisma_xz("panel_kanan", kanan, -0.83, -0.78, cat, g, 0.012)
    kiri_blk = [(-2.0, 0.36)] + lengkung_roda(-1.25) + [(-0.75, 0.36), (-0.75, 1.05), (-2.0, 1.05)]
    kiri_dpn = [(0.45, 0.36)] + lengkung_roda(1.35) + [(1.95, 0.36), (1.95, 1.05), (0.45, 1.05)]
    prisma_xz("panel_kiri_belakang", kiri_blk, 0.78, 0.83, cat, g, 0.012)
    prisma_xz("panel_kiri_depan", kiri_dpn, 0.78, 0.83, cat, g, 0.012)

    # lantai dan anak tangga pintu
    kotak("lantai", (3.85, 1.16, 0.06), (-0.04, 0, 0.47), gelap, g)
    kotak("anak_tangga", (1.18, 0.22, 0.06), (-0.15, 0.68, 0.39), krom, g, 0.015)

    # muka, belakang, atap
    kotak("muka", (0.07, 1.62, 0.69), (1.94, 0, 0.705), cat, g, 0.025)
    kotak("belakang", (0.07, 1.62, 0.69), (-1.985, 0, 0.705), cat, g, 0.025)
    prisma_xz("atap", [(-2.02, 1.62), (1.62, 1.62), (1.55, 1.78), (1.30, 1.86), (-1.85, 1.86), (-2.02, 1.76)],
              -0.84, 0.84, cat, g, 0.05)
    for y in (-0.80, 0.80):
        for x in (-1.97, -0.75, 0.45):
            kotak("pilar", (0.09, 0.06, 0.60), (x, y, 1.33), cat, g, 0.015)
        batang("pilar_A", (1.91, y, 1.04), (1.56, y, 1.64), 0.038, cat, g)
    kotak("kusen_belakang", (0.05, 0.09, 0.60), (-1.98, 0, 1.33), cat, g, 0.01)

    # kaca depan miring + wiper
    sudut = math.atan2(0.35, 0.58)
    kotak("kaca_depan", (0.02, 1.52, 0.66), (1.735, 0, 1.34), mat("#8FD0E8", 0.1, alpha=0.28), g,
          rot=(0, -sudut, 0))
    for y in (-0.35, 0.35):
        batang("wiper", (1.93, y, 1.09), (1.78, y - 0.3, 1.33), 0.01, gelap, g)

    # pintu geser: sudah digeser ke belakang (terbuka)
    kotak("pintu_geser", (1.12, 0.035, 0.34), (-1.34, 0.865, 0.95), cat, g, 0.012)
    for x in (-1.87, -0.81):
        kotak("pintu_geser_tiang", (0.07, 0.035, 0.46), (x, 0.865, 1.34), cat, g, 0.01)
    kotak("pintu_geser_atas", (1.12, 0.035, 0.07), (-1.34, 0.865, 1.595), cat, g, 0.01)
    kotak("gagang_pintu", (0.14, 0.03, 0.035), (-0.92, 0.895, 1.02), krom, g, 0.008)
    kotak("rel_pintu", (1.6, 0.04, 0.03), (-1.15, 0.845, 1.065), gelap, g)

    # strip variasi
    for y in (-0.836, 0.836):
        for x, p in ((-1.375, 1.20), (1.2, 1.45)):
            kotak("strip", (p, 0.012, 0.07), (x, y, 0.90), putih, g)

    # bumper, lampu, grill, pelat, spion
    for x in (2.01, -2.055):
        kotak("bumper", (0.10, 1.70, 0.14), (x, 0, 0.43), gelap, g, 0.03)
    for y in (-0.55, 0.55):
        silinder("lampu_depan", 0.11, 0.04, (1.99, y, 0.78), MAT["LAMPU_DEPAN"], g, (0, math.pi / 2, 0))
        kotak("sein", (0.03, 0.18, 0.06), (1.985, y, 0.95), mat("#F08A1C", 0.3), g, 0.008)
        kotak("lampu_rem", (0.03, 0.14, 0.24), (-2.03, y, 0.80), MAT["LAMPU_BELAKANG"], g, 0.01)
    for z in (0.66, 0.73, 0.80):
        kotak("grill", (0.02, 0.62, 0.03), (1.985, 0, z), gelap, g)
    plat = "F %d %s" % (1900 + int(nomor) * 17, "AK")
    for x, rzt, sfx in ((2.066, math.pi / 2, "dpn"), (-2.11, -math.pi / 2, "blk")):
        kotak("pelat_" + sfx, (0.012, 0.44, 0.13), (x, 0, 0.44), mat("#111111"), g)
        teks("pelat_teks_" + sfx, plat, 0.085, (x + (0.012 if x > 0 else -0.012), 0, 0.44), putih, g,
             rot=(math.pi / 2, 0, rzt), lebar_maks=0.4)
    for y in (-0.98, 0.98):
        s = 1 if y > 0 else -1
        batang("tangkai_spion", (1.72, s * 0.83, 1.02), (1.72, y, 1.18), 0.016, gelap, g)
        kotak("spion", (0.07, 0.11, 0.18), (1.72, y, 1.22), gelap, g, 0.025)

    # trayek: papan atap + tulisan samping
    kotak("papan_atap", (0.14, 0.86, 0.22), (1.15, 0, 1.97), MAT["LAMPU_PAPAN"], g, 0.02)
    teks("papan_atap_teks", nomor, 0.19, (1.228, 0, 1.97), mat("#111111"), g, rot=(math.pi / 2, 0, math.pi / 2))
    for y, rzt in ((0.84, math.pi), (-0.84, 0.0)):
        teks("tulisan_samping", nomor + "  " + jurusan, 0.16,
             (-1.36 if y > 0 else 0.1, 0.89 if y > 0 else y, 0.95 if y > 0 else 0.72),
             putih if warna != "#F7C21E" else gelap, g, rot=(math.pi / 2, 0, rzt), lebar_maks=0.95)
    teks("tulisan_atap_samping", jurusan, 0.13, (-0.2, 0.846, 1.73), putih if warna != "#F7C21E" else gelap,
         g, rot=(math.pi / 2, 0, math.pi), lebar_maks=1.8)

    # bangku penumpang berhadapan
    def bangku(x0, x1, sisi):
        cx, p = (x0 + x1) / 2, x1 - x0
        kotak("bangku_dudukan", (p, 0.34, 0.12), (cx, sisi * 0.57, 0.74), jok, g, 0.04)
        kotak("bangku_sandaran", (p, 0.09, 0.36), (cx, sisi * 0.72, 1.04), jok, g, 0.035)
        for x in (x0 + 0.08, x1 - 0.08):
            kotak("bangku_kaki", (0.06, 0.20, 0.18), (x, sisi * 0.47, 0.59), krom, g)
    bangku(-1.88, 0.30, -1)
    bangku(-1.88, -0.80, 1)
    batang("pegangan", (-1.8, 0, 1.56), (0.3, 0, 1.56), 0.018, krom, g)
    for x in (-1.75, 0.25):
        batang("gantungan", (x, 0, 1.56), (x, 0, 1.63), 0.014, krom, g)

    # kabin depan (setir kanan)
    for y in (-0.40, 0.40):
        kotak("jok_depan", (0.34, 0.44, 0.12), (0.72, y, 0.74), jok, g, 0.04)
        kotak("sandaran_depan", (0.09, 0.44, 0.48), (0.52, y, 1.02), jok, g, 0.035)
        kotak("kaki_jok", (0.2, 0.3, 0.18), (0.72, y, 0.59), gelap, g)
    kotak("dasbor", (0.20, 1.50, 0.22), (1.72, 0, 0.93), gelap, g, 0.05)
    bm = bmesh.new()
    n, m_ = 24, 8
    v = [[bm.verts.new(((0.16 + 0.022 * math.cos(math.tau * j / m_)) * math.cos(math.tau * i / n),
                        (0.16 + 0.022 * math.cos(math.tau * j / m_)) * math.sin(math.tau * i / n),
                        0.022 * math.sin(math.tau * j / m_))) for j in range(m_)] for i in range(n)]
    for i in range(n):
        for j in range(m_):
            bm.faces.new((v[i][j], v[(i + 1) % n][j], v[(i + 1) % n][(j + 1) % m_], v[i][(j + 1) % m_]))
    mesh_dari_bm(bm, "setir", gelap, g, (1.36, -0.40, 1.04), (0, math.radians(-60), 0), halus=True)
    batang("batang_setir", (1.36, -0.40, 1.04), (1.66, -0.40, 0.92), 0.02, gelap, g)

    # roda + penahan bawah
    nm = nama.split("_")[-1]
    daftar = [roda("RODA_%s_%s" % (nm, t), x, y, g)
              for t, x, y in (("DPN_KIRI", 1.35, 0.72), ("DPN_KANAN", 1.35, -0.72),
                              ("BLK_KIRI", -1.25, 0.72), ("BLK_KANAN", -1.25, -0.72))]
    for x in (1.35, -1.25):
        batang("poros", (x, -0.62, R_RODA), (x, 0.62, R_RODA), 0.035, gelap, g)
    return g, daftar

def animasi_melintas(obj, daftar_roda, x_awal, x_akhir, f0=1, f1=FRAME_END):
    """Gerak lurus di sumbu X; sudut roda = jarak / jari-jari (tanpa selip)."""
    arah = 1 if math.cos(obj.rotation_euler.z) >= 0 else -1
    for f in range(f0, f1 + 1):
        x = x_awal + (x_akhir - x_awal) * (f - f0) / (f1 - f0)
        obj.location.x = x
        obj.keyframe_insert("location", index=0, frame=f)
        for r in daftar_roda:
            r.rotation_euler.y = arah * (x - x_awal) / R_RODA
            r.keyframe_insert("rotation_euler", index=1, frame=f)

# --------------------------------------------------------------------------
# Fasilitas terminal
# --------------------------------------------------------------------------
def papan(nama, loc, lebar, tinggi_papan, z, baris, warna_papan, warna_teks, rz=0.0):
    g = grup(nama, loc, rz)
    besi = mat("#5D646C", 0.4, 0.7)
    for s in (-1, 1):
        x = s * (lebar / 2 - 0.15)
        silinder("tiang", 0.055, z, (x, 0.08, z / 2), besi, g)
        silinder("umpak", 0.13, 0.1, (x, 0.08, 0.05), mat("#9A9A94"), g)
    kotak("bidang", (lebar, 0.09, tinggi_papan), (0, -0.01, z), mat(warna_papan, 0.5), g, 0.03)
    for isi, ukuran, dz in baris:
        teks("teks", isi, ukuran, (0, -0.064, z + dz), mat(warna_teks, 0.5), g, lebar_maks=lebar - 0.25)
    return g

def buat_loket():
    g = grup("LOKET_POS", (-6.45, 4.6, 0))
    dinding, list_ = mat("#F0E9D8"), mat("#1F6F54")
    kotak("fondasi", (1.55, 1.45, 0.12), (0, 0, 0.06), mat("#8E8A82"), g, 0.02)
    kotak("dinding_bawah", (1.4, 1.3, 0.9), (0, 0, 0.57), dinding, g, 0.02)
    for x in (-0.66, 0.66):
        for y in (-0.61, 0.61):
            kotak("kolom", (0.08, 0.08, 0.95), (x, y, 1.495), dinding, g, 0.01)
    kotak("dinding_belakang", (1.24, 0.06, 0.95), (0, 0.62, 1.495), dinding, g)
    kotak("meja_loket", (1.55, 0.24, 0.07), (0, -0.74, 1.05), list_, g, 0.02)
    kotak("balok", (1.45, 1.35, 0.14), (0, 0, 2.04), list_, g, 0.02)
    kotak("atap", (1.85, 1.75, 0.16), (0, 0, 2.19), mat("#B5482F"), g, 0.05)
    teks("teks_loket", "LOKET / POS", 0.17, (0, -0.682, 2.04), mat("#FFFFFF"), g)
    kotak("lampu_loket", (0.6, 0.12, 0.05), (0, -0.3, 1.945), MAT["LAMPU_BOHLAM"], g, 0.01)
    kotak("kursi", (0.4, 0.4, 0.45), (0.15, 0.2, 0.345), mat("#33373D"), g, 0.04)
    chibi("PETUGAS_LOKET", (0.15, 0.1, 0.57), 0, "#2E6DA4", pose="duduk", topi="#1F3A5F", parent=g)

def buat_tunggu():
    g = grup("BANGKU_TUNGGU", (-4.5, -1.5, 0))
    besi, kayu = mat("#1F6F54", 0.45, 0.3), mat("#A96F3D", 0.6)
    kotak("lantai_tunggu", (4.4, 3.3, 0.02), (0, -4.65, 0.01), mat("#A9A49A", 0.9), g)
    for x in (-1.95, 1.95):
        for y, t in ((-3.2, 2.45), (-4.55, 2.30)):
            silinder("tiang_atap", 0.055, t - 0.02, (x, y, (t - 0.02) / 2 + 0.02), besi, g)
    miring = math.atan2(0.15, 1.35)
    kotak("atap_tunggu", (4.3, 1.85, 0.09), (0, -3.875, 2.43), mat("#B5482F", 0.6), g, 0.02, rot=(miring, 0, 0))
    for k in range(13):
        kotak("rusuk_atap", (0.08, 1.85, 0.04), (-1.92 + k * 0.32, -3.882, 2.49), mat("#9C3B26"), g, 0.012,
              rot=(miring, 0, 0))
    for i in range(3):
        kotak("papan_dudukan", (3.3, 0.12, 0.05), (0, -3.90 + i * 0.14, 0.40), kayu, g, 0.012)
    for i in range(2):
        kotak("papan_sandaran", (3.3, 0.05, 0.12), (0, -3.45, 0.62 + i * 0.16), kayu, g, 0.012)
    for x in (-1.5, 0, 1.5):
        kotak("kaki_bangku", (0.07, 0.38, 0.355), (x, -3.76, 0.1975), besi, g, 0.01)
        kotak("rangka_sandaran", (0.06, 0.05, 0.50), (x, -3.50, 0.625), besi, g, 0.008)
    kotak("lampu_tunggu", (1.6, 0.12, 0.06), (0, -3.75, 2.33), MAT["LAMPU_BOHLAM"], g, 0.01)
    batang("gantung_lampu", (0, -3.75, 2.36), (0, -3.75, 2.40), 0.012, besi, g)
    chibi("PENUMPANG_DUDUK_1", (-1.15, -3.72, 0.425), 0, "#C2527A", pose="duduk", parent=g)
    chibi("PENUMPANG_DUDUK_2", (0.75, -3.72, 0.425), 0.15, "#E9A23B", "#4A4A52", pose="duduk", parent=g)

# ----- produk kemasan (bentuk & warna khas kemasan Indonesia, label generik) -----
def sachet(nama, loc, badan, pita, label, parent):
    g = grup(nama, loc, 0, parent)
    kotak("bungkus", (0.105, 0.018, 0.17), (0, 0, 0), mat(badan, 0.3), g, 0.006)
    for z in (-0.093, 0.093):       # tepi press
        kotak("segel", (0.11, 0.006, 0.018), (0, 0, z), mat("#D9DCE0", 0.25, 0.7), g)
    kotak("pita", (0.106, 0.004, 0.05), (0, -0.0105, 0.035), mat(pita, 0.3), g)
    bola("gambar_cangkir", 0.027, (0, -0.010, -0.035), mat("#F6EFE0", 0.4), g, (1, 0.22, 0.85), 2)
    teks("label", label, 0.022, (0, -0.0145, 0.035), mat("#FFFFFF" if pita != "#FFFFFF" else "#8A1C12"),
         g, lebar_maks=0.095)

def mie_bungkus(nama, loc, badan, aksen, label, parent):
    g = grup(nama, loc, 0, parent)
    kotak("kemasan", (0.22, 0.15, 0.07), (0, 0, 0), mat(badan, 0.3), g, 0.028)
    for x in (-0.118, 0.118):
        kotak("lipatan", (0.018, 0.13, 0.012), (x, 0, 0), mat(badan, 0.3), g)
    kotak("kotak_merek", (0.11, 0.006, 0.026), (-0.025, -0.077, 0.014), mat(aksen, 0.3), g)
    bola("gambar_mie", 0.03, (0.055, -0.075, -0.008), mat("#C9751F"), g, (1.2, 0.2, 0.7), 2)
    teks("label", label, 0.022, (-0.025, -0.082, 0.014), mat("#FFFFFF"), g, lebar_maks=0.1)

def botol_air(nama, loc, parent):
    g = grup(nama, loc, 0, parent)
    silinder("badan_botol", 0.04, 0.17, (0, 0, 0.085), mat("#BFE4F5", 0.15, alpha=0.55), g, seg=14)
    silinder("label_botol", 0.042, 0.05, (0, 0, 0.09), mat("#1E73BE", 0.3), g, seg=14)
    silinder("leher", 0.04, 0.04, (0, 0, 0.19), mat("#BFE4F5", 0.15, alpha=0.55), g, seg=14, r2=0.018)
    silinder("tutup", 0.02, 0.025, (0, 0, 0.2225), mat("#1E73BE", 0.4), g, seg=12)

def buat_warung():
    g = grup("WARUNG_KOPI", (4.6, -6.2, 0))
    kayu, tua = mat("#B57A45"), mat("#7A4B28")
    kotak("lantai", (3.0, 1.9, 0.06), (0, 0, 0.03), mat("#8E8A82"), g, 0.01)
    for x in (-1.42, 1.42):
        for y in (-0.87, 0.87):
            kotak("tiang", (0.09, 0.09, 2.20), (x, y, 1.16), tua, g, 0.01)
    kotak("dinding_belakang", (2.75, 0.07, 1.75), (0, 0.87, 0.935), mat("#3E8E7E"), g)
    kotak("meja_etalase", (2.3, 0.45, 0.82), (-0.2, -0.64, 0.47), kayu, g, 0.02)
    kotak("daun_meja", (2.42, 0.58, 0.07), (-0.2, -0.66, 0.915), tua, g, 0.015)
    teks("teks_menu", "KOPI - TEH - MIE REBUS", 0.15, (-0.2, -0.872, 0.55), mat("#FFF4D0"), g, lebar_maks=2.1)
    kotak("atap", (3.4, 2.35, 0.12), (0, -0.05, 2.32), mat("#4A6FA5", 0.5, 0.4), g, 0.03)
    kotak("spanduk", (3.0, 0.06, 0.36), (0, -1.14, 2.56), mat("#B5231B"), g, 0.015)
    for x in (-1.3, 1.3):
        kotak("dudukan_spanduk", (0.06, 0.06, 0.04), (x, -1.14, 2.39), tua, g)
    teks("teks_warung", "WARUNG KOPI BU SARI", 0.21, (0, -1.175, 2.56), mat("#FFF4D0"), g, lebar_maks=2.8)

    # renteng sachet tergantung di depan
    jenis = [("#1A1A1C", "#C4161C", "KOPI HITAM"), ("#6B3A1F", "#E8A33D", "KOPI SUSU"),
             ("#C4161C", "#FFFFFF", "SUSU"), ("#5B2A86", "#E86AA6", "MOCCA"),
             ("#0F6B3A", "#F2C230", "TEH")]
    batang("kawat_renteng", (-1.42, -0.93, 2.06), (1.42, -0.93, 2.06), 0.012, mat("#55595F", 0.4, 0.8), g)
    for i, (badan, pita, label) in enumerate(jenis):
        x = -1.1 + i * 0.27
        batang("tali_renteng", (x, -0.93, 2.06), (x, -0.93, 1.97), 0.006, mat("#D9DCE0"), g)
        for k in range(4):
            sachet("SACHET_%d_%d" % (i, k), (x, -0.93, 1.87 - k * 0.205), badan, pita, label, g)
    # mie instan di meja dan rak
    # referensi Google kita: goreng merah-putih pita hijau, kuah hijau-kuning
    mie = [("#C4161C", "#2E7D32", "MI GORENG"), ("#2E8B57", "#F2C230", "MI KUAH"),
           ("#C4161C", "#2E7D32", "MI GORENG")]
    for i, (badan, aksen, label) in enumerate(mie):
        for k in range(3):
            mie_bungkus("MIE_%d_%d" % (i, k), (0.02 + i * 0.29, -0.66, 0.99 + k * 0.071), badan, aksen, label, g)
    for z in (1.15, 1.55):
        kotak("rak", (2.6, 0.24, 0.04), (0, 0.72, z), tua, g)
        for i in range(8):
            badan, aksen, label = mie[(i + int(z * 10)) % 3]
            if i % 3 == 2:
                botol_air("BOTOL_RAK", (-1.1 + i * 0.31, 0.72, z + 0.02), g)
            else:
                mie_bungkus("MIE_RAK", (-1.1 + i * 0.31, 0.72, z + 0.055), badan, aksen, label, g)
    # toples kerupuk & gelas kopi
    silinder("toples", 0.11, 0.24, (-1.1, -0.66, 1.07), mat("#CFEAF2", 0.1, alpha=0.35), g)
    silinder("tutup_toples", 0.12, 0.04, (-1.1, -0.66, 1.21), mat("#C4161C"), g)
    for k in range(3):
        silinder("kerupuk", 0.08, 0.035, (-1.1, -0.66, 0.985 + k * 0.05), mat("#F2D9A0"), g, seg=10)
    for x in (-0.75, -0.55):
        silinder("kopi", 0.045, 0.09, (x, -0.72, 0.995), mat("#4A2A16", 0.2), g, seg=14)
        silinder("gelas", 0.05, 0.12, (x, -0.72, 1.011), mat("#DDF2F8", 0.05, alpha=0.22), g, seg=14)
    bola("bohlam", 0.085, (0.55, -0.55, 2.05), MAT["LAMPU_BOHLAM"], g)
    batang("kabel", (0.55, -0.55, 2.12), (0.55, -0.55, 2.27), 0.008, mat("#111111"), g)
    chibi("IBU_WARUNG", (0.75, 0.05, 0.06), 0, "#2F8F6B", "#7A3B5D", parent=g)
    # bangku pembeli
    kotak("bangku_warung", (1.4, 0.26, 0.06), (-0.4, -1.45, 0.33), kayu, g, 0.015)
    for x in (-1.0, 0.2):
        kotak("kaki", (0.07, 0.22, 0.30), (x, -1.45, 0.15), tua, g)

def buat_gerobak():
    g = grup("GEROBAK_ASONGAN", (6.35, 2.55, 0))
    biru, kayu = mat("#1565A8", 0.5), mat("#B57A45")
    for y in (-0.42, 0.42):
        silinder("roda_gerobak", 0.26, 0.07, (-0.2, y, 0.26), mat("#1B1B1D"), g, (math.pi / 2, 0, 0), 28, bevel=0.015)
        silinder("hub", 0.08, 0.09, (-0.2, y, 0.26), mat("#C9CDD2", 0.3, 0.8), g, (math.pi / 2, 0, 0))
    batang("as_gerobak", (-0.2, -0.40, 0.26), (-0.2, 0.40, 0.26), 0.02, biru, g)
    batang("penyangga_as", (-0.2, 0, 0.26), (-0.2, 0, 0.52), 0.025, biru, g)
    batang("kaki_depan", (0.45, 0, 0.0), (0.45, 0, 0.52), 0.03, biru, g)
    kotak("bak", (1.15, 0.68, 0.22), (0, 0, 0.62), biru, g, 0.03)
    teks("teks_asongan", "ASONGAN", 0.13, (0, -0.346, 0.62), mat("#FFF4D0"), g)
    for x in (-0.53, 0.53):
        for y in (-0.30, 0.30):
            batang("tiang_etalase", (x, y, 0.73), (x, y, 1.62), 0.018, biru, g)
    kotak("atap_gerobak", (1.3, 0.85, 0.08), (0, 0, 1.655), mat("#F2B824"), g, 0.03)
    kotak("rak_tengah", (1.06, 0.6, 0.025), (0, 0, 1.12), kayu, g)
    for i in range(6):
        botol_air("BOTOL_%d" % i, (-0.4 + i * 0.16, -0.17, 0.73), g)
        sachet("PERMEN_%d" % i, (-0.4 + i * 0.16, -0.20, 1.2345),
               ["#C4161C", "#F2C230", "#1E73BE"][i % 3], "#FFFFFF", "SNACK", g)
    for s in (-1, 1):
        batang("pegangan_dorong", (-0.55, s * 0.28, 0.66), (-0.92, s * 0.28, 0.82), 0.022, kayu, g)
    chibi("PEDAGANG_ASONGAN", (6.15, 1.62, 0), 0.3, "#D35438", topi="#E9E4D6", lambai=True)

def tiang_lampu(nama, x, y):
    g = grup(nama, (x, y, 0))
    besi = mat("#4B525A", 0.4, 0.7)
    arah = -1 if x > 0 else 1
    silinder("umpak", 0.17, 0.22, (0, 0, 0.11), mat("#9A9A94"), g)
    silinder("tiang", 0.065, 3.8, (0, 0, 2.1), besi, g)
    batang("lengan", (0, 0, 3.96), (arah * 0.55, 0, 4.06), 0.035, besi, g)
    kotak("kap", (0.42, 0.24, 0.12), (arah * 0.68, 0, 4.07), besi, g, 0.04)
    kotak("kaca_lampu", (0.32, 0.18, 0.05), (arah * 0.68, 0, 3.985), MAT["LAMPU_BOHLAM"], g, 0.015)

def pohon(nama, x, y):
    g = grup(nama, (x, y, 0), random.uniform(0, 6))
    kayu = mat("#6B4A2E", 0.9)
    silinder("pot_tanah", 0.55, 0.14, (0, 0, 0.04), mat("#8A8076"), g, seg=16, bevel=0.03)
    silinder("batang", 0.19, 2.3, (0, 0, 1.25), kayu, g, r2=0.12)
    daun = ["#2F7D32", "#3E9B3A", "#57A83F"]
    for i, (dx, dy, dz, r) in enumerate(((0, 0, 3.0, 0.95), (0.55, 0.1, 2.6, 0.62), (-0.55, -0.15, 2.65, 0.66),
                                         (0.1, 0.5, 2.75, 0.6), (-0.1, -0.5, 2.8, 0.58), (0.05, 0, 3.7, 0.65))):
        bola("tajuk", r * 0.85, (dx * 0.85, dy * 0.85, dz), mat(daun[i % 3], 0.85), g, sub=2)

def buat_ruko():
    warna = ["#E8D5B0", "#A8CBB7", "#E7A98F", "#B9C6DE", "#F0D27A", "#D7B5D0"]
    nama_toko = ["TOKO JAYA", "FOTOKOPI", "APOTEK SEHAT", "BENGKEL", "PULSA", "RM. PADANG",
                 "KELONTONG", "PANGKAS RAMBUT", "LAUNDRY", "TOKO ROTI"]
    n = [0]

    def ruko(x, y, rz, lebar):
        i = n[0]
        n[0] += 1
        g = grup("RUKO_%02d" % i, (x, y, 0), rz)
        t = 4.4 + (i * 37 % 5) * 0.35
        kotak("badan", (lebar - 0.06, 2.6, t), (0, 0, t / 2 - 0.03), mat(warna[i % 6]), g, 0.04)
        kotak("lisplang", (lebar - 0.04, 2.75, 0.22), (0, 0, t + 0.08), mat("#8C4A34"), g, 0.04)
        kotak("rolling_door", (lebar * 0.72, 0.06, 1.8), (0, -1.32, 0.87), mat("#8A939C", 0.4, 0.6), g)
        for k in range(8):
            kotak("garis_pintu", (lebar * 0.72, 0.02, 0.025), (0, -1.355, 0.2 + k * 0.2), mat("#656D75"), g)
        kotak("kanopi", (lebar * 0.9, 0.65, 0.09), (0, -1.62, 2.02), mat(["#B5231B", "#1F6F54", "#1E5A8A"][i % 3]), g, 0.02)
        kotak("papan_toko", (lebar * 0.82, 0.08, 0.48), (0, -1.33, 2.5), MAT["LAMPU_PAPAN"], g, 0.02)
        teks("nama_toko", nama_toko[i % len(nama_toko)], 0.28, (0, -1.378, 2.5), mat("#14325C"), g,
             lebar_maks=lebar * 0.75)
        for s in (-1, 1):
            kotak("kusen", (0.82, 0.05, 0.98), (s * lebar * 0.21, -1.31, 3.5), mat("#FFFFFF"), g, 0.02)
            kotak("jendela", (0.68, 0.04, 0.84), (s * lebar * 0.21, -1.345, 3.5),
                  MAT["LAMPU_JENDELA"] if (i + s) % 3 else mat("#47606E", 0.2), g)
            kotak("palang", (0.04, 0.02, 0.84), (s * lebar * 0.21, -1.37, 3.5), mat("#FFFFFF"), g)

    for k in range(7):                                  # belakang
        ruko(-10.8 + k * 3.6, 13.0, 0, 3.6)
    for y in (3.6, 7.0, -4.6, -8.0, -11.4):             # kiri & kanan (jalur tetap terbuka)
        ruko(-11.6, y, math.pi / 2, 3.4)                # muka menghadap +X
        ruko(11.6, y, -math.pi / 2, 3.4)                # muka menghadap -X
    for k in range(7):                                  # seberang depan (di belakang kamera)
        ruko(-10.8 + k * 3.6, -31.0, math.pi, 3.6)

# --------------------------------------------------------------------------
# Posisi dialog
# --------------------------------------------------------------------------
def buat_dialog(tampilkan):
    # dua titik berhadapan di lantai ruang tunggu, di depan bangku
    a = grup("DIALOG_A", (-5.15, -7.05, 0.02), math.pi / 2)    # menghadap +X
    b = grup("DIALOG_B", (-3.85, -7.05, 0.02), -math.pi / 2)   # menghadap -X
    if tampilkan:
        chibi("KARAKTER_A", (0, 0, 0), 0, "#2D7DD2", parent=a)
        chibi("KARAKTER_B", (0, 0, 0), 0, "#E4572E", "#3B3B45", topi="#2E7D32", parent=b)

# --------------------------------------------------------------------------
# Kamera, cahaya, render
# --------------------------------------------------------------------------
def kamera(nama, loc, target, lensa):
    c = bpy.data.cameras.new(nama)
    c.lens = lensa
    c.sensor_fit = "VERTICAL"
    c.sensor_height = 36
    o = bpy.data.objects.new(nama, c)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return pasang(o)

def cahaya(nama, jenis, loc, energi, warna, rot=(0, 0, 0), radius=0.25):
    l = bpy.data.lights.new(nama, jenis)
    l.energy = energi
    l.color = warna
    if jenis == "SUN":
        l.angle = math.radians(4)
    else:
        l.shadow_soft_size = radius
    o = bpy.data.objects.new(nama, l)
    o.location = loc
    o.rotation_euler = rot
    return pasang(o)

def buat_cahaya(malam):
    w = bpy.data.worlds.new("LANGIT")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    warna = (0.010, 0.018, 0.055, 1) if malam else (0.42, 0.66, 0.95, 1)
    bg.inputs["Color"].default_value = warna
    bg.inputs["Strength"].default_value = 1.0 if malam else 0.85
    miring = (math.radians(42), math.radians(18), math.radians(-12))
    if not malam:
        cahaya("MATAHARI", "SUN", (0, -5, 12), 3.2, (1.0, 0.94, 0.82), miring)
        return
    cahaya("BULAN", "SUN", (0, -5, 12), 0.6, (0.45, 0.58, 1.0), miring)
    hangat = (1.0, 0.72, 0.40)
    for x, y in ((-7.6, 1.45), (7.6, 1.45), (-7.6, -9.2), (7.6, -9.2), (-5.6, 8.4), (5.6, 8.4)):
        arah = -1 if x > 0 else 1
        cahaya("PL_TIANG", "POINT", (x + arah * 0.7, y, 3.8), 650, hangat)
    cahaya("PL_TUNGGU", "POINT", (-4.5, -5.6, 2.1), 140, hangat)
    cahaya("PL_DIALOG", "POINT", (-4.5, -8.1, 2.6), 130, (1.0, 0.82, 0.6), radius=0.6)
    cahaya("PL_WARUNG", "POINT", (5.0, -6.85, 1.9), 120, hangat, radius=0.08)
    cahaya("PL_LOKET", "POINT", (-6.45, 4.35, 1.8), 55, hangat, radius=0.08)
    cahaya("PL_PAPAN", "POINT", (0, 7.6, 3.9), 200, hangat)
    cahaya("PL_DEPAN", "POINT", (0, -5.0, 5.0), 600, (1.0, 0.82, 0.6), radius=1.0)
    cahaya("PL_TENGAH", "POINT", (0, 1.5, 5.0), 800, (0.85, 0.88, 1.0), radius=1.0)

def atur_render(samples):
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, FRAME_END
    sc.render.image_settings.file_format = "PNG"
    sc.eevee.taa_render_samples = samples
    for atribut in ("use_shadows", "use_raytracing"):
        if hasattr(sc.eevee, atribut):
            setattr(sc.eevee, atribut, atribut == "use_shadows")
    if hasattr(sc.eevee, "shadow_pool_size"):
        sc.eevee.shadow_pool_size = "1024"      # banyak lampu di mode malam
    sc.view_settings.view_transform = "Standard"

# --------------------------------------------------------------------------
def bangun(mode="siang", karakter=False, samples=48):
    if bpy.app.background:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    else:       # dijalankan dari Text Editor: kosongkan isi scene saja
        for koleksi in (bpy.data.objects, bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                        bpy.data.cameras, bpy.data.lights, bpy.data.worlds):
            bpy.data.batch_remove(list(koleksi))
    MAT.clear()
    malam = mode == "malam"
    atur_render(samples)
    siapkan_lampu_material(malam)

    buat_lahan()
    angkot("ANGKOT_KUNING", "#F7C21E", "01", "PASAR - STASIUN", (-3.0, 5.0, 0), math.pi)
    angkot("ANGKOT_BIRU", "#1D6FD1", "02", "PASAR - KAMPUS", (3.0, 5.0, 0), math.pi)
    hijau, roda_hijau = angkot("ANGKOT_HIJAU", "#1F9D55", "05", "TERMINAL - DESA", (0, JALUR_Y, 0), math.pi)
    chibi("SOPIR_HIJAU", (0.74, -0.40, 0.80), math.pi / 2, "#8A6D3B", pose="duduk", topi="#333333", parent=hijau)
    chibi("PENUMPANG_HIJAU", (-1.3, -0.52, 0.80), math.pi, "#7B4BB7", pose="duduk", parent=hijau)
    animasi_melintas(hijau, roda_hijau, 17.0, -17.0)

    buat_loket()
    buat_tunggu()
    buat_warung()
    buat_gerobak()

    papan("PAPAN_NAMA_TERMINAL", (0, 9.3, 0), 7.4, 1.25, 3.25,
          [("TERMINAL ANGKOT", 0.55, 0.24), ("SUKAMAJU", 0.46, -0.32)], "#14563C", "#FFF4D0")
    papan("PAPAN_JURUSAN_1", (-3.0, 7.5, 0), 2.6, 0.55, 2.15,
          [("01 PASAR - STASIUN", 0.24, 0)], "#F7C21E", "#14181C")
    papan("PAPAN_JURUSAN_2", (3.0, 7.5, 0), 2.6, 0.55, 2.15,
          [("02 PASAR - KAMPUS", 0.24, 0)], "#1D6FD1", "#FFFFFF")

    for i, (x, y) in enumerate(((-7.6, 1.45), (7.6, 1.45), (-7.6, -9.2), (7.6, -9.2), (-5.6, 9.4), (5.6, 9.4))):
        tiang_lampu("TIANG_LAMPU_%d" % (i + 1), x, y)
    for i, (x, y) in enumerate(((-8.6, 9.2), (8.6, 9.2), (-8.6, 3.8), (8.6, 3.8), (-8.6, -5.2), (8.6, -5.2))):
        pohon("POHON_%d" % (i + 1), x, y)
    buat_ruko()
    for i, x in enumerate((-5.4, -2.7, 0.0, 2.7, 5.4)):
        p = grup("POT_TANAMAN_%d" % (i + 1), (x, -12.6, -0.01))
        silinder("pot", 0.3, 0.45, (0, 0, 0.225), mat("#B5613B"), p, r2=0.4, bevel=0.03)
        bola("semak", 0.45, (0, 0, 0.72), mat("#3E9B3A", 0.85), p, sub=2)

    chibi("SOPIR_KUNING", (-3.9, 3.05, 0), 0.5, "#B23A3A", topi="#222222", lambai=True)
    chibi("PENUMPANG_ANTRI", (2.75, 3.15, 0), math.pi, "#3AA6A0", "#5A4636")
    chibi("PENUMPANG_ANTRI_2", (3.65, 2.8, 0), math.pi + 0.3, "#E7DFC8", "#2F4858")
    buat_dialog(karakter)

    kamera("CAM_UTAMA", (0, -19.0, 19.0), (0, -0.9, 0.0), 32)
    kamera("CAM_DIALOG", (-4.5, -11.2, 1.7), (-4.5, -6.5, 0.95), 37)
    kamera("CAM_WARUNG", (3.0, -12.4, 2.5), (4.55, -6.7, 1.4), 37)
    kamera("CAM_ANGKOT", (-0.5, -10.4, 3.8), (0, 0.4, 0.9), 30)
    buat_cahaya(malam)

def main():
    o = baca_argumen()
    bangun(o["mode"], o["karakter"], o["samples"])
    sc = bpy.context.scene
    if o["camera"] not in bpy.data.objects:
        raise SystemExit("Kamera tidak ada: " + o["camera"])
    sc.camera = bpy.data.objects[o["camera"]]
    sc.frame_set(o["frame"])
    if o["blend"]:
        bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(__import__("os").path.abspath(o["blend"])))
    if o["render"]:
        sc.render.filepath = __import__("os").path.abspath(o["render"])
        bpy.ops.render.render(write_still=True)
        print("Selesai:", sc.render.filepath)
    if o["anim"]:
        sc.render.filepath = __import__("os").path.abspath(o["anim"]) + "/f_"
        bpy.ops.render.render(animation=True)
        print("Animasi selesai:", sc.render.filepath)

if __name__ == "__main__":
    main()
