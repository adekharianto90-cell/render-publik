"""
MOBIL MPV CHIBI (7-seater, gaya Avanza, tanpa logo) - prosedural penuh, Blender 4.5.

  blender -b -P mobil_mpv_chibi.py -- --warna merah --mode studio --still hasil.png
  blender -b -P mobil_mpv_chibi.py -- --warna silver --mode lewat --anim lewat.mp4
  blender -b -P mobil_mpv_chibi.py -- --warna hitam --mode parkir --malam --anim parkir.mp4
  blender -b -P mobil_mpv_chibi.py -- --warna putih --simpan mobil.blend

Sumbu: mobil menghadap +X, sisi KIRI mobil = +Y, aspal = Z 0.
"""
import math
import os
import sys
import argparse

try:
    import bpy
    import bmesh
    from mathutils import Vector
except ImportError:  # memungkinkan geometri diimpor/diuji tanpa Blender
    bpy = None

# ================= PENGATURAN =================
WARNA = {"silver": (0x96, 0x9D, 0xA6), "putih": (0xEE, 0xEF, 0xEC),  # silver digelapkan sendiri
         "hitam": (0x17, 0x18, 0x1B), "merah": (0xB5, 0x12, 0x1B),
         "biru": (0x1D, 0x4E, 0x89), "abu": (0x5A, 0x5F, 0x66)}  # biru/abu ditambah sendiri 24 Des
R_BAN = 0.27          # radius ban
LEBAR_BAN = 0.20
X_AS = 0.84           # posisi as roda depan/belakang (+/-)
Y_RODA = 0.60         # pusat ban kiri/kanan
R_ARCH = 0.335        # radius rumah roda
FPS = 24


# ================= MATEMATIKA =================
def interp(tabel, x):
    if x <= tabel[0][0]:
        return tabel[0][1]
    for (a, va), (b, vb) in zip(tabel, tabel[1:]):
        if x <= b:
            return va + (vb - va) * (x - a) / (b - a)
    return tabel[-1][1]


T_ATAS = [(-1.33, .84), (-1.27, .87), (-.5, .83), (.78, .79), (1.0, .745),
          (1.2, .685), (1.30, .645), (1.35, .60)]
T_LEBAR = [(-1.33, .60), (-1.24, .65), (-.9, .67), (.9, .66), (1.2, .635),
           (1.30, .605), (1.35, .565)]
T_ATAP = [(-1.30, .875), (-1.25, 1.08), (-1.17, 1.24), (-1.05, 1.315), (-.5, 1.365),
          (.05, 1.355), (.30, 1.30), (.80, .80)]


def zt(x):
    return interp(T_ATAS, x)


def lebar(x):
    return interp(T_LEBAR, x)


def zb(x):
    z = .24
    for xw in (X_AS, -X_AS):
        d = abs(x - xw)
        if d < R_ARCH:
            z = max(z, R_BAN + math.sqrt(R_ARCH ** 2 - d * d))
    return z


def ring_bodi(x):
    """Setengah penampang bodi (y>=0), dari tengah bawah ke tengah atas."""
    w, b, t = lebar(x), zb(x), zt(x)
    zc = min(max(.575 - .02 * x, b + .058), t - .092)  # garis bodi samping
    return [(0, b), (w - .06, b), (w - .015, b + .03), (w, zc - .025),
            (w + .016, zc), (w - .018, zc + .022), (w - .022, t - .062),
            (w - .07, t - .012), (w * .5, t + .012), (0, t + .02)]


def sisi_y(x, z):
    """Koordinat Y permukaan samping bodi pada (x, z)."""
    pts = ring_bodi(x)[2:8]
    if z <= pts[0][1]:
        return pts[0][0]
    for (ya, za), (yb, zb_) in zip(pts, pts[1:]):
        if za <= z <= zb_ and zb_ > za:
            return ya + (yb - ya) * (z - za) / (zb_ - za)
    return pts[-1][0]


# ================= PEMBUAT MESH (tanpa bpy) =================
BAGIAN = []  # dict: nama, v, f, mats (nama material per face), induk


def tambah(nama, v, f, mat, induk="MPV_Root"):
    mats = mat if isinstance(mat, list) else [mat] * len(f)
    BAGIAN.append(dict(nama=nama, v=v, f=f, mats=mats, induk=induk))


def kotak(nama, c, s, mat, induk="MPV_Root", bevel=0.0):
    """Kotak; bevel>0 menghasilkan sudut terpangkas."""
    cx, cy, cz = c
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    if bevel <= 0:
        v = [(cx + i * hx, cy + j * hy, cz + k * hz)
             for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
        f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    else:
        b = bevel
        ring = [(-hx + b, -hy), (hx - b, -hy), (hx, -hy + b), (hx, hy - b),
                (hx - b, hy), (-hx + b, hy), (-hx, hy - b), (-hx, -hy + b)]
        v = []
        for z, k in ((-hz, b), (-hz + b, 0), (hz - b, 0), (hz, b)):
            for x, y in ring:
                v.append((cx + x * (hx - k) / hx, cy + y * (hy - k) / hy, cz + z))
        f = [(r * 8 + i, r * 8 + (i + 1) % 8, (r + 1) * 8 + (i + 1) % 8, (r + 1) * 8 + i)
             for r in range(3) for i in range(8)]
        f += [tuple(range(7, -1, -1)), tuple(range(24, 32))]
    tambah(nama, v, f, mat, induk)


def pelat(nama, yz, x0, x1, mat, induk="MPV_Root"):
    """Poligon pada bidang YZ, diberi tebal dari x0 ke x1 (untuk wajah depan/belakang)."""
    n = len(yz)
    v = [(x0, y, z) for y, z in yz] + [(x1, y, z) for y, z in yz]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    f += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    tambah(nama, v, f, mat, induk)


def pita_sisi(nama, garis, tebal, mat, sisi, timbul=.006):
    """Pita tipis menempel mengikuti permukaan samping. garis = [(x, z), ...]."""
    pts = []
    for (xa, za), (xb, zb_) in zip(garis, garis[1:]):
        for i in range(12):
            pts.append((xa + (xb - xa) * i / 12, za + (zb_ - za) * i / 12))
    pts.append(garis[-1])
    v, f = [], []
    for i, (x, z) in enumerate(pts):
        xa, za = pts[max(i - 1, 0)]
        xb, zb_ = pts[min(i + 1, len(pts) - 1)]
        L = math.hypot(xb - xa, zb_ - za)
        nx, nz = -(zb_ - za) / L * tebal / 2, (xb - xa) / L * tebal / 2
        for dx, dz in ((nx, nz), (-nx, -nz)):
            v.append((x + dx, sisi * (sisi_y(x + dx, z + dz) + timbul), z + dz))
    for i in range(len(pts) - 1):
        a = i * 2
        f.append((a, a + 1, a + 3, a + 2))
    tambah(nama, v, f, mat)


def silinder_y(nama, c, profil, mat, induk, seg=64):
    """Benda putar pada sumbu Y. profil = [(y, radius), ...]."""
    cx, cy, cz = c
    v, f = [], []
    for y, r in profil:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v.append((cx + r * math.sin(a), cy + y, cz - r * math.cos(a)))
    for k in range(len(profil) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            f.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
    f.append(tuple(range(seg - 1, -1, -1)))
    f.append(tuple(range((len(profil) - 1) * seg, len(profil) * seg)))
    tambah(nama, v, f, mat, induk)


# ---------------- bodi bawah ----------------
def buat_bodi():
    xs = {-1.33, -1.31, -1.27, 1.27, 1.31, 1.35, -.02, .80, -1.28, .76}
    xs.update(-1.33 + 2.68 * i / 60 for i in range(61))
    for xw in (X_AS, -X_AS):
        xs.update(xw - R_ARCH * math.cos(math.pi * i / 24) for i in range(25))
    xs = sorted(xs)
    xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 1e-4]
    n_half = 10
    v, rings = [], []
    for x in xs:
        half = ring_bodi(x)
        ring = [(x, y, z) for y, z in half] + [(x, -y, z) for y, z in half[-2:0:-1]]
        rings.append(len(v))
        v += ring
    n = 2 * n_half - 2
    f, m = [], []
    for k in range(len(xs) - 1):
        xm = (xs[k] + xs[k + 1]) / 2
        for i in range(n):
            j = (i + 1) % n
            f.append((rings[k] + i, rings[k] + j, rings[k + 1] + j, rings[k + 1] + i))
            seg = i if i < n_half - 1 else n - 1 - i  # indeks segmen setengah
            if seg <= 1:
                m.append("Hitam")                       # kolong & side skirt
            elif seg >= 7 and -1.26 < xm < .76:
                m.append("Interior")                    # lantai kabin
            else:
                m.append("Cat")
    f.append(tuple(rings[0] + i for i in range(n)))
    f.append(tuple(rings[-1] + i for i in range(n - 1, -1, -1)))
    m += ["Cat", "Cat"]
    tambah("MPV_Bodi", v, f, m)


# ---------------- kabin & kaca ----------------
def buat_kabin():
    xs = {-1.30, -1.25, -1.245, -1.17, -1.12, -1.09, -1.05, -.62, -.55, -.07, .01,
          .05, .30, .32, .74, .80}
    xs.update(-1.30 + 2.10 * i / 42 for i in range(43))
    xs = sorted(xs)
    xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 1e-4]
    TT = [0, .07, .35, .62, .84, 1.0]
    FR = [1, .86, .45, 0, -.45, -.86, -1]
    v, rings = [], []
    for x in xs:
        base, gw = zt(x) - .015, lebar(x) - .075
        atap = max(interp(T_ATAP, x), base + .02)
        wt = gw - .14 * min((atap - base) / .55, 1)
        kiri = [(x, gw + (wt - gw) * t, base + (atap - base) * t) for t in TT]
        top = [(x, wt * s, atap + .03 * (1 - s * s) * min((atap - base) / .3, 1)) for s in FR[1:-1]]
        kanan = [(x, -y, z) for _, y, z in reversed(kiri)]
        rings.append(len(v))
        v += kiri + top + kanan
    n = len(TT) * 2 + len(FR) - 2
    f, m = [], []
    ns = len(TT) - 1
    for k in range(len(xs) - 1):
        xm = (xs[k] + xs[k + 1]) / 2
        for i in range(n - 1):
            f.append((rings[k] + i, rings[k] + i + 1, rings[k + 1] + i + 1, rings[k + 1] + i))
            if i < ns or i >= n - 1 - ns:                  # sisi
                t = i if i < ns else n - 2 - i
                if t == 4:
                    mat = "Cat"                            # rel atap & pilar A
                elif xm < -1.09:
                    mat = "Cat"                            # pilar D
                elif t == 0:
                    mat = "Hitam"                          # list bawah kaca
                elif -.07 < xm < .01 or -.62 < xm < -.55:
                    mat = "Hitam"                          # pilar B & C
                elif xm > .74:
                    mat = "Hitam"
                else:
                    mat = "Kaca"                           # 3 bidang jendela
            else:                                          # atap/kaca depan-belakang
                col = i - ns
                tengah = 0 < col < len(FR) - 2
                kaca = .32 < xm < .74 or -1.245 < xm < -1.12
                mat = "Kaca" if (tengah and kaca) else "Cat"
            m.append(mat)
    for k, rev in ((0, False), (len(xs) - 1, True)):
        idx = [rings[k] + i for i in range(n)]
        f.append(tuple(reversed(idx) if rev else idx))
        m.append("Cat")
    tambah("MPV_Kabin", v, f, m)


def buat_interior():
    baris = [(.14, [-.27, .27]), (-.40, [-.32, 0, .32]), (-.88, [-.25, .25])]
    no = 0
    for x, ys in baris:
        lantai = zt(x) + .012
        for y in ys:
            no += 1
            kotak(f"MPV_Kursi{no}_Dudukan", (x + .06, y, lantai + .04), (.22, .22, .09), "Kursi", bevel=.025)
            kotak(f"MPV_Kursi{no}_Sandaran", (x - .05, y, lantai + .17), (.09, .22, .24), "Kursi", bevel=.025)
            kotak(f"MPV_Kursi{no}_Headrest", (x - .05, y, lantai + .33), (.08, .13, .10), "Kursi", bevel=.025)
    kotak("MPV_Dashboard", (.50, 0, .835), (.20, 1.0, .09), "Interior", bevel=.03)
    # setir kanan (Indonesia)
    pts, v, f = 24, [], []
    for r in (.10, .075):
        for i in range(pts):
            a = 2 * math.pi * i / pts
            v.append((.36 - .03 * math.cos(a), -.27 + r * math.sin(a), .91 + r * math.cos(a)))
    for i in range(pts):
        j = (i + 1) % pts
        f.append((i, j, j + pts, i + pts))
    tambah("MPV_Setir", v, f, "Hitam")
    kotak("MPV_Setir_Batang", (.43, -.27, .825), (.10, .03, .03), "Hitam")


# ---------------- wajah depan ----------------
def buat_depan():
    X = 1.35
    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        mir = lambda pts: [(s * y, z) for y, z in pts]
        pelat(f"MPV_LampuDepan_Rumah_{nm}",
              mir([(.17, .485), (.46, .50), (.505, .573), (.19, .545)]), X - .004, X + .012, "Hitam")
        pelat(f"MPV_LampuDepan_{nm}",
              mir([(.20, .508), (.445, .522), (.485, .557), (.22, .532)]), X + .012, X + .020, "LampuDepan")
        pelat(f"MPV_Foglamp_Rumah_{nm}",
              mir([(.39, .28), (.50, .30), (.50, .40), (.42, .39)]), X - .004, X + .012, "Hitam")
        pelat(f"MPV_Foglamp_{nm}",
              mir([(.425, .325), (.475, .33), (.475, .365), (.43, .362)]), X + .012, X + .020, "Foglamp")
    pelat("MPV_Gril", [(-.17, .49), (.17, .49), (.19, .545), (-.19, .545)], X - .004, X + .010, "Hitam")
    pelat("MPV_Gril_Bilah", [(-.165, .512), (.165, .512), (.165, .522), (-.165, .522)], X + .010, X + .016, "Krom")
    pelat("MPV_Airdam", [(-.37, .275), (.37, .275), (.28, .445), (-.28, .445)], X - .004, X + .014, "Hitam")
    for i, z in enumerate((.32, .365, .41)):
        w = .34 - .54 * (z - .275) - .03
        pelat(f"MPV_Airdam_Kisi{i}", [(-w, z), (w, z), (w, z + .012), (-w, z + .012)],
              X + .014, X + .020, "Interior")
    pelat("MPV_Splitter", [(-.45, .25), (.45, .25), (.42, .275), (-.42, .275)], X - .004, X + .03, "Krom")


# ---------------- belakang ----------------
def buat_belakang():
    X = -1.33
    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        mir = lambda pts: [(s * y, z) for y, z in pts]
        pelat(f"MPV_LampuBelakang_{nm}",
              mir([(.17, .715), (.54, .735), (.545, .80), (.40, .775), (.17, .75)]),
              X - .016, X + .004, "LampuBelakang")
    pelat("MPV_LampuBelakang_Sambung", [(-.17, .725), (.17, .725), (.17, .74), (-.17, .74)],
          X - .010, X + .004, "Hitam")
    pts = [(-.50, .665), (-.30, .665), (-.22, .60), (.22, .60), (.30, .665), (.50, .665)]
    for i, ((ya, za), (yb, zb_)) in enumerate(zip(pts, pts[1:])):
        pelat(f"MPV_Bagasi_Garis{i}", [(ya, za), (yb, zb_), (yb, zb_ + .012), (ya, za + .012)],
              X - .006, X + .004, "Hitam")
    pelat("MPV_PlatKosong", [(-.17, .48), (.17, .48), (.17, .565), (-.17, .565)], X - .008, X + .004, "Putih")
    pelat("MPV_Bumper_Belakang", [(-.48, .26), (.48, .26), (.50, .41), (-.50, .41)], X - .02, X + .004, "Hitam")


# ---------------- samping ----------------
def buat_samping():
    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        pita_sisi(f"MPV_GarisBodi_{nm}", [(-1.22, .690), (-.3, .675), (.45, .672), (1.10, .668)],
                  .010, "Garis", s)
        for i, x in enumerate((.43, -.035, -.44)):
            pita_sisi(f"MPV_CelahPintu{i}_{nm}", [(x, .33), (x, zt(x) - .065)], .007, "Hitam", s, .004)
        for i, x in enumerate((.06, -.36)):
            z = .735
            y = sisi_y(x, z)
            kotak(f"MPV_Handle{i}_{nm}", (x, s * (y + .012), z), (.12, .028, .032), "Krom", bevel=.008)
        # fender arch hitam
        for xw, ab in ((X_AS, "Depan"), (-X_AS, "Belakang")):
            v, f, N = [], [], 40
            a0 = math.asin((.245 - R_BAN) / R_ARCH)
            for i in range(N + 1):
                a = a0 + (math.pi - 2 * a0) * i / N
                for r, off in ((R_ARCH - .004, -.01), (R_ARCH, .024), (R_ARCH + .04, .018), (R_ARCH + .048, -.01)):
                    x, z = xw + r * math.cos(a), R_BAN + r * math.sin(a)
                    v.append((x, s * (sisi_y(x, z) + off), z))
            for i in range(N):
                for k in range(3):
                    q = i * 4 + k
                    f.append((q, q + 1, q + 5, q + 4))
            tambah(f"MPV_Fender{ab}_{nm}", v, f, "Hitam")
        # spion: tangkai menempel di pintu, rumah spion, kaca
        x, z = .55, .815
        y0 = sisi_y(x, .74)
        kotak(f"MPV_Spion_Tangkai_{nm}", (x, s * (y0 + .035), .775), (.06, .11, .035), "Hitam", bevel=.01)
        kotak(f"MPV_Spion_{nm}", (x, s * (y0 + .13), z), (.10, .15, .10), "Cat", bevel=.03)
        kotak(f"MPV_Spion_Kaca_{nm}", (x - .053, s * (y0 + .13), z), (.008, .11, .065), "Krom")


def buat_bawah():
    # sasis menutup celah rumah roda; bagian atasnya tertanam ke bodi
    kotak("MPV_Sasis", (0, 0, .43), (2.0, .92, .40), "Hitam", bevel=.04)
    for x, ab in ((X_AS, "Depan"), (-X_AS, "Belakang")):
        silinder_y(f"MPV_As_{ab}", (x, 0, R_BAN), [(-.53, .035), (.53, .035)], "Hitam", "MPV_Root", 16)


# ---------------- roda (koordinat lokal terhadap pusat roda) ----------------
def buat_roda():
    hw = LEBAR_BAN / 2
    for x, ab in ((X_AS, "Depan"), (-X_AS, "Belakang")):
        for s, nm in ((1, "Kiri"), (-1, "Kanan")):
            induk = f"MPV_Roda_{ab}{nm}"
            p = lambda prof: [(s * y, r) for y, r in prof]
            silinder_y(f"{induk}_Ban", (0, 0, 0), p([
                (-hw, .19), (-hw, .245), (-hw + .03, R_BAN), (-.035, R_BAN), (-.03, .258),
                (-.015, .258), (-.01, R_BAN), (.01, R_BAN), (.015, .258), (.03, .258),
                (.035, R_BAN), (hw - .03, R_BAN), (hw, .245), (hw, .19)]), "Ban", induk)
            # cakram velg gelap, tertanam di ban
            silinder_y(f"{induk}_VelgDasar", (0, 0, 0), p([(hw - .02, .195), (hw + .004, .192)]), "VelgGelap", induk, 40)
            # bibir velg perak (cincin)
            N, v, f = 48, [], []
            for y, r in ((hw, .195), (hw + .018, .19), (hw + .018, .165), (hw, .16)):
                for i in range(N):
                    a = 2 * math.pi * i / N
                    v.append((r * math.sin(a), s * y, -r * math.cos(a)))
            for k in range(3):
                for i in range(N):
                    j = (i + 1) % N
                    f.append((k * N + i, k * N + j, (k + 1) * N + j, (k + 1) * N + i))
            tambah(f"{induk}_Bibir", v, f, "Velg", induk)
            # 5 palang ganda two-tone
            for k in range(5):
                for d, mat in ((-.13, "Velg"), (.13, "Krom")):
                    a = 2 * math.pi * k / 5 + d
                    u = (math.sin(a), math.cos(a))
                    t = (u[1], -u[0])
                    v = []
                    for y in (hw, hw + .016):
                        for r, lb in ((.035, .012), (.17, .017)):
                            for side in (-1, 1):
                                v.append((u[0] * r + t[0] * lb * side, s * y, u[1] * r + t[1] * lb * side))
                    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
                    tambah(f"{induk}_Palang{k}{'a' if d < 0 else 'b'}", v, f, mat, induk)
            silinder_y(f"{induk}_Hub", (0, 0, 0), p([(hw, .055), (hw + .025, .05), (hw + .032, .025)]), "Velg", induk, 32)


def bangun_geometri():
    BAGIAN.clear()
    buat_bodi(); buat_kabin(); buat_interior(); buat_depan()
    buat_belakang(); buat_samping(); buat_bawah(); buat_roda()
    return BAGIAN


# ================= BLENDER =================
def lin(c):
    def f(u):
        u /= 255
        return u / 12.92 if u <= .04045 else ((u + .055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def material(nama, rgb, rough=.5, metal=0.0, alpha=1.0, emisi=None, kuat=0.0, coat=0.0):
    m = bpy.data.materials.new("MPV_" + nama)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(rgb)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Coat Weight"].default_value = coat
    if emisi:
        b.inputs["Emission Color"].default_value = lin(emisi)
        b.inputs["Emission Strength"].default_value = kuat
    if alpha < 1:
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = False
    m.diffuse_color = lin(rgb)
    return m


def set_warna(nama):
    """Ganti warna cat: 'silver', 'putih', 'hitam', 'merah'."""
    m = bpy.data.materials["MPV_Cat"]
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(WARNA[nama])
    b.inputs["Metallic"].default_value = {"silver": .75, "putih": .05, "hitam": .3, "merah": .25, "biru": .3, "abu": .5}[nama]
    m.diffuse_color = lin(WARNA[nama])


def buat_material(malam):
    M = {
        "Cat": material("Cat", WARNA["silver"], .30, .5, coat=.6),
        "Hitam": material("Hitam", (22, 23, 26), .45),
        "Interior": material("Interior", (52, 54, 60), .8),
        "Kursi": material("Kursi", (128, 122, 116), .85),
        "Kaca": material("Kaca", (30, 45, 58), .06, .0, alpha=.55),
        "Krom": material("Krom", (205, 208, 212), .22, .9),
        "Garis": material("Garis", (70, 72, 76), .3, .6),
        "Putih": material("Putih", (225, 225, 220), .5),
        "Ban": material("Ban", (26, 26, 28), .9),
        "Velg": material("Velg", (195, 199, 205), .28, .85),
        "VelgGelap": material("VelgGelap", (40, 42, 47), .35, .7),
        "LampuDepan": material("LampuDepan", (235, 242, 255), .15, emisi=(255, 246, 225),
                               kuat=6.0 if malam else .25),
        "Foglamp": material("Foglamp", (240, 230, 190), .2, emisi=(255, 225, 150),
                            kuat=3.0 if malam else .1),
        "LampuBelakang": material("LampuBelakang", (150, 8, 12), .2, emisi=(255, 20, 20),
                                  kuat=2.5 if malam else .15),
    }
    return M


def objek_kosong(nama, induk=None, lokasi=(0, 0, 0)):
    o = bpy.data.objects.new(nama, None)
    bpy.context.collection.objects.link(o)
    o.parent = induk
    o.location = lokasi
    o.empty_display_size = .15
    return o


def buat_objek(d, M, induk):
    me = bpy.data.meshes.new(d["nama"])
    me.from_pydata(d["v"], [], d["f"])
    dipakai = list(dict.fromkeys(d["mats"]))
    for n in dipakai:
        me.materials.append(M[n])
    for poly, n in zip(me.polygons, d["mats"]):
        poly.material_index = dipakai.index(n)
        poly.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.set_sharp_from_angle(angle=math.radians(32))
    o = bpy.data.objects.new(d["nama"], me)
    bpy.context.collection.objects.link(o)
    o.parent = induk
    return o


def buat_mobil(malam=False):
    """Buat mobil lengkap; kembalikan (root, roda, kemudi)."""
    M = buat_material(malam)
    root = objek_kosong("MPV_Root")
    induk = {"MPV_Root": root}
    roda, kemudi = [], []
    for x, ab in ((X_AS, "Depan"), (-X_AS, "Belakang")):
        for s, nm in ((1, "Kiri"), (-1, "Kanan")):
            if ab == "Depan":
                k = objek_kosong(f"MPV_Kemudi_{nm}", root, (x, s * Y_RODA, R_BAN))
                r = objek_kosong(f"MPV_Roda_{ab}{nm}", k)
                kemudi.append(k)
            else:
                r = objek_kosong(f"MPV_Roda_{ab}{nm}", root, (x, s * Y_RODA, R_BAN))
            induk[f"MPV_Roda_{ab}{nm}"] = r
            roda.append(r)
    for d in bangun_geometri():
        buat_objek(d, M, induk[d["induk"]])
    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        L = bpy.data.lights.new(f"MPV_Spot_{nm}", "SPOT")
        L.energy = 110 if malam else 0
        L.color = (1.0, .92, .76)
        L.spot_size = math.radians(48)
        L.spot_blend = .5
        L.shadow_soft_size = .04
        o = bpy.data.objects.new(L.name, L)
        bpy.context.collection.objects.link(o)
        o.parent = root
        o.location = (1.40, s * .34, .53)
        o.rotation_euler = (0, -math.radians(90 - 11), 0)
    return root, roda, kemudi


# ---------------- jalan ----------------
def benda_jalan(nama, c, s, mat):
    awal = len(BAGIAN)
    kotak(nama, c, s, "x")
    d = BAGIAN.pop(awal)
    d["mats"] = ["x"] * len(d["f"])
    buat_objek(d, {"x": mat}, None)


def buat_jalan():
    aspal = material("Jalan_Aspal", (26, 26, 28), .93)  # aspal hitam hukum 6, diedit sendiri
    marka = material("Jalan_Marka", (225, 225, 210), .7)
    beton = material("Jalan_Trotoar", (150, 145, 135), .9)
    benda_jalan("Jalan_Aspal", (0, .9, -.05), (60, 5.9, .10), aspal)      # y -2.05 .. 3.85
    for i in range(-20, 21):
        benda_jalan(f"Jalan_Marka{i}", (i * 1.4, 0, .0005), (.7, .07, .001), marka)
    benda_jalan("Jalan_GarisTepiKiri", (0, 2.0, .0005), (60, .06, .001), marka)
    benda_jalan("Jalan_GarisTepiKanan", (0, -1.95, .0005), (60, .06, .001), marka)
    benda_jalan("Jalan_Kanstin", (0, 3.93, .01), (60, .16, .22), beton)
    benda_jalan("Jalan_Trotoar", (0, 4.8, 0), (60, 1.58, .20), beton)
    benda_jalan("Jalan_Tanah", (0, -3.55, -.06), (60, 3.0, .10), beton)


# ---------------- gerak ----------------
LAJUR_Y = 1.0     # pusat lajur kiri
PARKIR_Y = 2.75   # pusat mobil saat parkir


def halus(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def lintasan(mode, n):
    """Daftar (x_root, y_root, heading, jarak_tempuh, sudut_kemudi) per frame."""
    wb = 2 * X_AS
    hasil, jarak, lama = [], 0.0, None
    for i in range(n):
        u = i / (n - 1)
        if mode == "parkir":
            xr = -10 + 10 * (1 - (1 - u) ** 2)          # as belakang: melambat lalu berhenti
            f = lambda x: LAJUR_Y + (PARKIR_Y - LAJUR_Y) * halus((x + 10) / 10)
        elif mode == "mundur":
            xr = 0.3 - 2.4 * (3 * u * u - 2 * u ** 3)
            f = lambda x: LAJUR_Y
        else:  # lewat
            xr = -7 + 13 * u
            f = lambda x: LAJUR_Y
        e = 1e-3
        d1 = (f(xr + e) - f(xr - e)) / (2 * e)
        d2 = (f(xr + e) - 2 * f(xr) + f(xr - e)) / (e * e)
        h = math.atan(d1)
        yr = f(xr)
        if lama is not None:
            dx, dy = xr - lama[0], yr - lama[1]
            jarak += math.copysign(math.hypot(dx, dy), dx) if (dx or dy) else 0
        lama = (xr, yr)
        kurva = d2 / (1 + d1 * d1) ** 1.5
        hasil.append((xr + X_AS * math.cos(h), yr + X_AS * math.sin(h), h, jarak, math.atan(wb * kurva)))
    return hasil


def animasikan(root, roda, kemudi, mode, detik):
    sc = bpy.context.scene
    n = int(detik * FPS)
    sc.frame_start, sc.frame_end = 1, n
    for i, (x, y, h, s, delta) in enumerate(lintasan(mode, n)):
        fr = i + 1
        root.location = (x, y, 0)
        root.rotation_euler = (0, 0, h)
        root.keyframe_insert("location", frame=fr)
        root.keyframe_insert("rotation_euler", frame=fr)
        for r in roda:                       # sudut putar = jarak / radius
            r.rotation_euler = (0, s / R_BAN, 0)
            r.keyframe_insert("rotation_euler", frame=fr)
        for k in kemudi:
            k.rotation_euler = (0, 0, delta)
            k.keyframe_insert("rotation_euler", frame=fr)


# ---------------- adegan ----------------
def matahari(nama, energi, warna, rot):
    L = bpy.data.lights.new(nama, "SUN")
    L.energy, L.color, L.angle = energi, warna, math.radians(8)
    o = bpy.data.objects.new(nama, L)
    bpy.context.collection.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in rot)


def siapkan_adegan(mode, malam):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Langit")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = lin((14, 20, 42) if malam else (170, 208, 240))
    bg.inputs["Strength"].default_value = .7
    if malam:
        matahari("Bulan", .25, (.55, .65, 1.0), (40, 25, 30))
    else:
        matahari("Matahari", 2.6, (1.0, .95, .88), (48, 0, 35))
        matahari("Pengisi", .8, (.75, .85, 1.0), (60, 0, -65))

    cam = bpy.data.cameras.new("Kamera")
    cam.sensor_fit = "VERTICAL"
    cam.sensor_height = 36
    # (posisi, target, lensa)
    pos, tgt, cam.lens = {
        "studio": ((7.0, -5.4, 2.7), (0.0, LAJUR_Y, .58), 58),
        "lewat": ((3.5, -10.0, 2.6), (0.0, LAJUR_Y, .75), 45),
        "parkir": ((9.5, -5.5, 3.6), (0.0, 2.3, .5), 44),
        "mundur": ((6.0, -9.0, 3.0), (0.0, LAJUR_Y, .6), 42),
    }[mode]
    o = bpy.data.objects.new("Kamera", cam)
    bpy.context.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o

    try:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 48
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.view_settings.view_transform = "Standard"


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--warna", choices=list(WARNA), default="silver")
    ap.add_argument("--mode", choices=["studio", "lewat", "parkir", "mundur"], default="studio")
    ap.add_argument("--malam", action="store_true")
    ap.add_argument("--detik", type=float, default=5.0)
    ap.add_argument("--still", help="render satu gambar PNG")
    ap.add_argument("--frame", type=int, help="frame untuk --still")
    ap.add_argument("--anim", help="render animasi MP4")
    ap.add_argument("--simpan", help="simpan file .blend")
    a = ap.parse_args(argv)

    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)

    root, roda, kemudi = buat_mobil(a.malam)
    set_warna(a.warna)
    buat_jalan()
    siapkan_adegan(a.mode, a.malam)
    if a.mode == "studio":
        root.location = (0, LAJUR_Y, 0)
    else:
        animasikan(root, roda, kemudi, a.mode, a.detik)

    sc = bpy.context.scene
    if a.simpan:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.simpan))
    if a.still:
        sc.frame_set(a.frame or (sc.frame_end if a.mode == "parkir" else (sc.frame_start + sc.frame_end) // 2)
                     if a.mode != "studio" else 1)
        sc.render.image_settings.file_format = "PNG"
        sc.render.filepath = os.path.abspath(a.still)
        bpy.ops.render.render(write_still=True)
    if a.anim:
        sc.render.image_settings.file_format = "FFMPEG"
        sc.render.ffmpeg.format = "MPEG4"
        sc.render.ffmpeg.codec = "H264"
        sc.render.ffmpeg.constant_rate_factor = "HIGH"
        sc.render.filepath = os.path.abspath(a.anim)
        bpy.ops.render.render(animation=True)


if __name__ == "__main__" and bpy is not None:
    main()
