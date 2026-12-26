"""
RUMAH SAKIT TUA 1990-an (kosong 30 tahun, malam) - Blender 4.5 / 5.x
Jalankan di tab Scripting (Alt+P). Aman untuk scene yang sudah ada:
hanya membuat/mengganti isi koleksi RS_Rumah_Sakit, tidak membuat karakter.

Satuan meter. Asal (0,0,0) = lantai lobi. +Y = dari pintu masuk ke koridor.
Denah:
  Lobi        x -5.5..5.5    y -4..4
  Koridor     x -1.5..1.5    y  4..16
  Bangsal     x  1.5..10.5   y  4..16
  R. kosong   x -5.5..-1.5   y  4..10
  Ruang obat  x -5.5..-1.5   y 10..16
"""
import bpy
import math
import random

# ------------------------------------------------------------------ PENGATURAN
PAKAI_LAMPU   = True    # lampu suasana malam (False kalau scene sudah punya lampu)
ATUR_WORLD    = False   # True = gelapkan World scene menjadi biru malam
DEMO_ANIMASI  = False   # True = contoh pintu terbuka, lampu kedip, kursi roda jalan

random.seed(1996)
H, T = 3.2, 0.15        # tinggi ruang, tebal dinding
DADO = 1.1              # tinggi cat bawah dinding


# ------------------------------------------------------------------ MATERIAL
def mat(nama, rgb, rough=0.85, alpha=1.0, emisi=None, kuat=0.0):
    nama = "RS_Mat_" + nama
    m = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = tuple(((c / 255.0) ** 2.2) for c in rgb) + (1.0,)
    b.inputs["Base Color"].default_value = lin
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if emisi:
        el = tuple(((c / 255.0) ** 2.2) for c in emisi) + (1.0,)
        b.inputs["Emission Color"].default_value = el
        b.inputs["Emission Strength"].default_value = kuat
    m.diffuse_color = lin[:3] + (alpha,)
    if alpha < 1.0:
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
        elif hasattr(m, "blend_method"):
            m.blend_method = "BLEND"
    return m


M = {}


def siapkan_material():
    daftar = {
        "krem": (206, 196, 165), "dado": (150, 166, 142), "plafon": (176, 172, 154),
        "ubin1": (156, 178, 156), "ubin2": (146, 168, 148), "ubin3": (162, 180, 154),
        "nat": (92, 100, 86), "kayu": (118, 88, 62), "kayu_tua": (84, 62, 46),
        "besi": (178, 184, 176), "besi_gelap": (66, 72, 72), "karat": (128, 84, 56),
        "kasur": (176, 170, 146), "bantal": (210, 206, 190), "selimut": (112, 140, 138),
        "tirai": (142, 170, 156), "karet": (34, 34, 36), "jok": (62, 86, 96),
        "kertas": (214, 206, 176), "tinta": (40, 38, 44), "kuningan": (158, 130, 70),
        "lumut": (78, 104, 58), "debu": (126, 116, 96), "papan": (54, 92, 76),
        "putih": (216, 214, 200), "plang": (46, 100, 82), "hitam": (16, 14, 14),
        "coklat_botol": (108, 62, 32), "hijau_botol": (60, 108, 72),
    }
    for k, v in daftar.items():
        M[k] = mat(k, v)
    M["kaca"] = mat("kaca", (150, 190, 196), rough=0.1, alpha=0.22)
    M["infus"] = mat("infus", (205, 228, 230), rough=0.15, alpha=0.30)
    M["cairan"] = mat("cairan", (190, 214, 190), rough=0.2, alpha=0.55)
    M["selang"] = mat("selang", (200, 214, 204), rough=0.3, alpha=0.70)


# ------------------------------------------------------------------ KOLEKSI
def bersihkan():
    akar = bpy.data.collections.get("RS_Rumah_Sakit")
    if not akar:
        return
    for c in list(akar.children) + [akar]:
        for o in list(c.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(c)
    for blok in (bpy.data.meshes, bpy.data.curves, bpy.data.lights,
                 bpy.data.materials, bpy.data.actions):
        for d in list(blok):
            if d.name.startswith("RS_") and d.users == 0:
                blok.remove(d)


KOL = {}
AKAR = None
POS = {}     # posisi dunia tiap objek, dipakai untuk parenting


def siapkan_koleksi():
    global AKAR
    utama = bpy.data.collections.new("RS_Rumah_Sakit")
    bpy.context.scene.collection.children.link(utama)
    for k in ("Struktur", "Lobi", "Koridor", "Bangsal", "MejaPerawat",
              "RuangObat", "KursiRoda", "Lampu_Ruang"):
        c = bpy.data.collections.new("RS_" + k)
        utama.children.link(c)
        KOL[k] = c
    AKAR = bpy.data.objects.new("RS_ROOT", None)   # geser ini untuk memindah gedung
    utama.objects.link(AKAR)
    POS[AKAR.name] = (0, 0, 0)


def daftar_objek(o, kol, posisi, induk=None):
    KOL[kol].objects.link(o)
    induk = induk or AKAR
    px, py, pz = POS[induk.name]
    o.parent = induk
    o.location = (posisi[0] - px, posisi[1] - py, posisi[2] - pz)
    POS[o.name] = posisi
    return o


# ------------------------------------------------------------------ PEMBUAT MESH
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def kali(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def silang(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])
def unit(a):
    n = math.sqrt(a[0]**2 + a[1]**2 + a[2]**2) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


class G:
    """Kumpulan geometri dalam koordinat dunia. xf = fungsi transformasi titik."""

    def __init__(self, xf=None):
        self.v, self.f, self.fm, self.fs, self.mats = [], [], [], [], []
        self.xf = xf or (lambda p: p)

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def poli(self, titik, m, halus=False):
        n = len(self.v)
        self.v += [self.xf(p) for p in titik]
        self.f.append(list(range(n, n + len(titik))))
        self.fm.append(self.mi(m))
        self.fs.append(halus)

    def grid(self, baris, m, halus=True, tutup=False):
        n = len(self.v)
        nb, nk = len(baris), len(baris[0])
        for r in baris:
            self.v += [self.xf(p) for p in r]
        for i in range(nb - 1):
            for j in range(nk if tutup else nk - 1):
                k = (j + 1) % nk
                self.f.append([n+i*nk+j, n+i*nk+k, n+(i+1)*nk+k, n+(i+1)*nk+j])
                self.fm.append(self.mi(m))
                self.fs.append(halus)

    def box(self, x0, x1, y0, y1, z0, z1, m):
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        for q in ((a, d, c, b), (e, f, g, h), (a, b, f, e),
                  (b, c, g, f), (c, d, h, g), (d, a, e, h)):
            self.poli(q, m)

    def _lingkar(self, c, sumbu, r, seg):
        s = unit(sumbu)
        u = unit(silang((0, 0, 1) if abs(s[2]) < 0.9 else (1, 0, 0), s))
        w = silang(s, u)
        return [add(c, add(kali(u, r*math.cos(t)), kali(w, r*math.sin(t))))
                for t in (2*math.pi*i/seg for i in range(seg))]

    def silinder(self, p0, p1, r, m, seg=12, r1=None):
        s = sub(p1, p0)
        a = self._lingkar(p0, s, r, seg)
        b = self._lingkar(p1, s, r if r1 is None else r1, seg)
        self.grid([a, b], m, True, True)
        self.poli(a[::-1], m)
        self.poli(b, m)

    def pipa(self, titik, r, m, seg=8):
        cincin = []
        for i, p in enumerate(titik):
            arah = sub(titik[min(i+1, len(titik)-1)], titik[max(i-1, 0)])
            cincin.append(self._lingkar(p, arah, r, seg))
        self.grid(cincin, m, True, True)
        self.poli(cincin[0][::-1], m)
        self.poli(cincin[-1], m)

    def torus(self, c, sumbu, R, r, m, seg=40, sr=8):
        s = unit(sumbu)
        luar = self._lingkar((0, 0, 0), s, 1.0, seg)
        cincin = []
        for i in range(seg + 1):
            d = luar[i % seg]
            cincin.append([add(c, add(kali(d, R + r*math.cos(t)), kali(s, r*math.sin(t))))
                           for t in (2*math.pi*j/sr for j in range(sr))])
        self.grid(cincin, m, True, True)

    def kubah(self, c, arah, r, m, seg=14, n=5):
        s = unit(arah)
        cincin = []
        for i in range(n):
            a = (math.pi/2) * i / n
            cincin.append(self._lingkar(add(c, kali(s, r*math.sin(a))), s, r*math.cos(a), seg))
        cincin.append(self._lingkar(add(c, kali(s, r)), s, 0.001, seg))
        self.grid(cincin, m, True, True)

    def obj(self, nama, kol, asal=(0, 0, 0), induk=None, bevel=0.0):
        asal = self.xf(asal)
        me = bpy.data.meshes.new(nama)
        me.from_pydata([sub(p, asal) for p in self.v], [], self.f)
        for m in self.mats:
            me.materials.append(m)
        for p, mi, hl in zip(me.polygons, self.fm, self.fs):
            p.material_index = mi
            p.use_smooth = hl
        me.update()
        o = bpy.data.objects.new(nama, me)
        daftar_objek(o, kol, asal, induk)
        if bevel:
            md = o.modifiers.new("RS_Bevel", "BEVEL")
            md.width, md.segments = bevel, 3
        return o


def teks(nama, isi, posisi, ukuran, m, kol, hadap="-Y", induk=None):
    cu = bpy.data.curves.new(nama, "FONT")
    cu.body = isi
    cu.size = ukuran
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude = 0.001
    cu.offset = ukuran * 0.012          # sedikit ditebalkan agar terbaca
    cu.materials.append(m)
    o = bpy.data.objects.new(nama, cu)
    daftar_objek(o, kol, posisi, induk)
    rz = {"-Y": 0, "+X": 90, "+Y": 180, "-X": -90}[hadap]
    o.rotation_euler = (math.radians(90), 0, math.radians(rz))
    return o


# ------------------------------------------------------------------ STRUKTUR
def dinding(nama, sumbu, pos, a0, a1, bukaan=()):
    """sumbu 'X': dinding memanjang X di y=pos. bukaan = (pusat, lebar, tinggi)."""
    g = G()

    def potong(s0, s1, z0, z1):
        if s1 - s0 < 1e-4 or z1 - z0 < 1e-4:
            return
        bagian = ([(z0, min(z1, DADO), M["dado"])] if z0 < DADO else []) + \
                 ([(max(z0, DADO), z1, M["krem"])] if z1 > DADO else [])
        for b0, b1, m in bagian:
            if sumbu == "X":
                g.box(s0, s1, pos - T/2, pos + T/2, b0, b1, m)
            else:
                g.box(pos - T/2, pos + T/2, s0, s1, b0, b1, m)

    kini = a0
    for c, w, t in sorted(bukaan):
        potong(kini, c - w/2, 0, H)
        potong(c - w/2, c + w/2, t, H)
        kini = c + w/2
    potong(kini, a1, 0, H)
    g.obj("RS_Str_Dinding_" + nama, "Struktur")


PINTU_TIMUR = [8.0, 12.0]           # pintu bangsal
PINTU_BARAT = [5.6, 8.2, 13.0]      # dua ruang kosong + ruang obat (13.0)


def struktur():
    e = T/2
    dinding("Depan", "X", -4, -5.5-e, 5.5+e, [(0, 2.12, 2.56)])
    dinding("Tengah", "X", 4, -5.5-e, 10.5+e, [(0, 2.85, 2.7)])
    dinding("Belakang", "X", 16, -5.5-e, 10.5+e)
    dinding("Lobi_Barat", "Y", -5.5, -4+e, 4-e)
    dinding("Lobi_Timur", "Y", 5.5, -4+e, 4-e)
    dinding("Utara_Barat", "Y", -5.5, 4+e, 16-e)
    dinding("Utara_Timur", "Y", 10.5, 4+e, 16-e)
    dinding("Koridor_Timur", "Y", 1.5, 4+e, 16-e, [(c, 1.02, 2.25) for c in PINTU_TIMUR])
    dinding("Koridor_Barat", "Y", -1.5, 4+e, 16-e, [(c, 1.02, 2.25) for c in PINTU_BARAT])
    dinding("Sekat_Obat", "X", 10, -5.5+e, -1.5-e)

    luas = [(-5.575, 5.575, -4.075, 4.0), (-5.575, 10.575, 4.0, 16.075)]
    lt, pl = G(), G()
    for x0, x1, y0, y1 in luas:
        lt.box(x0, x1, y0, y1, -0.12, -0.004, M["nat"])
        pl.box(x0, x1, y0, y1, H, H + 0.1, M["plafon"])
    s = 0.4
    for x0, x1, y0, y1 in luas:
        x = x0
        while x < x1 - 0.01:
            y = y0
            while y < y1 - 0.01:
                xa, xb = x + 0.004, min(x + s, x1) - 0.004
                ya, yb = y + 0.004, min(y + s, y1) - 0.004
                if xb > xa and yb > ya:
                    m = M[random.choice(("ubin1", "ubin1", "ubin2", "ubin3"))]
                    lt.poli([(xa, ya, 0), (xb, ya, 0), (xb, yb, 0), (xa, yb, 0)], m)
                y += s
            x += s
    lt.obj("RS_Str_Lantai", "Struktur")
    pl.obj("RS_Str_Plafon", "Struktur")


def noda():
    """Lumut di kaki dinding, debu di sudut lantai, rembesan di atas."""
    g = G()

    def bercak(c, u, v, ru, rv, m, n=11):
        t = []
        for i in range(n):
            a = 2*math.pi*i/n
            k = random.uniform(0.55, 1.0)
            p = add(c, add(kali(u, math.cos(a)*ru*k), kali(v, math.sin(a)*rv*k)))
            t.append((p[0], p[1], max(p[2], 0.001)))
        g.poli(t, m)

    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    d = 0.002
    for y in (-3.3, -2.0, 0.9, 3.1):
        bercak((-5.425 + d, y, 0.12), Y, Z, 0.35, 0.16, M["lumut"])
    for y in (-1.6, 2.9):
        bercak((5.425 - d, y, 0.14), (0, -1, 0), Z, 0.4, 0.18, M["lumut"])
    for x in (-4.9, -2.0, 2.2, 4.9):
        bercak((x, 3.925 - d, 0.1), X, Z, 0.3, 0.13, M["lumut"])
    for y in (4.6, 9.4, 14.8):
        bercak((-1.425 + d, y, 0.15), Y, Z, 0.3, 0.2, M["lumut"])
        bercak((1.425 - d, y + 0.5, 0.11), (0, -1, 0), Z, 0.28, 0.14, M["lumut"])
    for x, y in ((-5.1, -3.6), (5.1, 3.6), (-1.1, 15.6), (10.1, 10.0)):
        bercak((x, y, 0.001), X, Y, 0.3, 0.28, M["debu"])
    for x in (-3.9, 3.3):
        bercak((x, 3.925 - d, 2.9), X, Z, 0.45, 0.24, M["debu"])
    g.obj("RS_Str_Noda", "Struktur")


# ------------------------------------------------------------------ PINTU
def daun_pintu(nama, kol, engsel, u, n, lebar, tinggi, kaca=False, kunci=False):
    """Poros di engsel, sisi arah bukaan. u = arah daun, n = arah membuka."""
    tb = 0.05 if kaca else 0.045
    ex, ey = engsel

    def P(a, b, z):
        return (ex + u[0]*a + n[0]*b, ey + u[1]*a + n[1]*b, z)

    g = G()

    def kotak(a0, a1, b0, b1, z0, z1, m):
        p, q = P(a0, b0, z0), P(a1, b1, z1)
        g.box(min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), z0, z1, m)

    z0, z1 = 0.01, tinggi
    if kaca:
        r = 0.09
        kotak(0, r, -tb, 0, z0, z1, M["kayu"])
        kotak(lebar - r, lebar, -tb, 0, z0, z1, M["kayu"])
        for a, b in ((z0, z0 + 0.22), (1.0, 1.08), (z1 - r, z1)):
            kotak(r, lebar - r, -tb, 0, a, b, M["kayu"])
        for a, b in ((z0 + 0.22, 1.0), (1.08, z1 - r)):
            kotak(r, lebar - r, -0.03, -0.022, a, b, M["kaca"])
        for b, bd in ((0.05, 0.0), (-tb - 0.05, -tb)):     # gagang dua sisi
            a = lebar - 0.11
            g.silinder(P(a, b, 0.9), P(a, b, 1.3), 0.015, M["kuningan"])
            for z in (0.93, 1.27):
                g.silinder(P(a, bd, z), P(a, b, z), 0.01, M["kuningan"])
    else:
        kotak(0, lebar, -tb, 0, z0, z1, M["kayu"])
        for a, b in ((0.2, 0.85), (1.18, 1.95)):            # panel timbul
            kotak(0.12, lebar - 0.14, -tb - 0.008, -tb, a, b, M["kayu_tua"])
        a = lebar - 0.09
        for s, muka in ((1, 0.0), (-1, -tb)):
            g.silinder(P(a, muka, 1.02), P(a, muka + s*0.04, 1.02), 0.012, M["kuningan"])
            g.kubah(P(a, muka + s*0.04, 1.02), (n[0]*s, n[1]*s, 0), 0.032, M["kuningan"])
        if kunci:
            kotak(a - 0.035, a + 0.035, -tb - 0.012, -tb, 0.83, 0.96, M["kuningan"])
            f = -tb - 0.0135
            g.poli([P(a + 0.013*math.cos(t), f, 0.915 + 0.013*math.sin(t))
                    for t in (2*math.pi*i/14 for i in range(14))], M["hitam"])
            g.poli([P(a - 0.006, f, 0.912), P(a - 0.012, f, 0.86),
                    P(a + 0.012, f, 0.86), P(a + 0.006, f, 0.912)], M["hitam"])
    o = g.obj(nama, kol, (ex, ey, 0))
    o["sudut_buka"] = 90.0 if (u[0]*n[1] - u[1]*n[0]) > 0 else -90.0
    o["terkunci"] = kunci
    return o


def pintu_masuk():
    g = G()
    y0, y1 = -4.075, -3.925
    for x0, x1 in ((-1.06, -1.0), (1.0, 1.06)):
        g.box(x0, x1, y0, y1, 0, 2.56, M["kayu_tua"])
    g.box(-1.0, 1.0, y0, y1, 2.5, 2.56, M["kayu_tua"])
    g.obj("RS_Lobi_Kusen_Masuk", "Lobi")
    daun_pintu("RS_Lobi_PintuKaca_Kiri", "Lobi", (-0.998, y1), (1, 0), (0, 1), 0.995, 2.49, kaca=True)
    daun_pintu("RS_Lobi_PintuKaca_Kanan", "Lobi", (0.998, y1), (-1, 0), (0, 1), 0.995, 2.49, kaca=True)


def pintu_koridor():
    daftar = [(1, c) for c in PINTU_TIMUR] + [(-1, c) for c in PINTU_BARAT]
    daftar.sort(key=lambda d: (d[1], d[0]))
    for i, (s, c) in enumerate(daftar, 1):
        obat = (s == -1 and c == 13.0)
        xa, xb = sorted((s*1.425, s*1.575))
        g = G()
        g.box(xa, xb, c - 0.51, c - 0.46, 0, 2.25, M["kayu_tua"])
        g.box(xa, xb, c + 0.46, c + 0.51, 0, 2.25, M["kayu_tua"])
        g.box(xa, xb, c - 0.46, c + 0.46, 2.2, 2.25, M["kayu_tua"])
        g.obj("RS_Kor_Kusen_%02d" % i, "Koridor")

        nama = "RS_Obat_Pintu_Terkunci" if obat else "RS_Kor_Pintu_%02d" % i
        kol = "RuangObat" if obat else "Koridor"
        p = daun_pintu(nama, kol, (s*1.575, c - 0.4575), (0, 1), (s, 0), 0.915, 2.19, kunci=obat)
        # papan nama menempel pada daun, ikut berputar
        x = s*1.575 - s*0.053          # di atas panel timbul
        pg = G()
        pg.box(*sorted((x, x - s*0.008)), c - 0.33, c + 0.33, 1.50, 1.70, M["putih"])  # plat dibesarkan: teks muat margin
        pg.obj(nama + "_Plat", kol, (x, c, 1.6), induk=p)
        teks(nama + "_Tulisan", "RUANG OBAT" if obat else "BANGSAL",
             (x - s*0.0105, c, 1.6), 0.056 if obat else 0.072, M["tinta"], kol,
             "-X" if s > 0 else "+X", induk=p)

        # lampu panggil: material sendiri per lampu
        muka = s*1.425
        lm = mat("Lampu_%02d" % i, (150, 70, 45), rough=0.3, emisi=(255, 120, 60), kuat=0.15)
        l = G()
        l.box(*sorted((muka, muka - s*0.03)), c - 0.09, c + 0.09, 2.38, 2.54, M["besi"])
        l.kubah((muka - s*0.03, c, 2.46), (-s, 0, 0), 0.06, lm)
        l.obj("RS_Kor_LampuPanggil_%02d" % i, "Koridor", (muka, c, 2.46))


# ------------------------------------------------------------------ LOBI
def meja_pendaftaran():
    g = G()
    g.box(-4.5, -2.1, 2.05, 2.11, 0.08, 1.0, M["kayu"])          # panel depan
    for x0 in (-4.5, -2.16):
        g.box(x0, x0 + 0.06, 2.11, 2.65, 0, 1.0, M["kayu"])
    g.box(-4.44, -2.16, 2.07, 2.11, 0, 0.08, M["kayu_tua"])      # plin
    g.box(-4.55, -2.05, 1.95, 2.7, 1.0, 1.05, M["kayu_tua"])     # daun meja
    for x in (-4.1, -3.3, -2.5):
        g.box(x - 0.3, x + 0.3, 2.04, 2.05, 0.22, 0.85, M["kayu_tua"])
    g.box(-3.75, -2.85, 1.935, 1.95, 1.002, 1.048, M["putih"])
    g.obj("RS_Lobi_MejaPendaftaran", "Lobi")
    teks("RS_Lobi_Teks_Pendaftaran", "PENDAFTARAN", (-3.3, 1.933, 1.025), 0.045, M["tinta"], "Lobi")


def kursi_tunggu(no, y_awal):
    g = G()
    lebar = 0.55
    y_akhir = y_awal + 4*lebar
    g.box(5.02, 5.10, y_awal, y_akhir, 0.34, 0.40, M["besi_gelap"])
    for y in (y_awal + 0.12, y_akhir - 0.12):
        g.box(5.03, 5.09, y - 0.025, y + 0.025, 0.04, 0.34, M["besi_gelap"])
        g.box(4.82, 5.30, y - 0.03, y + 0.03, 0, 0.04, M["besi_gelap"])
    for i in range(4):
        y = y_awal + i*lebar
        g.box(4.80, 5.24, y + 0.03, y + lebar - 0.03, 0.40, 0.45, M["jok"])
        g.box(5.24, 5.29, y + 0.03, y + lebar - 0.03, 0.52, 0.90, M["jok"])
        g.box(5.20, 5.24, y + 0.24, y + 0.31, 0.37, 0.40, M["besi_gelap"])
        g.box(5.24, 5.28, y + 0.24, y + 0.31, 0.37, 0.52, M["besi_gelap"])
    g.obj("RS_Lobi_KursiTunggu_%d" % no, "Lobi", bevel=0.006)


def papan_nama():
    g = G()
    g.box(-1.35, 1.35, 3.885, 3.925, 2.74, 3.14, M["plang"])
    for z0, z1 in ((2.76, 2.775), (3.105, 3.12)):
        g.box(-1.31, 1.31, 3.882, 3.885, z0, z1, M["putih"])
    g.obj("RS_Lobi_PapanNama", "Lobi")
    teks("RS_Lobi_Teks_RumahSakit", "RUMAH SAKIT", (0, 3.883, 2.94), 0.27, M["putih"], "Lobi")


def jam_dinding():
    cx, cz, y = -3.3, 2.35, 3.925
    g = G()
    g.silinder((cx, y, cz), (cx, y - 0.04, cz), 0.26, M["putih"], 36)
    g.torus((cx, y - 0.04, cz), (0, 1, 0), 0.26, 0.022, M["kayu_tua"])
    for i in range(12):
        a = math.radians(30*i)
        r0, r1 = (0.17 if i % 3 == 0 else 0.19), 0.215
        g.pipa([(cx + r0*math.sin(a), y - 0.043, cz + r0*math.cos(a)),
                (cx + r1*math.sin(a), y - 0.043, cz + r1*math.cos(a))], 0.006, M["tinta"], 6)
    jam = g.obj("RS_Lobi_JamDinding", "Lobi", (cx, y, cz))
    for nama, sudut, pj, r, yy in (("Jam", -55, 0.12, 0.011, 0.056), ("Menit", 62, 0.18, 0.007, 0.076)):
        a = math.radians(sudut)
        h = G()
        h.pipa([(cx, y - yy, cz), (cx + pj*math.sin(a), y - yy, cz + pj*math.cos(a))], r, M["tinta"], 6)
        h.silinder((cx, y - yy + 0.008, cz), (cx, y - yy - 0.008, cz), 0.018, M["tinta"])
        h.obj("RS_Lobi_Jarum_" + nama, "Lobi", (cx, y - yy, cz), induk=jam)


# ------------------------------------------------------------------ PERABOT UMUM
def kursi_kayu(nama, kol, cx, cy):
    """Sandaran di sisi +Y."""
    g = G()
    for x in (cx - 0.2, cx + 0.16):
        g.box(x, x + 0.04, cy - 0.2, cy - 0.16, 0, 0.43, M["kayu_tua"])
        g.box(x, x + 0.04, cy + 0.16, cy + 0.2, 0, 0.92, M["kayu_tua"])
    g.box(cx - 0.22, cx + 0.22, cy - 0.22, cy + 0.16, 0.43, 0.47, M["kayu"])
    for z in (0.64, 0.8):
        g.box(cx - 0.16, cx + 0.16, cy + 0.165, cy + 0.19, z, z + 0.09, M["kayu"])
    g.obj(nama, kol, (cx, cy, 0), bevel=0.004)


def meja_perawat():
    cx, cy, t = 3.4, 2.2, 0.76
    g = G()
    g.box(cx - 0.75, cx + 0.75, cy - 0.37, cy + 0.37, t - 0.05, t, M["kayu"])
    for x in (cx - 0.69, cx + 0.63):
        for y in (cy - 0.31, cy + 0.25):
            g.box(x, x + 0.06, y, y + 0.06, 0, t - 0.05, M["kayu_tua"])
    g.box(cx - 0.63, cx + 0.63, cy - 0.30, cy - 0.27, 0.3, t - 0.05, M["kayu"])
    g.obj("RS_Perawat_Meja", "MejaPerawat", (cx, cy, 0), bevel=0.004)

    bx, by = cx - 0.45, cy - 0.12
    b = G()
    b.silinder((bx, by, t), (bx, by, t + 0.018), 0.07, M["besi_gelap"], 24)
    b.kubah((bx, by, t + 0.018), (0, 0, 1), 0.06, M["kuningan"], 24, 7)
    b.silinder((bx, by, t + 0.076), (bx, by, t + 0.098), 0.008, M["besi"])
    b.kubah((bx, by, t + 0.098), (0, 0, 1), 0.016, M["besi"])
    b.obj("RS_Perawat_Bel", "MejaPerawat", (bx, by, t))

    k = G()                                       # buku jaga terbuka
    ox, oy = cx + 0.12, cy + 0.04
    k.box(ox - 0.27, ox + 0.27, oy - 0.18, oy + 0.18, t, t + 0.008, M["papan"])
    for s in (-1, 1):
        prof = [(0.002, 0.011), (0.03, 0.030), (0.09, 0.028), (0.255, 0.016)]
        atas = [[(ox + s*a, y, t + z) for a, z in prof] for y in (oy - 0.17, oy + 0.17)]
        k.grid(atas, M["kertas"])
        for y in (oy - 0.17, oy + 0.17):
            k.poli([(ox + s*a, y, t + z) for a, z in prof] +
                   [(ox + s*0.255, y, t + 0.008), (ox + s*0.002, y, t + 0.008)], M["kertas"])
        k.poli([(ox + s*0.255, oy - 0.17, t + 0.008), (ox + s*0.255, oy + 0.17, t + 0.008),
                (ox + s*0.255, oy + 0.17, t + 0.016), (ox + s*0.255, oy - 0.17, t + 0.016)], M["kertas"])
        for j in range(6):                        # baris tulisan
            y = oy - 0.12 + j*0.045
            a0, a1 = 0.10, 0.23
            z = lambda a: t + 0.028 - (a - 0.09)*(0.012/0.165) + 0.0008
            k.poli([(ox + s*a0, y, z(a0)), (ox + s*a1, y, z(a1)),
                    (ox + s*a1, y + 0.006, z(a1)), (ox + s*a0, y + 0.006, z(a0))], M["tinta"])
    k.obj("RS_Perawat_BukuJaga", "MejaPerawat", (ox, oy, t))
    kursi_kayu("RS_Perawat_Kursi", "MejaPerawat", cx, cy + 0.82)


# ------------------------------------------------------------------ BANGSAL
def putar(cx, cy, balik):
    s = -1 if balik else 1
    return lambda p: (cx + s*p[0], cy + s*p[1], p[2])


def ranjang(no, cx, cy, balik):
    """Lokal: kepala di +Y. balik=True membuat kepala ke -Y."""
    xf = putar(cx, cy, balik)
    r = G(xf)
    for x in (-0.43, 0.43):
        for y, t in ((-0.98, 0.82), (0.98, 1.06)):
            r.silinder((x, y, 0.02), (x, y, t), 0.025, M["besi"])
            r.silinder((x, y, 0), (x, y, 0.02), 0.032, M["karet"])
            r.kubah((x, y, t), (0, 0, 1), 0.03, M["besi"])
        r.box(x - 0.022, x + 0.022, -0.957, 0.957, 0.42, 0.48, M["besi"])
    for y, t in ((-0.98, 0.76), (0.98, 1.0)):
        for z in (0.45, t):
            r.silinder((-0.406, y, z), (0.406, y, z), 0.018, M["besi"])
        for i in range(1, 6):
            x = -0.43 + i*0.86/6
            r.silinder((x, y, 0.468), (x, y, t - 0.018), 0.009, M["karat" if i == 2 else "besi"])
    r.box(-0.408, 0.408, -0.93, 0.93, 0.455, 0.48, M["besi_gelap"])
    induk = r.obj("RS_Bangsal_Ranjang_%d" % no, "Bangsal", (0, 0, 0))

    k = G(xf)
    k.box(-0.40, 0.40, -0.93, 0.93, 0.48, 0.63, M["kasur"])
    k.obj("RS_Bangsal_Kasur_%d" % no, "Bangsal", (0, 0, 0.48), induk, bevel=0.035)
    b = G(xf)
    b.box(-0.28, 0.28, 0.52, 0.87, 0.63, 0.73, M["bantal"])
    b.obj("RS_Bangsal_Bantal_%d" % no, "Bangsal", (0, 0.7, 0.63), induk, bevel=0.045)

    s = G(xf)                                    # selimut menjuntai di sisi kasur
    prof = [(-0.406, 0.50), (-0.406, 0.60), (-0.396, 0.637), (-0.37, 0.652), (-0.2, 0.655),
            (0.0, 0.657), (0.2, 0.655), (0.37, 0.652), (0.396, 0.637), (0.406, 0.60), (0.406, 0.50)]
    baris = []
    for i in range(25):
        y = -0.928 + i*1.34/24
        lip = 0.016 if i >= 22 else 0.0           # lipatan atas
        baris.append([(x, y, z + (lip + max(0, math.sin(i*1.3 + j*0.9 + no))*0.012
                                   if 2 <= j <= 8 else 0)) for j, (x, z) in enumerate(prof)])
    s.grid(baris, M["selimut"])
    s.obj("RS_Bangsal_Selimut_%d" % no, "Bangsal", (0, -0.25, 0.65), induk)


def meja_samping(no, cx, cy, balik):
    g = G(putar(cx, cy, balik))
    for x in (-0.22, 0.18):
        for y in (-0.2, 0.16):
            g.box(x, x + 0.04, y, y + 0.04, 0, 0.3, M["besi"])
    g.box(-0.22, 0.22, -0.2, 0.2, 0.3, 0.66, M["putih"])
    g.box(-0.24, 0.24, -0.22, 0.22, 0.66, 0.70, M["kayu"])
    g.box(-0.18, 0.18, -0.215, -0.2, 0.50, 0.63, M["dado"])
    g.silinder((-0.06, -0.23, 0.565), (0.06, -0.23, 0.565), 0.009, M["besi_gelap"])
    for x in (-0.05, 0.05):
        g.silinder((x, -0.215, 0.565), (x, -0.23, 0.565), 0.006, M["besi_gelap"])
    g.obj("RS_Bangsal_MejaSamping_%d" % no, "Bangsal", (0, 0, 0))


def tiang_infus(no, cx, cy, balik):
    xf = putar(cx, cy, balik)
    g = G(xf)
    for i in range(5):
        a = 2*math.pi*i/5 + 0.3
        ex, ey = 0.24*math.cos(a), 0.24*math.sin(a)
        g.pipa([(0, 0, 0.11), (ex, ey, 0.065)], 0.016, M["besi"])
        g.silinder((ex, ey, 0.05), (ex, ey, 0.065), 0.012, M["besi_gelap"])
        g.silinder((ex - 0.014*math.sin(a), ey + 0.014*math.cos(a), 0.028),
                   (ex + 0.014*math.sin(a), ey - 0.014*math.cos(a), 0.028), 0.028, M["karet"], 16)
    g.silinder((0, 0, 0.09), (0, 0, 1.85), 0.015, M["besi"])
    g.silinder((-0.14, 0, 1.85), (0.14, 0, 1.85), 0.009, M["besi"])
    for x in (-0.14, 0.14):
        g.pipa([(x, 0, 1.85), (x, 0, 1.80), (x*1.1, 0, 1.79), (x*1.14, 0, 1.82)], 0.006, M["besi"])
    induk = g.obj("RS_Bangsal_TiangInfus_%d" % no, "Bangsal", (0, 0, 0))

    k = G(xf)                                    # kantong menggantung di kait kiri
    k.torus((-0.14, 0, 1.783), (0, 1, 0), 0.018, 0.004, M["putih"], 16, 6)
    k.box(-0.20, -0.08, -0.03, 0.03, 1.55, 1.761, M["infus"])
    k.box(-0.192, -0.088, -0.022, 0.022, 1.558, 1.66, M["cairan"])
    k.silinder((-0.14, 0, 1.515), (-0.14, 0, 1.55), 0.012, M["putih"])
    k.obj("RS_Bangsal_KantongInfus_%d" % no, "Bangsal", (-0.14, 0, 1.805), induk, bevel=0.008)
    s = G(xf)
    s.pipa([(-0.14, 0, 1.515), (-0.14, 0, 1.30), (-0.15, -0.01, 1.05), (-0.13, -0.03, 0.82),
            (-0.09, -0.04, 0.74), (-0.05, -0.035, 0.80), (-0.03, -0.022, 0.98),
            (-0.019, -0.004, 1.10)], 0.005, M["selang"], 7)
    s.obj("RS_Bangsal_Selang_%d" % no, "Bangsal", (-0.14, 0, 1.515), induk)


def tirai(no, x, y_dinding, arah):
    """Poros di ujung dekat dinding. Shape key: Buka (terkumpul) dan Goyang."""
    y0, y1 = y_dinding + arah*0.08, y_dinding + arah*2.35
    zr = 2.35
    g = G()
    g.silinder((x, y0, zr), (x, y1, zr), 0.016, M["besi"])
    for y in (y0 + arah*0.1, y1 - arah*0.1):
        g.silinder((x, y, zr + 0.016), (x, y, H), 0.008, M["besi"])
        g.silinder((x, y, H - 0.012), (x, y, H), 0.035, M["besi"])
    rel = g.obj("RS_Bangsal_Rel_%d" % no, "Bangsal", (x, y0, zr))

    c = G()
    nu, nz, atas, bawah = 72, 14, 2.29, 0.35
    baris = []
    for i in range(nz + 1):
        t = i/nz
        z = atas - t*(atas - bawah)
        baris.append([(x + math.sin(j*math.pi/4.5)*(0.025 + 0.03*t),
                       y0 + arah*(0.02 + (abs(y1 - y0) - 0.04)*j/nu), z) for j in range(nu + 1)])
    c.grid(baris, M["tirai"])
    for j in range(0, nu + 1, 9):                # ring ke rel
        p = baris[0][j]
        c.pipa([p, (x, p[1], zr - 0.016)], 0.006, M["besi_gelap"], 6)
    o = c.obj("RS_Bangsal_Tirai_%d" % no, "Bangsal", (x, y0, zr), induk=rel)

    o.shape_key_add(name="Basis", from_mix=False)
    buka = o.shape_key_add(name="Buka", from_mix=False)
    goyang = o.shape_key_add(name="Goyang", from_mix=False)
    for idx, v in enumerate(o.data.vertices):
        vx, vy, vz = v.co
        t = max(0.0, min(1.0, (-(vz) - 0.06)/(atas - bawah)))
        buka.data[idx].co = (vx*(1.0 + 0.6*min(1.0, t*4)), vy*0.28, vz)
        goyang.data[idx].co = (vx + 0.10*t*t*math.sin(vy*2.6 + 0.8), vy, vz)


def papan_pasien():
    x = 1.575
    g = G()
    g.box(x, x + 0.03, 9.35, 10.65, 1.15, 2.15, M["kayu_tua"])
    g.box(x + 0.03, x + 0.034, 9.4, 10.6, 1.2, 2.1, M["putih"])
    papan = g.obj("RS_Bangsal_PapanPasien", "Bangsal", (x, 10.0, 1.65))
    teks("RS_Bangsal_Teks_Judul", "DAFTAR PASIEN", (x + 0.0355, 10.0, 2.0), 0.11,
         M["tinta"], "Bangsal", "+X", papan)
    isi = "\n".join("%d.  ..........................   %s" % (i, "-") for i in range(1, 7))
    teks("RS_Bangsal_Teks_Daftar", isi, (x + 0.0355, 10.0, 1.55), 0.075,
         M["tinta"], "Bangsal", "+X", papan)


def bangsal():
    no = 0
    for balik, y_ranjang, y_dinding, arah in ((True, 5.13, 4.075, 1), (False, 14.87, 15.925, -1)):
        s = -1 if balik else 1
        for bx in (3.6, 6.1, 8.6):
            no += 1
            ranjang(no, bx, y_ranjang, balik)
            meja_samping(no, bx - s*0.8, y_ranjang + s*0.55, balik)
            tiang_infus(no, bx + s*0.75, y_ranjang + s*0.45, balik)
        for i, x in enumerate((4.85, 7.35)):
            tirai((0 if balik else 2) + i + 1, x, y_dinding, arah)
    papan_pasien()


# ------------------------------------------------------------------ RUANG OBAT
def botol(g, x, y, z, r, t, m):
    g.silinder((x, y, z), (x, y, z + t*0.68), r, m, 14)
    g.silinder((x, y, z + t*0.68), (x, y, z + t*0.8), r, m, 14, r1=r*0.45)
    g.silinder((x, y, z + t*0.8), (x, y, z + t*0.9), r*0.45, m, 14)
    g.silinder((x, y, z + t*0.9), (x, y, z + t), r*0.55, M["besi_gelap"], 14)
    g.silinder((x, y, z + t*0.18), (x, y, z + t*0.46), r + 0.0015, M["kertas"], 14)


def ruang_obat():
    xb, xf = -5.41, -5.03                        # belakang & depan rak
    rak_z = [0.25, 0.70, 1.15, 1.60, 2.05]
    for no, y0 in enumerate((11.0, 12.75), 1):
        y1 = y0 + 1.6
        g = G()
        for y in (y0, y1 - 0.04):
            for x in (xb, xf - 0.04):
                g.box(x, x + 0.04, y, y + 0.04, 0, 2.3, M["kayu_tua"])
        for z in rak_z:
            g.box(xb + 0.04, xf - 0.04, y0, y1, z - 0.03, z, M["kayu"])
            g.box(xb, xb + 0.04, y0 + 0.04, y1 - 0.04, z - 0.03, z, M["kayu"])
            g.box(xf - 0.04, xf, y0 + 0.04, y1 - 0.04, z - 0.03, z, M["kayu"])
        rak = g.obj("RS_Obat_Rak_%d" % no, "RuangObat", (xb, y0, 0))
        for lv, z in enumerate(rak_z[:-1]):
            b = G()
            y = y0 + 0.14
            while y < y1 - 0.12:
                khusus = (no == 1 and lv == 2 and y0 + 0.55 < y < y0 + 1.05)
                if not khusus and random.random() > 0.15:
                    botol(b, -5.22 + random.uniform(-0.06, 0.06), y, z,
                          random.uniform(0.035, 0.055), random.uniform(0.18, 0.31),
                          M[random.choice(("coklat_botol", "coklat_botol", "hijau_botol", "putih"))])
                y += 0.13
            b.obj("RS_Obat_Botol_R%d_%d" % (no, lv + 1), "RuangObat", (-5.22, y0, z), induk=rak)

    y, z = 11.8, 1.15                            # botol KAMAR 12, di depan rak 1
    g = G()
    g.box(-5.18, -5.06, y - 0.09, y + 0.09, z, z + 0.27, M["coklat_botol"])
    g.silinder((-5.12, y, z + 0.27), (-5.12, y, z + 0.31), 0.035, M["coklat_botol"])
    g.silinder((-5.12, y, z + 0.31), (-5.12, y, z + 0.345), 0.042, M["putih"])
    g.box(-5.06, -5.057, y - 0.082, y + 0.082, z + 0.04, z + 0.22, M["putih"])
    b = g.obj("RS_Obat_Botol_Kamar12", "RuangObat", (-5.12, y, z))
    teks("RS_Obat_Teks_Kamar12", "KAMAR\n12", (-5.0555, y, z + 0.13), 0.044,
         M["tinta"], "RuangObat", "+X", b)


# ------------------------------------------------------------------ KURSI RODA
R_BESAR, R_KECIL = 0.30, 0.08


def kursi_roda(cx, cy):
    """Menghadap +Y. Induk = rangka; geser rangka untuk menjalankannya."""
    xf = lambda p: (cx + p[0], cy + p[1], p[2])
    f = G(xf)
    for s in (-1, 1):
        x = s*0.25
        f.pipa([(x, -0.09, 0.95), (x, -0.07, 0.48), (x, 0.0, 0.30)], 0.015, M["besi"])
        f.pipa([(x, -0.09, 0.95), (x, -0.19, 0.95)], 0.017, M["karet"])
        f.pipa([(x, -0.07, 0.48), (x, 0.38, 0.48), (x, 0.42, 0.22)], 0.015, M["besi"])
        f.pipa([(x, 0.0, 0.30), (x, 0.39, 0.40)], 0.013, M["besi"])
        f.pipa([(x, -0.075, 0.69), (x, 0.28, 0.69), (x, 0.30, 0.48)], 0.013, M["besi"])
        f.box(x - 0.025, x + 0.025, -0.06, 0.26, 0.70, 0.73, M["karet"])
        f.silinder((x, 0.0, 0.30), (s*0.285, 0.0, 0.30), 0.014, M["besi_gelap"])
        f.pipa([(s*0.235, 0.40, 0.38), (s*0.16, 0.56, 0.115)], 0.012, M["besi"])
        f.box(*sorted((s*0.05, s*0.20)), 0.53, 0.66, 0.095, 0.115, M["besi_gelap"])
    f.silinder((-0.25, 0.02, 0.32), (0.25, 0.02, 0.32), 0.011, M["besi"])
    f.box(-0.235, 0.235, -0.04, 0.37, 0.48, 0.51, M["jok"])
    f.box(-0.235, 0.235, -0.085, -0.055, 0.56, 0.92, M["jok"])
    rangka = f.obj("RS_KursiRoda_Rangka", "KursiRoda", (0, 0, 0))

    for s, sisi in ((-1, "Kiri"), (1, "Kanan")):
        c = (s*0.31, 0.0, R_BESAR)
        w = G(xf)
        w.torus(c, (1, 0, 0), R_BESAR - 0.022, 0.022, M["karet"])
        w.torus(c, (1, 0, 0), R_BESAR - 0.05, 0.009, M["besi"])
        w.silinder((s*0.285, 0, R_BESAR), (s*0.368, 0, R_BESAR), 0.032, M["besi_gelap"], 16)
        w.torus((s*0.362, 0, R_BESAR), (1, 0, 0), R_BESAR - 0.045, 0.008, M["besi"])
        for i in range(12):
            a = 2*math.pi*i/12
            d = (0, math.cos(a), math.sin(a))
            w.pipa([add(c, kali(d, 0.028)), add(c, kali(d, R_BESAR - 0.05))], 0.0045, M["besi"], 6)
            if i % 2 == 0:
                q = add(c, kali(d, R_BESAR - 0.047))
                w.pipa([q, (s*0.362, q[1], q[2])], 0.0045, M["besi"], 6)
        w.obj("RS_KursiRoda_Roda_" + sisi, "KursiRoda", c, rangka)

        x, y = s*0.25, 0.42
        g = G(xf)                                 # garpu (bisa berbelok di Z)
        g.silinder((x, y, 0.19), (x, y, 0.23), 0.014, M["besi"])
        g.box(x - 0.038, x + 0.038, y - 0.018, y + 0.018, 0.172, 0.19, M["besi_gelap"])
        for dx in (-0.032, 0.032):
            g.box(x + dx - 0.006, x + dx + 0.006, y - 0.012, y + 0.012, R_KECIL - 0.01, 0.172, M["besi_gelap"])
        garpu = g.obj("RS_KursiRoda_Garpu_" + sisi, "KursiRoda", (x, y, 0.19), rangka)
        k = G(xf)
        k.torus((x, y, R_KECIL), (1, 0, 0), R_KECIL - 0.018, 0.018, M["karet"], 24)
        k.silinder((x - 0.026, y, R_KECIL), (x + 0.026, y, R_KECIL), 0.02, M["besi"])
        for i in range(5):
            a = 2*math.pi*i/5
            k.pipa([(x, y, R_KECIL), (x, y + 0.048*math.cos(a), R_KECIL + 0.048*math.sin(a))],
                   0.006, M["besi"], 6)
        k.obj("RS_KursiRoda_RodaKecil_" + sisi, "KursiRoda", (x, y, R_KECIL), garpu)


# ------------------------------------------------------------------ CAHAYA
def lampu(nama, pos, watt, warna, ukuran, rot=(0, 0, 0)):
    d = bpy.data.lights.new(nama, "AREA")
    d.energy, d.color, d.size = watt, warna, ukuran
    o = bpy.data.objects.new(nama, d)
    daftar_objek(o, "Lampu_Ruang", pos)
    o.rotation_euler = rot


def cahaya():
    dingin, hangat = (0.55, 0.68, 1.0), (1.0, 0.82, 0.6)
    lampu("RS_Cahaya_Lobi", (0, 0, 3.1), 90, dingin, 3.0)
    lampu("RS_Cahaya_Bulan", (0, -5.0, 1.8), 80, dingin, 2.0, (math.radians(90), 0, 0))
    lampu("RS_Cahaya_Meja", (3.4, 2.2, 2.6), 18, hangat, 0.5)
    lampu("RS_Cahaya_Koridor_1", (0, 7.0, 3.1), 25, dingin, 1.0)
    lampu("RS_Cahaya_Koridor_2", (0, 13.0, 3.1), 16, dingin, 1.0)
    lampu("RS_Cahaya_Bangsal", (6.0, 10.0, 3.1), 130, dingin, 4.0)
    lampu("RS_Cahaya_Obat", (-3.4, 12.6, 3.0), 30, hangat, 1.0)


# ------------------------------------------------------------------ ANIMASI
def buka_pintu(nama, mulai, akhir):
    o = bpy.data.objects[nama]
    if o.get("terkunci"):
        o["terkunci"] = False
    o.rotation_euler.z = 0.0
    o.keyframe_insert("rotation_euler", index=2, frame=mulai)
    o.rotation_euler.z = math.radians(o["sudut_buka"])
    o.keyframe_insert("rotation_euler", index=2, frame=akhir)


def kedip_lampu(nomor, mulai, akhir):
    m = bpy.data.materials["RS_Mat_Lampu_%02d" % nomor]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    f = mulai
    while f <= akhir:
        b.inputs["Emission Strength"].default_value = random.choice((0.05, 0.1, 3.0, 4.0))
        b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
        f += random.randint(2, 6)


def jalankan_kursi_roda(jarak, mulai, akhir):
    """jarak (m) positif = maju (+Y). Roda berputar sesuai jarak tempuh."""
    rangka = bpy.data.objects["RS_KursiRoda_Rangka"]
    y0 = rangka.location.y
    for f in range(mulai, akhir + 1):
        d = jarak*(f - mulai)/max(1, akhir - mulai)
        rangka.location.y = y0 + d
        rangka.keyframe_insert("location", index=1, frame=f)
        for nama, r in (("Roda_", R_BESAR), ("RodaKecil_", R_KECIL)):
            for sisi in ("Kiri", "Kanan"):
                o = bpy.data.objects["RS_KursiRoda_" + nama + sisi]
                o.rotation_euler.x = -d/r
                o.keyframe_insert("rotation_euler", index=0, frame=f)


# ------------------------------------------------------------------ UTAMA
def bangun():
    bersihkan()
    POS.clear()
    siapkan_material()
    siapkan_koleksi()
    struktur()
    noda()
    pintu_masuk()
    pintu_koridor()
    meja_pendaftaran()
    kursi_tunggu(1, -3.0)
    kursi_tunggu(2, -0.4)
    papan_nama()
    jam_dinding()
    meja_perawat()
    bangsal()
    ruang_obat()
    kursi_roda(-5.02, -1.6)
    if PAKAI_LAMPU:
        cahaya()
    if ATUR_WORLD:
        w = bpy.context.scene.world or bpy.data.worlds.new("RS_World")
        bpy.context.scene.world = w
        w.use_nodes = True
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs["Color"].default_value = (0.004, 0.007, 0.018, 1.0)
    if DEMO_ANIMASI:
        buka_pintu("RS_Lobi_PintuKaca_Kiri", 1, 48)
        buka_pintu("RS_Lobi_PintuKaca_Kanan", 1, 48)
        kedip_lampu(2, 1, 120)
        jalankan_kursi_roda(1.2, 24, 96)
    print("RS: selesai membangun rumah sakit.")


bangun()
