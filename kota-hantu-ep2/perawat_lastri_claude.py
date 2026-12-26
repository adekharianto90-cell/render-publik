# -*- coding: utf-8 -*-
"""
PERAWAT LASTRI - karakter kartun 3D (perawat rumah sakit Indonesia 1990-an)
Untuk animasi horor vertikal. Blender 4.5, prosedural, tanpa file luar.

Cara pakai:
  Blender > Scripting > buka file ini > Run Script
  headless :  blender -b -P perawat_lastri.py -- render

Sumbu : Z ke atas, Lastri menghadap -Y, sisi kirinya +X. Satuan meter.
Asal  : di lantai, di antara kedua kaki.

Pose siap pakai (frame=None hanya memasang pose, frame=angka juga memberi keyframe):
  pose_berdiri_nampan(frame)
  pose_santai(frame)                        tangan di samping, nampan disembunyikan
  pose_melangkah(fase, frame, nampan, maju) fase 0..1 = satu siklus (dua langkah)
  pose_menoleh(derajat, frame)              + ke kiri Lastri, - ke kanan
  pose_mulut(buka, bentuk, frame)           buka 0..1 ; bentuk "A", "O", "I"
  pose_kedip(tutup, frame)
  animasi_jalan(mulai, selesai)
  animasi_dialog(mulai, selesai)
"""
import math
import sys
import random
import numpy as np

try:
    import bpy
    from mathutils import Matrix
except ImportError:            # geometri tetap bisa dihitung di luar Blender
    bpy = None
    Matrix = None

P = "LASTRI_"
PI = math.pi

# ------------------------------------------------------------------ ukuran utama
KC = np.array([0.0, 0.0, 1.270])          # pusat kepala
KR = np.array([0.255, 0.240, 0.245])      # jari-jari kepala
HR = KR * 1.060                           # permukaan luar rambut

BAHU_X, BAHU_Z = 0.138, 0.938
PANJANG_LA, PANJANG_LB = 0.168, 0.158     # lengan atas, lengan bawah
PINGGUL_X, PINGGUL_Z = 0.060, 0.660
LUTUT_Z, PERGELANGAN_KAKI_Z = 0.375, 0.090
L_PAHA = PINGGUL_Z - LUTUT_Z
L_BETIS = LUTUT_Z - PERGELANGAN_KAKI_Z

NAMPAN_HX, NAMPAN_HY = 0.170, 0.092       # setengah lebar, setengah dalam
PG_NAMPAN = np.array([0.156, -0.172, 0.792])   # pergelangan kiri saat memegang
NAMPAN_C = np.array([0.0, -0.213, PG_NAMPAN[2] + 0.0125])  # tengah alas bawah

# ------------------------------------------------------------------ warna (sRGB)
WARNA = {
    "kulit":   ((0.95, 0.96, 0.95), 0.92),   # putih menyala
    "hitam":   ((0.015, 0.012, 0.015), 0.0),
    "rambut":  ((0.055, 0.045, 0.055), 0.04),
    "rongga":  ((0.10, 0.015, 0.025), 0.35),
    "kilau":   ((1.0, 1.0, 1.0), 1.0),
    "seragam": ((0.58, 0.80, 0.78), 0.24),   # hijau toska lembut
    "motif":   ((0.34, 0.58, 0.60), 0.12),
    "putih":   ((0.94, 0.94, 0.90), 0.38),   # topi, celemek
    "jahit":   ((0.66, 0.69, 0.70), 0.12),
    "merah":   ((0.80, 0.03, 0.05), 0.40),
    "stoking": ((0.90, 0.88, 0.84), 0.16),
    "sepatu":  ((0.88, 0.87, 0.83), 0.14),
    "sol":     ((0.16, 0.14, 0.14), 0.0),
    "logam":   ((0.62, 0.66, 0.70), 0.10),
    "botol":   ((0.55, 0.26, 0.07), 0.15),
    "label":   ((0.93, 0.89, 0.72), 0.15),
    "pil":     ((0.93, 0.45, 0.50), 0.20),
}


# ====================================================================
# 1. ALAT GEOMETRI (numpy murni)
# ====================================================================
class Bagian:
    """Satu objek: titik, muka, material per muka, bobot tulang, shape key."""

    def __init__(self, nama, grup, v, f, mat, bobot, outline=0.0, halus=True):
        self.nama = P + nama
        self.grup = grup
        self.v = np.array(v, float)
        self.f = [tuple(q) for q in f]
        mats = [mat] if isinstance(mat, str) else list(mat[0])
        self.mats = mats
        self.fm = [0] * len(self.f) if isinstance(mat, str) else list(mat[1])
        if isinstance(bobot, str):
            bobot = {bobot: np.ones(len(self.v))}
        self.bobot = bobot
        self.keys = {}
        self.outline = outline
        self.halus = halus


def gabung(daftar):
    v, f, n = [], [], 0
    for vv, ff in daftar:
        v.extend(vv)
        f.extend([tuple(i + n for i in q) for q in ff])
        n += len(vv)
    return np.array(v, float), f


def volume(v, f):
    s = 0.0
    for q in f:
        for i in range(1, len(q) - 1):
            s += np.dot(v[q[0]], np.cross(v[q[i]], v[q[i + 1]]))
    return s / 6.0


def keluar(v, f):
    """Pastikan normal benda tertutup menghadap keluar."""
    v = np.array(v, float)
    c = v.mean(axis=0)
    if volume(v - c, f) < 0:
        f = [tuple(reversed(q)) for q in f]
    return v, f


def loft(cincin, tutup_awal=True, tutup_akhir=True):
    """Sambung cincin-cincin titik (jumlah sama) menjadi permukaan."""
    n = len(cincin[0])
    v = [p for c in cincin for p in c]
    f = []
    for r in range(len(cincin) - 1):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    if tutup_awal:
        f.append(tuple(reversed(range(n))))
    if tutup_akhir:
        f.append(tuple((len(cincin) - 1) * n + i for i in range(n)))
    return np.array(v, float), f


def lempeng(luar, dalam):
    """Benda padat dari dua kisi titik [baris][kolom] yang sejajar."""
    A, B = np.array(luar, float), np.array(dalam, float)
    nr, nc = A.shape[:2]
    v = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)])
    n = nr * nc
    f = []
    for r in range(nr - 1):
        for c in range(nc - 1):
            a = r * nc + c
            f.append((a, a + 1, a + nc + 1, a + nc))
            f.append((n + a, n + a + nc, n + a + nc + 1, n + a + 1))
    tepi = ([c for c in range(nc)] + [r * nc + nc - 1 for r in range(1, nr)]
            + [(nr - 1) * nc + c for c in range(nc - 2, -1, -1)]
            + [r * nc for r in range(nr - 2, 0, -1)])
    for i, a in enumerate(tepi):
        b = tepi[(i + 1) % len(tepi)]
        f.append((b, a, a + n, b + n))
    return keluar(v, f)


def bingkai(t):
    t = t / np.linalg.norm(t)
    acu = np.array([0, 0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(acu, t)
    a /= np.linalg.norm(a)
    return a, np.cross(t, a)


def tabung(titik, jari, n=14, bulat=True, buka=False):
    """Tabung mengikuti garis; ujung membulat bila bulat=True."""
    titik = [np.array(p, float) for p in titik]
    jari = list(jari) if np.iterable(jari) else [jari] * len(titik)
    arah = []
    for i in range(len(titik)):
        t = titik[min(i + 1, len(titik) - 1)] - titik[max(i - 1, 0)]
        arah.append(t / np.linalg.norm(t))
    a, b = bingkai(arah[0])
    pusat, rr, fr = [], [], []
    for p, t, r in zip(titik, arah, jari):
        a = a - t * np.dot(a, t)
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        pusat.append(p)
        rr.append(r)
        fr.append((a.copy(), b.copy()))
    if bulat:
        for k in (1, 2, 3):
            s = k / 3.6
            pusat.insert(0, titik[0] - arah[0] * jari[0] * math.sin(s * PI / 2))
            rr.insert(0, jari[0] * math.cos(s * PI / 2))
            fr.insert(0, fr[0])
        if not buka:
            for k in (1, 2, 3):
                s = k / 3.6
                pusat.append(titik[-1] + arah[-1] * jari[-1] * math.sin(s * PI / 2))
                rr.append(jari[-1] * math.cos(s * PI / 2))
                fr.append(fr[-1])
    cincin = [[p + (x * math.cos(2 * PI * i / n) + y * math.sin(2 * PI * i / n)) * r
               for i in range(n)] for p, r, (x, y) in zip(pusat, rr, fr)]
    return keluar(*loft(cincin, True, not buka))


def bulatan(c, r, nu=24, nv=16, e=1.0):
    """Elipsoid; e<1 membuatnya agak kotak (superelipsoid)."""
    def pw(x):
        return math.copysign(abs(x) ** e, x)
    cincin = []
    for j in range(1, nv):
        t = PI * j / nv
        cincin.append([np.array(c) + np.array(r) * [pw(math.sin(t)) * pw(math.cos(2 * PI * i / nu)),
                                                     pw(math.sin(t)) * pw(math.sin(2 * PI * i / nu)),
                                                     -pw(math.cos(t))] for i in range(nu)])
    return keluar(*loft(cincin))


def kotak(c, h):
    c, h = np.array(c, float), np.array(h, float)
    v = [c + h * [x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return keluar(np.array(v), f)


def halus_naik(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ====================================================================
# 2. KEPALA, MULUT, WAJAH
# ====================================================================
# mulut: (setengah lebar, setengah tinggi) dalam radian pada bola kepala
MULUT = {"tutup": (0.150, 0.014), "mulut_A": (0.165, 0.135),
         "mulut_O": (0.095, 0.115), "mulut_I": (0.215, 0.055)}
MULUT_Z = 1.172


def _arah_mulut():
    z = (MULUT_Z - KC[2]) / KR[2]
    p = np.array([0.0, -math.sqrt(1 - z * z), z])
    e1 = np.array([1.0, 0, 0])
    e2 = np.cross(e1, p)
    if e2[2] < 0:
        e2 = -e2
    return p, e1, e2


def _titik_mulut(bentuk, phi, s, skala=1.0):
    """Titik di kepala; s=0 tepi mulut, s=1 belakang kepala."""
    p, e1, e2 = _arah_mulut()
    a, b = MULUT[bentuk]
    th0 = 1.0 / math.sqrt((math.cos(phi) / a) ** 2 + (math.sin(phi) / b) ** 2)
    th = th0 + (PI - th0) * s
    d = p * math.cos(th) + (e1 * math.cos(phi) + e2 * math.sin(phi)) * math.sin(th)
    return KC + KR * d * skala


def buat_kepala():
    N, R = 64, 34
    s_list = [(i / R) ** 1.55 for i in range(R)]

    def kulit(b):
        v = [_titik_mulut(b, 2 * PI * i / N, s) for s in s_list for i in range(N)]
        v.append(_titik_mulut(b, 0, 1.0))
        return np.array(v)

    f = []
    for r in range(R - 1):
        for i in range(N):
            a, c = r * N + i, r * N + (i + 1) % N
            f.append((a, a + N, c + N, c))
    for i in range(N):
        f.append(((R - 1) * N + i, R * N, (R - 1) * N + (i + 1) % N))
    base = kulit("tutup")
    # pastikan normal keluar
    q = f[len(f) // 2]
    nrm = np.cross(base[q[1]] - base[q[0]], base[q[2]] - base[q[0]])
    if np.dot(nrm, base[q[0]] - KC) < 0:
        f = [tuple(reversed(x)) for x in f]
    kepala = Bagian("kepala", "KEPALA", base, f, "kulit", "kepala", outline=0.0055)

    # rongga mulut: lubang sungguhan menuju dalam kepala, tanpa gigi
    def rongga(b):
        rim = [_titik_mulut(b, 2 * PI * i / N, 0) for i in range(N)]
        c = np.mean(rim, axis=0)
        cincin = [rim]
        for dalam, k in ((0.020, 0.96), (0.045, 0.70), (0.060, 0.30)):
            cincin.append([c + (p - c) * k + np.array([0, dalam, 0]) for p in rim])
        return loft(cincin, False, True)

    rv, rf = rongga("tutup")
    # dilihat dari luar, jadi normal menghadap ke depan
    q = rf[-1]
    nn = sum(np.cross(rv[q[i]], rv[q[(i + 1) % len(q)]]) for i in range(len(q)))
    if nn[1] > 0:
        rf = [tuple(reversed(x)) for x in rf]
    mulut = Bagian("rongga_mulut", "WAJAH", rv, rf, "rongga", "kepala", halus=True)

    def bibir(b):
        titik = [_titik_mulut(b, 2 * PI * i / N, 0, 1.006) for i in range(N)]
        cincin = []
        for i, p in enumerate(titik):
            t = titik[(i + 1) % N] - titik[i - 1]
            t /= np.linalg.norm(t)
            nr = (p - KC) / KR ** 2
            nr /= np.linalg.norm(nr)
            s = np.cross(t, nr)
            cincin.append([p + (nr * math.cos(a) + s * math.sin(a)) * 0.0038
                           for a in [2 * PI * k / 8 for k in range(8)]])
        v = np.array([p for c in cincin for p in c])
        ff = []
        for r in range(N):
            for k in range(8):
                a, c = r * 8 + k, r * 8 + (k + 1) % 8
                d, e = ((r + 1) % N) * 8 + k, ((r + 1) % N) * 8 + (k + 1) % 8
                ff.append((a, c, e, d))
        return v, ff

    bv, bf = bibir("tutup")
    if volume(bv - bv.mean(axis=0), bf) < 0:
        bf = [tuple(reversed(x)) for x in bf]
    garis = Bagian("garis_mulut", "WAJAH", bv, bf, "hitam", "kepala")

    for b in ("mulut_A", "mulut_O", "mulut_I"):
        kepala.keys[b] = kulit(b)
        mulut.keys[b] = rongga(b)[0]
        garis.keys[b] = bibir(b)[0]
    return [kepala, mulut, garis]


def muka(x, z, angkat):
    """Titik di permukaan depan kepala, diangkat keluar sejauh 'angkat'."""
    u = 1 - ((x - KC[0]) / KR[0]) ** 2 - ((z - KC[2]) / KR[2]) ** 2
    p = np.array([x, -KR[1] * math.sqrt(max(u, 0.0)), z])
    n = (p - KC) / KR ** 2
    return p + n / np.linalg.norm(n) * angkat


def keping(cx, cz, rx, rz, angkat, tebal=0.0016):
    """Cakram tipis yang melengkung mengikuti wajah."""
    def lapis(h):
        return [[muka(cx + rx * k * math.cos(2 * PI * i / 24),
                      cz + rz * k * math.sin(2 * PI * i / 24), h) for i in range(24)]
                for k in (1.0, 0.66, 0.33)]
    atas, bawah = lapis(angkat + tebal), lapis(angkat)
    cincin = bawah[::-1] + atas
    return keluar(*loft(cincin))


def buat_wajah():
    hasil = []
    for s, sisi in ((1, "L"), (-1, "R")):
        ex, ez = s * 0.083, 1.262
        v, f = keping(ex, ez, 0.031, 0.042, 0.0015)
        mata = Bagian("mata_" + sisi, "WAJAH", v, f, "hitam", "kepala")
        v1, f1 = keping(ex - 0.009, ez + 0.015, 0.0095, 0.011, 0.0040)
        v2, f2 = keping(ex + 0.010, ez - 0.015, 0.0045, 0.005, 0.0040)
        vv, ff = gabung([(v1, f1), (v2, f2)])
        kilau = Bagian("kilau_mata_" + sisi, "WAJAH", vv, ff, "kilau", "kepala")
        for obj, sisa in ((mata, 0.09), (kilau, 0.0)):
            t = []
            for p in obj.v:
                z = ez + (p[2] - ez) * sisa
                lama = muka(p[0], p[2], 0)
                t.append(muka(p[0], z, np.linalg.norm(p - lama)))
            if obj is kilau:      # kilau hilang ke dalam kepala saat mata tertutup
                t = [KC + (p - KC) * 0.97 for p in t]
            obj.keys["kedip"] = np.array(t)
        hasil += [mata, kilau]
        titik, jari = [], []
        for i in range(9):
            u = i / 8
            x = s * (0.045 + 0.078 * u)
            z = 1.327 + 0.016 * math.sin(PI * (0.15 + 0.75 * u))
            titik.append(muka(x, z, 0.0062))
            jari.append(0.0058 - 0.0022 * u)
        v, f = tabung(titik, jari, n=10)
        hasil.append(Bagian("alis_" + sisi, "WAJAH", v, f, "hitam", "kepala"))
    return hasil


# ====================================================================
# 3. RAMBUT SANGGUL DAN TOPI PERAWAT
# ====================================================================
def _batas_rambut(phi):
    a = abs(math.degrees(phi))
    return math.radians(float(np.interp(a, [0, 25, 45, 60, 80, 100, 140, 180],
                                        [57, 60, 70, 84, 101, 113, 131, 135])))


def _arah_kepala(th, phi):          # th dari ubun-ubun, phi=0 ke depan
    return np.array([math.sin(th) * math.sin(phi), -math.sin(th) * math.cos(phi), math.cos(th)])


def buat_rambut():
    N, R = 72, 22

    def lapis(skala, j0):
        out = []
        for j in range(j0, R + 1):
            c = []
            for i in range(N):
                phi = -PI + 2 * PI * i / N
                th = _batas_rambut(phi) * j / R
                c.append(KC + KR * skala * _arah_kepala(th, phi))
            out.append(c)
        return out

    luar, dalam = lapis(1.060, 1), lapis(1.012, 1)
    v, f = loft(luar + dalam[::-1], False, False)
    nv = len(v)
    v = np.vstack([v, KC + KR * 1.060 * np.array([0, 0, 1]), KC + KR * 1.012 * np.array([0, 0, 1])])
    for i in range(N):
        f.append((nv, (i + 1) % N, i))
        a = nv - N
        f.append((nv + 1, a + i, a + (i + 1) % N))
    v, f = keluar(v, f)
    rambut = Bagian("rambut", "RAMBUT", v, f, "rambut", "kepala", outline=0.0048)

    def tempel(v):   # apa pun yang masuk ke rambut didorong ke permukaannya
        out = []
        for p in v:
            d = (p - KC) / (HR * 1.006)
            k = np.linalg.norm(d)
            out.append(KC + d / k * HR * 1.006 if k < 1 else p)
        return np.array(out)

    c = np.array([0.0, HR[1] + 0.040, 1.205])
    v, f = bulatan(c, (0.105, 0.078, 0.084), 32, 20)
    sanggul = Bagian("sanggul", "RAMBUT", tempel(v), f, "rambut", "kepala", outline=0.0048)
    # lilitan sanggul
    lilit = []
    for i in range(61):
        u = i / 60
        a = u * 2.2 * 2 * PI
        rho = 0.20 + 0.62 * u
        x, z = rho * math.cos(a), rho * math.sin(a)
        y = math.sqrt(max(1 - x * x - z * z, 0))
        lilit.append(c + np.array([0.105 * x, 0.078 * y + 0.0045, 0.084 * z]))
    v, f = tabung(lilit, 0.0042, n=8)
    pola = Bagian("lilitan_sanggul", "RAMBUT", v, f, "hitam", "kepala")
    return [rambut, sanggul, pola]


def _z_rambut(x, y):
    return KC[2] + HR[2] * math.sqrt(max(1 - (x / HR[0]) ** 2 - (y / HR[1]) ** 2, 0))


def buat_topi():
    nu, nv = 21, 11

    def dasar(u, v):
        x = 0.128 * u
        y = -0.128 + 0.175 * v
        return np.array([x, y, _z_rambut(x, y) + 0.0045])

    def puncak(u, v):
        b = dasar(u, v)
        h = (0.098 * (1 - v) ** 1.3 + 0.014) * (1 - 0.10 * u * u)
        t = b + np.array([0.020 * u * (1 - v), -0.016 * (1 - v), h])
        t[2] = t[2] + (1.592 - 0.010 * u * u - t[2]) * (1 - v) ** 2
        return t

    us = np.linspace(-1, 1, nu)
    vs = np.linspace(0, 1, nv)
    atas = [[puncak(u, v) for u in us] for v in vs]
    bawah = [[dasar(u, v) for u in us] for v in vs]
    v, f = lempeng(atas, bawah)
    topi = Bagian("topi", "TOPI", v, f, "putih", "kepala", outline=0.0045, halus=False)

    # lipatan pita di tepi depan atas
    lip = [puncak(u, 0) + np.array([0, -0.0022, -0.008]) for u in us]
    lv, lf = tabung(lip, 0.0030, n=8)
    pita = Bagian("lipatan_topi", "TOPI", lv, lf, "jahit", "kepala")

    def dinding(u, w, angkat):
        a, b = dasar(u, 0), puncak(u, 0)
        p = a + (b - a) * w
        du = dasar(u + 0.01, 0) - dasar(u - 0.01, 0)
        n = np.cross(du, b - a)
        n /= np.linalg.norm(n)
        if n[1] > 0:
            n = -n
        return p + n * angkat

    def palang(u0, u1, w0, w1, h0, h1):
        ws = np.linspace(w0, w1, 6)
        uu = np.linspace(u0, u1, 6)
        return lempeng([[dinding(u, w, h1) for u in uu] for w in ws],
                       [[dinding(u, w, h0) for u in uu] for w in ws])

    v, f = gabung([palang(-0.078, 0.078, 0.14, 0.80, 0.0016, 0.0042),
                   palang(-0.235, -0.080, 0.355, 0.585, 0.0016, 0.0042),
                   palang(0.080, 0.235, 0.355, 0.585, 0.0016, 0.0042)])
    merah = Bagian("palang_merah", "TOPI", v, f, "merah", "kepala", halus=False)
    return [topi, pita, merah]


# ====================================================================
# 4. BADAN, ROK, CELEMEK
# ====================================================================
# profil badan: z, setengah lebar, setengah dalam
PROFIL_BADAN = [(0.700, 0.100, 0.076), (0.740, 0.101, 0.078), (0.800, 0.106, 0.082),
                (0.870, 0.118, 0.087), (0.930, 0.124, 0.082), (0.960, 0.112, 0.070),
                (0.980, 0.088, 0.056), (0.992, 0.060, 0.042)]
PROFIL_ROK = [(0.270, 0.166, 0.138), (0.330, 0.160, 0.131), (0.345, 0.158, 0.129),
              (0.390, 0.153, 0.124), (0.405, 0.151, 0.122), (0.470, 0.143, 0.114),
              (0.560, 0.132, 0.103), (0.650, 0.119, 0.092), (0.715, 0.109, 0.084),
              (0.750, 0.105, 0.081)]
NSUPER = 2.6
TAMBAH_LANGKAH = 0.070        # pelebaran depan-belakang rok saat melangkah


def _prof(tabel, z):
    zs = [t[0] for t in tabel]
    return (float(np.interp(z, zs, [t[1] for t in tabel])),
            float(np.interp(z, zs, [t[2] for t in tabel])))


def sekeliling(tabel, z, t, angkat):
    """Titik pada keliling superelips; t=0 depan, t=+pi/2 sisi kiri."""
    a, b = _prof(tabel, z)
    a, b = a + angkat, b + angkat
    s, c = math.sin(t), math.cos(t)
    k = 2 / NSUPER
    return np.array([a * math.copysign(abs(s) ** k, s), -b * math.copysign(abs(c) ** k, c), z])


def _t_dari_x(tabel, z, x, angkat):
    a = _prof(tabel, z)[0] + angkat
    r = max(-1.0, min(1.0, x / a))
    return math.asin(math.copysign(abs(r) ** (NSUPER / 2), r))


def depan(z, x, angkat, belakang=False):
    tabel = PROFIL_ROK if z <= 0.725 else PROFIL_BADAN
    t = _t_dari_x(tabel, z, x, angkat)
    p = sekeliling(tabel, z, t, angkat)
    if belakang:
        p[1] = -p[1]
    return p


def lebarkan(v):
    """Bentuk rok/celemek saat melangkah."""
    out = np.array(v, float).copy()
    for p in out:
        w = halus_naik((0.715 - p[2]) / 0.34)
        _, b = _prof(PROFIL_ROK, p[2])
        p[1] += TAMBAH_LANGKAH * w * max(-1.0, min(1.0, p[1] / b))
    return out


def buat_badan():
    N = 64
    ts = [2 * PI * i / N for i in range(N)]
    hasil = []
    v, f = keluar(*loft([[sekeliling(PROFIL_BADAN, z, t, 0) for t in ts] for z, _, _ in PROFIL_BADAN]))
    hasil.append(Bagian("blus", "BADAN", v, f, "seragam", "badan", outline=0.0048))

    # rok panjang: satu lapis luar + lapis dalam (berongga), bermotif dua garis
    zs = sorted(set([z for z, _, _ in PROFIL_ROK] + [0.30, 0.43, 0.51, 0.61, 0.69]))
    zs = [z for z in zs if z <= 0.715]
    luar = [[sekeliling(PROFIL_ROK, z, t, 0) for t in ts] for z in zs]
    dalam = [[sekeliling(PROFIL_ROK, z, t, -0.006) for t in ts] for z in zs]
    cincin = dalam[::-1] + luar
    v, f = loft(cincin, False, False)
    n = len(cincin)
    for i in range(N):                      # tutup pinggang atas
        f.append(((n - 1) * N + i, (n - 1) * N + (i + 1) % N, (i + 1) % N, i))
    v, f = keluar(v, f)
    fm = []
    for q in f:
        z = np.mean([v[i][2] for i in q])
        luarkah = min(q) >= len(zs) * N
        fm.append(1 if luarkah and (0.330 < z < 0.345 or 0.390 < z < 0.405) else 0)
    rok = Bagian("rok", "BADAN", v, f, (["seragam", "motif"], fm), "badan", outline=0.0048)
    rok.keys["rok_langkah"] = lebarkan(v)
    hasil.append(rok)

    # leher: ujung atas tepat menyentuh bawah kepala
    atas = []
    for i in range(24):
        x, y = 0.040 * math.cos(2 * PI * i / 24), 0.040 * math.sin(2 * PI * i / 24)
        atas.append(np.array([x, y, KC[2] - KR[2] * math.sqrt(1 - (x / KR[0]) ** 2 - (y / KR[1]) ** 2) - 0.0008]))
    bawah = [np.array([p[0], p[1], 0.9925]) for p in atas]
    v, f = keluar(*loft([bawah, atas]))
    hasil.append(Bagian("leher", "BADAN", v, f, "kulit", "badan", outline=0.003))

    # kerah dua lembar
    bagian = []
    for s in (1, -1):
        luar, dal = [], []
        for k in np.linspace(0, 1, 5):
            br, bl = [], []
            for a in np.linspace(0.08, 2.9, 14):
                r = 0.043 + k * (0.030 + 0.016 * math.exp(-((a - 0.45) / 0.4) ** 2))
                p = np.array([s * r * math.sin(a), -r * math.cos(a) * 0.84, 0.0])
                p[2] = 1.0150 - 0.006 * k
                br.append(p)
                bl.append(p - [0, 0, 0.004])
            luar.append(br)
            dal.append(bl)
        bagian.append(lempeng(luar, dal))
    v, f = gabung(bagian)
    hasil.append(Bagian("kerah", "BADAN", v, f, "putih", "badan", outline=0.0022, halus=False))

    # kancing kecil tidak dipasang: tertutup dada celemek
    return hasil


def panel(nama, zs, lebar, a0, a1, mat="putih", outline=0.0030, pusat=0.0, key=False):
    """Selembar kain di depan badan, mengikuti lengkung badan."""
    luar, dalam = [], []
    for z in zs:
        hw = lebar(z)
        xs = [pusat + hw * u for u in np.linspace(-1, 1, 17)]
        luar.append([depan(z, x, a1) for x in xs])
        dalam.append([depan(z, x, a0) for x in xs])
    v, f = lempeng(luar, dalam)
    b = Bagian(nama, "CELEMEK", v, f, mat, "badan", outline=outline)
    if key:
        b.keys["rok_langkah"] = lebarkan(v)
    return b


def buat_celemek():
    hasil = []
    zb = [0.362, 0.390, 0.405, 0.440, 0.470, 0.515, 0.560, 0.605, 0.650, 0.685, 0.715, 0.7245]
    hasil.append(panel("celemek_bawah", zb, lambda z: float(np.interp(z, [0.362, 0.724], [0.098, 0.082])),
                       0.0042, 0.0085, key=True))
    za = [0.758, 0.780, 0.800, 0.835, 0.870, 0.900, 0.918]
    hasil.append(panel("celemek_dada", za, lambda z: 0.064, 0.0042, 0.0085))

    # tali bahu: depan, lewat atas bahu, lalu turun di punggung
    bagian = []
    for s in (1, -1):
        jalur = []
        zs = [0.9185, 0.930, 0.945, 0.960, 0.972, 0.982]
        for z in zs:
            jalur.append(("d", z))
        jalur += [("a", -0.6), ("a", 0.0), ("a", 0.6)]
        for z in zs[::-1] + [0.900, 0.870, 0.835, 0.800, 0.758]:
            jalur.append(("b", z))
        luar, dalam = [], []
        y_tepi = -depan(0.982, s * 0.047, 0.006)[1]
        for jenis, val in jalur:
            br, bl = [], []
            for du in (-0.012, 0.0, 0.012):
                x = s * 0.050 + du
                if jenis == "a":
                    br.append(np.array([x, val * y_tepi * 0.75, 1.0035]))
                    bl.append(np.array([x, val * y_tepi * 0.75, 0.9970]))
                else:
                    br.append(depan(val, x, 0.0085, jenis == "b"))
                    bl.append(depan(val, x, 0.0042, jenis == "b"))
            luar.append(br)
            dalam.append(bl)
        bagian.append(lempeng(luar, dalam))
    v, f = gabung(bagian)
    hasil.append(Bagian("tali_bahu", "CELEMEK", v, f, "putih", "badan", outline=0.0022))

    # tali pinggang melingkar
    N = 64

    def ring(z, h):
        tabel = PROFIL_ROK if z <= 0.725 else PROFIL_BADAN
        return [sekeliling(tabel, z, 2 * PI * i / N, h) for i in range(N)]

    zz = [0.7255, 0.740, 0.757]
    cincin = [ring(z, 0.0095) for z in zz] + [ring(z, 0.0140) for z in zz[::-1]]
    cincin.append(cincin[0])
    v, f = keluar(*loft(cincin, False, False))
    hasil.append(Bagian("tali_pinggang", "CELEMEK", v, f, "putih", "badan", outline=0.0028))

    # simpul pita di punggung
    y = depan(0.741, 0, 0.014, True)[1]
    bag = [bulatan((0, y + 0.012, 0.741), (0.017, 0.012, 0.015), 16, 10)]
    for s in (1, -1):
        bag.append(tabung([(s * 0.012, y + 0.014, 0.744), (s * 0.052, y + 0.020, 0.766),
                           (s * 0.062, y + 0.020, 0.740), (s * 0.014, y + 0.015, 0.737)], 0.0080, 8))
        bag.append(tabung([(s * 0.008, y + 0.014, 0.730), (s * 0.026, y + 0.030, 0.680),
                           (s * 0.036, y + 0.040, 0.620)], [0.008, 0.010, 0.011], 8))
    v, f = gabung(bag)
    pita = Bagian("simpul_celemek", "CELEMEK", v, f, "putih", "badan", outline=0.0025)
    pita.keys["rok_langkah"] = lebarkan(v)
    hasil.append(pita)

    # dua kantong depan + jahitan bibir kantong
    for s, sisi in ((1, "L"), (-1, "R")):
        zs = [0.500, 0.515, 0.540, 0.560, 0.585, 0.600]
        hasil.append(panel("kantong_" + sisi, zs, lambda z: 0.031, 0.0100, 0.0140,
                           pusat=s * 0.046, key=True, outline=0.0024))
        hasil.append(panel("jahitan_kantong_" + sisi, [0.588, 0.594], lambda z: 0.029, 0.0146, 0.0162,
                           mat="jahit", outline=0, pusat=s * 0.046, key=True))
    return hasil


# ====================================================================
# 5. LENGAN DAN KAKI
# ====================================================================
def sendi_lengan(s):
    b = np.array([s * BAHU_X, 0.0, BAHU_Z])
    arah = np.array([s * 0.27, 0.0, -0.963])
    arah /= np.linalg.norm(arah)
    siku = b + arah * PANJANG_LA
    return b, siku, siku + arah * PANJANG_LB, arah


def bingkai_tangan(s, arah):
    """Kolom: arah jari, arah telapak, arah ibu jari (pose diam)."""
    f = arah
    n = np.array([-s, 0.0, 0.0])
    n = n - f * np.dot(n, f)
    n /= np.linalg.norm(n)
    t = np.array([0.0, -1.0, 0.0])
    return np.column_stack([f, n, t])


def buat_lengan():
    hasil = []
    for s, x in ((1, "L"), (-1, "R")):
        b, siku, pg, arah = sendi_lengan(s)
        grup = "LENGAN_" + x
        # lengan stick: satu tabung utuh, siku menekuk halus tanpa bola
        us = [0.0, 0.06, 0.12, 0.2, 0.3, 0.4, 0.45, 0.48, 0.5, 0.52, 0.55, 0.6, 0.7, 0.8, 0.9, 0.975]
        tot = PANJANG_LA + PANJANG_LB
        titik = [b + arah * tot * u for u in us]
        jari = [float(np.interp(u, [0, 0.5, 1], [0.028, 0.0235, 0.019])) for u in us]
        v, f = tabung(titik, jari, n=16)
        jarak = (v - b) @ arah
        w = np.array([halus_naik((d - PANJANG_LA + 0.035) / 0.070) for d in jarak])
        hasil.append(Bagian("lengan_" + x, grup, v, f, "kulit",
                            {"lengan_atas_" + x: 1 - w, "lengan_bawah_" + x: w}, outline=0.0035))
        # lengan baju pendek menyatu di bahu
        v, f = tabung([b + arah * d for d in (0.0, 0.025, 0.055, 0.082)],
                      [0.043, 0.040, 0.037, 0.0355], n=20, buka=True)
        hasil.append(Bagian("lengan_baju_" + x, grup, v, f, "seragam", "lengan_atas_" + x, outline=0.0042))
        v, f = tabung([b + arah * d for d in (0.070, 0.079, 0.088)], 0.0372, n=20, bulat=False)
        hasil.append(Bagian("manset_" + x, grup, v, f, "putih", "lengan_atas_" + x, outline=0.0025))
        # tangan: telapak pipih + ibu jari
        F = bingkai_tangan(s, arah)

        def dunia(p):
            return pg + F @ np.array(p)

        pv, pf = bulatan((0.035, 0, 0), (0.040, 0.012, 0.029), 24, 14, e=0.72)
        pv, pf = keluar(np.array([dunia(p) for p in pv]), pf)
        iv, iff = tabung([dunia(p) for p in ((0.012, 0.000, 0.016), (0.028, 0.002, 0.0262),
                                             (0.038, 0.020, 0.0262), (0.042, 0.038, 0.0262))],
                         [0.0105, 0.0100, 0.0095, 0.0090], n=12)
        v, f = gabung([(pv, pf), (iv, iff)])
        hasil.append(Bagian("tangan_" + x, grup, v, f, "kulit", "tangan_" + x, outline=0.0028))
    return hasil


def buat_kaki():
    hasil = []
    for s, x in ((1, "L"), (-1, "R")):
        grup = "KAKI_" + x
        px = s * PINGGUL_X
        zs = [0.655, 0.58, 0.50, 0.43, 0.405, 0.375, 0.345, 0.32, 0.25, 0.18, 0.12, 0.082]
        jari = [float(np.interp(z, [0.08, 0.375, 0.66], [0.021, 0.026, 0.030])) for z in zs]
        v, f = tabung([(px, 0, z) for z in zs], jari, n=16)
        w = np.array([halus_naik((LUTUT_Z + 0.035 - p[2]) / 0.070) for p in v])
        hasil.append(Bagian("kaki_" + x, grup, v, f, "stoking",
                            {"paha_" + x: 1 - w, "betis_" + x: w}, outline=0.0032))
        # sepatu tertutup, alas rata tepat di z=0
        v, f = bulatan((px, -0.026, 0.040), (0.047, 0.084, 0.052), 32, 20, e=0.80)
        v[:, 2] = np.maximum(v[:, 2], 0.012)
        hasil.append(Bagian("sepatu_" + x, grup, v, f, "sepatu", "telapak_" + x, outline=0.0035))
        N = 32
        cincin = []
        for z in (0.0, 0.0125):
            c = []
            for i in range(N):
                a = 2 * PI * i / N
                cc, ss = math.cos(a), math.sin(a)
                c.append(np.array([px + 0.049 * math.copysign(abs(cc) ** 0.8, cc),
                                   -0.026 + 0.086 * math.copysign(abs(ss) ** 0.8, ss), z]))
            cincin.append(c)
        v, f = keluar(*loft(cincin))
        hasil.append(Bagian("sol_" + x, grup, v, f, "sol", "telapak_" + x, halus=False))
        # tali sepatu gaya perawat
        tali = []
        for u in np.linspace(-1.15, 1.15, 13):
            def pw(q):
                return math.copysign(abs(q) ** 0.80, q)
            yy = -0.012
            ry = (yy + 0.026) / 0.084
            k = (1 - abs(ry) ** (2 / 0.80)) ** 0.40
            tali.append((px + 0.0478 * k * pw(math.sin(u)), yy,
                         0.040 + 0.053 * k * pw(math.cos(u))))
        v, f = tabung(tali, 0.0045, n=8)
        hasil.append(Bagian("tali_sepatu_" + x, grup, v, f, "jahit", "telapak_" + x))
    return hasil


# ====================================================================
# 6. NAMPAN OBAT
# ====================================================================
def buat_nampan():
    c = NAMPAN_C
    hx, hy = NAMPAN_HX, NAMPAN_HY
    bag = [kotak(c + [0, 0, 0.005], (hx, hy, 0.005))]
    for s in (1, -1):
        bag.append(kotak(c + [s * (hx - 0.004), 0, 0.0192], (0.004, hy, 0.0090)))
        bag.append(kotak(c + [0, s * (hy - 0.004), 0.0192], (hx - 0.0085, 0.004, 0.0090)))
    v, f = gabung(bag)
    hasil = [Bagian("nampan", "NAMPAN", v, f, "logam", "nampan", outline=0.0028, halus=False)]
    z0 = c[2] + 0.0105

    def putar(nama, x, y, profil, mat, ol=0.0022):
        cincin = [[c + np.array([x + r * math.cos(2 * PI * i / 20), y + r * math.sin(2 * PI * i / 20),
                                 z0 - c[2] + h]) for i in range(20)] for h, r in profil]
        v, f = keluar(*loft(cincin))
        hasil.append(Bagian(nama, "NAMPAN", v, f, mat, "nampan", outline=ol, halus=False))

    putar("botol_obat_1", -0.095, 0.020, [(0, .026), (.062, .026), (.074, .012), (.090, .012)], "botol")
    putar("tutup_botol_1", -0.095, 0.020, [(.0905, .015), (.104, .015)], "putih")
    putar("label_botol_1", -0.095, 0.020, [(.018, .0272), (.048, .0272)], "label", 0)
    putar("botol_obat_2", -0.030, 0.035, [(0, .020), (.048, .020), (.058, .010), (.068, .010)], "botol")
    putar("tutup_botol_2", -0.030, 0.035, [(.0685, .012), (.080, .012)], "merah")
    putar("gelas", 0.095, 0.015, [(0, .022), (.060, .028)], "putih")
    v, f = kotak((c[0] + 0.015, c[1] - 0.040, z0 + 0.005), (0.042, 0.022, 0.005))
    hasil.append(Bagian("strip_obat", "NAMPAN", v, f, "putih", "nampan", outline=0.0018, halus=False))
    bag = [bulatan((c[0] + 0.015 + dx, c[1] - 0.040 + dy, z0 + 0.0135), (0.0075, 0.0075, 0.0033), 12, 8)
           for dx in (-0.025, 0, 0.025) for dy in (-0.010, 0.010)]
    v, f = gabung(bag)
    hasil.append(Bagian("pil", "NAMPAN", v, f, "pil", "nampan"))
    return hasil


def buat_semua_bagian():
    return (buat_kepala() + buat_wajah() + buat_rambut() + buat_topi() + buat_badan()
            + buat_celemek() + buat_lengan() + buat_kaki() + buat_nampan())


# ====================================================================
# 7. TULANG DAN MATEMATIKA POSE
# ====================================================================
def daftar_tulang():
    """nama: (induk, pangkal, ujung)"""
    t = {"root": (None, (0, 0, 0), (0, 0, 0.10)),
         "badan": ("root", (0, 0, PINGGUL_Z), (0, 0, 0.98)),
         "kepala": ("badan", (0, 0, 1.015), (0, 0, 1.30)),
         "nampan": ("badan", tuple(NAMPAN_C), tuple(NAMPAN_C + [0, 0, 0.08]))}
    for s, x in ((1, "L"), (-1, "R")):
        b, siku, pg, arah = sendi_lengan(s)
        t["lengan_atas_" + x] = ("badan", b, siku)
        t["lengan_bawah_" + x] = ("lengan_atas_" + x, siku, pg)
        t["tangan_" + x] = ("lengan_bawah_" + x, pg, pg + arah * 0.07)
        px = s * PINGGUL_X
        t["paha_" + x] = ("badan", (px, 0, PINGGUL_Z), (px, 0, LUTUT_Z))
        t["betis_" + x] = ("paha_" + x, (px, 0, LUTUT_Z), (px, 0, PERGELANGAN_KAKI_Z))
        t["telapak_" + x] = ("betis_" + x, (px, 0, PERGELANGAN_KAKI_Z), (px, -0.09, 0.035))
    return t


def rot_sumbu(sumbu, sudut):
    a = np.array(sumbu, float)
    a /= np.linalg.norm(a)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(sudut) * K + (1 - math.cos(sudut)) * K @ K


def rot_antara(a, b):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    c = np.cross(a, b)
    if np.linalg.norm(c) < 1e-9:
        return np.eye(3)
    return rot_sumbu(c, math.atan2(np.linalg.norm(c), np.dot(a, b)))


def M4(R, asal, tujuan):
    """Putar R di sekitar titik 'asal' lalu pindahkan titik itu ke 'tujuan'."""
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = np.array(tujuan) - R @ np.array(asal)
    return M


def ik(pangkal, target, l1, l2, kutub):
    d = target - pangkal
    j = np.linalg.norm(d)
    u = d / j
    j = min(max(j, abs(l1 - l2) + 1e-5), l1 + l2 - 1e-6)
    a = (l1 * l1 - l2 * l2 + j * j) / (2 * j)
    h = math.sqrt(max(l1 * l1 - a * a, 0))
    k = np.array(kutub, float)
    k = k - u * np.dot(k, u)
    k /= np.linalg.norm(k)
    tengah = pangkal + u * a + k * h
    return tengah, pangkal + u * j


def hitung_pose(nampan=True, fase=None, toleh=0.0, maju=False, siklus=0, panjang_langkah=0.22,
                angkat=1.0, tray_offset=None):
    # angkat 0 = tangan meraih nampan di meja, 1 = nampan terangkat
    # ditopang dua tangan (pose bawaan). tray_offset = geseran lokal
    # nampan dari posisi pegang (mis. nampan duduk di meja samping
    # ranjang sebelum diambil, dihitung pemanggil tiap frame).
    """Matriks gerak tiap tulang (ruang armature) dan bobot shape key rok."""
    D = {n: np.eye(4) for n in daftar_tulang()}
    turun = 0.0
    kaki = {}
    for s, x, geser in ((1, "L", 0.0), (-1, "R", 0.5)):
        y, z = 0.0, PERGELANGAN_KAKI_Z
        if fase is not None:
            p = (fase + geser) % 1.0
            S = panjang_langkah
            if p < 0.5:                      # menapak: bergerak mundur rata
                y = -S / 2 + S * (p / 0.5)
            else:                            # mengayun ke depan
                q = (p - 0.5) / 0.5
                y = S / 2 - S * halus_naik(q)
                z += 0.050 * math.sin(PI * q)
        kaki[x] = np.array([s * PINGGUL_X, y, z])
    if fase is not None:
        for x in kaki:
            y = kaki[x][1]
            tinggi = math.sqrt((L_PAHA + L_BETIS - 0.0015) ** 2 - y * y)
            turun = max(turun, PINGGUL_Z - (PERGELANGAN_KAKI_Z + tinggi))
    jalan_y = 0.0
    if maju and fase is not None:
        jalan_y = -2 * panjang_langkah * (siklus + fase)
    D["root"] = M4(np.eye(3), (0, 0, 0), (0, jalan_y, 0))
    badan = M4(np.eye(3), (0, 0, 0), (0, 0, -turun))
    D["badan"] = D["root"] @ badan
    D["kepala"] = D["badan"] @ M4(rot_sumbu((0, 0, 1), math.radians(max(-70, min(70, toleh)))),
                                  (0, 0, 1.015), (0, 0, 1.015))
    if tray_offset is not None:
        D["nampan"] = M4(np.eye(3), (0, 0, 0), tuple(tray_offset))
    else:
        pusat = np.array([0.0, -0.340, 0.705]) * (1.0 - angkat) \
            + NAMPAN_C * angkat
        D["nampan"] = D["badan"] @ M4(np.eye(3), (0, 0, 0),
                                      tuple(pusat - NAMPAN_C))

    for s, x in ((1, "L"), (-1, "R")):
        # kaki
        px = s * PINGGUL_X
        pinggul = np.array([px, 0, PINGGUL_Z - turun])
        lutut, mata_kaki = ik(pinggul, kaki[x], L_PAHA, L_BETIS, (0, -1, 0))
        bawah = np.array([0, 0, -1.0])
        D["paha_" + x] = D["root"] @ M4(rot_antara(bawah, lutut - pinggul), (px, 0, PINGGUL_Z), pinggul)
        D["betis_" + x] = D["root"] @ M4(rot_antara(bawah, mata_kaki - lutut), (px, 0, LUTUT_Z), lutut)
        D["telapak_" + x] = D["root"] @ M4(np.eye(3), (px, 0, PERGELANGAN_KAKI_Z), mata_kaki)
        # lengan
        b, siku0, pg0, arah = sendi_lengan(s)
        if nampan:
            raih = np.array([s * 0.160, -0.295, 0.715])
            target = raih * (1.0 - angkat) + (PG_NAMPAN * [s, 1, 1]) * angkat
            siku, pg = ik(b, target, PANJANG_LA, PANJANG_LB, (s * 0.8, 0.6, -0.1))
            Ra = rot_antara(arah, siku - b)
            Rb = rot_antara(Ra @ arah, pg - siku) @ Ra
            tujuan = np.column_stack([(0, -1, 0), (0, 0, 1), (s, 0, 0)])
            Rt = tujuan @ np.linalg.inv(bingkai_tangan(s, arah))
        else:
            ayun = 0.0
            if fase is not None:
                ayun = s * 0.30 * math.cos(2 * PI * fase)
            Ra = rot_sumbu((1, 0, 0), ayun)
            Rb = rot_sumbu((1, 0, 0), -0.12 if fase is not None else 0.0) @ Ra
            siku = b + Ra @ (siku0 - b)
            pg = siku + Rb @ (pg0 - siku0)
            Rt = Rb
        D["lengan_atas_" + x] = D["badan"] @ M4(Ra, b, b)
        D["lengan_bawah_" + x] = D["badan"] @ M4(Rb, siku0, siku)
        D["tangan_" + x] = D["badan"] @ M4(Rt, pg0, pg)

    langkah = 0.0
    if fase is not None:
        langkah = halus_naik(abs(kaki["L"][1] - kaki["R"][1]) / (panjang_langkah * 0.55))
    return D, {"rok_langkah": langkah}


# ====================================================================
# 8. BAGIAN BLENDER
# ====================================================================
KOLEKSI = ["KEPALA", "WAJAH", "RAMBUT", "TOPI", "BADAN", "CELEMEK",
           "LENGAN_L", "LENGAN_R", "KAKI_L", "KAKI_R", "NAMPAN"]


def _linear(c):
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)


def _material(nama):
    n = P + "mat_" + nama
    m = bpy.data.materials.get(n)
    if m:
        return m
    rgb, nyala = WARNA[nama]
    lin = _linear(rgb) + (1.0,)
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if nama in ("hitam", "kilau", "rongga"):
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = lin
        e.inputs["Strength"].default_value = 1.0
        nt.links.new(e.outputs[0], out.inputs["Surface"])
    else:
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        dasar = lin if nama != "kulit" else (0.18, 0.18, 0.18, 1.0)
        b.inputs["Base Color"].default_value = dasar
        b.inputs["Roughness"].default_value = 0.75
        b.inputs["Specular IOR Level"].default_value = 0.15
        b.inputs["Emission Color"].default_value = lin
        b.inputs["Emission Strength"].default_value = nyala * (0.85 if nama == "kulit" else 1.0)
        nt.links.new(b.outputs[0], out.inputs["Surface"])
    m.diffuse_color = lin
    return m


def _material_outline():
    n = P + "mat_outline"
    m = bpy.data.materials.get(n)
    if m:
        return m
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (0.002, 0.002, 0.002, 1)
    # Cycles tidak menghormati backface culling material seperti
    # Eevee: cangkang outline hitam menelan seluruh badan. Campur
    # transparan untuk muka depan, hitam hanya muka belakang
    # (inverted hull), supaya outline tipis terbaca di Cycles juga.
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    campur = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], campur.inputs["Fac"])
    # cangkang dekat kamera = muka belakang (normal dibalik) ->
    # transparan; cangkang jauh = muka depan -> hitam, hanya rim
    # siluet yang tersisa di sekeliling badan
    nt.links.new(e.outputs[0], campur.inputs[1])
    nt.links.new(trans.outputs[0], campur.inputs[2])
    nt.links.new(campur.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    if hasattr(m, "use_backface_culling_shadow"):
        m.use_backface_culling_shadow = True
    m.diffuse_color = (0, 0, 0, 1)
    return m


def hapus_lama():
    for o in list(bpy.data.objects):
        if o.name.startswith(P):
            bpy.data.objects.remove(o, do_unlink=True)
    for kumpulan in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials,
                     bpy.data.collections, bpy.data.cameras, bpy.data.lights,
                     bpy.data.actions, bpy.data.shape_keys):
        if kumpulan == bpy.data.shape_keys:
            continue                       # ikut terhapus bersama mesh
        for d in list(kumpulan):
            if d.name.startswith(P):
                kumpulan.remove(d)


def _buat_rig(koleksi):
    arm = bpy.data.armatures.new(P + "rig_data")
    rig = bpy.data.objects.new(P + "rig", arm)
    koleksi.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    tulang = daftar_tulang()
    for nama, (induk, a, b) in tulang.items():
        e = arm.edit_bones.new(P + nama)
        e.head = tuple(float(q) for q in a)
        e.tail = tuple(float(q) for q in b)
        if induk:
            e.parent = arm.edit_bones[P + induk]
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    rig.show_in_front = False
    arm.display_type = "STICK"
    return rig


def bangun():
    """Bangun ulang seluruh karakter. Mengembalikan objek rig."""
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    hapus_lama()
    utama = bpy.data.collections.new(P + "KARAKTER")
    bpy.context.scene.collection.children.link(utama)
    sub = {}
    for k in KOLEKSI:
        sub[k] = bpy.data.collections.new(P + k)
        utama.children.link(sub[k])
    rig = _buat_rig(utama)

    for bg in buat_semua_bagian():
        me = bpy.data.meshes.new(bg.nama)
        me.from_pydata([tuple(map(float, p)) for p in bg.v], [], bg.f)
        for m in bg.mats:
            me.materials.append(_material(m))
        for p, idx in zip(me.polygons, bg.fm):
            p.material_index = idx
            p.use_smooth = bg.halus
        me.update()
        if bg.halus and hasattr(me, "set_sharp_from_angle"):
            me.set_sharp_from_angle(angle=math.radians(50))
        ob = bpy.data.objects.new(bg.nama, me)
        sub[bg.grup].objects.link(ob)
        ob.parent = rig
        for tul, w in bg.bobot.items():
            vg = ob.vertex_groups.new(name=P + tul)
            for i, wi in enumerate(w):
                if wi > 1e-4:
                    vg.add([i], float(wi), "REPLACE")
        if bg.keys:
            ob.shape_key_add(name="Basis", from_mix=False)
            for nama, co in bg.keys.items():
                k = ob.shape_key_add(name=nama, from_mix=False)
                for i, p in enumerate(co):
                    k.data[i].co = tuple(map(float, p))
        mod = ob.modifiers.new("Rangka", "ARMATURE")
        mod.object = rig
        if bg.outline > 0:
            me.materials.append(_material_outline())
            so = ob.modifiers.new("Outline", "SOLIDIFY")
            so.thickness = bg.outline
            so.offset = 1.0
            so.use_flip_normals = True
            so.use_rim = False
            so.material_offset = len(bg.mats)
    pose_berdiri_nampan()
    return rig


def _pasang(D, keys, frame, nampan):
    rig = bpy.data.objects[P + "rig"]
    tulang = daftar_tulang()
    for nama, (induk, _, _) in tulang.items():
        pb = rig.pose.bones[P + nama]
        R = pb.bone.matrix_local
        Dp = Matrix(D[induk].tolist()) if induk else Matrix.Identity(4)
        basis = R.inverted() @ Dp.inverted() @ Matrix(D[nama].tolist()) @ R
        loc, rot, _s = basis.decompose()
        if frame is not None:      # hindari putaran memutar balik antar-keyframe
            rot.make_compatible(pb.rotation_quaternion)
        pb.location = loc
        pb.rotation_quaternion = rot
        if frame is not None:
            pb.keyframe_insert("location", frame=frame)
            pb.keyframe_insert("rotation_quaternion", frame=frame)
    for nama, val in keys.items():
        _key(nama, val, frame)
    for o in bpy.data.collections[P + "NAMPAN"].objects:
        o.hide_viewport = o.hide_render = not nampan
        if frame is not None:
            o.keyframe_insert("hide_viewport", frame=frame)
            o.keyframe_insert("hide_render", frame=frame)
    bpy.context.view_layer.update()


def _key(nama, val, frame):
    for o in bpy.data.objects:
        if o.type == "MESH" and o.name.startswith(P) and o.data.shape_keys:
            k = o.data.shape_keys.key_blocks.get(nama)
            if k:
                k.value = float(val)
                if frame is not None:
                    k.keyframe_insert("value", frame=frame)


# -------------------------------------------------------------- POSE SIAP PAKAI
def pose_berdiri_nampan(frame=None, toleh=0.0, angkat=1.0,
                        tray_offset=None, tray_tampil=None):
    D, k = hitung_pose(nampan=True, toleh=toleh, angkat=angkat,
                       tray_offset=tray_offset)
    _pasang(D, k, frame, True if tray_tampil is None else tray_tampil)


def pose_santai(frame=None, toleh=0.0, tray_offset=None, tray_tampil=None):
    D, k = hitung_pose(nampan=False, toleh=toleh, tray_offset=tray_offset)
    _pasang(D, k, frame, False if tray_tampil is None else tray_tampil)


def pose_melangkah(fase=0.25, frame=None, nampan=True, maju=False, siklus=0, toleh=0.0,
                   angkat=1.0, panjang_langkah=0.22, tray_offset=None,
                   tray_tampil=None):
    D, k = hitung_pose(nampan=nampan, fase=fase, maju=maju, siklus=siklus,
                       toleh=toleh, angkat=angkat,
                       panjang_langkah=panjang_langkah,
                       tray_offset=tray_offset)
    _pasang(D, k, frame, nampan if tray_tampil is None else tray_tampil)


def pose_menoleh(derajat=35.0, frame=None):
    """Hanya memutar kepala (beserta wajah, rambut, topi)."""
    rig = bpy.data.objects[P + "rig"]
    pb = rig.pose.bones[P + "kepala"]
    R = pb.bone.matrix_local
    sudut = math.radians(max(-70, min(70, derajat)))
    D = Matrix(M4(rot_sumbu((0, 0, 1), sudut), (0, 0, 1.015), (0, 0, 1.015)).tolist())
    q = (R.inverted() @ D @ R).to_quaternion()
    if frame is not None:
        q.make_compatible(pb.rotation_quaternion)
    pb.rotation_quaternion = q
    if frame is not None:
        pb.keyframe_insert("rotation_quaternion", frame=frame)
    bpy.context.view_layer.update()


def pose_mulut(buka=1.0, bentuk="A", frame=None):
    for b in ("A", "O", "I"):
        _key("mulut_" + b, max(0.0, min(1.0, buka)) if b == bentuk else 0.0, frame)


def pose_kedip(tutup=1.0, frame=None):
    _key("kedip", tutup, frame)


def animasi_jalan(mulai=1, selesai=96, frame_per_siklus=32, nampan=True, maju=True):
    for fr in range(mulai, selesai + 1, 2):
        u = (fr - mulai) / frame_per_siklus
        pose_melangkah(u % 1.0, frame=fr, nampan=nampan, maju=maju, siklus=int(u))


def animasi_dialog(mulai=1, selesai=96, langkah=3, benih=7):
    """Gerak mulut acak (tetap sama untuk benih yang sama) plus kedipan."""
    acak = random.Random(benih)
    for fr in range(mulai, selesai + 1, langkah):
        pose_mulut(acak.choice([0.0, 0.45, 0.7, 1.0]), acak.choice("AAOI"), frame=fr)
    pose_mulut(0.0, "A", frame=selesai + langkah)
    fr = mulai + 20
    while fr < selesai - 4:
        pose_kedip(0.0, frame=fr - 2)
        pose_kedip(1.0, frame=fr)
        pose_kedip(0.0, frame=fr + 2)
        fr += acak.randint(36, 70)


# -------------------------------------------------------------- KAMERA UJI
def siapkan_adegan_uji():
    """Kamera vertikal 720x1280, lampu, dan latar gelap untuk mencoba karakter."""
    sc = bpy.context.scene
    for nama in ("Cube", "Light", "Camera"):
        o = bpy.data.objects.get(nama)
        if o:
            bpy.data.objects.remove(o, do_unlink=True)
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.view_settings.view_transform = "Standard"
    w = sc.world or bpy.data.worlds.new(P + "dunia")
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.025, 0.040, 0.055, 1)
    bg.inputs["Strength"].default_value = 1.0
    cam = bpy.data.cameras.new(P + "kamera")
    cam.lens = 70
    oc = bpy.data.objects.new(P + "kamera", cam)
    sc.collection.objects.link(oc)
    oc.location = (0.55, -4.0, 1.12)
    oc.rotation_euler = (math.radians(87.0), 0, math.atan2(0.55, 4.0))
    sc.camera = oc
    for nama, lok, daya, warna in (("lampu_utama", (-1.4, -2.0, 2.4), 45, (1.0, 0.93, 0.82)),
                                   ("lampu_tepi", (1.6, 1.2, 1.9), 35, (0.45, 0.65, 1.0))):
        l = bpy.data.lights.new(P + nama, "AREA")
        l.energy, l.color, l.size = daya, warna, 0.8
        o = bpy.data.objects.new(P + nama, l)
        sc.collection.objects.link(o)
        o.location = lok
        d = np.array([0, 0, 1.0]) - np.array(lok)
        o.rotation_euler = (math.acos(-d[2] / np.linalg.norm(d)), 0, math.atan2(-d[0], d[1]))


if bpy is not None and __name__ == "__main__":
    bangun()
    siapkan_adegan_uji()
    if "render" in sys.argv:
        bpy.context.scene.render.filepath = "//lastri_uji.png"
        bpy.ops.render.render(write_still=True)
    print("LASTRI siap.")
