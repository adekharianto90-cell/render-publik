# -*- coding: utf-8 -*-
"""
Karung beras & karung tepung chibi untuk set warteg.
Target: Blender 4.5 (Eevee), portrait 720x1280. Prosedural, tanpa file eksternal.
Jalankan: Scripting > Open > Run Script.
"""
import math
import random

import bpy
import bmesh
from mathutils.bvhtree import BVHTree

# =====================================================================
# PENGATURAN
# =====================================================================
HAPUS_SCENE = True          # False = tambahkan karung ke scene yang sudah ada
BUAT_STUDIO = True          # lantai, kamera, lampu, render settings
RENDER_OTOMATIS = False     # True = langsung render ke PATH_RENDER
PATH_RENDER = "//karung_warteg.png"

N_SEG = 96                  # jumlah titik keliling karung

# Ukuran dasar karung 25 kg: (lebar, tebal, tinggi) dalam meter, skala chibi
DIMENSI_25KG = (0.36, 0.22, 0.50)
DIMENSI_TEPUNG_25KG = (0.32, 0.21, 0.46)

WARNA = {
    "putih": (0.78, 0.77, 0.72),
    "cokelat": (0.42, 0.23, 0.09),
    "merah": (0.55, 0.025, 0.018),
    "biru": (0.015, 0.09, 0.36),
    "hijau": (0.02, 0.22, 0.07),
    "kuning": (0.85, 0.52, 0.02),
    "krem": (0.85, 0.76, 0.55),
}


def ambil_warna(w):
    """Terima nama warna di WARNA atau tuple (r, g, b)."""
    if isinstance(w, str):
        return WARNA[w]
    return tuple(w[:3])


# =====================================================================
# MATERIAL
# =====================================================================
_CACHE_MAT = {}


def _set_input(node, nama, nilai):
    if nama in node.inputs:
        node.inputs[nama].default_value = nilai


def _material_dasar(nama, warna, kasar, kilap=0.25):
    mat = bpy.data.materials.new(nama)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    _set_input(bsdf, "Base Color", (*warna, 1.0))
    _set_input(bsdf, "Roughness", kasar)
    _set_input(bsdf, "Specular IOR Level", kilap)
    mat.diffuse_color = (*warna, 1.0)
    return mat, bsdf


def mat_polos(warna, kasar=0.7):
    kunci = ("polos", warna, kasar)
    if kunci not in _CACHE_MAT:
        _CACHE_MAT[kunci] = _material_dasar("Polos", warna, kasar)[0]
    return _CACHE_MAT[kunci]


def _ramp(nt, gelap, terang, posisi=(0.0, 1.0)):
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = posisi
    e[0].color = (*gelap, 1.0)
    e[1].color = (*terang, 1.0)
    return ramp


def mat_anyaman(warna):
    """Anyaman pita plastik: pola selang-seling lewat UV (satuan meter)."""
    kunci = ("anyaman", warna)
    if kunci in _CACHE_MAT:
        return _CACHE_MAT[kunci]
    mat, bsdf = _material_dasar("Anyaman_Plastik", warna, 0.42, 0.4)
    nt = mat.node_tree
    link = nt.links.new
    lebar_pita = 0.012

    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    pisah = nt.nodes.new("ShaderNodeSeparateXYZ")
    link(uv.outputs["UV"], pisah.inputs[0])

    def matematika(operasi, a=None, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = operasi
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                link(v, n.inputs[i])
        return n.outputs[0]

    k = math.pi / lebar_pita
    pita_u = matematika("ABSOLUTE", matematika("SINE", matematika("MULTIPLY", pisah.outputs["X"], k)))
    pita_v = matematika("ABSOLUTE", matematika("SINE", matematika("MULTIPLY", pisah.outputs["Y"], k)))
    catur = nt.nodes.new("ShaderNodeTexChecker")
    link(uv.outputs["UV"], catur.inputs["Vector"])
    _set_input(catur, "Scale", 1.0 / lebar_pita)
    fac = catur.outputs["Fac"]
    tinggi = matematika(
        "ADD",
        matematika("MULTIPLY", pita_u, fac),
        matematika("MULTIPLY", pita_v, matematika("SUBTRACT", 1.0, fac)),
    )
    ramp = _ramp(nt, tuple(c * 0.72 for c in warna), warna, (0.1, 0.8))
    link(tinggi, ramp.inputs["Fac"])
    link(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    _set_input(bump, "Strength", 0.45)
    _set_input(bump, "Distance", 0.003)
    link(tinggi, bump.inputs["Height"])
    link(bump.outputs["Normal"], bsdf.inputs["Normal"])
    _CACHE_MAT[kunci] = mat
    return mat


def mat_serat(nama, warna, skala, gelap=0.8, bump_kuat=0.35, kasar=0.85):
    """Noise halus: serat kertas, tepung, beras, lantai."""
    kunci = (nama, warna, skala)
    if kunci in _CACHE_MAT:
        return _CACHE_MAT[kunci]
    mat, bsdf = _material_dasar(nama, warna, kasar, 0.2)
    nt = mat.node_tree
    link = nt.links.new
    koord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    _set_input(noise, "Scale", skala)
    _set_input(noise, "Detail", 4.0)
    link(koord.outputs["Object"], noise.inputs["Vector"])
    ramp = _ramp(nt, tuple(c * gelap for c in warna), warna, (0.3, 0.7))
    link(noise.outputs["Fac"], ramp.inputs["Fac"])
    link(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    _set_input(bump, "Strength", bump_kuat)
    _set_input(bump, "Distance", 0.004)
    link(noise.outputs["Fac"], bump.inputs["Height"])
    link(bump.outputs["Normal"], bsdf.inputs["Normal"])
    _CACHE_MAT[kunci] = mat
    return mat


def mat_beras():
    return mat_serat("Beras", (0.83, 0.80, 0.68), 90.0, 0.82, 0.6, 0.6)


def mat_tepung():
    return mat_serat("Tepung", (0.86, 0.84, 0.78), 35.0, 0.9, 0.3, 0.95)


# =====================================================================
# GEOMETRI
# =====================================================================
class Bagian:
    """Data mesh sebelum dijadikan objek Blender."""

    def __init__(self, nama, mat, halus=True):
        self.nama, self.mat, self.halus = nama, mat, halus
        self.v, self.f, self.uv = [], [], []

    def muka(self, idx, uv=None):
        self.f.append(list(idx))
        if uv is None:
            uv = [(self.v[i][0], self.v[i][1]) for i in idx]
        self.uv.append(list(uv))


def halus01(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def interpolasi(tabel, t):
    """Interpolasi mulus pada daftar (t, nilai1, nilai2, ...)."""
    if t <= tabel[0][0]:
        return tabel[0][1:]
    for a, b in zip(tabel, tabel[1:]):
        if t <= b[0]:
            s = (t - a[0]) / (b[0] - a[0])
            s = s * 0.5 + halus01(s) * 0.5
            return tuple(x + (y - x) * s for x, y in zip(a[1:], b[1:]))
    return tabel[-1][1:]


def superelips(th, a, b, n):
    c, s = math.cos(th), math.sin(th)
    return (a * math.copysign(abs(c) ** (2.0 / n), c),
            b * math.copysign(abs(s) ** (2.0 / n), s))


def sudut(j):
    # mulai dari belakang supaya sambungan UV tidak terlihat
    return math.pi / 2 + 2 * math.pi * j / N_SEG


def kerut(th, t, fase, kuat):
    """Lekukan acak halus (meter), nol di dasar agar tetap menapak rata."""
    p1, p2, p3 = fase
    nilai = (math.sin(3 * th + 7 * t + p1) * 0.5
             + math.sin(7 * th - 13 * t + p2) * 0.3
             + math.sin(11 * th + 23 * t + p3) * 0.2)
    return nilai * kuat * halus01(t / 0.18)


def kulit(bagian, cincin):
    """Sambungkan daftar cincin (masing-masing N_SEG titik) menjadi permukaan."""
    awal = len(bagian.v)
    keliling = 0.0
    tengah = cincin[len(cincin) // 2]
    for j in range(N_SEG):
        keliling += math.dist(tengah[j], tengah[(j + 1) % N_SEG])
    du = keliling / N_SEG
    jarak_v = [0.0]
    for r0, r1 in zip(cincin, cincin[1:]):
        jarak_v.append(jarak_v[-1] + math.dist(r0[0], r1[0]))
    for r in cincin:
        bagian.v.extend(r)
    for i in range(len(cincin) - 1):
        for j in range(N_SEG):
            k = (j + 1) % N_SEG
            a = awal + i * N_SEG
            b = a + N_SEG
            bagian.muka(
                (a + j, a + k, b + k, b + j),
                ((j * du, jarak_v[i]), ((j + 1) * du, jarak_v[i]),
                 ((j + 1) * du, jarak_v[i + 1]), (j * du, jarak_v[i + 1])),
            )
    return awal


def tutup(bagian, awal, indeks_cincin, menghadap_atas):
    idx = [awal + indeks_cincin * N_SEG + j for j in range(N_SEG)]
    if not menghadap_atas:
        idx.reverse()
    bagian.muka(idx)


class Bentuk:
    """Fungsi permukaan luar satu karung."""

    def __init__(self, w, d, h, profil, n, fase, kuat_kerut, geser_y=0.0):
        self.a, self.b, self.h = w / 2, d / 2, h
        self.profil, self.n, self.fase = profil, n, fase
        self.kuat, self.geser_y = kuat_kerut, geser_y

    def titik(self, th, t, offset=0.0, z=None):
        sx, sy = interpolasi(self.profil, t)
        d = kerut(th, t, self.fase, self.kuat) + offset
        a = max(0.002, self.a * sx + d)
        b = max(0.002, self.b * sy + d * min(1.0, sy * 2.0))
        x, y = superelips(th, a, b, self.n)
        y += self.geser_y * self.b * halus01((t - 0.55) / 0.45)
        return (x, y, self.h * t if z is None else z)

    def cincin(self, t, offset=0.0, z=None):
        return [self.titik(sudut(j), t, offset, z) for j in range(N_SEG)]


def badan(bentuk, mat, terbuka, t_isi):
    """Dasar rata di z=0, dinding, lalu tutup atas atau dinding dalam."""
    bagian = Bagian("Badan", mat)
    cincin = []
    dasar = bentuk.cincin(0.0)
    for f in (0.04, 0.35, 0.65, 0.88):
        cincin.append([(x * f, y * f, 0.0) for x, y, _ in dasar])
    jumlah = 48
    for i in range(jumlah + 1):
        cincin.append(bentuk.cincin(i / jumlah))
    if terbuka:
        bawah = t_isi - 0.08
        for i in range(9):
            t = 1.0 - (1.0 - bawah) * i / 8
            cincin.append(bentuk.cincin(t, -0.010))
    awal = kulit(bagian, cincin)
    tutup(bagian, awal, 0, False)
    if not terbuka:
        tutup(bagian, awal, len(cincin) - 1, True)
    return bagian


def bibir_lipat(bentuk, mat):
    """Bibir karung terbuka yang digulung keluar."""
    bagian = Bagian("Bibir", mat)
    h = bentuk.h
    urutan = [(-0.052, 0.003), (-0.050, 0.017), (-0.028, 0.025), (-0.004, 0.023),
              (0.012, 0.012), (0.013, -0.001), (0.004, -0.012), (-0.008, -0.013)]
    cincin = []
    for dz, off in urutan:
        ring = []
        for j in range(N_SEG):
            th = sudut(j)
            gelombang = 0.006 * math.sin(5 * th + bentuk.fase[0])
            ring.append(bentuk.titik(th, 1.0, off, h + dz + gelombang))
        cincin.append(ring)
    kulit(bagian, cincin)
    return bagian


def isi_karung(bentuk, mat, t_isi, rng, butiran):
    """Permukaan beras/tepung di dalam karung, sedikit lebih kecil dari dinding."""
    bagian = Bagian("Isi", mat)
    tepi = bentuk.cincin(t_isi, -0.0115)
    puncak = bentuk.h * 0.05
    z0 = bentuk.h * t_isi

    def tinggi(x, y, r):
        acak = 0.004 * math.sin(55 * x + 3) * math.sin(48 * y + 1)
        return z0 + puncak * (1 - r * r) + acak * (1 - r)

    fraksi = [1.0, 0.92, 0.8, 0.66, 0.5, 0.34, 0.18, 0.03]
    cincin = []
    for r in fraksi:
        cincin.append([(x * r, y * r, tinggi(x * r, y * r, r)) for x, y, _ in tepi])
    awal = kulit(bagian, cincin)
    tutup(bagian, awal, len(cincin) - 1, True)
    hasil = [bagian]
    if butiran:
        g = Bagian("Butiran", mat, halus=False)
        for _ in range(butiran):
            x, y, _z = tepi[rng.randrange(N_SEG)]
            r = math.sqrt(rng.random()) * 0.88
            px, py = x * r, y * r
            butir(g, (px, py, tinggi(px, py, r) + 0.0025), rng)
        hasil.append(g)
    return hasil


def butir(bagian, pusat, rng, p=0.0075, l=0.0032):
    """Satu butir beras (oktahedron lonjong)."""
    x, y, z = pusat
    a = rng.uniform(0, math.pi)
    ux, uy = math.cos(a), math.sin(a)
    n = len(bagian.v)
    bagian.v.extend([
        (x + ux * p, y + uy * p, z), (x - uy * l, y + ux * l, z),
        (x - ux * p, y - uy * p, z), (x + uy * l, y - ux * l, z),
        (x, y, z + l), (x, y, z - l),
    ])
    for i in range(4):
        j = (i + 1) % 4
        bagian.muka((n + i, n + j, n + 4))
        bagian.muka((n + j, n + i, n + 5))


def kotak(bagian, pusat, ukuran, miring=0.0):
    """Kotak kecil; miring = rotasi pada sumbu Y (radian)."""
    cx, cy, cz = pusat
    hx, hy, hz = (u / 2 for u in ukuran)
    n = len(bagian.v)
    c, s = math.cos(miring), math.sin(miring)
    for dx, dy, dz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                       (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
        x, y, z = dx * hx, dy * hy, dz * hz
        bagian.v.append((cx + x * c - z * s, cy + y, cz + x * s + z * c))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
              (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bagian.muka([n + i for i in f])


def lipatan_jahit(bentuk, mat, mat_benang):
    """Lipatan atas gepeng beserta deretan jahitan depan dan belakang."""
    band = Bagian("Lipatan_Atas", mat)
    jahit = Bagian("Jahitan", mat_benang, halus=False)
    h = bentuk.h
    sx, _sy = interpolasi(bentuk.profil, 1.0)
    lebar = bentuk.a * sx * 1.02
    cy = bentuk.geser_y * bentuk.b
    tb, tinggi, nx, nz = 0.013, 0.052, 40, 6

    def permukaan(u, v, sisi):
        x = -lebar + 2 * lebar * u
        gel = 0.004 * math.sin(14 * u + bentuk.fase[1]) * v
        z = h - 0.008 + tinggi * v + 0.005 * math.sin(9 * u + bentuk.fase[2]) * v
        tebal = tb * (1.0 - 0.3 * v)
        return (x, cy + gel + sisi * tebal, z)

    grid = {}
    for s in (-1, 1):
        for i in range(nx + 1):
            for k in range(nz + 1):
                grid[s, i, k] = len(band.v)
                band.v.append(permukaan(i / nx, k / nz, s))

    def q(a, b, c, d, balik):
        idx = [grid[a], grid[b], grid[c], grid[d]]
        if balik:
            idx.reverse()
        uv = [(band.v[i][0], band.v[i][2]) for i in idx]
        band.muka(idx, uv)

    for i in range(nx):
        for k in range(nz):
            for s in (-1, 1):
                q((s, i, k), (s, i + 1, k), (s, i + 1, k + 1), (s, i, k + 1), s > 0)
        q((-1, i, nz), (-1, i + 1, nz), (1, i + 1, nz), (1, i, nz), False)
        q((-1, i, 0), (-1, i + 1, 0), (1, i + 1, 0), (1, i, 0), True)
    for k in range(nz):
        q((-1, 0, k), (-1, 0, k + 1), (1, 0, k + 1), (1, 0, k), False)
        q((-1, nx, k), (-1, nx, k + 1), (1, nx, k + 1), (1, nx, k), True)

    jumlah = max(8, int(2 * lebar / 0.024))
    for m in range(jumlah):
        u = (m + 0.5) / jumlah
        for s in (-1, 1):
            x, y, z = permukaan(u, 0.5, s)
            kotak(jahit, (x, y + s * 0.0022, z), (0.017, 0.004, 0.005), 0.5)
    return [band, jahit]


def proyeksi(pohon, x, z, jarak):
    """Titik di permukaan depan karung, digeser keluar sejauh jarak."""
    lok = pohon.ray_cast((x, -5.0, z), (0.0, 1.0, 0.0))[0]
    if lok is None:
        raise RuntimeError("Label keluar dari badan karung di x=%.3f z=%.3f" % (x, z))
    return (x, lok[1] - jarak, z)


def panel(pohon, mat, lebar, z0, z1, jarak, nama="Panel_Label"):
    """Bidang label bersudut bulat yang mengikuti lengkung karung."""
    bagian = Bagian(nama, mat)
    nx, nz = 40, 32
    tinggi = z1 - z0
    r = min(lebar, tinggi) * 0.12
    for k in range(nz + 1):
        z = z0 + tinggi * k / nz
        tepi = min(z - z0, z1 - z)
        potong = 0.0
        if tepi < r:
            potong = r - math.sqrt(max(0.0, r * r - (r - tepi) ** 2))
        setengah = lebar / 2 - potong
        for i in range(nx + 1):
            x = -setengah + 2 * setengah * i / nx
            bagian.v.append(proyeksi(pohon, x, z, jarak))
    for k in range(nz):
        for i in range(nx):
            a = k * (nx + 1) + i
            b = a + nx + 1
            bagian.muka((a, a + 1, b + 1, b))
    return bagian


def teks_menempel(pohon, mat, isi, cz, maks_lebar, maks_tinggi, jarak):
    """Teks dibuat jadi mesh, dipaskan ke kotak, lalu ditempel ke permukaan."""
    kurva = bpy.data.curves.new("teks_sementara", "FONT")
    kurva.body = isi
    kurva.size = 1.0
    kurva.align_x = "CENTER"
    kurva.align_y = "CENTER"
    kurva.offset = 0.014
    obj = bpy.data.objects.new("teks_sementara", kurva)
    bpy.context.scene.collection.objects.link(obj)
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(kurva)

    if len(me.vertices) == 0:
        bpy.data.meshes.remove(me)
        raise RuntimeError("Teks label kosong: %r" % isi)

    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    skala = min(maks_lebar / (max(xs) - min(xs)), maks_tinggi / (max(ys) - min(ys)))
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices:
        v.co.x = (v.co.x - mx) * skala
        v.co.y = (v.co.y - my) * skala

    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for _ in range(5):
        panjang = [e for e in bm.edges if e.calc_length() > 0.012]
        if not panjang:
            break
        bmesh.ops.subdivide_edges(bm, edges=panjang, cuts=1)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.verts.ensure_lookup_table()
    bm.verts.index_update()

    bagian = Bagian("Teks_" + isi, mat, halus=False)
    for v in bm.verts:
        bagian.v.append(proyeksi(pohon, v.co.x, cz + v.co.y, jarak))
    for f in bm.faces:
        bagian.muka([v.index for v in f.verts])
    bm.free()
    bpy.data.meshes.remove(me)
    return bagian


def pasang_label(bentuk, tubuh, baris, warna_panel, warna_teks, t0, t1):
    """Panel + beberapa baris teks. baris = [(teks, porsi_tinggi), ...]."""
    pohon = BVHTree.FromPolygons(tubuh.v, tubuh.f)
    z0, z1 = bentuk.h * t0, bentuk.h * t1
    lebar = bentuk.a * 1.50
    hasil = [panel(pohon, mat_polos(warna_panel, 0.55), lebar, z0, z1, 0.0030)]
    mat_t = mat_polos(warna_teks, 0.6)
    tepi = (z1 - z0) * 0.08
    atas = z1 - tepi
    ruang = (z1 - z0) - 2 * tepi
    total = sum(p for _, p in baris)
    for isi, porsi in baris:
        tinggi = ruang * porsi / total
        hasil.append(teks_menempel(pohon, mat_t, isi, atas - tinggi / 2,
                                   lebar * 0.86, tinggi * 0.80, 0.0068))
        atas -= tinggi
    return hasil


# =====================================================================
# PERAKITAN
# =====================================================================
def buat_objek(bagian, nama_induk, induk, koleksi):
    me = bpy.data.meshes.new(nama_induk + "_" + bagian.nama)
    me.from_pydata(bagian.v, [], bagian.f)
    me.update()
    lapis = me.uv_layers.new(name="UVMap")
    for poli, uvs in zip(me.polygons, bagian.uv):
        for li, uv in zip(poli.loop_indices, uvs):
            lapis.data[li].uv = uv
        poli.use_smooth = bagian.halus
    me.materials.append(bagian.mat)
    obj = bpy.data.objects.new(me.name, me)
    koleksi.objects.link(obj)
    obj.parent = induk
    return obj


def rakit(nama, daftar, lokasi, rotasi):
    """Buat induk (Empty) + objek. rotasi = putaran sumbu Z dalam derajat."""
    koleksi = bpy.data.collections.get("Karung_Warteg")
    if koleksi is None:
        koleksi = bpy.data.collections.new("Karung_Warteg")
        bpy.context.scene.collection.children.link(koleksi)
    induk = bpy.data.objects.new(nama, None)
    induk.empty_display_size = 0.1
    koleksi.objects.link(induk)
    induk.location = lokasi
    induk.rotation_euler = (0.0, 0.0, math.radians(rotasi))
    for bagian in daftar:
        buat_objek(bagian, induk.name, induk, koleksi)
    return induk


def rebahkan(daftar):
    """Rebahkan terlentang (label ke atas), pusatkan, dan tempelkan ke z=0."""
    for b in daftar:
        b.v = [(x, z, -y) for x, y, z in b.v]
    semua = [p for b in daftar for p in b.v]
    cx = (max(p[0] for p in semua) + min(p[0] for p in semua)) / 2
    cy = (max(p[1] for p in semua) + min(p[1] for p in semua)) / 2
    zmin = min(p[2] for p in semua)
    for b in daftar:
        b.v = [(x - cx, y - cy, z - zmin) for x, y, z in b.v]


def buat_karung_beras(ukuran_kg=25, warna="putih", teks_label="BERAS",
                      varian="tegak", lokasi=(0.0, 0.0, 0.0), rotasi=0.0,
                      skala=1.0, warna_label="merah", warna_teks="putih",
                      seed=None):
    """
    varian: "tegak" (terjahit), "terbuka" (berisi beras), "tergeletak".
    warna : nama di WARNA atau (r, g, b). rotasi: derajat sumbu Z.
    """
    if varian not in ("tegak", "terbuka", "tergeletak"):
        raise ValueError("varian harus 'tegak', 'terbuka', atau 'tergeletak'")
    rng = random.Random(int(ukuran_kg * 100) if seed is None else seed)
    f = (ukuran_kg / 25.0) ** (1.0 / 3.0) * skala
    w, d, h = (v * f for v in DIMENSI_25KG)
    fase = tuple(rng.uniform(0, 6.28) for _ in range(3))
    terbuka = varian == "terbuka"

    if terbuka:
        profil = [(0.00, 0.80, 0.70), (0.06, 0.93, 0.90), (0.18, 1.00, 1.02),
                  (0.38, 1.02, 1.08), (0.60, 0.97, 0.98), (0.82, 0.90, 0.86),
                  (1.00, 0.92, 0.88)]
    else:
        profil = [(0.00, 0.80, 0.68), (0.06, 0.93, 0.89), (0.18, 1.00, 1.02),
                  (0.38, 1.02, 1.10), (0.60, 0.98, 0.98), (0.78, 0.92, 0.72),
                  (0.91, 0.84, 0.34), (1.00, 0.82, 0.07)]
    geser = 0.45 if varian == "tergeletak" else 0.0
    bentuk = Bentuk(w, d, h, profil, 3.1, fase, 0.0065 * f, geser)

    c = ambil_warna(warna)
    anyam = mat_anyaman(c)
    t_isi = 0.90
    tubuh = badan(bentuk, anyam, terbuka, t_isi)
    if varian == "tergeletak":
        # punggung karung menjadi rata karena tertekan lantai
        batas = bentuk.b * 0.80
        tubuh.v = [(x, min(y, batas), z) for x, y, z in tubuh.v]

    daftar = [tubuh]
    berat = "%g kg" % ukuran_kg
    baris = [(t, 1.7) for t in teks_label.split("\n")] + [(berat, 1.0)]
    daftar += pasang_label(bentuk, tubuh, baris, ambil_warna(warna_label),
                           ambil_warna(warna_teks), 0.20, 0.64)

    if terbuka:
        daftar.append(bibir_lipat(bentuk, anyam))
        daftar += isi_karung(bentuk, mat_beras(), t_isi, rng, 420)
    else:
        daftar += lipatan_jahit(bentuk, anyam, mat_polos(ambil_warna("merah"), 0.6))

    if varian == "tergeletak":
        rebahkan(daftar)

    nama = "Karung_Beras_%gkg_%s" % (ukuran_kg, varian)
    return rakit(nama, daftar, lokasi, rotasi)


def buat_karung_tepung(ukuran_kg=25, warna="cokelat", teks_label="TEPUNG\nTERIGU",
                       varian="utuh", lokasi=(0.0, 0.0, 0.0), rotasi=0.0,
                       skala=1.0, warna_label="biru", warna_teks="putih",
                       seed=None):
    """
    varian: "utuh" (tertutup) atau "terbuka". warna: "cokelat", "putih",
    atau (r, g, b). rotasi: derajat sumbu Z.
    """
    if varian not in ("utuh", "terbuka"):
        raise ValueError("varian harus 'utuh' atau 'terbuka'")
    rng = random.Random(int(ukuran_kg * 100) + 7 if seed is None else seed)
    f = (ukuran_kg / 25.0) ** (1.0 / 3.0) * skala
    w, d, h = (v * f for v in DIMENSI_TEPUNG_25KG)
    fase = tuple(rng.uniform(0, 6.28) for _ in range(3))
    terbuka = varian == "terbuka"

    if terbuka:
        profil = [(0.00, 0.90, 0.84), (0.05, 0.98, 0.96), (0.30, 1.02, 1.07),
                  (0.60, 1.00, 1.01), (0.85, 0.97, 0.93), (1.00, 0.99, 0.97)]
    else:
        profil = [(0.00, 0.90, 0.84), (0.05, 0.98, 0.96), (0.30, 1.02, 1.07),
                  (0.60, 1.00, 1.01), (0.85, 0.96, 0.87), (1.00, 0.92, 0.50)]
    bentuk = Bentuk(w, d, h, profil, 5.0, fase, 0.0032 * f)

    c = ambil_warna(warna)
    kertas = mat_serat("Kertas", c, 45.0, 0.84, 0.3, 0.88)
    t_isi = 0.89
    tubuh = badan(bentuk, kertas, terbuka, t_isi)
    daftar = [tubuh]
    baris = [(t, 1.35) for t in teks_label.split("\n")]
    baris.append(("%g kg" % ukuran_kg, 0.9))
    daftar += pasang_label(bentuk, tubuh, baris, ambil_warna(warna_label),
                           ambil_warna(warna_teks), 0.17, 0.72)

    if terbuka:
        daftar.append(bibir_lipat(bentuk, kertas))
        daftar += isi_karung(bentuk, mat_tepung(), t_isi, rng, 0)
    else:
        lipat = Bagian("Lipatan_Kertas", kertas, halus=False)
        sx, sy = interpolasi(profil, 1.0)
        lebar, tebal = bentuk.a * sx * 1.96, bentuk.b * sy * 1.9
        tb = 0.012 * f
        kotak(lipat, (0.0, 0.0, h + tb / 2), (lebar, tebal, tb))
        kotak(lipat, (0.0, tebal * 0.12, h + tb * 1.5), (lebar * 0.97, tebal * 0.55, tb))
        daftar.append(lipat)
        benang = Bagian("Jahitan", mat_polos(ambil_warna("merah"), 0.6), halus=False)
        jumlah = max(5, int(lebar / 0.024))
        for m in range(jumlah):
            x = -lebar * 0.45 + lebar * 0.9 * m / (jumlah - 1)
            kotak(benang, (x, -tebal * 0.33, h + tb + 0.0012), (0.011, 0.004, 0.0024))
        daftar.append(benang)

    nama = "Karung_Tepung_%gkg_%s" % (ukuran_kg, varian)
    return rakit(nama, daftar, lokasi, rotasi)


def buat_beras_tumpah(lokasi=(0.0, 0.0, 0.0), radius=0.11, tinggi=0.045,
                      jumlah_butir=380, seed=5):
    """Gundukan kecil beras dengan butiran tersebar di lantai."""
    rng = random.Random(seed)
    gunung = Bagian("Gundukan", mat_beras())
    fraksi = [1.0, 0.9, 0.75, 0.58, 0.4, 0.22, 0.03]
    fase = rng.uniform(0, 6.28)

    def jari(th):
        return radius * (1 + 0.13 * math.sin(3 * th + fase) + 0.07 * math.sin(7 * th))

    cincin = []
    for r in fraksi:
        z = 0.001 + tinggi * (1 - r) ** 1.1 * (1 + 0.4 * r)
        cincin.append([(jari(sudut(j)) * r * math.cos(sudut(j)),
                        jari(sudut(j)) * r * math.sin(sudut(j)) * 0.8, z)
                       for j in range(N_SEG)])
    awal = kulit(gunung, cincin)
    tutup(gunung, awal, len(cincin) - 1, True)

    sebar = Bagian("Butiran_Tumpah", mat_beras(), halus=False)
    for _ in range(jumlah_butir):
        th = rng.uniform(0, 2 * math.pi)
        r = 0.65 + 1.25 * rng.random() ** 2
        x = jari(th) * r * math.cos(th)
        y = jari(th) * r * math.sin(th) * 0.8
        z = 0.0032
        if r < 1.0:
            z += 0.001 + tinggi * (1 - r) ** 1.1 * (1 + 0.4 * r)
        butir(sebar, (x, y, z), rng)
    return rakit("Beras_Tumpah", [gunung, sebar], lokasi, 0.0)


# =====================================================================
# STUDIO: SCENE, LANTAI, KAMERA, LAMPU, RENDER
# =====================================================================
def bersihkan_scene():
    if bpy.context.object is not None and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for koleksi in list(bpy.data.collections):
        bpy.data.collections.remove(koleksi)
    for data in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
                 bpy.data.cameras, bpy.data.lights):
        for item in list(data):
            if item.users == 0:
                data.remove(item)
    _CACHE_MAT.clear()


def buat_lantai():
    lantai = Bagian("Lantai", mat_serat("Lantai_Semen", (0.23, 0.17, 0.12), 9.0,
                                        0.82, 0.15, 0.9), halus=False)
    u = 12.0
    lantai.v = [(-u, -u, 0.0), (u, -u, 0.0), (u, u, 0.0), (-u, u, 0.0)]
    lantai.muka((0, 1, 2, 3))
    buat_objek(lantai, "Studio", None, bpy.context.scene.collection)


def titik_batas(induk_list):
    """Titik-titik dunia semua objek, dihitung dari lokasi & rotasi induk."""
    hasil = []
    for induk in induk_list:
        a = induk.rotation_euler[2]
        c, s = math.cos(a), math.sin(a)
        ox, oy, oz = induk.location
        titik = []
        for anak in induk.children:
            for v in anak.data.vertices:
                x, y, z = v.co
                titik.append((ox + x * c - y * s, oy + x * s + y * c, oz + z))
        hasil.append(titik)
    return hasil


def cek_tumpang_tindih(induk_list, grup):
    """Peringatkan bila kotak batas dua karung saling memotong."""
    kotak_batas = []
    for titik in grup:
        kotak_batas.append([(min(p[i] for p in titik), max(p[i] for p in titik))
                            for i in range(3)])
    masalah = 0
    for i in range(len(grup)):
        for j in range(i + 1, len(grup)):
            a, b = kotak_batas[i], kotak_batas[j]
            if all(a[k][0] < b[k][1] and b[k][0] < a[k][1] for k in range(3)):
                print("PERINGATAN bertumpuk:", induk_list[i].name, induk_list[j].name)
                masalah += 1
    for induk, k in zip(induk_list, kotak_batas):
        print("%-36s z_min = %.4f" % (induk.name, k[2][0]))
    return masalah


def buat_kamera(titik, elevasi=38.0, lensa=70.0, margin=1.10):
    """Kamera portrait; jaraknya dihitung agar semua titik masuk bingkai."""
    el = math.radians(elevasi)
    depan = (0.0, math.cos(el), -math.sin(el))
    atas = (0.0, math.sin(el), math.cos(el))
    pusat = [(min(p[i] for p in titik) + max(p[i] for p in titik)) / 2
             for i in range(3)]
    tan_v = 18.0 / lensa
    tan_h = tan_v * 720.0 / 1280.0
    jarak = 0.0
    for p in titik:
        r = [p[i] - pusat[i] for i in range(3)]
        maju = sum(r[i] * depan[i] for i in range(3))
        naik = sum(r[i] * atas[i] for i in range(3))
        jarak = max(jarak, abs(r[0]) * margin / tan_h - maju,
                    abs(naik) * margin / tan_v - maju)
    data = bpy.data.cameras.new("Kamera_Karung")
    data.lens = lensa
    data.sensor_fit = "VERTICAL"
    data.sensor_height = 36.0
    cam = bpy.data.objects.new("Kamera_Karung", data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = tuple(pusat[i] - depan[i] * jarak for i in range(3))
    cam.rotation_euler = (math.radians(90.0 - elevasi), 0.0, 0.0)
    bpy.context.scene.camera = cam


def buat_lampu():
    scene = bpy.context.scene

    def lampu(nama, jenis, energi, warna, lokasi, rotasi, ukuran=None):
        data = bpy.data.lights.new(nama, jenis)
        data.energy = energi
        data.color = warna
        if ukuran is not None and jenis == "AREA":
            data.size = ukuran
        if jenis == "SUN":
            data.angle = math.radians(12)
        obj = bpy.data.objects.new(nama, data)
        scene.collection.objects.link(obj)
        obj.location = lokasi
        obj.rotation_euler = tuple(math.radians(a) for a in rotasi)

    lampu("Matahari", "SUN", 2.2, (1.0, 0.93, 0.82), (-2, -2, 3), (46, 0, -35))
    lampu("Isi", "AREA", 14.0, (0.78, 0.86, 1.0), (1.8, -1.4, 1.5), (65, 0, 52), 1.5)
    lampu("Tepi", "AREA", 18.0, (1.0, 0.85, 0.65), (0.6, 2.0, 1.8), (-55, 0, -15), 1.0)

    world = scene.world or bpy.data.worlds.new("Dunia")
    scene.world = world
    world.use_nodes = True
    latar = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    latar.inputs["Color"].default_value = (0.62, 0.52, 0.40, 1.0)
    latar.inputs["Strength"].default_value = 0.55


def atur_render():
    scene = bpy.context.scene
    for mesin in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = mesin
            break
        except TypeError:
            continue
    r = scene.render
    r.resolution_x, r.resolution_y = 720, 1280
    r.resolution_percentage = 100
    r.image_settings.file_format = "PNG"
    r.filepath = PATH_RENDER
    for nama, nilai in (("taa_render_samples", 64), ("use_shadows", True)):
        if hasattr(scene.eevee, nama):
            setattr(scene.eevee, nama, nilai)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.1


# =====================================================================
# CONTOH SCENE - ubah pemanggilan di sini
# =====================================================================
def utama():
    if HAPUS_SCENE:
        bersihkan_scene()

    karung = [
        # baris belakang
        buat_karung_beras(50, "putih", "BERAS", "tegak", (-0.36, 0.98, 0), 8),
        buat_karung_beras(25, "putih", "BERAS", "tegak", (0.19, 0.95, 0), -7,
                          warna_label="hijau"),
        buat_karung_tepung(1, "putih", "TEPUNG\nTERIGU", "utuh",
                           (0.42, -0.22, 0), -10, warna_label="merah"),
        # baris tengah
        buat_karung_beras(25, "putih", "BERAS", "terbuka", (-0.40, 0.14, 0), 10),
        buat_karung_tepung(25, "cokelat", "TEPUNG\nTERIGU", "utuh",
                           (0.05, 0.18, 0), -4),
        buat_karung_tepung(25, "putih", "TEPUNG\nTERIGU", "terbuka",
                           (0.47, 0.08, 0), -12),
        # baris depan
        buat_karung_beras(50, "putih", "BERAS", "tergeletak", (-0.24, -0.66, 0), 28),
        buat_beras_tumpah((0.36, -0.56, 0.0)),
    ]

    if BUAT_STUDIO:
        buat_lantai()
        grup = titik_batas(karung)
        cek_tumpang_tindih(karung, grup)
        buat_kamera([p for g in grup for p in g])
        buat_lampu()
        atur_render()
        if RENDER_OTOMATIS:
            bpy.ops.render.render(write_still=True)
    print("Selesai: %d aset karung dibuat." % len(karung))
    return karung


if __name__ == "__main__":
    utama()
