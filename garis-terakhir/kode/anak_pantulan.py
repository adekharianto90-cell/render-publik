"""Anak sekolah versi SOSOK PANTULAN - Blender 4.5 (bpy), tanpa aset eksternal.
Pemakaian: buat_anak_pantulan(lokasi=(0,0,0), rotasi_z=0.0, skala=1.0)
"""
import bpy
import bmesh
from math import sin, cos, pi, sqrt
from mathutils import Vector

PREFIX = "ANP_"
NAMA_KOLEKSI = "ANAK_PANTULAN"
TEBAL_GARIS = 0.0022
AURA_WARNA = (0.22, 0.45, 1.0)
AURA_KUAT = 0.16          # pendar tepi (rim)
AURA_DASAR = 0.010        # pendar rata, sangat tipis

# warna dalam sRGB; (warna, pendar_rim)
WARNA = {
    "kulit":   ((0.69, 0.71, 0.72), True),
    "bibir":   ((0.40, 0.36, 0.40), False),
    "rambut":  ((0.065, 0.058, 0.070), True),
    "pita":    ((0.90, 0.72, 0.12), True),
    "kemeja":  ((0.84, 0.86, 0.87), True),
    "dasi":    ((0.55, 0.07, 0.09), True),
    "cardigan":((0.47, 0.57, 0.46), True),
    "rok":     ((0.55, 0.09, 0.11), True),
    "kaus":    ((0.85, 0.87, 0.89), True),
    "sepatu":  ((0.035, 0.035, 0.045), True),
    "sklera":  ((0.17, 0.18, 0.22), False),
    "iris":    ((0.055, 0.055, 0.075), False),
    "pupil":   ((0.0, 0.0, 0.0), False),
    "alis":    ((0.09, 0.08, 0.09), False),
    "bayang":  ((0.48, 0.48, 0.55), False),
}


# ---------------------------------------------------------------- material
def _linear(c):
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def _material(kunci):
    nama = PREFIX + "M_" + kunci
    mat = bpy.data.materials.get(nama)
    if mat:
        return mat
    srgb, rim = WARNA[kunci]
    dasar = _linear(srgb)
    mat = bpy.data.materials.new(nama)
    mat.use_nodes = True
    mat.diffuse_color = (*dasar, 1.0)
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new

    out = N("ShaderNodeOutputMaterial")
    bsdf = N("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.92
    bsdf.inputs["Specular IOR Level"].default_value = 0.05

    # sapuan kuas: variasi warna halus dari noise prosedural
    tc = N("ShaderNodeTexCoord")
    noise = N("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 17.0
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Distortion"].default_value = 1.2
    L(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = N("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.36, 0.64
    e[0].color = (dasar[0] * 0.82, dasar[1] * 0.83, dasar[2] * 0.90, 1)
    e[1].color = (min(dasar[0] * 1.10, 1), min(dasar[1] * 1.11, 1), min(dasar[2] * 1.14, 1), 1)
    L(noise.outputs["Fac"], ramp.inputs["Fac"])
    L(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    akhir = bsdf.outputs["BSDF"]
    if rim:
        lw = N("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.22
        kali = N("ShaderNodeMath")
        kali.operation = "MULTIPLY_ADD"
        kali.inputs[1].default_value = AURA_KUAT
        kali.inputs[2].default_value = AURA_DASAR
        L(lw.outputs["Facing"], kali.inputs[0])
        emisi = N("ShaderNodeEmission")
        emisi.inputs["Color"].default_value = (*AURA_WARNA, 1)
        L(kali.outputs[0], emisi.inputs["Strength"])
        tambah = N("ShaderNodeAddShader")
        L(akhir, tambah.inputs[0])
        L(emisi.outputs[0], tambah.inputs[1])
        akhir = tambah.outputs[0]
    L(akhir, out.inputs["Surface"])
    return mat


def _material_garis():
    """Outline inverted-hull; sisi belakang transparan (Cycles & EEVEE)."""
    nama = PREFIX + "M_garis"
    mat = bpy.data.materials.get(nama)
    if mat:
        return mat
    mat = bpy.data.materials.new(nama)
    mat.use_nodes = True
    mat.use_backface_culling = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial")
    gelap = N("ShaderNodeEmission")
    gelap.inputs["Color"].default_value = (0.004, 0.006, 0.014, 1)
    tembus = N("ShaderNodeBsdfTransparent")
    geo = N("ShaderNodeNewGeometry")
    lp = N("ShaderNodeLightPath")
    atau = N("ShaderNodeMath")
    atau.operation = "MAXIMUM"
    L(geo.outputs["Backfacing"], atau.inputs[0])
    L(lp.outputs["Is Shadow Ray"], atau.inputs[1])
    mix = N("ShaderNodeMixShader")
    L(atau.outputs[0], mix.inputs["Fac"])
    L(gelap.outputs[0], mix.inputs[1])
    L(tembus.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs["Surface"])
    return mat


# ---------------------------------------------------------------- mesh dasar
class _Pembuat:
    def __init__(self, koleksi, root):
        self.koleksi = koleksi
        self.root = root
        self.semua = [root]

    def objek(self, nama, verts, faces, warna, induk=None, garis=True, tutup=True):
        induk = induk or self.root
        asal = Vector(induk.get("asal", (0.0, 0.0, 0.0)))
        me = bpy.data.meshes.new(PREFIX + nama)
        me.from_pydata([Vector(v) - asal for v in verts], [], faces)
        if tutup:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.to_mesh(me)
            bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(_material(warna))
        ob = bpy.data.objects.new(PREFIX + nama, me)
        self.koleksi.objects.link(ob)
        ob.parent = induk
        if garis:
            me.materials.append(_material_garis())
            m = ob.modifiers.new(PREFIX + "outline", "SOLIDIFY")
            m.thickness = TEBAL_GARIS
            m.offset = 1.0
            m.use_flip_normals = True
            m.use_rim = False
            m.material_offset = 1
        self.semua.append(ob)
        return ob

    def loft(self, nama, cincin, warna, **kw):
        """cincin: daftar loop titik (jumlah sama), ujungnya ditutup."""
        n = len(cincin[0])
        v = [p for c in cincin for p in c]
        f = []
        for i in range(len(cincin) - 1):
            a, b = i * n, (i + 1) * n
            f += [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
        f.append(tuple(range(n))[::-1])
        f.append(tuple(range((len(cincin) - 1) * n, len(cincin) * n)))
        return self.objek(nama, v, f, warna, **kw)

    def tabung(self, nama, profil, warna, n=20, **kw):
        """profil: (x, y, z, rx, ry) dari bawah ke atas."""
        cincin = [[(x + rx * cos(2 * pi * j / n), y + ry * sin(2 * pi * j / n), z)
                   for j in range(n)] for x, y, z, rx, ry in profil]
        return self.loft(nama, cincin, warna, **kw)

    def elips(self, nama, pusat, jari, warna, putar_y=0.0, n=16, m=10, **kw):
        cx, cy, cz = pusat
        cincin = []
        for i in range(1, m):
            t = -pi / 2 + pi * i / m
            loop = []
            for j in range(n):
                a = 2 * pi * j / n
                x = jari[0] * cos(t) * cos(a)
                y = jari[1] * cos(t) * sin(a)
                z = jari[2] * sin(t)
                loop.append((cx + x * cos(putar_y) + z * sin(putar_y), cy + y,
                             cz - x * sin(putar_y) + z * cos(putar_y)))
            cincin.append(loop)
        return self.loft(nama, cincin, warna, **kw)


# ---------------------------------------------------------------- kepala
HZ, HRX, HRY, HRZ = 1.122, 0.087, 0.092, 0.108


def _titik_kepala(a, t, lebih=0.0):
    """a: azimut (-pi/2 = depan), t: lintang."""
    s = sin(t)
    ciut = 1.0 - 0.30 * max(0.0, -s) ** 1.8          # rahang mengecil ke dagu
    c = max(cos(t), 0.0) ** 0.92
    return Vector(((HRX + lebih) * ciut * c * cos(a),
                   (HRY + lebih) * (1.0 - 0.10 * max(0.0, -s) ** 2) * c * sin(a),
                   HZ + (HRZ + lebih) * s))


def _depan_y(x, z, lebih=0.0):
    """y permukaan wajah pada posisi (x, z)."""
    s = max(-0.999, min(0.999, (z - HZ) / HRZ))
    c = sqrt(1 - s * s) ** 0.92
    ciut = 1.0 - 0.30 * max(0.0, -s) ** 1.8
    u = min(0.999, abs(x) / (HRX * ciut * c))
    return -HRY * (1.0 - 0.10 * max(0.0, -s) ** 2) * c * sqrt(1 - u * u) - lebih


def _tempel(p, kepala, nama, cx, cz, rx, rz, warna, lebih, n=28, miring=0.0):
    """Bentuk elips datar yang mengikuti lengkung wajah."""
    cincin = 4
    v = [(cx, _depan_y(cx, cz, lebih), cz)]
    for i in range(1, cincin + 1):
        for j in range(n):
            a = 2 * pi * j / n
            dx, dz = rx * i / cincin * cos(a), rz * i / cincin * sin(a)
            x, z = cx + dx, cz + dz + miring * dx
            v.append((x, _depan_y(x, z, lebih), z))
    f = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
    for i in range(cincin - 1):
        a, b = 1 + i * n, 1 + (i + 1) * n
        f += [(a + j, b + j, b + (j + 1) % n, a + (j + 1) % n) for j in range(n)]
    return p.objek(nama, v, f, warna, induk=kepala, garis=False, tutup=False)


def _buat_kepala(p):
    n, m = 48, 32
    cincin = [[_titik_kepala(2 * pi * j / n, -pi / 2 + pi * (0.02 + 0.96 * i / m))
               for j in range(n)] for i in range(m + 1)]
    leher = Vector((0.0, 0.0, 1.02))
    kepala = p.loft("kepala", cincin, "kulit")
    # pindahkan origin kepala ke pangkal leher agar bisa ditoleh
    for v in kepala.data.vertices:
        v.co -= leher
    kepala.location = leher
    kepala["asal"] = tuple(leher)

    for s, sisi in ((-1, "R"), (1, "L")):
        ex, ez = s * 0.0335, 1.108
        _tempel(p, kepala, "rongga_" + sisi, ex, ez - 0.001, 0.0255, 0.0200, "bayang", 0.0004)
        _tempel(p, kepala, "sklera_" + sisi, ex, ez, 0.0220, 0.0145, "sklera", 0.0010)
        _tempel(p, kepala, "iris_" + sisi, ex, ez, 0.0158, 0.0140, "iris", 0.0016)
        _tempel(p, kepala, "pupil_" + sisi, ex, ez, 0.0078, 0.0080, "pupil", 0.0022)
        # garis kelopak atas; tanpa kilau mata supaya tatapan kosong
        titik = []
        for k in range(17):
            a = pi * k / 16
            x = ex + 0.0228 * cos(a)
            titik.append((x, ez + 0.0150 * sin(a)))
        v = []
        for k, (x, z) in enumerate(titik):
            tebal = 0.0006 + 0.0030 * sin(pi * k / 16)
            v += [(x, _depan_y(x, z, 0.0027), z), (x, _depan_y(x, z + tebal, 0.0027), z + tebal)]
        f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(16)]
        p.objek("kelopak_" + sisi, v, f, "alis", induk=kepala, garis=False, tutup=False)
        _tempel(p, kepala, "alis_" + sisi, ex, 1.137, 0.0200, 0.0022, "alis", 0.0016)
        _tempel(p, kepala, "lubang_hidung_" + sisi, s * 0.0055, 1.072, 0.0020, 0.0012,
                "bayang", 0.0036)
        p.elips("telinga_" + sisi, (s * 0.085, 0.006, 1.100), (0.010, 0.015, 0.024),
                "kulit", induk=kepala)

    p.elips("hidung", (0, _depan_y(0, 1.078) + 0.003, 1.079), (0.0100, 0.0085, 0.0095),
            "kulit", induk=kepala, garis=False)
    _tempel(p, kepala, "mulut", 0.0, 1.050, 0.0150, 0.0017, "bibir", 0.0014)
    return kepala


def _batas_rambut(a):
    """Lintang terbawah rambut untuk tiap azimut (belah tengah di depan)."""
    depan = max(0.0, -sin(a))
    belakang = max(0.0, sin(a))
    samping = abs(cos(a))
    t_depan = 0.74 - 0.62 * min(1.0, samping * 1.25) ** 1.6   # tirai rambut kiri-kanan
    if sin(a) <= 0:
        w = depan ** 0.55
        return t_depan * w + (-0.22) * (1 - w)
    return -0.22 - 0.58 * belakang ** 0.6


def _buat_rambut(p, kepala):
    n, m = 96, 20
    v, f = [], []
    for i in range(m + 1):
        for j in range(n):
            a = 2 * pi * j / n
            t0 = _batas_rambut(a)
            u = i / m
            t = t0 + (pi / 2 - 0.02 - t0) * u
            helai = 0.0016 * sin(j * pi / 2.0) * sin(pi * min(u * 1.4, 1.0))
            belah = 0.0
            if sin(a) < 0.3:
                belah = 0.006 * max(0.0, 1 - abs(cos(a)) * cos(t) / 0.022) * u
            tebal = 0.004 + 0.009 * sin(pi * min(u * 0.9 + 0.1, 1.0))
            v.append(_titik_kepala(a, t, tebal + helai - belah))
    for i in range(m):
        a0, b0 = i * n, (i + 1) * n
        f += [(a0 + j, a0 + (j + 1) % n, b0 + (j + 1) % n, b0 + j) for j in range(n)]
    f.append(tuple(range(m * n, (m + 1) * n)))
    p.objek("rambut", v, f, "rambut", induk=kepala, tutup=False)

    # garis belahan tengah
    v = []
    for k in range(13):
        t = 0.76 + (1.52 - 0.76) * k / 12
        u = (t - 0.74) / (pi / 2 - 0.02 - 0.74)
        tebal = 0.004 + 0.009 * sin(pi * min(u * 0.9 + 0.1, 1.0)) - 0.006 * u + 0.0014
        q = _titik_kepala(-pi / 2, t, tebal)
        v += [(-0.0016, q.y, q.z), (0.0016, q.y, q.z)]
    f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(12)]
    p.objek("belahan", v, f, "bayang", induk=kepala, garis=False, tutup=False)


def _buat_kepang(p, kepala):
    for s, sisi in ((-1, "R"), (1, "L")):
        jalur = [Vector((s * 0.077, 0.018, 1.085)), Vector((s * 0.103, -0.004, 1.015)),
                 Vector((s * 0.096, -0.082, 0.945)), Vector((s * 0.084, -0.112, 0.850))]

        def bezier(u):
            a, b, c, d = jalur
            w = 1 - u
            return a * w ** 3 + b * 3 * w * w * u + c * 3 * w * u * u + d * u ** 3

        jumlah = 17
        for i in range(jumlah):
            u = i / (jumlah - 1)
            q = bezier(u)
            r = 0.0265 - 0.010 * u
            geser = (-1) ** i
            p.elips("kepang_%s_%02d" % (sisi, i), (q.x + geser * r * 0.28, q.y, q.z),
                    (r * 0.82, r * 0.80, r * 0.66), "rambut",
                    putar_y=geser * 0.80, induk=kepala)

        # pita kuning besar
        q = bezier(1.0) + Vector((0, -0.006, -0.020))
        for d in (-1, 1):
            p.elips("pita_simpul_%s_%s" % (sisi, "a" if d < 0 else "b"),
                    (q.x + d * 0.032, q.y - 0.002, q.z + 0.006), (0.034, 0.010, 0.022),
                    "pita", putar_y=-d * 0.32, induk=kepala)
            ekor = [(q.x + d * 0.030, q.y, q.z - 0.062, 0.014, 0.004),
                    (q.x + d * 0.006, q.y, q.z - 0.004, 0.007, 0.004)]
            p.tabung("pita_ekor_%s_%s" % (sisi, "a" if d < 0 else "b"), ekor, "pita",
                     n=10, induk=kepala)
        p.elips("pita_tengah_" + sisi, (q.x, q.y - 0.008, q.z), (0.012, 0.011, 0.013),
                "pita", induk=kepala)
        p.tabung("ujung_kepang_" + sisi,
                 [(q.x, q.y + 0.004, q.z - 0.055, 0.003, 0.003),
                  (q.x, q.y + 0.004, q.z - 0.028, 0.015, 0.012),
                  (q.x, q.y + 0.004, q.z, 0.010, 0.010)], "rambut", n=12, induk=kepala)


# ---------------------------------------------------------------- badan
# (z, setengah lebar x, setengah tebal y)
BADAN = [(0.695, 0.108, 0.074), (0.750, 0.098, 0.067), (0.830, 0.104, 0.072),
         (0.895, 0.117, 0.076), (0.945, 0.128, 0.068), (0.972, 0.100, 0.055),
         (0.992, 0.050, 0.043)]


def _ukuran_badan(z):
    for (z0, x0, y0), (z1, x1, y1) in zip(BADAN, BADAN[1:]):
        if z0 <= z <= z1:
            u = (z - z0) / (z1 - z0)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return BADAN[0][1:] if z < BADAN[0][0] else BADAN[-1][1:]


def _muka_badan(x, z, lebih):
    rx, ry = _ukuran_badan(z)
    u = min(0.99, abs(x) / (rx + lebih))
    return -(ry + lebih) * sqrt(1 - u * u)


def _lembar(p, nama, tepi, warna, lebih, garis=False):
    """Kain di dada. tepi: daftar (z, x_kiri, x_kanan)."""
    n = 8
    v = []
    for z, xa, xb in tepi:
        for j in range(n + 1):
            x = xa + (xb - xa) * j / n
            v.append((x, _muka_badan(x, z, lebih), z))
    f = []
    for i in range(len(tepi) - 1):
        a, b = i * (n + 1), (i + 1) * (n + 1)
        f += [(a + j, a + j + 1, b + j + 1, b + j) for j in range(n)]
    return p.objek(nama, v, f, warna, garis=garis, tutup=False)


def _buat_badan(p):
    p.tabung("kemeja", [(0, 0, z, rx, ry) for z, rx, ry in BADAN], "kemeja", n=40)
    p.tabung("leher", [(0, 0.004, 0.975, 0.036, 0.034), (0, 0.004, 1.005, 0.030, 0.030),
                       (0, 0.004, 1.050, 0.031, 0.031)], "kulit")

    # cardigan: cangkang dengan bukaan V di depan
    zs = [0.685, 0.700, 0.730, 0.760, 0.790, 0.820, 0.850, 0.880, 0.910, 0.940, 0.962, 0.980]
    n = 48
    v, f = [], []
    for z in zs:
        rx, ry = _ukuran_badan(max(z, 0.70))
        if z < 0.76:                                      # ujung bawah di luar rok
            rx, ry = max(rx, 0.110), max(ry, 0.079)
        buka = 0.008 + max(0.0, z - 0.775) * 0.215        # setengah lebar bukaan
        c = min(0.95, buka / (rx + 0.009))
        a0 = -pi / 2 + (pi / 2 - (pi / 2 - c))
        a1 = 3 * pi / 2 - c
        for j in range(n + 1):
            a = a0 + (a1 - a0) * j / n
            v.append(((rx + 0.009) * cos(a), (ry + 0.009) * sin(a), z))
    for i in range(len(zs) - 1):
        a, b = i * (n + 1), (i + 1) * (n + 1)
        f += [(a + j, a + j + 1, b + j + 1, b + j) for j in range(n)]
    p.objek("cardigan", v, f, "cardigan", tutup=False)
    for k, z in enumerate((0.705, 0.732, 0.758)):
        p.elips("kancing_%d" % k, (0.015, -0.0885, z),
                (0.0055, 0.003, 0.0055), "sepatu", garis=False)

    _lembar(p, "dasi", [(0.800, -0.001, 0.001), (0.822, -0.020, 0.020),
                        (0.880, -0.015, 0.015), (0.945, -0.008, 0.008),
                        (0.962, -0.009, 0.009)], "dasi", 0.0065, garis=True)
    p.elips("simpul_dasi", (0, _muka_badan(0, 0.966, 0.007), 0.964), (0.015, 0.009, 0.014),
            "dasi")
    for s, sisi in ((-1, "R"), (1, "L")):
        v = [(s * 0.004, -0.050, 0.991), (s * 0.036, -0.040, 1.000),
             (s * 0.062, _muka_badan(0.062, 0.955, 0.013), 0.957),
             (s * 0.024, _muka_badan(0.024, 0.945, 0.013), 0.942)]
        ob = p.objek("kerah_" + sisi, v, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)],
                     "kemeja", garis=False, tutup=False)
        m = ob.modifiers.new(PREFIX + "tebal", "SOLIDIFY")
        m.thickness, m.offset = 0.004, 0.0


def _buat_lengan(p):
    for s, sisi in ((-1, "R"), (1, "L")):
        p.tabung("lengan_" + sisi,
                 [(s * 0.170, 0.000, 0.640, 0.024, 0.024),
                  (s * 0.168, 0.002, 0.700, 0.026, 0.027),
                  (s * 0.163, 0.004, 0.780, 0.028, 0.029),
                  (s * 0.155, 0.002, 0.860, 0.032, 0.033),
                  (s * 0.138, 0.000, 0.925, 0.036, 0.040),
                  (s * 0.112, 0.000, 0.956, 0.026, 0.034)], "cardigan")
        p.tabung("manset_" + sisi, [(s * 0.171, 0, 0.622, 0.0205, 0.0205),
                                    (s * 0.170, 0, 0.648, 0.0215, 0.0215)], "kemeja")
        # tangan: telapak menghadap paha, jari lurus ke bawah
        p.tabung("telapak_" + sisi,
                 [(s * 0.171, -0.001, 0.563, 0.009, 0.024),
                  (s * 0.172, 0.000, 0.592, 0.012, 0.025),
                  (s * 0.171, 0.000, 0.632, 0.014, 0.017)], "kulit")
        for k, (dy, pj) in enumerate(((-0.0165, 0.050), (-0.0055, 0.056),
                                      (0.0055, 0.053), (0.0165, 0.042))):
            p.tabung("jari_%s_%d" % (sisi, k),
                     [(s * 0.168, dy, 0.570 - pj, 0.0042, 0.0044),
                      (s * 0.169, dy, 0.565 - pj * 0.85, 0.0054, 0.0056),
                      (s * 0.171, dy, 0.574, 0.0062, 0.0060)], "kulit", n=10)
        p.tabung("jempol_" + sisi,
                 [(s * 0.163, -0.032, 0.557, 0.0055, 0.0055),
                  (s * 0.166, -0.030, 0.575, 0.0072, 0.0072),
                  (s * 0.170, -0.017, 0.607, 0.0090, 0.0090)], "kulit", n=10)


def _buat_rok(p):
    n = 144
    lapis = [(0.375, 0.158, 0.118, 1.0), (0.470, 0.146, 0.108, 0.85),
             (0.580, 0.132, 0.096, 0.55), (0.670, 0.114, 0.083, 0.2),
             (0.735, 0.104, 0.075, 0.0)]
    cincin = []
    for z, rx, ry, lipit in lapis:
        loop = []
        for j in range(n):
            a = 2 * pi * j / n
            k = 1.0 + 0.055 * lipit * (abs((j % 8) / 4.0 - 1.0) - 0.5)
            loop.append((rx * k * cos(a), ry * k * sin(a), z))
        cincin.append(loop)
    p.loft("rok", cincin, "rok")
    p.tabung("ban_rok", [(0, 0, 0.728, 0.106, 0.076), (0, 0, 0.752, 0.104, 0.074)],
             "rok", n=40)


def _buat_kaki(p):
    for s, sisi in ((-1, "R"), (1, "L")):
        x = s * 0.044
        p.tabung("kaki_" + sisi,
                 [(x, 0, 0.240, 0.029, 0.031), (x, 0.002, 0.300, 0.035, 0.037),
                  (x, 0, 0.355, 0.030, 0.032), (x, 0, 0.385, 0.033, 0.035),
                  (x, 0, 0.520, 0.041, 0.043), (x, 0, 0.690, 0.043, 0.048)], "kulit")
        p.tabung("kaus_" + sisi,
                 [(x, 0, 0.045, 0.028, 0.032), (x, 0, 0.095, 0.0245, 0.027),
                  (x, 0.001, 0.180, 0.031, 0.033), (x, 0.001, 0.262, 0.034, 0.036),
                  (x, 0.001, 0.274, 0.033, 0.035)], "kaus")
        # sepatu: (z, rx, ry, pusat y); alas tepat di z = 0
        lapis = [(0.000, 0.037, 0.075, -0.024), (0.018, 0.040, 0.079, -0.025),
                 (0.042, 0.037, 0.070, -0.020), (0.062, 0.032, 0.042, 0.002)]
        p.tabung("sepatu_" + sisi, [(x, cy, z, rx, ry) for z, rx, ry, cy in lapis],
                 "sepatu", n=28)
        p.tabung("tali_sepatu_" + sisi, [(x, -0.022, 0.060, 0.034, 0.011),
                                         (x, -0.022, 0.072, 0.028, 0.008)], "sepatu", n=16)


# ---------------------------------------------------------------- API
def buat_anak_pantulan(lokasi=(0, 0, 0), rotasi_z=0.0, skala=1.0):
    """Buat satu sosok pantulan. rotasi_z dalam radian; menghadap -Y saat 0."""
    koleksi = bpy.data.collections.get(NAMA_KOLEKSI)
    if koleksi is None:
        koleksi = bpy.data.collections.new(NAMA_KOLEKSI)
    scene = bpy.context.scene
    if koleksi.name not in scene.collection.children:
        scene.collection.children.link(koleksi)

    root = bpy.data.objects.new(PREFIX + "root", None)
    root.empty_display_size = 0.25
    koleksi.objects.link(root)
    root.location = lokasi
    root.rotation_euler = (0.0, 0.0, rotasi_z)
    root.scale = (skala, skala, skala)

    p = _Pembuat(koleksi, root)
    kepala = _buat_kepala(p)
    _buat_rambut(p, kepala)
    _buat_kepang(p, kepala)
    _buat_badan(p)
    _buat_lengan(p)
    _buat_rok(p)
    _buat_kaki(p)
    return {"root": root, "kepala": kepala, "semua": p.semua}


if __name__ == "__main__":
    buat_anak_pantulan()
