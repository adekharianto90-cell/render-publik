# -*- coding: utf-8 -*-
"""
KONDEKTUR HANTU - kereta Indonesia era 1990-an (satu karakter, kartun flat, horor vertikal)
Jalankan: Blender > Scripting > Open > Run Script
     atau: blender --python knd_kondektur_hantu.py

Teknik yang diterapkan (cari label [TEKNIK] di kode):
  1. Procedural Noise + Bump Mapping pada kain seragam
  2. Directional Shadow (lampu Sun)
  3. Emissive Bloom ringan pada wajah (emission + compositor Glare)
  4. Ambient Occlusion kontak (AO raycast ke vertex color + bayangan kontak di bawah sepatu)

Fungsi pose (panggil dari konsol Python setelah skrip dijalankan):
  pose_berdiri()            pose_melangkah(fase)      pose_menunjuk()
  pose_lubangi_tiket(tekan) bicara(buka)              animasi_bicara(awal, akhir)
  set_ghost_alpha(nilai)    keyframe_pose(frame)
"""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

# ---------------------------------------------------------------- PENGATURAN
GHOST_ALPHA = 0.30          # mengendalikan Alpha Principled BSDF SEMUA material karakter
TEBAL_OUTLINE = 0.011
EMISI_WAJAH = 1.25
LATAR_TRANSPARAN = False    # True = PNG ber-alpha, lantai jadi shadow catcher
POSE_AWAL = "berdiri"       # "berdiri", "melangkah", "menunjuk", "tiket"

NAMA_SCENE = "KND_SCENE"
NAMA_KOLEKSI = "KND_KOLEKSI"
TAG = "knd_dibuat_skrip"

R_KEPALA = 0.55
PUSAT_KEPALA = Vector((0.0, 0.0, 2.07))
R_TANGAN = 0.075
PJG_ATAS, PJG_BAWAH = 0.30, 0.30
PJG_PAHA, PJG_BETIS = 0.33, 0.33
TINGGI_PINGGUL = 0.78
BAWAH = Vector((0.0, 0.0, -1.0))


# ---------------------------------------------------------------- SCENE & KOLEKSI
def siapkan_scene():
    """Pakai scene sendiri, supaya kubus/kamera/pengaturan milik pengguna tidak diubah."""
    scene = bpy.data.scenes.get(NAMA_SCENE) or bpy.data.scenes.new(NAMA_SCENE)
    kol = bpy.data.collections.get(NAMA_KOLEKSI) or bpy.data.collections.new(NAMA_KOLEKSI)
    if kol.name not in scene.collection.children:
        scene.collection.children.link(kol)
    # hanya hapus objek yang dulu dibuat skrip ini
    for ob in list(kol.objects):
        if ob.get(TAG):
            data = ob.data
            bpy.data.objects.remove(ob, do_unlink=True)
            if data is not None and data.users == 0:
                bpy.data.batch_remove([data])
    for mat in list(bpy.data.materials):
        if mat.get(TAG) and mat.users == 0:
            bpy.data.materials.remove(mat)
    if bpy.context.window:
        bpy.context.window.scene = scene
    return scene, kol


SCENE, KOL = siapkan_scene()
MATERIAL = {}


# ---------------------------------------------------------------- MATERIAL
def linear(hex_warna):
    """Hex sRGB -> linear, agar warna tampil persis pada view transform Standard."""
    hasil = []
    for i in (0, 2, 4):
        c = int(hex_warna[i:i + 2], 16) / 255.0
        hasil.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*hasil, 1.0)


def set_input(node, nama, nilai):
    if nama in node.inputs:
        node.inputs[nama].default_value = nilai


def buat_material(nama, hex_warna, kain=False, emisi=0.0, hex_emisi=None, outline=False):
    mat = bpy.data.materials.new("KND_" + nama)
    mat[TAG] = True
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new

    keluar = N("ShaderNodeOutputMaterial")
    bsdf = N("ShaderNodeBsdfPrincipled")
    bsdf.name = "KND_BSDF"
    warna = linear(hex_warna)
    set_input(bsdf, "Base Color", warna)
    set_input(bsdf, "Roughness", 1.0 if outline else 0.85)
    set_input(bsdf, "Specular IOR Level", 0.0 if outline else 0.1)
    set_input(bsdf, "Alpha", GHOST_ALPHA)
    if emisi > 0:
        set_input(bsdf, "Emission Color", linear(hex_emisi or hex_warna))
        set_input(bsdf, "Emission Strength", emisi)

    if not outline:
        # [TEKNIK] Ambient Occlusion kontak: atribut "knd_ao" diisi oleh panggang_ao()
        atr = N("ShaderNodeAttribute")
        atr.attribute_name = "knd_ao"
        kali = N("ShaderNodeVectorMath")
        kali.operation = "SCALE"
        kali.inputs[0].default_value = warna[:3]
        L(atr.outputs["Fac"], kali.inputs["Scale"])
        L(kali.outputs["Vector"], bsdf.inputs["Base Color"])

    if kain:
        # [TEKNIK] Procedural Noise + Bump Mapping pada kain seragam
        koord = N("ShaderNodeTexCoord")
        noise = N("ShaderNodeTexNoise")
        set_input(noise, "Scale", 90.0)
        set_input(noise, "Detail", 3.0)
        bump = N("ShaderNodeBump")
        set_input(bump, "Strength", 0.35)
        set_input(bump, "Distance", 0.012)
        L(koord.outputs["Object"], noise.inputs["Vector"])
        L(noise.outputs["Fac"], bump.inputs["Height"])
        L(bump.outputs["Normal"], bsdf.inputs["Normal"])

    geo = N("ShaderNodeNewGeometry")
    bening = N("ShaderNodeBsdfTransparent")
    campur = N("ShaderNodeMixShader")
    if outline:
        # Outline aman Cycles: sisi belakang cangkang (Geometry Backfacing) = hitam,
        # sisi depan = transparan. Solidify membalik normal, jadi cangkang dekat kamera
        # terbaca "backfacing" dari sisi dalam. Transparent Depth menjaga agar cangkang
        # di BALIK badan hantu tidak menggelapkan / "menelan" badan.
        jalur = N("ShaderNodeLightPath")
        dangkal = N("ShaderNodeMath")
        dangkal.operation = "LESS_THAN"
        dangkal.inputs[1].default_value = 1.5
        pakai = N("ShaderNodeMath")
        pakai.operation = "MULTIPLY"
        balik = N("ShaderNodeMath")
        balik.operation = "SUBTRACT"
        balik.inputs[0].default_value = 1.0
        L(geo.outputs["Backfacing"], balik.inputs[1])
        L(jalur.outputs["Transparent Depth"], dangkal.inputs[0])
        L(balik.outputs[0], pakai.inputs[0])
        L(dangkal.outputs[0], pakai.inputs[1])
        L(pakai.outputs[0], campur.inputs["Fac"])
        L(bening.outputs[0], campur.inputs[1])
        L(bsdf.outputs[0], campur.inputs[2])
    else:
        # sisi belakang badan dibuat bening supaya hantu tidak tampak berlapis-lapis
        L(geo.outputs["Backfacing"], campur.inputs["Fac"])
        L(bsdf.outputs[0], campur.inputs[1])
        L(bening.outputs[0], campur.inputs[2])
    L(campur.outputs[0], keluar.inputs["Surface"])

    if hasattr(mat, "surface_render_method"):
        mat.surface_render_method = "BLENDED"
    MATERIAL[nama] = mat
    return mat


buat_material("Outline", "000000", outline=True)
buat_material("Kulit", "D9E2DC", emisi=EMISI_WAJAH * 0.12, hex_emisi="CFE8E4")
buat_material("Kepala", "E6EEEA", emisi=EMISI_WAJAH, hex_emisi="DDF3F0")
buat_material("Kemeja", "1F3F8F", kain=True)
buat_material("KerahManset", "2C55B5", kain=True)
buat_material("Celana", "17171D", kain=True)
buat_material("Topi", "1B2F70", kain=True)
buat_material("Dasi", "B3202C", kain=True)
buat_material("Tas", "8A4B22")
buat_material("Sepatu", "101014")
buat_material("Emas", "F2B21B", emisi=0.15)
buat_material("Hitam", "101016")
buat_material("Putih", "FFFFFF", emisi=1.0)
buat_material("Mulut", "4A1620")
buat_material("Kumis", "8C8F93")
buat_material("Kerut", "8E9B9C")
buat_material("Besi", "9AA7B4")
buat_material("Gagang", "C8312B")
buat_material("Tiket", "E8C98A")


# ---------------------------------------------------------------- PEMBUAT MESH
def pasang(nama, me, mat, induk=None, lokasi=(0, 0, 0), outline=True):
    ob = bpy.data.objects.new("KND_" + nama, me)
    ob[TAG] = True
    KOL.objects.link(ob)
    ob.parent = induk
    ob.location = Vector(lokasi)
    me.materials.append(MATERIAL[mat])
    if outline:
        me.materials.append(MATERIAL["Outline"])
        mod = ob.modifiers.new("KND_Outline", "SOLIDIFY")
        mod.thickness = TEBAL_OUTLINE
        mod.offset = 1.0
        mod.use_flip_normals = True
        mod.use_rim = False
        mod.material_offset = 1
    return ob


def kosong(nama, induk=None, lokasi=(0, 0, 0)):
    ob = bpy.data.objects.new("KND_" + nama, None)
    ob[TAG] = True
    ob.empty_display_size = 0.06
    ob.rotation_mode = "QUATERNION"
    KOL.objects.link(ob)
    ob.parent = induk
    ob.location = Vector(lokasi)
    return ob


def jadi_mesh(nama, verts, faces, halus=True, tutup=True):
    me = bpy.data.meshes.new("KND_" + nama)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if tutup:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    for p in me.polygons:
        p.use_smooth = halus
    me.update()
    return me


def loft(nama, cincin, seg=40, halus=True):
    """cincin = daftar (pusat, radius_x, radius_y), dari bawah ke atas; ujung ditutup."""
    verts, faces = [], []
    for pusat, rx, ry in cincin:
        for i in range(seg):
            a = math.tau * i / seg
            verts.append(Vector(pusat) + Vector((rx * math.cos(a), ry * math.sin(a), 0)))
    for k in range(len(cincin) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            a, b = k * seg, (k + 1) * seg
            faces.append((a + i, a + j, b + j, b + i))
    faces.append(tuple(reversed(range(seg))))
    faces.append(tuple(range((len(cincin) - 1) * seg, len(cincin) * seg)))
    return jadi_mesh(nama, verts, faces, halus)


def bola(nama, rx, ry, rz, seg=40, baris=24, potong_atas=None):
    """Elipsoid; potong_atas meratakan puncak (kepala pas di bawah topi, tidak menembus)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=baris, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * rx, v.co.y * ry, v.co.z * rz))
        if potong_atas is not None:
            v.co.z = min(v.co.z, potong_atas)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new("KND_" + nama)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def pipa(nama, titik, radius, seg=12):
    """Tabung mengikuti deretan titik; radius bisa satu angka atau daftar."""
    pts = [Vector(t) for t in titik]
    rad = radius if isinstance(radius, (list, tuple)) else [radius] * len(pts)
    verts, faces = [], []
    u = None
    for k, p in enumerate(pts):
        arah = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
        if u is None:
            u = arah.orthogonal().normalized()
        u = (u - arah * u.dot(arah)).normalized()
        w = arah.cross(u)
        for i in range(seg):
            a = math.tau * i / seg
            verts.append(p + (u * math.cos(a) + w * math.sin(a)) * rad[k])
    for k in range(len(pts) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
    faces.append(tuple(reversed(range(seg))))
    faces.append(tuple(range((len(pts) - 1) * seg, len(pts) * seg)))
    return jadi_mesh(nama, verts, faces)


def kotak(nama, ukuran, bevel=0.012):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * ukuran[0], v.co.y * ukuran[1], v.co.z * ukuran[2]))
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2,
                        affect="EDGES", profile=0.5)
    me = bpy.data.meshes.new("KND_" + nama)
    bm.to_mesh(me)
    bm.free()
    return me


# ---------------------------------------------------------------- BADAN
PROFIL_BADAN = [(0.93, 0.212, 0.155), (1.07, 0.210, 0.152), (1.25, 0.240, 0.168),
                (1.38, 0.255, 0.166), (1.455, 0.195, 0.135), (1.500, 0.085, 0.078)]


def depan_badan(x, z, jarak=0.007):
    """Titik di permukaan depan kemeja (karakter menghadap -Y)."""
    z = max(PROFIL_BADAN[0][0], min(PROFIL_BADAN[-1][0], z))
    for (z0, a0, b0), (z1, a1, b1) in zip(PROFIL_BADAN, PROFIL_BADAN[1:]):
        if z0 <= z <= z1:
            t = (z - z0) / (z1 - z0)
            a, b = a0 + (a1 - a0) * t, b0 + (b1 - b0) * t
            return Vector((x, -b * math.sqrt(max(0.0, 1 - (x / a) ** 2)) - jarak, z))


def tempel_badan(nama, mat, baris, kolom=6, jarak=0.007):
    """Lembaran menempel di kemeja; baris = (z, x_kiri, x_kanan) dari bawah ke atas."""
    halus = []
    for (z0, l0, r0), (z1, l1, r1) in zip(baris, baris[1:]):
        for s in range(5):
            t = s / 5
            halus.append((z0 + (z1 - z0) * t, l0 + (l1 - l0) * t, r0 + (r1 - r0) * t))
    halus.append(baris[-1])
    verts, faces = [], []
    for z, l, r in halus:
        for i in range(kolom + 1):
            verts.append(depan_badan(l + (r - l) * i / kolom, z, jarak))
    n = kolom + 1
    for k in range(len(halus) - 1):
        for i in range(kolom):
            a = k * n + i
            faces.append((a, a + 1, a + n + 1, a + n))
    me = jadi_mesh(nama, verts, faces, tutup=False)
    return pasang(nama, me, mat, PINGGUL, outline=False)


ROOT = kosong("ROOT")                       # origin di tanah, tengah badan (0,0,0)
PINGGUL = kosong("PINGGUL", ROOT)           # naik-turun badan saat melangkah


def elips(z, rx, ry):
    return ((0, 0, z), rx, ry)


pasang("Kemeja", loft("Kemeja", [elips(*p) for p in PROFIL_BADAN]), "Kemeja", PINGGUL)
pasang("Celana_Atas", loft("Celana_Atas", [elips(0.755, 0.19, 0.125), elips(0.80, 0.208, 0.148),
                                           elips(0.885, 0.210, 0.153)]), "Celana", PINGGUL)
pasang("Sabuk", loft("Sabuk", [elips(0.885, 0.218, 0.161), elips(0.93, 0.218, 0.161)]),
       "Hitam", PINGGUL)
pasang("Gesper", kotak("Gesper", (0.07, 0.018, 0.045), 0.006), "Emas", PINGGUL,
       (0, -0.170, 0.908), outline=False)
pasang("Leher", loft("Leher", [elips(1.495, 0.065, 0.062), elips(1.545, 0.065, 0.062)]),
       "Kulit", PINGGUL)

tempel_badan("Dasi", "Dasi", [(1.10, -0.004, 0.004), (1.15, -0.046, 0.046),
                              (1.40, -0.022, 0.022), (1.45, -0.034, 0.034),
                              (1.49, -0.026, 0.026)], jarak=0.012)
for s, sisi in ((1, "Kiri"), (-1, "Kanan")):
    tempel_badan("Kerah_" + sisi, "KerahManset",
                 [(1.385, s * 0.075, s * 0.080), (1.44, s * 0.036, s * 0.11),
                  (1.49, s * 0.030, s * 0.065)], jarak=0.016)
    tempel_badan("Saku_" + sisi, "KerahManset",
                 [(1.21, s * 0.075, s * 0.170), (1.30, s * 0.075, s * 0.170)])
tempel_badan("Lencana_Dada", "Emas", [(1.315, -0.160, -0.095), (1.345, -0.160, -0.095)],
             jarak=0.009)
for i, z in enumerate((0.965, 1.035)):
    pasang("Kancing_%d" % i, bola("Kancing", 0.014, 0.008, 0.014, 16, 10), "Emas",
           PINGGUL, depan_badan(0, z, 0.006), outline=False)

# tas kondektur di pinggang kiri karakter (+X), menempel di depan sabuk
pasang("Tas", kotak("Tas", (0.165, 0.085, 0.165), 0.028), "Tas", PINGGUL, (0.115, -0.207, 0.825))
pasang("Tas_Tutup", kotak("Tas_Tutup", (0.175, 0.022, 0.080), 0.009), "Tas", PINGGUL,
       (0.115, -0.262, 0.868))
pasang("Tas_Kancing", bola("Tas_Kancing", 0.017, 0.010, 0.017, 16, 10), "Emas", PINGGUL,
       (0.115, -0.280, 0.845), outline=False)


# ---------------------------------------------------------------- KEPALA & WAJAH
KEPALA = kosong("SENDI_KEPALA", PINGGUL, (0, 0, 1.52))
C = Vector((0, 0, PUSAT_KEPALA.z - 1.52))   # pusat kepala relatif terhadap leher
pasang("Kepala", bola("Kepala", R_KEPALA, R_KEPALA, R_KEPALA, 64, 40, potong_atas=0.36),
       "Kepala", KEPALA, C)


def wajah(x, dz, jarak=0.006):
    """Titik di permukaan depan kepala; dz relatif terhadap pusat kepala."""
    r = R_KEPALA + jarak
    return C + Vector((x, -math.sqrt(max(0.0, r * r - x * x - dz * dz)), dz))


def cakram_wajah(nama, mat, cx, cz, rx, rz, jarak, seg=28, ring=4):
    verts, faces = [wajah(cx, cz, jarak)], []
    for k in range(1, ring + 1):
        for i in range(seg):
            a = math.tau * i / seg
            f = k / ring
            verts.append(wajah(cx + rx * f * math.cos(a), cz + rz * f * math.sin(a), jarak))
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((0, 1 + i, 1 + j))
        for k in range(ring - 1):
            a, b = 1 + k * seg, 1 + (k + 1) * seg
            faces.append((a + i, b + i, b + j, a + j))
    me = jadi_mesh(nama, verts, faces, tutup=False)
    return pasang(nama, me, mat, KEPALA, outline=False)


def garis_wajah(nama, mat, titik2d, radius, jarak=0.008):
    pts = []
    for (x0, z0), (x1, z1) in zip(titik2d, titik2d[1:]):
        pts += [wajah(x0 + (x1 - x0) * s / 6, z0 + (z1 - z0) * s / 6, jarak) for s in range(6)]
    pts.append(wajah(*titik2d[-1], jarak))
    rad = [radius * (0.35 + 0.65 * math.sin(math.pi * i / (len(pts) - 1))) for i in range(len(pts))]
    return pasang(nama, pipa(nama, pts, rad, 8), mat, KEPALA, outline=False)


for s, sisi in ((1, "Kiri"), (-1, "Kanan")):
    cakram_wajah("Mata_" + sisi, "Hitam", s * 0.175, 0.000, 0.055, 0.068, 0.008)
    cakram_wajah("Kilau_" + sisi, "Putih", s * 0.158, 0.012, 0.013, 0.015, 0.014)
    # kelopak & alis: bagian dalam naik, luar turun = sedih
    garis_wajah("Kelopak_" + sisi, "Kerut",
                [(s * 0.105, 0.082), (s * 0.180, 0.070), (s * 0.255, 0.025)], 0.015, 0.018)
    garis_wajah("Alis_" + sisi, "Kumis",
                [(s * 0.075, 0.190), (s * 0.170, 0.160), (s * 0.285, 0.092)], 0.024)
    garis_wajah("Kantung_" + sisi, "Kerut",
                [(s * 0.115, -0.085), (s * 0.180, -0.105), (s * 0.250, -0.082)], 0.008)
    garis_wajah("Pipi_Kerut_" + sisi, "Kerut",
                [(s * 0.215, -0.170), (s * 0.255, -0.245), (s * 0.262, -0.320)], 0.007)
    garis_wajah("Kumis_" + sisi, "Kumis",
                [(s * 0.004, -0.170), (s * 0.075, -0.180), (s * 0.165, -0.232)], 0.019, 0.014)
garis_wajah("Kerut_Dahi_1", "Kerut", [(-0.15, 0.255), (0.0, 0.275), (0.15, 0.255)], 0.006)
garis_wajah("Hidung", "Kerut", [(-0.035, -0.115), (0.0, -0.090), (0.035, -0.115)], 0.009)


# ---------------------------------------------------------------- MULUT BICARA
def titik_mulut(buka, n=25, ring=4):
    """Bentuk mulut melengkung turun; buka 0 = garis tipis, 1 = terbuka lebar."""
    verts = []
    for k in range(ring + 1):
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            lebar = 0.120 - 0.030 * buka
            atas = -0.250 - 0.048 * u * u
            bawah = atas - 0.017 * (1 - u ** 6) - 0.115 * buka * (1 - u * u)
            verts.append(wajah(u * lebar, atas + (bawah - atas) * k / ring, 0.009))
    faces = []
    for k in range(ring):
        for i in range(n - 1):
            a = k * n + i
            faces.append((a, a + n, a + n + 1, a + 1))
    return verts, faces


_v, _f = titik_mulut(0.0)
MULUT = pasang("Mulut", jadi_mesh("Mulut", _v, _f, tutup=False), "Mulut", KEPALA, outline=False)
MULUT.shape_key_add(name="Basis", from_mix=False)
KUNCI_BICARA = MULUT.shape_key_add(name="Bicara", from_mix=False)
for i, co in enumerate(titik_mulut(1.0)[0]):
    KUNCI_BICARA.data[i].co = co


# ---------------------------------------------------------------- TOPI PETUGAS
def cincin_topi(z, r):
    return ((0, 0, C.z + z), r, r)


pasang("Topi_Pita", loft("Topi_Pita", [cincin_topi(0.362, 0.432), cincin_topi(0.475, 0.438)],
                         64, False), "Hitam", KEPALA)
pasang("Topi_Puncak", loft("Topi_Puncak", [cincin_topi(0.475, 0.445), cincin_topi(0.55, 0.505),
                                           cincin_topi(0.60, 0.490), cincin_topi(0.625, 0.40)],
                           64, False), "Topi", KEPALA)


def lidah_topi():
    n, verts, faces = 24, [], []
    for tebal in (0.0, 0.022):
        for i in range(n + 1):                       # tepi dalam menempel di pita
            a = math.radians(-145 + 110 * i / n)
            verts.append(Vector((0.434 * math.cos(a), 0.434 * math.sin(a), C.z + 0.362 + tebal)))
        for i in range(n + 1):                       # tepi luar menjulur ke depan
            a = math.radians(-145 + 110 * i / n)
            j = 0.434 + 0.155 * math.sin(math.pi * i / n) ** 0.6
            verts.append(Vector((j * math.cos(a), j * math.sin(a), C.z + 0.330 + tebal)))
    m = n + 1
    for i in range(n):
        d, l, D, Lr = i, m + i, 2 * m + i, 3 * m + i
        faces += [(d, l, l + 1, d + 1), (D, D + 1, Lr + 1, Lr),
                  (l, Lr, Lr + 1, l + 1), (d, d + 1, D + 1, D)]
    faces += [(0, 2 * m, 3 * m, m), (n, m + n, 3 * m + n, 2 * m + n)]
    pasang("Topi_Lidah", jadi_mesh("Topi_Lidah", verts, faces, False), "Hitam", KEPALA)


lidah_topi()
pasang("Lencana_Topi", bola("Lencana_Topi", 0.062, 0.016, 0.058, 24, 14), "Emas", KEPALA,
       (0, -0.450, C.z + 0.425))
pasang("Lencana_Inti", bola("Lencana_Inti", 0.025, 0.007, 0.025, 16, 10), "Dasi", KEPALA,
       (0, -0.470, C.z + 0.425), outline=False)


# ---------------------------------------------------------------- LENGAN (BERSIKU) & TANGAN
LENGAN = {}
for s, sisi in ((1, "L"), (-1, "R")):
    bahu_pos = Vector((s * 0.305, 0.0, 1.375))
    bahu = kosong("SENDI_BAHU_" + sisi, PINGGUL, bahu_pos)
    siku = kosong("SENDI_SIKU_" + sisi, bahu, (0, 0, -PJG_ATAS))
    tangan = kosong("SENDI_TANGAN_" + sisi, siku, (0, 0, -PJG_BAWAH))
    pasang("Bola_Bahu_" + sisi, bola("Bola_Bahu", 0.068, 0.068, 0.068, 24, 16), "Kemeja", bahu)
    pasang("Lengan_Atas_" + sisi, pipa("Lengan_Atas", [(0, 0, 0), (0, 0, -PJG_ATAS)], 0.045),
           "Kemeja", bahu)
    pasang("Bola_Siku_" + sisi, bola("Bola_Siku", 0.050, 0.050, 0.050, 20, 14), "KerahManset", siku)
    pasang("Lengan_Bawah_" + sisi, pipa("Lengan_Bawah", [(0, 0, 0), (0, 0, -PJG_BAWAH + 0.065)],
                                        0.036), "Kulit", siku)
    pasang("Tangan_" + sisi, bola("Tangan", R_TANGAN, R_TANGAN, R_TANGAN, 32, 20), "Kulit", tangan)
    LENGAN[sisi] = (bahu_pos, bahu, siku, tangan)

TELUNJUK = pasang("Telunjuk_L", pipa("Telunjuk", [(0, 0, -0.062), (0, 0, -0.165)], [0.026, 0.021]),
                  "Kulit", LENGAN["L"][3])


# ---------------------------------------------------------------- PELUBANG TIKET (tangan kanan)
# Koordinat lokal tangan: -Y = arah moncong. Dua gagang menjepit bola tangan dari atas
# dan bawah (bersinggungan, tidak menembus), jari melingkar di samping, jempol di atas.
T_R = LENGAN["R"][3]
r_gagang = 0.015
h = R_TANGAN + r_gagang - 0.001
for s, nm in ((1, "Atas"), (-1, "Bawah")):
    pasang("Pelubang_Gagang_" + nm,
           pipa("Gagang", [(0, 0.070, s * h), (0, 0.0, s * h), (0, -0.065, s * h),
                           (0, -0.120, s * 0.022)], r_gagang), "Gagang", T_R)
pasang("Pelubang_Poros", bola("Poros", 0.030, 0.030, 0.038, 20, 14), "Besi", T_R, (0, -0.128, 0))
RAHANG = {}
for s, nm in ((1, "Atas"), (-1, "Bawah")):
    poros = kosong("SENDI_RAHANG_" + nm, T_R, (0, -0.128, 0))
    pasang("Pelubang_Rahang_" + nm,
           pipa("Rahang", [(0, -0.015, s * 0.010), (0, -0.055, s * 0.022), (0, -0.105, s * 0.016)],
                [0.017, 0.015, 0.012]), "Besi", poros)
    RAHANG[s] = poros
for k, y in enumerate((-0.030, 0.012)):
    lengkung = []
    for i in range(13):
        a = math.radians(84 - 168 * i / 12)
        rr = R_TANGAN + 0.012
        lengkung.append((-rr * math.cos(a), y, rr * math.sin(a)))
    pasang("Jari_%d" % k, pipa("Jari", lengkung, 0.017), "Kulit", T_R)
pasang("Jempol_R", bola("Jempol", 0.028, 0.040, 0.022, 20, 14), "Kulit", T_R,
       (0.012, -0.018, h + 0.022))

# tiket: hanya tampak pada pose melubangi, dijepit tangan kiri
T_L = LENGAN["L"][3]
TIKET = pasang("Tiket", kotak("Tiket", (0.190, 0.125, 0.006), 0.0), "Tiket", T_L)
TIKET_GARIS = pasang("Tiket_Garis", kotak("Tiket_Garis", (0.150, 0.014, 0.002), 0.0), "Dasi",
                     TIKET, (0, 0.028, 0.0045), outline=False)
LUBANG = pasang("Tiket_Lubang", bola("Lubang", 0.011, 0.011, 0.0015, 16, 8), "Hitam",
                TIKET, (-0.070, -0.015, 0.004), outline=False)
JEMPOL_L = pasang("Jempol_L", bola("Jempol_Kiri", 0.028, 0.040, 0.020, 20, 14), "Kulit", T_L)


# ---------------------------------------------------------------- KAKI
KAKI = {}


def mesh_sepatu():
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1.0)
    for v in bm.verts:
        # sol rata di z = -0.12 (lokal pergelangan), puncak di z = +0.012
        v.co = Vector((v.co.x * 0.092, v.co.y * 0.145 - 0.045, max(v.co.z, 0.0) * 0.132 - 0.120))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    me = bpy.data.meshes.new("KND_Sepatu")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


for s, sisi in ((1, "L"), (-1, "R")):
    pinggul = kosong("SENDI_PINGGUL_" + sisi, PINGGUL, (s * 0.105, 0, TINGGI_PINGGUL))
    lutut = kosong("SENDI_LUTUT_" + sisi, pinggul, (0, 0, -PJG_PAHA))
    mata_kaki = kosong("SENDI_KAKI_" + sisi, lutut, (0, 0, -PJG_BETIS))
    pasang("Paha_" + sisi, pipa("Paha", [(0, 0, 0), (0, 0, -PJG_PAHA)], 0.078, 20), "Celana", pinggul)
    pasang("Lutut_" + sisi, bola("Lutut", 0.078, 0.078, 0.078, 24, 16), "Celana", lutut)
    pasang("Betis_" + sisi, pipa("Betis", [(0, 0, 0), (0, 0, -PJG_BETIS)], [0.076, 0.066], 20),
           "Celana", lutut)
    sepatu = pasang("Sepatu_" + sisi, mesh_sepatu(), "Sepatu", mata_kaki)
    KAKI[sisi] = (pinggul, lutut, mata_kaki, sepatu)


# ---------------------------------------------------------------- AMBIENT OCCLUSION KONTAK
def panggang_ao(jarak=0.10, sampel=24, kuat=0.55):
    """[TEKNIK] Ambient Occlusion kontak: raycast antar bagian, disimpan di "knd_ao".
    Dihitung di Python (bukan node AO) agar cangkang outline tidak ikut menggelapkan."""
    bpy.context.view_layer.update()
    daftar = [o for o in KOL.objects if o.type == "MESH" and o.get(TAG)
              and o.name != "KND_Lantai" and not o.name.startswith("KND_Kontak")]
    verts, faces = [], []
    for ob in daftar:
        if ob.hide_render:
            continue
        awal = len(verts)
        verts += [ob.matrix_world @ v.co for v in ob.data.vertices]
        faces += [[awal + i for i in p.vertices] for p in ob.data.polygons]
    bvh = BVHTree.FromPolygons(verts, faces)
    acak = random.Random(7)
    arah = []
    while len(arah) < sampel:
        d = Vector((acak.uniform(-1, 1), acak.uniform(-1, 1), acak.uniform(-1, 1)))
        if 0.1 < d.length <= 1:
            arah.append(d.normalized())
    for ob in daftar:
        me = ob.data
        atr = me.attributes.get("knd_ao") or me.attributes.new("knd_ao", "FLOAT", "POINT")
        normal = [Vector(n.vector) for n in me.vertex_normals]
        putar = ob.matrix_world.to_3x3()
        nilai = []
        for v, n in zip(me.vertices, normal):
            n = (putar @ n).normalized()
            p = ob.matrix_world @ v.co + n * 0.004
            kena = 0.0
            for d in arah:
                d = d if d.dot(n) >= 0 else -d
                jauh = bvh.ray_cast(p, d, jarak)[3]
                if jauh is not None:
                    kena += 1.0 - jauh / jarak
            # kepala glowing dibiarkan lebih bersih
            faktor = kuat * (0.35 if ob.name == "KND_Kepala" else 1.0)
            nilai.append(1.0 - min(1.0, 1.8 * kena / sampel) * faktor)
        atr = me.attributes["knd_ao"]
        atr.data.foreach_set("value", nilai)
        me.update()


def buat_kontak(nama):
    """Bayangan kontak lembut di bawah sepatu (bagian dari [TEKNIK] AO kontak)."""
    mat = bpy.data.materials.new("KND_" + nama)
    mat[TAG] = True
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    koord, panjang = N("ShaderNodeTexCoord"), N("ShaderNodeVectorMath")
    panjang.operation = "LENGTH"
    peta = N("ShaderNodeMapRange")
    for nm, val in (("From Min", 0.35), ("From Max", 1.0), ("To Min", GHOST_ALPHA), ("To Max", 0.0)):
        set_input(peta, nm, val)
    bsdf = N("ShaderNodeBsdfPrincipled")
    bsdf.name = "KND_BSDF"
    set_input(bsdf, "Base Color", (0, 0, 0, 1))
    set_input(bsdf, "Specular IOR Level", 0.0)
    keluar = N("ShaderNodeOutputMaterial")
    L(koord.outputs["Object"], panjang.inputs[0])
    L(panjang.outputs["Value"], peta.inputs["Value"])
    L(peta.outputs["Result"], bsdf.inputs["Alpha"])   # puncak alpha = GHOST_ALPHA
    L(bsdf.outputs[0], keluar.inputs["Surface"])
    MATERIAL[nama] = mat
    n = 32
    verts = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n), 0) for i in range(n)]
    me = jadi_mesh(nama, verts, [tuple(range(n))], False, tutup=False)
    ob = pasang(nama, me, nama, ROOT, outline=False)
    ob.scale = (0.14, 0.20, 1)
    return ob


KONTAK = {"L": buat_kontak("Kontak_L"), "R": buat_kontak("Kontak_R")}


# ---------------------------------------------------------------- POSE
def arah_ke(v):
    return BAWAH.rotation_difference(Vector(v).normalized())


def atur_lengan(sisi, target, siku_ke, putar_tangan=None):
    """IK dua tulang: tangan menuju target, siku menekuk ke arah siku_ke."""
    bahu_pos, bahu, siku, tangan = LENGAN[sisi]
    d = Vector(target) - bahu_pos
    jarak = max(0.12, min(d.length, PJG_ATAS + PJG_BAWAH - 0.001))
    u = d.normalized()
    a = (PJG_ATAS ** 2 - PJG_BAWAH ** 2 + jarak ** 2) / (2 * jarak)
    t = math.sqrt(max(0.0, PJG_ATAS ** 2 - a * a))
    k = Vector(siku_ke)
    k = (k - u * k.dot(u)).normalized()
    pos_siku = bahu_pos + u * a + k * t
    pos_tangan = bahu_pos + u * jarak
    q_atas = arah_ke(pos_siku - bahu_pos)
    q_bawah = arah_ke(pos_tangan - pos_siku)
    bahu.rotation_quaternion = q_atas
    siku.rotation_quaternion = q_atas.inverted() @ q_bawah
    q_dunia = putar_tangan if putar_tangan is not None else q_bawah
    tangan.rotation_quaternion = q_bawah.inverted() @ q_dunia
    return pos_tangan


def atur_kaki(sudut):
    """sudut = {sisi: (ayun_paha, tekuk_lutut)} radian. Sepatu selalu rata, telapak di z=0."""
    X = Vector((1, 0, 0))
    turun = {}
    for sisi, (ayun, tekuk) in sudut.items():
        pinggul, lutut, mata_kaki, _ = KAKI[sisi]
        q1 = Quaternion(X, -ayun)                   # ayun positif = maju (-Y)
        q2 = Quaternion(X, tekuk)
        pinggul.rotation_quaternion = q1
        lutut.rotation_quaternion = q2
        mata_kaki.rotation_quaternion = (q1 @ q2).inverted()
        p_lutut = q1 @ Vector((0, 0, -PJG_PAHA))
        p_kaki = p_lutut + (q1 @ q2) @ Vector((0, 0, -PJG_BETIS))
        turun[sisi] = (TINGGI_PINGGUL + p_kaki.z - 0.120, p_kaki.y)
    geser = min(z for z, _ in turun.values())
    PINGGUL.location.z = -geser
    for sisi, (z, y) in turun.items():
        s = 1 if sisi == "L" else -1
        KONTAK[sisi].location = (s * 0.105, y - 0.045, -0.001)
        KONTAK[sisi].hide_render = KONTAK[sisi].hide_viewport = (z - geser) > 0.02


def tampil(obj, ya):
    obj.hide_render = not ya
    obj.hide_viewport = not ya


def keadaan_dasar():
    KEPALA.rotation_quaternion = Quaternion()
    atur_kaki({"L": (0, 0), "R": (0, 0)})
    for ob in (TELUNJUK, TIKET, TIKET_GARIS, LUBANG, JEMPOL_L):
        tampil(ob, False)
    atur_rahang(0.0)


def atur_rahang(tekan):
    for s, poros in RAHANG.items():
        poros.rotation_quaternion = Quaternion((1, 0, 0), -s * 0.13 * (1.0 - tekan))


def tangan_kanan_santai(y=-0.06, z=0.86):
    # pelubang tiket menghadap depan agak ke luar
    atur_lengan("R", (-0.455, y, z), (-0.6, 0.8, 0), Quaternion((0, 0, 1), -0.35))


def pose_berdiri(bake=True):
    keadaan_dasar()
    atur_lengan("L", (0.43, -0.02, 0.84), (0.7, 0.7, 0))
    tangan_kanan_santai()
    KEPALA.rotation_quaternion = Quaternion((0, 1, 0), 0.05)
    if bake:
        panggang_ao()


def pose_melangkah(fase=math.pi / 2, bake=True):
    """fase 0..2pi = satu siklus jalan di tempat (geser KND_ROOT untuk berpindah)."""
    keadaan_dasar()
    a = 0.38 * math.sin(fase)
    angkat = math.cos(fase)
    atur_kaki({"L": (a, 0.7 * max(0.0, angkat)), "R": (-a, 0.7 * max(0.0, -angkat))})
    atur_lengan("L", (0.43, 0.55 * a, 0.87), (0.6, 0.8, 0))
    tangan_kanan_santai(y=-0.55 * a - 0.02, z=0.88)
    if bake:
        panggang_ao()


def pose_menunjuk(bake=True):
    keadaan_dasar()
    atur_lengan("L", (0.70, -0.44, 1.28), (0.2, 0.2, -1))
    tangan_kanan_santai()
    tampil(TELUNJUK, True)
    KEPALA.rotation_quaternion = Quaternion((0, 0, 1), 0.20)
    if bake:
        panggang_ao()


def pose_lubangi_tiket(tekan=1.0, bake=True):
    """tekan 0 = rahang terbuka, 1 = tiket terlubangi."""
    keadaan_dasar()
    pos_kanan = Vector((-0.155, -0.38, 1.10))
    putar = Quaternion((0, 0, 1), math.radians(62))      # moncong mengarah ke kanan layar
    atur_lengan("R", pos_kanan, (-1, 0.3, -0.5), putar)
    # ujung kiri tiket berada di antara rahang (y lokal -0.20 dari pusat tangan kanan)
    jepit = pos_kanan + putar @ Vector((0, -0.205, 0))
    pusat_tiket = jepit + Vector((0.080, 0.0, 0.0))
    pos_kiri = pusat_tiket + Vector((0.145, 0.015, -0.020))
    pos_kiri = atur_lengan("L", pos_kiri, (1, 0.3, -0.5), Quaternion())
    TIKET.location = pusat_tiket - pos_kiri
    TIKET.rotation_euler = (0, 0, 0)
    JEMPOL_L.location = (-0.062, -0.012, 0.012)
    atur_rahang(tekan)
    for ob in (TIKET, TIKET_GARIS, JEMPOL_L):
        tampil(ob, True)
    tampil(LUBANG, tekan > 0.8)
    KEPALA.rotation_quaternion = Quaternion((1, 0, 0), 0.10)
    if bake:
        panggang_ao()


# ---------------------------------------------------------------- BICARA, ALPHA, ANIMASI
def bicara(buka=1.0, frame=None):
    """buka 0 = mulut tertutup, 1 = terbuka. Isi frame untuk membuat keyframe."""
    KUNCI_BICARA.value = max(0.0, min(1.0, buka))
    if frame is not None:
        KUNCI_BICARA.keyframe_insert("value", frame=frame)


def animasi_bicara(awal=1, akhir=72, langkah=3):
    acak = random.Random(1990)
    for f in range(awal, akhir, langkah):
        bicara(acak.choice((0.0, 0.25, 0.55, 0.9, 0.4)), f)
    bicara(0.0, akhir)


def set_ghost_alpha(nilai=0.30):
    global GHOST_ALPHA
    GHOST_ALPHA = max(0.0, min(1.0, nilai))
    for mat in MATERIAL.values():
        bsdf = mat.node_tree.nodes["KND_BSDF"]
        if bsdf.inputs["Alpha"].is_linked:                 # bayangan kontak
            peta = bsdf.inputs["Alpha"].links[0].from_node
            peta.inputs["To Min"].default_value = GHOST_ALPHA
        else:
            bsdf.inputs["Alpha"].default_value = GHOST_ALPHA
    # pengaturan transparansi Cycles: banyak lapisan hantu butuh bounce transparan tinggi
    SCENE.cycles.transparent_max_bounces = 64 if GHOST_ALPHA < 1.0 else 16


def keyframe_pose(frame):
    """Rekam pose saat ini (AO tidak dianimasikan, memakai hasil panggang terakhir)."""
    for ob in KOL.objects:
        if not ob.get(TAG):
            continue
        if ob.type == "EMPTY" and ob != ROOT:
            ob.keyframe_insert("rotation_quaternion", frame=frame)
            ob.keyframe_insert("location", frame=frame)
        elif ob.type == "MESH":
            ob.keyframe_insert("hide_render", frame=frame)
            ob.keyframe_insert("hide_viewport", frame=frame)
            if ob in (TIKET, JEMPOL_L) or ob in KONTAK.values():
                ob.keyframe_insert("location", frame=frame)


# ---------------------------------------------------------------- PANGGUNG, LAMPU, KAMERA, RENDER
def panggung():
    r = SCENE.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, 100
    r.film_transparent = LATAR_TRANSPARAN
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA" if LATAR_TRANSPARAN else "RGB"
    SCENE.cycles.samples = 96
    SCENE.cycles.use_denoising = True
    # palette kartun tidak bergeser: Standard, bukan AgX/ACES
    SCENE.view_settings.view_transform = "Standard"
    SCENE.view_settings.look = "None"
    SCENE.view_settings.exposure = 0.0
    SCENE.view_settings.gamma = 1.0

    dunia = bpy.data.worlds.get("KND_Dunia") or bpy.data.worlds.new("KND_Dunia")
    dunia.use_nodes = True
    bg = next(n for n in dunia.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = linear("1C2230")
    bg.inputs["Strength"].default_value = 1.0
    SCENE.world = dunia

    buat_material_lantai = bpy.data.materials.new("KND_Lantai")
    buat_material_lantai[TAG] = True
    buat_material_lantai.use_nodes = True
    b = next(n for n in buat_material_lantai.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    set_input(b, "Base Color", linear("56607A"))
    set_input(b, "Roughness", 1.0)
    set_input(b, "Specular IOR Level", 0.0)
    me = jadi_mesh("Lantai", [(-8, -8, 0), (8, -8, 0), (8, 8, 0), (-8, 8, 0)], [(0, 1, 2, 3)],
                   False, tutup=False)
    me.materials.append(buat_material_lantai)
    lantai = bpy.data.objects.new("KND_Lantai", me)
    lantai[TAG] = True
    lantai.location.z = -0.002
    lantai.is_shadow_catcher = LATAR_TRANSPARAN
    KOL.objects.link(lantai)

    # [TEKNIK] Directional Shadow: satu matahari dari kiri-atas-depan
    for nama, energi, sudut, warna, bayang in (
            ("Matahari", 3.0, (48, 0, -38), (1.0, 0.95, 0.88), True),
            ("Isi", 0.7, (65, 0, 55), (0.55, 0.70, 1.0), False)):
        lampu = bpy.data.lights.new("KND_" + nama, "SUN")
        lampu.energy, lampu.color, lampu.angle = energi, warna, math.radians(3)
        lampu.use_shadow = bayang
        ob = bpy.data.objects.new("KND_" + nama, lampu)
        ob[TAG] = True
        ob.rotation_euler = [math.radians(a) for a in sudut]
        KOL.objects.link(ob)

    kam = bpy.data.cameras.new("KND_Kamera")
    kam.lens, kam.sensor_fit, kam.sensor_height = 70.0, "VERTICAL", 32.0
    ob = bpy.data.objects.new("KND_Kamera", kam)
    ob[TAG] = True
    ob.location = (0, -8.0, 1.75)
    arah = Vector((0, 0, 1.38)) - ob.location
    ob.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    KOL.objects.link(ob)
    SCENE.camera = ob


def pasang_bloom():
    """[TEKNIK] Emissive Bloom ringan pada wajah: emission kepala + Glare ambang tinggi.
    Mendukung Blender 4.x (scene.node_tree) dan 5.x (compositing_node_group)."""
    SCENE.render.use_compositing = True
    baru = hasattr(SCENE, "compositing_node_group")
    if baru:
        nt = bpy.data.node_groups.get("KND_Komposit") or \
            bpy.data.node_groups.new("KND_Komposit", "CompositorNodeTree")
    else:
        SCENE.use_nodes = True
        nt = SCENE.node_tree
    nt.nodes.clear()                        # aman: ini compositor milik KND_SCENE
    lapis = nt.nodes.new("CompositorNodeRLayers")
    lapis.scene = SCENE
    glare = nt.nodes.new("CompositorNodeGlare")
    glare.name = "KND_Bloom"
    if "Type" in glare.inputs:              # Blender 5.x
        glare.inputs["Type"].default_value = "Bloom"
    else:
        try:
            glare.glare_type = "BLOOM"
        except TypeError:
            glare.glare_type = "FOG_GLOW"
    # ambang rendah karena emission ikut diredam GHOST_ALPHA
    for nama, val, atribut in (("Threshold", 0.30, "threshold"), ("Strength", 0.35, None),
                               ("Size", 0.45, None)):
        if nama in glare.inputs:
            glare.inputs[nama].default_value = val
        elif atribut:
            setattr(glare, atribut, val)
        elif nama == "Strength":
            glare.mix = -0.65
        else:
            glare.size = 7
    if baru:
        nt.interface.clear()
        nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        keluar = nt.nodes.new("NodeGroupOutput")
        SCENE.compositing_node_group = nt
    else:
        keluar = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(lapis.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], keluar.inputs["Image"])


panggung()
pasang_bloom()
set_ghost_alpha(GHOST_ALPHA)
{"berdiri": pose_berdiri, "melangkah": pose_melangkah,
 "menunjuk": pose_menunjuk, "tiket": pose_lubangi_tiket}[POSE_AWAL]()
bicara(0.0)
bpy.app.driver_namespace.update({f.__name__: f for f in (
    pose_berdiri, pose_melangkah, pose_menunjuk, pose_lubangi_tiket,
    bicara, animasi_bicara, set_ghost_alpha, keyframe_pose)})

print("KND_KONDEKTUR_SELESAI")
