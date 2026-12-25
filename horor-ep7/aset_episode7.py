#!/usr/bin/env python3
"""Builder aset tetap Episode 7 (FINAL) horor Desa Sei Rotan.
'Siapa yang Mengetuk Kentongan Ketujuh?' — Mbah Karso penjaga
pintu air tua membuka pintu air tiap malam Jumat jam 12 agar
7 petak sawah dapat giliran sebelum subuh; 7 ketukan kentongan
= kode lama 1 ketukan 1 petak (bendungan tanpa sinyal HP).

Geografi: pintu air permanen BARU di saluran Sei Rotan x=-10,
y=-24 (selatan sumur tua ep6 -6,9;-19,6 dan pos ronda
-4,6;-16,5). Daun pintu kayu+baja melintang saluran, roda putar
besi + ulir di dek jembatan, abutmen beton kedua tebing
(pematang x=-11,2/-8,8), tangga + pagar jembatan. 7 petak sawah
di barat saluran (x -19..-12, petak 1 dekat pintu air di utara
sampai petak 7 terjauh di selatan; petak 7 kering coklat retak
-> hijau subur toggle). Mukena basah tergantung tiang bambu
dekat pos ronda menetes + genangan. Jejak basah pipih jalan
belakang pos -> pintu air. Kopi ronda (teko+gelas) + senter +
tongkat Mbah Karso.
Mbah Karso: karakter BARU AM_mbah_karso via generator_warga
(peci hitam, baju hijau tua garis, celana panjang coklat,
janggut putih) — bukan duplikat AM_mbah_karto yang sudah ada.
LOGIKA FISIK: daun pintu naik-turun di rel rangka, roda putar
pada poros ulir vertikal, air biru bening mengalir di bawah
daun terangkat ke saluran/petak, pematang di atas air petak,
jejak pipih menempel tanah, mukena tergantung tali di tiang.
Hukum 10 poin. Koleksi Aset_Horor_Ep7, root HE7_*.
Idempoten, TIDAK menyimpan blend.
"""
import math, os, sys
import bpy
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
DESA = os.path.dirname(BASE)
sys.path.insert(0, DESA); sys.path.insert(0, BASE)
import gaya_asalmula as G
import aset_episode2 as E2
import aset_episode4 as E4

scene = bpy.context.scene
col = bpy.data.collections.get("Aset_Horor_Ep7") or \
    bpy.data.collections.new("Aset_Horor_Ep7")
if col.name not in [c.name for c in scene.collection.children]:
    scene.collection.children.link(col)

def ke_col(root):
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    return root

M = E2.M
BETON = M("HE7_BetonPintuAir", (0.62, 0.60, 0.56), 0.95)
BETON_GELAP = M("HE7_BetonGelap", (0.45, 0.44, 0.41), 0.95)
LUMUT = M("HE7_Lumut", (0.22, 0.48, 0.20), 0.95)
KAYU = M("HE7_KayuPintu", (0.50, 0.36, 0.21), 0.9)
KAYU_MUDA = M("HE7_KayuMuda", (0.68, 0.50, 0.30), 0.85)
KAYU_GELAP = M("HE7_KayuGelap", (0.36, 0.25, 0.15), 0.9)
BAMBU = M("HE7_Bambu", (0.78, 0.66, 0.36), 0.85)
BESI = M("HE7_BesiPintu", (0.28, 0.34, 0.38), 0.35)
BESI_KARAT = M("HE7_BesiKarat", (0.55, 0.32, 0.18), 0.7)
AIR = M("HE7_AirBiruBening", (0.14, 0.52, 0.92), 0.08, emit=0.75)
AIR_TERANG = M("HE7_AirTerang", (0.45, 0.75, 0.95), 0.08, emit=0.35)
BUSA = M("HE7_BusaAir", (0.92, 0.97, 1.0), 0.3, emit=0.4)
BASAH = M("HE7_JejakBasah", (0.10, 0.17, 0.22), 0.08, emit=0.10)
TANAH = M("HE7_SetapakTanah", (0.52, 0.40, 0.27), 0.98)
PEMATANG = M("HE7_Pematang", (0.42, 0.34, 0.22), 0.98)
PADI = M("HE7_PadiHijau", (0.20, 0.62, 0.22), 0.8)
PADI_MUDA = M("HE7_PadiMuda", (0.42, 0.78, 0.26), 0.8)
PADI_TUA = M("HE7_PadiMenguning", (0.72, 0.72, 0.28), 0.8)
KERING = M("HE7_PetakKering", (0.62, 0.48, 0.32), 1.0)
RETAK = M("HE7_RetakKering", (0.36, 0.27, 0.18), 1.0)
PUTIH = M("HE7_MukenaBasah", (0.90, 0.93, 0.97), 0.35, emit=0.12)
TEKO = M("HE7_TekoEnamel", (0.16, 0.42, 0.72), 0.35)
KOPI = M("HE7_Kopi", (0.16, 0.09, 0.05), 0.25)
GELAS = M("HE7_Gelas", (0.92, 0.94, 0.95), 0.2)
SENTER = M("HE7_Senter", (0.85, 0.55, 0.14), 0.4)
LAMPU_SENTER = M("HE7_LampuSenter", (1.0, 0.92, 0.65), 0.2, emit=3.0)
JANGKUT = M("HE7_JanggutPutih", (0.94, 0.94, 0.92), 0.9)

GX, GY = -10.0, -24.0     # pusat pintu air di saluran
POS = (-4.6, -16.5)       # pos ronda

def tube(nama, parent, a, b, r, material):
    return E2.tube(nama, parent, a, b, r, material)

def cincin(parent, pos, r, material=AIR_TERANG, nama="HE7_riak"):
    """Riak air: cincin pipih menempel permukaan air (lathe ep6)."""
    seg = 28; verts, faces = [], []
    for rr, zz in ((r - 0.018, 0.0), (r, 0.014), (r + 0.018, 0.0)):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((rr * math.cos(a), rr * math.sin(a), zz))
    for j in range(2):
        for i in range(seg):
            a = j * seg + i; b = j * seg + (i + 1) % seg
            c = (j + 1) * seg + (i + 1) % seg; d = (j + 1) * seg + i
            faces.append((a, b, c, d))
    me = bpy.data.meshes.new(nama + "_mesh")
    me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(material)
    o.parent = parent; o.location = pos
    return o

def rumpun_padi(parent, pos, skala, material):
    r = G.empty("HE7_rumpun_padi", parent, pos)
    for i in range(7):
        a = i * 0.9
        G.cone("HE7_batang_padi", r,
               (0.07 * skala * math.cos(a), 0.07 * skala * math.sin(a),
                0.20 * skala),
               0.045 * skala, 0.004, 0.42 * skala, material,
               rot=(0.22 * math.sin(a), 0.22 * math.cos(a), 0))
    return r

def pastikan_karso():
    karso = bpy.data.objects.get("AM_mbah_karso")
    if karso:
        return karso
    import generator_warga as GW
    karso = GW.buat_warga("mbah_karso", jenis="pria", baju="hijau_tua",
                          motif="garis", celana="coklat", penutup="peci",
                          warna_penutup="hitam", tinggi=0.94,
                          pos=(-8.15, -22.6))
    # janggut + kumis putih penjaga tua (menempel dagu, di bawah mulut)
    d = G._parts(karso)
    kepala = d["kepala"]
    G.sphere("HE7_janggut_karso", kepala, (0, -0.27, -0.43),
             (0.11, 0.065, 0.11), JANGKUT, 16)
    G.sphere("HE7_kumis_karso", kepala, (0, -0.355, -0.135),
             (0.115, 0.035, 0.028), JANGKUT, 12)
    print("MBAH_KARSO_DIBUAT", karso.name, flush=True)
    return karso

def build():
    roots = [o for o in bpy.data.objects
             if o.parent is None and o.name.startswith("HE7_")]
    for o in roots:
        for x in [o] + list(o.children_recursive):
            try:
                bpy.data.objects.remove(x, do_unlink=True)
            except ReferenceError:
                pass
    aset = {}
    aset["karso"] = pastikan_karso()

    # ================= PINTU AIR =================
    pa = G.empty("HE7_pintu_air", None, (GX, GY, 0))
    # abutmen beton kedua tebing + sayap penahan tanah
    for sx in (-1, 1):
        ab = G.box("HE7_abutmen", pa, (1.55 * sx, 0, 0.55),
                   (1.15, 1.5, 1.10), BETON)
        G.outline_of(ab, pa, 1.02)
        G.box("HE7_abutmen_atas", pa, (1.55 * sx, 0, 1.13),
              (1.30, 1.65, 0.10), BETON_GELAP)
        for sy in (-1, 1):
            G.box("HE7_sayap_beton", pa, (1.85 * sx, 1.15 * sy, 0.38),
                  (0.55, 1.15, 0.76), BETON,
                  rot=(0, 0, math.radians(28 * sx * sy)))
        for i in range(4):  # lumut di kaki abutmen dekat air
            G.sphere("HE7_lumut_abutmen", pa,
                     (1.02 * sx, -0.55 + i * 0.36, 0.16),
                     (0.10, 0.14, 0.09), LUMUT, 8)
    # rangka tiang baja + balok atas penopang ulir
    for sx in (-1, 1):
        G.box("HE7_tiang_rangka", pa, (1.02 * sx, 0, 1.25),
              (0.16, 0.30, 2.50), BESI)
        G.box("HE7_rel_pintu", pa, (0.92 * sx, 0, 0.95),
              (0.07, 0.12, 1.90), BESI_KARAT)
    balok = G.box("HE7_balok_atas", pa, (0, 0, 2.52), (2.35, 0.34, 0.20), BESI)
    G.outline_of(balok, pa, 1.02)
    for sx in (-1, 1):  # diagonal penguat rangka
        tube("HE7_diagonal_rangka", pa, (1.02 * sx, 0.16, 2.42),
             (0.30 * sx, 0.16, 1.55), 0.035, BESI)
    # daun pintu kayu+baja (bergerak naik di rel; z dasar 0)
    daun = G.empty("HE7_daun_pintu", pa, (0, 0, 0))
    for i in range(6):
        papan = G.box("HE7_papan_pintu", daun, (0, 0, 0.16 + i * 0.27),
                      (1.78, 0.10, 0.25), KAYU if i % 2 else KAYU_GELAP)
        if i in (0, 5):
            G.outline_of(papan, daun, 1.015)
    for sx in (-0.62, 0.0, 0.62):  # plat baja tegak + baut
        G.box("HE7_plat_baja_pintu", daun, (sx, -0.075, 0.82),
              (0.16, 0.05, 1.62), BESI)
        for i in range(5):
            G.sphere("HE7_baut_pintu", daun, (sx, -0.11, 0.22 + i * 0.32),
                     (0.032,) * 3, BESI_KARAT, 8)
    for zz in (0.30, 1.34):  # pita baja melintang
        G.box("HE7_pita_baja_pintu", daun, (0, -0.07, zz),
              (1.82, 0.045, 0.13), BESI_KARAT)
    aset["daun_pintu"] = daun
    # ulir pengangkat dari daun ke balok + roda putar di atas balok
    ulir = G.cyl("HE7_ulir_pintu", pa, (0, 0, 2.05), 0.045, 1.15, BESI_KARAT)
    aset["ulir"] = ulir
    roda = G.empty("HE7_roda_putar", pa, (0, 0, 2.82))
    pts = [(0.46 * math.cos(a), 0.46 * math.sin(a), 0)
           for a in [i * math.tau / 24 for i in range(25)]]
    G.curve("HE7_roda_lingkar", roda, pts, 0.035, BESI_KARAT)
    for i in range(4):
        a = i * math.pi / 4
        tube("HE7_roda_jari", roda,
             (-0.46 * math.cos(a), -0.46 * math.sin(a), 0),
             (0.46 * math.cos(a), 0.46 * math.sin(a), 0), 0.026, BESI)
    G.cyl("HE7_roda_poros", roda, (0, 0, -0.10), 0.07, 0.30, BESI)
    for i in range(4):  # pegangan roda menonjol ke atas
        a = i * math.pi / 2 + 0.4
        G.cyl("HE7_roda_pegangan", roda,
              (0.46 * math.cos(a), 0.46 * math.sin(a), 0.10),
              0.030, 0.20, KAYU_MUDA)
    aset["roda_putar"] = roda
    # dek jembatan papan melintasi saluran + pagar sisi hulu
    for i in range(7):
        G.box("HE7_papan_jembatan", pa, (-1.65 + i * 0.55, 0.62, 1.16),
              (0.50, 0.85, 0.07), KAYU_MUDA if i % 2 else KAYU)
    for i in range(5):
        G.cyl("HE7_tiang_pagar", pa, (-1.75 + i * 0.88, 0.98, 1.55),
              0.035, 0.78, BAMBU)
    tube("HE7_palang_pagar", pa, (-1.80, 0.98, 1.92), (1.80, 0.98, 1.92),
         0.032, BAMBU)
    tube("HE7_palang_pagar_bawah", pa, (-1.80, 0.98, 1.58),
         (1.80, 0.98, 1.58), 0.026, BAMBU)
    # tangga besi tebing timur turun ke dek
    for i in range(4):
        G.box("HE7_anak_tangga", pa, (2.25, 0.62, 0.22 + i * 0.27),
              (0.55, 0.80, 0.06), BETON_GELAP)
    ke_col(pa); aset["pintu_air"] = pa

    # aliran air di bawah daun terangkat + busa + riak hilir
    alir = G.empty("HE7_aliran_air", None, (GX, GY, 0))
    G.box("HE7_air_jatuh", alir, (0, -0.24, 0.27), (1.66, 0.16, 0.44),
          AIR_TERANG, rot=(math.radians(16), 0, 0))
    G.box("HE7_air_hilir", alir, (0, -1.55, 0.085), (1.58, 2.6, 0.035), AIR)
    for i in range(9):
        G.sphere("HE7_busa", alir,
                 (-0.7 + (i % 3) * 0.62, -0.55 - (i // 3) * 0.45, 0.13),
                 (0.11, 0.085, 0.028), BUSA, 10)
    for i, ry in enumerate((-1.2, -2.1, -3.0)):
        cincin(alir, (0.2 * math.sin(i * 2.2), ry, 0.11), 0.44)
    ke_col(alir); aset["aliran"] = alir

    # air saluran naik segmen pintu air -> pos (toggle clue)
    naik = G.empty("HE7_air_saluran_naik", None, (0, 0, 0))
    G.box("HE7_saluran_naik_permukaan", naik, (GX, -20.5, 0.085),
          (1.55, 8.0, 0.02), AIR)
    for i, ry in enumerate((-23.0, -21.2, -19.4, -17.6)):
        cincin(naik, (GX + 0.25 * math.sin(i * 2.1), ry, 0.10), 0.42)
    ke_col(naik); aset["saluran_naik"] = naik

    # ================= 7 PETAK SAWAH =================
    petak_root = G.empty("HE7_tujuh_petak", None, (0, 0, 0))
    aset["air_petak"] = []
    for n in range(7):
        cy = -20.6 - n * 1.55          # petak 1 utara .. 7 terjauh selatan
        cx = -15.6
        petak = G.empty(f"HE7_petak_{n+1}", petak_root, (cx, cy, 0))
        # pematang keliling di atas air
        for dx, dy, sx, sy in ((0, 0.72, 7.2, 0.28), (0, -0.72, 7.2, 0.28),
                               (-3.55, 0, 0.28, 1.72), (3.55, 0, 0.28, 1.72)):
            G.box("HE7_pematang_petak", petak, (dx, dy, 0.10),
                  (sx, sy, 0.20), PEMATANG)
        if n < 6:
            G.box("HE7_air_petak", petak, (0, 0, 0.055), (6.9, 1.25, 0.03), AIR)
            mat_padi = (PADI, PADI_MUDA, PADI, PADI_TUA, PADI_MUDA, PADI)[n]
            for ix in range(9):
                for iy in range(2):
                    rumpun_padi(petak, (-3.0 + ix * 0.75,
                                        -0.32 + iy * 0.64, 0.06),
                                0.85 + 0.1 * ((ix + iy + n) % 3), mat_padi)
        # saluran kecil penghubung dari saluran utama ke petak (toggle)
        masuk = G.empty(f"HE7_air_masuk_petak_{n+1}", petak_root, (0, 0, 0))
        G.box("HE7_alur_masuk", masuk, (-11.85, cy, 0.03), (0.55, 0.22, 0.02),
              AIR)
        cincin(masuk, (-12.05, cy, 0.10), 0.30)
        aset["air_petak"].append(masuk)
    # petak 7 terjauh: kering retak vs hijau (toggle payoff)
    cy7 = -20.6 - 6 * 1.55
    kering = G.empty("HE7_petak7_kering", petak_root, (-15.6, cy7, 0))
    G.box("HE7_tanah_kering", kering, (0, 0, 0.045), (6.9, 1.25, 0.03), KERING)
    for i in range(14):
        G.box("HE7_retak", kering,
              (-3.1 + (i % 7) * 1.0, -0.4 + (i // 7) * 0.8, 0.065),
              (0.55, 0.035, 0.012), RETAK,
              rot=(0, 0, math.radians(18 * ((i * 37) % 5 - 2))))
    for ix in range(6):
        rumpun_padi(kering, (-2.7 + ix * 1.05, 0.1 * ((ix % 2) * 2 - 1), 0.05),
                    0.45, KERING)
    hijau = G.empty("HE7_petak7_hijau", petak_root, (-15.6, cy7, 0))
    G.box("HE7_air_petak7", hijau, (0, 0, 0.055), (6.9, 1.25, 0.03), AIR)
    for ix in range(9):
        for iy in range(2):
            rumpun_padi(hijau, (-3.0 + ix * 0.75, -0.32 + iy * 0.64, 0.06),
                        0.9, PADI_MUDA if ix % 2 else PADI)
    aset["petak7_kering"] = kering; aset["petak7_hijau"] = hijau
    ke_col(petak_root); aset["petak"] = petak_root

    # ================= MUKENA BASAH DEKAT POS =================
    muk = G.empty("HE7_mukena_basah", None, (-6.35, -18.95, 0))
    for sx in (-1, 1):
        G.cyl("HE7_tiang_jemuran", muk, (0.85 * sx, 0, 0.95), 0.04, 1.9, BAMBU)
    tube("HE7_palang_jemuran", muk, (-0.92, 0, 1.86), (0.92, 0, 1.86),
         0.032, BAMBU)
    kain = E2.buat_mukena("HE7_mukena_kain", PUTIH, PUTIH, basah=True)
    # buat_mukena menaruh root di MUKENA_POS ep2; pindahkan ke palang
    kain.parent = muk
    kain.location = (-0.25, 0, 1.84)
    kain.rotation_euler = (0, 0, math.radians(18))
    kain.scale = (0.70, 0.70, 0.70)  # genangan mukena tepat di tanah
    ke_col(muk); aset["mukena"] = muk

    # ================= JEJAK BASAH JALAN BELAKANG =================
    jejak = G.empty("HE7_jejak_basah", None, (0, 0, 0))
    jalur = [(-5.6, -17.6), (-6.3, -18.6), (-6.9, -19.9), (-7.4, -21.2),
             (-7.9, -22.4), (-8.15, -23.3)]
    for i, (jx, jy) in enumerate(jalur):
        E4.jejak(jejak, (jx + (0.17 if i % 2 else -0.17), jy, 0.008),
                 168, 0.58, BASAH, tepi=False)
    G.sphere("HE7_genangan_pintu", jejak, (-8.3, -23.9, 0.006),
             (0.45, 0.32, 0.012), BASAH, 16)
    ke_col(jejak); aset["jejak_basah"] = jejak

    # setapak tanah jalan belakang pos -> pintu air (di tanah)
    setapak = G.empty("HE7_setapak_belakang", None, (0, 0, 0))
    for i in range(9):
        u = i / 8
        x = -5.2 + (-8.2 + 5.2) * u + 0.25 * math.sin(u * 5.0)
        y = -17.2 + (-23.6 + 17.2) * u
        G.sphere("HE7_batu_setapak", setapak, (x, y, 0.015),
                 (0.33, 0.26, 0.016), TANAH, 12)
    ke_col(setapak); aset["setapak"] = setapak

    # ================= KOPI RONDA + SENTER + TONGKAT =================
    kopi = G.empty("HE7_kopi_ronda", None, (-3.55, -17.6, 0))
    G.cyl("HE7_nampan", kopi, (0, 0, 0.30), 0.42, 0.035, BAMBU)
    for dx, dy in ((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3)):
        G.cyl("HE7_nampan_kaki", kopi, (dx, dy, 0.14), 0.03, 0.28, KAYU)
    teko = G.empty("HE7_teko", kopi, (-0.14, 0.05, 0.32))
    badan = G.sphere("HE7_teko_badan", teko, (0, 0, 0.16),
                    (0.17, 0.17, 0.15), TEKO, 18)
    G.outline_of(badan, teko, 1.03)
    G.cyl("HE7_teko_tutup", teko, (0, 0, 0.32), 0.09, 0.05, TEKO)
    G.sphere("HE7_teko_knop", teko, (0, 0, 0.37), (0.04,) * 3, KAYU_GELAP, 10)
    tube("HE7_teko_cucuk", teko, (0.14, 0, 0.18), (0.30, 0, 0.30), 0.035, TEKO)
    pts = [(-0.16, 0, 0.26), (-0.28, 0, 0.20), (-0.28, 0, 0.08),
           (-0.16, 0, 0.04)]
    G.curve("HE7_teko_gagang", teko, pts, 0.022, KAYU_GELAP)
    for i, (gx, gy) in enumerate(((0.22, -0.16), (0.26, 0.14), (0.02, -0.28))):
        G.cone("HE7_gelas_kopi", kopi, (gx, gy, 0.37), 0.055, 0.075, 0.11,
               GELAS)
        G.cyl("HE7_isi_kopi", kopi, (gx, gy, 0.415), 0.068, 0.015, KOPI)
    ke_col(kopi); aset["kopi"] = kopi

    senter = G.empty("HE7_senter", None, (-3.1, -18.3, 0.09))
    G.cyl("HE7_senter_badan", senter, (0, 0, 0), 0.055, 0.26, SENTER,
          rot=(math.radians(90), 0, 0))
    G.cone("HE7_senter_kepala", senter, (0, -0.17, 0), 0.085, 0.055, 0.10,
           SENTER, rot=(math.radians(-90), 0, 0))
    G.cyl("HE7_senter_kaca", senter, (0, -0.225, 0), 0.078, 0.015,
          LAMPU_SENTER, rot=(math.radians(90), 0, 0))
    ke_col(senter); aset["senter"] = senter

    tongkat = G.empty("HE7_tongkat_karso", None, (-7.75, -22.35, 0))
    tube("HE7_tongkat_batang", tongkat, (0, 0, 0.02), (0.10, 0, 1.12),
         0.028, KAYU_GELAP)
    G.sphere("HE7_tongkat_knop", tongkat, (0.10, 0, 1.14), (0.05,) * 3,
             KAYU_MUDA, 10)
    ke_col(tongkat); aset["tongkat"] = tongkat

    print("ASET_EP7_DIBANGUN", sorted(aset.keys()), flush=True)
    return aset

if __name__ == "__main__":
    build()
