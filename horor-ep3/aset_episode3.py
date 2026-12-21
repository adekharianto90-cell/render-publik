#!/usr/bin/env python3
"""Builder aset tetap Episode 3 horor Desa Sei Rotan (21 Des 2026).
'Suara Perempuan Menangis di Sungai Sei Rotan'
Geografi dunia tetap: beringin landmark (-4,-2), saluran/sungai
kecil Sei Rotan x -10,9..-9,1 membujur utara-selatan, sawah di
baratnya (x <= -13), rumah Bu Wati = rumah_04 (7,5,8) teras
barat x 5,2. Aset: bambu berongga siulan + botol kosong di
pematang timur saluran (-8,8, 2,2), orang-orangan sawah bergaun
putih duduk di dahan barat beringin (-7,55,-0,55), burung
pemakan padi, lampu teras rumah_04, karung padi panen
(koreksi pengguna 21 Des 13:30: ikat padi dibuang, cukup
karung dan isinya saja),
air sungai naik (segmen saluran), bambu+botol bawaan Bu Wati.
Koleksi Aset_Horor_Ep3, root HE3_*. Idempoten, TIDAK menyimpan
blend (gabung permanen diputuskan pemanggil agar tidak bentrok
pekerja lain di file dunia bersama).

Aturan kain pengguna 21 Des 07:26 WIB: gaun putih orang-orangan
bawahnya lentur bergoyang lembut tertiup angin (shape key angin
aset_episode2._lathe_kain + goyang_mukena), saat diam jatuh
wajar tidak mekar; outline hitam salinan mesh+shape key sama,
ikut bergerak persis.
"""
import math, os, sys
import bpy
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
DESA = os.path.dirname(BASE)
sys.path.insert(0, DESA); sys.path.insert(0, BASE)
import gaya_asalmula as G
import aset_episode2 as E2

scene = bpy.context.scene
col = bpy.data.collections.get("Aset_Horor_Ep3") or \
    bpy.data.collections.new("Aset_Horor_Ep3")
if col.name not in [c.name for c in scene.collection.children]:
    scene.collection.children.link(col)

def ke_col(root):
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    return root

M = E2.M
PUTIH = M("HE3_GaunPutih", (0.96, 0.94, 0.89), 0.8, emit=0.13)
RENTA = M("HE3_RendaGaun", (0.98, 0.90, 0.72), 0.8, emit=0.08)
GELAP = M("HE3_LubangGelap", (0.05, 0.05, 0.08), 0.95)
BAMBU = M("HE3_BambuSiulan", (0.62, 0.72, 0.34), 0.7)
BAMBU_TUA = M("HE3_BambuTua", (0.76, 0.68, 0.38), 0.8)
KACA_HIJAU = M("HE3_BotolHijau", (0.25, 0.62, 0.38), 0.15, emit=0.10)
KACA_BIRU = M("HE3_BotolBiru", (0.30, 0.55, 0.85), 0.15, emit=0.10)
KACA_BENING = M("HE3_BotolBening", (0.82, 0.90, 0.88), 0.12, emit=0.10)
JERAMI = M("HE3_Jerami", (0.88, 0.72, 0.34), 0.95)
KAYU = M("HE3_KayuTiang", (0.45, 0.32, 0.18), 0.9)
BURUNG = M("HE3_BurungPadi", (0.55, 0.42, 0.28), 0.9)
BURUNG2 = M("HE3_BurungPadiSayap", (0.42, 0.32, 0.22), 0.9)
PARUH = M("HE3_ParuhBurung", (0.95, 0.62, 0.18), 0.6)
BOHLAM = M("HE3_BohlamTeras", (1.0, 0.82, 0.45), 0.3, emit=2.2)
KAP = M("HE3_KapLampu", (0.18, 0.42, 0.34), 0.5)
KARUNG = M("HE3_KarungPadi", (0.72, 0.58, 0.36), 0.95)
PADI = M("HE3_BulirPadi", (0.96, 0.78, 0.30), 0.8, emit=0.05)
AIR_NAIK = M("HE3_AirNaik", (0.16, 0.42, 0.50), 0.08, emit=0.03)
TALI = M("HE3_Tali", (0.62, 0.45, 0.24), 0.85)

TEPI = (-8.8, 4.6)          # pematang timur saluran
ORANG_POS = (-7.20, 2.70, 2.35)   # dahan barat beringin
RUMAH_WATI_TERAS = (5.50, 9.12, 1.92)  # dinding barat rumah_04,
# di samping pintu (y 8,67), jauh dari meter listrik (5,23, 8,0)
# agar tidak tumpang tindih terbaca cahaya bulat di atap

def tube(nama, parent, a, b, r, material):
    return E2.tube(nama, parent, a, b, r, material)

def pipa_bambu(parent, pangkal, arah, panjang, r, material):
    """Pipa bambu berongga: badan + ruas cincin + lubang gelap di
    ujung atas (mulut siulan terbaca)."""
    a = Vector(pangkal); d = Vector(arah).normalized()
    b = a + d * panjang
    o = tube("HE3_pipa_bambu", parent, a, b, r, material)
    G.outline_of(o, parent, 1.04)
    for f in (0.33, 0.66):
        p = a + d * (panjang * f)
        cincin = tube("HE3_ruas_bambu", parent, p - d * 0.02,
                      p + d * 0.02, r * 1.14, BAMBU_TUA)
    lubang = G.sphere("HE3_lubang_bambu", parent, b + d * 0.005,
                      (r * 0.78, r * 0.78, r * 0.78), GELAP, 14)
    return o

def botol(parent, pos, material, miring=0.0, skala=1.0):
    """Botol kosong: badan kaca + bahu + leher + mulut lubang."""
    r = G.empty("HE3_botol", parent, pos)
    r.rotation_euler = (math.radians(miring), 0, 0)
    r.scale = (skala,) * 3
    badan = G.cyl("HE3_botol_badan", r, (0, 0, 0.17), 0.085, 0.34, material)
    G.outline_of(badan, r, 1.04)
    G.cone("HE3_botol_bahu", r, (0, 0, 0.40), 0.085, 0.032, 0.12, material)
    G.cyl("HE3_botol_leher", r, (0, 0, 0.52), 0.032, 0.14, material)
    G.cyl("HE3_botol_bibir", r, (0, 0, 0.60), 0.042, 0.035, material)
    G.sphere("HE3_botol_mulut", r, (0, 0, 0.62), (0.030, 0.030, 0.012),
             GELAP, 12)
    return r

def build():
    roots = [o for o in bpy.data.objects
             if o.parent is None and o.name.startswith("HE3_")]
    for o in roots:
        for x in [o] + list(o.children_recursive):
            try:
                bpy.data.objects.remove(x, do_unlink=True)
            except ReferenceError:
                pass
    aset = {}

    # --- bambu siulan + botol kosong di pematang tepi sungai ---
    r = G.empty("HE3_bambu_botol", None, (TEPI[0], TEPI[1], 0.10))
    # tiang penyangga + palang
    tube("HE3_tiang_siulan", r, (-0.55, 0, 0), (-0.55, 0, 1.05), 0.035, KAYU)
    tube("HE3_tiang_siulan", r, (0.55, 0, 0), (0.55, 0, 1.05), 0.035, KAYU)
    tube("HE3_palang_siulan", r, (-0.62, 0, 1.02), (0.62, 0, 1.02), 0.028, KAYU)
    # 3 pipa bambu berongga miring menghadap angin sungai (barat)
    pipa_bambu(r, (-0.42, 0.05, 0.15), (-0.55, 0.10, 1.0), 1.25, 0.055, BAMBU)
    pipa_bambu(r, (-0.05, -0.08, 0.15), (-0.40, -0.05, 1.0), 1.45, 0.065, BAMBU_TUA)
    pipa_bambu(r, (0.30, 0.10, 0.15), (-0.62, 0.18, 1.0), 1.10, 0.048, BAMBU)
    # 3 botol kosong tergantung/berdiri di palang, mulut ke angin
    botol(r, (0.52, -0.12, 0.42), KACA_HIJAU, miring=18)
    botol(r, (-0.58, -0.28, 0.10), KACA_BIRU, miring=-8)
    botol(r, (0.18, 0.30, 0.10), KACA_BENING, miring=6)
    ke_col(r); aset["bambu_botol"] = r

    # --- orang-orangan sawah bergaun putih di dahan beringin ---
    r = G.empty("HE3_orang_orangan", None, ORANG_POS)
    r["yaw_dasar_deg"] = -38
    # tiang silang kayu (badan + lengan), duduk di dahan
    tube("HE3_tiang_orang", r, (0, 0, -0.55), (0, 0, 0.72), 0.035, KAYU)
    tube("HE3_lengan_orang", r, (-0.64, 0, 0.56), (0.64, 0, 0.47), 0.028, KAYU)
    # kepala jerami + topi caping + rambut jerami panjang (kuntilanak)
    kepala = G.sphere("HE3_kepala_jerami", r, (0, 0, 0.88),
                      (0.21, 0.20, 0.23), JERAMI, 18)
    G.outline_of(kepala, r, 1.03)
    G.cone("HE3_topi_orang", r, (0, 0, 1.08), 0.34, 0.10, 0.16, BAMBU_TUA)
    for i in range(9):  # rambut jerami menjuntai depan/samping
        a = math.radians(-70 + i * 17.5)
        x, y = 0.19 * math.sin(a), -0.17 * math.cos(a)
        tube("HE3_rambut_jerami", r, (x, y, 0.98),
             (x * 1.25, y * 1.25, 0.42), 0.020, JERAMI)
    # mata kancing gelap samar di balik rambut
    for sx in (-1, 1):
        G.sphere("HE3_mata_orang", r, (0.075 * sx, -0.185, 0.90),
                 (0.026,) * 3, GELAP, 10)
    # gaun putih lentur: profil jatuh menyempit tidak mekar,
    # shape key angin + outline ikut (mekanisme mukena Ep2)
    profil = ((0.62, 0.20), (0.42, 0.27), (0.16, 0.30), (-0.14, 0.29),
              (-0.44, 0.27), (-0.70, 0.255), (-0.92, 0.24))
    gaun = E2._lathe_kain("HE3_gaun_putih", r, profil, PUTIH,
                          gelombang_hem=0.030)
    E2._outline_kain(gaun, r)
    renda = E2._lathe_kain("HE3_renda_gaun", r,
                           ((-0.895, 0.248), (-0.965, 0.238)), RENTA,
                           gelombang_hem=0.030)
    E2._outline_kain(renda, r)
    # tangan jerami di ujung lengan
    for sx in (-1, 1):
        G.sphere("HE3_tangan_jerami", r, (0.66 * sx, 0, 0.515 - 0.045 * sx),
                 (0.075, 0.06, 0.11), JERAMI, 12)
    # ikat pinggang tali + kancing depan: gaun terbaca kain berlipatan
    # berpakaian, bukan lembaran tiang (cacat still 01-03/06).
    # z>=0,16 -> u_kain=0, tidak ikut gelombang angin, aman diam.
    G.cyl("HE3_ikat_pinggang", r, (0, 0, 0.20), 0.302, 0.055, TALI,
          scale=(1, 0.84, 1))
    for _z, _y in ((0.46, -0.225), (0.32, -0.245)):
        G.sphere("HE3_kancing_gaun", r, (0, _y, _z), (0.026,) * 3,
                 BAMBU_TUA, 10)
    # lipatan vertikal gaun diperkuat (undulasi radial 4,5% -> ~10%)
    # pada basis + semua shape key + outline, agar outline tetap
    # ikut lentur persis dan gaun terbaca kain berlipatan.
    for _o in (gaun, renda):
        for _kb in _o.data.shape_keys.key_blocks:
            for _v in _kb.data:
                _a = math.atan2(_v.co.y / 0.84, _v.co.x)
                _k = 1 + 0.055 * math.cos(6 * _a)
                _v.co.x *= _k; _v.co.y *= _k
    for _o in list(r.children_recursive):
        if _o.name.startswith(("HE3_gaun_putih_garis",
                               "HE3_renda_gaun_garis")):
            for _kb in _o.data.shape_keys.key_blocks:
                for _v in _kb.data:
                    _a = math.atan2(_v.co.y / 0.84, _v.co.x)
                    _k = 1 + 0.055 * math.cos(6 * _a)
                    _v.co.x *= _k; _v.co.y *= _k
    r.rotation_euler = (0, 0, math.radians(-38))
    ke_col(r); aset["orang_orangan"] = r

    # --- burung pemakan padi (5) ---
    aset["burung"] = []
    for i in range(5):
        r = G.empty(f"HE3_burung_{i+1}", None, (-14.5, 3.0 + i, 1.2))
        badan = G.sphere("HE3_burung_badan", r, (0, 0, 0),
                         (0.11, 0.17, 0.10), BURUNG, 16)
        G.outline_of(badan, r, 1.04)
        G.sphere("HE3_burung_kepala", r, (0, -0.19, 0.07),
                 (0.085, 0.085, 0.085), BURUNG, 14)
        # paruh: ujung runcing (radius2, +Z kerucut) WAJIB menunjuk
        # ke depan -Y searah kepala; rot +95 (koreksi pengguna
        # 21 Des 13:05 "paruh burung kenapa terbalik": -95 membuat
        # ujung runcing menunjuk ke belakang ke arah ekor)
        paruh = G.cone("HE3_burung_paruh", r, (0, -0.30, 0.05), 0.035,
                       0.004, 0.13, PARUH, rot=(math.radians(95), 0, 0))
        G.outline_of(paruh, r, 1.05)
        for sx in (-1, 1):
            G.sphere("HE3_burung_mata", r, (0.055 * sx, -0.24, 0.10),
                     (0.018,) * 3, GELAP, 8)
            sayap = G.sphere("HE3_burung_sayap", r, (0.30 * sx, 0.03, 0.10),
                             (0.30, 0.13, 0.025), BURUNG2, 14)
            sayap.rotation_euler = (0, math.radians(-32 * sx),
                                    math.radians(10 * sx))
            tube("HE3_burung_kaki", r, (0.05 * sx, 0, -0.09),
                 (0.06 * sx, 0.02, -0.24), 0.012, PARUH)
        ekor = G.sphere("HE3_burung_ekor", r, (0, 0.24, 0.03),
                        (0.09, 0.16, 0.02), BURUNG2, 12)
        ekor.rotation_euler = (math.radians(18), 0, 0)
        ke_col(r); aset["burung"].append(r)

    # --- lampu teras rumah Bu Wati (rumah_04) ---
    # Koreksi pengguna 21 Des 13:04 "cahaya bulat di atap": halo
    # bola besar dihapus dan lampu dipindah ke samping pintu,
    # jauh dari meter listrik bawaan, tinggal satu lampu dinding
    # wajar: pelat dinding + tangkai + kap + bohlam kecil.
    for _nama in ("meter_listrik_rumah_04",):
        _o = bpy.data.objects.get(_nama)
        if _o:
            _o.hide_render = True
    r = G.empty("HE3_lampu_teras", None, RUMAH_WATI_TERAS)
    pelat = G.box("HE3_pelat_lampu", r, (0.02, 0, 0.10),
                  (0.035, 0.09, 0.16), KAP)
    G.outline_of(pelat, r, 1.04)
    tube("HE3_tangkai_lampu", r, (0.0, 0, 0.20), (-0.30, 0, 0.20),
         0.020, KAYU)
    tube("HE3_turun_lampu", r, (-0.30, 0, 0.20), (-0.30, 0, 0.10),
         0.016, KAYU)
    kap = G.cone("HE3_kap_lampu", r, (-0.30, 0, 0.06), 0.17, 0.055,
                 0.14, KAP)
    G.outline_of(kap, r, 1.03)
    bohlam = G.sphere("HE3_bohlam", r, (-0.30, 0, -0.045),
                      (0.062, 0.062, 0.082), BOHLAM, 16)
    G.outline_of(bohlam, r, 1.04)
    ke_col(r); aset["lampu_teras"] = r

    # --- karung padi panen ---
    # Koreksi pengguna 21 Des 13:04 "itu karung apa?": karung goni
    # berisi penuh harus terbaca karung padi — badan gembung
    # beranyaman (pita horizontal + jahitan vertikal), leher
    # menyempit terikat tali, gabah menggunung terlihat di mulut
    # karung terbuka; bukan bola bertutup kuning seperti drum.
    # Koreksi pengguna 21 Des 13:30 "Ikat padi buang saja, cukup
    # karung dan isi nya saja": TIDAK ada ikat padi di adegan ini.
    GONI_GELAP = M("HE3_GoniGelap", (0.55, 0.42, 0.24), 0.95)
    r = G.empty("HE3_panen_padi", None, (-12.2, 6.8, 0))
    for i, (dx, dy) in enumerate(((0, 0), (0.66, 0.20), (0.30, -0.48))):
        # badan karung: gembung bawah, menyempit ke leher
        karung = G.sphere("HE3_karung", r, (dx, dy, 0.36),
                          (0.36, 0.32, 0.40), KARUNG, 18)
        G.outline_of(karung, r, 1.03)
        # anyaman goni: pita horizontal melingkari badan
        for z, rad in ((0.16, 0.335), (0.34, 0.365), (0.52, 0.325)):
            G.cyl("HE3_anyaman_karung", r, (dx, dy, z), rad, 0.035,
                  GONI_GELAP, scale=(1, 0.89, 1))
        # jahitan vertikal depan
        tube("HE3_jahitan_karung", r, (dx - 0.10, dy - 0.315, 0.10),
             (dx - 0.07, dy - 0.27, 0.62), 0.014, GONI_GELAP)
        tube("HE3_jahitan_karung", r, (dx + 0.12, dy - 0.30, 0.10),
             (dx + 0.09, dy - 0.25, 0.62), 0.014, GONI_GELAP)
        # leher karung menyempit + ikatan tali
        leher = G.cone("HE3_leher_karung", r, (dx, dy, 0.74), 0.24,
                       0.13, 0.22, KARUNG)
        G.outline_of(leher, r, 1.03)
        G.cyl("HE3_tali_karung", r, (dx, dy, 0.80), 0.145, 0.045, TALI,
              scale=(1, 0.92, 1))
        if i == 0:
            # karung terbuka: bibir karung terlipat + gabah menggunung
            G.cyl("HE3_bibir_karung", r, (dx, dy, 0.90), 0.17, 0.09,
                  GONI_GELAP, scale=(1, 0.92, 1))
            gabah = G.sphere("HE3_gabah_karung", r, (dx, dy, 0.96),
                             (0.155, 0.14, 0.085), PADI, 14)
            G.outline_of(gabah, r, 1.03)
            for j in range(9):  # bulir gabah di permukaan gunungan
                a = j * 2.4
                G.sphere("HE3_bulir_gabah", r,
                         (dx + 0.10 * math.cos(a), dy + 0.09 * math.sin(a),
                          1.02 + 0.02 * (j % 3)),
                         (0.028, 0.028, 0.055), PADI, 8)
        else:
            # karung terikat: ujung kain terkuncup di atas tali
            kuncup = G.cone("HE3_kuncup_karung", r, (dx, dy, 0.95),
                            0.13, 0.035, 0.24, KARUNG)
            kuncup.rotation_euler = (math.radians(14), 0,
                                     math.radians(20 * i))
            G.outline_of(kuncup, r, 1.03)
    ke_col(r); aset["panen"] = r

    # --- air sungai naik (segmen saluran, tampil shot akhir) ---
    r = G.empty("HE3_air_naik", None, (0, 0, 0))
    air = G.cyl("HE3_air_naik_bidang", r, (-10.0, 2.6, 0.30), 1.0, 0.06,
                AIR_NAIK, scale=(0.92, 3.4, 1))
    for i, (x, y, rad) in enumerate(((-10.2, -1.5, 0.55), (-9.8, 1.8, 0.42),
                                     (-10.1, 4.6, 0.62), (-9.9, 7.4, 0.38))):
        cincin = G.cyl("HE3_riak_naik", r, (x, y, 0.345), rad, 0.018,
                       M("HE3_RiakNaik", (0.65, 0.82, 0.88), 0.1, emit=0.16),
                       scale=(1, 1.6, 1))
    ke_col(r); aset["air_naik"] = r

    # --- bambu + botol bawaan Bu Wati (sore, shot 4/7) ---
    r = G.empty("HE3_bawaan_wati", None, (0, 0, 0))
    pipa_bambu(r, (0, 0, 0), (0.25, 0, 1.0), 1.05, 0.045, BAMBU)
    botol(r, (0.30, 0.05, -0.05), KACA_HIJAU, miring=10, skala=0.9)
    ke_col(r); aset["bawaan"] = r

    print("ASET_EP3_DIBANGUN", sorted(aset.keys()))
    return aset

if __name__ == "__main__":
    build()
