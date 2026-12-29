# -*- coding: utf-8 -*-
"""
STASIUN KOTA KECIL INDONESIA 1990-an - malam, video vertikal 720x1280
Target: Blender 4.5 (bpy), tanpa aset atau tekstur eksternal.

Pakai: buka di Text Editor lalu Run Script, atau
    blender -b -P stasiun_kota_kecil_90an.py

Fungsi:
    buat_stasiun_kota()                  membangun seluruh lokasi
    nyalakan_lampu(malam=True)           True = malam, False = siang
    kedip_lampu(frame)                   kedip horor lampu peron pada frame tertentu
    animasikan_kedip(awal, akhir)        menanam keyframe kedip untuk render animasi
    buka_pintu(persen), buka_jendela(persen)   0.0 tertutup ... 1.0 terbuka

Sumbu: X sejajar rel, -Y arah rel dan kamera, +Y arah bangunan.
Origin (0,0,0) = tengah peron di permukaan tanah. Satuan meter.
"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix

KOLEKSI = "STN_STASIUN_KOTA"
TEBAL_GARIS = 0.012
PH = 0.50                 # tinggi peron
TD = PH + 4.00            # tinggi dinding (puncak)
NAMA_KOTA = "SUKAMAJU"
LAMPU_X = (-10.0, -2.55, 3.6, 10.0)

_mat = {}


# ------------------------------------------------------------------ material
def _linear(h):
    def c(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (c(int(h[0:2], 16)), c(int(h[2:4], 16)), c(int(h[4:6], 16)), 1.0)


def mat(nama, hexa, rough=0.85, pendar=0.0):
    if nama in _mat:
        return _mat[nama]
    m = bpy.data.materials.new("STN_M_" + nama)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    warna = _linear(hexa)
    b.inputs["Base Color"].default_value = warna
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.2
    b.inputs["Emission Color"].default_value = warna
    b.inputs["Emission Strength"].default_value = pendar
    m.diffuse_color = warna
    _mat[nama] = m
    return m


def mat_kaca():
    if "kaca" in _mat:
        return _mat["kaca"]
    m = mat("kaca", "7FB8C8", 0.15)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.22
    return m


def mat_garis():
    """Hitam hanya untuk sisi depan cangkang pada sinar kamera; selain itu tembus."""
    if "garis" in _mat:
        return _mat["garis"]
    m = bpy.data.materials.new("STN_M_garis")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    keluar = nt.nodes.new("ShaderNodeOutputMaterial")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    jalur = nt.nodes.new("ShaderNodeLightPath")
    bukan_belakang = nt.nodes.new("ShaderNodeMath")
    bukan_belakang.operation = "SUBTRACT"
    bukan_belakang.inputs[0].default_value = 1.0
    faktor = nt.nodes.new("ShaderNodeMath")
    faktor.operation = "MULTIPLY"
    tembus = nt.nodes.new("ShaderNodeBsdfTransparent")
    hitam = nt.nodes.new("ShaderNodeEmission")
    hitam.inputs["Color"].default_value = (0.003, 0.003, 0.004, 1)
    campur = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], bukan_belakang.inputs[1])
    nt.links.new(bukan_belakang.outputs[0], faktor.inputs[0])
    nt.links.new(jalur.outputs["Is Camera Ray"], faktor.inputs[1])
    nt.links.new(faktor.outputs[0], campur.inputs["Fac"])
    nt.links.new(tembus.outputs[0], campur.inputs[1])
    nt.links.new(hitam.outputs[0], campur.inputs[2])
    nt.links.new(campur.outputs[0], keluar.inputs["Surface"])
    m.use_backface_culling = True
    m.diffuse_color = (0, 0, 0, 1)
    _mat["garis"] = m
    return m


# ------------------------------------------------------------------ geometri
class Bentuk:
    """Kumpulan bagian yang menjadi satu objek."""
    def __init__(self):
        self.v, self.f, self.fm, self.m = [], [], [], []

    def _idx(self, m):
        if m not in self.m:
            self.m.append(m)
        return self.m.index(m)

    def tambah(self, verts, faces, m):
        n = len(self.v)
        self.v += [Vector(p) for p in verts]
        i = self._idx(m)
        for f in faces:
            self.f.append([n + k for k in f])
            self.fm.append(i)

    def kotak(self, x0, x1, y0, y1, z0, z1, m):
        v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.tambah(v, f, m)

    def prisma_x(self, profil, x0, x1, m):
        """profil = daftar (y, z), diekstrusi sepanjang X."""
        n = len(profil)
        luas = sum(profil[i][0] * profil[(i + 1) % n][1] -
                   profil[(i + 1) % n][0] * profil[i][1] for i in range(n))
        if luas < 0:
            profil = profil[::-1]
        v = [(x0, y, z) for y, z in profil] + [(x1, y, z) for y, z in profil]
        f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
        f += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        self.tambah(v, f, m)

    def silinder(self, p0, p1, r0, m, r1=None, seg=14):
        r1 = r0 if r1 is None else r1
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0).normalized()
        a = d.orthogonal().normalized()
        b = d.cross(a)
        v = []
        for p, r in ((p0, r0), (p1, r1)):
            for i in range(seg):
                t = 2 * math.pi * i / seg
                v.append(p + a * math.cos(t) * r + b * math.sin(t) * r)
        f = [tuple(range(seg))[::-1], tuple(range(seg, 2 * seg))]
        f += [(i, (i + 1) % seg, (i + 1) % seg + seg, i + seg) for i in range(seg)]
        self.tambah(v, f, m)

    def pelat_berlubang(self, x0, x1, z0, z1, y0, y1, lubang, m):
        """Pelat tegak (bidang XZ) berlubang, satu permukaan tertutup utuh."""
        xs = sorted({x0, x1, *[h[0] for h in lubang], *[h[1] for h in lubang]})
        zs = sorted({z0, z1, *[h[2] for h in lubang], *[h[3] for h in lubang]})
        isi = set()
        for i in range(len(xs) - 1):
            for k in range(len(zs) - 1):
                cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
                if not any(h[0] < cx < h[1] and h[2] < cz < h[3] for h in lubang):
                    isi.add((i, k))
        titik, verts, faces = {}, [], []

        def t(i, j, k):
            if (i, j, k) not in titik:
                titik[(i, j, k)] = len(verts)
                verts.append((xs[i], (y0, y1)[j], zs[k]))
            return titik[(i, j, k)]

        for i, k in sorted(isi):
            a, b = i + 1, k + 1
            faces.append((t(i, 0, k), t(a, 0, k), t(a, 0, b), t(i, 0, b)))
            faces.append((t(a, 1, k), t(i, 1, k), t(i, 1, b), t(a, 1, b)))
            if (i - 1, k) not in isi:
                faces.append((t(i, 1, k), t(i, 0, k), t(i, 0, b), t(i, 1, b)))
            if (i + 1, k) not in isi:
                faces.append((t(a, 0, k), t(a, 1, k), t(a, 1, b), t(a, 0, b)))
            if (i, k - 1) not in isi:
                faces.append((t(i, 1, k), t(a, 1, k), t(a, 0, k), t(i, 0, k)))
            if (i, k + 1) not in isi:
                faces.append((t(i, 0, b), t(a, 0, b), t(a, 1, b), t(i, 1, b)))
        self.tambah(verts, faces, m)

    def jadi(self, nama, origin=(0, 0, 0), garis=True, tebal=TEBAL_GARIS):
        o = Vector(origin)
        me = bpy.data.meshes.new("STN_" + nama)
        me.from_pydata([p - o for p in self.v], [], self.f)
        for m in self.m:
            me.materials.append(m)
        for p, i in zip(me.polygons, self.fm):
            p.material_index = i
        me.update()
        ob = _taut("STN_" + nama, me)
        ob.location = o
        if garis:
            _beri_garis(ob, tebal)
        return ob


def _taut(nama, data):
    ob = bpy.data.objects.new(nama, data)
    bpy.data.collections[KOLEKSI].objects.link(ob)
    return ob


def _beri_garis(ob, tebal):
    n = len(ob.data.materials)
    for _ in range(n):
        ob.data.materials.append(mat_garis())
    s = ob.modifiers.new("STN_garis", "SOLIDIFY")
    s.thickness = tebal
    s.offset = 1.0
    s.use_flip_normals = True
    s.use_rim = False
    s.use_even_offset = True
    s.use_quality_normals = True
    s.material_offset = n


def induk(anak, ortu):
    bpy.context.view_layer.update()
    anak.parent = ortu
    anak.matrix_parent_inverse = ortu.matrix_world.inverted()


def teks(nama, isi, pusat, lebar, tinggi, m, tebal=0.008):
    """Teks menghadap -Y (terbaca dari kamera, tidak cermin).
    pusat = titik tengah muka BELAKANG huruf; otomatis dikecilkan agar muat."""
    cu = bpy.data.curves.new("STN_c", "FONT")
    cu.body = isi
    cu.size = 1.0
    cu.align_x = "CENTER"
    tmp = _taut("STN_tmp", cu)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    s = min(lebar / (max(xs) - min(xs)), tinggi / (max(ys) - min(ys)))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    bm = bmesh.new()
    bm.from_mesh(me)
    for v in bm.verts:
        v.co = Vector(((v.co.x - cx) * s, 0.0, (v.co.y - cy) * s))
    bm.normal_update()
    for f in bm.faces:
        if f.normal.y > 0:
            f.normal_flip()
    hasil = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [g for g in hasil["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.y -= tebal
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(m)
    me.name = "STN_" + nama
    ob = _taut("STN_" + nama, me)
    ob.location = pusat
    return ob


def lampu(nama, jenis, lokasi, warna, energi, ukuran=0.1):
    li = bpy.data.lights.new("STN_" + nama, jenis)
    li.color = warna
    li.energy = energi
    if jenis == "POINT":
        li.shadow_soft_size = ukuran
    ob = _taut("STN_" + nama, li)
    ob.location = lokasi
    ob["energi_dasar"] = energi
    return ob


# ------------------------------------------------------------------ lingkungan
def _tanah_peron():
    b = Bentuk()
    b.kotak(-30, 30, -16, 16, -0.2, 0.0, mat("tanah", "4F5B35"))
    b.jadi("tanah", garis=False)
    b = Bentuk()
    b.kotak(-12, 12, -3, 3, 0, PH, mat("peron", "9A968C"))
    b.jadi("peron")
    b = Bentuk()
    b.kotak(-11.98, 11.98, -2.96, -2.84, PH, PH + 0.004, mat("kuning", "F2C21A"))
    b.jadi("garis_aman", garis=False)


def _rel():
    rng = random.Random(1990)
    batu = []
    for i in range(3):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.048)
        for v in bm.verts:
            v.co *= rng.uniform(0.7, 1.0)
        dasar = min(v.co.z for v in bm.verts)
        bm.verts.index_update()
        batu.append(([v.co - Vector((0, 0, dasar)) for v in bm.verts],
                     [[v.index for v in f.verts] for f in bm.faces]))
        bm.free()

    for j, yc in enumerate((-4.6, -7.8), 1):
        b = Bentuk()
        b.prisma_x([(yc - 1.45, 0), (yc + 1.45, 0), (yc + 1.25, 0.16), (yc - 1.25, 0.16)],
                   -18, 18, mat("balas", "716B63"))
        b.jadi("balas_%d" % j)

        bantalan = Bentuk()
        xs = [-17.7 + 0.6 * i for i in range(60)]
        for x in xs:
            bantalan.kotak(x - 0.12, x + 0.12, yc - 1.05, yc + 1.05,
                           0.16, 0.26, mat("kayu_bantalan", "5B3A22"))
        bantalan.jadi("bantalan_%d" % j, tebal=0.008)

        # profil rel: kaki, badan, kepala. Sepur 1067 mm, lurus sejajar sumbu X.
        for k, sisi in enumerate((-1, 1), 1):
            y = yc + sisi * 0.5685
            profil = [(y - 0.065, 0.26), (y + 0.065, 0.26), (y + 0.065, 0.28),
                      (y + 0.012, 0.29), (y + 0.012, 0.35), (y + 0.035, 0.36),
                      (y + 0.035, 0.40), (y - 0.035, 0.40), (y - 0.035, 0.36),
                      (y - 0.012, 0.35), (y - 0.012, 0.29), (y - 0.065, 0.28)]
            r = Bentuk()
            r.prisma_x(profil, -18, 18, mat("baja", "A9B0BA", 0.35))
            r.jadi("rel_%d_%d" % (j, k), tebal=0.007)

        # kerikil: satu objek per jalur, hanya di sela bantalan, duduk di atas balas
        kr = Bentuk()
        for x in xs[:-1]:
            for n in range(7):
                px = x + rng.uniform(0.18, 0.42)
                py = yc - 1.01 + n * 0.337 + rng.uniform(-0.09, 0.09)
                verts, faces = batu[rng.randrange(3)]
                putar = Matrix.Rotation(rng.uniform(0, 6.28), 3, "Z")
                kr.tambah([putar @ v + Vector((px, py, 0.16)) for v in verts], faces,
                          mat("kerikil%d" % (n % 3), ("6E6A66", "84807A", "5A5652")[n % 3]))
        kr.jadi("kerikil_%d" % j, garis=False)


# ------------------------------------------------------------------ bangunan
PINTU = (-0.80, 0.80, PH, PH + 2.40)
LOKET = (-4.60, -3.20, PH + 1.00, PH + 2.10)
JENDELA = ((1.45, 2.85, PH + 0.95, PH + 2.35), (3.45, 4.85, PH + 0.95, PH + 2.35))


def _bangunan():
    krem = mat("krem", "F1DDAE")
    trim = mat("trim", "7B3F25")
    b = Bentuk()
    b.kotak(-5.7, 5.7, 3.0, 7.7, 0, PH, mat("fondasi", "8B857B"))
    b.jadi("fondasi")

    b = Bentuk()
    b.pelat_berlubang(-5.3, 5.3, PH, TD, 3.0, 3.2, [PINTU, LOKET, *JENDELA], krem)
    b.jadi("dinding_depan")
    b = Bentuk()
    b.kotak(-5.3, 5.3, 7.3, 7.5, PH, TD, krem)
    b.jadi("dinding_belakang")

    # atap pelana terakota
    ym, zr, t = 5.25, TD + 1.55, 0.14
    k = (zr - TD) / (ym - 3.0)
    ze = TD - k * 0.40
    for nama, x0, x1 in (("kiri", -5.5, -5.3), ("kanan", 5.3, 5.5)):
        b = Bentuk()
        b.prisma_x([(3.0, PH), (7.5, PH), (7.5, TD), (ym, zr), (3.0, TD)], x0, x1, krem)
        b.jadi("dinding_" + nama)

    b = Bentuk()
    terakota = mat("terakota", "C4512C")
    b.prisma_x([(2.6, ze), (ym, zr), (7.9, ze), (7.9, ze + t), (ym, zr + t),
                (2.6, ze + t)], -6.0, 6.0, terakota)
    jalur = mat("terakota_tua", "9E3B20")
    for i in range(23):                       # alur genteng
        x = -5.88 + i * (11.76 / 22)
        for ya, za, yb, zb in ((2.6, ze, ym - 0.12, zr - 0.12 * k),
                               (ym + 0.12, zr - 0.12 * k, 7.9, ze)):
            b.prisma_x([(ya, za + t), (yb, zb + t), (yb, zb + t + 0.045),
                        (ya, za + t + 0.045)], x - 0.05, x + 0.05, jalur)
    b.silinder((-6.05, ym, zr + t + 0.03), (6.05, ym, zr + t + 0.03), 0.11, jalur)
    b.jadi("atap")

    b = Bentuk()
    b.kotak(-5.3, 5.3, 3.2, 7.3, TD - 0.06, TD, mat("plafon", "E6D6B8"))
    b.jadi("plafon", garis=False)

    # kusen (menempel di muka depan, mengelilingi bukaan)
    def kusen(nama, h, bawah=True):
        x0, x1, z0, z1 = h
        e = 0.09
        bt = Bentuk()
        zb = z0 - e if bawah else z0
        bt.pelat_berlubang(x0 - e, x1 + e, zb, z1 + e, 2.96, 3.0,
                           [(x0, x1, z0, z1)], trim)
        bt.jadi("kusen_" + nama, tebal=0.008)

    kusen("pintu", PINTU, bawah=False)
    kusen("loket", LOKET)
    for i, h in enumerate(JENDELA, 1):
        kusen("jendela_%d" % i, h)

    b = Bentuk()                                # lis bawah, terputus di pintu
    for x0, x1 in ((-5.3, -0.89), (0.89, 5.3)):
        b.kotak(x0, x1, 2.97, 3.0, PH, PH + 0.55, mat("lis", "2F7F74"))
    b.jadi("lis_bawah", tebal=0.008)


def _pintu_jendela():
    kayu = mat("kayu_pintu", "2F7F74")
    kuning = mat("kuningan", "E0A82E", 0.4)
    x0, x1, z0, z1 = PINTU
    for nama, engsel, s, arah in (("kiri", x0 + 0.004, 1, 1), ("kanan", x1 - 0.004, -1, -1)):
        def xr(a, c):
            return sorted((engsel + s * a, engsel + s * c))
        b = Bentuk()
        a, c = xr(0, 0.790)
        b.kotak(a, c, 3.03, 3.08, z0 + 0.018, z1 - 0.006, kayu)
        for za, zb in ((0.2, 0.95), (1.25, 2.18)):
            a, c = xr(0.13, 0.66)
            b.kotak(a, c, 3.015, 3.03, z0 + za, z0 + zb, mat("panel", "3C9A8B"))
        a, c = xr(0.69, 0.74)
        b.kotak(a, c, 2.985, 3.03, z0 + 1.06, z0 + 1.13, kuning)
        ob = b.jadi("pintu_" + nama, origin=(engsel, 3.08, z0), tebal=0.007)
        ob["sudut_buka"] = arah * 90.0

    for i, (x0, x1, z0, z1) in enumerate(JENDELA, 1):
        w = (x1 - x0) / 2 - 0.006
        for nama, engsel, s in (("kiri", x0 + 0.004, 1), ("kanan", x1 - 0.004, -1)):
            a, c = sorted((engsel, engsel + s * w))
            zm = (z0 + z1) / 2
            lubang = [(a + 0.07, c - 0.07, z0 + 0.08, zm - 0.03),
                      (a + 0.07, c - 0.07, zm + 0.03, z1 - 0.08)]
            b = Bentuk()
            b.pelat_berlubang(a, c, z0 + 0.008, z1 - 0.008, 3.02, 3.065, lubang, kayu)
            daun = b.jadi("jendela_%d_%s" % (i, nama), origin=(engsel, 3.02, z0), tebal=0.007)
            daun["sudut_buka"] = -s * 90.0
            g = Bentuk()
            for h in lubang:
                g.kotak(h[0], h[1], 3.04, 3.046, h[2], h[3], mat_kaca())
            kaca = g.jadi("kaca_%d_%s" % (i, nama), origin=(engsel, 3.02, z0), garis=False)
            induk(kaca, daun)


def _loket():
    x0, x1, z0, z1 = LOKET
    besi = mat("besi_loket", "26303A", 0.5)
    b = Bentuk()
    b.kotak(x0, x1, 3.06, 3.09, z0 + 0.16, z0 + 0.19, besi)   # ambang celah karcis
    for i in range(1, 10):
        x = x0 + i * (x1 - x0) / 10
        b.silinder((x, 3.075, z0 + 0.19), (x, 3.075, z1), 0.014, besi, seg=8)
    b.jadi("loket_jeruji", tebal=0.006)
    b = Bentuk()
    b.kotak(x0 - 0.1, x1 + 0.1, 2.76, 2.96, z0 - 0.07, z0, mat("meja", "8A5230"))
    b.jadi("loket_meja")
    b = Bentuk()
    b.kotak(-4.85, -2.95, 2.94, 3.0, PH + 2.30, PH + 2.62, mat("papan_loket", "F7F0DC"))
    b.jadi("loket_papan")
    teks("loket_teks", "LOKET KARCIS", (-3.9, 2.94, PH + 2.46), 1.7, 0.2,
         mat("tinta", "8E1F16"))
    b = Bentuk()                                  # bilik petugas di dalam
    kayu = mat("meja", "8A5230")
    b.kotak(-4.8, -3.0, 3.45, 3.95, PH + 0.95, PH + 1.0, kayu)
    for x in (-4.76, -3.11):
        b.kotak(x, x + 0.07, 3.5, 3.9, PH + 0.012, PH + 0.95, kayu)
    b.jadi("loket_meja_dalam")


def _papan_jam():
    # papan nama STASIUN
    zc = PH + 3.36
    b = Bentuk()
    b.kotak(-2.0, 2.0, 2.92, 3.0, zc - 0.36, zc + 0.36, mat("papan_hijau", "14603F"))
    b.jadi("papan_stasiun")
    teks("teks_stasiun", "STASIUN", (0, 2.92, zc), 3.4, 0.48,
         mat("huruf_krem", "FFF1C4", pendar=0.7), tebal=0.02)

    # jam dinding, pukul 12.00
    zj = PH + 2.75
    b = Bentuk()
    b.silinder((0, 3.0, zj), (0, 2.92, zj), 0.245, mat("trim", "7B3F25"), seg=32)
    b.jadi("jam_badan")
    b = Bentuk()
    b.silinder((0, 2.92, zj), (0, 2.91, zj), 0.21, mat("muka_jam", "FFF8E1", pendar=0.35), seg=32)
    b.jadi("jam_muka", garis=False)
    hitam = mat("jarum", "141414")
    b = Bentuk()
    for i in range(12):
        if i % 3:
            a = math.radians(30 * i)
            p = Vector((math.sin(a) * 0.172, 2.91, zj + math.cos(a) * 0.172))
            b.silinder(p, p + Vector((0, -0.004, 0)), 0.008, hitam, seg=8)
    b.jadi("jam_titik", garis=False)
    for s, a in (("12", 0), ("3", 90), ("6", 180), ("9", 270)):
        r = math.radians(a)
        teks("jam_angka_" + s, s, (math.sin(r) * 0.168, 2.91, zj + math.cos(r) * 0.168),
             0.062, 0.046, hitam, tebal=0.004)
    b = Bentuk()
    b.kotak(-0.018, 0.018, 2.900, 2.904, zj - 0.02, zj + 0.088, hitam)   # jarum jam
    b.jadi("jarum_jam", origin=(0, 2.902, zj), garis=False)
    b = Bentuk()
    b.kotak(-0.008, 0.008, 2.896, 2.900, zj - 0.03, zj + 0.128, hitam)   # jarum menit
    b.jadi("jarum_menit", origin=(0, 2.898, zj), garis=False)
    b = Bentuk()
    b.silinder((0, 2.910, zj), (0, 2.904, zj), 0.010, hitam, seg=10)
    b.silinder((0, 2.896, zj), (0, 2.890, zj), 0.020, hitam, seg=10)
    b.jadi("jam_poros", garis=False)

    # papan jadwal keberangkatan
    b = Bentuk()
    b.kotak(-2.82, -1.08, 2.96, 3.0, PH + 0.80, PH + 2.20, mat("papan_hitam", "17212B"))
    b.jadi("jadwal_papan")
    putih = mat("kapur", "F4F4E8", pendar=0.35)
    kuning = mat("kapur_kuning", "FFD34D", pendar=0.45)
    teks("jadwal_judul", "JADWAL KEBERANGKATAN", (-1.95, 2.96, PH + 2.07), 1.56, 0.11, kuning)
    baris = [("KERETA", "TUJUAN", "JAM"), ("FAJAR", "BANDUNG", "05.40"),
             ("SENJA", "JAKARTA", "17.15"), ("LOKAL", "CIREBON", "19.30"),
             ("MALAM", "SURABAYA", "23.55")]
    for i, isi in enumerate(baris):
        z = PH + 1.84 - i * 0.215
        for k, (cx, lb) in enumerate(((-2.49, 0.48), (-1.90, 0.56), (-1.31, 0.34))):
            teks("jadwal_%d_%d" % (i, k), isi[k], (cx, 2.96, z), lb, 0.09,
                 kuning if i == 0 else putih, tebal=0.004)


def _papan_kota():
    b = Bentuk()
    besi = mat("besi_tua", "2E4A45", 0.6)
    for x in (-5.9, -4.6):
        b.silinder((x, -1.2, PH), (x, -1.2, PH + 1.55), 0.055, besi)
    b.jadi("kota_tiang")
    b = Bentuk()
    b.kotak(-6.15, -4.35, -1.24, -1.16, PH + 1.55, PH + 2.35, mat("papan_putih", "F7F0DC"))
    b.jadi("kota_papan")
    tinta = mat("tinta_biru", "123A6B")
    teks("kota_nama", NAMA_KOTA, (-5.25, -1.24, PH + 2.06), 1.6, 0.3, tinta)
    teks("kota_tinggi", "+ 54 M", (-5.25, -1.24, PH + 1.71), 1.0, 0.16, tinta)


# ------------------------------------------------------------------ perabot
def _bangku(nama, xc, y0, z, lebar=1.6):
    """y0 = tepi depan bangku; sandaran di sisi +Y."""
    kayu = mat("kayu_bangku", "A8672F")
    besi = mat("besi_tua", "2E4A45", 0.6)
    b = Bentuk()
    for x in (xc - lebar / 2 + 0.08, xc + lebar / 2 - 0.14):
        for y in (y0 + 0.04, y0 + 0.46):
            b.kotak(x, x + 0.06, y, y + 0.06, z, z + 0.42, besi)
        b.kotak(x, x + 0.06, y0 + 0.52, y0 + 0.58, z + 0.42, z + 0.92, besi)
        b.kotak(x, x + 0.06, y0 + 0.04, y0 + 0.58, z + 0.36, z + 0.42, besi)
    for i in range(4):
        y = y0 + i * 0.132
        b.kotak(xc - lebar / 2, xc + lebar / 2, y, y + 0.11, z + 0.42, z + 0.46, kayu)
    for h in (0.58, 0.74, 0.90):
        b.kotak(xc - lebar / 2, xc + lebar / 2, y0 + 0.485, y0 + 0.52, z + h - 0.06, z + h + 0.05, kayu)
    b.jadi(nama, tebal=0.008)


def _koper(nama, xc, yc, z, l, d, t, warna):
    badan = mat("koper_" + warna, warna, 0.6)
    tali = mat("tali_koper", "3A2316")
    logam = mat("kuningan", "E0A82E", 0.4)
    b = Bentuk()
    b.kotak(xc - l / 2, xc + l / 2, yc - d / 2, yc + d / 2, z, z + t, badan)
    for s in (-0.28, 0.28):
        x = xc + s * l
        b.kotak(x - 0.028, x + 0.028, yc - d / 2 - 0.008, yc - d / 2, z, z + t, tali)
        b.kotak(x - 0.028, x + 0.028, yc - d / 2, yc + d / 2, z + t, z + t + 0.008, tali)
        b.kotak(x - 0.022, x + 0.022, yc - d / 2 - 0.022, yc - d / 2 - 0.008,
                z + t * 0.62, z + t * 0.8, logam)
    for x in (xc - 0.08, xc + 0.06):
        b.kotak(x, x + 0.02, yc - d / 2 - 0.05, yc - d / 2, z + t * 0.42, z + t * 0.55, logam)
    b.kotak(xc - 0.08, xc + 0.08, yc - d / 2 - 0.07, yc - d / 2 - 0.05,
            z + t * 0.42, z + t * 0.55, tali)
    return b.jadi(nama, tebal=0.007)


def _gerobak_koper():
    xc, yc = 4.9, -0.9
    kayu = mat("kayu_gerobak", "B5742F")
    besi = mat("besi_merah", "A82F22", 0.6)
    ban = mat("ban", "1C1C1E")
    b = Bentuk()
    for i in range(5):
        y = yc - 0.45 + i * 0.184
        b.kotak(xc - 0.85, xc + 0.85, y, y + 0.164, PH + 0.40, PH + 0.46, kayu)
    for x in (xc - 0.6, xc + 0.6):
        b.kotak(x - 0.04, x + 0.04, yc - 0.45, yc + 0.45, PH + 0.36, PH + 0.40, besi)
        b.silinder((x, yc - 0.52, PH + 0.18), (x, yc + 0.52, PH + 0.18), 0.025, besi, seg=8)
        for y in (yc - 0.52, yc + 0.52):
            b.silinder((x, y - 0.04, PH + 0.18), (x, y + 0.04, PH + 0.18), 0.18, ban, seg=20)
            yl = y - 0.048 if y < yc else y + 0.04
            b.silinder((x, yl, PH + 0.18), (x, yl + 0.008, PH + 0.18), 0.075, besi)
            # garpu penyangga roda di sisi dalam
            yg = y + 0.05 if y < yc else y - 0.08
            b.kotak(x - 0.03, x + 0.03, yg, yg + 0.03, PH + 0.18, PH + 0.40, besi)
    for y in (yc - 0.40, yc + 0.40):
        b.silinder((xc + 0.80, y, PH + 0.46), (xc + 0.80, y, PH + 1.12), 0.025, besi, seg=8)
    b.silinder((xc + 0.80, yc - 0.42, PH + 1.12), (xc + 0.80, yc + 0.42, PH + 1.12), 0.03, besi)
    b.jadi("gerobak_bagasi", origin=(xc, yc, PH), tebal=0.008)

    z = PH + 0.46
    _koper("koper_gerobak_1", xc - 0.28, yc, z, 0.78, 0.46, 0.34, "8C4A24")
    _koper("koper_gerobak_2", xc - 0.30, yc, z + 0.348, 0.62, 0.40, 0.27, "1F6F72")
    _koper("koper_gerobak_3", xc + 0.45, yc + 0.05, z, 0.50, 0.34, 0.42, "B3372B")
    _koper("koper_lantai", -1.7, 1.85, PH, 0.56, 0.28, 0.44, "7A5A2E")


def _interior():
    b = Bentuk()
    for i in range(14):
        for k in range(6):
            x, y = -5.3 + i * (10.6 / 14), 3.2 + k * (4.1 / 6)
            b.kotak(x, x + 10.6 / 14, y, y + 4.1 / 6, PH, PH + 0.012,
                    mat("ubin_%d" % ((i + k) % 2), "D9C7A0" if (i + k) % 2 else "9C5A3C"))
    b.jadi("ubin", garis=False)
    _bangku("bangku_dalam_1", -0.9, 6.55, PH + 0.012, 1.7)
    _bangku("bangku_dalam_2", 1.2, 6.55, PH + 0.012, 1.7)
    b = Bentuk()
    b.kotak(-0.85, 0.85, 7.26, 7.3, PH + 1.35, PH + 2.45, mat("trim", "7B3F25"))
    b.jadi("peta_bingkai")
    b = Bentuk()
    b.kotak(-0.77, 0.77, 7.25, 7.26, PH + 1.43, PH + 2.37, mat("peta", "BFE3D0"))
    b.jadi("peta_kertas", garis=False)
    teks("peta_judul", "PETA JALUR KERETA", (0, 7.25, PH + 2.22), 1.3, 0.11,
         mat("tinta_biru", "123A6B"))
    b = Bentuk()
    merah = mat("tinta", "8E1F16")
    b.kotak(-0.6, 0.6, 7.245, 7.25, PH + 1.78, PH + 1.80, merah)
    for x in (-0.6, -0.2, 0.2, 0.6):
        b.silinder((x, 7.245, PH + 1.79), (x, 7.235, PH + 1.79), 0.045, merah)
    b.jadi("peta_jalur", garis=False)
    b = Bentuk()
    besi = mat("besi_tua", "2E4A45", 0.6)
    b.silinder((0, 5.0, TD - 0.06), (0, 5.0, TD - 0.9), 0.012, besi, seg=6)
    b.silinder((0, 5.0, TD - 0.9), (0, 5.0, TD - 1.06), 0.05, besi, r1=0.24)
    b.jadi("lampu_gantung", tebal=0.007)
    b = Bentuk()
    b.silinder((0, 5.0, TD - 1.06), (0, 5.0, TD - 1.14), 0.08,
               mat("bohlam_dalam", "FFD58A", pendar=5.0), r1=0.04)
    b.jadi("bohlam_dalam", garis=False)
    lampu("cahaya_ruang", "POINT", (0, 4.9, PH + 2.5), (1.0, 0.72, 0.42), 130, 0.15)
    lampu("cahaya_loket", "POINT", (-3.9, 3.6, PH + 2.4), (1.0, 0.75, 0.45), 30, 0.08)


# ------------------------------------------------------------------ lampu peron
def _lampu_peron():
    besi = mat("besi_tiang", "1F4D45", 0.5)
    y = -2.62
    for i, x in enumerate(LAMPU_X, 1):
        b = Bentuk()
        b.silinder((x, y, PH), (x, y, PH + 0.10), 0.16, besi)
        b.silinder((x, y, PH + 0.10), (x, y, PH + 3.40), 0.065, besi, r1=0.045)
        b.silinder((x, y, PH + 3.40), (x, y + 0.65, PH + 3.40), 0.035, besi, seg=8)
        b.silinder((x, y + 0.65, PH + 3.415), (x, y + 0.65, PH + 3.28), 0.04, besi, seg=8)
        b.silinder((x, y + 0.65, PH + 3.28), (x, y + 0.65, PH + 3.12), 0.07, besi, r1=0.26)
        b.jadi("tiang_lampu_%d" % i, origin=(x, y, PH), tebal=0.009)
        m = mat("bohlam_%d" % i, "FFC86A", pendar=7.0)
        g = Bentuk()
        g.silinder((x, y + 0.65, PH + 3.12), (x, y + 0.65, PH + 3.02), 0.11, m, r1=0.05)
        g.jadi("bohlam_%d" % i, garis=False)
        lampu("cahaya_peron_%d" % i, "POINT", (x, y + 0.65, PH + 2.92),
              (1.0, 0.68, 0.34), 170, 0.1)


def _atur_lampu(i, faktor):
    ob = bpy.data.objects.get("STN_cahaya_peron_%d" % i)
    if ob is None:
        return
    ob.data.energy = ob["energi_dasar"] * faktor
    bohlam = bpy.data.objects["STN_bohlam_%d" % i]
    n = bohlam.data.materials[0].node_tree.nodes["Principled BSDF"]
    n.inputs["Emission Strength"].default_value = 7.0 * faktor


def _faktor_kedip(frame, i):
    """Deterministik: frame yang sama selalu memberi hasil sama."""
    blok = frame // 18
    r = random.Random(blok * 131 + i * 7919 + 17)
    kuat = 0.55 if i in (2, 3) else 0.25      # peluang gangguan per blok
    if r.random() > kuat:
        return 1.0
    j = random.Random(frame * 977 + i * 31).random()
    if j < 0.40:
        return 0.02
    if j < 0.60:
        return 0.35
    return 1.0


def kedip_lampu(frame):
    """Lampu peron berkedip horor. Tidak berefek bila mode siang."""
    malam = bpy.context.scene.get("stn_malam", True)
    for i in range(1, len(LAMPU_X) + 1):
        _atur_lampu(i, _faktor_kedip(int(frame), i) if malam else 0.0)


def animasikan_kedip(awal=1, akhir=240):
    for f in range(awal, akhir + 1):
        kedip_lampu(f)
        for i in range(1, len(LAMPU_X) + 1):
            li = bpy.data.objects["STN_cahaya_peron_%d" % i].data
            li.keyframe_insert("energy", frame=f)
            m = bpy.data.objects["STN_bohlam_%d" % i].data.materials[0]
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].keyframe_insert(
                "default_value", frame=f)


def nyalakan_lampu(malam=True):
    """True: suasana malam, semua lampu hidup. False: siang, lampu mati."""
    sc = bpy.context.scene
    sc["stn_malam"] = bool(malam)
    for i in range(1, len(LAMPU_X) + 1):
        _atur_lampu(i, 1.0 if malam else 0.0)
    for nama in ("STN_cahaya_ruang", "STN_cahaya_loket"):
        ob = bpy.data.objects.get(nama)
        if ob:
            ob.data.energy = ob["energi_dasar"] if malam else 0.0
    for kunci, kuat in (("bohlam_dalam", 5.0), ("huruf_krem", 0.7), ("muka_jam", 0.35),
                        ("kapur", 0.35), ("kapur_kuning", 0.45)):
        m = bpy.data.materials.get("STN_M_" + kunci)
        if m:
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = \
                kuat if malam else 0.0
    w = sc.world
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = _linear("1B2A57" if malam else "9FD0F5")
    bg.inputs["Strength"].default_value = 0.9 if malam else 0.8
    bulan = bpy.data.objects.get("STN_bulan")
    if bulan:
        bulan.data.color = (0.42, 0.55, 1.0) if malam else (1.0, 0.95, 0.85)
        bulan.data.energy = 1.2 if malam else 3.0


def buka_pintu(persen=1.0):
    for nama in ("STN_pintu_kiri", "STN_pintu_kanan"):
        ob = bpy.data.objects[nama]
        ob.rotation_euler.z = math.radians(ob["sudut_buka"] * max(0, min(1, persen)))


def buka_jendela(persen=1.0):
    for i in (1, 2):
        for s in ("kiri", "kanan"):
            ob = bpy.data.objects["STN_jendela_%d_%s" % (i, s)]
            ob.rotation_euler.z = math.radians(ob["sudut_buka"] * max(0, min(1, persen)))


# ------------------------------------------------------------------ rakit
def bersihkan():
    kol = bpy.data.collections.get(KOLEKSI)
    if kol:
        for ob in list(kol.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.collections.remove(kol)
    for data in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras, bpy.data.materials):
        for d in list(data):
            if d.name.startswith("STN_") and d.users == 0:
                data.remove(d)
    _mat.clear()


def _kamera_render():
    sc = bpy.context.scene
    lampu("bulan", "SUN", (-8, -10, 12), (0.42, 0.55, 1.0), 1.2).rotation_euler = (
        math.radians(48), math.radians(-24), 0)
    cam = bpy.data.cameras.new("STN_kamera")
    cam.lens = 29
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 36
    cam.shift_y = 0.0
    ob = _taut("STN_kamera", cam)
    ob.location = (-1.5, -18.5, 3.1)
    ob.rotation_euler = (Vector((-0.2, 1.0, 2.7)) - ob.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = ob
    r = sc.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y = 720, 1280
    r.resolution_percentage = 100
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 64     # penting agar garis tidak jadi hitam
    sc.view_settings.view_transform = "Standard"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("STN_langit")
    sc.world.use_nodes = True


def buat_stasiun_kota():
    bersihkan()
    kol = bpy.data.collections.new(KOLEKSI)
    bpy.context.scene.collection.children.link(kol)
    _tanah_peron()
    _rel()
    _bangunan()
    _pintu_jendela()
    _loket()
    _papan_jam()
    _papan_kota()
    _bangku("bangku_peron_1", 2.15, 1.55, PH)
    _bangku("bangku_peron_2", 4.15, 1.55, PH)
    _gerobak_koper()
    _interior()
    _lampu_peron()
    _kamera_render()
    nyalakan_lampu(malam=True)
    buka_pintu(1.0)
    buka_jendela(0.0)
    bpy.context.view_layer.update()
    return {"semua": list(kol.objects)}


if __name__ == "__main__":
    # Hapus kubus, lampu, dan kamera bawaan file baru
    for n in ("Cube", "Light", "Camera"):
        if n in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
    buat_stasiun_kota()
