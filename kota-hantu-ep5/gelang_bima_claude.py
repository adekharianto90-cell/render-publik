"""
GELANG ANAK "BIMA" (gaya 1990-an) - logam tua berkarat, kartun flat garis hitam.
Blender 4.5 LTS / 5.x, headless, render Cycles CPU.

Jalankan:
    blender -b --factory-startup -P gelang_bima.py -- --out ./hasil
Opsi: --no-render  --samples 64  --res 1600

Karat:
  - bercak tidak rata 3 lapis (oranye -> cokelat -> cokelat tua) + bintik
  - permukaan kasar berpori (Voronoi + bump + lubang geometri kecil)
  - lebih tebal di tepi pelat, ujung mata rantai (sela sambungan), dan gesper
  - tengah pelat aus mengkilap karena sering disentuh; huruf diberi bibir terang

Checklist:
  [1] Procedural Noise + Bump Mapping  -> mat_logam()
  [2] Directional Shadow               -> lampu SUN di siapkan_studio()
  [3] Emissive Bloom                   -> kilau emisif + node Glare
  [4] Ambient Occlusion kontak         -> node AO di semua material (termasuk lantai)
  [5] Palet Standard (bukan ACES/AgX)  -> view_transform = "Standard"
"""
import argparse
import math
import os
import random
import sys

import bpy   # harus lebih dulu daripada bmesh bila dipakai sebagai modul
import bmesh
from mathutils import Matrix, Vector, noise

# ---------------------------------------------------------------- UKURAN (meter)
MM = 0.001
R = 26.8 * MM                 # jari-jari garis tengah -> diameter luar +-5,5 cm
TEBAL = 1.4 * MM              # tebal pelat
PANJANG = 35.0 * MM           # panjang busur pelat
TINGGI = 10.5 * MM            # tinggi pelat
SUDUT = 3.0 * MM              # radius sudut pelat
LANTAI_Z = -TINGGI / 2        # permukaan meja: pelat berdiri tepat di atasnya
R_KAWAT = 0.42 * MM           # radius kawat rantai
R_LINK = 1.10 * MM            # radius lengkung mata rantai
TINGGI_HURUF = 5.8 * MM
R_UKIR = 0.46 * MM            # setengah lebar goresan huruf
DALAM_UKIR = 0.45 * MM
R_GESPER = 1.35 * MM
P_GESPER = 7.0 * MM

# ---------------------------------------------------------------- HURUF (vektor, tanpa font)
HURUF = {
    "B": (0.62, [
        [(0, 0), (0, 1)],
        [(0, 1), (.34, 1), (.50, .93), (.55, .77), (.49, .61), (.34, .53), (0, .53)],
        [(.34, .53), (.54, .46), (.62, .28), (.56, .09), (.38, 0), (0, 0)],
    ]),
    "I": (0.0, [[(0, 0), (0, 1)]]),
    "M": (0.82, [[(0, 0), (0, 1), (.41, .40), (.82, 1), (.82, 0)]]),
    "A": (0.76, [[(0, 0), (.38, 1), (.76, 0)], [(.14, .35), (.62, .35)]]),
}
JARAK_HURUF = 0.36


def segmen_nama(nama="BIMA"):
    """Segmen garis huruf pada bidang pelat (u = panjang busur, v = tinggi)."""
    lebar = sum(HURUF[c][0] for c in nama) + JARAK_HURUF * (len(nama) - 1)
    x, seg = -lebar / 2, []
    for c in nama:
        w, garis = HURUF[c]
        for g in garis:
            pts = [((x + px) * TINGGI_HURUF, (py - 0.5) * TINGGI_HURUF) for px, py in g]
            seg += list(zip(pts[:-1], pts[1:]))
        x += w + JARAK_HURUF
    return seg


def jarak_segmen(p, segmen):
    best = 1.0
    px, py = p
    for (ax, ay), (bx, by) in segmen:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, math.hypot(px - ax - t * dx, py - ay - t * dy))
    return best


def halus(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- MATERIAL
def srgb(hexa):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(hexa[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


class Simpul:
    """Pembantu kecil untuk merakit node shader (aman untuk 4.5 dan 5.x)."""

    def __init__(self, nama):
        self.mat = bpy.data.materials.new(nama)
        self.mat.use_nodes = True
        self.nt = self.mat.node_tree
        self.nt.nodes.clear()

    def node(self, tipe, **attr):
        n = self.nt.nodes.new(tipe)
        for k, v in attr.items():
            setattr(n, k, v)
        return n

    def hubung(self, keluar, masuk):
        self.nt.links.new(keluar, masuk)

    def isi(self, soket, nilai):
        if isinstance(nilai, bpy.types.NodeSocket):
            self.hubung(nilai, soket)
        else:
            soket.default_value = nilai

    def mix(self, fac, a, b, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        for i, v in ((0, fac), (6, a), (7, b)):
            self.isi(n.inputs[i], v)
        return n.outputs[2]

    def math(self, op, a, b):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=True)
        self.isi(n.inputs[0], a)
        self.isi(n.inputs[1], b)
        return n.outputs[0]

    def noise(self, koordinat, skala, detail=4.0, rot=(0, 0, 0), regang=(1, 1, 1)):
        m = self.node("ShaderNodeMapping")
        m.inputs["Rotation"].default_value = rot
        m.inputs["Scale"].default_value = regang
        self.hubung(koordinat, m.inputs["Vector"])
        n = self.node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = skala
        n.inputs["Detail"].default_value = detail
        self.hubung(m.outputs[0], n.inputs["Vector"])
        return n.outputs[0]

    def ambang(self, nilai, lo, hi):
        n = self.node("ShaderNodeMapRange", clamp=True, interpolation_type="SMOOTHSTEP")
        self.isi(n.inputs[0], nilai)
        n.inputs[1].default_value = lo
        n.inputs[2].default_value = hi
        return n.outputs[0]

    def atribut(self, nama):
        return self.node("ShaderNodeAttribute", attribute_name=nama).outputs[2]

    def ao(self, warna, jarak, gelap):
        """Ambient occlusion kontak: celah/sentuhan digelapkan ke warna 'gelap'."""
        n = self.node("ShaderNodeAmbientOcclusion", samples=16)
        n.inputs["Distance"].default_value = jarak
        return self.mix(self.ambang(n.outputs["AO"], 0.30, 0.85), gelap, warna)

    def toon(self, warna, normal=None, kilap=None):
        d = self.node("ShaderNodeBsdfToon", component="DIFFUSE")
        d.inputs["Size"].default_value = 0.85
        d.inputs["Smooth"].default_value = 0.04
        self.isi(d.inputs["Color"], warna)
        hasil = d.outputs[0]
        if normal:
            self.hubung(normal, d.inputs["Normal"])
        if kilap is not None:
            g = self.node("ShaderNodeBsdfToon", component="GLOSSY")
            self.isi(g.inputs["Color"], kilap)
            g.inputs["Size"].default_value = 0.30
            g.inputs["Smooth"].default_value = 0.03
            if normal:
                self.hubung(normal, g.inputs["Normal"])
            tambah = self.node("ShaderNodeAddShader")
            self.hubung(hasil, tambah.inputs[0])
            self.hubung(g.outputs[0], tambah.inputs[1])
            hasil = tambah.outputs[0]
        out = self.node("ShaderNodeOutputMaterial")
        self.hubung(hasil, out.inputs["Surface"])
        return self.mat


def mat_logam():
    s = Simpul("GLG_LogamKarat")
    ko = s.node("ShaderNodeTexCoord").outputs["Object"]

    def kali(a, b):
        return s.math("MULTIPLY", a, b)

    def tambah(a, b):
        return s.math("ADD", a, b)

    def kurang(a, b):
        return s.math("SUBTRACT", a, b)

    tepi, sela, aus = s.atribut("tepi"), s.atribut("sela"), s.atribut("aus")
    bersih = kurang(1.0, s.atribut("dekat"))       # huruf bebas karat

    # logam tua: dua nada abu kebiruan, tengah pelat lebih terang (aus)
    warna = s.mix(s.ambang(s.noise(ko, 160), .46, .56), srgb("7F8F98"), srgb("AFBDC2"))
    aus_rata = kali(aus, s.ambang(s.noise(ko, 420, 5), .30, .62))
    warna = s.mix(aus_rata, warna, srgb("CBD7DA"))

    # peta karat: noise berdetail tinggi + dorongan di tepi/sela - keausan
    peta = tambah(s.noise(ko, 250, 10), kali(tepi, 0.085))
    peta = tambah(peta, kali(sela, 0.090))
    peta = kurang(peta, kali(aus, 0.16))
    noda = kali(s.ambang(peta, .500, .550), bersih)     # rembesan tipis kekuningan
    oranye = kali(s.ambang(peta, .545, .558), bersih)
    cokelat = kali(s.ambang(peta, .590, .605), bersih)
    tua = kali(s.ambang(peta, .640, .660), bersih)

    belang = s.ambang(s.noise(ko, 750, 6), .42, .58)
    warna = s.mix(kali(noda, 0.55), warna, srgb("B08A5E"))
    warna = s.mix(oranye, warna, s.mix(belang, srgb("B85A18"), srgb("E28A2C")))
    warna = s.mix(cokelat, warna, s.mix(belang, srgb("71301A"), srgb("9C4A1E")))
    warna = s.mix(tua, warna, s.mix(belang, srgb("3E1C12"), srgb("65301B")))
    bintik = kali(s.ambang(s.noise(ko, 1500, 2), .65, .68), kali(bersih, kurang(1.0, aus)))
    warna = s.mix(bintik, warna, srgb("6E3218"))

    # pori: lubang kecil hasil korosi, hanya di daerah berkarat
    vor = s.node("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 2100
    s.hubung(ko, vor.inputs["Vector"])
    pori = kurang(1.0, s.ambang(vor.outputs[0], .20, .36))
    pori = kali(pori, kali(oranye, s.ambang(s.noise(ko, 600, 2), .44, .52)))
    warna = s.mix(pori, warna, srgb("2A120A"))

    # goresan: noise diregangkan + goresan buatan pada pelat
    garis = s.noise(ko, 1.0, 1, rot=(0, math.radians(24), 0), regang=(170, 170, 2600))
    gores = kali(s.ambang(garis, .66, .68), s.ambang(s.noise(ko, 260, 2), .50, .56))
    gores = s.math("MAXIMUM", kali(gores, bersih), s.atribut("gores"))
    warna = s.mix(gores, warna, srgb("EEF4F2"))

    # ukiran: bibir terang + isian gelap supaya BIMA kontras
    warna = s.mix(s.atribut("bibir"), warna, srgb("E6EEEC"))
    warna = s.mix(s.ambang(s.atribut("tinta"), .35, .65), warna, srgb("1E100B"))
    warna = s.ao(warna, 1.6 * MM, srgb("3A2016"))     # [4] sela jadi cokelat gelap

    # [1] Procedural Noise + Bump Mapping: kerak karat menonjol, kasar, berlubang
    butir = s.noise(ko, 1700, 6)
    tinggi = kali(kali(s.noise(ko, 900, 5), 0.25), kurang(1.0, kali(aus, 0.8)))
    tinggi = tambah(tinggi, kali(oranye, 0.18))
    tinggi = tambah(tinggi, kali(cokelat, 0.14))
    tinggi = tambah(tinggi, kali(oranye, kali(butir, 0.65)))
    tinggi = kurang(tinggi, kali(pori, 0.55))
    tinggi = kurang(tinggi, kali(gores, 0.15))
    bump = s.node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.75
    bump.inputs["Distance"].default_value = 0.28 * MM
    s.hubung(tinggi, bump.inputs["Height"])

    # kilap: karat kusam, logam biasa sedang, tengah yang sering disentuh mengkilap
    kilap = s.mix(aus_rata, (0.10, 0.10, 0.10, 1), (0.22, 0.22, 0.21, 1))
    kilap = s.mix(oranye, kilap, (0.0, 0.0, 0.0, 1))
    kilap = s.mix(s.ambang(s.atribut("tinta"), .05, .40), kilap, (0.0, 0.0, 0.0, 1))
    return s.toon(warna, bump.outputs["Normal"], kilap=kilap)


def mat_kilau():
    s = Simpul("GLG_Kilau")
    e = s.node("ShaderNodeEmission")
    e.inputs["Color"].default_value = srgb("FFF0A8")
    e.inputs["Strength"].default_value = 3.0      # >1 supaya kena bloom
    out = s.node("ShaderNodeOutputMaterial")
    s.hubung(e.outputs[0], out.inputs["Surface"])
    return s.mat


# ---------------------------------------------------------------- GEOMETRI
def buat_objek(nama, verts, faces, mat, induk, koleksi, atribut=None, halus_=True):
    me = bpy.data.meshes.new(nama)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    for k, data in (atribut or {}).items():
        a = me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", data)
    for p in me.polygons:
        p.use_smooth = halus_
    me.materials.append(mat)
    ob = bpy.data.objects.new(nama, me)
    koleksi.objects.link(ob)
    ob.parent = induk
    return ob


def titik_pelat(u, v, r):
    """(u, v) pada pelat -> 3D. u positif = kanan dilihat dari depan (-Y)."""
    phi = u / (R + TEBAL / 2)
    return Vector((r * math.sin(phi), -r * math.cos(phi), v))


def setengah_tinggi(u):
    d = abs(u) - (PANJANG / 2 - SUDUT)
    if d <= 0:
        return TINGGI / 2
    return TINGGI / 2 - SUDUT + math.sqrt(max(SUDUT ** 2 - d ** 2, 0.0))


def buat_pelat(mat, induk, koleksi):
    huruf = segmen_nama()
    # pastikan seluruh ukiran berada di dalam pelat (margin >= 1 mm)
    for seg in huruf:
        for u, v in seg:
            assert abs(u) + R_UKIR < PANJANG / 2 - 1 * MM, "huruf keluar pelat (u)"
            assert abs(v) + R_UKIR < TINGGI / 2 - 1 * MM, "huruf keluar pelat (v)"

    # goresan buatan: di luar area huruf
    goresan = [((a * MM, b * MM), (c * MM, d * MM)) for a, b, c, d in (
        (-15.5, 1.8, -12.6, 3.3), (-14.8, -2.9, -13.4, -1.2), (-13.9, -3.0, -12.8, -1.7),
        (12.4, -3.6, 15.6, -2.2), (13.2, -1.0, 14.6, -0.6), (-6.0, 4.1, -2.0, 4.4),
        (3.0, -4.3, 7.5, -3.9))]

    nu, nv = 280, 84
    verts, faces = [], []
    data = {k: [] for k in ("tinta", "dekat", "gores", "tepi", "aus", "bibir")}

    def tambah(co, **nilai):
        verts.append(co)
        for k in data:
            data[k].append(nilai.get(k, 0.0))
        return len(verts) - 1

    luar, dalam = [], []
    for i in range(nu + 1):
        u = (i / nu - 0.5) * PANJANG
        h = setengah_tinggi(u)
        kol_l, kol_d = [], []
        for j in range(nv + 1):
            v = (j / nv * 2 - 1) * h
            jh = jarak_segmen((u, v), huruf)
            jg = jarak_segmen((u, v), goresan)
            alur = 1 - halus(R_UKIR * 0.55, R_UKIR * 1.15, jh)
            cakar = 1 - halus(0.06 * MM, 0.20 * MM, jg)
            bibir = halus(R_UKIR, R_UKIR * 1.2, jh) * (1 - halus(R_UKIR * 1.45, R_UKIR * 1.8, jh))
            dekat = 1 - halus(1.0 * MM, 2.0 * MM, jh)
            tepi = 1 - halus(0.2 * MM, 2.8 * MM, min(h - abs(v), PANJANG / 2 - abs(u)))
            aus = 1 - halus(0.55, 1.15, math.hypot(u / (14 * MM), v / (4.6 * MM)))
            # lubang korosi geometris (hanya ke dalam, tidak pernah di huruf/tengah)
            n = noise.noise(Vector((u, v, 0.0)) / (0.55 * MM))
            lubang = max(0.0, n - 0.15) * tepi * (1 - dekat)
            r = (R + TEBAL / 2 - DALAM_UKIR * alur - 0.07 * MM * cakar
                 - 0.28 * MM * lubang)
            kol_l.append(tambah(titik_pelat(u, v, r), tinta=alur, dekat=dekat,
                                gores=cakar, tepi=tepi, aus=aus, bibir=bibir))
            kol_d.append(tambah(titik_pelat(u, v, R - TEBAL / 2), tepi=tepi))
        luar.append(kol_l)
        dalam.append(kol_d)

    for i in range(nu):
        for g in (luar, dalam):
            for j in range(nv):
                faces.append((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
        for j in (0, nv):   # dinding bawah & atas
            faces.append((luar[i][j], luar[i + 1][j], dalam[i + 1][j], dalam[i][j]))
    for i in (0, nu):       # dinding ujung
        for j in range(nv):
            faces.append((luar[i][j], luar[i][j + 1], dalam[i][j + 1], dalam[i][j]))

    return buat_objek("GLG_Pelat_BIMA", verts, faces, mat, induk, koleksi,
                      data)


def tambah_pipa(verts, faces, sela, jalur, radius, sisi=20):
    """Pipa tertutup mengikuti daftar (titik, normal1, normal2, bobot_sela)."""
    awal, n = len(verts), len(jalur)
    for p, a, b, w in jalur:
        for k in range(sisi):
            t = 2 * math.pi * k / sisi
            arah = a * math.cos(t) + b * math.sin(t)
            q = p + arah * radius
            # kerak karat menebal & bergerigi di daerah sambungan
            kerak = max(0.0, noise.noise(q / (0.45 * MM)) + 0.25)
            q += arah * (0.13 * MM * kerak * w)
            q.z = max(q.z, LANTAI_Z)              # jangan menembus meja
            verts.append(q)
            sela.append(w)
    for i in range(n):
        for k in range(sisi):
            i2, k2 = (i + 1) % n, (k + 1) % sisi
            faces.append((awal + i * sisi + k, awal + i2 * sisi + k,
                          awal + i2 * sisi + k2, awal + i * sisi + k2))


def tambah_mata_rantai(verts, faces, sela, pusat, sumbu, guling, lurus):
    """Mata rantai lonjong. guling = putaran terhadap arah rantai."""
    x = sumbu.normalized()
    y = Vector((0, 0, 1)).cross(x).normalized()
    y = Matrix.Rotation(guling, 3, x) @ y
    z = x.cross(y)
    jalur = []
    for ujung, mulai in ((1, -math.pi / 2), (-1, math.pi / 2)):
        for i in range(17):
            t = mulai + math.pi * i / 16
            keluar = x * math.cos(t) + y * math.sin(t)
            p = pusat + x * (ujung * lurus / 2) + keluar * R_LINK
            jalur.append((p, keluar, z, abs(math.cos(t)) ** 0.7))
    tambah_pipa(verts, faces, sela, jalur, R_KAWAT)


def buat_rantai(mat, induk, koleksi):
    verts, faces, sela = [], [], []
    phi_pelat = (PANJANG / 2) / (R + TEBAL / 2)
    phi_gesper = math.pi - (P_GESPER / 2) / R
    z_diam = LANTAI_Z + R_LINK * math.cos(math.pi / 4) + R_KAWAT
    total = (phi_gesper - phi_pelat) * R
    p0 = 2.0 * MM + 2 * R_LINK - 2 * R_KAWAT
    n = round(total / p0) + 1
    pitch = total / (n - 1)
    lurus = pitch - 2 * R_LINK + 2 * R_KAWAT      # mata rantai saling bersentuhan pas

    for sisi in (1, -1):
        def titik(d):
            phi = phi_pelat + d / R
            z = z_diam * halus(0, 13 * MM, d)     # rantai turun lalu rebah di meja
            return Vector((sisi * R * math.sin(phi), -R * math.cos(phi), z))

        for i in range(n):                        # mata ke-0 & terakhir = cantelan solder
            d = i * pitch
            arah = titik(d + 0.2 * MM) - titik(d - 0.2 * MM)
            guling = math.radians(45 if i % 2 else -45)
            tambah_mata_rantai(verts, faces, sela, titik(d), arah, guling, lurus)
    return buat_objek("GLG_Rantai", verts, faces, mat, induk, koleksi, {"sela": sela})


def buat_gesper(mat, induk, koleksi):
    """Gesper tabung (ulir) di bagian belakang, menyentuh meja."""
    pusat = Vector((0, -R * math.cos(math.pi - (P_GESPER / 2) / R), LANTAI_Z + R_GESPER))
    profil = [(-.5, .55), (-.47, .85), (-.40, 1), (-.06, 1), (-.04, .72), (.04, .72),
              (.06, 1), (.40, 1), (.47, .85), (.5, .55)]
    sisi, verts, faces, sela = 32, [], [], []
    for x, k in profil:
        w = 1.0 if (abs(x) > .38 or abs(x) < .1) else 0.25   # karat di ujung & alur
        for s in range(sisi):
            t = 2 * math.pi * s / sisi
            verts.append(pusat + Vector((x * P_GESPER, math.cos(t) * R_GESPER * k,
                                         math.sin(t) * R_GESPER * k)))
            sela.append(w)
    for i in range(len(profil) - 1):
        for s in range(sisi):
            a, b = i * sisi, (i + 1) * sisi
            faces.append((a + s, b + s, b + (s + 1) % sisi, a + (s + 1) % sisi))
    faces.append(tuple(range(sisi)))
    faces.append(tuple(range((len(profil) - 1) * sisi, len(profil) * sisi)))
    return buat_objek("GLG_Gesper", verts, faces, mat, induk, koleksi,
                      {"sela": sela}, halus_=False)


def buat_kilau(mat, induk, koleksi):
    """Bintang kilau kartun yang menempel pada permukaan pelat (tidak melayang)."""
    cu, cv = 13.6 * MM, 2.6 * MM
    r = R + TEBAL / 2 + 0.08 * MM
    verts, faces = [titik_pelat(cu, cv, r)], []
    n = 64
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        k = 1.9 * MM / (abs(c) ** 0.45 + abs(s) ** 0.45) ** (1 / 0.45)  # astroid
        verts.append(titik_pelat(cu + c * k, cv + s * k, r))
    for i in range(n):
        faces.append((0, 1 + i, 1 + (i + 1) % n))
    ob = buat_objek("GLG_Kilau", verts, faces, mat, induk, koleksi, halus_=False)
    ob.visible_shadow = False
    return ob


# ---------------------------------------------------------------- FUNGSI UTAMA
def koleksi_anak(nama, induk):
    k = bpy.data.collections.new(nama)
    induk.children.link(k)
    return k


def buat_gelang_bima(koleksi=None):
    """Buat gelang BIMA. Mengembalikan Empty root (origin = pusat gelang).

    Satuan meter, diameter +-5,5 cm. Bidang meja yang pas ada di z = LANTAI_Z
    relatif terhadap root. Pelat bernama menghadap -Y.
    """
    random.seed(1990)
    koleksi = koleksi or bpy.context.scene.collection
    kol = koleksi_anak("GLG_BIMA", koleksi)
    tanpa_garis = koleksi_anak("GLG_TanpaGaris", kol)

    root = bpy.data.objects.new("GLG_BIMA_Root", None)
    root.empty_display_size = 0.01
    kol.objects.link(root)

    logam = mat_logam()
    pelat = buat_pelat(logam, root, kol)
    buat_rantai(logam, root, kol)
    buat_gesper(logam, root, kol)
    buat_kilau(mat_kilau(), root, tanpa_garis)

    bev = pelat.modifiers.new("Bevel", "BEVEL")
    bev.width, bev.segments = 0.22 * MM, 2
    bev.limit_method, bev.angle_limit = "ANGLE", math.radians(55)

    root["koleksi_tanpa_garis"] = tanpa_garis.name
    return root


# ---------------------------------------------------------------- STUDIO & RENDER
def arahkan(ob, target=Vector((0, 0, 0))):
    ob.rotation_euler = (target - ob.location).to_track_quat("-Z", "Y").to_euler()


def pasang_bloom(scene):
    """[3] Emissive Bloom lewat compositor (API 4.5 dan 5.x berbeda)."""
    if hasattr(scene, "compositing_node_group"):          # Blender 5.x
        nt = bpy.data.node_groups.new("GLG_Komposit", "CompositorNodeTree")
        nt.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        scene.compositing_node_group = nt
        keluar = nt.nodes.new("NodeGroupOutput")
    else:                                                 # Blender 4.5
        scene.use_nodes = True
        nt = scene.node_tree
        nt.nodes.clear()
        keluar = nt.nodes.new("CompositorNodeComposite")
    scene.render.use_compositing = True
    rl = nt.nodes.new("CompositorNodeRLayers")
    rl.scene = scene
    glare = nt.nodes.new("CompositorNodeGlare")
    if "Type" in glare.inputs:
        glare.inputs["Type"].default_value = "Bloom"
    else:
        glare.glare_type = "BLOOM"
    for nama, nilai in (("Threshold", 1.5), ("Strength", 0.7), ("Size", 0.3)):
        if nama in glare.inputs:
            glare.inputs[nama].default_value = nilai
    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], keluar.inputs[0])


def pasang_garis(scene, kecuali, tebal):
    """Garis hitam tipis kartun (Freestyle)."""
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    scene.render.line_thickness = tebal
    vl = scene.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(120)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("GLG_Garis")
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("GLG_GayaGaris")
    ls.select_silhouette = True
    ls.select_border = False
    ls.select_crease = True
    ls.select_external_contour = True
    ls.select_by_collection = True
    ls.collection = kecuali
    ls.collection_negation = "EXCLUSIVE"
    ls.linestyle.color = (0.01, 0.006, 0.004)
    ls.linestyle.thickness = tebal


def siapkan_studio(root, lebar_px=1600, samples=64):
    scene = bpy.context.scene
    kecuali = bpy.data.collections[root["koleksi_tanpa_garis"]]

    scene.render.engine = "CYCLES"                # Toon BSDF + headless tanpa GPU
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.filter_width = 1.2
    scene.render.resolution_x = lebar_px
    scene.render.resolution_y = lebar_px * 3 // 4
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "CENTIMETERS"

    # [5] palet Standard, bukan ACES/AgX/Filmic
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    dunia = bpy.data.worlds.new("GLG_Langit")
    dunia.use_nodes = True
    bg = dunia.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = srgb("BFE6FF")
    bg.inputs["Strength"].default_value = 0.55
    scene.world = dunia

    # lantai cerah (menerima bayangan & AO kontak), ikut posisi root
    s = Simpul("GLG_Lantai")
    lantai_mat = s.toon(s.ao(srgb("FFD97A"), 3.0 * MM, srgb("B9713C")))
    q = 0.5
    z = LANTAI_Z - 0.01 * MM
    lantai = buat_objek("GLG_Lantai", [(-q, -q, z), (q, -q, z), (q, q, z), (-q, q, z)],
                        [(0, 1, 2, 3)], lantai_mat, root, kecuali, halus_=False)
    if lantai.data.polygons[0].normal.z < 0:
        lantai.data.flip_normals()

    # [2] Directional Shadow
    matahari = bpy.data.lights.new("GLG_Matahari", "SUN")
    matahari.energy = 2.8
    matahari.color = (1.0, 0.95, 0.86)
    matahari.angle = math.radians(1.0)
    m = bpy.data.objects.new("GLG_Matahari", matahari)
    scene.collection.objects.link(m)
    m.location = (-0.5, -0.45, 0.75)
    arahkan(m)

    kamera = bpy.data.cameras.new("GLG_Kamera")
    kamera.type = "ORTHO"
    kamera.ortho_scale = 0.068
    kamera.clip_start, kamera.clip_end = 0.001, 10.0
    k = bpy.data.objects.new("GLG_Kamera", kamera)
    scene.collection.objects.link(k)
    elev = math.radians(32)
    k.location = (0, -0.4 * math.cos(elev), 0.4 * math.sin(elev))
    arahkan(k)
    scene.camera = k

    pasang_garis(scene, kecuali, max(1.0, 1.7 * lebar_px / 1600))
    pasang_bloom(scene)


def periksa(root):
    """Cek ukuran & tidak ada bagian yang menembus meja."""
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in root.children_recursive
           if o.type == "MESH" and o.name != "GLG_Lantai" for v in o.data.vertices]
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    ukuran = [(hi[i] - lo[i]) * 100 for i in range(3)]
    tembus = (root.matrix_world.translation.z + LANTAI_Z - lo[2]) / MM
    print("Ukuran X/Y/Z (cm): %.2f / %.2f / %.2f" % tuple(ukuran))
    print("Penetrasi meja maks (mm): %.3f" % max(0.0, tembus))
    assert 5.2 <= ukuran[0] <= 5.8 and 5.2 <= ukuran[1] <= 5.8, "diameter di luar target"
    assert tembus < 0.05, "ada bagian menembus meja"


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="./hasil_gelang")
    ap.add_argument("--res", type=int, default=1600)
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--no-render", action="store_true")
    args = ap.parse_args(argv)
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)

    # scene bersih
    bpy.ops.wm.read_factory_settings(use_empty=True)

    # ---- CONTOH PEMAKAIAN ----
    gelang = buat_gelang_bima()
    # gelang.location = (0, 0, -LANTAI_Z)   # contoh: taruh di meja setinggi z = 0
    siapkan_studio(gelang, args.res, args.samples)
    periksa(gelang)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "gelang_bima.blend"))
    if not args.no_render:
        bpy.context.scene.render.filepath = os.path.join(out, "gelang_bima.png")
        bpy.ops.render.render(write_still=True)
    print("GLG_BIMA_SELESAI")


if __name__ == "__main__":
    main()
