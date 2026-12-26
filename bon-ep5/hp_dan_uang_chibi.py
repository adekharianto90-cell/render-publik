# -*- coding: utf-8 -*-
"""
hp_dan_uang_chibi.py  --  Prop seri chibi: HP smartphone + uang rupiah mainan
Blender 4.5, headless, Eevee, 720x1280, prosedural tanpa file eksternal.

  blender -b --factory-startup -P hp_dan_uang_chibi.py -- --mode semua --still semua.png
  blender -b --factory-startup -P hp_dan_uang_chibi.py -- --mode hp --still hp.png --malam
  blender -b --factory-startup -P hp_dan_uang_chibi.py -- --mode hp --varian panggilan --still call.png --frame 9
  blender -b --factory-startup -P hp_dan_uang_chibi.py -- --mode uang --still uang.png --frame 50
  blender -b --factory-startup -P hp_dan_uang_chibi.py -- --mode amplop --still amplop.png --frame 70 --blend amplop.blend

Satuan meter. Semua prop rebah di bidang XY, muka menghadap +Z.
Uang kertas dibuat sebagai uang mainan bergaya kartun (tanpa potret, lambang,
atau detail pengaman).
"""
import argparse
import math
import os
import sys

import bmesh
import bpy

MEJA_Z = 0.45          # tinggi permukaan meja (karakter +-1,1 m)
FPS = 24
FRAME_AKHIR = 120

# Ukuran HP
HP_L, HP_P, HP_T = 0.077, 0.160, 0.011     # lebar, panjang, tebal
HP_TONJOL = 0.001                          # tonjolan kamera + bantalan sudut
HP_BIBIR = 0.0009                          # bibir casing di atas bodi

# Ukuran uang
UANG_W = 0.065
UANG_PITCH = 0.00065   # jarak antar lembar bertumpuk (tebal lembar 0,0006)
UANG_SETENGAH = 0.0003

# nominal: (panjang, warna dasar, warna tinta)
PECAHAN = {
    100000: (0.151, (226, 92, 92), (128, 22, 36)),     # merah
    50000:  (0.149, (90, 145, 214), (18, 50, 112)),    # biru
    20000:  (0.147, (104, 176, 108), (20, 82, 46)),    # hijau
    10000:  (0.145, (163, 122, 196), (70, 30, 108)),   # ungu
    5000:   (0.143, (190, 140, 96), (96, 54, 24)),     # cokelat
    2000:   (0.141, (168, 172, 176), (62, 68, 76)),    # abu
}


# ------------------------------------------------------------------ material
def _linear(c):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def mat(nama, rgb, kasar=0.55, logam=0.0):
    m = bpy.data.materials.get(nama)
    if m:
        return m
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = _linear(rgb)
    b.inputs["Roughness"].default_value = kasar
    b.inputs["Metallic"].default_value = logam
    m.diffuse_color = _linear(rgb)
    return m


def mat_nyala(nama, rgb, kuat=1.0):
    """Material menyala (layar HP): warna tetap terbaca siang/malam."""
    m = bpy.data.materials.get(nama)
    if m:
        return m
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    keluar = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.name = "Emisi"
    em.inputs["Color"].default_value = _linear(rgb)
    em.inputs["Strength"].default_value = kuat
    nt.links.new(em.outputs["Emission"], keluar.inputs["Surface"])
    m.diffuse_color = _linear(rgb)
    return m


def L(rgb):
    return mat_nyala("Layar_%02x%02x%02x" % rgb, rgb)


# ------------------------------------------------------------------ objek
def link(obj, induk=None, lokasi=(0, 0, 0)):
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = induk
    obj.location = lokasi
    return obj


def kosong(nama, induk=None, lokasi=(0, 0, 0), ukuran=0.01):
    e = bpy.data.objects.new(nama, None)
    e.empty_display_size = ukuran
    return link(e, induk, lokasi)


def outline_bulat(w, h, r, cx=0.0, cy=0.0, seg=5):
    """Titik persegi membulat, urutan berlawanan jarum jam."""
    r = min(r, w / 2 - 1e-6, h / 2 - 1e-6)
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        ox, oy = cx + sx * (w / 2 - r), cy + sy * (h / 2 - r)
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts


def outline_bulatan(cx, cy, r, n=28):
    return [(cx + r * math.cos(2 * math.pi * i / n),
             cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


class Rakit:
    """Kumpulkan banyak bentuk menjadi satu mesh multi-material."""

    def __init__(self):
        self.v, self.f, self.fm, self.mats = [], [], [], []

    def _idx(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def tambah(self, verts, faces, m):
        n, i = len(self.v), self._idx(m)
        self.v.extend(verts)
        for f in faces:
            self.f.append([n + k for k in f])
            self.fm.append(i)

    def prisma(self, outline, z0, z1, m):
        n = len(outline)
        v = [(x, y, z0) for x, y in outline] + [(x, y, z1) for x, y in outline]
        f = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n
            f.append([i, j, j + n, i + n])
        self.tambah(v, f, m)

    def kotak(self, x0, x1, y0, y1, z0, z1, m):
        self.prisma([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, m)

    def cincin(self, cx, cy, r_luar, r_dalam, z0, z1, m, n=36):
        v = []
        for r, z in ((r_luar, z0), (r_luar, z1), (r_dalam, z1), (r_dalam, z0)):
            v += [(x, y, z) for x, y in outline_bulatan(cx, cy, r, n)]
        f = []
        for k in range(4):
            a, b = k * n, ((k + 1) % 4) * n
            for i in range(n):
                j = (i + 1) % n
                f.append([a + i, a + j, b + j, b + i])
        self.tambah(v, f, m)

    def teks(self, isi, x, y, z, lebar_maks, tinggi_maks, m,
             rata="tengah", balik=False):
        """Teks rata di permukaan. Lebar & tinggi huruf DIUKUR lalu diskalakan
        agar tidak pernah keluar dari bidang lebar_maks x tinggi_maks."""
        cu = bpy.data.curves.new("tmp_teks", type="FONT")
        cu.body = isi
        cu.size = 1.0
        ob = bpy.data.objects.new("tmp_teks", cu)
        bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        verts = [tuple(p.co) for p in me.vertices]
        faces = [list(p.vertices) for p in me.polygons]
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
        bpy.data.meshes.remove(me)
        if not verts:
            return
        xs = [p[0] for p in verts]
        ys = [p[1] for p in verts]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        s = min(lebar_maks / w, tinggi_maks / h)
        mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        geser = {"tengah": 0.0, "kiri": w * s / 2, "kanan": -w * s / 2}[rata]
        hasil = []
        for p in verts:
            px = (p[0] - mx) * s + geser
            py = (p[1] - my) * s
            hasil.append((x - px if balik else x + px, y + py, z))
        self.tambah(hasil, faces, m)

    def mesh(self, nama):
        me = bpy.data.meshes.new(nama)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        for poly, i in zip(me.polygons, self.fm):
            poly.material_index = i
        me.update()
        return me

    def objek(self, nama, induk=None, lokasi=(0, 0, 0), bevel=0.0):
        ob = bpy.data.objects.new(nama, self.mesh(nama))
        link(ob, induk, lokasi)
        if bevel > 0:
            md = ob.modifiers.new("Bevel", "BEVEL")
            md.width = bevel
            md.segments = 3
            md.limit_method = "ANGLE"
        return ob


# ================================================================== HP
def _status_bar(r, z, warna):
    r.teks("19:19", -0.030, 0.069, z, 0.018, 0.0045, warna, rata="kiri")
    for i in range(4):                                   # sinyal
        x = 0.012 + i * 0.0025
        r.kotak(x, x + 0.0016, 0.0668, 0.0680 + i * 0.0011, z - 0.0001, z, warna)
    r.kotak(0.0235, 0.0305, 0.0670, 0.0710, z - 0.0001, z, warna)  # baterai
    r.kotak(0.0305, 0.0315, 0.0682, 0.0698, z - 0.0001, z, warna)


def _layar_chat(r, z0):
    z1, z2 = z0 + 0.00008, z0 + 0.00016
    r.prisma(outline_bulat(0.069, 0.150, 0.006), z0 - 0.0001, z0, L((236, 229, 221)))
    r.kotak(-0.0345, 0.0345, 0.050, 0.065, z0, z1, L((7, 94, 84)))
    r.prisma(outline_bulatan(-0.025, 0.0575, 0.0048), z1, z2, L((250, 200, 90)))
    r.teks("Mama", -0.017, 0.0575, z2, 0.040, 0.0065, L((255, 255, 255)), rata="kiri")
    _status_bar(r, z0 + 0.00004, L((40, 40, 40)))
    gelembung = (
        (0.030, False, ["Meterannya", "bunyi terus!"]),
        (0.000, False, ["Token hampir", "habis"]),
        (-0.030, True, ["Oke, aku beli", "sekarang"]),
    )
    for y, saya, baris in gelembung:
        cx = 0.0055 if saya else -0.0055
        r.prisma(outline_bulat(0.052, 0.025, 0.004, cx, y), z0, z1,
                 L((220, 248, 198) if saya else (255, 255, 255)))
        for i, s in enumerate(baris):
            r.teks(s, cx - 0.022, y + 0.0048 - i * 0.0095, z2, 0.044, 0.0068,
                   L((30, 30, 30)), rata="kiri")
    r.prisma(outline_bulat(0.052, 0.011, 0.0054, -0.007, -0.060), z0, z1, L((255, 255, 255)))
    r.teks("Ketik pesan", -0.028, -0.060, z2, 0.030, 0.0045, L((130, 130, 130)), rata="kiri")
    r.prisma(outline_bulatan(0.027, -0.060, 0.0057), z0, z1, L((0, 140, 110)))
    r.prisma([(0.0248, -0.0628), (0.0308, -0.060), (0.0248, -0.0572)], z1, z2,
             L((255, 255, 255)))


def _gagang_telepon(r, cx, cy, z0, z1, m, sudut):
    c, s = math.cos(math.radians(sudut)), math.sin(math.radians(sudut))

    def putar(pts):
        return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts]

    r.prisma(putar(outline_bulat(0.0095, 0.0028, 0.0012)), z0, z1, m)
    for sx in (-0.0036, 0.0036):
        r.prisma(putar(outline_bulat(0.0033, 0.0042, 0.0012, sx, -0.0022)),
                 z1, z1 + 0.00004, m)


def _layar_panggilan(r, z0):
    z1, z2 = z0 + 0.00008, z0 + 0.00016
    putih = L((255, 255, 255))
    r.prisma(outline_bulat(0.069, 0.150, 0.006), z0 - 0.0001, z0, L((28, 40, 66)))
    _status_bar(r, z0 + 0.00004, putih)
    r.teks("Panggilan masuk", 0, 0.048, z2, 0.058, 0.0065, L((180, 205, 255)))
    r.prisma(outline_bulatan(0, 0.018, 0.019), z0, z1, L((250, 190, 90)))
    r.prisma(outline_bulatan(0, 0.024, 0.0065), z1, z2, L((90, 55, 40)))
    r.prisma(outline_bulat(0.022, 0.011, 0.005, 0, 0.0085), z1, z2, L((90, 55, 40)))
    r.teks("Ibu Kos", 0, -0.013, z2, 0.052, 0.0110, putih)
    r.teks("0812-xxxx-xxxx", 0, -0.025, z2, 0.048, 0.0050, L((190, 200, 220)))
    for x, warna, sudut, label in ((-0.019, (225, 55, 60), 0, "Tolak"),
                                   (0.019, (45, 180, 90), -45, "Jawab")):
        r.prisma(outline_bulatan(x, -0.049, 0.010), z0, z1, L(warna))
        _gagang_telepon(r, x, -0.0485, z1, z2, putih, sudut)
        r.teks(label, x, -0.065, z2, 0.022, 0.0050, putih)


def _layar_token(r, z0):
    z1, z2 = z0 + 0.00008, z0 + 0.00016
    gelap, merah = L((45, 45, 55)), L((210, 40, 45))
    r.prisma(outline_bulat(0.069, 0.150, 0.006), z0 - 0.0001, z0, L((255, 244, 214)))
    _status_bar(r, z0 + 0.00004, gelap)
    r.teks("LISTRIK PRABAYAR", 0, 0.055, z2, 0.060, 0.0060, gelap)
    r.prisma([(-0.016, 0.018), (0.016, 0.018), (0.0, 0.046)], z0, z1, L((250, 180, 30)))
    r.kotak(-0.0016, 0.0016, 0.026, 0.037, z1, z2, gelap)
    r.kotak(-0.0016, 0.0016, 0.0208, 0.024, z1, z2, gelap)
    r.teks("Token hampir", 0, 0.004, z2, 0.062, 0.0095, merah)
    r.teks("habis", 0, -0.008, z2, 0.040, 0.0095, merah)
    r.prisma(outline_bulat(0.058, 0.022, 0.004, 0, -0.029), z0, z1, L((255, 255, 255)))
    r.teks("Sisa 2,15 kWh", 0, -0.029, z2, 0.052, 0.0085, gelap)
    r.prisma(outline_bulat(0.052, 0.015, 0.007, 0, -0.054), z0, z1, L((0, 120, 200)))
    r.teks("BELI TOKEN", 0, -0.054, z2, 0.042, 0.0065, L((255, 255, 255)))


def _layar_foto(r, z0):
    z1, z2 = z0 + 0.00008, z0 + 0.00016
    r.prisma(outline_bulat(0.069, 0.150, 0.006), z0 - 0.0001, z0, L((20, 20, 24)))
    putih = L((255, 255, 255))
    _status_bar(r, z0 + 0.00004, putih)
    r.teks("Foto", -0.030, 0.056, z2, 0.020, 0.0070, putih, rata="kiri")
    r.kotak(-0.0345, 0.0345, -0.045, 0.045, z0, z1, L((135, 200, 245)))
    r.prisma(outline_bulatan(0.017, 0.027, 0.008), z1, z2, L((255, 215, 70)))
    r.prisma([(-0.0345, -0.015), (0.012, -0.015), (-0.012, 0.020)], z1, z2, L((75, 110, 150)))
    r.prisma([(-0.006, -0.015), (0.0345, -0.015), (0.018, 0.008)],
             z2, z2 + 0.00004, L((100, 135, 170)))
    r.kotak(-0.0345, 0.0345, -0.045, -0.015, z1, z2, L((110, 180, 80)))
    for y in (-0.024, -0.033):
        r.kotak(-0.0345, 0.0345, y, y + 0.0018, z2, z2 + 0.00004, L((160, 205, 90)))
    r.teks("Sawah kampung", 0, -0.056, z2, 0.052, 0.0058, putih)


VARIAN = {"chat": _layar_chat, "panggilan": _layar_panggilan,
          "token": _layar_token, "foto": _layar_foto}


def buat_hp(nama="HP_Root", varian="chat", warna_casing=(30, 150, 140),
            induk=None, lokasi=(0, 0, 0), akhiran=""):
    """HP lengkap. Hirarki: root > HP_Getar > (bodi, HP_Layar > varian)."""
    root = kosong(nama, induk, lokasi, 0.03)
    getar = kosong("HP_Getar" + akhiran, root)
    t = HP_T / 2
    casing = mat("Casing_%02x%02x%02x" % warna_casing, warna_casing, 0.45)
    hitam = mat("HP_Hitam", (14, 14, 18), 0.25)
    lensa = mat("HP_Lensa", (35, 55, 90), 0.05, 0.3)
    logam = mat("HP_Logam", (190, 195, 202), 0.3, 0.9)

    b = Rakit()
    b.prisma(outline_bulat(HP_L, HP_P, 0.012), -t, t, casing)
    b.objek("HP_Bodi" + akhiran, getar, bevel=0.0015)

    d = Rakit()
    # kaca depan
    d.prisma(outline_bulat(HP_L - 0.004, HP_P - 0.004, 0.0100), t, t + 0.0003, hitam)
    # bibir casing: 4 bilah di sekeliling kaca
    tepi_x, tepi_y = HP_L / 2 - 0.002, HP_P / 2 - 0.002
    for sx in (-1, 1):
        x0, x1 = sorted((sx * tepi_x, sx * (tepi_x + 0.0012)))
        d.kotak(x0, x1, -HP_P / 2 + 0.012, HP_P / 2 - 0.012, t, t + HP_BIBIR, casing)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * tepi_y, sy * (tepi_y + 0.0012)))
        d.kotak(-HP_L / 2 + 0.012, HP_L / 2 - 0.012, y0, y1, t, t + HP_BIBIR, casing)
    # tombol samping: daya (kanan) dan volume (kiri)
    x = HP_L / 2 - 0.0003
    d.kotak(x, x + 0.0015, 0.020, 0.038, -0.0022, 0.0022, logam)
    d.kotak(-x - 0.0015, -x, 0.030, 0.046, -0.0022, 0.0022, logam)
    d.kotak(-x - 0.0015, -x, 0.012, 0.028, -0.0022, 0.0022, logam)
    # lubang cas
    d.kotak(-0.006, 0.006, -HP_P / 2 - 0.0002, -HP_P / 2 + 0.0004, -0.0016, 0.0016, hitam)
    # kamera belakang 2 lensa (di punggung, -Z)
    d.prisma(outline_bulat(0.022, 0.042, 0.008, 0.018, 0.049), -t - 0.0006, -t, hitam)
    for cy in (0.059, 0.039):
        d.cincin(0.018, cy, 0.0078, 0.0056, -t - HP_TONJOL, -t - 0.0006, logam)
        d.prisma(outline_bulatan(0.018, cy, 0.0056), -t - 0.0009, -t - 0.0006, lensa)
    d.prisma(outline_bulatan(0.001, 0.059, 0.0028), -t - 0.0006, -t,
             mat("HP_Flash", (255, 236, 170), 0.2))
    # bantalan sudut setinggi kamera, supaya HP rebah rata di meja
    for sx in (-1, 1):
        for sy in (-1, 1):
            d.prisma(outline_bulatan(sx * (HP_L / 2 - 0.009), sy * (HP_P / 2 - 0.009),
                                     0.003, 16), -t - HP_TONJOL, -t, casing)
    d.objek("HP_Detail" + akhiran, getar)

    layar = kosong("HP_Layar" + akhiran, getar)
    z0 = t + 0.00045
    for v, fungsi in VARIAN.items():
        r = Rakit()
        fungsi(r, z0)
        ob = r.objek("HP_Layar_%s%s" % (v, akhiran), layar)
        ob["varian"] = v
    set_varian(root, varian)

    # titik pegang (sumbu lokal sama dengan HP_Root)
    for n, p in (("Kanan", (HP_L / 2 + 0.002, -0.030, 0)),
                 ("Kiri", (-HP_L / 2 - 0.002, -0.030, 0)),
                 ("Belakang", (0, -0.025, -t - HP_TONJOL)),
                 ("Telinga", (0, 0.055, t + HP_BIBIR))):
        kosong("HP_Pegang_%s%s" % (n, akhiran), root, p)
    return root


def set_varian(hp_root, varian, frame=None):
    """Ganti tampilan layar; beri frame untuk menganimasikan pergantian."""
    for ob in hp_root.children_recursive:
        if "varian" in ob.keys():
            sembunyi = ob["varian"] != varian
            ob.hide_render = sembunyi
            ob.hide_viewport = sembunyi
            if frame is not None:
                ob.keyframe_insert("hide_render", frame=frame)
                ob.keyframe_insert("hide_viewport", frame=frame)


def animasi_panggilan(hp_root, mulai=1, akhir=FRAME_AKHIR):
    """Getar (hanya geser XY + putar Z, jadi tidak menembus meja) dan kedip."""
    getar = next(c for c in hp_root.children if c.name.startswith("HP_Getar"))
    for f in range(mulai, akhir + 1):
        fase = (f - mulai) % 36
        aktif = fase < 20
        s = (1 if f % 2 else -1) if aktif else 0
        getar.location = (0.0016 * s, 0.0004 * s, 0)
        getar.rotation_euler = (0, 0, math.radians(2.2 * s))
        getar.keyframe_insert("location", frame=f)
        getar.keyframe_insert("rotation_euler", frame=f)
    for nama in ("Layar_1c2842",):                       # latar layar panggilan
        m = bpy.data.materials.get(nama)
        if not m:
            continue
        kuat = m.node_tree.nodes["Emisi"].inputs["Strength"]
        for f in range(mulai, akhir + 1, 6):
            kuat.default_value = 2.6 if ((f - mulai) // 6) % 2 else 0.8
            kuat.keyframe_insert("default_value", frame=f)


def pasang_ke_tangan(prop_root, tangan, titik_pegang):
    """Tempel prop ke objek/empty tangan sehingga titik_pegang = posisi tangan.
    titik_pegang harus anak langsung prop_root."""
    prop_root.parent = tangan
    prop_root.matrix_parent_inverse.identity()
    prop_root.matrix_basis = titik_pegang.matrix_basis.inverted()


# ================================================================== UANG
def mesh_lembar(nominal):
    """Satu lembar uang mainan (mesh dibagi-bagi agar bisa melengkung)."""
    nama = "Lembar_%d" % nominal
    if nama in bpy.data.meshes:
        return bpy.data.meshes[nama]
    p, dasar, tinta = PECAHAN[nominal]
    h, w = p / 2, UANG_W
    muda = tuple(int(c + (255 - c) * 0.55) for c in dasar)
    md = mat("Uang_%d_dasar" % nominal, dasar, 0.85)
    mm = mat("Uang_%d_muda" % nominal, muda, 0.85)
    mt = mat("Uang_%d_tinta" % nominal, tinta, 0.85)
    r = Rakit()
    r.kotak(-h, h, -w / 2, w / 2, -0.00012, 0.00012, md)
    # muka depan
    r.prisma(outline_bulat(p - 0.012, w - 0.010, 0.006), 0.00012, 0.00018, mm)
    for i in range(8):                                    # hiasan bunga generik
        a = i * math.pi / 4
        r.prisma(outline_bulatan(h * 0.52 + 0.010 * math.cos(a),
                                 -0.001 + 0.010 * math.sin(a), 0.0055, 14),
                 0.00018, 0.00020 + i * 0.000003, md)
    r.prisma(outline_bulatan(h * 0.52, -0.001, 0.007), 0.00018, 0.00024, mm)
    z = 0.0003
    r.teks(str(nominal), -h * 0.24, 0.000, z, p * 0.52, 0.020, mt)
    r.teks("RUPIAH", -h * 0.24, -0.018, z, p * 0.34, 0.0075, mt)
    r.teks("UANG MAINAN", -h * 0.24, 0.019, z, p * 0.45, 0.0065, mt)
    r.teks(str(nominal), h - 0.010, 0.0205, z, 0.030, 0.0065, mt, rata="kanan")
    r.teks(str(nominal), -h + 0.010, -0.0215, z, 0.030, 0.0055, mt, rata="kiri")
    # muka belakang (dicermin agar terbaca dari bawah)
    r.prisma(outline_bulat(p - 0.012, w - 0.010, 0.006), -0.00018, -0.00012, mm)
    r.teks(str(nominal), 0, 0, -0.0003, p * 0.6, 0.022, mt, balik=True)
    me = r.mesh(nama)

    bm = bmesh.new()
    bm.from_mesh(me)
    for i in range(1, 16):
        x = -h + p * i / 16
        geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    bm.to_mesh(me)
    bm.free()
    return me


def buat_lembar(nama, nominal, induk=None, lokasi=(0, 0, 0), lentur=False):
    me = mesh_lembar(nominal)
    if lentur:
        me = me.copy()
    ob = bpy.data.objects.new(nama, me)
    link(ob, induk, lokasi)
    if lentur:
        p = PECAHAN[nominal][0]
        ob.shape_key_add(name="Datar")
        k = ob.shape_key_add(name="Lentur")
        for i, v in enumerate(me.vertices):
            u = (v.co.x + p / 2) / p
            k.data[i].co.z = v.co.z + 0.014 * u * u       # hanya naik
    return ob


def lentur(ob, nilai, frame):
    kb = ob.data.shape_keys.key_blocks["Lentur"]
    kb.value = nilai
    kb.keyframe_insert("value", frame=frame)


def _kunci(ob, frame, lokasi):
    ob.location = lokasi
    ob.keyframe_insert("location", frame=frame)


def buat_gepok(induk, lokasi, nominal=100000, jumlah=30, nama="Uang_Gepok"):
    """Segepok uang + karet. Dasar karet menyentuh meja, uang menumpang."""
    root = kosong(nama, induk, lokasi)
    p = PECAHAN[nominal][0]
    tk, w = 0.0009, UANG_W / 2
    for i in range(jumlah):
        buat_lembar("%s_Lembar%02d" % (nama, i), nominal, root,
                    (0, 0, tk + UANG_SETENGAH + i * UANG_PITCH))
    atas = tk + jumlah * UANG_PITCH
    karet = mat("Karet", (226, 190, 70), 0.5)
    r = Rakit()
    x0, x1 = -0.028, -0.023
    r.kotak(x0, x1, -w - tk, w + tk, 0, tk, karet)                 # bawah
    r.kotak(x0, x1, -w - tk, w + tk, atas, atas + tk, karet)       # atas
    r.kotak(x0, x1, -w - tk, -w, tk, atas, karet)                  # sisi
    r.kotak(x0, x1, w, w + tk, tk, atas, karet)
    r.objek(nama + "_Karet", root)
    kosong(nama + "_Pegang_Kiri", root, (-p / 2, 0, atas / 2))
    kosong(nama + "_Pegang_Kanan", root, (p / 2, 0, atas / 2))
    return root


def buat_hitung(induk, lokasi, nominal=50000, jumlah=6):
    """Lembar teratas diangkat, melengkung, pindah ke tumpukan kiri."""
    root = kosong("Uang_Hitung", induk, lokasi)
    p = PECAHAN[nominal][0]
    geser = -(p + 0.012)
    angkat = 0.030
    durasi = FRAME_AKHIR // jumlah
    for i in range(jumlah):                    # i = urutan dihitung
        z_asal = UANG_SETENGAH + (jumlah - 1 - i) * UANG_PITCH
        z_tujuan = UANG_SETENGAH + i * UANG_PITCH
        ob = buat_lembar("Uang_Hitung%02d" % i, nominal, root, (0, 0, z_asal), lentur=True)
        f = 1 + i * durasi
        _kunci(ob, 1, (0, 0, z_asal))
        _kunci(ob, f, (0, 0, z_asal))
        lentur(ob, 0, f)
        _kunci(ob, f + durasi * 0.3, (0, 0, angkat))
        lentur(ob, 1, f + durasi * 0.45)
        _kunci(ob, f + durasi * 0.65, (geser, 0, angkat))
        lentur(ob, 0, f + durasi * 0.8)
        _kunci(ob, f + durasi - 1, (geser, 0, z_tujuan))
    kosong("Uang_Hitung_Pegang_Kiri", root, (-p / 2, 0, jumlah * UANG_PITCH))
    kosong("Uang_Hitung_Pegang_Kanan", root, (p / 2, 0, jumlah * UANG_PITCH))
    return root


def buat_kipas(induk, lokasi, daftar=(2000, 5000, 10000, 20000, 50000, 100000)):
    """Kipas uang: tiap lembar di ketinggian sendiri, berputar di ujung kiri."""
    root = kosong("Uang_Kipas", induk, lokasi)
    n = len(daftar)
    sumbu_x = -0.065
    for i, nom in enumerate(daftar):
        p = PECAHAN[nom][0]
        sendi = kosong("Uang_Sendi%d" % i, root,
                       (sumbu_x, 0, UANG_SETENGAH + i * UANG_PITCH))
        buat_lembar("Uang_Kipas%d" % i, nom, sendi, (p / 2 - 0.012, 0, 0))
        buka = math.radians(30 - 60 * i / (n - 1))
        for f, s in ((1, 0.15), (24, 1.0), (48, 0.3), (72, 1.0),
                     (96, 0.3), (FRAME_AKHIR, 1.0)):
            sendi.rotation_euler = (0, 0, buka * s)
            sendi.keyframe_insert("rotation_euler", frame=f)
    kosong("Uang_Kipas_Pegang", root, (sumbu_x, 0, n * UANG_PITCH / 2))
    return root


def buat_koin(nama, nominal, induk=None, lokasi=(0, 0, 0)):
    if nominal == 1000:
        r_, tebal = 0.0145, 0.0022
        m = mat("Koin1000", (205, 208, 212), 0.25, 0.95)
    else:
        r_, tebal = 0.0163, 0.0028
        m = mat("Koin500", (188, 190, 186), 0.48, 0.85)
    tinta = mat("Koin_Tinta", (70, 74, 80), 0.5, 0.6)
    r = Rakit()
    r.prisma(outline_bulatan(0, 0, r_, 36), 0, tebal * 0.72, m)
    r.cincin(0, 0, r_, r_ * 0.84, tebal * 0.72, tebal, m)
    z = tebal * 0.72 + 0.00008
    r.teks(str(nominal), 0, 0.001, z, r_ * 1.30, r_ * 0.55, tinta)
    r.teks("RUPIAH", 0, -r_ * 0.46, z, r_ * 0.95, r_ * 0.22, tinta)
    ob = r.objek(nama, induk, lokasi)
    ob["tebal"] = tebal
    return ob


def buat_tumpukan_koin(induk, lokasi):
    root = kosong("Uang_Koin", induk, lokasi)
    for nom, x, n in ((1000, -0.020, 4), (500, 0.019, 3)):
        z = 0.0
        for i in range(n):
            k = buat_koin("Koin%d_%d" % (nom, i), nom, root, (x, 0, z))
            z += k["tebal"]
    buat_koin("Koin500_lepas", 500, root, (-0.005, -0.036, 0))
    buat_koin("Koin1000_lepas", 1000, root, (0.036, -0.032, 0))
    return root


def buat_uang(lokasi=(0, 0, MEJA_Z)):
    """Uang_Root berada TEPAT di permukaan meja."""
    root = kosong("Uang_Root", None, lokasi, 0.03)
    for i, nom in enumerate(PECAHAN):
        x = -0.082 if i % 2 == 0 else 0.082
        y = 0.230 - (i // 2) * 0.080
        buat_lembar("Uang_%d" % nom, nom, root, (x, y, UANG_SETENGAH))
    buat_gepok(root, (-0.080, -0.030, 0))
    buat_tumpukan_koin(root, (0.085, -0.020, 0))
    buat_hitung(root, (0.082, -0.122, 0))
    buat_kipas(root, (0.0, -0.285, 0))
    return root


# ================================================================== AMPLOP
def buat_amplop(lokasi=(0, 0, MEJA_Z), nominal=(100000, 100000, 50000, 20000, 5000)):
    """Amplop cokelat 'BON' terbuka di kanan; lembaran diselipkan satu-satu."""
    root = kosong("Amplop_BON", None, lokasi, 0.03)
    pj, lb, kulit = 0.170, 0.092, 0.0006
    celah = 0.0060                                    # ruang di dalam amplop
    z_depan = kulit + celah
    coklat = mat("Amplop_Coklat", (178, 128, 76), 0.9)
    tua = mat("Amplop_Tua", (142, 98, 56), 0.9)
    tinta = mat("Amplop_Tinta", (48, 30, 20), 0.9)
    h, w = pj / 2, lb / 2

    r = Rakit()
    r.kotak(-h, h, -w, w, 0, kulit, coklat)                          # belakang
    r.prisma([(h, -w), (h + 0.040, -w * 0.45), (h + 0.040, w * 0.45), (h, w)],
             0, kulit, tua)                                          # lidah terbuka
    r.kotak(-h, h, w - 0.003, w, kulit, z_depan, tua)                # lipatan
    r.kotak(-h, h, -w, -w + 0.003, kulit, z_depan, tua)
    r.kotak(-h, -h + 0.003, -w + 0.003, w - 0.003, kulit, z_depan, tua)
    r.objek("Amplop_Belakang", root)

    d = Rakit()
    atas = z_depan + kulit
    d.kotak(-h, h, -w, w, z_depan, atas, coklat)                     # depan
    d.teks("BON", -0.010, 0.006, atas + 0.00012, 0.100, 0.034, tinta)
    d.teks("Warteg Bu Haji", -0.010, -0.026, atas + 0.00012, 0.100, 0.0095, tinta)
    d.objek("Amplop_Depan", root)

    n = len(nominal)
    durasi = FRAME_AKHIR // n
    for i, nom in enumerate(nominal):
        p = PECAHAN[nom][0]
        asal = (0.050, -0.130, UANG_SETENGAH + (n - 1 - i) * UANG_PITCH)
        z_dalam = kulit + UANG_SETENGAH + i * UANG_PITCH
        x_masuk = h + p / 2 + 0.004                  # di depan mulut amplop
        x_akhir = h + 0.022 - p / 2 - i * 0.002      # ujung sedikit menyembul
        ob = buat_lembar("Amplop_Uang%d" % i, nom, root, asal)
        f = 1 + i * durasi
        _kunci(ob, 1, asal)
        _kunci(ob, f, asal)
        _kunci(ob, f + durasi * 0.20, (asal[0], asal[1], 0.035))
        _kunci(ob, f + durasi * 0.45, (x_masuk, 0, 0.035))
        _kunci(ob, f + durasi * 0.65, (x_masuk, 0, z_dalam))
        _kunci(ob, f + durasi - 1, (x_akhir, 0, z_dalam))
    kosong("Amplop_Pegang_Kiri", root, (-h, 0, atas / 2))
    kosong("Amplop_Pegang_Bawah", root, (0, -w, atas / 2))
    return root


# ================================================================== SCENE
def bersihkan():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)


def buat_meja(x0, x1, y0, y1):
    """Permukaan meja tepat di MEJA_Z; kaki sampai lantai z=0."""
    kayu = mat("Meja_Kayu", (206, 160, 108), 0.7)
    kaki = mat("Meja_Kaki", (150, 104, 64), 0.7)
    r = Rakit()
    r.kotak(x0, x1, y0, y1, MEJA_Z - 0.030, MEJA_Z, kayu)
    for x in (x0 + 0.02, x1 - 0.06):
        for y in (y0 + 0.02, y1 - 0.06):
            r.kotak(x, x + 0.04, y, y + 0.04, 0, MEJA_Z - 0.030, kaki)
    r.objek("Meja", bevel=0.0)
    f = Rakit()
    f.kotak(-3, 3, -3, 3, -0.02, 0, mat("Lantai", (120, 138, 150), 0.9))
    f.objek("Lantai")


def arahkan(ob, arah):
    """Putar objek agar sumbu -Z lokal menuju vektor arah."""
    x, y, z = arah
    ob.rotation_euler = (math.atan2(math.hypot(x, y), -z), 0,
                         math.atan2(y, x) - math.pi / 2 if (x or y) else 0)


def kamera_dan_lampu(batas, malam):
    sc = bpy.context.scene
    x0, x1, y0, y1 = batas
    pusat = ((x0 + x1) / 2, (y0 + y1) / 2, MEJA_Z)
    el = math.radians(66)
    maju = (0.0, math.cos(el), -math.sin(el))
    naik = (0.0, math.sin(el), math.cos(el))

    cam = bpy.data.cameras.new("Kamera")
    cam.lens = 70
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 36
    cam.clip_start = 0.05
    ty = 18 / cam.lens
    tx = ty * 720 / 1280
    jarak = 0.0
    for x in (x0, x1):
        for y in (y0, y1):
            for z in (MEJA_Z, MEJA_Z + 0.035):
                q = (x - pusat[0], y - pusat[1], z - pusat[2])
                u = q[0]
                v = sum(a * b for a, b in zip(q, naik))
                d = sum(a * b for a, b in zip(q, maju))
                jarak = max(jarak, abs(u) / tx - d, abs(v) / ty - d)
    jarak *= 1.06
    ko = bpy.data.objects.new("Kamera", cam)
    link(ko, lokasi=tuple(pusat[i] - maju[i] * jarak for i in range(3)))
    arahkan(ko, maju)
    sc.camera = ko

    dunia = bpy.data.worlds.new("Dunia")
    sc.world = dunia
    dunia.use_nodes = True
    bg = dunia.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = _linear((34, 42, 76) if malam else (214, 224, 240))
    bg.inputs["Strength"].default_value = 0.45

    sun = bpy.data.lights.new("Matahari", "SUN")
    sun.energy = 0.15 if malam else 1.3
    sun.color = (0.55, 0.65, 1.0) if malam else (1.0, 0.95, 0.86)
    sun.angle = math.radians(12)
    so = link(bpy.data.objects.new("Matahari", sun))
    arahkan(so, (0.35, 0.25, -0.9))

    lampu = bpy.data.lights.new("Lampu", "AREA")
    lampu.energy = 2.5 if malam else 0.6
    lampu.color = (1.0, 0.72, 0.42) if malam else (1.0, 0.97, 0.93)
    lampu.size = 0.35
    lo = link(bpy.data.objects.new("Lampu", lampu),
              lokasi=(pusat[0] - 0.35, pusat[1] + 0.2, MEJA_Z + 0.7))
    arahkan(lo, (0.35, -0.2, -0.7))


def atur_render():
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, FRAME_AKHIR
    sc.view_settings.view_transform = "Standard"   # warna uang & layar apa adanya
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = 64


def grup_hp(dx=0.0, dy=0.0, varian=None):
    z = MEJA_Z + HP_T / 2 + HP_TONJOL           # titik terendah tepat di meja
    if varian:
        hp = buat_hp("HP_Root", varian, lokasi=(dx, dy, z))
        if varian == "panggilan":
            animasi_panggilan(hp)
        return (dx - 0.05, dx + 0.05, dy - 0.09, dy + 0.09)
    data = (("HP_Root", "chat", (30, 150, 140), -0.052, 0.090, ""),
            ("HP_Root_Panggilan", "panggilan", (236, 120, 140), 0.052, 0.090, "_P"),
            ("HP_Root_Token", "token", (240, 185, 50), -0.052, -0.090, "_T"),
            ("HP_Root_Foto", "foto", (70, 110, 200), 0.052, -0.090, "_F"))
    for nama, v, warna, x, y, ak in data:
        hp = buat_hp(nama, v, warna, lokasi=(x + dx, y + dy, z), akhiran=ak)
        if v == "panggilan":
            animasi_panggilan(hp)
    # satu HP tengkurap untuk memperlihatkan kamera belakang
    zb = MEJA_Z + HP_T / 2 + HP_BIBIR
    b = buat_hp("HP_Root_Punggung", "chat", (30, 150, 140),
                lokasi=(dx, dy - 0.270, zb), akhiran="_B")
    b.rotation_euler = (0, math.pi, 0)
    return (dx - 0.100, dx + 0.100, dy - 0.355, dy + 0.175)


def susun(mode, varian):
    if mode == "hp":
        return grup_hp(varian=varian)
    if mode == "uang":
        buat_uang()
        return (-0.170, 0.170, -0.400, 0.270)
    if mode == "amplop":
        buat_amplop((-0.050, 0.020, MEJA_Z))
        return (-0.150, 0.200, -0.150, 0.080)
    grup_hp(0.0, 0.560)
    buat_uang((0.0, -0.090, MEJA_Z))
    buat_amplop((-0.050, -0.610, MEJA_Z))
    return (-0.175, 0.200, -0.780, 0.740)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(prog="hp_dan_uang_chibi.py")
    ap.add_argument("--mode", choices=("hp", "uang", "amplop", "semua"), default="semua")
    ap.add_argument("--varian", choices=tuple(VARIAN), help="satu HP saja (mode hp)")
    ap.add_argument("--still", help="render satu gambar PNG")
    ap.add_argument("--malam", action="store_true")
    ap.add_argument("--frame", type=int, help="frame untuk --still (1-120)")
    ap.add_argument("--blend", help="simpan file .blend")
    a = ap.parse_args(argv)

    bersihkan()
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    atur_render()
    x0, x1, y0, y1 = susun(a.mode, a.varian)
    buat_meja(x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05)
    kamera_dan_lampu((x0, x1, y0, y1), a.malam)

    sc = bpy.context.scene
    bawaan = {"hp": 1, "uang": 30, "amplop": 72, "semua": 30}[a.mode]
    sc.frame_set(a.frame if a.frame is not None else bawaan)
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    if a.still:
        sc.render.filepath = os.path.abspath(a.still)
        bpy.ops.render.render(write_still=True)
        print("Tersimpan:", sc.render.filepath)


if __name__ == "__main__":
    main()
