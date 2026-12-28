# -*- coding: utf-8 -*-
"""Bambu nyata Desa Sei Rotan (dipatenkan 28 Des 2026).

Batang bambu beruas/buku jelas: ruas hijau-kuning berselang, cincin buku
pucat menonjol di tiap sambungan, cabang miring dari buku atas, daun bambu
panjang sempit merunduk. Bukan tiang polos.
Pakai helper proyek karakter_desa_claude_v3.G (box/cyl/kapsul/bola).
"""
import math
import karakter_desa_claude_v3 as K

M = lambda c, k=0.6: K._mat(c, k)
MAT_RUAS_MUDA = M((0.16, 0.42, 0.08), 0.45)    # hijau segar
MAT_RUAS_TUA = M((0.45, 0.48, 0.13), 0.5)      # hijau kekuningan
MAT_BUKU = M((0.72, 0.68, 0.42), 0.55)         # cincin buku pucat
MAT_DAUN = M((0.05, 0.48, 0.04), 0.65)
MAT_DAUN_MUDA = M((0.14, 0.50, 0.06), 0.65)


def _daun(nm, pangkal, arah, panjang, mat, props):
    """Daun bambu: bilah panjang sempit merunduk dari pangkal cabang."""
    dx, dy, dz = arah
    ujung = (pangkal[0] + dx * panjang, pangkal[1] + dy * panjang,
             pangkal[2] + dz * panjang - 0.35 * panjang)
    o = K.G.kapsul(nm, pangkal, ujung, 0.024, 0.003, mat)
    o.scale = (1.0, 1.0, 0.35)
    props.append(o)
    return o


def batang_bambu(nm, x, y, z, tinggi=4.2, r=0.045, miring=(0.0, 0.0),
                 daun=True, props=None, ruas_panjang=0.42):
    """Satu batang bambu beruas dari tanah (z) ke atas.

    miring: (dx, dy) geser ujung per meter tinggi. props: list penampung
    objek agar pemanggil bisa membersihkan. Kembalikan list objek.
    """
    props = props if props is not None else []
    n = max(2, int(tinggi / ruas_panjang))
    for i in range(n):
        z0 = z + tinggi * i / n
        z1 = z + tinggi * (i + 1) / n
        rr = r * (1.0 - 0.45 * i / n)
        cx0, cy0 = x + miring[0] * (z0 - z), y + miring[1] * (z0 - z)
        cx1, cy1 = x + miring[0] * (z1 - z), y + miring[1] * (z1 - z)
        mat = MAT_RUAS_MUDA if i % 2 == 0 else MAT_RUAS_TUA
        props.append(K.G.kapsul("%s_ruas%d" % (nm, i), (cx0, cy0, z0),
                                (cx1, cy1, z1), rr, rr * 0.96, mat))
        # cincin buku menonjol di sambungan ruas
        if i > 0:
            props.append(K.G.cyl("%s_buku%d" % (nm, i), rr * 1.22, 0.035,
                                 (cx0, cy0, z0), MAT_BUKU))
        # cabang + daun dari buku atas
        if daun and i >= n // 2:
            for j in range(3):
                a = 2.1 * i + 2.09 * j
                arah = (math.cos(a), math.sin(a), 0.55)
                pangkal = (cx0, cy0, z0 + 0.03)
                ujung_c = (cx0 + arah[0] * 0.42, cy0 + arah[1] * 0.42,
                           z0 + 0.26)
                props.append(K.G.kapsul("%s_cabang%d_%d" % (nm, i, j),
                                        pangkal, ujung_c, 0.011, 0.005,
                                        MAT_RUAS_TUA))
                for d in range(4):
                    t = 0.35 + 0.2 * d
                    p = (cx0 + arah[0] * 0.42 * t, cy0 + arah[1] * 0.42 * t,
                         z0 + 0.26 * t)
                    aa = a + (d - 1.5) * 0.45
                    _daun("%s_daun%d_%d_%d" % (nm, i, j, d), p,
                          (math.cos(aa), math.sin(aa), 0.25), 0.48,
                          MAT_DAUN_MUDA if d % 2 else MAT_DAUN, props)
    return props


def rumpun_bambu(nm, x, y, z, n=7, props=None, sebar=0.55):
    """Rumpun bambu: beberapa batang beruas miring keluar + daun."""
    props = props if props is not None else []
    for i in range(n):
        a = 2 * math.pi * i / n
        bx = x + sebar * 0.6 * math.cos(a + 0.7)
        by = y + sebar * 0.6 * math.sin(a + 0.7)
        tinggi = 3.4 + 0.9 * ((i * 37) % 5) / 4
        batang_bambu("%s_b%d" % (nm, i), bx, by, z, tinggi=tinggi,
                     r=0.055 + 0.01 * (i % 3),
                     miring=(0.10 * math.cos(a), 0.10 * math.sin(a)),
                     props=props)
    return props


def tongkat_ukur_bambu(nm, x, y, z_dasar, tinggi=1.2, props=None):
    """Tongkat ukur dari batang bambu beruas + tanda merah tiap ruas."""
    props = props if props is not None else []
    batang_bambu(nm, x, y, z_dasar, tinggi=tinggi, r=0.03, daun=False,
                 props=props, ruas_panjang=0.24)
    for i in range(4):
        props.append(K.G.cyl("%s_tanda%d" % (nm, i), 0.038, 0.03,
                             (x, y, z_dasar + 0.18 + i * 0.24),
                             M((0.6, 0.04, 0.02), 0.6)))
    return props
