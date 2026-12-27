# kereta_pantulan.py - Blender 4.5 (bpy), tanpa aset eksternal
# KRL 4 gerbong "pantulan": origin di tengah rangkaian, setinggi lantai, sumbu X, jendela utama ke -Y.
import math
import random

import bpy

PREFIX = "KRT_"
ALPHA = 0.86                      # 1.0 = pejal, makin kecil makin tembus
TINT = (0.16, 0.36, 0.75)         # warna dingin pantulan
N_GERBONG, P_GERBONG, SAMBUNG = 4, 11.7, 0.4      # total 48 m
W = 1.45                          # setengah lebar badan

# nama: (warna linear, porsi tint, pengali terang, alpha)
PALET = {
    "badan":   ((0.48, 0.52, 0.56), 0.22, 1.00, ALPHA),
    "pintu":   ((0.33, 0.37, 0.42), 0.22, 1.00, ALPHA),
    "atap":    ((0.20, 0.23, 0.27), 0.25, 0.90, ALPHA),
    "merah":   ((0.62, 0.025, 0.035), 0.08, 1.00, ALPHA),
    "biru":    ((0.015, 0.08, 0.45), 0.08, 1.00, ALPHA),
    "kaca":    ((0.045, 0.095, 0.17), 0.20, 1.00, ALPHA),
    "kuning":  ((0.80, 0.52, 0.13), 0.06, 0.90, 0.92),
    "siluet":  ((0.006, 0.010, 0.020), 0.00, 1.00, 0.95),
    "bogie":   ((0.035, 0.045, 0.065), 0.20, 1.00, ALPHA),
    "outline": ((0.008, 0.012, 0.025), 0.00, 1.00, 0.95),
    "lampu":   ((1.00, 0.88, 0.55), 0.00, 1.60, 1.00),
    "kilau":   ((0.45, 0.68, 1.00), 0.30, 1.00, 0.16),
}


def _material(nama, emisi):
    warna, porsi, terang, alpha = PALET[nama]
    nama_mat = f"{PREFIX}mat_{nama}_{emisi:.2f}"
    mat = bpy.data.materials.get(nama_mat)
    if mat:
        return mat
    mat = bpy.data.materials.new(nama_mat)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new

    dasar = [c * (1 - porsi) + t * porsi for c, t in zip(warna, TINT)]
    koordinat = N("ShaderNodeTexCoord")
    skala = N("ShaderNodeMapping")
    skala.inputs["Scale"].default_value = (0.45, 0.45, 1.8)   # sapuan memanjang
    noise = N("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.0
    noise.inputs["Detail"].default_value = 2.0
    ramp = N("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.38, 0.64
    e[0].color = (*[c * 0.78 for c in dasar], 1)
    e[1].color = (*[min(c * 1.18, 1.0) for c in dasar], 1)

    emit = N("ShaderNodeEmission")
    emit.inputs["Strength"].default_value = (0.4 + emisi) * terang
    tembus = N("ShaderNodeBsdfTransparent")
    campur = N("ShaderNodeMixShader")
    campur.inputs["Fac"].default_value = alpha
    keluar = N("ShaderNodeOutputMaterial")

    L(koordinat.outputs["Object"], skala.inputs["Vector"])
    L(skala.outputs["Vector"], noise.inputs["Vector"])
    L(noise.outputs["Fac"], ramp.inputs["Fac"])
    L(ramp.outputs["Color"], emit.inputs["Color"])
    L(tembus.outputs["BSDF"], campur.inputs[1])
    L(emit.outputs["Emission"], campur.inputs[2])
    L(campur.outputs["Shader"], keluar.inputs["Surface"])
    mat.diffuse_color = (*dasar, alpha)
    return mat


class _Bentuk:
    """Kumpulan geometri per material, supaya jumlah objek sedikit."""

    def __init__(self):
        self.data = {}

    def poli(self, mat, titik, sisi):
        v, f = self.data.setdefault(mat, ([], []))
        n = len(v)
        v.extend(titik)
        f.extend([[n + i for i in s] for s in sisi])

    def kotak(self, mat, x0, x1, y0, y1, z0, z1):
        t = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        s = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.poli(mat, t, s)

    def muka_y(self, mat, y, titik_xz):
        """Poligon datar menghadap -Y (titik berlawanan jarum jam dilihat dari depan)."""
        self.poli(mat, [(x, y, z) for x, z in titik_xz], [range(len(titik_xz))])

    def persegi_y(self, mat, y, x0, x1, z0, z1):
        self.muka_y(mat, y, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])

    def bingkai(self, y, x0, x1, z0, z1, t=0.04):
        for a, b, c, d in ((x0, x1, z0, z0 + t), (x0, x1, z1 - t, z1),
                           (x0, x0 + t, z0 + t, z1 - t), (x1 - t, x1, z0 + t, z1 - t)):
            self.kotak("outline", a, b, y - 0.006, y + 0.006, c, d)

    def batang(self, mat, a, b, r=0.025):
        """Batang persegi dari titik a ke b pada bidang XZ."""
        dx, dz = b[0] - a[0], b[2] - a[2]
        p = math.hypot(dx, dz) or 1.0
        nx, nz = -dz / p * r, dx / p * r
        t = [(q[0] + s * nx, q[1] + u, q[2] + s * nz)
             for q in (a, b) for s, u in ((-1, -r), (1, -r), (1, r), (-1, r))]
        self.poli(mat, t, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
                           (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])

    def prisma_x(self, mat, x0, x1, profil_yz):
        n = len(profil_yz)
        t = [(x, y, z) for x in (x0, x1) for y, z in profil_yz]
        s = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
        s += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        self.poli(mat, t, s)

    def roda(self, cx, cz, r, y0, y1, mat="bogie", n=14):
        lingkar = [(cx + r * math.cos(2 * math.pi * i / n),
                    cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        t = [(x, y, z) for y in (y0, y1) for x, z in lingkar]
        s = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
        s += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        self.poli(mat, t, s)


def _penumpang(b, acak, x, z_bawah):
    """Siluet kepala + bahu, menghadap keluar."""
    s = acak.uniform(0.88, 1.08)
    z = 1.31 + acak.uniform(-0.10, 0.07)          # tinggi bahu
    y = -W - 0.034 - acak.uniform(0, 0.002)
    bahu = [(-0.25, z_bawah), (0.25, z_bawah), (0.25, z - 0.11), (0.20, z - 0.02),
            (0.07, z + 0.04), (0.06, z + 0.09), (-0.06, z + 0.09), (-0.07, z + 0.04),
            (-0.20, z - 0.02), (-0.25, z - 0.11)]
    b.muka_y("siluet", y, [(x + dx * s, zz) for dx, zz in bahu])
    cz, miring = z + 0.19, acak.uniform(-0.03, 0.03)
    b.muka_y("siluet", y - 0.001, [
        (x + miring + 0.115 * s * math.cos(2 * math.pi * i / 12),
         cz + 0.135 * s * math.sin(2 * math.pi * i / 12)) for i in range(12)])


def _jendela(b, acak, x0, x1, z0=0.86, z1=1.78, isi=True):
    nyala = isi and acak.random() < 0.42
    b.persegi_y("kuning" if nyala else "kaca", -W - 0.028, x0, x1, z0, z1)
    if isi:
        x = x0 + 0.27
        while x <= x1 - 0.27:
            if acak.random() < (0.8 if nyala else 0.5):
                _penumpang(b, acak, x + acak.uniform(0, min(0.08, x1 - 0.27 - x)), z0)
            x += 0.54
    lebar = x1 - x0
    b.muka_y("kilau", -W - 0.040, [(x0 + lebar * 0.12, z0), (x0 + lebar * 0.26, z0),
                                   (x0 + lebar * 0.55, z1), (x0 + lebar * 0.41, z1)])
    b.bingkai(-W - 0.046, x0, x1, z0, z1)


def _gerbong(b, acak, cx, kabin):
    """kabin: -1 = muka di ujung -X, 1 = di ujung +X, 0 = gerbong tengah."""
    x0, x1 = cx - P_GERBONG / 2, cx + P_GERBONG / 2
    profil = [(-W, -0.15), (W, -0.15), (W, 2.02), (1.25, 2.17),
              (0.80, 2.26), (-0.80, 2.26), (-1.25, 2.17), (-W, 2.02)]
    b.prisma_x("badan", x0, x1, profil)
    b.kotak("atap", x0 + 0.4, x1 - 0.4, -0.75, 0.75, 2.26, 2.30)
    b.kotak("atap", cx - 3.4, cx - 1.4, -0.65, 0.65, 2.30, 2.44)   # unit AC
    b.kotak("atap", cx + 2.6, cx + 4.4, -0.65, 0.65, 2.30, 2.44)

    pintu = (-3.6, 0.0, 3.6)
    for p in pintu:
        b.persegi_y("pintu", -W - 0.008, cx + p - 0.65, cx + p + 0.65, 0.02, 1.87)

    for y in (-W - 0.018, W + 0.018):                              # garis livery
        for mat, z0, z1 in (("merah", 0.56, 0.74), ("biru", 0.40, 0.54),
                            ("merah", 1.89, 1.98)):
            b.kotak(mat, x0, x1, y - 0.004, y + 0.004, z0, z1)

    for p in pintu:
        c = cx + p
        b.bingkai(-W - 0.032, c - 0.65, c + 0.65, 0.02, 1.87, 0.045)
        b.kotak("outline", c - 0.018, c + 0.018, -W - 0.036, -W - 0.026, 0.05, 1.85)
        _jendela(b, acak, c - 0.57, c - 0.06, 0.95, 1.74)
        _jendela(b, acak, c + 0.06, c + 0.57, 0.95, 1.74)

    for i, (a, z) in enumerate(((-5.55, -4.45), (-2.75, -0.85),
                                (0.85, 2.75), (4.45, 5.55))):
        ruang_masinis = (kabin == -1 and i == 0) or (kabin == 1 and i == 3)
        _jendela(b, acak, cx + a, cx + z, isi=not ruang_masinis)

    # sisi +Y: cukup jendela polos
    for a, z in ((-5.55, -4.45), (-4.1, -3.1), (-2.75, -0.85), (-0.5, 0.5),
                 (0.85, 2.75), (3.1, 4.1), (4.45, 5.55)):
        b.kotak("kaca", cx + a, cx + z, W + 0.004, W + 0.012, 0.86, 1.78)

    # outline badan
    for y, z in ((-W, -0.15), (-W, 2.02), (W, -0.15), (W, 2.02), (-0.80, 2.26), (0.80, 2.26)):
        b.batang("outline", (x0, y, z), (x1, y, z), 0.022)
    for x in (x0, x1):
        for i, (ya, za) in enumerate(profil):
            yb, zb = profil[(i + 1) % len(profil)]
            r = 0.022
            b.prisma_x("outline", x - r, x + r,
                       [(ya, za - r), (yb, zb - r), (yb, zb + r), (ya, za + r)]) \
                if abs(yb - ya) > 0.01 else \
                b.kotak("outline", x - r, x + r, ya - r, ya + r, min(za, zb), max(za, zb))

    # perangkat bawah + bogie (melayang, tanpa rel)
    b.kotak("bogie", cx - 1.9, cx + 1.9, -1.15, 1.15, -0.62, -0.15)
    for d in (-3.9, 3.9):
        c = cx + d
        b.kotak("bogie", c - 0.45, c + 0.45, -0.9, 0.9, -0.40, -0.15)
        b.kotak("bogie", c - 1.25, c + 1.25, -1.20, 1.20, -0.58, -0.38)
        for r in (-0.75, 0.75):
            for y0, y1 in ((-1.30, -1.14), (1.14, 1.30)):
                b.roda(c + r, -0.57, 0.43, y0, y1)
            b.roda(c + r, -0.57, 0.12, -1.32, -1.30, "atap", 8)


def _muka_kabin(b, arah):
    x = arah * 24.0

    def pelat(mat, y0, y1, z0, z1, tebal):
        xa, xb = sorted((x - arah * 0.01, x + arah * tebal))
        b.kotak(mat, xa, xb, y0, y1, z0, z1)

    pelat("merah", -1.36, 1.36, 0.10, 0.78, 0.02)
    pelat("biru", -1.36, 1.36, -0.08, 0.10, 0.02)
    pelat("kaca", -1.22, -0.45, 0.95, 1.80, 0.03)
    pelat("kaca", -0.37, 0.37, 0.95, 1.80, 0.03)
    pelat("kaca", 0.45, 1.22, 0.95, 1.80, 0.03)
    pelat("kuning", -0.55, 0.55, 1.92, 2.12, 0.03)     # papan tujuan
    for y in (-0.95, 0.95):
        pelat("lampu", y - 0.13, y + 0.13, 0.30, 0.48, 0.05)


def _pantograf(b, cx):
    for y in (-0.5, 0.5):
        b.kotak("bogie", cx - 0.6, cx + 0.6, y - 0.05, y + 0.05, 2.26, 2.32)
        b.batang("outline", (cx - 0.45, y, 2.32), (cx + 0.40, y, 2.50), 0.022)
        b.batang("outline", (cx + 0.40, y, 2.50), (cx - 0.05, y, 2.66), 0.022)
    b.kotak("outline", cx - 0.14, cx + 0.04, -0.95, 0.95, 2.65, 2.70)


def buat_kereta_pantulan(lokasi=(0, 0, 0), rotasi_z=0.0, skala=1.0, emisi=0.6):
    """KRL 4 gerbong. rotasi_z dalam radian; emisi = kekuatan pancaran pantulan (0-3).
    Return {'root': Empty, 'semua': [root, objek...]}."""
    emisi = max(0.0, float(emisi))
    koleksi = bpy.data.collections.get("KERETA") or bpy.data.collections.new("KERETA")
    induk = bpy.context.scene.collection
    if koleksi.name not in induk.children:
        induk.children.link(koleksi)

    root = bpy.data.objects.new(PREFIX + "root", None)
    root.empty_display_size = 2.0
    root.location = lokasi
    root.rotation_euler = (0.0, 0.0, rotasi_z)
    root.scale = (skala, skala, skala)
    koleksi.objects.link(root)
    semua = [root]

    def jadikan_objek(nama, bentuk):
        for mat, (v, f) in bentuk.data.items():
            me = bpy.data.meshes.new(f"{PREFIX}{nama}_{mat}")
            me.from_pydata(v, [], f)
            me.update()
            me.materials.append(_material(mat, emisi))
            ob = bpy.data.objects.new(me.name, me)
            ob.parent = root
            ob.visible_shadow = False      # pantulan tidak membuat bayangan
            koleksi.objects.link(ob)
            semua.append(ob)

    acak = random.Random(1227)             # hasil selalu sama
    for i in range(N_GERBONG):
        b = _Bentuk()
        cx = -24.0 + P_GERBONG / 2 + i * (P_GERBONG + SAMBUNG)
        kabin = -1 if i == 0 else 1 if i == N_GERBONG - 1 else 0
        _gerbong(b, acak, cx, kabin)
        if kabin:
            _muka_kabin(b, kabin)
        if i in (1, 2):
            _pantograf(b, cx + 0.6)
        if i < N_GERBONG - 1:              # sambungan antar gerbong
            s = cx + P_GERBONG / 2
            b.kotak("bogie", s, s + SAMBUNG, -1.15, 1.15, 0.0, 2.15)
            for k in (0.1, 0.2, 0.3):
                b.kotak("outline", s + k - 0.015, s + k + 0.015, -1.18, 1.18, -0.02, 2.18)
        jadikan_objek(f"gerbong{i + 1}", b)

    return {"root": root, "semua": semua}


if __name__ == "__main__":
    buat_kereta_pantulan()
