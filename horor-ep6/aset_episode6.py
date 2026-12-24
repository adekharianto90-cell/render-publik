#!/usr/bin/env python3
"""Builder aset tetap Episode 6 horor Desa Sei Rotan (24 Des 2026).
'Sumur Tua yang Berbisik Memanggil Nama Warga' — Pak Joyo beternak
lele di sumur tua tak terpakai, diberi sisa makanan warung; bisikan
= gema dinding sumur, gelembung = lele naik permukaan.

Geografi: sumur tua permanen BARU di belakang pos ronda
(-6,9;-19,6), antara pos ronda (-4,6;-16,5, kentongan
-3,9;-15,65) dan saluran Sei Rotan (x=-10, pematang timur x=-8,8).
Bebas jalan utama (x=0), bebas pohon_02 (-6,36;-13,67), kambing
(-6,4;-21,5) 1,9 m di selatan sumur, lampu jalan (-2,7;-20).
Dekat saluran agar clue air sumur + air saluran naik bersamaan
masuk akal dan terbaca satu frame dengan kentongan.
Sumur lama desa (9,-18) tetap sumur harian warga, tidak dipakai.

Isi: bibir sumur batu/bata melingkar berlumut, dinding dalam gelap,
air biru bening terlihat di dalam (normal z0,30 / naik z0,64),
tiang + atap kecil genteng + kerekan tali + timba kayu,
setapak tanah ke pos ronda, semak rumpun daun berlapis
nyata (buat_semak_nyata, BUKAN bola hijau), lele bentuk asli
(badan licin memanjang, kepala pipih lebar, kumis/sungut 4 pasang,
sirip dada/punggung/ekor pipih) di air sumur + ember panen + wajan,
gelembung + riak, keranjang sisa warung (nasi/sayur/tulang/daun
pisang), pakan tabur, tungku + wajan masak di depan pos ronda,
alat bersih-bersih (sikat/ember/gayung/karung daun), jejak basah
pipih sumur->saluran, air saluran naik.
LOGIKA FISIK: timba tergantung tali kerekan tepat di atas mulut
sumur; lele menyentuh permukaan air, kepala naik saat diberi pakan;
ember/wajan/tungku menempel tanah; air biru bening; jejak pipih
menempel tanah. Koleksi Aset_Horor_Ep6, root HE6_*.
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
col = bpy.data.collections.get("Aset_Horor_Ep6") or \
    bpy.data.collections.new("Aset_Horor_Ep6")
if col.name not in [c.name for c in scene.collection.children]:
    scene.collection.children.link(col)

def ke_col(root):
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    return root

M = E2.M
BATU = M("HE6_BatuSumur", (0.58, 0.55, 0.50), 0.95)
BATU_GELAP = M("HE6_BatuSumurGelap", (0.42, 0.40, 0.37), 0.95)
BATA = M("HE6_BataTua", (0.62, 0.34, 0.24), 0.95)
BATA2 = M("HE6_BataTua2", (0.55, 0.30, 0.22), 0.95)
DINDING_DALAM = M("HE6_DindingDalamSumur", (0.16, 0.17, 0.16), 1.0)
LUMUT = M("HE6_Lumut", (0.22, 0.48, 0.20), 0.95)
LUMUT_MUDA = M("HE6_LumutMuda", (0.38, 0.62, 0.24), 0.95)
KAYU = M("HE6_KayuTua", (0.48, 0.34, 0.20), 0.9)
KAYU_MUDA = M("HE6_KayuMuda", (0.68, 0.50, 0.30), 0.85)
KAYU_GELAP = M("HE6_KayuGelap", (0.36, 0.25, 0.15), 0.9)
BAMBU = M("HE6_Bambu", (0.78, 0.66, 0.36), 0.85)
GENTENG = M("HE6_GentengTerakota", (0.80, 0.38, 0.21), 0.85, emit=0.24)
GENTENG_GELAP = M("HE6_GentengBayang", (0.62, 0.28, 0.17), 0.9, emit=0.08)
AIR = M("HE6_AirSumur", (0.14, 0.52, 0.92), 0.08, emit=0.75)
AIR_TERANG = M("HE6_AirTerang", (0.45, 0.75, 0.95), 0.08, emit=0.30)
GELEMBUNG = M("HE6_Gelembung", (0.80, 0.93, 1.0), 0.05, emit=0.55)
TALI = M("HE6_TaliTimba", (0.62, 0.45, 0.24), 0.9)
BESI = M("HE6_Besi", (0.30, 0.32, 0.36), 0.4)
WAJAN = M("HE6_Wajan", (0.14, 0.14, 0.16), 0.45)
MINYAK = M("HE6_MinyakWajan", (0.95, 0.72, 0.28), 0.15, emit=0.25)
BARA = M("HE6_Bara", (1.0, 0.42, 0.10), 0.6, emit=2.6)
API = M("HE6_ApiKecil", (1.0, 0.62, 0.16), 0.5, emit=3.2)
ARANG = M("HE6_Arang", (0.10, 0.09, 0.09), 0.9)
LELE = M("HE6_Lele", (0.42, 0.48, 0.55), 0.18, emit=0.30)
LELE_BAWAH = M("HE6_LelePerut", (0.62, 0.62, 0.58), 0.35)
LELE_SIRIP = M("HE6_LeleSirip", (0.10, 0.11, 0.14), 0.4, emit=0.06)
LELE_GORENG = M("HE6_LeleGoreng", (0.72, 0.44, 0.18), 0.45, emit=0.05)
MATA = M("HE6_MataLele", (0.05, 0.05, 0.06), 0.4)
NASI = M("HE6_SisaNasi", (0.96, 0.94, 0.88), 0.9)
SAYUR = M("HE6_SisaSayur", (0.30, 0.58, 0.24), 0.85)
DAUN_PISANG = M("HE6_DaunPisang", (0.24, 0.62, 0.26), 0.7)
TULANG = M("HE6_TulangIkan", (0.92, 0.90, 0.82), 0.7)
EMBER_BIRU = M("HE6_EmberBiru", (0.16, 0.38, 0.78), 0.5)
EMBER_MERAH = M("HE6_EmberMerah", (0.78, 0.22, 0.18), 0.5)
KARUNG = M("HE6_KarungDaun", (0.62, 0.50, 0.34), 0.95)
TANAH = M("HE6_SetapakTanah", (0.66, 0.50, 0.34), 0.98)
PAVING = M("HE6_PavingBatu", (0.60, 0.57, 0.52), 0.95)
BASAH = M("HE6_JejakBasah", (0.10, 0.17, 0.22), 0.08, emit=0.10)
PIRING = M("HE6_Piring", (0.94, 0.93, 0.90), 0.35)
SAMBAL = M("HE6_Sambal", (0.80, 0.18, 0.10), 0.4, emit=0.08)

SX, SY = -6.9, -19.6          # pusat sumur tua
BIBIR_Z = 0.80                # puncak bibir sumur
AIR_Z = 0.60                  # permukaan air normal
AIR_NAIK_Z = 0.72             # permukaan air naik Jumat jam 12
POS = (-4.6, -16.5)           # pos ronda
TUNGKU_POS = (-3.02, -17.85)  # tungku masak depan pos ronda (tanah)

def tube(nama, parent, a, b, r, material):
    return E2.tube(nama, parent, a, b, r, material)

def lathe(nama, parent, profil, material, seg=28):
    """Permukaan putar dari profil [(r,z),...] mengelilingi sumbu Z."""
    verts, faces = [], []
    for r, z in profil:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(profil) - 1):
        for i in range(seg):
            a = j * seg + i
            b = j * seg + (i + 1) % seg
            c = (j + 1) * seg + (i + 1) % seg
            d = (j + 1) * seg + i
            faces.append((a, b, c, d))
    me = bpy.data.meshes.new(nama + "_mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    if material:
        me.materials.append(material)
    if parent:
        o.parent = parent
    return o

def cincin_riak(parent, pos, r, material=AIR_TERANG):
    """Riak air: cincin pipih menempel permukaan air."""
    o = lathe("HE6_riak", parent,
              [(r - 0.018, 0.0), (r, 0.012), (r + 0.018, 0.0)],
              material, seg=32)
    o.location = pos
    return o

def lele(parent, pos, yaw_deg, skala=1.0, material=LELE,
         kepala_naik=0.0, nama="HE6_lele"):
    """Lele bentuk asli: badan licin memanjang tanpa sisik, kepala
    pipih lebar, mulut lebar, kumis/sungut 4 pasang, sirip dada
    kecil, sirip punggung panjang rendah, ekor pipih tegak.
    Kepala di +Y lokal. kepala_naik: miring kepala ke atas (rad)
    saat menyambar pakan di permukaan."""
    r = G.empty(nama, parent, pos)
    r.rotation_euler = (kepala_naik, 0, math.radians(yaw_deg))
    s = skala
    badan = G.sphere("HE6_lele_badan", r, (0, -0.05 * s, 0),
                     (0.085 * s, 0.30 * s, 0.070 * s), material, 20)
    G.outline_of(badan, r, 1.035)
    G.sphere("HE6_lele_perut", r, (0, -0.02 * s, -0.045 * s),
             (0.070 * s, 0.24 * s, 0.040 * s), LELE_BAWAH, 16)
    kepala = G.sphere("HE6_lele_kepala", r, (0, 0.24 * s, 0.01 * s),
                      (0.115 * s, 0.14 * s, 0.062 * s), material, 20)
    G.outline_of(kepala, r, 1.035)
    # mulut lebar melengkung di ujung kepala
    tube("HE6_lele_mulut", r, (-0.075 * s, 0.335 * s, -0.01 * s),
         (0, 0.365 * s, -0.02 * s), 0.010 * s, LELE_SIRIP)
    tube("HE6_lele_mulut", r, (0, 0.365 * s, -0.02 * s),
         (0.075 * s, 0.335 * s, -0.01 * s), 0.010 * s, LELE_SIRIP)
    for sx in (-1, 1):
        G.sphere("HE6_lele_mata", r, (0.062 * sx * s, 0.27 * s, 0.055 * s),
                 (0.020 * s,) * 3, MATA, 10)
        # kumis panjang dari sudut mulut + kumis pendek hidung/dagu
        tube("HE6_lele_kumis", r, (0.07 * sx * s, 0.33 * s, 0),
             (0.19 * sx * s, 0.45 * s, 0.02 * s), 0.008 * s, LELE_SIRIP)
        tube("HE6_lele_kumis", r, (0.19 * sx * s, 0.45 * s, 0.02 * s),
             (0.29 * sx * s, 0.50 * s, 0.05 * s), 0.006 * s, LELE_SIRIP)
        tube("HE6_lele_kumis", r, (0.03 * sx * s, 0.35 * s, 0.03 * s),
             (0.10 * sx * s, 0.49 * s, 0.07 * s), 0.006 * s, LELE_SIRIP)
        tube("HE6_lele_kumis", r, (0.04 * sx * s, 0.33 * s, -0.04 * s),
             (0.14 * sx * s, 0.45 * s, -0.05 * s), 0.006 * s, LELE_SIRIP)
        # sirip dada kecil di belakang insang
        G.cone("HE6_lele_sirip_dada", r, (0.105 * sx * s, 0.10 * s, -0.01 * s),
               0.055 * s, 0.0, 0.13 * s, LELE_SIRIP,
               rot=(0, math.radians(75 * sx), 0), scale=(1.0, 0.35, 1.0))
    # sirip punggung panjang rendah + sirip ekor pipih tegak
    G.cone("HE6_lele_sirip_punggung", r, (0, -0.10 * s, 0.075 * s),
           0.16 * s, 0.0, 0.07 * s, LELE_SIRIP, scale=(0.16, 1.0, 1.0))
    G.cone("HE6_lele_ekor", r, (0, -0.40 * s, 0),
           0.10 * s, 0.0, 0.18 * s, LELE_SIRIP,
           rot=(math.radians(-90), 0, 0), scale=(0.22, 1.0, 1.0))
    return r

def ember(parent, pos, material, r_atas=0.24, tinggi=0.36,
          air=True, nama="HE6_ember"):
    r = G.empty(nama, parent, pos)
    badan = G.cone("HE6_ember_badan", r, (0, 0, tinggi / 2),
                   r_atas * 0.78, r_atas, tinggi, material)
    G.outline_of(badan, r, 1.03)
    G.cyl("HE6_ember_bibir", r, (0, 0, tinggi), r_atas + 0.012, 0.035,
          material)
    if air:
        G.cyl("HE6_ember_air", r, (0, 0, tinggi - 0.045), r_atas - 0.02,
              0.02, AIR)
    # gagang lengkung besi
    pts = [(-r_atas, 0, tinggi - 0.02), (-r_atas * 0.7, 0, tinggi + 0.20),
           (0, 0, tinggi + 0.27), (r_atas * 0.7, 0, tinggi + 0.20),
           (r_atas, 0, tinggi - 0.02)]
    G.curve("HE6_ember_gagang", r, pts, 0.014, BESI)
    return r

def build():
    roots = [o for o in bpy.data.objects
             if o.parent is None and o.name.startswith("HE6_")]
    for o in roots:
        for x in [o] + list(o.children_recursive):
            try:
                bpy.data.objects.remove(x, do_unlink=True)
            except ReferenceError:
                pass
    aset = {}

    # ================= SUMUR TUA =================
    sumur = G.empty("HE6_sumur_tua", None, (SX, SY, 0))
    # alas paving batu lingkaran + setapak tanah ke pos ronda
    alas = G.cyl("HE6_alas_paving", sumur, (0, 0, 0.025), 1.30, 0.05, PAVING)
    G.outline_of(alas, sumur, 1.012)
    for i in range(10):  # garis paving radial
        a = i * math.pi / 5
        tube("HE6_paving_garis", sumur,
             (0.88 * math.cos(a), 0.88 * math.sin(a), 0.052),
             (1.28 * math.cos(a), 1.28 * math.sin(a), 0.052),
             0.012, BATU_GELAP)
    jalur = ((0.9, 0.75), (1.55, 1.35), (1.95, 1.95))
    for i in range(len(jalur) - 1):
        (x1, y1), (x2, y2) = jalur[i], jalur[i + 1]
        seg = G.box("HE6_setapak_sumur", sumur,
                    ((x1 + x2) / 2, (y1 + y2) / 2, 0.022),
                    (1.0, math.hypot(x2 - x1, y2 - y1) + 0.4, 0.045), TANAH,
                    rot=(0, 0, math.atan2(x2 - x1, -(y2 - y1)) + math.pi))
    # dinding luar bata/batu melingkar + bibir + dinding dalam gelap
    luar = lathe("HE6_dinding_luar", sumur,
                 [(0.92, 0.02), (0.90, 0.30), (0.87, 0.58), (0.86, 0.74)],
                 BATU, seg=32)
    G.outline_of(luar, sumur, 1.018)
    bibir = lathe("HE6_bibir_sumur", sumur,
                  [(0.86, 0.72), (0.88, BIBIR_Z), (0.74, BIBIR_Z + 0.035),
                   (0.63, BIBIR_Z), (0.62, 0.72)],
                  BATU_GELAP, seg=32)
    dalam = lathe("HE6_dinding_dalam", sumur,
                  [(0.62, 0.74), (0.62, 0.20), (0.60, -0.55)],
                  DINDING_DALAM, seg=32)
    # deretan bata tua tampak di dinding luar (3 lapis, selang-seling)
    for lapis, bz in enumerate((0.18, 0.40, 0.62)):
        for i in range(14):
            a = (i + lapis * 0.5) * 2 * math.pi / 14
            rr = 0.905 - lapis * 0.018
            G.box("HE6_bata_dinding", sumur,
                  (rr * math.cos(a), rr * math.sin(a), bz),
                  (0.30, 0.055, 0.16), BATA if (i + lapis) % 2 else BATA2,
                  rot=(0, 0, a + math.pi / 2))
    # batu bibir tidak rata (sumur tua) menempel puncak bibir
    for i in range(12):
        a = i * 2 * math.pi / 12 + 0.13
        G.box("HE6_batu_bibir", sumur,
              (0.755 * math.cos(a), 0.755 * math.sin(a),
               BIBIR_Z + 0.045 + 0.012 * math.sin(i * 2.7)),
              (0.34, 0.20, 0.09), BATU if i % 2 else BATU_GELAP,
              rot=(0, 0, a + math.pi / 2))
    # lumut menempel dinding luar + bibir (setengah terbenam, tidak melayang)
    for i in range(16):
        a = i * 2.4 + 0.4
        zz = 0.14 + 0.55 * ((i * 37) % 10) / 10
        rr = 0.90 - zz * 0.05
        G.sphere("HE6_lumut_dinding", sumur,
                 (rr * math.cos(a), rr * math.sin(a), zz),
                 (0.095, 0.095, 0.042), LUMUT if i % 2 else LUMUT_MUDA, 10)
    for i in range(8):
        a = i * 0.85 + 0.2
        G.sphere("HE6_lumut_bibir", sumur,
                 (0.78 * math.cos(a), 0.78 * math.sin(a), BIBIR_Z + 0.075),
                 (0.088, 0.088, 0.024), LUMUT_MUDA, 10)
    # air biru bening di dalam sumur (normal) + riak
    air = G.empty("HE6_air_sumur", sumur, (0, 0, 0))
    G.cyl("HE6_air_permukaan", air, (0, 0, AIR_Z), 0.615, 0.025, AIR)
    cincin_riak(air, (0.12, -0.08, AIR_Z + 0.016), 0.30)
    cincin_riak(air, (-0.18, 0.14, AIR_Z + 0.016), 0.20)
    aset["air_normal"] = air
    # air naik Jumat jam 12 (toggle, bawaan tersembunyi saat gabung)
    air_naik = G.empty("HE6_air_sumur_naik", sumur, (0, 0, 0))
    G.cyl("HE6_air_naik_permukaan", air_naik, (0, 0, AIR_NAIK_Z),
          0.615, 0.025, AIR)
    cincin_riak(air_naik, (0.10, -0.06, AIR_NAIK_Z + 0.016), 0.38)
    cincin_riak(air_naik, (-0.15, 0.12, AIR_NAIK_Z + 0.016), 0.24)
    cincin_riak(air_naik, (0.02, 0.02, AIR_NAIK_Z + 0.016), 0.50)
    aset["air_naik"] = air_naik
    # gelembung naik dari lele (toggle)
    gelembung = G.empty("HE6_gelembung", sumur, (0, 0, 0))
    for i, (gx, gy, gr) in enumerate(((0.28, -0.14, 0.055),
                                      (0.38, -0.02, 0.042),
                                      (0.18, 0.04, 0.036),
                                      (0.05, 0.22, 0.048),
                                      (0.30, 0.20, 0.034),
                                      (-0.12, -0.28, 0.040),
                                      (0.42, 0.14, 0.032))):
        G.sphere("HE6_gelembung_bola", gelembung, (gx, gy, AIR_Z + 0.10),
                 (gr * 2.1, gr * 2.1, gr * 1.6), GELEMBUNG, 12)
    aset["gelembung"] = gelembung

    # tiang kerekan utara-selatan (mulut sumur terbuka ke timur/kamera)
    for sy in (-1, 1):
        tiang = G.cyl("HE6_tiang_kerekan", sumur, (0, 1.02 * sy, 1.12),
                      0.065, 2.24, KAYU)
        G.outline_of(tiang, sumur, 1.04)
        G.box("HE6_tiang_umpak", sumur, (0, 1.02 * sy, 0.09),
              (0.30, 0.30, 0.18), BATU_GELAP)
        tube("HE6_tiang_sokong", sumur, (0, 1.02 * sy, 1.85),
             (0.42, 1.30 * sy, 0.06), 0.038, KAYU)
    # palang + kerekan silinder kayu sumbu Y + engkol
    kerekan = G.empty("HE6_kerekan", sumur, (0, 0, 2.02))
    drum = G.cyl("HE6_kerekan_drum", kerekan, (0, 0, 0), 0.095, 1.55,
                 KAYU_MUDA, rot=(math.radians(90), 0, 0))
    G.outline_of(drum, kerekan, 1.04)
    for sy in (-0.62, 0.62):
        G.cyl("HE6_kerekan_piringan", kerekan, (0, sy, 0), 0.16, 0.05,
              KAYU, rot=(math.radians(90), 0, 0))
    for i in range(5):  # lilitan tali di drum
        G.cyl("HE6_kerekan_lilitan", kerekan, (0, -0.16 + i * 0.08, 0),
              0.108, 0.045, TALI, rot=(math.radians(90), 0, 0))
    tube("HE6_kerekan_engkol", kerekan, (0, 0.82, 0), (0.30, 0.82, 0),
         0.028, BESI)
    tube("HE6_kerekan_gagang", kerekan, (0.30, 0.82, 0), (0.30, 1.02, 0),
         0.032, KAYU_MUDA)
    aset["kerekan"] = kerekan
    # atap kecil genteng dua lereng UTUH di atas kerekan: panel
    # landai bertemu bubungan, lisplang kayu di tepi bawah+ujung,
    # rusuk genteng memanjang agar terbaca genteng bukan papan hitam
    for sx in (-1, 1):
        atap = G.box("HE6_atap_sumur", sumur, (0.44 * sx, 0, 2.58),
                     (0.98, 2.20, 0.08), GENTENG,
                     rot=(0, math.radians(-21 * sx), 0))
        for i in range(4):  # rusuk genteng sejajar bubungan
            rx = sx * (0.14 + i * 0.22)
            rz = 2.58 + (0.44 - abs(rx)) * math.tan(math.radians(21)) + 0.055
            tube("HE6_rusuk_genteng", sumur, (rx, -1.08, rz),
                 (rx, 1.08, rz), 0.028, GENTENG_GELAP)
        tube("HE6_lisplang_atap", sumur, (0.90 * sx, -1.12, 2.42),
             (0.90 * sx, 1.12, 2.42), 0.045, KAYU_GELAP)
        for sy in (-1, 1):
            tube("HE6_lisplang_ujung", sumur, (0.02 * sx, 1.11 * sy, 2.76),
                 (0.90 * sx, 1.11 * sy, 2.42), 0.040, KAYU_GELAP)
    bub = G.cyl("HE6_bubungan_sumur", sumur, (0, 0, 2.80), 0.11, 2.30,
                GENTENG_GELAP, rot=(math.radians(90), 0, 0))
    G.outline_of(bub, sumur, 1.03)
    for sy in (-1, 1):
        tube("HE6_balok_atap", sumur, (-0.78, 1.02 * sy, 2.32),
             (0.78, 1.02 * sy, 2.32), 0.045, KAYU)
    # timba kayu tergantung tali (root bergerak; tali silinder diskala)
    tali = G.cyl("HE6_tali_timba", sumur, (0, 0, 1.62), 0.016, 0.80, TALI)
    aset["tali_timba"] = tali
    timba = G.empty("HE6_timba", sumur, (0, 0, 1.06))
    badan_t = G.cone("HE6_timba_badan", timba, (0, 0, 0), 0.155, 0.20,
                     0.32, KAYU_MUDA)
    G.outline_of(badan_t, timba, 1.03)
    for bz in (-0.10, 0.06):
        G.cyl("HE6_timba_ban", timba, (0, 0, bz), 0.185 + bz * 0.12,
              0.035, BESI)
    G.cyl("HE6_timba_air", timba, (0, 0, 0.125), 0.175, 0.02, AIR)
    pts = [(-0.20, 0, 0.14), (-0.14, 0, 0.34), (0, 0, 0.42),
           (0.14, 0, 0.34), (0.20, 0, 0.14)]
    G.curve("HE6_timba_gagang", timba, pts, 0.016, BESI)
    aset["timba"] = timba
    # semak nyata keliling sumur (barat/utara/selatan; timur terbuka)
    for i, (gx, gy, gr) in enumerate(((-1.75, -0.9, 0.42),
                                      (-1.85, 0.55, 0.46),
                                      (-1.15, 1.65, 0.40),
                                      (0.55, 1.95, 0.38),
                                      (-0.75, -1.95, 0.42),
                                      (1.35, -1.55, 0.34))):
        G.buat_semak_nyata("HE6_semak_sumur", (gx, gy, 0.0),
                           radius=gr, tinggi=0.72, seed=71 + i * 11,
                           daun=260, parent=sumur)
    for i, (gx, gy, gr) in enumerate(((-2.55, 2.85, 0.55),
                                      (-1.95, -3.15, 0.50),
                                      (1.15, 3.65, 0.48),
                                      (0.35, -3.65, 0.42))):
        G.buat_semak_nyata("HE6_semak_latar", (gx, gy, 0.0),
                           radius=gr, tinggi=0.95, seed=131 + i * 17,
                           daun=320, parent=sumur)
    ke_col(sumur); aset["sumur"] = sumur

    # lele di air sumur: kepala naik menyambar di permukaan (toggle)
    lele_sumur = G.empty("HE6_lele_sumur", None, (SX, SY, 0))
    for i, (lx, ly, yaw, sk) in enumerate(((0.14, -0.08, 35, 1.55),
                                           (-0.18, 0.14, -120, 1.38),
                                           (0.24, 0.20, 150, 1.25),
                                           (-0.02, -0.26, -35, 1.42),
                                           (-0.28, -0.14, 80, 1.15))):
        lele(lele_sumur, (lx, ly, AIR_Z + 0.13), yaw, sk * 1.22,
             kepala_naik=math.radians(34))
    # percikan + riak besar di sekitar kepala lele berebut
    for i, (px, py) in enumerate(((0.30, -0.20), (-0.05, 0.30),
                                  (0.38, 0.12), (-0.34, -0.28),
                                  (0.05, -0.40))):
        G.sphere("HE6_percikan_lele", lele_sumur, (px, py, AIR_Z + 0.20),
                 (0.028, 0.028, 0.045), GELEMBUNG, 10)
    cincin_riak(lele_sumur, (0.05, 0.0, AIR_Z + 0.03), 0.46)
    cincin_riak(lele_sumur, (-0.10, 0.08, AIR_Z + 0.03), 0.30)
    ke_col(lele_sumur); aset["lele_sumur"] = lele_sumur

    # keranjang sisa warung (root bergerak)
    keranjang = G.empty("HE6_keranjang_sisa", None, (-5.55, -20.55, 0))
    badan_k = G.cone("HE6_keranjang_badan", keranjang, (0, 0, 0.19),
                     0.25, 0.35, 0.38, BAMBU)
    G.outline_of(badan_k, keranjang, 1.03)
    for kz in (0.09, 0.22, 0.35):
        G.cyl("HE6_keranjang_anyam", keranjang, (0, 0, kz),
              0.275 + kz * 0.22, 0.035, KAYU_MUDA)
    pts = [(-0.35, 0, 0.36), (-0.24, 0, 0.62), (0, 0, 0.70),
           (0.24, 0, 0.62), (0.35, 0, 0.36)]
    G.curve("HE6_keranjang_gagang", keranjang, pts, 0.022, BAMBU)
    # isi sisa warung: daun pisang alas + nasi + sayur + tulang ikan
    G.sphere("HE6_sisa_daun_pisang", keranjang, (0, 0, 0.40),
             (0.30, 0.30, 0.045), DAUN_PISANG, 16)
    for i, (nx, ny) in enumerate(((-0.13, -0.08), (0.10, -0.14),
                                  (0.02, 0.06), (-0.16, 0.12))):
        G.sphere("HE6_sisa_nasi", keranjang, (nx, ny, 0.46),
                 (0.105, 0.095, 0.045), NASI, 12)
    for i, (nx, ny) in enumerate(((0.16, 0.12), (-0.04, -0.18),
                                  (0.18, -0.02))):
        G.sphere("HE6_sisa_sayur", keranjang, (nx, ny, 0.47),
                 (0.09, 0.08, 0.038), SAYUR, 10)
    tube("HE6_tulang_ikan", keranjang, (-0.10, 0.16, 0.50),
         (0.12, 0.20, 0.52), 0.014, TULANG)
    for i in range(4):
        tube("HE6_tulang_rusuk", keranjang,
             (-0.05 + i * 0.05, 0.175, 0.51),
             (-0.05 + i * 0.05, 0.24, 0.53), 0.007, TULANG)
    ke_col(keranjang); aset["keranjang"] = keranjang

    # pakan tabur melayang di atas mulut sumur (toggle reveal)
    pakan = G.empty("HE6_pakan_tabur", None, (SX, SY, 0))
    for i in range(14):
        a = i * 2.399
        rr = 0.12 + 0.38 * ((i * 29) % 10) / 10
        zz = 0.55 + 0.55 * ((i * 41) % 10) / 10
        G.sphere("HE6_pakan_butir", pakan,
                 (rr * math.cos(a), rr * math.sin(a), zz),
                 (0.035, 0.032, 0.028), NASI if i % 3 else SAYUR, 8)
    ke_col(pakan); aset["pakan"] = pakan

    # ember panen lele (root bergerak)
    panen = G.empty("HE6_ember_panen", None, (-5.35, -18.55, 0))
    ember(panen, (0, 0, 0), EMBER_BIRU, 0.27, 0.40)
    lele(panen, (-0.06, 0.02, 0.40), 40, 0.95,
         kepala_naik=math.radians(22))
    lele(panen, (0.10, -0.08, 0.39), -130, 0.85,
         kepala_naik=math.radians(18))
    lele(panen, (0.02, 0.14, 0.38), 170, 0.75,
         kepala_naik=math.radians(26))
    ke_col(panen); aset["ember_panen"] = panen

    # ================= MASAK POS RONDA =================
    masak = G.empty("HE6_masak_pos", None, (TUNGKU_POS[0], TUNGKU_POS[1], 0))
    tungku = G.empty("HE6_tungku", masak, (0, 0, 0))
    badan_tg = G.box("HE6_tungku_badan", tungku, (0, 0, 0.30),
                     (0.86, 0.78, 0.60), BATA)
    G.outline_of(badan_tg, tungku, 1.025)
    G.box("HE6_tungku_atas", tungku, (0, 0, 0.62), (0.94, 0.86, 0.06),
          BATU_GELAP)
    G.box("HE6_tungku_mulut", tungku, (0.44, 0, 0.24),
          (0.04, 0.40, 0.34), ARANG)
    for i in range(3):
        G.box("HE6_tungku_garis_bata", tungku, (0.44, 0, 0.14 + i * 0.18),
              (0.03, 0.72, 0.045), BATA2)
    for i, (bx, by) in enumerate(((-0.16, -0.12), (0.04, 0.10),
                                  (-0.04, -0.02), (0.18, -0.14))):
        G.sphere("HE6_bara_batu", tungku, (bx, by, 0.67),
                 (0.10, 0.10, 0.055), BARA if i % 2 else ARANG, 10)
    for i in range(4):
        G.cone("HE6_api", tungku,
               (-0.14 + i * 0.11, 0.07 * math.sin(i * 2.4), 0.80),
               0.05, 0.0, 0.24, API)
    # kayu bakar menyembul dari mulut tungku
    for i, dy in enumerate((-0.10, 0.02, 0.13)):
        G.cyl("HE6_kayu_tungku", tungku, (0.52, dy, 0.16 + i * 0.05),
              0.038, 0.55, KAYU, rot=(0, math.radians(82), 0))
    wajan = G.empty("HE6_wajan", tungku, (0.02, 0.02, 0.68))
    G.cone("HE6_wajan_badan", wajan, (0, 0, 0.07), 0.36, 0.24, 0.15, WAJAN)
    G.cyl("HE6_wajan_minyak", wajan, (0, 0, 0.135), 0.315, 0.02, MINYAK)
    tube("HE6_wajan_gagang", wajan, (0.34, 0, 0.10), (0.66, 0.05, 0.16),
         0.024, WAJAN)
    lele(wajan, (-0.07, 0.03, 0.15), 25, 0.95, material=LELE_GORENG)
    lele(wajan, (0.11, -0.11, 0.15), -55, 0.88, material=LELE_GORENG)
    # sutil bersandar di tepi wajan
    tube("HE6_sutil_gagang", wajan, (0.18, 0.20, 0.16),
         (0.44, 0.42, 0.34), 0.018, KAYU_MUDA)
    G.box("HE6_sutil_daun", wajan, (0.13, 0.15, 0.145),
          (0.13, 0.15, 0.02), BESI, rot=(0, 0, math.radians(40)))
    # nampan + piring lele matang + sambal di tanah samping tungku
    nampan = G.empty("HE6_nampan", masak, (0.85, -0.55, 0))
    G.cyl("HE6_nampan_badan", nampan, (0, 0, 0.16), 0.42, 0.035, BAMBU)
    for dx, dy in ((-0.3, -0.3), (0.3, -0.3), (-0.3, 0.3), (0.3, 0.3)):
        G.cyl("HE6_nampan_kaki", nampan, (dx, dy, 0.07), 0.03, 0.14, KAYU)
    G.cone("HE6_piring_lele", nampan, (-0.10, 0.05, 0.21), 0.13, 0.24,
           0.06, PIRING)
    lele(nampan, (-0.10, 0.05, 0.27), 70, 0.85, material=LELE_GORENG)
    G.cone("HE6_mangkuk_sambal", nampan, (0.24, -0.16, 0.22), 0.06, 0.11,
           0.09, PIRING)
    G.cyl("HE6_isi_sambal", nampan, (0.24, -0.16, 0.265), 0.095, 0.015,
          SAMBAL)
    G.sphere("HE6_nasi_piring", nampan, (0.20, 0.22, 0.24),
             (0.13, 0.13, 0.07), NASI, 12)
    ke_col(masak); aset["masak"] = masak

    # ================= ALAT BERSIH-BERSIH =================
    alat = G.empty("HE6_alat_bersih", None, (-5.45, -21.15, 0))
    ember(alat, (0, 0, 0), EMBER_MERAH, 0.24, 0.36)
    # gayung bersandar di ember
    gayung = G.empty("HE6_gayung", alat, (0.34, 0.10, 0))
    G.cone("HE6_gayung_cangkir", gayung, (0, 0, 0.09), 0.085, 0.115,
           0.18, EMBER_BIRU)
    G.cyl("HE6_gayung_air", gayung, (0, 0, 0.165), 0.10, 0.015, AIR)
    tube("HE6_gayung_gagang", gayung, (0.08, 0, 0.14), (0.34, 0, 0.30),
         0.018, EMBER_BIRU)
    # sikat ijuk di tanah
    sikat = G.empty("HE6_sikat", alat, (-0.42, 0.28, 0))
    sikat.rotation_euler = (0, 0, math.radians(35))
    G.box("HE6_sikat_balok", sikat, (0, 0, 0.075), (0.30, 0.11, 0.05),
          KAYU_MUDA)
    for i in range(7):
        G.box("HE6_sikat_bulu", sikat, (-0.12 + i * 0.04, 0, 0.028),
              (0.028, 0.09, 0.055), SAYUR)
    # karung daun/lumut hasil bersih + tumpukan daun di tanah
    karung = G.empty("HE6_karung_daun", alat, (0.72, -0.38, 0))
    badan_kr = G.sphere("HE6_karung_badan", karung, (0, 0, 0.30),
                        (0.30, 0.28, 0.34), KARUNG, 16)
    G.outline_of(badan_kr, karung, 1.03)
    G.cone("HE6_karung_leher", karung, (0, 0, 0.66), 0.17, 0.10, 0.16,
           KARUNG)
    for i in range(6):
        a = i * 1.05
        G.sphere("HE6_daun_karung", karung,
                 (0.09 * math.cos(a), 0.09 * math.sin(a), 0.76),
                 (0.09, 0.08, 0.05), LUMUT if i % 2 else SAYUR, 8)
    for i in range(7):
        a = i * 0.9
        G.sphere("HE6_tumpukan_daun", alat,
                 (-0.75 + 0.16 * math.cos(a), -0.35 + 0.14 * math.sin(a),
                  0.045), (0.13, 0.12, 0.05),
                 LUMUT if i % 2 else LUMUT_MUDA, 8)
    ke_col(alat); aset["alat_bersih"] = alat

    # jejak basah pipih sumur -> saluran (toggle clue)
    jejak = G.empty("HE6_jejak_basah", None, (0, 0, 0))
    jalur_j = ((-7.95, -20.35), (-8.45, -20.75), (-8.95, -21.05))
    for i, (jx, jy) in enumerate(jalur_j):
        E4.jejak(jejak, (jx, jy + (0.16 if i % 2 else -0.16), 0.008),
                 105, 0.55, BASAH, tepi=False)
    G.sphere("HE6_genangan_sumur", jejak, (-7.75, -20.15, 0.006),
             (0.42, 0.30, 0.012), BASAH, 16)
    ke_col(jejak); aset["jejak_basah"] = jejak

    # air saluran naik segmen dekat sumur (toggle clue; pematang
    # saluran puncak z~0,10 tetap di atas air naik z0,09)
    saluran_naik = G.empty("HE6_air_saluran_naik", None, (0, 0, 0))
    G.box("HE6_saluran_naik_permukaan", saluran_naik, (-10.0, -19.6, 0.085),
          (1.55, 7.5, 0.02), AIR)
    for i, ry in enumerate((-22.4, -20.6, -18.9, -17.2)):
        cincin_riak(saluran_naik, (-10.0 + 0.25 * math.sin(i * 2.1), ry,
                                   0.10), 0.42)
    ke_col(saluran_naik); aset["saluran_naik"] = saluran_naik

    print("ASET_EP6_DIBANGUN", sorted(aset.keys()))
    return aset

if __name__ == "__main__":
    build()
