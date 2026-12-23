#!/usr/bin/env python3
"""Builder aset tetap Episode 4 horor Desa Sei Rotan (21 Des 2026).
'Jejak Kaki Raksasa di Sawah Pak Darto'
Geografi dunia tetap: sawah x -38..-13, pematang sawah y=11
(pematang_sawah.001, puncak z~0,15), saluran Sei Rotan x=-10,
pematang saluran x=-11,2/-8,8. Aset: jejak kaki raksasa di
lumpur pematang y=11, jejak kecil anak di sampingnya, jejak
kaki basah normal menuju pintu air, sandal papan lebar Pak
Darto + sandal papan kecil anak (3 pasang), ember belut hidup,
belut di lumpur, pintu air saluran (-10,14), mangkuk belut
goreng, senter kecil, tikar+bantal anak sakit.
Koleksi Aset_Horor_Ep4, root HE4_*. Idempoten, TIDAK menyimpan
blend (gabung permanen diputuskan pemanggil agar tidak bentrok
pekerja lain di file dunia bersama).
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
col = bpy.data.collections.get("Aset_Horor_Ep4") or \
    bpy.data.collections.new("Aset_Horor_Ep4")
if col.name not in [c.name for c in scene.collection.children]:
    scene.collection.children.link(col)

def ke_col(root):
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    return root

M = E2.M
LUMPUR_GELAP = M("HE4_LumpurJejak", (0.20, 0.13, 0.08), 0.55)
LUMPUR_TEPI = M("HE4_LumpurTepiJejak", (0.34, 0.23, 0.14), 0.9)
BASAH = M("HE4_JejakBasah", (0.10, 0.14, 0.16), 0.12, emit=0.05)
KAYU_PAPAN = M("HE4_PapanSandal", (0.62, 0.44, 0.24), 0.85)
KAYU_GELAP = M("HE4_KayuGelap", (0.40, 0.27, 0.15), 0.9)
TALI = M("HE4_TaliSandal", (0.72, 0.30, 0.16), 0.8)
EMBER = M("HE4_EmberBiru", (0.16, 0.38, 0.72), 0.45)
EMBER_TEPI = M("HE4_EmberTepi", (0.10, 0.26, 0.55), 0.45)
AIR_EMBER = M("HE4_AirEmber", (0.20, 0.45, 0.48), 0.1, emit=0.05)
BELUT = M("HE4_Belut", (0.30, 0.26, 0.16), 0.35, emit=0.03)
BELUT_PERUT = M("HE4_BelutPerut", (0.62, 0.55, 0.36), 0.5)
GELAP = M("HE4_MataGelap", (0.04, 0.04, 0.05), 0.9)
BESI = M("HE4_BesiPintuAir", (0.28, 0.32, 0.36), 0.4)
BETON = M("HE4_BetonPintuAir", (0.72, 0.68, 0.58), 0.9)
MERAH = M("HE4_RodaPintuAir", (0.72, 0.16, 0.10), 0.5)
MANGKUK = M("HE4_Mangkuk", (0.94, 0.92, 0.86), 0.35)
BELUT_GORENG = M("HE4_BelutGoreng", (0.62, 0.36, 0.14), 0.6, emit=0.04)
SENTER = M("HE4_Senter", (0.85, 0.62, 0.14), 0.4)
LENSA = M("HE4_LensaSenter", (1.0, 0.88, 0.55), 0.2, emit=2.4)
TIKAR = M("HE4_Tikar", (0.76, 0.62, 0.34), 0.95)
TIKAR_GARIS = M("HE4_TikarGaris", (0.55, 0.20, 0.14), 0.95)
BANTAL = M("HE4_Bantal", (0.88, 0.84, 0.74), 0.9)
SELIMUT = M("HE4_Selimut", (0.30, 0.55, 0.62), 0.9)

PEMATANG_Y = 11.0
PEMATANG_Z = 0.16

def tube(nama, parent, a, b, r, material):
    return E2.tube(nama, parent, a, b, r, material)

def jejak(parent, pos, yaw_deg, skala, material, tepi=True):
    """Satu cetakan kaki di lumpur: telapak depan + tumit + 5 jari,
    pipih tenggelam, bibir lumpur terangkat di keliling.
    Arah jalan = +Y lokal sebelum yaw."""
    r = G.empty("HE4_jejak", parent, pos)
    r.rotation_euler = (0, 0, math.radians(yaw_deg))
    s = skala
    # PERBAIKAN 22 Des 17:28 (pengguna: jejak mengambang):
    # cetakan PIPIH tenggelam di lumpur, permukaan atas hanya
    # +8mm di atas tanah, bukan kubah cokelat terangkat.
    if tepi:  # bibir lumpur tipis rata tanah
        G.sphere("HE4_jejak_bibir", r, (0, 0.02 * s, -0.010),
                 (0.30 * s, 0.46 * s, 0.018), LUMPUR_TEPI, 18)
    G.sphere("HE4_jejak_telapak", r, (0, 0.10 * s, -0.004),
             (0.24 * s, 0.30 * s, 0.012), material, 18)
    G.sphere("HE4_jejak_tumit", r, (0, -0.28 * s, -0.004),
             (0.17 * s, 0.17 * s, 0.012), material, 16)
    for i, (dx, dy, rad) in enumerate(((-0.17, 0.44, 0.075),
                                       (-0.06, 0.50, 0.062),
                                       (0.05, 0.50, 0.056),
                                       (0.15, 0.46, 0.048),
                                       (0.23, 0.39, 0.040))):
        G.sphere("HE4_jejak_jari", r, (dx * s, dy * s, -0.004),
                 (rad * s, rad * 1.25 * s, 0.012), material, 12)
    return r

def sandal_papan(parent, pos, yaw_deg, skala=1.0, nama="HE4_sandal"):
    """Sepasang sandal papan lebar: papan kayu membulat + tali
    jepit + tali tumit. Kaki di atas papan (anti tenggelam)."""
    r = G.empty(nama, parent, pos)
    r.rotation_euler = (0, 0, math.radians(yaw_deg))
    for sx, dy in ((-1, 0.10), (1, -0.14)):
        p = G.empty("HE4_sandal_sebelah", r,
                    (0.24 * sx * skala, dy * skala, 0))
        papan = G.cyl("HE4_papan", p, (0, 0, 0.025 * skala), 0.5, 0.05,
                      KAYU_PAPAN, scale=(0.42 * skala, 0.95 * skala, skala))
        G.outline_of(papan, p, 1.03)
        for gy in (-0.28, 0.0, 0.28):  # serat/garis papan
            G.box("HE4_garis_papan", p,
                  (0, gy * skala, 0.055 * skala),
                  (0.36 * skala, 0.022 * skala, 0.012 * skala), KAYU_GELAP)
        # tali jepit segitiga + tali tumit
        tube("HE4_tali_jepit", p, (0, 0.34 * skala, 0.05 * skala),
             (-0.15 * skala, 0.05 * skala, 0.10 * skala), 0.012 * skala, TALI)
        tube("HE4_tali_jepit", p, (0, 0.34 * skala, 0.05 * skala),
             (0.15 * skala, 0.05 * skala, 0.10 * skala), 0.012 * skala, TALI)
        tube("HE4_tali_tumit", p, (-0.16 * skala, -0.30 * skala, 0.05 * skala),
             (0, -0.38 * skala, 0.10 * skala), 0.012 * skala, TALI)
        tube("HE4_tali_tumit", p, (0.16 * skala, -0.30 * skala, 0.05 * skala),
             (0, -0.38 * skala, 0.10 * skala), 0.012 * skala, TALI)
    return r

def belut(parent, pos, yaw_deg, skala=1.0, melengkung=1.0):
    """Belut hidup: badan S melata (tabung beruas mengecil ke ekor),
    kepala + mata + sungut pendek. Anatomi: kepala di depan,
    badan mengikuti lengkung, ekor runcing di belakang."""
    r = G.empty("HE4_belut", parent, pos)
    r.rotation_euler = (0, 0, math.radians(yaw_deg))
    pts = []
    for i in range(9):
        t = i / 8.0
        pts.append(Vector((melengkung * 0.16 * math.sin(t * 4.6) * skala,
                           (0.42 - t * 0.84) * skala,
                           0.045 * skala)))
    for i in range(8):
        rad = (0.052 - 0.034 * (i / 7.0)) * skala
        tube("HE4_belut_badan", r, pts[i], pts[i + 1], rad, BELUT)
    kepala = G.sphere("HE4_belut_kepala", r, pts[0] + Vector((0, 0.05 * skala, 0.01)),
                      (0.062 * skala, 0.085 * skala, 0.052 * skala), BELUT, 14)
    G.outline_of(kepala, r, 1.04)
    for sx in (-1, 1):
        G.sphere("HE4_belut_mata", r,
                 pts[0] + Vector((0.045 * sx * skala, 0.09 * skala, 0.045 * skala)),
                 (0.016 * skala,) * 3, GELAP, 8)
        tube("HE4_belut_sungut", r,
             pts[0] + Vector((0.03 * sx * skala, 0.12 * skala, 0.0)),
             pts[0] + Vector((0.09 * sx * skala, 0.22 * skala, -0.01)),
             0.007 * skala, BELUT_PERUT)
    return r

def build():
    roots = [o for o in bpy.data.objects
             if o.parent is None and o.name.startswith("HE4_")]
    for o in roots:
        for x in [o] + list(o.children_recursive):
            try:
                bpy.data.objects.remove(x, do_unlink=True)
            except ReferenceError:
                pass
    aset = {}

    # --- jejak raksasa mengelilingi pematang y=11 (x -19..-12,2) ---
    r = G.empty("HE4_jejak_raksasa", None, (0, 0, 0))
    # hamparan lumpur basah rata di pematang: puncak pematang asli
    # sempit (z 0,16 hanya di tengah, lereng curam), jejak raksasa
    # selebar 0,9m dulu melayang di atas lereng/air. Lumpur ini
    # mengisi lereng, permukaan rata z~0,15, jejak tenggelam di atasnya.
    for i in range(15):
        G.sphere("HE4_lumpur_pematang", r,
                 (-19.2 + i * 0.52, PEMATANG_Y - 0.12, 0.100),
                 (0.42, 0.78, 0.065), LUMPUR_TEPI, 14)
    for i, x in enumerate((-19.0, -17.9, -16.8, -15.7, -14.6, -13.5, -12.4)):
        jejak(r, (x, PEMATANG_Y + (0.28 if i % 2 else -0.28), 0.163),
              -90, 1.45, LUMPUR_GELAP)
    ke_col(r); aset["jejak_raksasa"] = r

    # --- jejak kecil anak mengikuti di samping jejak raksasa ---
    r = G.empty("HE4_jejak_kecil", None, (0, 0, 0))
    for i, x in enumerate((-18.4, -17.6, -16.8, -16.0, -15.2, -14.4,
                           -13.6, -12.8)):
        jejak(r, (x, PEMATANG_Y - 0.62 + (0.14 if i % 2 else -0.14),
                  0.153), -90, 0.52, LUMPUR_GELAP)
    ke_col(r); aset["jejak_kecil"] = r

    # --- jejak kaki basah normal menuju pintu air (-10,14) ---
    r = G.empty("HE4_jejak_basah", None, (0, 0, 0))
    jalur = ((-12.2, 11.6), (-11.8, 12.3), (-11.3, 13.0), (-10.9, 13.7),
             (-10.5, 14.4))
    for i, (x, y) in enumerate(jalur):
        jejak(r, (x + (0.14 if i % 2 else -0.14), y, 0.012), -18, 0.85,
              BASAH, tepi=False)
    ke_col(r); aset["jejak_basah"] = r

    # --- sandal papan lebar Pak Darto (root bergerak, ditaruh di kaki) ---
    r = sandal_papan(None, (-14.6, PEMATANG_Y, PEMATANG_Z), -90, 1.0,
                     "HE4_sandal_darto")
    ke_col(r); aset["sandal_darto"] = r

    # --- sandal papan kecil anak (3 pasang, root bergerak) ---
    aset["sandal_kecil"] = []
    for i in range(3):
        r = sandal_papan(None, (-16.5 + i * 1.3, PEMATANG_Y - 0.7,
                                PEMATANG_Z), -90, 0.62,
                         f"HE4_sandal_kecil_{i+1}")
        ke_col(r); aset["sandal_kecil"].append(r)

    # --- ember belut hidup ---
    r = G.empty("HE4_ember_belut", None, (-13.9, 10.1, 0.05))
    badan = G.cone("HE4_ember_badan", r, (0, 0, 0.24), 0.24, 0.31, 0.48, EMBER)
    G.outline_of(badan, r, 1.03)
    G.cyl("HE4_ember_bibir", r, (0, 0, 0.49), 0.325, 0.045, EMBER_TEPI)
    G.cyl("HE4_ember_air", r, (0, 0, 0.465), 0.29, 0.03, AIR_EMBER)
    for i in range(7):  # gagang ember melengkung
        a1 = math.pi * i / 7.0; a2 = math.pi * (i + 1) / 7.0
        tube("HE4_ember_gagang", r,
             (0.32 * math.cos(a1), 0, 0.48 + 0.34 * math.sin(a1)),
             (0.32 * math.cos(a2), 0, 0.48 + 0.34 * math.sin(a2)),
             0.016, BESI)
    belut(r, (-0.05, 0.02, 0.46), 35, 0.62, 1.3)
    belut(r, (0.10, -0.08, 0.48), -120, 0.55, -1.2)
    ke_col(r); aset["ember"] = r

    # --- belut di lumpur tepi pematang ---
    r = G.empty("HE4_belut_lumpur", None, (0, 0, 0))
    belut(r, (-15.3, 9.9, 0.02), -55, 1.0, 1.0)
    belut(r, (-14.2, 9.55, 0.02), -105, 0.85, -1.0)
    belut(r, (-16.4, 10.15, 0.02), -30, 0.75, 1.2)
    ke_col(r); aset["belut_lumpur"] = r

    # --- pintu air saluran Sei Rotan (-10, 14) ---
    r = G.empty("HE4_pintu_air", None, (-10.0, 14.0, 0))
    for sx in (-1, 1):  # tiang beton kiri-kanan saluran
        tiang = G.box("HE4_pintu_tiang", r, (1.05 * sx, 0, 0.75),
                      (0.34, 0.42, 1.5), BETON)
        G.outline_of(tiang, r, 1.03)
        G.box("HE4_pintu_tiang_atas", r, (1.05 * sx, 0, 1.56),
              (0.44, 0.52, 0.14), BETON)
    # papan pintu kayu menutup saluran + palang besi
    for i in range(4):
        papan = G.box("HE4_papan_pintu", r, (0, 0, 0.22 + i * 0.30),
                      (1.78, 0.10, 0.27), KAYU_PAPAN if i % 2 else KAYU_GELAP)
        G.outline_of(papan, r, 1.02)
    for sx in (-0.6, 0.6):
        G.box("HE4_palang_besi", r, (sx, -0.08, 0.68), (0.09, 0.05, 1.25), BESI)
    # balok atas + roda putar merah + ulir pengangkat
    balok = G.box("HE4_balok_pintu", r, (0, 0, 1.72), (2.5, 0.30, 0.22), KAYU_GELAP)
    G.outline_of(balok, r, 1.02)
    tube("HE4_ulir_pintu", r, (0, 0, 1.30), (0, 0, 2.02), 0.045, BESI)
    for i in range(10):  # roda putar
        a1 = math.tau * i / 10.0; a2 = math.tau * (i + 1) / 10.0
        tube("HE4_roda_pintu", r,
             (0.34 * math.cos(a1), 0, 2.06 + 0.34 * math.sin(a1)),
             (0.34 * math.cos(a2), 0, 2.06 + 0.34 * math.sin(a2)),
             0.032, MERAH)
    for i in range(3):
        a = math.tau * i / 3.0
        tube("HE4_jari_roda", r, (0, 0, 2.06),
             (0.34 * math.cos(a), 0, 2.06 + 0.34 * math.sin(a)), 0.024, MERAH)
    # air beriak di depan pintu
    G.cyl("HE4_air_pintu", r, (0, -0.85, 0.10), 0.8, 0.05, AIR_EMBER,
          scale=(1.05, 1.0, 1))
    ke_col(r); aset["pintu_air"] = r

    # --- mangkuk belut goreng (root bergerak, teras anak sakit) ---
    r = G.empty("HE4_mangkuk_belut", None, (4.6, 8.4, 0.55))
    mangkuk = G.cone("HE4_mangkuk", r, (0, 0, 0.09), 0.10, 0.24, 0.18, MANGKUK)
    G.outline_of(mangkuk, r, 1.03)
    G.cyl("HE4_mangkuk_bibir", r, (0, 0, 0.185), 0.245, 0.025,
          M("HE4_MangkukBibir", (0.30, 0.55, 0.75), 0.35))
    G.sphere("HE4_nasi", r, (0, 0, 0.19), (0.20, 0.20, 0.07),
             M("HE4_Nasi", (0.98, 0.96, 0.90), 0.9), 16)
    for i, (dx, dy, yaw) in enumerate(((-0.07, 0.03, 25), (0.08, -0.04, -40),
                                       (0.0, 0.10, 80))):
        belut(r, (dx, dy, 0.23), yaw, 0.42, 1.4)
        for o in r.children_recursive:
            if o.name.startswith("HE4_belut_badan") or \
                    o.name.startswith("HE4_belut_kepala"):
                if o.data and o.data.materials:
                    o.data.materials[0] = BELUT_GORENG
    ke_col(r); aset["mangkuk"] = r

    # --- senter kecil Pak Darto (root bergerak) ---
    r = G.empty("HE4_senter", None, (-14.2, 10.6, 0.85))
    badan = G.cyl("HE4_senter_badan", r, (0, 0, 0), 0.045, 0.22, SENTER,
                  rot=(math.radians(90), 0, 0))
    G.outline_of(badan, r, 1.04)
    G.cone("HE4_senter_kepala", r, (0, -0.14, 0), 0.075, 0.048, 0.09,
           SENTER, rot=(math.radians(-90), 0, 0))
    G.cyl("HE4_senter_lensa", r, (0, -0.19, 0), 0.062, 0.015, LENSA,
          rot=(math.radians(90), 0, 0))
    ke_col(r); aset["senter"] = r

    # --- tikar + bantal + selimut anak sakit (root bergerak) ---
    r = G.empty("HE4_tikar_sakit", None, (4.9, 8.0, 0.06))
    tikar = G.box("HE4_tikar", r, (0, 0, 0.02), (1.15, 1.9, 0.035), TIKAR)
    G.outline_of(tikar, r, 1.02)
    for gy in (-0.7, -0.35, 0.0, 0.35, 0.7):
        G.box("HE4_tikar_garis", r, (0, gy, 0.042), (1.13, 0.07, 0.012),
              TIKAR_GARIS)
    bantal = G.sphere("HE4_bantal", r, (0, 0.72, 0.10), (0.34, 0.22, 0.10),
                      BANTAL, 16)
    G.outline_of(bantal, r, 1.03)
    selimut = G.sphere("HE4_selimut", r, (0.05, -0.35, 0.09),
                       (0.46, 0.62, 0.11), SELIMUT, 16)
    G.outline_of(selimut, r, 1.03)
    ke_col(r); aset["tikar"] = r

    print("ASET_EP4_DIBANGUN", sorted(aset.keys()))
    return aset

if __name__ == "__main__":
    build()
