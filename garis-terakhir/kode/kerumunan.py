"""Generator kerumunan orang dewasa Indonesia v2 (Blender 4.5.17, bpy murni).
Headless : blender -b -P kerumunan_indonesia.py
Varian   : seed % 6 -> 0 pria kemeja putih + tas, 1 hijab cokelat/merah bata,
           2 hijab krem + tunik titik, 3 pemuda hoodie, 4 kakek peci, 5 pria kaos biru.
"""
import math
import random

import bpy

KOLEKSI = "KERUMUNAN"
RADIUS_MAKS = 0.272          # sudah termasuk outline; jarak aman 0,55 m
TEBAL_OUTLINE = 0.0065
SK = 1.07                    # pembesaran kepala
VARIAN = ("kemeja", "hijab_bata", "hijab_krem", "hoodie", "kakek", "kaos")


# ---------------------------------------------------------------- material
def _linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _rgba(hexa, f=1.0):
    return tuple(min(1.0, _linear(int(hexa[i:i + 2], 16) / 255) * f) for i in (0, 2, 4)) + (1.0,)


def mat_cat(hexa):
    """Warna datar dengan sapuan noise halus (painterly, tanpa tekstur gambar)."""
    nama = "KRM_" + hexa
    m = bpy.data.materials.get(nama)
    if m:
        return m
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    m.diffuse_color = _rgba(hexa)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 11.0
    noise.inputs["Detail"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.38, _rgba(hexa, 0.82)
    els[1].position, els[1].color = 0.62, _rgba(hexa, 1.12)
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.92
    bsdf.inputs["Specular IOR Level"].default_value = 0.12
    return m


def mat_outline():
    """Inverted hull: sisi belakang transparan (berlaku di EEVEE dan Cycles)."""
    m = bpy.data.materials.get("KRM_outline")
    if m:
        return m
    m = bpy.data.materials.new("KRM_outline")
    m.use_nodes = True
    m.diffuse_color = (0.012, 0.008, 0.007, 1.0)
    m.use_backface_culling = True
    if hasattr(m, "use_backface_culling_shadow"):
        m.use_backface_culling_shadow = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    emi = nt.nodes.new("ShaderNodeEmission")
    tra = nt.nodes.new("ShaderNodeBsdfTransparent")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    emi.inputs["Color"].default_value = (0.012, 0.008, 0.007, 1.0)
    nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
    nt.links.new(lp.outputs["Is Shadow Ray"], mx.inputs[1])
    nt.links.new(mx.outputs[0], mix.inputs["Fac"])
    nt.links.new(emi.outputs[0], mix.inputs[1])
    nt.links.new(tra.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def mat_layar(hexa):
    nama = "KRM_layar_" + hexa
    m = bpy.data.materials.get(nama)
    if m:
        return m
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    m.diffuse_color = _rgba(hexa)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = _rgba(hexa)
    emi.inputs["Strength"].default_value = 1.6
    nt.links.new(emi.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- geometri
def _add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _norm(a):
    p = math.sqrt(_dot(a, a)) or 1.0
    return _mul(a, 1.0 / p)


def _lerp(a, b, t):
    return a + (b - a) * t


def _profil(rings, z):
    """Interpolasi (rx, ry, cy) dari daftar (z, rx, ry, cy) yang urut naik."""
    if z <= rings[0][0]:
        return rings[0][1:]
    for a, b in zip(rings, rings[1:]):
        if z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return tuple(_lerp(a[i], b[i], t) for i in (1, 2, 3))
    return rings[-1][1:]


def _permukaan(rings, x, z, sisi=-1, ofs=0.0):
    rx, ry, cy = _profil(rings, z)
    u = max(-0.97, min(0.97, x / rx))
    return (x, cy + sisi * (ry * math.sqrt(1 - u * u) + ofs), z)


class Orang:
    def __init__(self, awalan, koleksi):
        self.awalan, self.kol, self.objek = awalan, koleksi, []

    def mesh(self, nama, verts, faces, mat, induk, outline=True, halus=True, idx=None, mat2=None):
        verts, faces = list(verts), list(faces)
        n_v, n_f = len(verts), len(faces)
        if outline:
            nor = [(0.0, 0.0, 0.0)] * n_v
            for f in faces:                                  # normal Newell
                nf = (0.0, 0.0, 0.0)
                for a, b in zip(f, f[1:] + f[:1]):
                    nf = _add(nf, _cross(verts[a], verts[b]))
                for a in f:
                    nor[a] = _add(nor[a], nf)
            verts += [_add(v, _mul(_norm(q), TEBAL_OUTLINE)) for v, q in zip(verts[:n_v], nor)]
            faces += [tuple(i + n_v for i in reversed(f)) for f in faces[:n_f]]
        me = bpy.data.meshes.new(self.awalan + nama)
        me.from_pydata(verts, [], faces)
        me.update()
        me.materials.append(mat)
        if mat2:
            me.materials.append(mat2)
        if outline:
            me.materials.append(mat_outline())
        for i, p in enumerate(me.polygons):
            p.use_smooth = halus
            if i >= n_f:
                p.material_index = len(me.materials) - 1
            elif idx:
                p.material_index = idx[i]
        ob = bpy.data.objects.new(self.awalan + nama, me)
        self.kol.objects.link(ob)
        ob.parent = induk
        self.objek.append(ob)
        return ob

    def grid(self, nama, baris, mat, induk, tutup_bawah=True, tutup_atas=True,
             melingkar=True, **kw):
        n = len(baris[0])
        verts = [v for r in baris for v in r]
        faces = []
        for j in range(len(baris) - 1):
            for i in range(n if melingkar else n - 1):
                k = (i + 1) % n
                faces.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
        if tutup_bawah:
            faces.append(tuple(range(n - 1, -1, -1)))
        if tutup_atas:
            faces.append(tuple(range((len(baris) - 1) * n, len(baris) * n)))
        return self.mesh(nama, verts, faces, mat, induk, **kw)

    def loft(self, nama, rings, mat, induk, n=24, cx=0.0, lipit=0.0, **kw):
        """rings: (z, rx, ry, cy) dari bawah ke atas."""
        baris = []
        for j, (z, rx, ry, cy) in enumerate(rings):
            baris.append([])
            for i in range(n):
                a = math.tau * i / n
                f = 1.0 + lipit * math.sin(12 * a) * (1 - j / len(rings))
                baris[-1].append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a), z))
        return self.grid(nama, baris, mat, induk, **kw)

    def tabung(self, nama, titik, jari, mat, induk, n=10, kerut=0.0, **kw):
        if not isinstance(jari, (list, tuple)):
            jari = [jari] * len(titik)
        if kerut:                                            # sub-bagi + kerut kain
            t2, r2 = [], []
            for i in range(len(titik) - 1):
                for j in range(7):
                    f = j / 7
                    t2.append(tuple(_lerp(titik[i][c], titik[i + 1][c], f) for c in range(3)))
                    r2.append(_lerp(jari[i], jari[i + 1], f) * (1 + kerut * (-1) ** j * (j > 0)))
            titik, jari = t2 + [titik[-1]], r2 + [jari[-1]]
        baris, u = [], None
        for i, p in enumerate(titik):
            d = _norm(_sub(titik[min(i + 1, len(titik) - 1)], titik[max(i - 1, 0)]))
            if u is None:
                u = _norm(_cross((0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0), d))
            else:
                u = _norm(_sub(u, _mul(d, _dot(u, d))))
            v = _cross(d, u)
            baris.append([_add(p, _add(_mul(u, jari[i] * math.cos(math.tau * k / n)),
                                       _mul(v, jari[i] * math.sin(math.tau * k / n))))
                          for k in range(n)])
        return self.grid(nama, baris, mat, induk, **kw)

    def bulat(self, nama, c, r, mat, induk, n=12, m=8, **kw):
        baris = []
        for j in range(m + 1):
            t = -math.pi / 2 + math.pi * (0.04 + 0.92 * j / m)
            baris.append([(c[0] + r[0] * math.cos(t) * math.cos(math.tau * i / n),
                           c[1] + r[1] * math.cos(t) * math.sin(math.tau * i / n),
                           c[2] + r[2] * math.sin(t)) for i in range(n)])
        return self.grid(nama, baris, mat, induk, **kw)

    def kotak(self, nama, c, s, mat, induk, **kw):
        x, y, z = (v / 2 for v in s)
        V = [(c[0] + i * x, c[1] + j * y, c[2] + k * z)
             for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)]
        F = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        return self.mesh(nama, V, F, mat, induk, halus=False, **kw)


# ---------------------------------------------------------------- kepala
# (z, rx, ry, cy) relatif terhadap pusat kepala
KEPALA = [(-0.112, .022, .022, -.050), (-0.098, .042, .050, -.030), (-0.070, .060, .070, -.012),
          (-0.035, .071, .082, -.004), (0.000, .076, .090, .000), (0.040, .077, .092, .003),
          (0.075, .067, .082, .006), (0.100, .046, .058, .006), (0.112, .012, .014, .006)]
KEPALA = [tuple(v * SK for v in r) for r in KEPALA]


def _batas_rambut(a, depan=.070, samping=-.012, belakang=-.094):
    f = -math.sin(a)                                   # +1 = depan
    if f >= 0:
        return SK * _lerp(samping, depan, f ** 1.6)
    t = min(1.0, -f / .55)
    return SK * _lerp(samping, belakang, t * t * (3 - 2 * t))


def _wajah(o, kepala, piv, kulit, alis, bibir, rambut=None):
    def T(x, y, z):                      # pusat kepala -> lokal pivot leher
        return (x, y - piv[0], z + piv[1])

    def depan(x, z, ofs=0.0):
        p = _permukaan(KEPALA, x, z, -1, ofs)
        return T(*p)

    n, baris = 32, []
    zs = [SK * (-.112 + .224 * j / 22) for j in range(23)]
    for z in zs:
        rx, ry, cy = _profil(KEPALA, z)
        baris.append([(rx * math.cos(math.tau * i / n), cy + ry * math.sin(math.tau * i / n) - piv[0],
                       z + piv[1]) for i in range(n)])
    idx = []                    # kulit kepala ikut berwarna rambut (anti botak)
    for j in range(len(zs) - 1):
        for i in range(n):
            a = math.tau * (i + .5) / n
            idx.append(int(bool(rambut) and (zs[j] + zs[j + 1]) / 2 > _batas_rambut(a)))
    idx += [0, int(bool(rambut))]
    o.grid("wajah", baris, kulit, kepala, idx=idx, mat2=mat_cat(rambut) if rambut else None)
    for s in (-1, 1):
        o.bulat("mata", depan(s * .031, .000, -.001), (.0095, .004, .0048),
                mat_cat("1c1210"), kepala, outline=False)
        o.tabung("alis", [depan(s * x, z, .002) for x, z in ((.015, .017), (.030, .022), (.045, .017))],
                 .0026, mat_cat(alis), kepala, n=6, outline=False)
    o.tabung("hidung", [depan(0, .004, -.003), depan(0, -.020, .006), depan(0, -.031, .009)],
             [.004, .0065, .008], kulit, kepala, outline=False)
    o.tabung("mulut", [depan(x, z, .001) for x, z in ((-.021, -.057), (0, -.060), (.021, -.057))],
             [.002, .0042, .002], mat_cat(bibir), kepala, n=6, outline=False)


def _telinga(o, kepala, piv, kulit):
    for s in (-1, 1):
        o.bulat("telinga", (s * .095, .014 - piv[0], -.006 + piv[1]), (.010, .019, .028), kulit, kepala)


def _rambut(o, kepala, piv, warna, ofs=.015, depan=.070):
    n, m, baris = 40, 12, []
    for j in range(m + 1):
        baris.append([])
        for i in range(n):
            a = math.tau * i / n
            z = _lerp(_batas_rambut(a, depan), .112 * SK, j / m)
            rx, ry, cy = _profil(KEPALA, z)
            o2 = ofs * (1 + .10 * math.sin(9 * a + 2 * j)) if j else ofs * .55
            baris[-1].append(((rx + o2) * math.cos(a), cy + (ry + o2) * math.sin(a) - piv[0],
                              z + ofs * (j / m) + piv[1]))
    o.grid("rambut", baris, mat_cat(warna), kepala, tutup_bawah=False)
    for s in (-.55, -.18, .2, .56):                    # alur sisiran di belakang
        a = math.pi / 2 + s
        jalur = []
        for z in (.095, .055, .010, -.040):
            rx, ry, cy = _profil(KEPALA, z * SK)
            jalur.append(((rx + ofs * 1.08) * math.cos(a), cy + (ry + ofs * 1.08) * math.sin(a) - piv[0],
                          z * SK + piv[1]))
        o.tabung("helai", jalur, [.001, .0026, .0026, .001], mat_cat("2c211c" if warna != "b7b3ac" else "8a867f"),
                 kepala, n=6, outline=False)


def _hijab(o, root, piv_z, hz, H, t, warna, dalam):
    """Satu mesh menyatu: kepala -> leher -> bahu -> punggung atas."""
    sh = .810 * H
    # (z, rx, ry, cy, turun_belakang)
    prof = [(sh - .165, .160, .138, .004, .085), (sh - .085, .200, .144, .004, .050),
            (sh - .010, .214, .132, .006, .022), (sh + .035, .165, .112, .008, .006),
            (sh + .070, .102, .098, .004, 0)]
    for z, rx, ry, cy in KEPALA[1:-1]:
        if hz + z > sh + .095:
            prof.append((hz + z, rx + .017, ry + .017, cy, 0))
    top = hz + .112 * SK
    prof += [(top + .004, .045, .054, .006, 0), (top + .016, .008, .010, .006, 0)]
    n = 40
    halus = []
    for a, b in zip(prof, prof[1:]):
        for j in range(4):
            halus.append(tuple(_lerp(a[c], b[c], j / 4) for c in range(5)))
    halus.append(prof[-1])

    def putar(p):                                      # ikut dongak kepala
        w = max(0.0, min(1.0, (p[2] - piv_z + .03) / .07))
        c, s_ = math.cos(t * w), math.sin(t * w)
        y, z = p[1] - .006, p[2] - piv_z
        return (p[0], .006 + y * c - z * s_, piv_z + y * s_ + z * c)

    def titik(a, r, ofs=0.0):
        z, rx, ry, cy, turun = r
        lip = 1 + (.030 * math.sin(11 * a + 9 * z) if z < sh + .06 else 0)
        return (((rx * lip) + ofs) * math.cos(a), cy + ((ry * lip) + ofs) * math.sin(a),
                z - turun * max(0.0, math.sin(a)) ** 2)

    baris, lubang = [], []
    for r in halus:
        u = 1 - ((r[0] - hz + .012 * SK) / (.088 * SK)) ** 2
        phi = math.asin(min(.97, .064 * SK * math.sqrt(u) / r[1])) if u > 0 else 0.0
        a0, a1 = -math.pi / 2 + phi, 1.5 * math.pi - phi
        baris.append([putar(titik(_lerp(a0, a1, i / n), r)) for i in range(n + 1)])
        lubang.append(phi > 0)
    verts = [v for b in baris for v in b]
    faces = []
    for j in range(len(baris) - 1):
        for i in range(n):
            f = [j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i]
            for k, v in enumerate(f):                  # tutup sambungan depan
                if v % (n + 1) == n and not lubang[v // (n + 1)]:
                    f[k] = v - n
            faces.append(tuple(f))
    o.mesh("hijab", verts, faces, mat_cat(warna), root)
    kiri = [b[0] for b, l in zip(baris, lubang) if l]
    kanan = [b[-1] for b, l in zip(baris, lubang) if l]
    jalur = kiri + kanan[::-1]
    o.tabung("ciput", jalur + jalur[:1], .0068, mat_cat(dalam), root, n=8, outline=False,
             tutup_bawah=False, tutup_atas=False)
    gelap = mat_cat(_gelap(warna))
    for geser, amp in ((-.62, .03), (-.22, -.02), (.25, .025), (.66, -.03)):
        jalur = []
        for i, r in enumerate(halus[1:15]):
            a = math.pi / 2 + geser * (1 - i / 22) + amp * math.sin(i * .7)
            jalur.append(putar(titik(a, r, .002)))
        o.tabung("lipit_hijab", jalur, [.001] + [.0034] * 12 + [.001], gelap, root, n=6, outline=False)


def _gelap(hexa, f=.68):
    return "".join("%02x" % int(int(hexa[i:i + 2], 16) * f) for i in (0, 2, 4))


# ---------------------------------------------------------------- tubuh
def _lengan(o, root, sisi, S, E, W, baju, kulit, pendek, tebal):
    P = (S[0] * .72, S[1], S[2] + .014)                # pangkal di dalam bahu
    if pendek:
        M = tuple(_lerp(S[i], E[i], .65) for i in range(3))
        o.tabung("lengan_baju", [P, S, M], [.040, .052 * tebal, .043 * tebal], baju, root, n=14, kerut=.035)
        o.tabung("lengan_kulit", [M, E, W], [.036, .031, .023], kulit, root)
    else:
        o.tabung("lengan", [P, S, E, W], [.040, .052 * tebal, .040 * tebal, .030], baju, root,
                 n=14, kerut=.055)
        ujung = tuple(_lerp(E[i], W[i], .88) for i in range(3))
        o.tabung("manset", [ujung, W], [.033, .032], baju, root, n=14)


def _tangan_bawah(o, root, W, sisi, kulit):
    x, y, z = W
    o.loft("telapak", [(z - .085, .010, .020, y - .004), (z - .050, .016, .034, y - .004),
                       (z + .008, .019, .026, y)], kulit, root, n=12, cx=x)
    o.tabung("jempol", [(x - sisi * .006, y - .018, z - .010), (x - sisi * .014, y - .033, z - .052)],
             [.011, .008], kulit, root, n=8)


def _telepon(o, root, c, lebar, tinggi, tangan, kulit):
    """Layar menghadap +Y (ke pemilik, terlihat dari belakang)."""
    x, y, z = c
    o.kotak("hp", c, (lebar, .010, tinggi), mat_cat("17181c"), root)
    o.kotak("hp_layar", (x, y + .0062, z), (lebar - .008, .002, tinggi - .010),
            mat_layar("9fd4f2"), root, outline=False)
    o.kotak("hp_foto", (x, y + .0077, z - tinggi * .22), (lebar - .012, .001, tinggi * .34),
            mat_layar("6f8f63"), root, outline=False)
    for s, W in tangan:
        if lebar > tinggi:       # landscape: pegang di ujung kiri dan kanan
            px, pz = x + s * (lebar / 2 + .006), z - .012
            jari = [(px, y - .012, pz), (px - s * .030, y - .016, pz + .012)]
            jempol = [(px, y + .010, pz - .018), (px - s * .022, y + .014, z - tinggi / 2)]
        else:                    # portrait satu tangan
            px, pz = x, z - tinggi / 2 - .006
            jari = [(px + s * .020, y - .012, pz), (px - s * .012, y - .016, pz + .070)]
            jempol = [(px + s * .030, y + .006, pz), (px + s * (lebar / 2 + .006), y + .012, pz + .055)]
        o.tabung("telapak_hp", [W, (px, y, pz)], [.024, .029], kulit, root)
        o.tabung("jari_hp", jari, [.015, .010], kulit, root, n=8)
        o.tabung("jempol_hp", jempol, [.012, .008], kulit, root, n=8)


def _sepatu(o, root, x, warna):
    o.loft("sepatu", [(.007, .050, .112, -.030), (.032, .053, .114, -.030),
                      (.062, .046, .085, -.016), (.092, .040, .050, .002)],
           mat_cat(warna), root, n=16, cx=x)


def _titik_tunik(o, root, st, H):
    mat = mat_cat("f1e9d2")
    for j in range(20):
        z = .43 * H + .052 * j
        if z > .69 * H:
            break
        for i in range(18):
            o.bulat("titik", st(math.tau * (i + .5 * (j % 2)) / 18, z, .001), (.0095,) * 3,
                    mat, root, n=6, m=4, outline=False)


# ---------------------------------------------------------------- API utama
def buat_orang_kerumunan(lokasi=(0, 0, 0), rotasi_z=0.0, seed=0, pose="menatap"):
    """rotasi_z dalam radian. Mengembalikan {'root', 'kepala', 'semua'}."""
    if pose not in ("menatap", "memotret", "berdiri"):
        raise ValueError("pose harus 'menatap', 'memotret', atau 'berdiri'")
    rng = random.Random(seed)
    jenis = VARIAN[seed % len(VARIAN)]
    wanita = jenis.startswith("hijab")

    kol = bpy.data.collections.get(KOLEKSI)
    if kol is None:
        kol = bpy.data.collections.new(KOLEKSI)
    scene = bpy.context.scene
    if kol.name not in scene.collection.children:
        scene.collection.children.link(kol)

    awalan = "KR%s_" % seed
    o = Orang(awalan, kol)
    root = bpy.data.objects.new(awalan + "root", None)
    root.empty_display_size = .15
    kol.objects.link(root)
    o.objek.append(root)

    # proporsi
    H = rng.uniform(1.58, 1.67) if wanita else rng.uniform(1.63, 1.75)
    if jenis == "kakek":
        H = rng.uniform(1.58, 1.65)
    k = .91 if wanita else (1.04 if jenis == "hoodie" else 1.0)
    topi = .134 if jenis == "kakek" else .135
    hz = H - topi                                    # pusat kepala
    pivot = (0.0, .006, hz - .090)
    piv = (pivot[1], hz - pivot[2])                  # offset kepala thd pivot

    kulit = mat_cat(rng.choice(["c08660", "ad744f", "c6916a", "a06a47"]))
    rambut = "b7b3ac" if jenis == "kakek" else rng.choice(["120c0a", "17100d", "0b0a0a"])
    celana = mat_cat(rng.choice(["2b3140", "3a3a3c", "4a3c2e", "1f2633"]))
    sepatu = rng.choice(["241a15", "17171a", "5a3d29"])
    hijab = {"hijab_bata": rng.choice(["6b4330", "9c4a36", "8a3f2e"]),
             "hijab_krem": rng.choice(["eadcb4", "f0e4c2", "e6d6ac"])}.get(jenis)
    warna_baju = {"kemeja": "e9e5da", "hoodie": "85878b", "kaos": rng.choice(["2f5f98", "3b73ad", "274b7c"]),
                  "kakek": rng.choice(["55664f", "465a6b", "66604f"]),
                  "hijab_bata": rng.choice(["3f5a5c", "4f5f3f", "34466b"]),
                  "hijab_krem": rng.choice(["7f9a80", "7fa6c6", "573a2e"])}[jenis]
    baju = mat_cat(warna_baju)

    # kepala
    kepala = bpy.data.objects.new(awalan + "kepala", None)
    kepala.empty_display_size = .05
    kol.objects.link(kepala)
    kepala.parent = root
    kepala.location = pivot
    dongak = {"menatap": rng.uniform(8, 14), "memotret": rng.uniform(3, 8), "berdiri": 0.0}[pose]
    kepala.rotation_euler = (-math.radians(dongak), 0, 0)
    o.objek.append(kepala)

    _wajah(o, kepala, piv, kulit, "8d8984" if jenis == "kakek" else "1d1410",
           "9a4a45" if wanita else "875046", None if wanita else rambut)
    if not wanita:
        _telinga(o, kepala, piv, kulit)
        _rambut(o, kepala, piv, rambut,
                ofs=.018 if jenis == "hoodie" else .014,
                depan=.050 if jenis == "hoodie" else .070)
    if jenis == "kakek":
        o.loft("peci", [(z + piv[1], rx * 1.07, ry * 1.07, .006 - piv[0]) for z, rx, ry in
                        ((.056, .084, .100), (.104, .075, .091), (.130, .064, .078), (.137, .030, .038))],
               mat_cat("eeece4"), kepala)
        bingkai = mat_cat("2a2624")
        yk = _permukaan(KEPALA, .031, 0, -1)[1] - .012 - piv[0]
        for s in (-1, 1):
            cincin = [(s * .032 + .020 * math.cos(math.tau * i / 16), yk,
                       piv[1] + .014 * math.sin(math.tau * i / 16)) for i in range(17)]
            o.tabung("kacamata", cincin, .0022, bingkai, kepala, n=6, outline=False,
                     tutup_bawah=False, tutup_atas=False)
            o.tabung("gagang", [(s * .052, yk, piv[1]), (s * .086, -.045 - piv[0], piv[1] + .004),
                                (s * .086, .012 - piv[0], piv[1] + .002)],
                     .0022, bingkai, kepala, n=6, outline=False)
        o.tabung("jembatan", [(-.011, yk, piv[1] + .004), (.011, yk, piv[1] + .004)],
                 .002, bingkai, kepala, n=6, outline=False)

    # leher dan torso
    o.tabung("leher", [(0, .008, .79 * H), (0, .006, hz - .060)], [.050, .044], kulit, root)
    bawah = {"hijab_krem": .41, "hijab_bata": .51}.get(jenis, .47)
    dasar = [(bawah * H, .162 * k, .116 * k, .004), (.55 * H, .143 * k, .102 * k, .002),
             (.62 * H, .130 * k, .094 * k, .002), (.69 * H, .152 * k, .112 * k, .002),
             (.74 * H, .170 * k, .118 * k, .004), (.782 * H, .184 * k, .108 * k, .006),
             (.808 * H, .170 * k, .092 * k, .008), (.826 * H, .132 * k, .078, .008),
             (.842 * H, .086, .064, .008), (.853 * H, .056, .056, .008)]
    if jenis == "hijab_krem":
        dasar[0] = (bawah * H, .174, .126, .002)
    torso = []
    for a_, b_ in zip(dasar, dasar[1:]):
        for j in range(3):
            torso.append(tuple(_lerp(a_[c], b_[c], j / 3) for c in range(4)))
    torso.append(dasar[-1])
    fase = rng.uniform(0, 6)

    def st(a, z, ofs=0.0):
        """Titik permukaan torso: punggung agak rata, alur tulang belakang, kerut."""
        rx, ry, cy = _profil(torso, z)
        c, s_ = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** .82, c) * (rx + ofs)
        y = math.copysign(abs(s_) ** .82, s_) * (ry + ofs)
        kuat = math.exp(-((z - .61 * H) / (.09 * H)) ** 2)
        lip = 1 + (.012 + .030 * kuat) * math.sin(5 * a + 55 * z + fase) * (z < .79 * H)
        if s_ > 0:
            y *= 1 - .09 * math.exp(-(c / .17) ** 2) * (z > .62 * H)
        return (x * lip, cy + y * lip, z)

    def ts(x, z, sisi, ofs=0.0):
        rx = _profil(torso, z)[0]
        c = math.copysign(min(.95, abs(x / rx)) ** (1 / .82), x)
        return st(sisi * math.acos(c), z, ofs)

    o.grid("torso", [[st(math.tau * i / 40, r[0]) for i in range(40)] for r in torso], baju, root)
    bayang = mat_cat(_gelap(warna_baju))
    for s_ in (-1, 1):                                  # kerut punggung
        for x0, z0, x1, z1 in ((.125, .735, .045, .665), (.120, .625, .020, .590), (.095, .565, .030, .545)):
            if z1 <= bawah:
                continue
            jalur = [ts(s_ * _lerp(x0, x1, i / 5) * k, H * (_lerp(z0, z1, i / 5) - .008 * math.sin(math.pi * i / 5)),
                        1, .002) for i in range(6)]
            o.tabung("kerut", jalur, [.001, .003, .0038, .0035, .0026, .001], bayang, root, n=6, outline=False)
    if not wanita:
        o.tabung("kerah_leher", [(.058 * math.cos(math.tau * i / 20), .008 + .058 * math.sin(math.tau * i / 20),
                                  .851 * H) for i in range(21)], .010, bayang, root,
                 tutup_bawah=False, tutup_atas=False)

    # kaki
    if wanita:
        warna_rok = rng.choice(["4b362c", "2c3650", "4a2f38", "333d31"])
        rok = mat_cat(warna_rok)
        o.loft("rok", [(.072, .165, .122, 0), (.16 * H, .154, .114, 0), (.30 * H, .146, .108, .002),
                       (.44 * H, .140, .102, .004), (.52 * H, .118, .084, .002)],
               rok, root, n=48, lipit=.035)
        for i in range(5):                              # garis lipit belakang
            a = math.pi / 2 + (i - 2) * math.tau / 12
            o.tabung("lipit_rok", [(rx * math.cos(a) * 1.04, cy + ry * math.sin(a) * 1.04, z) for z, rx, ry, cy in
                                   ((.09, .165, .122, 0), (.16 * H, .154, .114, 0), (.30 * H, .146, .108, .002),
                                    (.42 * H, .142, .104, .004))],
                     [.001, .004, .0035, .001], mat_cat(_gelap(warna_rok)), root, n=6, outline=False)
        for s in (-1, 1):
            o.tabung("pergelangan", [(s * .066, .004, .05), (s * .064, .004, .16)], .032, kulit, root)
            _sepatu(o, root, s * .070, sepatu)
    else:
        o.loft("pinggul", [(.43 * H, .112, .082, .004), (.48 * H, .134 * k, .094, .004),
                           (.54 * H, .118 * k, .084, .002)], celana, root)
        for s in (-1, 1):
            o.tabung("kaki", [(s * .070, .004, .48 * H), (s * .082, -.002, .275 * H),
                              (s * .088, .008, .070)], [.069, .055, .044], celana, root, n=16, kerut=.035)
            _sepatu(o, root, s * .090, sepatu)

    # detail pakaian
    if jenis == "hijab_krem":
        _titik_tunik(o, root, st, H)
    if wanita:
        _hijab(o, root, pivot[2], hz, H, kepala.rotation_euler[0], hijab,
               "2e1f1a" if jenis == "hijab_bata" else "8a6a4e")
    if jenis == "kemeja":
        putih = mat_cat("f4f1e8")
        for s in (-1, 1):
            o.tabung("kerah", [(s * .048, .010, .850 * H), (s * .040, -.050, .840 * H),
                               (s * .008, -.078, .815 * H)], [.009, .012, .005], putih, root)
        o.tabung("kancing_garis", [ts(0, H * t, -1, .003) for t in (.80, .72, .62, .55)],
                 .004, mat_cat("c9c4b6"), root, n=6, outline=False)
        tas = mat_cat("6a4127")
        for sisi in (-1, 1):
            jalur = [ts(_lerp(.115, -.095, t), H * _lerp(.815, .555, t), sisi, .012)
                     for t in (i / 12 for i in range(13))]
            if sisi == 1:
                jalur.append((-.105, .130, .545 * H))
            o.tabung("tali_tas", jalur, .012, tas, root, n=8)
        o.tabung("tali_bahu", [ts(.115, .815 * H, -1, .012), (.115, .008, .840 * H),
                               ts(.115, .815 * H, 1, .012)], .012, tas, root, n=8)
        o.loft("tas", [(.455 * H, .072, .030, .140), (.470 * H, .086, .040, .142),
                       (.545 * H, .084, .038, .140), (.562 * H, .066, .024, .134)],
               tas, root, n=16, cx=-.095)
        o.tabung("tutup_tas", [(-.170, .178, .530 * H), (-.020, .178, .530 * H)], .006,
                 mat_cat("472a19"), root, n=6, outline=False)
    elif jenis == "hoodie":
        o.bulat("tudung", (0, .096, .782 * H), (.112, .054, .080), baju, root, n=20, m=12)
        o.tabung("kerah_hoodie", [(.066 * math.cos(math.tau * i / 16), .010 + .064 * math.sin(math.tau * i / 16),
                                   .842 * H) for i in range(17)], .018, baju, root,
                 tutup_bawah=False, tutup_atas=False)
        for s in (-1, 1):
            o.tabung("tali_hoodie", [ts(s * .030, H * t, -1, .013) for t in (.815, .76, .71)],
                     .0045, mat_cat("e2e0da"), root, n=6, outline=False)
        o.tabung("saku", [ts(x, .575 * H, -1, .004) for x in (-.09, -.045, 0, .045, .09)],
                 .006, mat_cat("66686d"), root, n=6, outline=False)

    # lengan
    sx = .176 * k + (.004 if wanita else 0)
    sz = .790 * H
    pendek = jenis == "kaos"
    tebal = 1.14 if jenis == "hoodie" else (.92 if wanita else 1.0)
    pakai_hp = []
    lebar, tinggi = (.150, .074) if rng.random() < .5 else (.074, .150)
    satu = rng.choice([-1, 1])
    if pose == "memotret":
        pakai_hp = [-1, 1] if lebar > tinggi else [satu]
    pusat_hp = (0.0 if lebar > tinggi else satu * .085, -.212, H + rng.uniform(.01, .07))
    pegangan = []
    for s in (-1, 1):
        S = (s * sx, .006, sz)
        if s in pakai_hp:
            E = (s * (sx + .006), -.108, .790 * H)
            if lebar > tinggi:
                W = (s * (lebar / 2 + .022), -.202, pusat_hp[2] - .070)
            else:
                W = (pusat_hp[0] + s * .012, -.202, pusat_hp[2] - .125)
            pegangan.append((s, W))
        else:
            goyang = rng.uniform(-.012, .012)
            lebih = .012 if wanita else 0       # hindari tunik/rok
            E = (s * (sx + .026 + lebih), .010 + goyang, .622 * H)
            W = (s * (sx + .028 + lebih), -.018 + goyang, .480 * H)
            _tangan_bawah(o, root, W, s, kulit)
        _lengan(o, root, s, S, E, W, baju, kulit, pendek, tebal)
    if pegangan:
        _telepon(o, root, pusat_hp, lebar, tinggi, pegangan, kulit)

    # jamin seluruh geometri berada dalam silinder RADIUS_MAKS
    t = kepala.rotation_euler[0]
    r_maks = 0.0
    for ob in o.objek:
        if ob.type != "MESH":
            continue
        for v in ob.data.vertices:
            x, y, z = v.co
            if ob.parent == kepala:
                x, y = x, pivot[1] + y * math.cos(t) - z * math.sin(t)
            r_maks = max(r_maks, math.hypot(x, y))
    if r_maks > RADIUS_MAKS:
        f = RADIUS_MAKS / r_maks
        root.scale = (f, f, 1.0)

    root.location = lokasi
    root.rotation_euler = (0, 0, rotasi_z)
    root["jenis"], root["tinggi"], root["pose"] = jenis, round(H, 3), pose
    return {"root": root, "kepala": kepala, "semua": o.objek}


# ---------------------------------------------------------------- demo
if __name__ == "__main__":
    kubus = bpy.data.objects.get("Cube")
    if kubus:
        bpy.data.objects.remove(kubus, do_unlink=True)
    acak = random.Random(7)
    urutan = ("menatap", "memotret", "berdiri", "menatap")
    for i in range(18):
        baris, kol_ = divmod(i, 6)
        buat_orang_kerumunan(
            lokasi=((kol_ - 2.5) * .62 + (.2 if baris % 2 else 0), baris * .68, 0),
            rotasi_z=acak.uniform(-.25, .25), seed=i, pose=urutan[(i + baris) % 4])
    print("Kerumunan selesai:", len(bpy.data.collections[KOLEKSI].objects), "objek")
