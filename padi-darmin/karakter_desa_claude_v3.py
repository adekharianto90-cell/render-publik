# karakter_desa.py v3 - warga Desa Sei Rotan (kartun 3D, kepala proporsi manusia)
# Satuan meter, karakter menghadap -Y, root di tanah (z=0). Sisi "L" = kiri karakter (+X).
import bpy, bmesh, math, random, wave, array, zlib
from mathutils import Vector, Matrix, Euler

PI = math.pi
rad = math.radians

# ============================================================ helper geometri
def _koleksi():
    kol = bpy.data.collections.get("KarakterDesa")
    if kol is None:
        kol = bpy.data.collections.new("KarakterDesa")
        bpy.context.scene.collection.children.link(kol)
    return kol


def _mat(warna, kasar=0.85, glow=0.0):
    nama = "KD3_%02x%02x%02x_%d" % (tuple(int(max(0, min(1, c)) * 255) for c in warna[:3]) + (int(glow * 100),))
    m = bpy.data.materials.get(nama)
    if m is None:
        m = bpy.data.materials.new(nama)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*warna[:3], 1)
        b.inputs["Roughness"].default_value = kasar
        if glow:
            masuk = b.inputs.get("Emission Color") or b.inputs.get("Emission")
            masuk.default_value = (*warna[:3], 1)
            b.inputs["Emission Strength"].default_value = glow
        m.diffuse_color = (*warna[:3], 1)
    return m


def _linier(hexa):
    """Warna sRGB (#RRGGBB) ke linier."""
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


KULIT = {"sawo_terang": "#C8936F", "sawo": "#B9805C", "sawo_matang": "#A86F4C",
         "cokelat_muda": "#996341", "cokelat": "#885638"}


def _warna_kulit(nilai, nama):
    """nilai: None (dipilih tetap menurut nama), nama palet, '#RRGGBB', atau RGB linier."""
    if nilai is None:
        nilai = list(KULIT)[zlib.crc32(nama.encode("utf-8")) % len(KULIT)]
    if isinstance(nilai, str):
        return _linier(KULIT.get(nilai, nilai))
    return tuple(nilai)


def _mat_outline():
    """Hitam HANYA untuk sinar kamera yang mengenai sisi depan cangkang. Sinar lain
    (bayangan, pantulan cahaya) menembus, jadi badan tidak gelap di Cycles."""
    m = bpy.data.materials.get("KD3_outline")
    if m:
        return m
    m = bpy.data.materials.new("KD3_outline")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    keluar = nt.nodes.new("ShaderNodeOutputMaterial")
    campur = nt.nodes.new("ShaderNodeMixShader")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sinar = nt.nodes.new("ShaderNodeLightPath")
    depan = nt.nodes.new("ShaderNodeMath")
    depan.operation = "SUBTRACT"
    depan.inputs[0].default_value = 1.0
    nt.links.new(geo.outputs["Backfacing"], depan.inputs[1])
    faktor = nt.nodes.new("ShaderNodeMath")
    faktor.operation = "MULTIPLY"
    nt.links.new(depan.outputs[0], faktor.inputs[0])
    nt.links.new(sinar.outputs["Is Camera Ray"], faktor.inputs[1])
    bening = nt.nodes.new("ShaderNodeBsdfTransparent")
    hitam = nt.nodes.new("ShaderNodeEmission")
    hitam.inputs["Color"].default_value = (0.012, 0.006, 0.004, 1)
    nt.links.new(faktor.outputs[0], campur.inputs[0])
    nt.links.new(bening.outputs[0], campur.inputs[1])    # faktor 0
    nt.links.new(hitam.outputs[0], campur.inputs[2])     # faktor 1
    nt.links.new(campur.outputs[0], keluar.inputs["Surface"])
    m.use_backface_culling = True
    m.diffuse_color = (0, 0, 0, 1)
    return m


class G:
    """Helper geometri. Semua lokasi relatif terhadap parent."""

    @staticmethod
    def mesh(nama, verts, faces, mats, parent=None, lokasi=(0, 0, 0), idx=None, outline=0.0016):
        me = bpy.data.meshes.new(nama)
        me.from_pydata([tuple(v) for v in verts], [], faces)
        mats = mats if isinstance(mats, (list, tuple)) else [mats]
        for m in mats:
            me.materials.append(m)
        if idx:
            for p, i in zip(me.polygons, idx):
                p.material_index = i
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        ob = bpy.data.objects.new(nama, me)
        _koleksi().objects.link(ob)
        ob.parent = parent
        ob.location = lokasi
        if outline:
            G.outline_of(ob, outline)
        return ob

    @staticmethod
    def outline_of(ob, tebal=0.0016):
        ob.data.materials.append(_mat_outline())
        mod = ob.modifiers.new("outline", "SOLIDIFY")
        mod.thickness = tebal
        mod.offset = 1
        mod.use_flip_normals = True
        mod.material_offset = len(ob.data.materials) - 1
        mod.material_offset_rim = mod.material_offset
        mod.use_rim = False
        return ob

    @staticmethod
    def loft(nama, rings, mat, parent=None, tutup=True, **kw):
        n = len(rings[0])
        verts = [v for r in rings for v in r]
        faces = []
        for i in range(len(rings) - 1):
            for j in range(n):
                a, b = i * n + j, i * n + (j + 1) % n
                faces.append((a, b, b + n, a + n))
        if tutup:
            faces.append(tuple(range(n - 1, -1, -1)))
            faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
        return G.mesh(nama, verts, faces, mat, parent, **kw)

    @staticmethod
    def kapsul(nama, p0, p1, r0, r1, mat, parent=None, n=14, **kw):
        p0, p1 = Vector(p0), Vector(p1)
        d = (p1 - p0).normalized()
        bantu = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
        u = d.cross(bantu).normalized()
        v = d.cross(u)
        prof = [(p0 - d * (r0 * math.cos(a)), r0 * math.sin(a)) for a in (rad(18), rad(45), rad(70), rad(90))]
        prof += [(p1 + d * (r1 * math.cos(a)), r1 * math.sin(a)) for a in (rad(90), rad(70), rad(45), rad(18))]
        rings = [[c + u * (r * math.cos(2 * PI * j / n)) + v * (r * math.sin(2 * PI * j / n))
                  for j in range(n)] for c, r in prof]
        return G.loft(nama, rings, mat, parent, **kw)

    @staticmethod
    def bola(nama, pusat, radius, mat, parent=None, n=16, **kw):
        rx, ry, rz = radius
        rings = []
        for i in range(1, 10):
            a = -PI / 2 + PI * i / 10
            rings.append([Vector((rx * math.cos(a) * math.cos(2 * PI * j / n),
                                  ry * math.cos(a) * math.sin(2 * PI * j / n),
                                  rz * math.sin(a))) for j in range(n)])
        return G.loft(nama, rings, mat, parent, lokasi=pusat, **kw)

    @staticmethod
    def tube(nama, titik, radius, mat, parent=None, outline=0.0, **kw):
        obs = [G.kapsul("%s_%d" % (nama, i), a, b, radius, radius, mat, parent, n=8, outline=outline)
               for i, (a, b) in enumerate(zip(titik[:-1], titik[1:]))]
        return obs

    @staticmethod
    def box(nama, ukuran, lokasi, mat, parent=None, **kw):
        x, y, z = (s / 2 for s in ukuran)
        v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        ob = G.mesh(nama, v, f, mat, parent, lokasi, **kw)
        for p in ob.data.polygons:
            p.use_smooth = False
        return ob

    @staticmethod
    def cyl(nama, radius, tinggi, lokasi, mat, parent=None, rot=(0, 0, 0), n=20, **kw):
        rings = [[Vector((radius * math.cos(2 * PI * j / n), radius * math.sin(2 * PI * j / n), z))
                  for j in range(n)] for z in (-tinggi / 2, tinggi / 2)]
        ob = G.loft(nama, rings, mat, parent, lokasi=lokasi, **kw)
        ob.rotation_euler = rot
        return ob


tube = G.tube


def _sendi(nama, parent, lokasi=(0, 0, 0)):
    e = bpy.data.objects.new(nama, None)
    e.empty_display_size = 0.02
    _koleksi().objects.link(e)
    e.parent = parent
    e.location = lokasi
    e.rotation_mode = "XYZ"
    return e


def _oval(z, rx, ry, cy=0.0, n=40, pangkat=1.0):
    ring = []
    for j in range(n):
        a = 2 * PI * j / n
        c, s = math.cos(a), math.sin(a)
        ring.append(Vector((rx * math.copysign(abs(c) ** pangkat, c),
                            cy + ry * math.copysign(abs(s) ** pangkat, s), z)))
    return ring


# ============================================================ kepala & wajah
MULUT = {  # lebar, tinggi, angkat_sudut (satuan sudut pada bola kepala)
    "netral": (0.27, 0.018, 0.000),
    "senyum": (0.34, 0.026, 0.085),
    "tawa":   (0.42, 0.240, 0.085),
    "kaget":  (0.17, 0.210, 0.000),
    "sedih":  (0.29, 0.090, -0.085),
    "buka":   (0.24, 0.140, 0.000),
}


def _titik_kepala(d, dim):
    a, b, c = dim
    bawah = max(0.0, -d.z) ** 2
    x = a * d.x * (1 - 0.30 * bawah)                      # rahang meruncing ke dagu
    y = b * d.y * (1 - (0.22 * bawah if d.y > 0 else 0))  # tengkuk
    return Vector((x, y, c * d.z))


def _depan(x, z, dim, maju=0.0):
    """Titik pada permukaan wajah untuk posisi (x, z)."""
    uz = z / dim[2]
    lebar = dim[0] * (1 - 0.30 * max(0.0, -uz) ** 2)
    ux = x / lebar
    uy = -math.sqrt(max(0.05, 1 - ux * ux - uz * uz))
    return Vector((x, dim[1] * uy - maju, z))


def _verts_mulut(dim, bentuk, n=40, k_luar=20):
    lebar, tinggi, angkat = MULUT[bentuk]
    m = Vector((0, -1, -0.55)).normalized()
    ex = Vector((1, 0, 0))
    atas = Vector((0, -0.55, 1)).normalized()
    verts = []
    for k in range(k_luar):
        t = k / k_luar
        for j in range(n):
            f = 2 * PI * j / n
            r0 = 1 / math.sqrt((math.cos(f) / lebar) ** 2 + (math.sin(f) / tinggi) ** 2)
            r = r0 + (PI - r0) * t ** 1.7
            d = m * math.cos(r) + (ex * math.cos(f) + atas * math.sin(f)) * math.sin(r)
            d = (d + atas * (angkat * math.cos(f) ** 2 * math.exp(-7 * t))).normalized()
            verts.append(_titik_kepala(d, dim))
    verts.append(_titik_kepala(-m, dim))  # kutub belakang
    # rongga mulut: kantong tertutup ke dalam, tanpa gigi
    pusat = _titik_kepala(m, dim)
    for dalam, skala in ((0.006, 1.0), (0.018, 0.95), (0.028, 0.65)):
        for j in range(n):
            f = 2 * PI * j / n
            x = lebar * dim[0] * math.cos(f) * skala
            z = (max(tinggi * dim[2], 0.008) * math.sin(f) + angkat * dim[2] * math.cos(f) ** 2 * 0.5) * skala
            verts.append(Vector((pusat.x + x, pusat.y + dalam, pusat.z + z)))
    verts.append(pusat + Vector((0, 0.031, 0)))
    return verts


def _buat_kepala(nama, parent, dim, mat_kulit, n=40, k_luar=20):
    mat_bibir = _mat((0.32, 0.09, 0.07))
    mat_rongga = _mat((0.06, 0.008, 0.008))
    faces, idx = [], []

    def pita(a0, b0, mi):
        for j in range(n):
            j2 = (j + 1) % n
            faces.append((a0 + j, a0 + j2, b0 + j2, b0 + j))
            idx.append(mi)

    for k in range(k_luar - 1):
        pita(k * n, (k + 1) * n, 1 if k == 0 else 0)
    kutub = k_luar * n
    for j in range(n):
        faces.append(((k_luar - 1) * n + j, (k_luar - 1) * n + (j + 1) % n, kutub))
        idx.append(0)
    d0 = kutub + 1
    pita(0, d0, 2)
    pita(d0, d0 + n, 2)
    pita(d0 + n, d0 + 2 * n, 2)
    ujung = d0 + 3 * n
    for j in range(n):
        faces.append((d0 + 2 * n + j, d0 + 2 * n + (j + 1) % n, ujung))
        idx.append(2)
    ob = G.mesh(nama, _verts_mulut(dim, "netral"), faces, [mat_kulit, mat_bibir, mat_rongga],
                parent, idx=idx, outline=0.0018)
    ob.shape_key_add(name="Basis")
    for bentuk in list(MULUT)[1:]:
        kunci = ob.shape_key_add(name=bentuk, from_mix=False)
        for i, v in enumerate(_verts_mulut(dim, bentuk)):
            kunci.data[i].co = v
    return ob


def _wajah(k, dim, kulit, rambut_warna):
    a, b, c = dim
    kp, nm = k.pusat_kepala, k.nama
    putih = _mat((0.86, 0.85, 0.82), 0.35, 0.25)
    iris, gelap = _mat((0.07, 0.025, 0.008), 0.2), _mat((0.006, 0.004, 0.003), 0.2)
    kilau = _mat((1.0, 1.0, 1.0), 0.2, 1.5)
    air = _mat((0.45, 0.75, 1.0), 0.05, 0.7)
    alis_mat = _mat((0.008, 0.005, 0.003), 0.7)
    k.alis, k.air_mata = [], []
    for s in (1, -1):
        e = _depan(s * 0.40 * a, 0.04 * c, dim, -0.0015)
        G.bola(nm + "__mata%d" % s, e, (0.185 * a, 0.0045, 0.088 * c), putih, kp, outline=0.0010)
        G.bola(nm + "__iris%d" % s, e + Vector((0, -0.0040, -0.0003)), (0.100 * a, 0.0022, 0.076 * c),
               iris, kp, outline=0)
        G.bola(nm + "__pupil%d" % s, e + Vector((0, -0.0058, -0.0003)), (0.055 * a, 0.0015, 0.044 * c),
               gelap, kp, outline=0)
        G.bola(nm + "__kilau%d" % s, e + Vector((-0.0022, -0.0072, 0.0030)), (0.0016, 0.0008, 0.0016),
               kilau, kp, outline=0)
        G.tube(nm + "__bulu%d" % s, [e + Vector((x * a, y, z * c)) for x, y, z in
               ((-0.19, 0.000, 0.035), (-0.08, -0.004, 0.090), (0.08, -0.004, 0.090), (0.19, 0.000, 0.035))],
               0.0013, gelap, kp)
        pv = _sendi(nm + "__alis%d" % s, kp, _depan(s * 0.40 * a, 0.215 * c, dim, 0.0035))
        G.tube(nm + "__alisg%d" % s, [(-0.21 * a, 0.003, -0.0025), (-0.07 * a, -0.001, 0.0025),
                                      (0.09 * a, -0.001, 0.0028), (0.21 * a, 0.003, -0.001)],
               0.0036, alis_mat, pv)
        k.alis.append((pv, s, pv.location.copy()))
        G.bola(nm + "__telinga%d" % s, (s * a * 0.99, 0.008, -0.03 * c), (0.010, 0.018, 0.23 * c), kulit, kp)
        # air mata: aliran + tetes, tersembunyi sampai menangis
        aliran = [_depan(s * x * a, z * c, dim, 0.0035) for x, z in
                  ((0.30, -0.05), (0.35, -0.20), (0.42, -0.36), (0.47, -0.50))]
        obs = G.tube(nm + "__aliran%d" % s, aliran, 0.0022, air, kp)
        obs.append(G.bola(nm + "__tetes%d" % s, aliran[-1] + Vector((0, -0.002, -0.006)),
                          (0.0060, 0.0050, 0.0095), air, kp, outline=0.0008))
        for t in obs:
            t.hide_viewport = t.hide_render = True
            k.air_mata.append(t)
    # hidung kecil
    G.kapsul(nm + "__hidung", _depan(0, -0.02 * c, dim, -0.004), _depan(0, -0.19 * c, dim, 0.008),
             0.006, 0.010, kulit, kp, outline=0.001)
    pusat = _titik_kepala(Vector((0, -1, -0.55)).normalized(), dim)
    G.bola(nm + "__lidah", pusat + Vector((0, 0.015, -0.0115)), (0.0155, 0.0095, 0.0060),
           _mat((0.72, 0.13, 0.15), 0.4, 0.25), kp, outline=0)


def _rambut(k, dim, warna, garis=0.48, turun=-0.42):
    n, m = 40, 9
    rings = []
    for i in range(m):
        t = i / m
        ring = []
        for j in range(n):
            th = 2 * PI * j / n                  # 0 = depan
            depan = (1 + math.cos(th)) / 2
            z0 = turun + (garis - turun) * depan ** 1.3
            lat = math.asin(z0) + (PI / 2 - 0.04 - math.asin(z0)) * t
            d = Vector((math.cos(lat) * math.sin(th), -math.cos(lat) * math.cos(th), math.sin(lat)))
            ring.append(_titik_kepala(d, dim) * 1.045)
        rings.append(ring)
    G.loft(k.nama + "__rambut", rings, _mat(warna, 0.6), k.pusat_kepala)


# ============================================================ tangan, kaki
def _tangan(k, sisi, s, pergelangan, u, kulit):
    nm = k.nama + "__" + sisi
    telapak = [(0.000, 0.017, 0.022), (-0.020, 0.016, 0.034), (-0.055, 0.015, 0.039),
               (-0.080, 0.013, 0.038), (-0.092, 0.008, 0.033)]
    G.loft(nm + "_telapak", [_oval(z * u, rx * u, ry * u, n=20, pangkat=0.8) for z, rx, ry in telapak],
           kulit, pergelangan, outline=0.0012)
    jari = []
    for i, (y, panjang) in enumerate(((-0.028, 0.072), (-0.0095, 0.080), (0.0095, 0.075), (0.028, 0.060))):
        induk, pos, ruas = pergelangan, Vector((0, y * u, -0.086 * u)), []
        for r, bagian in enumerate((0.44, 0.31, 0.25)):
            L = panjang * bagian * u
            sd = _sendi("%s_j%d_%d" % (nm, i, r), induk, pos)
            r0, r1 = (0.0090 - 0.0008 * r) * u, (0.0082 - 0.0008 * r) * u
            G.kapsul("%s_jm%d_%d" % (nm, i, r), (0, 0, 0), (0, 0, -L), r0, r1, kulit, sd, n=10, outline=0.0010)
            ruas.append(sd)
            induk, pos = sd, Vector((0, 0, -L))
        jari.append(ruas)
    induk, pos, ruas = pergelangan, Vector((-s * 0.008 * u, -0.028 * u, -0.028 * u)), []
    for r, L in enumerate((0.038 * u, 0.030 * u)):
        sd = _sendi("%s_ibu%d" % (nm, r), induk, pos)
        G.kapsul("%s_ibum%d" % (nm, r), (0, 0, 0), (0, 0, -L), (0.0125 - 0.002 * r) * u,
                 (0.0105 - 0.002 * r) * u, kulit, sd, n=10, outline=0.0010)
        ruas.append(sd)
        induk, pos = sd, Vector((0, 0, -L))
    k.jari[sisi] = (jari, ruas, s)


def genggam(k, sisi="R", kuat="santai"):
    """kuat: 'santai', 'genggam' (membungkus gagang), 'buka'."""
    sudut = {"santai": (12, 20, 15), "genggam": (40, 70, 70), "buka": (0, 3, 3)}[kuat]
    jari, ibu, s = k.jari[sisi]
    for ruas in jari:
        for sd, a in zip(ruas, sudut):
            sd.rotation_euler = (0, s * rad(a), 0)
    dorong = {"santai": (-28, 8, 15), "genggam": (-30, 28, 45), "buka": (-45, -5, 0)}[kuat]
    ibu[0].rotation_euler = (rad(dorong[0]), s * rad(dorong[1]), 0)
    ibu[1].rotation_euler = (0, s * rad(dorong[2]), 0)


def _keranjang(nm, p, g, u):
    """Keranjang anyaman bambu. g = titik genggam; gagang membujur sepanjang Y."""
    bambu, tua = _mat((0.56, 0.33, 0.09), 0.6), _mat((0.27, 0.13, 0.035), 0.6)
    Z_BIBIR, T = -0.135, 0.115

    def titik(th, t, extra=0.0):               # t: 0 = dasar, 1 = bibir
        lebar = 0.72 + 0.28 * t ** 0.6
        return g + Vector(((0.095 * lebar + extra) * math.cos(th), (0.130 * lebar + extra) * math.sin(th),
                           Z_BIBIR - T * (1 - t))) * u

    N, tegak = 96, 20
    for baris in range(9):                     # anyaman mendatar: selang-seling luar-dalam
        t = (baris + 0.5) / 9.5
        ring = [titik(2 * PI * j / N, t, 0.0042 * math.cos(tegak / 2 * 2 * PI * j / N + PI * baris))
                for j in range(N + 1)]
        G.tube(nm + "_anyam%d" % baris, ring, 0.0042 * u, bambu if baris % 2 else tua, p, outline=0.0007)
    for i in range(tegak):                     # bilah tegak
        th = 2 * PI * i / tegak
        G.tube(nm + "_bilah%d" % i, [titik(th, t / 4) for t in range(5)], 0.0040 * u, bambu, p,
               outline=0.0007)
    G.tube(nm + "_bibir", [titik(2 * PI * j / 40, 1.0, 0.002) for j in range(41)], 0.0095 * u, tua, p,
           outline=0.0010)
    G.loft(nm + "_dasar", [[titik(2 * PI * j / 40, t, -0.004) for j in range(40)] for t in (0.0, 0.06)],
           tua, p, outline=0.0008)
    # gagang melengkung; bagian atas lurus tepat di dalam genggaman jari
    lengkung = [(0.130, Z_BIBIR), (0.122, -0.070), (0.096, -0.028), (0.062, -0.006), (0.035, 0.0)]
    jalur = [g + Vector((0, -y, z)) * u for y, z in lengkung] + \
            [g + Vector((0, y, z)) * u for y, z in reversed(lengkung)]
    G.tube(nm + "_gagang", jalur, 0.0115 * u, tua, p, outline=0.0010)

    def isi(label, pos, radius, mat):
        return G.bola(nm + "_" + label, g + Vector(pos) * u, tuple(r * u for r in radius), mat, p,
                      outline=0.0008)

    alas = Z_BIBIR - 0.035
    isi("alas_daun", (0, 0, alas - 0.015), (0.080, 0.110, 0.030), _mat((0.03, 0.14, 0.02)))
    for i, (x, y) in enumerate(((-0.040, -0.070), (0.030, -0.075), (-0.005, -0.045), (0.045, -0.035))):
        isi("sawi%d" % i, (x, y, alas + 0.030), (0.027, 0.034, 0.030),
            _mat((0.06 + 0.03 * (i % 2), 0.32, 0.03), 0.7, 0.05))
    for i, x in enumerate((-0.035, 0.022)):    # ikan
        perak = _mat((0.38, 0.48, 0.55), 0.25, 0.08)
        isi("ikan%d" % i, (x, 0.040, alas + 0.026 + 0.008 * i), (0.020, 0.060, 0.017), perak)
        isi("ekor%d" % i, (x, 0.103, alas + 0.028 + 0.008 * i), (0.004, 0.018, 0.024), perak)
        isi("mataikan%d" % i, (x, 0.000, alas + 0.041 + 0.008 * i), (0.0045,) * 3,
            _mat((0.01, 0.01, 0.01)))
    for i, (x, y) in enumerate(((0.050, 0.010), (0.040, 0.035), (0.055, 0.060))):
        G.kapsul(nm + "_cabai%d" % i, g + Vector((x, y, alas + 0.028)) * u,
                 g + Vector((x - 0.015, y + 0.035, alas + 0.040)) * u, 0.0075 * u, 0.002 * u,
                 _mat((0.65, 0.02, 0.01), 0.35, 0.12), p, outline=0.0007)


def pegang(k, benda, sisi="R"):
    """benda: 'keranjang', 'senter', atau 'hp'."""
    genggam(k, sisi, "genggam")
    s, u = k.jari[sisi][2], k.u_tangan
    p = k.sendi["tangan_" + sisi]
    nm = "%s__%s_%s" % (k.nama, benda, sisi)
    pusat = Vector((-s * 0.026 * u, 0, -0.098 * u))
    sebelum = set(o.name for o in bpy.data.objects)
    hitam = _mat((0.03, 0.03, 0.035), 0.4)
    if benda == "keranjang":
        _keranjang(nm, p, pusat, u)
        k.bawa[sisi] = True
    elif benda == "senter":
        r = 0.014 * u
        G.kapsul(nm + "_batang", pusat + Vector((0, 0.05, 0)) * u, pusat + Vector((0, -0.07, 0)) * u,
                 r, r, hitam, p)
        G.kapsul(nm + "_kepala", pusat + Vector((0, -0.07, 0)) * u, pusat + Vector((0, -0.095, 0)) * u,
                 r * 1.2, r * 1.5, _mat((0.7, 0.7, 0.72), 0.3), p)
    elif benda == "hp":
        G.box(nm, (0.011 * u, 0.135 * u, 0.066 * u), pusat, hitam, p)
    else:
        raise ValueError("benda tidak dikenal: %s" % benda)
    for o in bpy.data.objects:
        if o.name not in sebelum:
            o["kd_karakter"] = k.nama      # ikut terhapus bersama karakternya
    _terapkan(k, _pose_dasar(k))


def _kaki(k, sisi, s, ankle, ankle_h, u, kulit, alas, warna_alas):
    nm = k.nama + "__" + sisi + "_kaki"
    z0 = -ankle_h

    def irisan(y, lebar, t, dasar, n=20):
        return [Vector((lebar * math.cos(2 * PI * j / n), y,
                        dasar + t / 2 + t / 2 * math.sin(2 * PI * j / n))) for j in range(n)]

    bentuk = [(0.062, 0.018, 0.030), (0.048, 0.034, 0.062), (0.010, 0.038, 0.088),
              (-0.050, 0.043, 0.062), (-0.110, 0.050, 0.038), (-0.135, 0.047, 0.030)]
    if alas == "sepatu":
        sol = [irisan(y * u, w * 1.12 * u, 0.022 * u, z0) for y, w in
               ((0.070, 0.025), (0.040, 0.042), (-0.120, 0.055), (-0.185, 0.045), (-0.200, 0.018))]
        G.loft(nm + "_sol", sol, _mat((0.03, 0.02, 0.015)), ankle)
        atas = [irisan(y * u, w * 1.08 * u, t * 1.04 * u, z0 + 0.016 * u) for y, w, t in
                bentuk[:5] + [(-0.160, 0.050, 0.045), (-0.192, 0.030, 0.026)]]
        G.loft(nm + "_sepatu", atas, _mat(warna_alas, 0.5), ankle)
        return
    tebal = 0.018 * u if alas == "sandal" else 0.0
    dasar = z0 + tebal
    G.loft(nm + "_telapak", [irisan(y * u, w * u, t * u, dasar) for y, w, t in bentuk], kulit, ankle)
    # lima jari: jempol di sisi dalam
    for i, (x, r, ujung) in enumerate(((-0.030, 0.0140, -0.180), (-0.008, 0.0100, -0.175),
                                       (0.010, 0.0095, -0.168), (0.027, 0.0090, -0.160),
                                       (0.042, 0.0085, -0.150))):
        px, pz = s * x * u, dasar + r * u
        G.kapsul("%s_jari%d" % (nm, i), (px, -0.128 * u, pz), (px, ujung * u, pz),
                 r * 1.05 * u, r * u, kulit, ankle, n=10, outline=0.0010)
    if alas == "sandal":
        sol = [irisan(y * u, w * u, tebal, z0) for y, w in
               ((0.072, 0.022), (0.050, 0.042), (-0.030, 0.046), (-0.110, 0.060),
                (-0.175, 0.052), (-0.195, 0.020))]
        G.loft(nm + "_sol", sol, _mat(warna_alas), ankle)
        jepit = Vector((-s * 0.019 * u, -0.135 * u, dasar + 0.030 * u))
        for i, x in enumerate((-0.047, 0.047)):
            G.tube("%s_tali%d" % (nm, i),
                   [jepit, (x * 0.6 * u, -0.095 * u, dasar + 0.047 * u), (x * u, -0.065 * u, dasar)],
                   0.0050 * u, _mat((0.05, 0.05, 0.06)), ankle)
        G.tube(nm + "_jepit", [(jepit.x, jepit.y, dasar), jepit], 0.004 * u, _mat((0.05, 0.05, 0.06)), ankle)


# ============================================================ kain
def _hijab(k, dim, mat):
    a, b, c = dim
    n = 48
    rings = []
    for i in range(27):
        z = 1.13 - 2.38 * i / 26                       # dalam satuan c, atas -> leher
        lat = max(-0.99, min(0.99, z / 1.13))
        r = math.sqrt(1 - lat * lat)
        if z < -0.3:
            r = max(r, 0.66)
        rx, ry = a * 1.17 * r + 0.002, b * 1.15 * r + 0.002
        t = (z - (-0.02)) / 0.80                        # oval wajah
        buka = rad(68) * math.sqrt(1 - t * t) if abs(t) < 1 else 0.0
        ring = []
        for j in range(n + 1):
            th = buka + (2 * PI - 2 * buka) * j / n
            ring.append(Vector((rx * math.sin(th), 0.006 - ry * math.cos(th), z * c)))
        rings.append(ring)
    m = n + 1
    verts = [v for r in rings for v in r]
    faces = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j)
             for i in range(len(rings) - 1) for j in range(n)]
    hood = G.mesh(k.nama + "__hijab_kepala", verts, faces, mat, k.pusat_kepala, outline=0)
    bm = bmesh.new()
    bm.from_mesh(hood.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0015)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(hood.data)
    bm.free()
    G.outline_of(hood)
    # bagian dada: jatuh mengikuti bahu, berlipat, ujung melengkung (depan paling panjang)
    H = k.H
    atas = k.z_dagu - k.z_dada + 0.025
    bahu = k.z_bahu - k.z_dada
    profil = [(atas, a * 0.86, b * 0.86), (atas - 0.035, a * 1.12, b * 1.02),
              (bahu + 0.055, k.x_bahu * 0.88, 0.064 * H), (bahu + 0.012, k.x_bahu + 0.040, 0.081 * H),
              (bahu - 0.070, k.x_bahu + 0.052, 0.094 * H)]
    n = 64
    rings = []
    for (z0, x0, y0), (z1, x1, y1) in zip(profil[:-1], profil[1:]):
        for q in range(4):
            t = q / 4
            rings.append(_oval(z0 + (z1 - z0) * t, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, n=n))
    z_awal, x0, y0 = profil[-1]
    for q in range(11):
        t = q / 10
        ring = []
        for j in range(n):
            th = 2 * PI * j / n                       # sin(th) = -1 berarti depan
            muka, blkg = max(0.0, -math.sin(th)), max(0.0, math.sin(th))
            ujung = bahu - 0.085 - 0.150 * muka ** 2 - 0.100 * blkg ** 2
            lipit = 1 + t * (0.040 * math.sin(9 * th + 0.6) + 0.018 * math.sin(17 * th))
            kecil = 1 - 0.10 * t * (muka + blkg)
            ring.append(Vector((x0 * math.cos(th) * lipit * kecil,
                                y0 * math.sin(th) * lipit, z_awal + (ujung - z_awal) * t)))
        rings.append(ring)
    k.kain["dada"] = G.loft(k.nama + "__hijab_dada", rings, mat, k.sendi["dada"], tutup=False)
    k.kain["dada"].shape_key_add(name="Basis")


def _rok(k, mat_rok, mat_motif, bawah):
    """bawah = tinggi ujung rok dari tanah."""
    H = k.H
    atas, dasar = 0.075 * H, bawah - k.z_pinggul
    rings = []
    m = 22
    for i in range(m):
        t = i / (m - 1)
        lebar = 0.088 * H + (0.050 * H) * t ** 0.8
        rings.append(_oval(atas + (dasar - atas) * t, lebar, 0.062 * H + 0.052 * H * t ** 0.8, n=48))
    ob = G.loft(k.nama + "__rok", rings, [mat_rok, mat_motif], k.sendi["pinggul"], tutup=False)
    for p in ob.data.polygons:
        if p.index % 5 == 0 and (p.index // 48) % 2 == 0:
            p.material_index = 1
    ob.shape_key_add(name="Basis")
    k.kain["rok"] = ob


def _jarak_seg(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.dot(ab), 1e-9)))
    return (p - a - ab * t).length


def _kunci_dorong(ob, nama, segmen, lebar=0):
    """Shape key: kain didorong ke luar agar tungkai tidak menembus.
    lebar = jumlah titik per cincin; jika diisi, dorongan dihaluskan agar lentur."""
    kunci = ob.data.shape_keys.key_blocks.get(nama)
    if kunci is None:
        kunci = ob.shape_key_add(name=nama, from_mix=False)
    asal = [v.co.copy() for v in ob.data.vertices]
    arah = [Vector((v.x, v.y, 0)).normalized() for v in asal]
    dorong = []
    for v, d in zip(asal, arah):
        q = 0
        while q < 24 and any(_jarak_seg(v + d * (q * 0.007), a, b) < r for a, b, r in segmen):
            q += 1
        dorong.append(q * 0.007 if q < 24 else 0.0)   # tak terjangkau: biarkan jatuh
    if lebar:
        total = len(dorong)
        for _ in range(8):
            baru = []
            for i, a in enumerate(dorong):
                baris = i - i % lebar
                tetangga = [dorong[baris + (i + 1) % lebar], dorong[baris + (i - 1) % lebar],
                            dorong[max(i % lebar, i - lebar)], dorong[i + lebar if i + lebar < total else i]]
                baru.append(max(a, sum(tetangga) / 4))
            dorong = baru
    for i, (v, d) in enumerate(zip(asal, arah)):
        kunci.data[i].co = v + d * dorong[i]
    return kunci


def _kunci_duduk(k):
    ob = k.kain["rok"]
    if ob.data.shape_keys.key_blocks.get("duduk"):
        return
    kunci = ob.shape_key_add(name="duduk", from_mix=False)
    paha = k.paha
    for i, vert in enumerate(ob.data.vertices):
        v = vert.co
        h = max(0.0, -v.z)
        y, z, s = 0.0, min(v.z, 0.0), 0.0
        if h > 0:
            z, langkah = 0.0, h / 24
            for q in range(24):
                s = (q + 0.5) * langkah
                phi = PI / 2 * max(0.0, min(1.0, (paha + 0.03 - s) / 0.06))
                y -= math.sin(phi) * langkah
                z -= math.cos(phi) * langkah
        phi = PI / 2 * max(0.0, min(1.0, (paha + 0.03 - h) / 0.06)) if h > 0 else 0.0
        kunci.data[i].co = Vector((v.x, y + v.y * math.cos(phi),
                                   z - v.y * math.sin(phi) * (0.35 if v.y > 0 else 0.8) + max(v.z, 0.0)))


def _kain_key(k, bagian, aktif, frame):
    ob = k.kain.get(bagian)
    if ob is None:
        return
    for kunci in ob.data.shape_keys.key_blocks[1:]:
        kunci.value = 1.0 if kunci.name == aktif else 0.0
        kunci.keyframe_insert("value", frame=frame)


# ============================================================ karakter
VARIAN = {
    "pria": dict(H=1.68, kepala=(0.078, 0.095, 0.118), x_bahu=0.112, alas="sandal"),
    "wanita": dict(H=1.58, kepala=(0.074, 0.090, 0.112), x_bahu=0.102, alas="sandal"),
    "anak_laki": dict(H=1.20, kepala=(0.070, 0.086, 0.104), x_bahu=0.108, alas="sandal"),
    "anak_perempuan": dict(H=1.15, kepala=(0.069, 0.084, 0.101), x_bahu=0.104, alas="sandal"),
}
ALIAS_VARIAN = {"pria_dewasa": "pria", "bapak": "pria", "wanita_dewasa": "wanita", "ibu": "wanita",
                "hijab": "wanita", "anak_laki_laki": "anak_laki"}
WARNA = {
    "pria": dict(baju=(0.05, 0.19, 0.30), bawah=(0.035, 0.035, 0.05), kepala=(0.012, 0.012, 0.014)),
    "wanita": dict(baju=(0.42, 0.10, 0.17), bawah=(0.09, 0.05, 0.16), kepala=(0.62, 0.34, 0.24)),
    "anak_laki": dict(baju=(0.55, 0.10, 0.03), bawah=(0.03, 0.07, 0.18), kepala=(0.012, 0.012, 0.014)),
    "anak_perempuan": dict(baju=(0.75, 0.42, 0.05), bawah=(0.05, 0.22, 0.14), kepala=(0.012, 0.012, 0.014)),
}


class Karakter:
    def __init__(self, nama):
        self.nama, self.sendi, self.jari, self.kain, self.bawa = nama, {}, {}, {}, {}

    def __getitem__(self, kunci):
        return self.sendi[kunci]


def hapus(nama):
    """Hapus karakter buatan skrip ini saja (bukan warga lama)."""
    for o in list(bpy.data.objects):
        if o.get("kd_karakter") == nama:
            bpy.data.objects.remove(o, do_unlink=True)


def buat_karakter(nama, varian="pria", lokasi=(0, 0, 0), skala=1.0, rotasi_z=0.0, warna=None):
    """rotasi_z dalam derajat. warna: baju, bawah, kepala, kulit, rambut, alas, motif (RGB),
    serta jenis_alas: 'sandal' / 'sepatu' / 'telanjang'."""
    varian = ALIAS_VARIAN.get(varian, varian)
    cfg = VARIAN[varian]
    w = dict(WARNA[varian], kulit=None, glow=0.10, rambut=(0.012, 0.007, 0.004),
             alas=(0.16, 0.07, 0.03), motif=(0.75, 0.55, 0.20), jenis_alas=cfg["alas"])
    w.update(warna or {})
    hapus(nama)
    sebelum = set(o.name for o in bpy.data.objects)

    k = Karakter(nama)
    k.varian = varian
    H = k.H = cfg["H"]
    dim = cfg["kepala"]
    anak = varian.startswith("anak")
    kulit = _mat(_warna_kulit(w["kulit"], nama), 0.55, w["glow"])   # satu material utk semua kulit
    baju, bawah = _mat(w["baju"]), _mat(w["bawah"])
    sc = bpy.context.scene
    if hasattr(sc, "cycles"):   # banyak cangkang transparan bertumpuk
        sc.cycles.transparent_max_bounces = max(sc.cycles.transparent_max_bounces, 64)

    ankle_h = 0.044 * H
    k.ankle_h = ankle_h
    k.betis = (0.222 if anak else 0.236) * H
    k.paha = (0.235 if anak else 0.247) * H
    k.z_pinggul = ankle_h + k.betis + k.paha
    k.z_dada = k.z_pinggul + 0.12 * H
    k.z_bahu = k.z_pinggul + 0.262 * H
    z_leher = k.z_pinggul + 0.285 * H
    z_kepala = H - dim[2]
    k.z_dagu = z_kepala - dim[2]
    k.x_bahu = cfg["x_bahu"] * H
    k.l_atas, k.l_bawah = 0.170 * H, 0.148 * H
    k.u_tangan = u_t = H / 1.68 * (1.05 if anak else 1.0)
    u_k = H / 1.68 * (1.04 if anak else 1.0)

    root = bpy.data.objects.new(nama, None)
    root.empty_display_size = 0.25
    _koleksi().objects.link(root)
    root.location, root.scale = lokasi, (skala,) * 3
    root.rotation_euler = (0, 0, rad(rotasi_z))
    k.root = root
    S = k.sendi
    S["pinggul"] = _sendi(nama + "__pinggul", root, (0, 0, k.z_pinggul))
    S["pinggang"] = _sendi(nama + "__pinggang", S["pinggul"])
    S["dada"] = _sendi(nama + "__dada", S["pinggang"], (0, 0, k.z_dada - k.z_pinggul))
    S["leher"] = _sendi(nama + "__leher", S["dada"], (0, 0, z_leher - k.z_dada))
    S["kepala"] = _sendi(nama + "__kepala", S["leher"], (0, 0, k.z_dagu - z_leher + 0.02))
    k.pusat_kepala = _sendi(nama + "__pusatkepala", S["kepala"], (0, -0.006, dim[2] - 0.02))

    # torso menyatu: panggul -> bahu
    profil = [(-0.012, 0.070, 0.048), (0.000, 0.088, 0.060), (0.060, 0.080, 0.056),
              (0.120, 0.086, 0.060), (0.200, 0.100, 0.066), (0.252, 0.116, 0.060),
              (0.280, 0.098, 0.048), (0.298, 0.036, 0.034)]
    lebar = 0.88 if varian == "wanita" else 1.0
    perut = [_oval(z * H, x * H * lebar, y * H) for z, x, y in profil]
    k.torso = G.loft(nama + "__torso", perut, baju, S["pinggang"])
    if varian not in ("wanita", "anak_perempuan"):   # pinggang celana menyatukan kedua paha
        G.loft(nama + "__panggul", [_oval(z * H, x * H, y * H) for z, x, y in
               ((-0.050, 0.060, 0.045), (-0.022, 0.091, 0.065), (0.035, 0.090, 0.064))],
               bawah, S["pinggul"])
    G.kapsul(nama + "__batangleher", (0, 0, -0.03), (0, -0.004, k.z_dagu - z_leher + 0.045),
             dim[0] * 0.55, dim[0] * 0.52, kulit, S["leher"])

    _buat_kepala(nama + "__muka", k.pusat_kepala, dim, kulit)
    k.muka = bpy.data.objects[nama + "__muka"]
    _wajah(k, dim, kulit, w["rambut"])

    for sisi, s in (("L", 1), ("R", -1)):
        bahu = S["bahu_" + sisi] = _sendi(nama + "__bahu_" + sisi, S["dada"],
                                          (s * k.x_bahu, 0, k.z_bahu - k.z_dada))
        siku = S["siku_" + sisi] = _sendi(nama + "__siku_" + sisi, bahu, (0, 0, -k.l_atas))
        tgn = S["tangan_" + sisi] = _sendi(nama + "__tangan_" + sisi, siku, (0, 0, -k.l_bawah))
        r_bahu, r_siku, r_gel = 0.027 * H, 0.020 * H, 0.0135 * H
        panjang = varian in ("wanita", "pria")
        G.kapsul(nama + "__lengan_atas_" + sisi, (0, 0, 0), (0, 0, -k.l_atas), r_bahu, r_siku, baju, bahu)
        G.kapsul(nama + "__lengan_bawah_" + sisi, (0, 0, 0), (0, 0, -k.l_bawah), r_siku, r_gel,
                 baju if panjang else kulit, siku)
        _tangan(k, sisi, s, tgn, u_t, kulit)
        genggam(k, sisi, "santai")

        paha = S["paha_" + sisi] = _sendi(nama + "__paha_" + sisi, S["pinggul"], (s * 0.050 * H, 0, 0))
        lutut = S["lutut_" + sisi] = _sendi(nama + "__lutut_" + sisi, paha, (0, 0, -k.paha))
        ankle = S["kaki_" + sisi] = _sendi(nama + "__ankle_" + sisi, lutut, (0, 0, -k.betis))
        rok = varian in ("wanita", "anak_perempuan")
        G.kapsul(nama + "__paha_m_" + sisi, (0, 0, 0), (0, 0, -k.paha), 0.043 * H, 0.030 * H,
                 bawah, paha)
        G.kapsul(nama + "__betis_m_" + sisi, (0, 0, 0), (0, 0, -k.betis), 0.030 * H, 0.019 * H,
                 kulit if (rok or varian == "anak_laki") else bawah, lutut)
        _kaki(k, sisi, s, ankle, ankle_h, u_k, kulit, w["jenis_alas"], w["alas"])

    if varian == "wanita":
        _hijab(k, dim, _mat(w["kepala"]))
        _rok(k, bawah, _mat(w["motif"]), 0.085 * H)
    else:
        _rambut(k, dim, w["rambut"], turun=-0.75 if varian == "anak_perempuan" else -0.42)
    if varian == "anak_perempuan":
        _rok(k, bawah, _mat(w["motif"]), k.z_pinggul * 0.45)
        for s in (1, -1):
            G.kapsul(nama + "__kuncir%d" % s, (s * dim[0] * 0.8, 0.045, -0.02),
                     (s * dim[0] * 1.15, 0.055, -0.11), 0.022, 0.012,
                     _mat(w["rambut"], 0.6), k.pusat_kepala)
    if varian == "pria":
        peci = [_oval(z, x, y, cy=0.008) for z, x, y in
                ((dim[2] * 0.55, dim[0] * 1.06, dim[1] * 1.02),
                 (dim[2] * 0.98, dim[0] * 0.98, dim[1] * 0.95),
                 (dim[2] * 1.14, dim[0] * 0.80, dim[1] * 0.86))]
        G.loft(nama + "__peci", peci, _mat(w["kepala"], 0.95), k.pusat_kepala)

    for o in bpy.data.objects:
        if o.name not in sebelum:
            o["kd_karakter"] = nama
    _terapkan(k, _pose_dasar(k))
    return k


# ============================================================ pose & animasi
def _pose_dasar(k):
    p = {n: [0.0, 0.0, 0.0] for n in k.sendi if n != "pinggul"}
    for sisi, s in (("L", 1), ("R", -1)):
        p["bahu_" + sisi] = [0.0, -s * rad(5), 0.0]
        p["siku_" + sisi] = [rad(-8), 0.0, 0.0]
    p["z"] = k.z_pinggul
    return p


def _bawa(k, pose):
    """Tangan yang membawa keranjang tetap terjulur ke samping dan keranjang tetap datar."""
    if not k.bawa:
        return pose
    pose = dict(pose)
    for sisi in k.bawa:
        s = 1 if sisi == "L" else -1
        ayun = 0.3 * pose["bahu_" + sisi][0]
        ayun = max(rad(-12), min(rad(12), ayun))
        pose["bahu_" + sisi] = [ayun, -s * rad(17), 0.0]
        pose["siku_" + sisi] = [rad(-6), 0.0, 0.0]
        pose["tangan_" + sisi] = [rad(6) - ayun, s * rad(17), 0.0]
    return pose


SIKU_MAKS = 100.0        # tekuk siku searah alami maks (menangis 140)
def _jepit_siku(pose, maks=SIKU_MAKS):
    """Siku engsel satu arah: hanya X negatif 0..-maks, Y/Z selalu 0.
    Mencegah salah tekuk ke belakang/samping dari antisipasi/overshoot
    _berantai dan pose apa pun (audit 28 Des 2026)."""
    pose = dict(pose)
    for sisi in "LR":
        n = "siku_" + sisi
        if n in pose:
            pose[n] = [max(-rad(maks), min(0.0, pose[n][0])), 0.0, 0.0]
    return pose

def _terapkan(k, pose, frame=None, maks_siku=SIKU_MAKS):
    pose = _jepit_siku(_bawa(k, pose), maks_siku)
    k.torso.scale = (1, 1, 1)
    if frame is not None:
        k.torso.keyframe_insert("scale", frame=frame)
    for n, sd in k.sendi.items():
        if n == "pinggul":
            sd.location = (0, 0, pose["z"])
            if frame is not None:
                sd.keyframe_insert("location", frame=frame)
        else:
            sd.rotation_euler = pose[n]
            if frame is not None:
                sd.keyframe_insert("rotation_euler", frame=frame)


def _campur(a, b, t):
    return {n: (a[n] + (b[n] - a[n]) * t if n == "z" else
                [x + (y - x) * t for x, y in zip(a[n], b[n])]) for n in a}


def _berantai(k, target, frame, maks_siku=SIKU_MAKS):
    """antisipasi -> gerak -> overshoot -> diam. Mulai dari pose dasar.
    Siku dijepit _terapkan: antisipasi tidak menekuk ke belakang,
    overshoot tidak melewati maks (100, menangis 140)."""
    awal = _pose_dasar(k)
    for geser, t in ((0, 0.0), (3, -0.10), (10, 1.07), (15, 1.0)):
        _terapkan(k, _campur(awal, target, t), frame + geser, maks_siku)


def _ik_lengan(k, p, sisi, target, maks=100.0):
    """Arahkan ujung jari ke target (ruang dada). Siku searah alami."""
    s = 1 if sisi == "L" else -1
    bahu = k.sendi["bahu_" + sisi].location
    a, b = k.l_atas, k.l_bawah + 0.11 * k.u_tangan
    d = Vector(target) - bahu
    dmin = math.sqrt(a * a + b * b + 2 * a * b * math.cos(rad(maks)))
    jarak = max(dmin, min(d.length, (a + b) * 0.999))
    arah = d.normalized()
    tekuk = math.acos(max(-1, min(1, (jarak ** 2 - a * a - b * b) / (2 * a * b))))
    alfa = math.acos(max(-1, min(1, (a * a + jarak ** 2 - b * b) / (2 * a * jarak))))
    siku_arah = Vector((s * 0.7, 0.1, -0.7))           # siku ke luar-bawah
    tegak = (siku_arah - arah * siku_arah.dot(arah)).normalized()
    atas = arah * math.cos(alfa) + tegak * math.sin(alfa)
    bawah = (arah * jarak - atas * a).normalized()
    depan = bawah - atas * atas.dot(bawah)
    Z = -atas
    Y = -depan.normalized()
    X = Y.cross(Z)
    p["bahu_" + sisi] = list(Matrix((X, Y, Z)).transposed().to_euler("XYZ"))
    p["siku_" + sisi] = [-tekuk, 0.0, 0.0]


def _segmen_lengan(k, p):
    hasil = []
    p = _bawa(k, p)
    for sisi in "LR":
        bahu = k.sendi["bahu_" + sisi].location.copy()
        R1 = Euler(p["bahu_" + sisi], "XYZ").to_matrix()
        siku = bahu + R1 @ Vector((0, 0, -k.l_atas))
        R2 = R1 @ Euler(p["siku_" + sisi], "XYZ").to_matrix()
        gel = siku + R2 @ Vector((0, 0, -k.l_bawah))
        ujung = gel + R2 @ Vector((0, 0, -0.14 * k.u_tangan))
        r = 0.027 * k.H + 0.008
        hasil += [(bahu, siku, r), (siku, gel, r * 0.85), (gel, ujung, 0.045 * k.u_tangan)]
    return hasil


def ekspresi(k, nama="netral", frame=1):
    """netral, senyum, tawa, kaget, sedih, buka."""
    for kunci in k.muka.data.shape_keys.key_blocks[1:]:
        kunci.value = 1.0 if kunci.name == nama else 0.0
        kunci.keyframe_insert("value", frame=frame)
    for pv, s, dasar in k.alis:
        naik = {"kaget": 0.012, "tawa": 0.005, "senyum": 0.003, "sedih": 0.004}.get(nama, 0.0)
        pv.location = dasar + Vector((0, 0, naik))
        pv.rotation_euler = (0, s * rad(18) if nama == "sedih" else 0.0, 0)
        pv.keyframe_insert("location", frame=frame)
        pv.keyframe_insert("rotation_euler", frame=frame)
    for t in k.air_mata:
        t.hide_viewport = t.hide_render = nama != "sedih"
        t.keyframe_insert("hide_viewport", frame=frame)
        t.keyframe_insert("hide_render", frame=frame)


def _kain_lengan(k, p, label, frame):
    if "dada" in k.kain:
        _kunci_dorong(k.kain["dada"], label, _segmen_lengan(k, p), lebar=64)
        _kain_key(k, "dada", "", max(1, frame))
        _kain_key(k, "dada", label, frame + 10)


def diam(k, frame_mulai=1, durasi=48, ek="netral"):
    ekspresi(k, ek, frame_mulai)
    for f in range(frame_mulai, frame_mulai + durasi + 1, 12):
        p = _pose_dasar(k)
        napas = math.sin((f - frame_mulai) / 48 * 2 * PI)
        p["dada"] = [rad(-1.2) * napas, 0, 0]
        p["kepala"] = [rad(0.8) * napas, 0, 0]
        _terapkan(k, p, f)
    _kain_key(k, "dada", "", frame_mulai)
    _kain_key(k, "rok", "", frame_mulai)


def netral(k, frame_mulai=1, durasi=48):
    diam(k, frame_mulai, durasi)


def senyum(k, frame_mulai=1, durasi=48):
    diam(k, frame_mulai, durasi, "senyum")


def _ik_kaki(k, p, sisi, y, z_ankle, angkat=0.0):
    """Posisikan pergelangan kaki di (y, z_ankle) relatif root; telapak sejajar tanah."""
    a, b = k.paha, k.betis
    dz = z_ankle - p["z"]
    d = max(abs(a - b) + 0.001, min(math.hypot(y, dz), a + b - 1e-5))
    tekuk = math.acos(max(-1, min(1, (d * d - a * a - b * b) / (2 * a * b))))
    alfa = math.acos(max(-1, min(1, (a * a + d * d - b * b) / (2 * a * d))))
    paha = math.atan2(y, -dz) - alfa
    p["paha_" + sisi] = [paha, 0, 0]
    p["lutut_" + sisi] = [tekuk, 0, 0]
    p["kaki_" + sisi] = [-(paha + tekuk) + angkat, 0, 0]


def _gerak(k, frame_mulai, durasi, fps, siklus, langkah, tumpu, tinggi, dasar, pantul,
           ayun, siku, condong, maju):
    T = max(8, int(round(fps * siklus)))
    v = 2 * langkah / T                                  # meter per frame (skala 1)
    jangkau = v * T * tumpu
    arah = Euler(k.root.rotation_euler, "XYZ").to_matrix() @ Vector((0, -1, 0))
    awal = k.root.location.copy()

    def pose_fase(f):
        p = _pose_dasar(k)
        p["z"] = k.ankle_h + (k.paha + k.betis) * (dasar - pantul * math.cos(4 * PI * f))
        for sisi, s, geser in (("L", 1, 0.0), ("R", -1, 0.5)):
            q = (f + geser) % 1.0
            if q < tumpu:                                # menapak
                y, z, angkat = -jangkau / 2 + jangkau * q / tumpu, k.ankle_h, 0.0
            else:                                        # mengayun
                t = (q - tumpu) / (1 - tumpu)
                y = jangkau / 2 * math.cos(PI * t)
                z = k.ankle_h + tinggi * math.sin(PI * t)
                angkat = rad(18) * math.sin(2 * PI * t)
            _ik_kaki(k, p, sisi, y, z, angkat)
            c = math.cos(2 * PI * q)
            p["bahu_" + sisi] = [rad(ayun) * c, -s * rad(7), 0]
            p["siku_" + sisi] = [-rad(siku + 8 * (1 - c)), 0, 0]
        p["pinggang"] = [rad(condong), 0, rad(3) * math.sin(2 * PI * f)]
        p["dada"] = [0, 0, -rad(6) * math.sin(2 * PI * f)]
        p["kepala"] = [-rad(condong) * 0.7, 0, rad(3) * math.sin(2 * PI * f)]
        return p

    kunci_rok = []
    if "rok" in k.kain:
        for i in range(8):
            p = pose_fase(i / 8)
            segmen = []
            for sisi in "LR":
                pg = k.sendi["paha_" + sisi].location.copy()
                R1 = Euler(p["paha_" + sisi], "XYZ").to_matrix()
                lt = pg + R1 @ Vector((0, 0, -k.paha))
                R2 = R1 @ Euler(p["lutut_" + sisi], "XYZ").to_matrix()
                mk = lt + R2 @ Vector((0, 0, -k.betis))
                segmen += [(pg, lt, 0.033 * k.H), (lt, mk, 0.028 * k.H)]
            label = "%s_%d_%d" % ("jalan" if tumpu > 0.5 else "lari", i, int(siklus * 100))
            _kunci_dorong(k.kain["rok"], label, segmen)
            kunci_rok.append(label)

    ekspresi(k, "netral", frame_mulai)
    _kain_key(k, "dada", "", frame_mulai)
    for i in range(durasi + 1):
        f = (i % T) / T
        frame = frame_mulai + i
        _terapkan(k, pose_fase(f), frame)
        if maju:
            k.root.location = awal + arah * (v * i * k.root.scale[0])
            k.root.keyframe_insert("location", frame=frame)
        if kunci_rok and i % 3 == 0:
            _kain_key(k, "rok", kunci_rok[int(f * 8) % 8], frame)


def jalan(k, frame_mulai=1, durasi=48, fps=24, maju=True):
    """+-2 langkah per detik. maju=False jika root digerakkan skrip lain."""
    _gerak(k, frame_mulai, durasi, fps, 1.0, 0.27 * k.H, 0.6, 0.05 * k.H, 0.935, 0.02, 22, 10, 3, maju)


def lari(k, frame_mulai=1, durasi=48, fps=24, maju=True):
    _gerak(k, frame_mulai, durasi, fps, 0.7, 0.36 * k.H, 0.4, 0.13 * k.H, 0.890, 0.025, 45, 75, 12, maju)


def duduk(k, frame_mulai=1):
    """Tinggi dudukan yang pas = k.ankle_h + k.betis - 0.04."""
    p = _pose_dasar(k)
    p["z"] = k.ankle_h + k.betis
    for sisi, s in (("L", 1), ("R", -1)):
        _ik_kaki(k, p, sisi, -k.paha, k.ankle_h)
        p["bahu_" + sisi] = [rad(-22), -s * rad(6), 0]
        p["siku_" + sisi] = [rad(-55), 0, 0]
    ekspresi(k, "netral", frame_mulai)
    _terapkan(k, p, frame_mulai)
    if "rok" in k.kain:
        _kunci_duduk(k)
        _kain_key(k, "rok", "duduk", frame_mulai)
    _kain_lengan(k, p, "duduk_lengan", frame_mulai)


def tertawa(k, frame_mulai=1, durasi=48):
    """Kedua tangan di atas kepala, perut bergoyang. (Tangan pembawa keranjang tetap di bawah.)"""
    p = _pose_dasar(k)
    p["pinggang"] = [rad(-5), 0, 0]
    p["kepala"] = [rad(-10), 0, 0]
    for sisi, s in (("L", 1), ("R", -1)):
        p["bahu_" + sisi] = [rad(-8), -s * rad(152), 0]
        p["siku_" + sisi] = [rad(-22), 0, 0]
        if sisi not in k.bawa:
            genggam(k, sisi, "buka")
    ekspresi(k, "netral", frame_mulai)
    ekspresi(k, "tawa", frame_mulai + 8)
    _berantai(k, p, frame_mulai)
    for i, f in enumerate(range(frame_mulai + 18, frame_mulai + durasi + 1, 3)):
        g = _campur(p, p, 0)
        d = 1 if i % 2 else -1
        g["pinggang"] = [rad(-5 + 4 * d), 0, 0]
        g["dada"] = [rad(-3 * d), 0, 0]
        g["kepala"] = [rad(-10 + 3 * d), 0, 0]
        for sisi in "LR":
            g["siku_" + sisi] = [rad(-22 - 8 * d), 0, 0]
        _terapkan(k, g, f)
        k.torso.scale = (1 + 0.035 * d, 1 + 0.075 * d, 1)     # perut bergoyang
        k.torso.keyframe_insert("scale", frame=f)
    _kain_lengan(k, p, "tertawa", frame_mulai)


def kaget(k, frame_mulai=1):
    p = _pose_dasar(k)
    p["pinggang"] = [rad(-9), 0, 0]
    p["kepala"] = [rad(-5), 0, 0]
    for sisi, s in (("L", 1), ("R", -1)):
        p["bahu_" + sisi] = [rad(-28), -s * rad(32), 0]
        p["siku_" + sisi] = [rad(-85), 0, 0]
        genggam(k, sisi, "buka")
    ekspresi(k, "netral", frame_mulai)
    ekspresi(k, "kaget", frame_mulai + 5)
    _berantai(k, p, frame_mulai)
    _kain_lengan(k, p, "kaget", frame_mulai)


def menangis(k, frame_mulai=1, durasi=48):
    p = _pose_dasar(k)
    p["pinggang"] = [rad(6), 0, 0]
    p["kepala"] = [rad(10), 0, 0]
    # posisi mata dalam ruang dada
    R = Euler(p["kepala"], "XYZ").to_matrix()
    pangkal = k.sendi["leher"].location + k.sendi["kepala"].location
    dim = VARIAN[k.varian]["kepala"]
    for sisi, s in (("L", 1), ("R", -1)):
        mata = k.pusat_kepala.location + Vector((s * dim[0] * 1.05, -dim[1] - 0.02, 0.012))
        _ik_lengan(k, p, sisi, pangkal + R @ mata, maks=140)
        genggam(k, sisi, "santai")
    ekspresi(k, "netral", frame_mulai)
    ekspresi(k, "sedih", frame_mulai + 8)
    _berantai(k, p, frame_mulai, maks_siku=140)
    for i, f in enumerate(range(frame_mulai + 20, frame_mulai + durasi + 1, 5)):
        g = _campur(p, p, 0)
        g["dada"] = [rad(2 if i % 2 else -1), 0, 0]
        _terapkan(k, g, f, maks_siku=140)
    _kain_lengan(k, p, "menangis", frame_mulai)


def melambai(k, frame_mulai=1, durasi=48):
    # lengan atas ke atas-samping (seperti tertawa sisi R), lengan bawah
    # tegak; lambaian dari bahu+siku searah alami, BUKAN siku menyamping
    # (salah tekuk lama +-18, lengan mendatar seperti zombie)
    p = _pose_dasar(k)
    p["bahu_R"] = [rad(-8), rad(148), 0]
    p["siku_R"] = [rad(-28), 0, 0]
    genggam(k, "R", "buka")
    ekspresi(k, "senyum", frame_mulai)
    _berantai(k, p, frame_mulai)
    for i, f in enumerate(range(frame_mulai + 18, frame_mulai + durasi + 1, 6)):
        g = _campur(p, p, 0)
        d = 1 if i % 2 else -1
        g["bahu_R"] = [rad(-8), rad(148 + 10 * d), 0]
        g["siku_R"] = [rad(-28 - 14 * d), 0, 0]
        _terapkan(k, g, f)
    _kain_lengan(k, p, "melambai", frame_mulai)


def _gestur_bicara(k, frame_mulai, durasi):
    for i, f in enumerate(range(frame_mulai, frame_mulai + durasi + 1, 12)):
        p = _pose_dasar(k)
        if i % 2:
            p["bahu_R"] = [rad(-18), rad(12), 0]
            p["siku_R"] = [rad(-75), 0, 0]
            p["kepala"] = [rad(4), 0, rad(5)]
        _terapkan(k, p, f)
    _kain_key(k, "dada", "", frame_mulai)
    _kain_key(k, "rok", "", frame_mulai)


def bicara(k, frame_mulai=1, durasi=48):
    acak = random.Random(k.nama)
    ekspresi(k, "netral", frame_mulai)
    kunci = k.muka.data.shape_keys.key_blocks["buka"]
    for f in range(frame_mulai, frame_mulai + durasi + 1, 3):
        kunci.value = 0.0 if f + 3 > frame_mulai + durasi else acak.choice((0.0, 0.35, 0.6, 1.0))
        kunci.keyframe_insert("value", frame=f)
    _gestur_bicara(k, frame_mulai, durasi)


def bicara_dari_audio(k, path_wav, frame_mulai=1, fps=24, pasang_suara=True):
    """Mulut mengikuti keras suara. WAV PCM 8/16/32 bit."""
    with wave.open(bpy.path.abspath(path_wav), "rb") as wf:
        rate, ch, lebar = wf.getframerate(), wf.getnchannels(), wf.getsampwidth()
        data = wf.readframes(wf.getnframes())
    if lebar not in (1, 2, 4):
        raise ValueError("Ekspor audio sebagai WAV 16 bit.")
    x = array.array({1: "B", 2: "h", 4: "i"}[lebar], data)
    if lebar == 1:
        x = [v - 128 for v in x]
    n = max(1, int(rate / fps)) * ch
    rms = [math.sqrt(sum(v * v for v in x[i:i + n]) / max(1, len(x[i:i + n]))) for i in range(0, len(x), n)]
    puncak = (sorted(rms)[int(len(rms) * 0.95)] if rms else 0) or 1
    ekspresi(k, "netral", frame_mulai)
    kunci = k.muka.data.shape_keys.key_blocks["buka"]
    for i, r in enumerate(rms + [0.0]):
        a = min(1.0, r / puncak)
        kunci.value = 0.0 if a < 0.12 else a
        kunci.keyframe_insert("value", frame=frame_mulai + i)
    _gestur_bicara(k, frame_mulai, len(rms))
    if pasang_suara:
        sc = bpy.context.scene
        se = sc.sequence_editor or sc.sequence_editor_create()
        strip = getattr(se, "strips", None) or getattr(se, "sequences", None)
        if strip is not None:
            strip.new_sound(k.nama + "_suara", bpy.path.abspath(path_wav), 1, frame_mulai)


POSE = dict(jalan=jalan, diam=diam, duduk=duduk, lari=lari, melambai=melambai, tertawa=tertawa,
            bicara=bicara, menangis=menangis, kaget=kaget, senyum=senyum, netral=netral)


def pose(k, nama, frame_mulai=1, **kw):
    return POSE[nama](k, frame_mulai, **kw)


# ============================================================ contoh
def contoh():
    bapak = buat_karakter("Contoh_Bapak", "pria", (-1.2, 0, 0))
    ibu = buat_karakter("Contoh_Ibu", "wanita", (-0.4, 0, 0))
    budi = buat_karakter("Contoh_Budi", "anak_laki", (0.4, 0, 0))
    sari = buat_karakter("Contoh_Sari", "anak_perempuan", (1.1, 0, 0))
    pegang(bapak, "senter", "R")
    pegang(ibu, "keranjang", "L")
    diam(bapak, 1, 96, "senyum")
    bicara(ibu, 1, 96)
    tertawa(budi, 1, 96)
    melambai(sari, 1, 96)
    # dialog berhadapan
    a = buat_karakter("Contoh_Dialog_A", "pria", (-0.55, 1.6, 0), rotasi_z=90,
                      warna=dict(baju=(0.08, 0.25, 0.10), jenis_alas="sepatu"))
    b = buat_karakter("Contoh_Dialog_B", "wanita", (0.55, 1.6, 0), rotasi_z=-90)
    bicara(a, 1, 96)
    diam(b, 1, 96, "senyum")
    bpy.context.scene.frame_end = 96
    bpy.context.scene.frame_set(30)


if __name__ == "__main__":
    contoh()
