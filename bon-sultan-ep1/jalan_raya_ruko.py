# -*- coding: utf-8 -*-
"""Set 3D chibi: JALAN RAYA UTAMA + RUKO (vertikal 720x1280, Blender 4.5, Eevee).

  blender -b -P jalan_raya_ruko.py -- --mode siang --kamera jalan  --render siang.png
  blender -b -P jalan_raya_ruko.py -- --mode malam --kamera dialog --dummy --render malam.png
  blender -b -P jalan_raya_ruko.py -- --mode siang --kamera jalan  --video jalan.mp4
  blender -b -P jalan_raya_ruko.py -- --mode siang --simpan jalan.blend

Satuan meter, Z ke atas, jalan memanjang di sumbu Y, permukaan aspal z = 0.
Lalu lintas di lajur kiri: x<0 bergerak ke +Y, x>0 bergerak ke -Y.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

FPS, FRAMES = 24, 192          # 8 detik
TROTOAR = 0.14                 # tinggi permukaan trotoar
ROAD = 4.0                     # setengah lebar jalan
FRONT = 6.6                    # muka ruko (|x|)
Y0, Y1 = -24.0, 56.0           # panjang set

# --------------------------------------------------------------------------- argumen
def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    def val(k, d=None):
        return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d
    return dict(mode=val("--mode", "siang"), kamera=val("--kamera", "jalan"),
                render=val("--render"), video=val("--video"), simpan=val("--simpan"),
                frame=int(val("--frame", "1")), dummy="--dummy" in a)

OPT = args()
MALAM = OPT["mode"] == "malam"

# --------------------------------------------------------------------------- material
_MATS = {}

def srgb(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)

def mat(hexa, glow=0.0, rough=0.8):
    key = (hexa, glow, rough)
    if key in _MATS:
        return _MATS[key]
    rgb = srgb(tuple(int(hexa[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1.0,)
    m = bpy.data.materials.new("M_%s_%d" % (hexa, len(_MATS)))
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = rgb
    b.inputs["Roughness"].default_value = rough
    if glow > 0:
        b.inputs["Emission Color"].default_value = rgb
        b.inputs["Emission Strength"].default_value = glow
    m.diffuse_color = rgb
    _MATS[key] = m
    return m

def lampu(hexa, siang, malam=2.5):
    """Material yang hanya menyala pada mode malam."""
    return mat(hexa, malam) if MALAM else mat(siang)

# --------------------------------------------------------------------------- pembuat mesh
class Obj:
    """Kumpulkan banyak bentuk menjadi SATU objek mesh bernama jelas."""
    def __init__(self, name):
        self.name, self.v, self.f, self.fm, self.mats, self.smooth = name, [], [], [], [], []

    def add(self, verts, faces, m, smooth=False):
        if m not in self.mats:
            self.mats.append(m)
        n, mi = len(self.v), self.mats.index(m)
        self.v += [tuple(p) for p in verts]
        for f in faces:
            self.f.append([n + i for i in f])
            self.fm.append(mi)
            self.smooth.append(smooth)

    def box(self, x0, x1, y0, y1, z0, z1, m):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        self.add(v, f, m)

    def tube(self, p0, p1, r, m, seg=8, r2=None):
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0).normalized()
        u = d.orthogonal().normalized()
        w = d.cross(u)
        r2 = r if r2 is None else r2
        v = []
        for p, rr in ((p0, r), (p1, r2)):
            for i in range(seg):
                a = 2 * math.pi * i / seg
                v.append(p + (u * math.cos(a) + w * math.sin(a)) * rr)
        f = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
        f += [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))]
        self.add(v, f, m)

    def ball(self, c, rx, ry, rz, m, seg=16, ring=10):
        v = []
        for j in range(ring + 1):
            t = math.pi * j / ring - math.pi / 2
            for i in range(seg):
                a = 2 * math.pi * i / seg
                v.append((c[0] + rx * math.cos(t) * math.cos(a),
                          c[1] + ry * math.cos(t) * math.sin(a),
                          c[2] + rz * math.sin(t)))
        f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
             for j in range(ring) for i in range(seg)]
        self.add(v, f, m, smooth=True)

    def build(self, parent=None, loc=None):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        for p, mi, s in zip(me.polygons, self.fm, self.smooth):
            p.material_index = mi
            p.use_smooth = s
        me.update()
        o = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(o)
        if parent:
            o.parent = parent
        if loc:
            o.location = loc
        return o

def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o

def empty(name, loc=(0, 0, 0), rz=0.0):
    o = link(bpy.data.objects.new(name, None))
    o.location, o.rotation_euler = loc, (0, 0, rz)
    o.empty_display_size = 0.3
    return o

def teks(name, body, loc, size, m, face, maxw=None, parent=None):
    """face: '-x', '+x', atau '-y' = arah hadap tulisan."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = body, size, "CENTER", "CENTER"
    cu.materials.append(m)
    o = link(bpy.data.objects.new(name, cu))
    if maxw:  # ukur lebar huruf asli, skala turun sampai muat + margin
        bpy.context.view_layer.update()
        if o.dimensions.x > maxw:
            cu.size *= maxw / o.dimensions.x
    o.location = loc
    o.rotation_euler = (math.pi / 2, 0, {"-x": -math.pi / 2, "+x": math.pi / 2, "-y": 0.0}[face])
    if parent:
        o.parent = parent
    return o

# --------------------------------------------------------------------------- jalan
def jalan():
    o = Obj("Jalan_Aspal")
    o.box(-ROAD, ROAD, Y0, Y1, -0.20, 0.0, mat("1A1A1C", rough=0.95))
    o.build()
    g = Obj("Tanah_Dasar")
    g.box(-60, 60, Y0 - 20, Y1 + 60, -0.60, -0.22, mat("5E9E55"))
    g.build()
    mk = Obj("Marka_Putih")
    putih = mat("F2F2EC", 0.15 if MALAM else 0.0)
    y = Y0 + 1
    while y < Y1 - 2:
        if not (5.0 < y + 1.6 and y < 10.0):          # kosong di area zebra cross
            mk.box(-0.07, 0.07, y, y + 1.6, 0.0, 0.004, putih)
        y += 3.2
    for s in (-1, 1):
        mk.box(s * 3.72, s * 3.82, Y0, Y1, 0.0, 0.004, putih)
    mk.build()
    z = Obj("Zebra_Cross")
    x = -3.5
    while x <= 3.11:
        z.box(x, x + 0.45, 6.0, 9.0, 0.0, 0.005, putih)
        x += 0.95
    z.build()
    for s, n in ((-1, "Kiri"), (1, "Kanan")):
        t = Obj("Trotoar_" + n)
        t.box(s * (ROAD + 0.18), s * 10.2, Y0, Y1, -0.20, TROTOAR, mat("B9B2A6"))
        y, i = Y0, 0
        while y < Y1:   # kanstin hitam-putih
            t.box(s * ROAD, s * (ROAD + 0.18), y, min(y + 1, Y1), -0.20, TROTOAR + 0.02,
                  mat("E8E6DF" if i % 2 else "2A2B2E"))
            y += 1; i += 1
        y = Y0 + 1.2
        while y < Y1:   # garis nat
            t.box(s * (ROAD + 0.2), s * FRONT, y, y + 0.025, TROTOAR, TROTOAR + 0.002, mat("948E84"))
            y += 1.2
        t.build()

# --------------------------------------------------------------------------- ruko
TOKO = ["TOKO BERKAH JAYA", "APOTEK SEHAT", "FOTOKOPI MAJU", "WARKOP KITA",
        "BENGKEL MOTOR", "TOKO BANGUNAN", "PANGKAS RAPI", "PONSEL CERIA"]
WARNA_DINDING = ["EFE3C8", "CFE3EE", "F2D3C2", "D9E8CF", "EDEAE3", "F4E2A6"]
WARNA_PAPAN = ["C0392B", "1F6FB2", "2E8B57", "7A3E9D", "D9781E", "1B7F86"]

def ruko():
    w, i = 4.0, 0
    y = Y0
    while y < Y1 - 0.1:
        for s, n in ((-1, "Kiri"), (1, "Kanan")):
            k = i + (0 if s > 0 else 3)
            yc, z = y + w / 2, TROTOAR
            r = Obj("Ruko_%s_%02d" % (n, i + 1))
            dinding = mat(WARNA_DINDING[k % 6])
            r.box(s * FRONT, s * 9.8, y + 0.01, y + w - 0.01, z, z + 5.0, dinding)
            r.box(s * (FRONT - 0.08), s * 9.85, y + 0.01, y + w - 0.01, z + 5.0, z + 5.22, mat("8E4B3A"))
            for yy in (y + 0.02, y + w - 0.20):        # pilar
                r.box(s * (FRONT - 0.07), s * FRONT, yy, yy + 0.18, z, z + 2.25, mat("9C968C"))
            # rolling door: daun, bilah, kotak gulungan, gagang
            r.box(s * (FRONT - 0.03), s * FRONT, y + 0.35, y + w - 0.35, z, z + 1.95, mat("8D979E", rough=0.5))
            for j in range(1, 15):
                r.box(s * (FRONT - 0.05), s * (FRONT - 0.03), y + 0.35, y + w - 0.35,
                      z + j * 0.128, z + j * 0.128 + 0.025, mat("5F686F"))
            r.box(s * (FRONT - 0.09), s * FRONT, y + 0.28, y + w - 0.28, z + 1.95, z + 2.15, mat("6D757B"))
            r.box(s * (FRONT - 0.075), s * (FRONT - 0.05), yc - 0.15, yc + 0.15, z + 0.12, z + 0.17, mat("2B2E31"))
            # kanopi + papan nama
            r.box(s * 5.95, s * FRONT, y + 0.06, y + w - 0.06, z + 2.25, z + 2.35, mat(WARNA_PAPAN[k % 6]))
            r.box(s * (FRONT - 0.10), s * FRONT, y + 0.25, y + w - 0.25, z + 2.48, z + 3.08,
                  mat(WARNA_PAPAN[k % 6], 0.7 if MALAM else 0.0))
            # jendela lantai atas
            kaca = lampu("FFD58A", "6FA9C9", 1.6) if k % 3 else mat("32465A" if MALAM else "6FA9C9", rough=0.3)
            for yy in (y + 0.55, y + 2.25):
                r.box(s * (FRONT - 0.05), s * FRONT, yy, yy + 1.2, z + 3.40, z + 4.45, mat("FFFFFF"))
                r.box(s * (FRONT - 0.065), s * (FRONT - 0.05), yy + 0.08, yy + 1.12, z + 3.48, z + 4.37, kaca)
                r.box(s * (FRONT - 0.08), s * (FRONT - 0.065), yy + 0.57, yy + 0.63, z + 3.48, z + 4.37, mat("FFFFFF"))
                r.box(s * (FRONT - 0.12), s * FRONT, yy - 0.05, yy + 1.25, z + 3.32, z + 3.40, mat("9C968C"))
            r.build()
            teks("Papan_%s_%02d" % (n, i + 1), TOKO[k % 8], (s * (FRONT - 0.112), yc, z + 2.78), 0.34,
                 mat("FFFFFF", 1.2 if MALAM else 0.0), "-x" if s > 0 else "+x", maxw=3.2)
        y += w
        i += 1

# --------------------------------------------------------------------------- utilitas
TIANG_Y = {-1: [-20, -8, 3, 17, 29, 41, 53], 1: [-20, -8, 4, 16, 28, 40, 52]}
LAMPU_Y = {-1: [-14, -2, 23, 35, 47], 1: [-14, 10, 22, 34, 46]}
POHON_Y = {-1: [-17, -11, -5, 0.5, 20, 26, 32, 38, 44, 50], 1: [-17, -11, 13, 19, 25, 31, 37, 43, 49]}

def tiang_kabel():
    for s, n in ((-1, "Kiri"), (1, "Kanan")):
        x = s * 4.32
        for i, y in enumerate(TIANG_Y[s]):
            t = Obj("Tiang_Listrik_%s_%02d" % (n, i + 1))
            t.tube((x, y, TROTOAR), (x, y, 6.2), 0.09, mat("7E848A"), r2=0.07)
            t.box(x - 0.28, x + 0.28, y - 0.05, y + 0.05, 5.95, 6.05, mat("4A4E52"))
            for dx in (-0.22, 0.22):
                t.tube((x + dx, y, 6.05), (x + dx, y, 6.14), 0.03, mat("E8E2D0"))
            t.build()
        k = Obj("Kabel_" + n)
        for a, b in zip(TIANG_Y[s], TIANG_Y[s][1:]):
            for dx in (-0.22, 0.22):
                pts = [(x + dx, a + (b - a) * j / 8, 6.14 - 0.30 * math.sin(math.pi * j / 8)) for j in range(9)]
                for p, q in zip(pts, pts[1:]):
                    k.tube(p, q, 0.012, mat("15161A"), seg=5)
        k.build()

def lampu_jalan():
    for s, n in ((-1, "Kiri"), (1, "Kanan")):
        for i, y in enumerate(LAMPU_Y[s]):
            x, hx = s * 4.34, s * 3.25
            o = Obj("Lampu_Jalan_%s_%02d" % (n, i + 1))
            o.tube((x, y, TROTOAR), (x, y, TROTOAR + 0.25), 0.14, mat("2F4F46"))
            o.tube((x, y, TROTOAR), (x, y, 4.5), 0.065, mat("2F4F46"))
            o.tube((x, y, 4.45), (hx, y, 4.75), 0.045, mat("2F4F46"))
            o.ball((hx, y, 4.74), 0.24, 0.16, 0.10, mat("2F4F46"))
            o.ball((hx, y, 4.66), 0.17, 0.11, 0.07, lampu("FFC56B", "F4EBD0", 8.0))
            o.build()
            if MALAM:
                l = bpy.data.lights.new("Cahaya_%s_%02d" % (n, i + 1), "POINT")
                l.color, l.energy, l.shadow_soft_size = (1.0, 0.66, 0.32), 220, 0.25
                l.use_shadow = False
                link(bpy.data.objects.new(l.name, l)).location = (hx, y, 4.45)

def pohon():
    for s, n in ((-1, "Kiri"), (1, "Kanan")):
        for i, y in enumerate(POHON_Y[s]):
            x = s * 4.72
            o = Obj("Pohon_%s_%02d" % (n, i + 1))
            o.box(x - 0.34, x + 0.34, y - 0.34, y + 0.34, TROTOAR, TROTOAR + 0.04, mat("6B4A32"))
            o.tube((x, y, TROTOAR), (x, y, 2.4), 0.11, mat("7A4E32"), r2=0.08)
            o.ball((x, y, 2.75), 0.78, 0.82, 0.66, mat("3FA457"))
            o.ball((x, y + 0.45, 2.50), 0.48, 0.48, 0.42, mat("2E8B4A"))
            o.ball((x, y - 0.40, 3.05), 0.46, 0.46, 0.40, mat("55B866"))
            o.build()

# --------------------------------------------------------------------------- halte
def halte():
    h = Obj("Halte")
    y0, y1, z = 10.6, 13.8, TROTOAR
    rangka = mat("1F6FB2")
    for y in (y0 + 0.1, y1 - 0.1):
        for x in (-5.50, -4.50):
            h.tube((x, y, z), (x, y, z + 2.30), 0.05, rangka)
    h.box(-5.65, -4.30, y0, y1, z + 2.30, z + 2.45, mat("F2B632"))
    h.box(-5.56, -5.50, y0 + 0.14, y1 - 0.14, z + 0.75, z + 1.55, mat("A9CFE0", rough=0.3))
    h.box(-5.45, -5.05, y0 + 0.3, y1 - 0.3, z + 0.34, z + 0.42, mat("A0673F"))
    for y in (y0 + 0.5, (y0 + y1) / 2, y1 - 0.5):
        h.box(-5.38, -5.12, y - 0.04, y + 0.04, z, z + 0.34, mat("4A4E52"))
    h.box(-4.30, -4.26, y0 + 0.9, y1 - 0.9, z + 2.28, z + 2.62, rangka)
    h.build()
    teks("Tulisan_Halte", "HALTE", (-4.248, (y0 + y1) / 2, z + 2.45), 0.26, mat("FFFFFF", 0.8 if MALAM else 0), "+x")

# --------------------------------------------------------------------------- kemasan (merek fiktif)
def mie(o, x, y, z, warna):
    """Bungkus mie referensi Google: goreng merah-putih pita hijau / kuah hijau-kuning.
    Bantal pipih, segel kerut atas-bawah, foto mie+telur, tulisan generik."""
    goreng = warna in ("D63A2F", "F2C230")
    dasar = "D63A2F" if goreng else "2E8B57"
    o.box(x - 0.035, x + 0.035, y - 0.085, y + 0.085, z + 0.02, z + 0.15, mat(dasar, rough=0.35))
    for z0 in (z, z + 0.15):
        o.box(x - 0.012, x + 0.012, y - 0.085, y + 0.085, z0, z0 + 0.02, mat("E8E8E8", rough=0.3))
    fx = x - 0.036
    if goreng:
        o.box(fx - 0.002, fx, y - 0.082, y + 0.082, z + 0.118, z + 0.148, mat("FFFFFF"))  # putih atas
        o.box(fx - 0.003, fx - 0.001, y - 0.082, y + 0.082, z + 0.104, z + 0.118, mat("1E8A49"))  # pita hijau
        teks("Mie_Teks", "MI GORENG", (fx - 0.004, y, z + 0.088), 0.030, mat("FFD23F"), "-x", maxw=0.132)
    else:
        o.box(fx - 0.002, fx, y - 0.082, y + 0.082, z + 0.118, z + 0.148, mat("D63A2F"))  # pita merah atas
        o.box(fx - 0.002, fx, y - 0.082, y + 0.010, z + 0.045, z + 0.118, mat("F6C945"))  # panel kuning
        teks("Mie_Teks", "MI\nKUAH", (fx - 0.004, y - 0.036, z + 0.088), 0.026, mat("C0392B"), "-x", maxw=0.072)
    o.ball((fx - 0.002, y + 0.038, z + 0.055), 0.006, 0.040, 0.030, mat("2B2B2B"))  # mangkuk hitam
    o.ball((fx - 0.006, y + 0.038, z + 0.060), 0.006, 0.034, 0.024, mat("E8B84A"))  # mie
    o.ball((fx - 0.009, y + 0.030, z + 0.066), 0.005, 0.016, 0.012, mat("FFFFFF"))  # telur
    o.ball((fx - 0.011, y + 0.030, z + 0.066), 0.004, 0.008, 0.006, mat("F39C12"))   # kuning telur

def sabun(o, x, y, z, warna):
    """Sabun batang dalam kotak karton landscape."""
    o.box(x - 0.04, x + 0.04, y - 0.065, y + 0.065, z, z + 0.08, mat(warna))
    o.ball((x - 0.041, y, z + 0.04), 0.004, 0.046, 0.024, mat("FFFFFF"))

def kopi_renteng(o, x, y, ztop, warna):
    """Renteng 5 sachet referensi Google: hitam-merah pita krem / cokelat-emas kopi susu.
    Segel foil perak tiap sachet, gambar cangkir, tulisan generik KOPI / KOPI SUSU."""
    susu = warna == "D9A62E"
    for j in range(5):
        z1 = ztop - j * 0.105
        dasar = "4A2A14" if susu else "1A1A1A"
        bawah = "D9A62E" if susu else "B03A2E"
        o.box(x - 0.008, x + 0.008, y - 0.038, y + 0.038, z1 - 0.055, z1, mat(dasar, rough=0.3))
        o.box(x - 0.008, x + 0.008, y - 0.038, y + 0.038, z1 - 0.10, z1 - 0.055, mat(bawah, rough=0.3))
        o.box(x - 0.009, x + 0.009, y - 0.040, y + 0.040, z1 - 0.008, z1, mat("C9CCD1", rough=0.25))  # segel atas
        o.box(x - 0.009, x - 0.008, y - 0.030, y + 0.030, z1 - 0.062, z1 - 0.048, mat("F1E3C0"))  # pita krem
        o.ball((x - 0.010, y, z1 - 0.082), 0.004, 0.020, 0.014, mat("FFFFFF"))  # cangkir
        o.ball((x - 0.012, y, z1 - 0.080), 0.003, 0.015, 0.009, mat("3B1D0E"))  # kopi di cangkir
        teks("Kopi_Teks", "KOPI\nSUSU" if susu else "KOPI", (x - 0.011, y, z1 - (0.026 if susu else 0.030)),
             0.020 if susu else 0.026, mat("FFD23F" if susu else "FFFFFF"), "-x", maxw=0.058)
        if j < 4:
            o.box(x - 0.002, x + 0.002, y - 0.038, y + 0.038, z1 - 0.105, z1 - 0.10, mat("D9D9D9"))

def rak_warung():
    """Rak dagangan di depan TOKO BERKAH JAYA pertama yang terlihat (sisi kanan)."""
    o = Obj("Rak_Produk_Ruko")
    y0, y1, z = 8.45, 10.15, TROTOAR
    for y in (y0, y1 - 0.04):
        o.box(6.12, 6.48, y, y + 0.04, z, z + 1.25, mat("6B4A32"))
    for h in (0.25, 0.65, 1.05):
        o.box(6.12, 6.48, y0 + 0.04, y1 - 0.04, z + h - 0.035, z + h, mat("A0673F"))
    for i in range(7):
        y = y0 + 0.17 + i * 0.22
        mie(o, 6.20, y, z + 1.05, ["D63A2F", "F2C230", "2E8B57"][i % 3])
        sabun(o, 6.20, y, z + 0.65, ["F28DB2", "58B368", "4A90D9"][i % 3])
        sabun(o, 6.20, y, z + 0.25, ["FFFFFF", "F2C230", "B58AD9"][i % 3])
    o.build()

# --------------------------------------------------------------------------- roda & gerobak
def roda(name, r, w, parent=None, loc=(0, 0, 0)):
    """Roda dengan sumbu X (lokal). Jari-jari terlihat saat berputar."""
    o = Obj(name)
    o.tube((-w / 2, 0, 0), (w / 2, 0, 0), r, mat("17181B", rough=0.9), seg=32)
    o.tube((-w / 2 - 0.006, 0, 0), (w / 2 + 0.006, 0, 0), r * 0.62, mat("C9CDD2", rough=0.35), seg=24)
    for i in range(3):
        a = math.pi * i / 3
        d = Vector((0, math.cos(a), math.sin(a))) * r * 0.56
        for sx in (-1, 1):
            p = Vector((sx * (w / 2 + 0.012), 0, 0))
            o.tube(p - d, p + d, r * 0.05, mat("555A61"), seg=6)
    return o.build(parent=parent, loc=loc)

def gerobak():
    """Gerobak kaki lima; sisi pajang menghadap jalan (-X)."""
    z, y0, y1 = TROTOAR, 4.0, 5.6
    o = Obj("Gerobak_Kaki_Lima")
    kayu, cat = mat("A0673F"), mat("2E86C1")
    o.box(4.85, 5.55, y0, y1, z + 0.34, z + 0.82, cat)
    o.box(4.80, 5.60, y0 - 0.04, y1 + 0.04, z + 0.82, z + 0.87, kayu)
    for x in (4.87, 5.49):
        for y in (y0 + 0.02, y1 - 0.06):
            o.box(x, x + 0.04, y, y + 0.04, z + 0.87, z + 1.75, kayu)
    o.box(4.72, 5.68, y0 - 0.12, y1 + 0.12, z + 1.75, z + 1.85, mat("D63A2F"))
    o.box(5.49, 5.52, y0 + 0.06, y1 - 0.06, z + 0.87, z + 1.55, mat("E9DCC0"))
    o.box(4.92, 5.49, y0 + 0.06, y1 - 0.06, z + 1.165, z + 1.19, kayu)          # ambalan
    for i in range(6):
        y = y0 + 0.20 + i * 0.24
        mie(o, 5.05, y, z + 1.19, ["D63A2F", "F2C230", "2E8B57"][i % 3])
        sabun(o, 5.05, y, z + 0.87, ["F28DB2", "58B368", "4A90D9"][i % 3])
    o.tube((4.86, y0 + 0.05, z + 1.72), (4.86, y1 - 0.05, z + 1.72), 0.012, kayu)  # batang gantung
    for i in range(7):
        kopi_renteng(o, 4.86, y0 + 0.2 + i * 0.2, z + 1.71, ["5A2E1A", "B03A2E", "D9A62E"][i % 3])
    o.box(5.17, 5.23, y0 + 0.12, y0 + 0.18, z, z + 0.34, kayu)                    # kaki depan
    for x in (4.90, 5.50):                                                        # gagang dorong
        o.tube((x, y1, z + 0.75), (x, y1 + 0.30, z + 0.80), 0.022, kayu)
    o.tube((4.90, y1 + 0.30, z + 0.80), (5.50, y1 + 0.30, z + 0.80), 0.025, kayu)
    o.tube((4.82, y1 - 0.35, z + 0.26), (5.58, y1 - 0.35, z + 0.26), 0.02, mat("4A4E52"))  # as roda
    o.build()
    for n, x in (("Kiri", 4.79), ("Kanan", 5.61)):
        roda("Gerobak_Roda_" + n, 0.26, 0.07, loc=(x, y1 - 0.35, z + 0.26))
    teks("Tulisan_Gerobak", "KOPI & MIE", (4.838, (y0 + y1) / 2, z + 0.58), 0.19, mat("FFFFFF"), "-x", maxw=1.3)
    if MALAM:
        l = bpy.data.lights.new("Cahaya_Gerobak", "POINT")
        l.color, l.energy = (1.0, 0.75, 0.45), 18
        link(bpy.data.objects.new(l.name, l)).location = (4.70, (y0 + y1) / 2, z + 1.6)

# --------------------------------------------------------------------------- kendaraan
def motor(name, warna, baju):
    """Motor bebek + pengendara. Depan = +Y lokal, ban menyentuh z = 0."""
    root = empty(name)
    r = 0.25
    wheels = [(roda(name + "_Roda_Depan", r, 0.09, root, (0, 0.55, r)), r),
              (roda(name + "_Roda_Belakang", r, 0.09, root, (0, -0.50, r)), r)]
    b = Obj(name + "_Badan")
    cat, hitam, krom = mat(warna, rough=0.35), mat("1D1E22"), mat("AEB4BA", rough=0.3)
    for sx in (-0.075, 0.075):
        b.tube((sx, 0.55, r), (sx, 0.40, 0.86), 0.022, krom)          # garpu depan
        b.tube((sx, -0.50, r), (sx, -0.12, 0.36), 0.025, hitam)       # lengan ayun
    b.box(-0.10, 0.10, -0.18, 0.24, 0.25, 0.36, hitam)                # mesin + pijakan
    b.box(-0.17, 0.17, -0.02, 0.16, 0.33, 0.36, hitam)
    b.tube((0, 0.22, 0.34), (0, 0.42, 0.74), 0.09, cat)               # tameng depan
    b.ball((0, 0.42, 0.80), 0.14, 0.11, 0.15, cat)
    b.box(-0.13, 0.13, -0.66, -0.06, 0.53, 0.66, cat)                 # bodi belakang
    b.tube((0, -0.10, 0.34), (0, -0.28, 0.58), 0.08, cat)
    b.box(-0.12, 0.12, -0.60, 0.04, 0.66, 0.74, hitam)                # jok
    b.box(-0.08, 0.08, 0.49, 0.72, 0.53, 0.57, cat)                   # spakbor depan
    b.tube((-0.28, 0.38, 0.91), (0.28, 0.38, 0.91), 0.022, hitam)     # setang
    b.ball((0, 0.52, 0.85), 0.065, 0.04, 0.05, lampu("FFF2C4", "F4F4EA", 5.0))
    b.ball((0, -0.67, 0.60), 0.06, 0.03, 0.035, lampu("FF3B2F", "B8332A", 3.0))
    b.build(parent=root)
    p = Obj(name + "_Pengendara")
    kain, celana, kulit = mat(baju), mat("2F3A55"), mat("E8B48C")
    p.ball((0, -0.24, 0.98), 0.17, 0.14, 0.25, kain)
    p.ball((0, -0.20, 1.39), 0.22, 0.22, 0.21, kulit)
    p.ball((0, -0.22, 1.47), 0.245, 0.25, 0.19, mat("26282E", rough=0.3))  # helm
    for sx in (-1, 1):
        p.tube((sx * 0.14, -0.22, 1.08), (sx * 0.23, 0.38, 0.93), 0.05, kain)
        p.ball((sx * 0.23, 0.38, 0.93), 0.05, 0.05, 0.05, kulit)
        p.tube((sx * 0.09, -0.24, 0.79), (sx * 0.17, 0.08, 0.74), 0.065, celana)
        p.tube((sx * 0.17, 0.08, 0.74), (sx * 0.15, 0.10, 0.40), 0.055, celana)
        p.box(sx * 0.10, sx * 0.20, 0.04, 0.22, 0.36, 0.43, hitam)
    p.build(parent=root)
    return root, wheels

def angkot(name, warna):
    root = empty(name)
    r = 0.28
    wheels = []
    for n, x, y in (("DKi", -0.62, 0.95), ("DKa", 0.62, 0.95), ("BKi", -0.62, -0.90), ("BKa", 0.62, -0.90)):
        wheels.append((roda("%s_Roda_%s" % (name, n), r, 0.16, root, (x, y, r)), r))
    b = Obj(name + "_Badan")
    cat, kaca = mat(warna, rough=0.35), mat("5C7F95", rough=0.2)
    for y0, y1 in ((-1.55, -1.24), (-0.56, 0.61), (1.29, 1.55)):   # bagian bawah, sisakan rumah roda
        b.box(-0.70, 0.70, y0, y1, 0.24, 0.62, cat)
    b.box(-0.50, 0.50, -1.24, 1.29, 0.36, 0.62, mat("222327"))     # sasis di antara roda
    b.box(-0.70, 0.70, -1.55, 1.55, 0.62, 0.95, cat)
    b.box(-0.68, 0.68, -1.53, 1.20, 0.95, 1.65, cat)
    b.box(-0.70, 0.70, -1.55, 1.25, 1.65, 1.74, mat("F2F2EC"))
    for sx in (-1, 1):
        for y0 in (-1.40, -0.75, -0.10, 0.60):
            b.box(sx * 0.68, sx * 0.692, y0, y0 + 0.52, 1.08, 1.52, kaca)
        b.box(sx * 0.70, sx * 0.71, -1.55, 1.55, 0.72, 0.82, mat("F2F2EC"))
        b.box(sx * 0.68, sx * 0.82, 1.14, 1.22, 1.02, 1.16, mat("222327"))       # spion
        b.box(sx * 0.36, sx * 0.60, 1.55, 1.57, 0.66, 0.82, lampu("FFF2C4", "F4F4EA", 5.0))
        b.box(sx * 0.46, sx * 0.62, -1.57, -1.55, 0.66, 0.82, lampu("FF3B2F", "B8332A", 3.0))
    b.box(-0.58, 0.58, 1.20, 1.212, 1.06, 1.55, kaca)
    b.box(-0.55, 0.55, -1.542, -1.53, 1.10, 1.50, kaca)
    b.box(-0.30, 0.30, 0.55, 0.85, 1.74, 1.92, mat("F2C230", 1.0 if MALAM else 0))
    b.build(parent=root)
    teks(name + "_Nomor", "64", (0, 0.544, 1.83), 0.15, mat("17181B"), "-y", parent=root)
    return root, wheels

def animasi(veh, x, y_awal, speed, arah):
    """arah +1 = ke +Y, -1 = ke -Y. Roda berputar sesuai jarak tempuh."""
    root, wheels = veh
    root.rotation_euler = (0, 0, 0 if arah > 0 else math.pi)
    for f in range(1, FRAMES + 1):
        d = speed * (f - 1) / FPS
        root.location = (x, y_awal + arah * d, 0)
        root.keyframe_insert("location", frame=f)
        for w, r in wheels:
            w.rotation_euler = (-d / r, 0, 0)      # sumbu lokal: maju = rotasi X negatif
            w.keyframe_insert("rotation_euler", frame=f)

# --------------------------------------------------------------------------- dialog
def titik_dialog():
    """Dua titik berhadapan di trotoar kanan. Rotasi Z = arah hadap untuk model
    yang aslinya menghadap -Y (konvensi depan Blender)."""
    a = empty("Titik_Dialog_A", (4.90, 0.0, TROTOAR), math.pi / 2)    # menghadap +X
    b = empty("Titik_Dialog_B", (5.85, 0.0, TROTOAR), -math.pi / 2)   # menghadap -X
    if OPT["dummy"]:
        for e, warna, arah in ((a, "3E9C62", 1), (b, "D9A62E", -1)):
            x = e.location[0]
            d = Obj("Dummy_" + e.name[-1])
            for sy in (-0.08, 0.08):
                d.tube((x, sy, TROTOAR), (x, sy, TROTOAR + 0.32), 0.055, mat("2F3A55"))
            d.ball((x, 0, TROTOAR + 0.50), 0.14, 0.17, 0.22, mat(warna))
            d.ball((x, 0, TROTOAR + 0.89), 0.22, 0.22, 0.21, mat("E8B48C"))
            d.ball((x - arah * 0.03, 0, TROTOAR + 0.95), 0.22, 0.235, 0.17, mat("1D1A1A"))
            for sy in (-0.08, 0.08):
                d.ball((x + arah * 0.21, sy, TROTOAR + 0.89), 0.015, 0.025, 0.03, mat("17181B"))
            d.build()

# --------------------------------------------------------------------------- kamera & cahaya
def kamera(name, loc, target, lens, shift_y=0.0):
    c = bpy.data.cameras.new(name)
    c.lens, c.sensor_fit, c.sensor_height, c.shift_y = lens, "VERTICAL", 32.0, shift_y
    o = link(bpy.data.objects.new(name, c))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

def cahaya():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Langit")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = srgb((0.16, 0.21, 0.38) if MALAM else (0.68, 0.82, 0.94)) + (1,)
    bg.inputs["Strength"].default_value = 0.9 if MALAM else 0.75
    s = bpy.data.lights.new("Bulan" if MALAM else "Matahari", "SUN")
    s.energy = 0.55 if MALAM else 2.6
    s.color = (0.55, 0.68, 1.0) if MALAM else (1.0, 0.95, 0.86)
    s.angle = math.radians(8)
    link(bpy.data.objects.new(s.name, s)).rotation_euler = (math.radians(42), math.radians(-28), 0)

def pengaturan():
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 720, 1280, 100
    sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, FRAMES
    sc.view_settings.view_transform = "Standard"
    if hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = 32

# --------------------------------------------------------------------------- utama
def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    _MATS.clear()
    pengaturan()
    jalan(); ruko(); tiang_kabel(); lampu_jalan(); pohon(); halte(); rak_warung(); gerobak()

    # lajur kiri (x<0) ke +Y, lajur kanan (x>0) ke -Y
    animasi(motor("Motor_1", "C0392B", "2E8B57"), -2.6, -9.0, 2.6, +1)
    animasi(angkot("Angkot_1", "2FA36B"), -1.9, 0.0, 2.0, +1)
    animasi(angkot("Angkot_2", "E67E22"), 1.9, 27.0, 1.8, -1)
    animasi(motor("Motor_2", "1F5FA8", "D9D9D9"), 2.3, 16.0, 2.4, -1)

    titik_dialog()
    cahaya()
    cams = {
        "jalan": kamera("Kamera_Jalan", (-2.6, -17.0, 4.6), (0.6, 8.0, 2.0), 32),
        "dialog": kamera("Kamera_Dialog", (5.38, -6.0, 1.30), (5.38, 0.0, 1.30), 45, shift_y=0.06),
    }
    sc = bpy.context.scene
    sc.camera = cams.get(OPT["kamera"], cams["jalan"])
    sc.frame_set(OPT["frame"])

    if OPT["simpan"]:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OPT["simpan"]))
    if OPT["render"]:
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.abspath(OPT["render"])
        bpy.ops.render.render(write_still=True)
    if OPT["video"]:
        st = sc.render.image_settings
        if hasattr(st, "media_type"):          # Blender 5.x
            st.media_type = "VIDEO"
        st.file_format = "FFMPEG"
        sc.render.ffmpeg.format = "MPEG4"
        sc.render.ffmpeg.codec = "H264"
        sc.render.ffmpeg.constant_rate_factor = "HIGH"
        sc.render.filepath = os.path.abspath(OPT["video"])
        bpy.ops.render.render(animation=True)

if __name__ == "__main__":
    main()
