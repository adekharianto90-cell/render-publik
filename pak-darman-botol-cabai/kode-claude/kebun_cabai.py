"""Kebun cabai desa, kartun flat + outline hitam tipis. Blender 4.5, tanpa aset eksternal.

Di Blender : buka di Text Editor lalu Run Script (membuat demo muda + subur).
Uji headless: blender -b --factory-startup --python kebun_cabai.py -- --uji
Dipakai ulang: buat_kebun_cabai("KebunA", (0, 0, 0), baris=3, kolom=6, varian="subur")
  baris = jumlah bedengan, kolom = jumlah tanaman per bedengan.
"""
import math
import random
import sys

import bpy
from mathutils import Vector, noise

JARAK_BEDENG = 1.10     # antar pusat bedengan (sumbu Y), meter
JARAK_TANAM = 0.58      # antar tanaman (sumbu X)
LEBAR_BEDENG = 0.70
TINGGI_BEDENG = 0.20
DALAM_PARIT = 0.07
TEBAL_GARIS = 0.0030
FPS = 24


# ───────────────────────── material ─────────────────────────
def _linear(hex_):
    def c(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(c(int(hex_[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)


def mat_toon(nama, hex_, skala_noise=18.0, kontras=0.18, bump=0.0, jarak_ao=0.08):
    """Warna flat bernuansa noise, bump opsional, AO kontak. Tanpa emisi."""
    nama = "CBI_" + nama
    if nama in bpy.data.materials:
        return bpy.data.materials[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Specular IOR Level"].default_value = 0.0

    koord = N.new("ShaderNodeNewGeometry")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = skala_noise
    nz.inputs["Detail"].default_value = 3.0
    L.new(koord.outputs["Position"], nz.inputs["Vector"])

    ramp = N.new("ShaderNodeValToRGB")
    dasar = _linear(hex_)
    ramp.color_ramp.interpolation = "CONSTANT"       # bercak tegas ala kartun
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, tuple(v * (1 - kontras) for v in dasar[:3]) + (1,)
    e[1].position, e[1].color = 0.47, dasar
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"])

    ao = N.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = jarak_ao
    ao.samples = 8
    peta = N.new("ShaderNodeMapRange")
    peta.inputs["To Min"].default_value = 0.55
    L.new(ao.outputs["AO"], peta.inputs["Value"])
    kali = N.new("ShaderNodeVectorMath")
    kali.operation = "SCALE"
    L.new(ramp.outputs["Color"], kali.inputs[0])
    L.new(peta.outputs["Result"], kali.inputs["Scale"])
    L.new(kali.outputs["Vector"], bsdf.inputs["Base Color"])

    if bump > 0:
        halus = N.new("ShaderNodeTexNoise")
        halus.inputs["Scale"].default_value = skala_noise * 3
        L.new(koord.outputs["Position"], halus.inputs["Vector"])
        b = N.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.02
        L.new(halus.outputs["Fac"], b.inputs["Height"])
        L.new(b.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def mat_garis():
    """Hitam polos untuk inverted hull: sisi belakang & sinar bayangan tembus."""
    nama = "CBI_garis"
    if nama in bpy.data.materials:
        return bpy.data.materials[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    hitam = N.new("ShaderNodeEmission")
    hitam.inputs["Color"].default_value = (0.004, 0.003, 0.002, 1)
    tembus = N.new("ShaderNodeBsdfTransparent")
    geo = N.new("ShaderNodeNewGeometry")
    lp = N.new("ShaderNodeLightPath")
    atau = N.new("ShaderNodeMath")
    atau.operation = "MAXIMUM"
    L.new(geo.outputs["Backfacing"], atau.inputs[0])
    L.new(lp.outputs["Is Shadow Ray"], atau.inputs[1])
    mix = N.new("ShaderNodeMixShader")
    L.new(atau.outputs[0], mix.inputs["Fac"])
    L.new(hitam.outputs[0], mix.inputs[1])
    L.new(tembus.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N["Material Output"].inputs["Surface"])
    m.use_backface_culling = True
    m.use_backface_culling_shadow = True
    return m


def mat_garis_datar():
    """Hitam dua sisi untuk tepi daun/bunga (lembaran tipis)."""
    nama = "CBI_garis_datar"
    if nama in bpy.data.materials:
        return bpy.data.materials[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    e = N.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (0.006, 0.012, 0.003, 1)
    L.new(e.outputs[0], N["Material Output"].inputs["Surface"])
    return m


def mat_kontak():
    """Bayangan kontak lembut di pangkal tanaman (alpha radial dari UV)."""
    nama = "CBI_ao_kontak"
    if nama in bpy.data.materials:
        return bpy.data.materials[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    bsdf = N["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = _linear("24140A")
    bsdf.inputs["Specular IOR Level"].default_value = 0.0
    uv = N.new("ShaderNodeUVMap")
    jarak = N.new("ShaderNodeVectorMath")
    jarak.operation = "LENGTH"
    L.new(uv.outputs["UV"], jarak.inputs[0])
    peta = N.new("ShaderNodeMapRange")
    peta.inputs["From Min"].default_value = 0.15
    peta.inputs["From Max"].default_value = 1.0
    peta.inputs["To Min"].default_value = 0.75
    peta.inputs["To Max"].default_value = 0.0
    L.new(jarak.outputs["Value"], peta.inputs["Value"])
    L.new(peta.outputs["Result"], bsdf.inputs["Alpha"])
    m.surface_render_method = "BLENDED"
    return m


def mat_cahaya(nama, hex_, kuat):
    nama = "CBI_" + nama
    if nama in bpy.data.materials:
        return bpy.data.materials[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N["Principled BSDF"])
    e = N.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = _linear(hex_)
    e.inputs["Strength"].default_value = kuat
    L.new(e.outputs[0], N["Material Output"].inputs["Surface"])
    return m


# ───────────────────────── pembangun mesh ─────────────────────────
class Rakit:
    """Kumpulan geometri satu objek, plus offset angin per vertex."""

    def __init__(self):
        self.v, self.f, self.fm, self.angin, self.mats = [], [], [], [], []

    def slot(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def titik(self, p, angin=None):
        self.v.append(Vector(p))
        self.angin.append(Vector(angin) if angin else Vector())
        return len(self.v) - 1

    def muka(self, idx, m):
        self.f.append(idx)
        self.fm.append(self.slot(m))

    def tabung(self, jalur, jari, m, sisi=6, angin=lambda p, t: Vector()):
        """Tabung tertutup sepanjang jalur. angin(p, t) dengan t 0..1."""
        cincin, n = [], len(jalur)
        normal = None
        for i, p in enumerate(jalur):
            t = (jalur[min(i + 1, n - 1)] - jalur[max(i - 1, 0)]).normalized()
            if normal is None:
                normal = t.orthogonal().normalized()
            else:
                normal = (normal - t * normal.dot(t)).normalized()
            b = t.cross(normal)
            ring = []
            for k in range(sisi):
                a = 2 * math.pi * k / sisi
                q = p + (normal * math.cos(a) + b * math.sin(a)) * jari[i]
                ring.append(self.titik(q, angin(q, i / (n - 1))))
            cincin.append(ring)
        for i in range(n - 1):
            for k in range(sisi):
                k2 = (k + 1) % sisi
                self.muka([cincin[i][k], cincin[i][k2], cincin[i + 1][k2], cincin[i + 1][k]], m)
        self.muka(cincin[0][::-1], m)
        self.muka(cincin[-1], m)

    def objek(self, nama, koleksi, garis=0.0, halus=True):
        me = bpy.data.meshes.new(nama)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.fm)
        me.polygons.foreach_set("use_smooth", [halus] * len(self.f))
        me.update()
        ob = bpy.data.objects.new(nama, me)
        koleksi.objects.link(ob)
        if garis:
            me.materials.append(mat_garis())
            mod = ob.modifiers.new("Garis", "SOLIDIFY")
            mod.thickness = garis
            mod.offset = 1.0
            mod.use_flip_normals = True
            mod.use_rim = False
            mod.material_offset = len(self.mats)
            mod.material_offset_rim = len(self.mats)
        return ob


def bezier(p0, p1, p2, n):
    return [p0.lerp(p1, t).lerp(p1.lerp(p2, t), t) for t in (i / n for i in range(n + 1))]


def lentur(p, tinggi):
    """Medan lentur angin: nol di pangkal, halus, sehingga bagian tetap menempel."""
    h = max(p.z, 0.0) / tinggi
    return Vector((0.030, 0.012, 0.0)) * h * h


def daun(r, pangkal, arah, panjang, m, tinggi, rng):
    """Daun oval runcing, terlipat di tulang tengah, bertepi hitam."""
    arah = arah.normalized()
    samping = arah.cross(Vector((0, 0, 1)))
    samping = samping.normalized() if samping.length > 1e-3 else Vector((1, 0, 0))
    atas = samping.cross(arah).normalized()
    goyang = rng.uniform(-1, 1) * 0.014
    n, lebar = 7, panjang * rng.uniform(0.25, 0.31)
    kiri, kanan, tengah, luar_ki, luar_ka = [], [], [], [], []
    for i in range(n + 1):
        t = i / n
        w = lebar * math.sin(math.pi * t ** 0.8) ** 0.85 * (1 - 0.25 * t)
        c = pangkal + arah * panjang * t + atas * panjang * (0.10 * math.sin(math.pi * t) - 0.22 * t * t)
        lipat = atas * w * 0.30
        ang = lambda p: lentur(p, tinggi) + atas * goyang * t * t
        for daftar, sisi in ((kiri, 1), (kanan, -1)):
            p = c + samping * w * sisi + lipat
            daftar.append(r.titik(p, ang(p)))
        tengah.append(r.titik(c, ang(c)))
        tepi = 0.0028
        ujung = arah * (tepi * 1.8 if i == n else 0)
        for daftar, sisi in ((luar_ki, 1), (luar_ka, -1)):
            p = c + samping * (w + tepi) * sisi + lipat + ujung
            daftar.append(r.titik(p, ang(p)))
    g = mat_garis_datar()
    for i in range(n):
        r.muka([kiri[i], tengah[i], tengah[i + 1], kiri[i + 1]], m)
        r.muka([tengah[i], kanan[i], kanan[i + 1], tengah[i + 1]], m)
        r.muka([luar_ki[i], kiri[i], kiri[i + 1], luar_ki[i + 1]], g)
        r.muka([kanan[i], luar_ka[i], luar_ka[i + 1], kanan[i + 1]], g)
    r.muka([luar_ki[n], kiri[n], tengah[n], kanan[n], luar_ka[n]], g)


def buah(tubuh, titik_ranting, keluar, warna, tinggi, rng):
    """Cabai menggantung: tangkai dari ranting, kelopak, buah melengkung runcing."""
    hijau = mat_toon("tangkai", "4C8A24", 30, 0.12)
    ujung_tangkai = titik_ranting + keluar * 0.040 + Vector((0, 0, -0.020))
    dasar_angin = lentur(titik_ranting, tinggi)
    ayun = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), 0)) * 0.014
    tangkai = bezier(titik_ranting, titik_ranting + keluar * 0.040 + Vector((0, 0, 0.006)), ujung_tangkai, 5)
    tubuh.tabung(tangkai, [0.0036] * 6, hijau, 5, lambda p, t: dasar_angin + ayun * 0.2 * t)

    pj = rng.uniform(0.105, 0.155)
    lengkung = keluar * rng.uniform(0.01, 0.035) + Vector((rng.uniform(-.015, .015), rng.uniform(-.015, .015), 0))
    atas = ujung_tangkai
    jalur = bezier(atas, atas + keluar * 0.012 + Vector((0, 0, -pj * 0.65)),
                   atas + lengkung + Vector((0, 0, -pj)), 10)
    r0 = rng.uniform(0.0140, 0.0175)
    profil = [0.55, 0.95, 1.0, 0.98, 0.92, 0.84, 0.73, 0.60, 0.44, 0.26, 0.05]
    tubuh.tabung(jalur, [r0 * s for s in profil], warna, 8,
                 lambda p, t: dasar_angin + ayun * (0.2 + 0.8 * t))
    kelopak = [atas + Vector((0, 0, 0.007)), atas, atas + Vector((0, 0, -0.008))]
    tubuh.tabung(kelopak, [0.005, r0 * 1.05, r0 * 0.85], hijau, 7, lambda p, t: dasar_angin + ayun * 0.2)


def bunga(r, pusat, tinggi, rng):
    """Bunga putih 5 kelopak runcing, menghadap agak ke atas."""
    putih = mat_toon("bunga", "FFFDF2", 40, 0.05)
    kuning = mat_toon("putik", "F2C321", 40, 0.05)
    n = Vector((rng.uniform(-.5, .5), rng.uniform(-.9, .1), 1)).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)
    ang = lentur(pusat, tinggi)
    for k in range(5):
        a = 2 * math.pi * k / 5
        d = u * math.cos(a) + v * math.sin(a)
        s = n.cross(d)
        for skala, m, naik in ((1.22, mat_garis_datar(), -0.0006), (1.0, putih, 0.0)):
            pts = [pusat + n * naik,
                   pusat + (d * 0.010 + s * 0.007) * skala + n * (naik + 0.002),
                   pusat + d * 0.022 * skala + n * (naik + 0.004),
                   pusat + (d * 0.010 - s * 0.007) * skala + n * (naik + 0.002)]
            r.muka([r.titik(p, ang) for p in pts], m)
    r.tabung([pusat, pusat + n * 0.007], [0.0048, 0.003], kuning, 6, lambda p, t: ang)


# ───────────────────────── prototipe tanaman ─────────────────────────
def buat_prototipe(nama, koleksi, muda, rng):
    """Kembalikan (mesh tubuh, mesh daun) yang dipakai berulang sebagai instans."""
    tubuh, hijauan = Rakit(), Rakit()
    batang_m = mat_toon("batang", "5E7F2A", 25, 0.2, bump=0.3)
    daun_m = [mat_toon(f"daun{i}", h, 26, 0.16, bump=0.35, jarak_ao=0.05)
              for i, h in enumerate(("3F9130", "54A935", "2F7A2B"))]
    tinggi = 0.34 if muda else 0.64
    ang_batang = lambda p, t: lentur(p, tinggi)

    puncak = Vector((rng.uniform(-.02, .02), rng.uniform(-.02, .02), tinggi * 0.78))
    batang = bezier(Vector((0, 0, -0.03)), Vector((0, 0, tinggi * 0.45)), puncak, 9)
    r0 = 0.008 if muda else 0.016
    tubuh.tabung(batang, [r0 * (1 - 0.6 * i / 9) for i in range(10)], batang_m, 7, ang_batang)

    ranting = []
    jumlah = 5 if muda else 9
    for i in range(jumlah):
        a = i * 2.39996 + rng.uniform(-.3, .3)
        d = Vector((math.cos(a), math.sin(a), 0))
        mulai = batang[3 + (i * 5 // jumlah)]
        jangkau = rng.uniform(0.08, 0.12) if muda else rng.uniform(0.19, 0.27)
        akhir = mulai + d * jangkau + Vector((0, 0, tinggi * rng.uniform(0.10, 0.26)))
        jalur = bezier(mulai, mulai + d * jangkau * 0.5 + Vector((0, 0, tinggi * 0.24)), akhir, 8)
        tubuh.tabung(jalur, [r0 * 0.5 * (1 - 0.6 * k / 8) for k in range(9)], batang_m, 5, ang_batang)
        ranting.append((jalur, d))

    # daun: berselang-seling di sepanjang ranting + rumpun di ujung dan puncak
    pj = (0.060, 0.085) if muda else (0.085, 0.125)
    for jalur, d in ranting:
        for k in range(3 if muda else 2, 9):
            for j in range(1 if muda else (2 if k > 5 else 1) + k % 2):
                arah = Vector((-d.y, d.x, 0)) * (1 if (k + j) % 2 else -1) + d * rng.uniform(0.2, 0.9)
                arah.z = rng.uniform(-0.15, 0.45)
                daun(hijauan, jalur[k], arah, rng.uniform(*pj), rng.choice(daun_m), tinggi, rng)
        daun(hijauan, jalur[-1], d + Vector((0, 0, 0.3)), rng.uniform(*pj), daun_m[1], tinggi, rng)
    for i in range(7 if muda else 18):
        a = i * 2.39996
        arah = Vector((math.cos(a), math.sin(a), rng.uniform(0.1, 0.8)))
        daun(hijauan, batang[-1 - i % 3], arah, rng.uniform(*pj), rng.choice(daun_m), tinggi, rng)

    if not muda:
        warna = [mat_toon("cabai_merah", "E3261B", 35, 0.12, bump=0.1, jarak_ao=0.03),
                 mat_toon("cabai_oranye", "FF8410", 35, 0.10, bump=0.1, jarak_ao=0.03),
                 mat_toon("cabai_hijau", "7DBB22", 35, 0.12, bump=0.1, jarak_ao=0.03)]
        for jalur, d in ranting:
            for k in rng.sample((4, 5, 6, 7, 8), 3):
                putar = rng.uniform(-0.9, 0.9)
                keluar = Vector((d.x * math.cos(putar) - d.y * math.sin(putar),
                                 d.x * math.sin(putar) + d.y * math.cos(putar), 0))
                buah(tubuh, jalur[k], keluar, rng.choices(warna, (5, 3, 2))[0], tinggi, rng)
        for jalur, d in rng.sample(ranting, 6):
            p = jalur[-1] + d * 0.03 + Vector((0, 0, 0.045))
            tubuh.tabung([jalur[-1], p], [0.0025, 0.002], batang_m, 5, ang_batang)
            bunga(hijauan, p, tinggi, rng)

    hasil = []
    for rakit, akhiran, garis in ((tubuh, "tubuh", TEBAL_GARIS), (hijauan, "daun", 0.0)):
        ob = rakit.objek(f"{nama}_{akhiran}", koleksi, garis)
        ob.shape_key_add(name="Basis", from_mix=False)
        k = ob.shape_key_add(name="Angin", from_mix=False)
        k.slider_min = -1.0
        for i, off in enumerate(rakit.angin):
            k.data[i].co = rakit.v[i] + off
        hasil.append(ob)
    return hasil


def _driver(id_, jalur, ekspresi, indeks=-1):
    fc = id_.driver_add(jalur, indeks) if indeks >= 0 else id_.driver_add(jalur)
    fc.driver.expression = ekspresi      # ekspresi sederhana: jalan tanpa auto-run Python


def salin_tanaman(proto, nama, koleksi, induk, lokasi, rng, angin):
    akar = bpy.data.objects.new(nama, None)
    akar.empty_display_size = 0.08
    koleksi.objects.link(akar)
    akar.parent = induk
    akar.location = lokasi
    s = rng.uniform(0.9, 1.08)
    akar.scale = (s, s, s)
    akar.rotation_euler.z = rng.uniform(0, math.tau)
    for sumber in proto:
        ob = sumber.copy()               # data mesh dipakai bersama (hemat memori)
        ob.name = f"{nama}_{sumber.name.rsplit('_', 1)[-1]}"
        koleksi.objects.link(ob)
        ob.parent = akar
    if angin:
        f = math.tau / (FPS * 2.6)
        fase = lokasi.x * 1.7 + lokasi.y * 0.9
        _driver(akar, "rotation_euler", f"{0.022 * angin:.4f}*sin(frame*{f:.4f}+{fase:.3f})", 0)
        _driver(akar, "rotation_euler", f"{0.016 * angin:.4f}*sin(frame*{f * 0.73:.4f}+{fase:.3f})", 1)
    return akar


# ───────────────────────── tanah, parit, mulsa ─────────────────────────
def tinggi_bedeng(x, u, panjang, benih):
    """u = -1..1 melintang. Kembalikan (y, z) permukaan bedengan bergelombang."""
    ujung = min(1.0, max(0.0, (panjang / 2 - abs(x)) / 0.28))
    bulat = math.sqrt(1 - (1 - ujung) ** 2)          # ujung membulat
    goyah = noise.noise(Vector((x * 2.3, u * 1.5, benih)))
    lebar = LEBAR_BEDENG / 2 * (0.45 + 0.55 * bulat) * (1 + 0.10 * goyah)
    z = TINGGI_BEDENG * max(0.0, 1 - abs(u) ** 2.6) ** 0.75 * bulat
    z *= 1 + 0.16 * noise.noise(Vector((x * 3.6, u * 2.2, benih + 7)))
    z += 0.012 * noise.noise(Vector((x * 13, u * 7, benih + 13))) * bulat
    return u * lebar, z - 0.012


def buat_bedeng(nama, koleksi, induk, y0, panjang, benih):
    r = Rakit()
    tanah = mat_toon("tanah", "9C623A", 14, 0.24, bump=0.8, jarak_ao=0.12)
    nx, nu = max(12, int(panjang / 0.06)), 18
    grid = []
    for i in range(nx + 1):
        x = -panjang / 2 + panjang * i / nx
        baris = []
        for j in range(nu + 1):
            y, z = tinggi_bedeng(x, -math.cos(math.pi * j / nu), panjang, benih)
            baris.append(r.titik((x, y0 + y, z)))
        grid.append(baris)
    for i in range(nx):
        for j in range(nu):
            r.muka([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], tanah)
    # tutup alas dan kedua ujung supaya volumenya tertutup (syarat inverted hull)
    for j in range(nu // 2):
        k = nu - j
        r.muka([grid[0][j], grid[0][j + 1], grid[0][k - 1], grid[0][k]], tanah)
        r.muka([grid[nx][k], grid[nx][k - 1], grid[nx][j + 1], grid[nx][j]], tanah)
    for i in range(nx):
        r.muka([grid[i][0], grid[i][nu], grid[i + 1][nu], grid[i + 1][0]], tanah)
    ob = r.objek(nama, koleksi, garis=0.006)
    ob.parent = induk
    return ob


def buat_mulsa(nama, koleksi, induk, y0, panjang, benih, rng):
    r = Rakit()
    warna = [mat_toon(n, h, 30, 0.1) for n, h in
             (("jerami", "E5BE5C"), ("jerami_tua", "B98E3A"), ("rumput", "8FA83C"))]
    for _ in range(int(panjang * 190)):
        x = rng.uniform(-panjang / 2 + 0.12, panjang / 2 - 0.12)
        u = rng.uniform(-0.82, 0.82)
        a, pj, lb = rng.uniform(0, math.pi), rng.uniform(0.05, 0.13), rng.uniform(0.0025, 0.0045)
        m = rng.choices(warna, (6, 3, 2))[0]
        dx, dy = math.cos(a), math.sin(a)
        pasang = []
        for k in range(4):                          # tiap helai mengikuti lengkung tanah
            t = k / 3 - 0.5
            px = x + dx * pj * t
            uu = max(-0.95, min(0.95, u + dy * pj * t / (LEBAR_BEDENG / 2)))
            y, z = tinggi_bedeng(px, uu, panjang, benih)
            w = lb * (1 - abs(t) * 1.5)
            pasang.append([r.titik((px - dy * w * s, y0 + y + dx * w * s, z + 0.007)) for s in (1, -1)])
        for k in range(3):
            r.muka([pasang[k][1], pasang[k + 1][1], pasang[k + 1][0], pasang[k][0]], m)
    ob = r.objek(nama, koleksi, halus=False)
    ob.parent = induk


def buat_kontak(nama, koleksi, induk, x0, y0, panjang, benih):
    """Cakram AO yang menempel mengikuti permukaan bedengan."""
    n, jari = 10, 0.14
    v, uv, f = [], [], []
    for i in range(n + 1):
        for j in range(n + 1):
            a, b = i / n * 2 - 1, j / n * 2 - 1
            u = b * jari / (LEBAR_BEDENG / 2)
            y, z = tinggi_bedeng(x0 + a * jari, u, panjang, benih)
            v.append((x0 + a * jari, y0 + y, z + 0.010))
            uv.append((a, b))
    for i in range(n):
        for j in range(n):
            p = i * (n + 1) + j
            f.append((p, p + n + 1, p + n + 2, p + 1))
    me = bpy.data.meshes.new(nama)
    me.from_pydata(v, [], f)
    lapis = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        lapis.data[loop.index].uv = uv[loop.vertex_index]
    me.materials.append(mat_kontak())
    ob = bpy.data.objects.new(nama, me)
    ob.visible_shadow = False
    koleksi.objects.link(ob)
    ob.parent = induk


def buat_lahan(nama, koleksi, induk, panjang, baris):
    """Tanah dasar dengan parit cekung di antara dan di tepi bedengan."""
    r = Rakit()
    dasar = mat_toon("lahan", "BC8450", 7, 0.14, bump=0.6, jarak_ao=0.15)
    basah = mat_toon("parit", "8A5A36", 11, 0.20, bump=0.5, jarak_ao=0.15)
    lx, ly = panjang + 1.0, (baris + 1) * JARAK_BEDENG
    nx, ny = int(lx / 0.08), int(ly / 0.05)
    parit = [(i - baris / 2) * JARAK_BEDENG for i in range(baris + 1)]
    grid, dalam = [], []
    for i in range(nx + 1):
        x = -lx / 2 + lx * i / nx
        g, d = [], []
        for j in range(ny + 1):
            y = -ly / 2 + ly * j / ny
            jarak = min(abs(y - p - 0.02 * noise.noise(Vector((x * 2, p, 3)))) for p in parit)
            landai = min(1.0, max(0.0, (panjang / 2 + 0.3 - abs(x)) / 0.3))
            k = max(0.0, 1 - (jarak / 0.19) ** 2) * landai * landai * (3 - 2 * landai)
            z = -DALAM_PARIT * k + 0.008 * noise.noise(Vector((x * 5, y * 5, 0)))
            g.append(r.titik((x, y, z)))
            d.append(k)
        grid.append(g)
        dalam.append(d)
    for i in range(nx):
        for j in range(ny):
            m = basah if dalam[i][j] + dalam[i][j + 1] > 0.7 else dasar
            r.muka([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]], m)
    ob = r.objek(nama, koleksi)
    ob.parent = induk


# ───────────────────────── fungsi utama ─────────────────────────
def _hapus(nama):
    kol = bpy.data.collections.get(nama)
    if not kol:
        return
    for ob in list(kol.objects):
        data = ob.data
        bpy.data.objects.remove(ob)
        if data and data.users == 0:
            bpy.data.meshes.remove(data)
    bpy.data.collections.remove(kol)


def buat_kebun_cabai(nama, lokasi=(0, 0, 0), baris=3, kolom=5, varian="subur",
                     angin=1.0, seed=1):
    """Buat petak kebun. varian: "subur" (berbuah & berbunga) atau "muda".

    angin: 0 = diam, 1 = sepoi. Mengembalikan empty root. Aman dipanggil ulang.
    """
    if varian not in ("subur", "muda"):
        raise ValueError('varian harus "subur" atau "muda"')
    if baris < 1 or kolom < 1:
        raise ValueError("baris dan kolom minimal 1")
    _hapus(nama)
    rng = random.Random(seed)
    kol = bpy.data.collections.new(nama)
    bpy.context.scene.collection.children.link(kol)
    akar = bpy.data.objects.new(nama + "_root", None)
    kol.objects.link(akar)
    akar.location = lokasi

    panjang = kolom * JARAK_TANAM + 0.35
    buat_lahan(nama + "_lahan", kol, akar, panjang, baris)

    protos = [buat_prototipe(f"{nama}_p{i}", kol, varian == "muda", rng)
              for i in range(min(3, baris * kolom))]
    for b in range(baris):
        y0 = (b - (baris - 1) / 2) * JARAK_BEDENG
        benih = seed * 3.1 + b * 11.7
        buat_bedeng(f"{nama}_bedeng{b}", kol, akar, y0, panjang, benih)
        buat_mulsa(f"{nama}_mulsa{b}", kol, akar, y0, panjang, benih, rng)
        for k in range(kolom):
            x = (k - (kolom - 1) / 2) * JARAK_TANAM + rng.uniform(-.03, .03)
            y, z = tinggi_bedeng(x, 0.0, panjang, benih)
            buat_kontak(f"{nama}_ao{b}_{k}", kol, akar, x, y0, panjang, benih)
            salin_tanaman(rng.choice(protos), f"{nama}_t{b}_{k}", kol, akar,
                          Vector((x, y0 + y, z)), rng, angin)

    for proto in protos:                              # goyangan daun & buah
        for ob in proto:
            if angin:
                f = math.tau / (FPS * 1.4)
                _driver(ob.data.shape_keys.key_blocks["Angin"], "value",
                        f"{angin:.3f}*sin(frame*{f:.4f}+{rng.uniform(0, 6.28):.3f})")
            kol.objects.unlink(ob)                    # prototipe tidak ikut tampil
            bpy.data.objects.remove(ob)
    return akar


# ───────────────────────── adegan ─────────────────────────
def lampu_kebun(koleksi, lokasi):
    """Tiang bambu + bohlam: satu-satunya benda emisif (sumber bloom)."""
    r = Rakit()
    bambu = mat_toon("bambu", "C9A64A", 9, 0.2)
    p = Vector(lokasi)
    r.tabung([p, p + Vector((0, 0, 1.25))], [0.028, 0.024], bambu, 8)
    r.tabung([p + Vector((0, 0, 1.33)), p + Vector((0, 0, 1.39))], [0.085, 0.02], bambu, 10)
    r.objek("CBI_tiang", koleksi, garis=0.005)
    b = Rakit()
    c = p + Vector((0, 0, 1.29))
    jalur = [c + Vector((0, 0, 0.045 * math.cos(math.pi * (1 - i / 6)))) for i in range(7)]
    b.tabung(jalur, [max(0.003, 0.045 * math.sin(math.pi * i / 6)) for i in range(7)],
             mat_cahaya("bohlam", "FFD27A", 9.0), 10)
    b.objek("CBI_bohlam", koleksi).visible_shadow = False
    cahaya = bpy.data.lights.new("CBI_lampu", "POINT")
    cahaya.energy, cahaya.color = 4.0, (1.0, 0.72, 0.38)
    cahaya.shadow_soft_size = 0.05
    ob = bpy.data.objects.new("CBI_lampu", cahaya)
    ob.location = c
    koleksi.objects.link(ob)


def pasang_bloom(scene):
    """Glare Bloom dengan ambang tinggi: hanya bohlam yang melewatinya."""
    scene.use_nodes = True
    nt = scene.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = "BLOOM"
    gl.quality = "HIGH"
    for nama, nilai in (("Threshold", 2.0), ("Strength", 0.6), ("Size", 0.5)):
        if nama in gl.inputs:
            gl.inputs[nama].default_value = nilai
    keluar = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], keluar.inputs["Image"])


def siapkan_adegan(lebar=8.0, engine="BLENDER_EEVEE_NEXT", pusat=(0, 0, 0)):
    """Matahari bersudut kecil (bayangan tegas), langit, kamera, Standard, bloom."""
    sc = bpy.context.scene
    _hapus("CBI_adegan")
    kol = bpy.data.collections.new("CBI_adegan")
    sc.collection.children.link(kol)

    matahari = bpy.data.lights.new("CBI_matahari", "SUN")
    matahari.energy, matahari.color = 3.2, (1.0, 0.94, 0.82)
    matahari.angle = math.radians(1.0)
    s = bpy.data.objects.new("CBI_matahari", matahari)
    s.rotation_euler = (math.radians(38), math.radians(-32), 0)
    kol.objects.link(s)

    pengisi = bpy.data.lights.new("CBI_pengisi", "SUN")   # isi bayangan agar tetap flat
    pengisi.energy, pengisi.color = 1.3, (0.86, 0.92, 1.0)
    pengisi.use_shadow = False
    p = bpy.data.objects.new("CBI_pengisi", pengisi)
    p.rotation_euler = (math.radians(70), math.radians(28), 0)
    kol.objects.link(p)

    w = sc.world or bpy.data.worlds.new("CBI_langit")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = _linear("BFE3F5")
    bg.inputs["Strength"].default_value = 1.05

    cam = bpy.data.cameras.new("CBI_kamera")
    cam.lens = 55
    c = bpy.data.objects.new("CBI_kamera", cam)
    kol.objects.link(c)
    sasaran = Vector(pusat) + Vector((0, 0, 0.2))
    c.location = sasaran + Vector((0.25, -1.0, 0.62)).normalized() * lebar * 1.55
    c.rotation_euler = (sasaran - c.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = c

    lampu_kebun(kol, Vector(pusat) + Vector((lebar * 0.40, 1.95, 0)))

    sc.render.engine = engine
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, FPS * 5
    sc.view_settings.view_transform = "Standard"
    if engine == "CYCLES":
        sc.cycles.transparent_max_bounces = 64
    elif hasattr(sc.eevee, "use_shadows"):
        sc.eevee.use_shadows = True
    pasang_bloom(sc)


def demo(engine="BLENDER_EEVEE_NEXT"):
    for ob in list(bpy.data.objects):
        if ob.name in ("Cube", "Light", "Camera"):
            bpy.data.objects.remove(ob)
    muda = buat_kebun_cabai("Kebun_Muda", (-2.24, 0, 0), baris=3, kolom=4, varian="muda", seed=4)
    subur = buat_kebun_cabai("Kebun_Subur", (1.72, 0, 0), baris=3, kolom=5, varian="subur", seed=2)
    siapkan_adegan(lebar=8.4, engine=engine, pusat=(-0.15, 0, 0))
    return muda, subur


# ───────────────────────── uji headless ─────────────────────────
def uji():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    demo(engine="CYCLES")
    sc = bpy.context.scene
    jumlah = len(bpy.data.objects)
    buat_kebun_cabai("Kebun_Muda", (-2.24, 0, 0), baris=3, kolom=4, varian="muda", seed=4)
    assert len(bpy.data.objects) == jumlah, "tidak idempoten"
    assert sc.view_settings.view_transform == "Standard"

    akar = bpy.data.objects["Kebun_Subur_t0_0"]
    daun_ob = next(o for o in akar.children if o.name.endswith("daun"))
    nilai = []
    for fr in (1, 12):
        sc.frame_set(fr)
        dg = bpy.context.evaluated_depsgraph_get()
        key = daun_ob.data.shape_keys.evaluated_get(dg)
        nilai.append((akar.evaluated_get(dg).rotation_euler.x, key.key_blocks["Angin"].value))
    assert nilai[0][0] != nilai[1][0] and nilai[0][1] != nilai[1][1], "angin tidak bergerak"
    bpy.context.view_layer.update()
    for kebun in ("Kebun_Muda", "Kebun_Subur"):
        for ob in bpy.data.collections[kebun].objects:
            assert all(math.isfinite(c) for c in ob.matrix_world.translation), ob.name

    sc.frame_set(1)
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.filepath = bpy.path.abspath("//uji_kebun.png") if bpy.data.filepath else "uji_kebun.png"
    bpy.ops.render.render(write_still=True)
    if "--dekat" in sys.argv:                 # render tambahan jarak dekat
        cam, t = sc.camera, Vector((1.4, -1.1, 0.5))
        cam.location = t + Vector((0.5, -2.1, 0.65))
        cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = "uji_dekat.png"
        bpy.ops.render.render(write_still=True)
    print("UJI LULUS:", jumlah, "objek; gambar:", sc.render.filepath)


if __name__ == "__main__":
    if "--uji" in sys.argv:
        uji()
    else:
        demo()
