"""Anak perempuan sekolah Indonesia (+-9 th), semi-realistis. Blender 4.5.
   Pakai : blender -b --python anak_sekolah.py
   Uji   : blender -b --python anak_sekolah.py -- --render anak.png
"""
import bpy
import math
import sys
import numpy as np

KOL = "ANAK"
TAU = math.tau


def V(*a):
    return np.array(a, dtype=float)


def nrm(v):
    return v / (np.linalg.norm(v) + 1e-12)


# ---------------------------------------------------------------- material
def _lin(c):
    return tuple(((x / 255) / 12.92) if x / 255 <= 0.04045 else (((x / 255 + 0.055) / 1.055) ** 2.4)
                 for x in c)


def _mat(nama, rgb, variasi=0.14, rough=0.9, emisi=0.0, rona=None):
    nama = "ANAK_M_" + nama
    m = bpy.data.materials.get(nama)
    if m:
        return m
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    col = _lin(rgb)
    m.diffuse_color = (*col, 1)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.15
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 22.0
    noise.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position = 0.35, 0.68
    e[0].color = (*[c * (1 - variasi) for c in col], 1)
    e[1].color = (*[min(1.0, c * (1 + variasi)) for c in col], 1)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    out = ramp.outputs["Color"]
    if rona:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "rona"
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        nt.links.new(at.outputs["Color"], mix.inputs[0])
        nt.links.new(out, mix.inputs[6])
        mix.inputs[7].default_value = (*_lin(rona), 1)
        out = mix.outputs[2]
    nt.links.new(out, bsdf.inputs["Base Color"])
    if emisi:
        nt.links.new(out, bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emisi
    return m


def _mat_outline():
    """Inverted hull: gelap hanya untuk sinar kamera pada sisi depan cangkang terbalik."""
    m = bpy.data.materials.get("ANAK_M_outline")
    if m:
        return m
    m = bpy.data.materials.new("ANAK_M_outline")
    m.use_nodes = True
    m.use_backface_culling = True
    m.use_backface_culling_shadow = True
    col = _lin((38, 22, 20))
    m.diffuse_color = (*col, 1)
    nt = m.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    lp = nt.nodes.new("ShaderNodeLightPath")
    depan = nt.nodes.new("ShaderNodeMath")
    depan.operation = "SUBTRACT"
    depan.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs["Backfacing"], depan.inputs[1])
    kali = nt.nodes.new("ShaderNodeMath")
    kali.operation = "MULTIPLY"
    nt.links.new(depan.outputs[0], kali.inputs[0])
    nt.links.new(lp.outputs["Is Camera Ray"], kali.inputs[1])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(kali.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- geometri
# Sebuah "bagian" = (verts Nx3, faces list)
def gabung(*bagian):
    vs, fs, n = [], [], 0
    for v, f in bagian:
        vs.append(v)
        fs += [[i + n for i in face] for face in f]
        n += len(v)
    return np.vstack(vs), fs


def _arah_luar(v, f):
    vol = 0.0
    for face in f:
        a = v[face[0]]
        for i in range(1, len(face) - 1):
            vol += np.dot(a, np.cross(v[face[i]], v[face[i + 1]]))
    return (v, f) if vol >= 0 else (v, [face[::-1] for face in f])


def loft(rings, tutup=True):
    rings = np.asarray(rings)
    m, n = rings.shape[:2]
    v = rings.reshape(-1, 3)
    f = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j]
         for i in range(m - 1) for j in range(n)]
    if tutup:
        f += [list(range(n))[::-1], list(range((m - 1) * n, m * n))]
    return _arah_luar(v, f)


def lembar(grid, tebal):
    """Lembar bertebal dari grid (m,n,3); tebal = vektor offset (tunggal atau per titik)."""
    g = np.asarray(grid)
    m, n = g.shape[:2]
    v = np.vstack([g.reshape(-1, 3), (g + tebal).reshape(-1, 3)])
    N = m * n
    f = []
    for i in range(m - 1):
        for j in range(n - 1):
            q = [i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j]
            f.append(q[::-1])
            f.append([k + N for k in q])
    tepi = ([j for j in range(n)] + [i * n + n - 1 for i in range(1, m)]
            + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)])
    for a, b in zip(tepi, tepi[1:] + tepi[:1]):
        f.append([a, b, b + N, a + N])
    return _arah_luar(v, f)


def spline(p, n):
    p = [np.asarray(x, float) for x in p]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    seg = len(p) - 3
    out = []
    for s in np.linspace(0, seg, n):
        i = min(int(s), seg - 1)
        t = s - i
        a, b, c, d = p[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                          + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def tabung(titik, radius, n=24, sisi=14, pipih=1.0, acuan=None, bulat=True):
    """Tabung sepanjang spline; radius list diinterpolasi; ujung membulat."""
    p = spline(titik, n)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radius)), radius)
    T = [nrm(p[min(i + 1, n - 1)] - p[max(i - 1, 0)]) for i in range(n)]
    ref = V(1, 0, 0) if acuan is None else V(*acuan)
    if abs(np.dot(ref, T[0])) > 0.9:
        ref = V(0, 1, 0)
    rings = []
    a = nrm(ref - T[0] * np.dot(ref, T[0]))
    for i in range(n):
        a = nrm(a - T[i] * np.dot(a, T[i]))
        b = np.cross(T[i], a)
        rings.append([p[i] + r[i] * (math.cos(t) * a + pipih * math.sin(t) * b)
                      for t in np.linspace(0, TAU, sisi, endpoint=False)])
    if bulat:
        def kubah(ring, pusat, arah, rad):
            return [[pusat + (np.asarray(q) - pusat) * math.cos(u) + arah * rad * math.sin(u) for q in ring]
                    for u in (0.55, 1.05, 1.45)]
        h = min(pipih, 1.0)
        awal = kubah(rings[0], p[0], -T[0], r[0] * h)[::-1]
        akhir = kubah(rings[-1], p[-1], T[-1], r[-1] * h)
        rings = awal + rings + akhir
    return loft(rings)


def elips(c, r, sumbu=None, nu=14, nv=20, eks=1.0):
    """Ellipsoid; eks<1 membuat kotak membulat. sumbu = matriks rotasi 3x3 (kolom)."""
    R = np.eye(3) if sumbu is None else np.asarray(sumbu)
    pw = lambda x: math.copysign(abs(x) ** eks, x)
    rings = []
    for u in np.linspace(-math.pi / 2 + 0.06, math.pi / 2 - 0.06, nu):
        rings.append([V(*c) + R @ V(r[0] * pw(math.cos(u)) * pw(math.cos(t)),
                                    r[1] * pw(math.cos(u)) * pw(math.sin(t)),
                                    r[2] * pw(math.sin(u)))
                      for t in np.linspace(0, TAU, nv, endpoint=False)])
    return loft(rings)


# ---------------------------------------------------------------- bentuk kepala (koordinat lokal leher)
HC = V(0, -0.006, 0.097)
HA, HB, HZ = 0.086, 0.092, 0.111


def _lebar(z):
    t = max(0.0, -z / HZ)
    return 1.0 - 0.22 * t ** 2.3


def _dalam(z):
    t = max(0.0, -z / HZ)
    return 1.0 - 0.10 * t ** 2


def titik_kepala(phi, z, s=1.0):
    """phi=0 depan (-Y); z relatif pusat kepala."""
    r = math.sqrt(max(0.0, 1 - (z / HZ) ** 2))
    return HC + V(HA * _lebar(z) * r * math.sin(phi) * s,
                  -HB * _dalam(z) * r * math.cos(phi) * s, z * s)


def muka(x, z, off=0.0):
    r2 = 1 - (z / HZ) ** 2 - (x / (HA * _lebar(z))) ** 2
    return HC + V(x, -HB * _dalam(z) * math.sqrt(max(r2, 0.0)) - off, z)


def tempel(cx, cz, rx, rz, off, klip=None, n=28, m=6):
    """Decal elips yang menempel mengikuti permukaan wajah."""
    v, f = [], []
    for i in range(m + 1):
        for j in range(n):
            t = TAU * j / n
            k = max(i / m, 0.02)
            x, z = cx + rx * k * math.cos(t), cz + rz * k * math.sin(t)
            if klip:
                x, z = klip(x, z)
            v.append(muka(x, z, off))
    for i in range(m):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            f.append([a, a + n, b + n, b])
    f.append(list(range(n)))
    return np.array(v), f


def jalur_muka(xz, rad, off, pipih=1.0):
    p = spline([V(x, z, 0) for x, z in xz], 16)
    return tabung([muka(q[0], q[1], off) for q in p], rad, n=20, sisi=8, pipih=pipih)


# ---------------------------------------------------------------- torso
PROFIL = np.array([  # z, setengah lebar, setengah tebal
    (0.650, 0.093, 0.068), (0.740, 0.090, 0.066), (0.840, 0.101, 0.076), (0.920, 0.118, 0.074),
    (0.958, 0.125, 0.064), (0.988, 0.098, 0.053), (1.012, 0.048, 0.043), (1.022, 0.036, 0.037)])
EKS = 2.4


def ab(z):
    return (np.interp(z, PROFIL[:, 0], PROFIL[:, 1]), np.interp(z, PROFIL[:, 0], PROFIL[:, 2]))


def titik_torso(phi, z, off=0.0):
    a, b = ab(z)
    s, c = math.sin(phi), math.cos(phi)
    k = 2 / EKS
    return V((a + off) * math.copysign(abs(s) ** k, s), -(b + off) * math.copysign(abs(c) ** k, c), z)


def depan(x, z, off=0.0):
    a, b = ab(z)
    u = min(abs(x) / (a + off), 0.995)
    return V(x, -(b + off) * (1 - u ** EKS) ** (1 / EKS), z)


def phi_x(x, z, off):
    a, _ = ab(z)
    return math.asin(min(x / (a + off), 0.95) ** (EKS / 2))


def panel(sudut, off, tebal, m=18, n=10):
    """Lembar menempel depan torso dari 4 sudut (x,z) berurutan keliling."""
    p = [V(x, z) for x, z in sudut]
    grid = []
    for u in np.linspace(0, 1, m):
        kiri, kanan = p[0] + (p[3] - p[0]) * u, p[1] + (p[2] - p[1]) * u
        grid.append([depan(*(kiri + (kanan - kiri) * w), off) for w in np.linspace(0, 1, n)])
    return lembar(grid, V(0, -tebal, 0))


# ---------------------------------------------------------------- bagian tubuh
def tangan(d, n_telapak, sisi_jempol):
    """Tangan relatif pergelangan. d=arah jari, n=arah telapak, t=arah jempol."""
    d = nrm(V(*d))
    n = nrm(V(*n_telapak) - d * np.dot(V(*n_telapak), d))
    t = np.cross(d, n)
    if np.dot(t, V(*sisi_jempol)) < 0:
        t = -t
    P = lambda s, u, w=0.0: d * s + t * u + n * w
    bag = []
    rings = []
    for s, lebar, tebal in [(-0.008, .017, .012), (0.012, .022, .012), (0.034, .028, .011),
                            (0.052, .029, .0095), (0.062, .026, .007)]:
        rings.append([P(s, lebar * math.cos(a), tebal * math.sin(a))
                      for a in np.linspace(0, TAU, 18, endpoint=False)])
    bag.append(loft(rings))
    for u, pj, sb in [(0.0215, 0.046, 0.10), (0.0072, 0.056, 0.03), (-0.0072, 0.052, -0.04), (-0.0212, 0.040, -0.13)]:
        a = P(0.054, u)
        b = P(0.054 + pj * 0.55, u + pj * sb * 0.55, 0.003)
        c = P(0.054 + pj, u + pj * sb, 0.011)
        bag.append(tabung([a, b, c], [0.0069, 0.0062, 0.0052], n=10, sisi=10))
    bag.append(tabung([P(0.012, 0.017, 0.002), P(0.033, 0.038, 0.007), P(0.055, 0.046, 0.013)],
                      [0.0105, 0.0078, 0.0058], n=10, sisi=10))
    return gabung(*bag)


def sepatu(x):
    rings = []
    for y, w, h in [(0.046, .016, .034), (0.036, .027, .055), (0.005, .030, .060), (-0.025, .031, .043),
                    (-0.060, .034, .038), (-0.085, .030, .032), (-0.098, .017, .022)]:
        ring = []
        for a in np.linspace(0, TAU, 20, endpoint=False):
            c, s = math.cos(a), math.sin(a)
            ring.append(V(x + w * math.copysign(abs(c) ** 0.7, c), y,
                          max(0.0, h / 2 + h / 2 * math.copysign(abs(s) ** 0.6, s))))
        rings.append(ring)
    return loft(rings)


def kepang(titik, seg=15):
    p = spline(titik, 200)
    jarak = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    bag = []
    pj = jarak[-1] / seg
    for i in range(seg):
        s = (i + 0.5) * pj
        c = V(*[np.interp(s, jarak, p[:, k]) for k in range(3)])
        c2 = V(*[np.interp(min(s + 0.01, jarak[-1]), jarak, p[:, k]) for k in range(3)])
        c1 = V(*[np.interp(s - 0.01, jarak, p[:, k]) for k in range(3)])
        ez = nrm(c2 - c1)
        ex = nrm(V(1, 0, 0) - ez * ez[0])
        ey = np.cross(ez, ex)
        sg = 1 if i % 2 else -1
        miring = nrm(ez + ex * 0.75 * sg)
        ex2 = nrm(np.cross(ey, miring))
        r = 0.0195 * (1 - 0.32 * i / seg)
        bag.append(elips(c + ex * sg * r * 0.33, (r * 0.82, r * 0.82, pj * 0.92),
                         np.column_stack([ex2, ey, miring]), nu=10, nv=12))
    return gabung(*bag), p[-1]


def pita(c, lebar, tinggi):
    """Pita kupu-kupu menghadap -Y."""
    c = V(*c)
    bag = []
    for s in (-1, 1):
        loop = [c, c + V(s * lebar * .55, -.002, tinggi * .75), c + V(s * lebar, 0, tinggi * .25),
                c + V(s * lebar * .85, -.002, -tinggi * .5), c]
        bag.append(tabung(loop, [.006, .0095, .011, .0095, .006], n=26, sisi=10, pipih=0.55, acuan=(0, 0, 1)))
        bag.append(elips(c + V(s * lebar * .48, .002, tinggi * .06), (lebar * .42, .004, tinggi * .36)))
        bag.append(tabung([c, c + V(s * lebar * .35, -.004, -tinggi * .8), c + V(s * lebar * .55, -.002, -tinggi * 1.5)],
                          [.006, .009, .010], n=10, sisi=8, pipih=0.35))
    bag.append(elips(c + V(0, -.005, 0), (lebar * .22, .010, tinggi * .28)))
    return gabung(*bag)


# ---------------------------------------------------------------- utama
def buat_anak_sekolah(lokasi=(0, 0, 0), rotasi_z=0.0, skala=1.0):
    kol = bpy.data.collections.get(KOL) or bpy.data.collections.new(KOL)
    if KOL not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(kol)
    semua = []

    kulit = _mat("kulit", (178, 118, 82), 0.07)
    kulit_muka = _mat("kulit_muka", (178, 118, 82), 0.07, rona=(190, 82, 72))
    rambut = _mat("rambut", (30, 22, 22), 0.35, 0.82)
    kuning = _mat("kuning", (243, 190, 32), 0.12)
    putih = _mat("putih", (236, 233, 224), 0.06)
    merah = _mat("merah", (174, 36, 36), 0.14)
    merah_tua = _mat("merah_tua", (132, 26, 30), 0.14)
    sage = _mat("sage", (136, 160, 122), 0.15)
    hitam = _mat("sepatu", (30, 28, 30), 0.2, 0.75)
    bibir = _mat("bibir", (156, 76, 70), 0.06)
    garis = _mat("garis_mata", (42, 24, 20), 0.1)
    sklera = _mat("sklera", (232, 226, 218), 0.02, 0.6, emisi=0.12)
    iris = _mat("iris", (82, 45, 25), 0.25, 0.5, emisi=0.08)
    pupil = _mat("pupil", (20, 11, 9), 0.0, 0.5)
    kilau = _mat("kilau", (255, 255, 255), 0.0, 0.3, emisi=0.9)
    air = _mat("airmata", (214, 228, 236), 0.02, 0.2, emisi=0.25)
    kancing = _mat("kancing", (92, 70, 48), 0.1)
    ol = _mat_outline()

    root = bpy.data.objects.new("ANAK_root", None)
    root.empty_display_size = 0.2
    kol.objects.link(root)
    semua.append(root)

    def obj(nama, geo, mat, induk=root, tebal=0.0022, asal=(0, 0, 0), halus=True):
        v, f = geo
        me = bpy.data.meshes.new("ANAK_" + nama)
        me.from_pydata([tuple(map(float, p)) for p in v], [], f)
        me.update()
        me.materials.append(mat)
        if halus:
            me.shade_smooth()
        o = bpy.data.objects.new("ANAK_" + nama, me)
        kol.objects.link(o)
        o.parent = induk
        o.location = tuple(map(float, asal))
        if tebal:
            me.materials.append(ol)
            md = o.modifiers.new("outline", "SOLIDIFY")
            md.thickness = tebal
            md.offset = 1.0
            md.use_flip_normals = True
            md.use_rim = False
            md.material_offset = 1
            md.use_quality_normals = True
        semua.append(o)
        return o

    # ---------- kepala
    leher_pivot = V(0, -0.020, 1.030)
    miring = math.radians(-14)  # dagu terangkat: menatap ke atas
    cm, sm = math.cos(miring), math.sin(miring)

    def dunia(p):  # koordinat kepala -> koordinat karakter
        return leher_pivot + V(p[0], p[1] * cm - p[2] * sm, p[1] * sm + p[2] * cm)

    zs = [HZ * math.sin(u) for u in np.linspace(-math.pi / 2 + .09, math.pi / 2 - .05, 48)]
    kep = loft([[titik_kepala(t, z) for t in np.linspace(0, TAU, 64, endpoint=False)] for z in zs])
    kepala = obj("kepala", kep, kulit_muka, asal=leher_pivot, tebal=0.002)
    kepala.rotation_euler = (miring, 0, 0)

    rona = []
    for p in kep[0]:
        x, z = p[0], p[2] - HC[2]
        w = 0.0
        if p[1] < HC[1]:
            w = 0.55 * math.exp(-(((abs(x) - 0.049) / 0.017) ** 2 + ((z + 0.040) / 0.013) ** 2))
        rona += [w, w, w, 1.0]
    at = kepala.data.color_attributes.new(name="rona", type="FLOAT_COLOR", domain="POINT")
    at.data.foreach_set("color", rona)

    def kp(nama, geo, mat, tebal=0.0):
        return obj(nama, geo, mat, induk=kepala, tebal=tebal)

    for s, nm in ((-1, "kanan"), (1, "kiri")):
        ex, ez = s * 0.0335, -0.010
        rx, rz = 0.0205, 0.0140

        def klip(x, z, ex=ex, ez=ez, rx=rx, rz=rz):  # jaga iris di dalam bukaan mata
            u = max(-0.999, min(0.999, (x - ex) / rx))
            h = rz * math.sqrt(1 - u * u)
            return x, max(ez - h, min(ez + h, z))

        kp("sklera_" + nm, tempel(ex, ez, rx, rz, 0.0008), sklera)
        ix, iz = ex - s * 0.0015, ez + 0.0030
        kp("iris_" + nm, tempel(ix, iz, 0.0122, 0.0128, 0.0015, klip), iris)
        kp("pupil_" + nm, tempel(ix, iz + 0.0008, 0.0064, 0.0070, 0.0022, klip), pupil)
        kp("kilau_" + nm, gabung(tempel(ix - 0.0042, iz + 0.0042, 0.0034, 0.0036, 0.0031, n=14, m=3),
                                 tempel(ix + 0.0045, iz - 0.0048, 0.0018, 0.0018, 0.0031, n=12, m=2)), kilau)
        atas = [(ex + rx * 1.06 * math.cos(a), ez + rz * 1.02 * math.sin(a))
                for a in np.linspace(math.pi * 0.98, 0.02, 7)]
        kp("kelopak_" + nm, jalur_muka(atas, [.0008, .0022, .0022, .0009], 0.0028), garis)
        bawah = [(ex + rx * .92 * math.cos(a), ez + rz * .98 * math.sin(a))
                 for a in np.linspace(math.pi * 1.15, math.pi * 1.85, 5)]
        kp("air_" + nm, jalur_muka(bawah, [.0004, .0013, .0004], 0.0026), air)
        lipat = [(ex - rx * .85, ez + rz * .95), (ex, ez + rz * 1.42), (ex + rx * .85, ez + rz * .95)]
        kp("lipatan_" + nm, jalur_muka(lipat, [.0003, .0007, .0003], 0.0006), bibir)
        alis = [(s * 0.014, 0.0285), (s * 0.028, 0.0255), (s * 0.042, 0.0200), (s * 0.055, 0.0130)]
        kp("alis_" + nm, jalur_muka(alis, [.0024, .0025, .0019, .0007], 0.0016, 0.6), rambut)
        kp("telinga_" + nm, elips(HC + V(s * 0.083, 0.012, -0.015), (0.010, 0.014, 0.022)), kulit, 0.0015)

    hidung = gabung(elips(muka(0, -0.034, -0.001), (0.0085, 0.0085, 0.0070)),
                    elips(muka(0, -0.022, -0.003), (0.0045, 0.0065, 0.0160)))
    kp("hidung", hidung, kulit)
    for s in (-1, 1):
        kp("lubang_hidung_%s" % ("kanan" if s < 0 else "kiri"),
           tempel(s * 0.0045, -0.0405, 0.0020, 0.0009, 0.0035, n=10, m=2), bibir)
    kp("mulut", jalur_muka([(-0.0150, -0.0660), (-0.007, -0.0610), (0, -0.0600), (0.007, -0.0610), (0.0150, -0.0660)],
                           [.0007, .0018, .0018, .0018, .0007], 0.0012), bibir)
    kp("bibir_bawah", tempel(0, -0.0655, 0.0085, 0.0028, 0.0007), bibir)

    # ---------- rambut
    def batas(phi):  # garis rambut: dahi -> pelipis -> tengkuk
        d = abs(math.atan2(math.sin(phi), math.cos(phi)))
        return float(np.interp(d, [0, 0.25, 0.65, 1.0, 1.35, 1.9, math.pi],
                               [.074, .066, .046, .012, -.030, -.070, -.082]))

    N, M = 72, 22
    luar, dalam = [], []
    for i in range(M):
        u = i / (M - 1)
        rl, rd = [], []
        for t in np.linspace(0, TAU, N, endpoint=False):
            z = batas(t) + (HZ * 0.999 - batas(t)) * math.sin(u * math.pi / 2)
            belah = 0.028 * math.exp(-(math.sin(t) / 0.07) ** 2) if math.cos(t) > -0.3 else 0.0
            helai = 0.008 * math.sin(t * 34 + u * 3)
            s = 1.028 + 0.062 * min(1.0, u * 3) + helai * min(1.0, u * 3) - belah * u
            rl.append(titik_kepala(t, z, s))
            rd.append(titik_kepala(t, z, 0.985))
        luar.append(rl)
        dalam.append(rd)
    kp("rambut", loft(dalam[::-1] + luar, tutup=False), rambut, 0.0022)

    poni = []
    for s in (-1, 1):
        for k, (x1, z1, x2, z2) in enumerate([(.012, .060, .016, .038), (.022, .062, .034, .037),
                                               (.032, .058, .050, .029), (.042, .050, .064, .008)]):
            a = muka(s * 0.004, 0.084, 0.007)
            b = muka(s * x1, z1, 0.006)
            c = muka(s * x2, z2, 0.004)
            poni.append(tabung([a, b, c], [.0030, .0028 - k * .0002, .0004], n=14, sisi=8, pipih=0.55))
    kp("poni", gabung(*poni), rambut, 0.0009)

    # ---------- kepang + pita
    for s, nm in ((-1, "kanan"), (1, "kiri")):
        pangkal = dunia(HC + V(s * 0.079, 0.012, -0.052))
        jalur = [pangkal, V(s * 0.093, -0.036, 1.020), V(s * 0.073, -0.092, 0.950),
                 V(s * 0.062, -0.110, 0.870), V(s * 0.066, -0.102, 0.780), V(s * 0.070, -0.102, 0.700)]
        geo, ujung = kepang(jalur)
        obj("kepang_" + nm, geo, rambut, tebal=0.0018)
        obj("pita_" + nm, pita(pangkal + V(s * 0.012, -0.030, -0.004), 0.040, 0.030), kuning, tebal=0.0017)
        obj("ikat_" + nm, pita(ujung + V(0, -0.012, -0.002), 0.019, 0.015), kuning, tebal=0.0012)
        jumbai = [tabung([ujung, ujung + V(dx, 0, -.025), ujung + V(dx * 2.2, .002, -.052)],
                         [.007, .006, .0006], n=10, sisi=8) for dx in (-.005, 0, .005)]
        obj("jumbai_" + nm, gabung(*jumbai), rambut, tebal=0.0009)

    # ---------- leher & badan
    obj("leher", tabung([(0, -0.006, 0.985), (0, -0.014, 1.030), (0, -0.018, 1.075)],
                        [.033, .030, .031], bulat=False), kulit, tebal=0.0016)
    zt = np.linspace(0.650, 1.022, 34)
    obj("kemeja", loft([[titik_torso(t, z) for t in np.linspace(0, TAU, 56, endpoint=False)] for z in zt]), putih)

    def buka(z):  # setengah lebar bukaan cardigan
        return float(np.interp(z, [0.64, 0.75, 0.86, 0.94, 0.99, 1.005], [.030, .022, .026, .040, .042, .038]))

    zc = np.linspace(0.645, 1.000, 36)
    g_luar = []
    for z in zc:
        off = float(np.interp(z, [0.645, 0.700, 0.750], [0.019, 0.015, 0.009]))  # ujung bawah melebar di atas rok
        p0 = phi_x(buka(z), z, off)
        g_luar.append([titik_torso(t, z, off) for t in np.linspace(p0, TAU - p0, 60)])
    g_luar = np.array(g_luar)
    ke_dalam = np.zeros_like(g_luar)
    ke_dalam[..., :2] = -g_luar[..., :2] / np.linalg.norm(g_luar[..., :2], axis=2, keepdims=True) * 0.006
    obj("cardigan", lembar(g_luar, ke_dalam), sage)

    for s, nm in ((-1, "kanan"), (1, "kiri")):
        lis = [depan(s * (buka(z) + 0.006), z, 0.011) for z in np.linspace(0.700, 0.975, 10)]
        obj("lis_" + nm, tabung(lis, [.0045], n=36, sisi=10, pipih=0.6), sage, tebal=0.0014)
    for i, z in enumerate((0.685, 0.735, 0.785)):
        obj("kancing_%d" % i, elips(depan(-(buka(z) + 0.007), z, 0.015), (.0065, .003, .0065)),
            kancing, tebal=0.001)

    obj("dasi_simpul", panel([(-.013, .985), (.013, .985), (.008, .958), (-.008, .958)], 0.005, 0.007, 6, 6),
        merah_tua, tebal=0.0014)
    obj("dasi", gabung(panel([(-.008, .960), (.008, .960), (.018, .780), (-.018, .780)], 0.003, 0.003, 24, 7),
                       panel([(-.018, .780), (.018, .780), (.001, .752), (-.001, .752)], 0.003, 0.003, 5, 7)),
        merah, tebal=0.0014)
    for s, nm in ((-1, "kanan"), (1, "kiri")):
        kerah = [(s * .004, 1.012), (s * .044, 1.008), (s * .072, .950), (s * .018, .962)]
        obj("kerah_" + nm, panel(kerah, 0.0125, 0.004, 14, 10), putih, tebal=0.0015)
        blk = [titik_torso(t * s, 1.008, 0.011) for t in np.linspace(1.30, math.pi, 14)]
        obj("kerah_belakang_" + nm, tabung(blk, [.004, .007, .007], n=20, sisi=8, pipih=0.6), putih, tebal=0.0012)

    # ---------- rok
    def rok_ring(z, a, b, lipit, geser=0.0):
        out = []
        for t in np.linspace(0, TAU, 112, endpoint=False):
            k = 1 + lipit * math.sin(t * 16)
            out.append(V((a * k - geser) * math.sin(t), -(b * k - geser) * math.cos(t), z))
        return out

    prof = [(0.690, .093, .070, .000), (0.620, .110, .083, .015), (0.520, .127, .095, .045),
            (0.430, .142, .105, .065), (0.372, .150, .112, .075)]
    rl = [rok_ring(*p) for p in prof]
    rd = [rok_ring(*p, geser=0.006) for p in prof]
    obj("rok", loft(rl[::-1] + rd, tutup=False), merah)
    obj("ban_rok", loft([rok_ring(z, .098, .074, 0) for z in (0.668, 0.694)]), merah_tua, tebal=0.0015)

    # ---------- kaki
    for s, nm in ((-1, "kanan"), (1, "kiri")):
        x = s * 0.052
        obj("kaki_" + nm, tabung([(x * .95, 0, .640), (x, 0, .500), (x, -.006, .355), (x, .006, .265), (x, 0, .070)],
                                 [.046, .040, .030, .034, .021], n=40), kulit, tebal=0.0018)
        obj("kaos_kaki_" + nm, tabung([(x, .004, .225), (x, .006, .170), (x, 0, .055)],
                                      [.0345, .030, .025], bulat=False), putih, tebal=0.0018)
        obj("lipatan_kaos_" + nm, tabung([(x, .004, .212), (x, .004, .232)], [.037, .037], n=6, bulat=False),
            putih, tebal=0.0012)
        obj("sepatu_" + nm, sepatu(x), hitam, tebal=0.002)
        obj("tali_sepatu_" + nm, tabung([(x - .028, -.022, .032), (x - .018, -.024, .056), (x, -.025, .064),
                                         (x + .018, -.024, .056), (x + .028, -.022, .032)],
                                        [.0055], sisi=8, pipih=0.5), hitam, tebal=0.001)

    # ---------- lengan & tangan
    lengan = {
        "kanan": [V(-.108, 0, .952), V(-.150, -.012, .905), V(-.178, -.055, .815), V(-.190, -.130, .770),
                  V(-.198, -.200, .732)],
        "kiri": [V(.108, 0, .952), V(.148, .002, .908), V(.166, .010, .800), V(.176, .004, .720),
                 V(.182, -.004, .645)],
    }
    tangan_kanan = None
    for nm, p in lengan.items():
        obj("lengan_" + nm, tabung(p, [.037, .034, .027, .025, .022], n=36), sage)
        arah = nrm(p[-1] - p[-2])
        pergelangan = p[-1] + arah * 0.030
        obj("manset_" + nm, tabung([p[-1] - arah * .012, p[-1] + arah * .012], [.0245, .0235], n=6, bulat=False),
            sage, tebal=0.0014)
        obj("manset_kemeja_" + nm, tabung([p[-1] + arah * .008, p[-1] + arah * .021], [.0200, .0195], n=6,
                                          bulat=False), putih, tebal=0.0012)
        obj("pergelangan_" + nm, tabung([p[-1], pergelangan], [.0165, .0160], n=6, bulat=False),
            kulit, tebal=0.0012)
        if nm == "kanan":
            geo = tangan((-.08, -.86, -.50), (.35, -.35, .87), (-1, 0, 0))
            tangan_kanan = obj("tangan_kanan", geo, kulit, asal=pergelangan, tebal=0.0011)
        else:
            geo = tangan((.04, -.08, -1), (-1, 0, 0), (0, -1, 0))
            obj("tangan_kiri", geo, kulit, asal=pergelangan, tebal=0.0011)

    # ---------- tas punggung
    obj("tas", elips((0, 0.128, 0.825), (0.105, 0.060, 0.140), eks=0.55, nu=24, nv=36), merah)
    obj("tas_saku", elips((0, 0.187, 0.780), (0.075, 0.022, 0.065), eks=0.6, nu=18, nv=28), merah_tua)
    for s, nm in ((-1, "kanan"), (1, "kiri")):
        x = s * 0.096
        jalur = [V(x * .8, .085, .945), V(x * .95, .045, 1.000), V(x, -.010, 1.004),
                 depan(x, .968, .019), depan(x, .900, .018), depan(x, .820, .017),
                 depan(s * .100, .755, .014), V(s * .112, .020, .715), V(s * .085, .085, .720)]
        obj("tali_tas_" + nm, tabung(jalur, [.0135], n=60, sisi=10, pipih=0.3, acuan=(1, 0, 0)), merah,
            tebal=0.0015)

    root.location = tuple(lokasi)
    root.rotation_euler = (0, 0, rotasi_z)
    root.scale = (skala, skala, skala)
    bpy.context.view_layer.update()
    return {"root": root, "tangan_kanan": tangan_kanan, "kepala": kepala, "semua": semua}


# ---------------------------------------------------------------- uji render (opsional)
def _render(path):
    from mathutils import Vector
    sc = bpy.context.scene
    cam = bpy.data.objects.new("UJI_kamera", bpy.data.cameras.new("UJI_kamera"))
    sc.collection.objects.link(cam)
    cam.location = (-0.45, -2.15, 1.85)
    cam.rotation_euler = (Vector((0, 0, 0.64)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 58
    sc.camera = cam
    for nama, e, rot in (("UJI_matahari", 2.6, (50, 0, -30)), ("UJI_isi", 0.9, (70, 0, 55))):
        lampu = bpy.data.objects.new(nama, bpy.data.lights.new(nama, "SUN"))
        lampu.data.energy = e
        lampu.rotation_euler = [math.radians(a) for a in rot]
        sc.collection.objects.link(lampu)
    w = sc.world or bpy.data.worlds.new("UJI_world")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.55, 0.55, 0.58, 1)
    bg.inputs["Strength"].default_value = 0.7
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 48
    sc.cycles.transparent_max_bounces = 32
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.filepath = bpy.path.abspath("//" + path) if bpy.data.filepath else path
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    for o in list(bpy.data.objects):  # bersihkan kubus/kamera/lampu bawaan
        if o.name in ("Cube", "Camera", "Light"):
            bpy.data.objects.remove(o, do_unlink=True)
    buat_anak_sekolah()
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--render" in argv:
        _render(argv[argv.index("--render") + 1])
