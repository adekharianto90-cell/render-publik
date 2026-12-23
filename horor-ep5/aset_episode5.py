#!/usr/bin/env python3
"""Builder aset tetap Episode 5 horor Desa Sei Rotan (23 Des 2026).
'Rumah Kosong di Ujung Desa Berasap Tiap Malam Jumat'

REVISI 23 Des 2026 08:24 WIB — pengguna: 'Apa ini, atau rumah apa
seperti itu, interior apa ini'. Rumah dibangun ULANG sungguhan:
- Eksterior rumah desa utuh gaya rumah Sei Rotan yang ada: dinding
  krem, atap LIMAS genteng terakota menyatu (mesh hip, bukan bilah
  terpisah), bubungan, lisplang, fondasi, teras timur beratap
  sendiri di atas 2 tiang + undakan, pintu tengah, 2 jendela
  berbingkai + daun jendela kayu, halaman + pagar bambu + setapak
  ke jalan utama, cerobong bata keluar lereng atap barat.
- Interior sungguhan (kamera di DALAM ruangan, dinding/atap tidak
  disembunyikan): lantai papan + ubin dapur terang, dinding dalam
  krem dengan lis kayu, langit-langit papan + balok kayu melintang,
  partisi dapur<->ruang depan dengan bukaan lebar berbingkai,
  jendela dapur/pintu belakang cahaya masuk, tungku bata di sudut
  barat-daya dapur, tudung asap di atas tungku -> pipa cerobong
  menembus langit-langit+atap, para-para ikan tepat di atas bara
  di bawah tudung, meja kayu radio jauh dari api, rak piring,
  kayu bakar tersusun di dinding, keranjang, bangku.
- Ruang depan: tikar di lantai papan, papan tulis menempel
  partisi, buku, lampu gantung.
Geografi: pusat rumah (-5,5;-33), badan x[-7,7;-3,3] y[-35,6;-30,4],
dapur sisi barat x[-7,7;-5,9], ruang depan timur x[-5,9;-3,3],
teras timur x[-3,3;-2,1], pagar x=-1,55, jalan utama x=0.
LOGIKA FISIK: asap lahir di bara, naik ke tudung, keluar cerobong
di lereng atap tepat di atas tungku, kolom luar miring angin ke
timur-laut; ikan di para-para/gantungan tepat di atas asap; radio
jauh dari api; jejak basah pipih menempel ubin dari pintu belakang
ke tungku. Koleksi Aset_Horor_Ep5, root HE5_*. Idempoten, TIDAK
menyimpan blend.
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
col = bpy.data.collections.get("Aset_Horor_Ep5") or \
    bpy.data.collections.new("Aset_Horor_Ep5")
if col.name not in [c.name for c in scene.collection.children]:
    scene.collection.children.link(col)

def ke_col(root):
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    return root

M = E2.M
KREM = M("HE5_DindingKremLapuk", (0.92, 0.84, 0.68), 0.95)
KREM_DALAM = M("HE5_DindingDalam", (0.94, 0.88, 0.74), 0.95)
KREM_GELAP = M("HE5_DindingBayang", (0.80, 0.70, 0.54), 0.95)
GENTENG = bpy.data.materials.get("AM_GentengTerakota") or \
    M("HE5_GentengTerakota", (0.72, 0.34, 0.20), 0.9)
GENTENG_POLOS = M("HE5_GentengPolos", (0.70, 0.33, 0.19), 0.9)
KAYU = M("HE5_KayuTua", (0.48, 0.34, 0.20), 0.9)
KAYU_MUDA = M("HE5_KayuMuda", (0.68, 0.50, 0.30), 0.85)
KAYU_GELAP = M("HE5_KayuGelap", (0.36, 0.25, 0.15), 0.9)
BAMBU = M("HE5_Bambu", (0.78, 0.66, 0.36), 0.85)
BATA = M("HE5_BataTungku", (0.62, 0.30, 0.20), 0.95)
BATA_GELAP = M("HE5_BataHangus", (0.30, 0.20, 0.16), 0.95)
BARA = M("HE5_Bara", (1.0, 0.42, 0.10), 0.6, emit=2.6)
API = M("HE5_ApiKecil", (1.0, 0.62, 0.16), 0.5, emit=3.2)
ARANG = M("HE5_Arang", (0.10, 0.09, 0.09), 0.9)
IKAN = M("HE5_IkanAsap", (0.72, 0.48, 0.24), 0.45, emit=0.05)
IKAN_GELAP = M("HE5_IkanAsapGelap", (0.52, 0.32, 0.16), 0.5)
IKAN_SEGAR = M("HE5_IkanSegar", (0.62, 0.72, 0.78), 0.3, emit=0.04)
MATA = M("HE5_MataIkan", (0.05, 0.05, 0.06), 0.6)
ASAP = M("HE5_Asap", (0.84, 0.86, 0.90), 1.0, emit=0.30)
ASAP_TIPIS = M("HE5_AsapTipis", (0.90, 0.91, 0.94), 1.0, emit=0.22)
for _m, _a in ((ASAP, 0.065), (ASAP_TIPIS, 0.04)):
    _bs = [n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    _bs.inputs["Alpha"].default_value = _a
    _m.surface_render_method = 'DITHERED'
RADIO = M("HE5_RadioMerah", (0.72, 0.18, 0.14), 0.4)
RADIO_KREM = M("HE5_RadioKrem", (0.94, 0.88, 0.72), 0.5)
SPEAKER = M("HE5_SpeakerRadio", (0.16, 0.14, 0.14), 0.8)
BESI = M("HE5_Besi", (0.30, 0.32, 0.36), 0.4)
WAJAN = M("HE5_Wajan", (0.14, 0.14, 0.16), 0.45)
MINYAK = M("HE5_MinyakWajan", (0.95, 0.72, 0.28), 0.15, emit=0.25)
LANTAI_PAPAN = M("HE5_LantaiPapan", (0.66, 0.50, 0.32), 0.9)
UBIN = M("HE5_UbinDapur", (0.82, 0.78, 0.68), 0.6)
UBIN_GARIS = M("HE5_UbinGaris", (0.55, 0.52, 0.44), 0.8)
BASAH = M("HE5_JejakBasah", (0.10, 0.17, 0.22), 0.08, emit=0.10)
TIKAR = M("HE5_TikarBelajar", (0.80, 0.66, 0.38), 0.95)
TIKAR_GARIS = M("HE5_TikarGaris", (0.30, 0.52, 0.42), 0.95)
BUKU1 = M("HE5_BukuMerah", (0.78, 0.22, 0.20), 0.7)
BUKU2 = M("HE5_BukuBiru", (0.20, 0.42, 0.78), 0.7)
KERTAS = M("HE5_Kertas", (0.97, 0.95, 0.88), 0.9)
PAPAN = M("HE5_PapanTulis", (0.16, 0.32, 0.26), 0.85)
KAPUR = M("HE5_Kapur", (0.96, 0.96, 0.94), 0.9, emit=0.15)
LAMPU = M("HE5_LampuGantung", (1.0, 0.80, 0.42), 0.3, emit=2.8)
JENDELA_NYALA = M("HE5_JendelaNyala", (1.0, 0.74, 0.38), 0.4, emit=1.35)
JENDELA_GELAP = M("HE5_JendelaGelap", (0.12, 0.17, 0.24), 0.3)
TANAH = M("HE5_SetapakTanah", (0.66, 0.50, 0.34), 0.98)
RUMPUT_LIAR = M("HE5_RumputLiar", (0.30, 0.55, 0.24), 0.95)
FONDASI = M("HE5_Fondasi", (0.55, 0.52, 0.48), 0.95)
PLAFON = M("HE5_Plafon", (0.88, 0.80, 0.64), 0.95)
PIRING = M("HE5_Piring", (0.94, 0.93, 0.90), 0.35)

RX, RY = -5.5, -33.0
TUNGKU = (-6.85, -34.45)
LANTAI_Z = 0.18          # permukaan lantai rumah
DINDING_ATAS = 2.72

def tube(nama, parent, a, b, r, material):
    return E2.tube(nama, parent, a, b, r, material)

def mesh_bebas(nama, parent, verts, faces, material):
    me = bpy.data.meshes.new(nama + "_mesh")
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    if material:
        me.materials.append(material)
    if parent:
        o.parent = parent
    return o

def ikan(parent, pos, yaw_deg, skala=1.0, material=IKAN, tegak=False):
    r = G.empty("HE5_ikan", parent, pos)
    r.rotation_euler = (math.radians(90) if tegak else 0, 0,
                        math.radians(yaw_deg))
    s = skala
    badan = G.sphere("HE5_ikan_badan", r, (0, 0, 0.03 * s),
                     (0.075 * s, 0.20 * s, 0.045 * s), material, 16)
    G.outline_of(badan, r, 1.04)
    G.cone("HE5_ikan_ekor", r, (0, -0.26 * s, 0.03 * s),
           0.11 * s, 0.0, 0.16 * s, IKAN_GELAP,
           rot=(math.radians(-90), 0, 0), scale=(1.0, 0.28, 1.0))
    G.cone("HE5_ikan_sirip", r, (0, -0.02 * s, 0.085 * s),
           0.07 * s, 0.0, 0.09 * s, IKAN_GELAP, scale=(0.25, 1.0, 1.0))
    for sx in (-1, 1):
        G.sphere("HE5_ikan_mata", r,
                 (0.055 * sx * s, 0.13 * s, 0.055 * s),
                 (0.018 * s,) * 3, MATA, 8)
        G.cone("HE5_ikan_sirip_dada", r,
               (0.085 * sx * s, 0.02 * s, 0.02 * s),
               0.05 * s, 0.0, 0.10 * s, IKAN_GELAP,
               rot=(0, math.radians(70 * sx), 0), scale=(1.0, 0.3, 1.0))
    tube("HE5_ikan_insang", r, (-0.06 * s, 0.08 * s, 0.065 * s),
         (0.06 * s, 0.08 * s, 0.065 * s), 0.008 * s, IKAN_GELAP)
    return r

def asap_kolom(parent, pangkal, tinggi, miring_x, n=11, r0=0.15, r1=0.5):
    """Asap lembut: bola tembus pandang membesar+menyebar ke atas,
    pangkal tepat di sumber, miring mengikuti angin."""
    r = G.empty("HE5_asap_kolom", parent, pangkal)
    for i in range(n):
        t = i / (n - 1)
        rad = r0 + (r1 - r0) * t
        bola = G.sphere("HE5_asap_bola", r,
                 (miring_x * t * t + 0.13 * math.sin(i * 2.3) * t,
                  0.13 * math.cos(i * 1.9) * t, tinggi * t),
                 (rad, rad * 0.92, rad * 0.72),
                 ASAP if i < n // 2 else ASAP_TIPIS, 14)
        bola.visible_shadow = False
    return r

def dinding_segmen(parent, nama, pusat, ukuran, material=KREM):
    d = G.box(nama, parent, pusat, ukuran, material)
    return d

def jendela(parent, x, y, z, arah):
    """Jendela berbingkai kayu + kaca menyala + palang silang.
    arah: 'timur' dinding x tetap menghadap +X, 'barat' -X,
    'utara' dinding y tetap menghadap +Y, 'selatan' -Y."""
    r = G.empty("HE5_jendela", parent, (x, y, z))
    if arah in ("utara", "selatan"):
        r.rotation_euler = (0, 0, math.radians(90))
    if arah in ("barat", "selatan"):
        r.rotation_euler = (0, 0, r.rotation_euler.z + math.radians(180))
    G.box("HE5_jendela_kaca", r, (0, 0, 0), (0.05, 0.78, 0.92), JENDELA_NYALA)
    for dz in (-0.50, 0.50):
        G.box("HE5_jendela_kusen", r, (0.02, 0, dz), (0.10, 0.94, 0.09), KAYU)
    for dy in (-0.43, 0.43):
        G.box("HE5_jendela_kusen", r, (0.02, dy, 0), (0.10, 0.09, 1.06), KAYU)
    G.box("HE5_jendela_palang", r, (0.045, 0, 0), (0.04, 0.05, 0.92), KAYU)
    G.box("HE5_jendela_palang", r, (0.045, 0, 0), (0.04, 0.78, 0.05), KAYU)
    G.box("HE5_jendela_ambang", r, (0.07, 0, -0.56), (0.18, 1.0, 0.06), KAYU_MUDA)
    return r

def build():
    roots = [o for o in bpy.data.objects
             if o.parent is None and o.name.startswith("HE5_")]
    for o in roots:
        for x in [o] + list(o.children_recursive):
            try:
                bpy.data.objects.remove(x, do_unlink=True)
            except ReferenceError:
                pass
    aset = {}
    # koordinat lokal rumah: x[-2,2;2,2] y[-2,6;2,6]
    r = G.empty("HE5_rumah_kosong", None, (RX, RY, 0))

    # ---- fondasi + lantai ----
    fond = G.box("HE5_fondasi", r, (0, 0, 0.09), (4.55, 5.35, 0.18), FONDASI)
    G.outline_of(fond, r, 1.012)
    lantai = G.box("HE5_lantai_papan", r, (0.9, 0, LANTAI_Z - 0.025),
                   (2.6, 5.2, 0.05), LANTAI_PAPAN)
    for i in range(9):  # garis papan lantai ruang depan
        G.box("HE5_lantai_garis", r, (-0.32 + i * 0.30, 0, LANTAI_Z + 0.002),
              (0.025, 5.18, 0.006), KAYU_GELAP)
    ubin = G.box("HE5_lantai_ubin_dapur", r, (-1.3, 0, LANTAI_Z - 0.025),
                 (1.8, 5.2, 0.05), UBIN)
    for i in range(5):
        G.box("HE5_ubin_garis", r, (-2.02 + i * 0.36, 0, LANTAI_Z + 0.002),
              (0.02, 5.18, 0.006), UBIN_GARIS)
    for i in range(13):
        G.box("HE5_ubin_garis", r, (-1.3, -2.4 + i * 0.4, LANTAI_Z + 0.002),
              (1.78, 0.02, 0.006), UBIN_GARIS)

    # ---- dinding barat (dapur): jendela dapur + pintu belakang ----
    # bukaan jendela y[-1,85;-1,05] z[1,15;2,07]; pintu y[1,55;2,25] z[0,18;2,0]
    barat = G.empty("HE5_dinding_barat", r, (0, 0, 0))
    for (cy, cz, wy, hz) in ((-2.225, 1.45, 0.75, 2.54), (-0.20, 1.45, 1.70, 2.54),
                             (2.425, 1.45, 0.35, 2.54), (-1.45, 0.665, 0.80, 0.97),
                             (-1.45, 2.395, 0.80, 0.65), (1.90, 2.36, 0.70, 0.72)):
        dinding_segmen(barat, "HE5_dinding_barat_seg", (-2.2, cy, cz),
                       (0.14, wy, hz), KREM_GELAP)
    jendela(barat, -2.2, -1.45, 1.61, "barat")
    pintu_belakang = G.empty("HE5_pintu_belakang", r, (-2.2, 2.25, LANTAI_Z))
    daun_b = G.box("HE5_daun_pintu_belakang", pintu_belakang, (0, -0.35, 0.91),
                   (0.06, 0.70, 1.82), KAYU)
    G.outline_of(daun_b, pintu_belakang, 1.03)
    for pz in (0.45, 0.95, 1.45):
        G.box("HE5_papan_pintu_belakang", pintu_belakang, (-0.045, -0.35, pz),
              (0.03, 0.62, 0.11), KAYU_MUDA)
    G.sphere("HE5_gagang_pintu_belakang", pintu_belakang, (-0.08, -0.58, 0.95),
             (0.04,) * 3, BESI, 10)
    aset["pintu_belakang"] = pintu_belakang

    # ---- dinding utara & selatan: masing-masing 1 jendela ----
    for sisi, sy in (("utara", 2.6), ("selatan", -2.6)):
        grup = G.empty("HE5_dinding_" + sisi, r, (0, 0, 0))
        # bukaan jendela x[-0,1;0,7] z[1,15;2,07]
        for (cx, cz, wx, hz) in ((-1.15, 1.45, 2.1, 2.54), (1.45, 1.45, 1.5, 2.54),
                                 (0.3, 0.665, 0.8, 0.97), (0.3, 2.395, 0.8, 0.65)):
            dinding_segmen(grup, "HE5_dinding_" + sisi + "_seg", (cx, sy, cz),
                           (wx, 0.14, hz), KREM)
        jendela(grup, 0.3, sy, 1.61, sisi)

    # ---- dinding depan timur: pintu tengah + 2 jendela ----
    depan = G.empty("HE5_dinding_depan", r, (0, 0, 0))
    # pintu y[-0,42;0,42] z[0,18;2,05]; jendela y[+-1,15;+-1,93] z[1,15;2,07]
    for (cy, cz, wy, hz) in ((-2.265, 1.45, 0.67, 2.54), (2.265, 1.45, 0.67, 2.54),
                             (-0.785, 1.45, 0.73, 2.54), (0.785, 1.45, 0.73, 2.54),
                             (-1.54, 0.665, 0.78, 0.97), (1.54, 0.665, 0.78, 0.97),
                             (-1.54, 2.395, 0.78, 0.65), (1.54, 2.395, 0.78, 0.65),
                             (0, 2.385, 0.84, 0.67)):
        dinding_segmen(depan, "HE5_dinding_timur_seg", (2.2, cy, cz),
                       (0.14, wy, hz), KREM)
    jendela(depan, 2.2, -1.54, 1.61, "timur")
    jendela(depan, 2.2, 1.54, 1.61, "timur")
    # daun jendela kayu terbuka di jendela selatan (rumah lama)
    daun_j = G.box("HE5_daun_jendela_kayu", depan, (2.34, -2.02, 1.61),
                   (0.04, 0.40, 0.95), KAYU, rot=(0, 0, math.radians(-38)))
    G.outline_of(daun_j, depan, 1.03)
    # kusen pintu + pintu depan (engsel di y=+0,42)
    for dy in (-0.47, 0.47):
        G.box("HE5_kusen_pintu", depan, (2.2, dy, 1.11), (0.18, 0.10, 1.95), KAYU)
    G.box("HE5_kusen_pintu_atas", depan, (2.2, 0, 2.10), (0.18, 1.04, 0.10), KAYU)
    pintu = G.empty("HE5_pintu_depan", r, (2.2, 0.42, LANTAI_Z))
    daun = G.box("HE5_daun_pintu", pintu, (0, -0.42, 0.935),
                 (0.06, 0.84, 1.87), KAYU)
    G.outline_of(daun, pintu, 1.03)
    for pz in (0.45, 0.95, 1.45):
        G.box("HE5_papan_pintu", pintu, (0.045, -0.42, pz),
              (0.03, 0.74, 0.12), KAYU_MUDA)
    G.sphere("HE5_gagang_pintu", pintu, (0.09, -0.72, 0.98),
             (0.045,) * 3, BESI, 10)
    aset["pintu_depan"] = pintu
    aset["dinding_depan"] = depan

    # ---- partisi dapur/ruang depan x=-0,4 bukaan lebar y[-1,7;0,9] ----
    partisi = G.empty("HE5_partisi", r, (0, 0, 0))
    for (cy, cz, wy, hz) in ((-2.15, 1.45, 0.9, 2.54), (1.75, 1.45, 1.7, 2.54),
                             (-0.4, 2.42, 2.6, 0.60)):
        dinding_segmen(partisi, "HE5_partisi_seg", (-0.4, cy, cz),
                       (0.12, wy, hz), KREM_DALAM)
    for dy in (-1.72, 0.92):  # tiang bingkai bukaan
        G.box("HE5_partisi_tiang", partisi, (-0.4, dy, 1.15),
              (0.16, 0.12, 1.94), KAYU)
    G.box("HE5_partisi_balok_atas", partisi, (-0.4, -0.4, 2.14),
          (0.16, 2.76, 0.12), KAYU)

    # lis kayu keliling dinding dalam + skirting
    for (cx, cy, wx, wy) in ((-2.11, 0, 0.04, 5.05), (2.11, 0, 0.04, 5.05),
                             (0, 2.51, 4.25, 0.04), (0, -2.51, 4.25, 0.04)):
        G.box("HE5_lis_dinding", r, (cx, cy, 0.95), (wx, wy, 0.07), KAYU_MUDA)
        G.box("HE5_skirting", r, (cx, cy, 0.26), (wx, wy, 0.14), KAYU)

    # ---- langit-langit papan + balok melintang ----
    plafon = G.box("HE5_plafon", r, (0, 0, DINDING_ATAS + 0.03),
                   (4.4, 5.2, 0.06), PLAFON)
    for i in range(6):
        G.box("HE5_balok_plafon", r, (0, -2.2 + i * 0.88, DINDING_ATAS - 0.07),
              (4.35, 0.13, 0.14), KAYU_GELAP)
    for i in range(11):  # garis papan plafon
        G.box("HE5_plafon_garis", r, (-2.0 + i * 0.4, 0, DINDING_ATAS - 0.002),
              (0.02, 5.18, 0.008), KAYU_MUDA)

    # ---- atap LIMAS genteng menyatu ----
    atap = G.empty("HE5_atap", r, (0, 0, 0))
    ex, ey, ez = 2.72, 3.12, 2.80      # tepi atap (overhang 0,52)
    rz, ry = 4.18, 1.55                # bubungan sepanjang Y
    verts = [(-ex, -ey, ez), (ex, -ey, ez), (ex, ey, ez), (-ex, ey, ez),
             (0, -ry, rz), (0, ry, rz),
             (-ex, -ey, ez - 0.14), (ex, -ey, ez - 0.14),
             (ex, ey, ez - 0.14), (-ex, ey, ez - 0.14)]
    faces = [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5),
             (0, 6, 7, 1), (1, 7, 8, 2),
             (2, 8, 9, 3), (3, 9, 6, 0)]
    limas = mesh_bebas("HE5_atap_limas", atap, verts, faces, GENTENG)
    # bubungan genteng + lisplang tepi atap
    bub = G.cyl("HE5_bubungan", atap, (0, 0, rz + 0.03), 0.14, 2 * ry + 0.35,
                GENTENG_POLOS, rot=(math.radians(90), 0, 0))
    G.outline_of(bub, atap, 1.03)
    for sx in (-1, 1):
        G.box("HE5_lisplang", atap, (ex * sx, 0, ez - 0.07),
              (0.07, 2 * ey, 0.16), KAYU_GELAP)
    for sy in (-1, 1):
        G.box("HE5_lisplang", atap, (0, ey * sy, ez - 0.07),
              (2 * ex, 0.07, 0.16), KAYU_GELAP)
    # cerobong bata keluar lereng barat tepat di atas tungku
    # tungku lokal x=-1,35 y=-1,45; tinggi lereng di x itu ~3,49
    cerobong = G.box("HE5_cerobong", atap, (-1.35, -1.45, 3.95),
                     (0.46, 0.46, 1.35), BATA)
    G.outline_of(cerobong, atap, 1.03)
    G.box("HE5_cerobong_topi", atap, (-1.35, -1.45, 4.66),
          (0.58, 0.58, 0.08), BATA_GELAP)
    G.box("HE5_mulut_cerobong", atap, (-1.35, -1.45, 4.71),
          (0.34, 0.34, 0.05), ARANG)
    aset["atap"] = atap

    # ---- teras timur beratap + tiang + undakan ----
    teras = G.empty("HE5_teras", r, (0, 0, 0))
    lantai_t = G.box("HE5_lantai_teras", teras, (2.82, 0, 0.13),
                     (1.25, 4.6, 0.10), LANTAI_PAPAN)
    G.outline_of(lantai_t, teras, 1.015)
    for ty in (-2.05, 2.05):
        G.cyl("HE5_tiang_teras", teras, (3.32, ty, 1.28), 0.065, 2.2, KAYU)
        G.box("HE5_tiang_teras_umpak", teras, (3.32, ty, 0.22),
              (0.22, 0.22, 0.12), FONDASI)
    atap_t = G.box("HE5_atap_teras", teras, (2.95, 0, 2.52),
                   (1.65, 4.95, 0.09), GENTENG,
                   rot=(0, math.radians(13), 0))
    G.outline_of(atap_t, teras, 1.015)
    G.box("HE5_balok_teras", teras, (3.32, 0, 2.32), (0.11, 4.35, 0.13), KAYU)
    for i, (sx, sz) in enumerate(((3.62, 0.10), (3.90, 0.045))):
        G.box("HE5_undakan_teras", teras, (sx, 0, sz), (0.34, 1.5, 0.09), FONDASI)
    # bangku teras + pot tanaman
    G.box("HE5_bangku_teras", teras, (2.62, -1.85, 0.45), (0.42, 1.25, 0.07), KAYU_MUDA)
    for dy in (-2.38, -1.32):
        G.box("HE5_bangku_teras_kaki", teras, (2.62, dy, 0.30),
              (0.36, 0.08, 0.24), KAYU)
    for py in (1.85, 2.25):
        G.cone("HE5_pot_teras", teras, (3.05, py, 0.30), 0.13, 0.18, 0.26, BATA)
        # tanaman pot = semak daun berlapis, BUKAN bola hijau
        # (koreksi Yang Mulia 23 Des 09:05 bentuk semak)
        G.buat_semak_nyata("HE5_tanaman_pot", (3.05, py, 0.40),
                           radius=0.17, tinggi=0.34, seed=int(py * 10),
                           daun=110, parent=teras)

    # ---- pagar bambu + gerbang + setapak ke jalan ----
    pagar = G.empty("HE5_pagar_bambu", r, (0, 0, 0))
    for i in range(15):
        py = -3.15 + i * 0.45
        if abs(py) < 0.62:
            continue
        miring = 13 if i in (2, 12) else 0
        G.cyl("HE5_pagar_tiang", pagar, (3.95, py, 0.42), 0.035, 0.85,
              BAMBU, rot=(math.radians(miring), 0, 0))
    for pz in (0.30, 0.68):
        tube("HE5_pagar_rel", pagar, (3.95, -3.15, pz), (3.95, -0.62, pz),
             0.028, BAMBU)
        tube("HE5_pagar_rel", pagar, (3.95, 0.62, pz), (3.95, 3.15, pz),
             0.028, BAMBU)
    setapak = G.box("HE5_setapak", r, (4.85, 0, 0.015), (1.9, 1.15, 0.03), TANAH)
    # semak halaman = rumpun daun berlapis buat_semak_nyata
    # (ranting + daun oval gradasi), BUKAN bola hijau polos
    # (koreksi Yang Mulia 23 Des 09:05). Posisi di dalam pagar
    # (x pagar 3,95) dan bebas setapak/undakan, menempel tanah.
    for i, (gx, gy, gr) in enumerate(((3.35, -2.75, 0.34), (3.35, 2.8, 0.34),
                                      (2.9, -2.95, 0.30), (-2.7, -2.2, 0.36),
                                      (-2.8, 1.9, 0.36), (1.4, -3.05, 0.30),
                                      (-1.2, 3.05, 0.30), (3.40, 1.55, 0.28),
                                      (-2.75, -0.4, 0.32))):
        G.buat_semak_nyata("HE5_semak_halaman", (gx, gy, 0.0),
                           radius=gr, tinggi=0.62, seed=51 + i * 7,
                           daun=230, parent=r)
    ke_col(r); aset["rumah"] = r

    # ============ DAPUR (barat, x dunia [-7,7;-5,9]) ============
    dapur = G.empty("HE5_dapur", None, (0, 0, 0))
    tx, ty = TUNGKU
    tungku = G.empty("HE5_tungku", dapur, (tx, ty, LANTAI_Z))
    badan_t = G.box("HE5_tungku_badan", tungku, (0, 0, 0.34),
                    (0.98, 0.88, 0.68), BATA)
    G.outline_of(badan_t, tungku, 1.025)
    G.box("HE5_tungku_atas", tungku, (0, 0, 0.70), (1.06, 0.96, 0.06), BATA_GELAP)
    for i in range(3):
        G.box("HE5_tungku_garis_bata", tungku, (0.50, 0, 0.18 + i * 0.2),
              (0.03, 0.82, 0.05), BATA_GELAP)
    G.box("HE5_tungku_mulut", tungku, (0.50, 0, 0.27),
          (0.04, 0.44, 0.36), ARANG)
    for i, (bx, by) in enumerate(((-0.2, -0.15), (0.05, 0.12),
                                  (-0.05, -0.02), (0.22, -0.18),
                                  (-0.28, 0.18))):
        G.sphere("HE5_bara_batu", tungku, (bx, by, 0.76),
                 (0.11, 0.11, 0.06), BARA if i % 2 else ARANG, 10)
    for i in range(4):
        G.cone("HE5_api", tungku,
               (-0.18 + i * 0.13, 0.08 * math.sin(i * 2.4), 0.92),
               0.055, 0.0, 0.26, API)
    # wajan di atas bara sisi utara tungku
    wajan = G.empty("HE5_wajan", tungku, (0.02, 0.30, 0.78))
    G.cone("HE5_wajan_badan", wajan, (0, 0, 0.05), 0.30, 0.20, 0.12, WAJAN)
    G.cyl("HE5_wajan_minyak", wajan, (0, 0, 0.105), 0.26, 0.02, MINYAK)
    tube("HE5_wajan_gagang", wajan, (0.28, 0, 0.08), (0.56, 0.04, 0.13),
         0.022, WAJAN)
    ikan(wajan, (-0.06, 0.02, 0.11), 25, 0.8)
    ikan(wajan, (0.10, -0.10, 0.11), -55, 0.75)
    # para-para bambu 2 tingkat tepat di atas bara
    para = G.empty("HE5_parapara", dapur, (tx, ty, LANTAI_Z))
    for px, py in ((-0.58, -0.52), (0.58, -0.52), (-0.58, 0.52), (0.58, 0.52)):
        G.cyl("HE5_para_tiang", para, (px, py, 0.80), 0.035, 1.6, BAMBU)
    for tingkat, pz in enumerate((1.22, 1.54)):
        for i in range(7):
            tube("HE5_para_bilah", para,
                 (-0.60, -0.48 + i * 0.16, pz), (0.60, -0.48 + i * 0.16, pz),
                 0.022, BAMBU)
        for i in range(4):
            ikan(para, (-0.42 + i * 0.28, 0.02 * ((i + tingkat) % 2),
                        pz + 0.02), 90 + (8 if i % 2 else -8), 1.35)
    # tudung asap di atas para-para -> pipa ke cerobong
    tudung = G.cone("HE5_tudung_asap", dapur, (tx, ty, 2.12),
                    0.64, 0.22, 0.46, BESI, scale=(1.0, 0.88, 1.0))
    G.outline_of(tudung, dapur, 1.02)
    G.cyl("HE5_pipa_cerobong", dapur, (tx, ty, 2.52), 0.17, 0.55, BESI)
    # ikan tergantung tali dari balok plafon di samping tudung (di asap)
    balok = G.box("HE5_balok_gantung", dapur, (tx + 0.95, ty, 2.58),
                  (0.09, 1.5, 0.09), KAYU)
    for i in range(4):
        gy = ty - 0.54 + i * 0.36
        tube("HE5_tali_ikan", dapur, (tx + 0.95, gy, 2.56),
             (tx + 0.95, gy, 2.34), 0.010, KAYU_MUDA)
        ikan(dapur, (tx + 0.95, gy, 2.08), 0, 0.9, tegak=True)
    # asap dalam: bara -> tudung (pendek, di dalam dapur)
    asap_dalam = asap_kolom(dapur, (tx, ty, LANTAI_Z + 0.95), 0.85, 0.0,
                            n=8, r0=0.16, r1=0.34)
    aset["asap_dalam"] = asap_dalam

    # meja kayu + radio di dinding utara dapur, jauh dari api
    meja = G.empty("HE5_meja_radio", dapur, (-6.80, -31.05, LANTAI_Z))
    papan_meja = G.box("HE5_meja_papan", meja, (0, 0, 0.74),
                       (1.25, 0.62, 0.06), KAYU_MUDA)
    G.outline_of(papan_meja, meja, 1.03)
    for dx, dy in ((-0.55, -0.24), (0.55, -0.24), (-0.55, 0.24), (0.55, 0.24)):
        G.box("HE5_meja_kaki", meja, (dx, dy, 0.37), (0.07, 0.07, 0.74), KAYU)
    radio = G.empty("HE5_radio", meja, (-0.22, 0.02, 0.77))
    radio.rotation_euler = (0, 0, math.radians(18))  # muka radio ke selatan dapur
    radio.scale = (1.28, 1.28, 1.28)
    badan_r = G.box("HE5_radio_badan", radio, (0, 0, 0.17),
                    (0.52, 0.20, 0.34), RADIO)
    G.outline_of(badan_r, radio, 1.04)
    G.box("HE5_radio_muka", radio, (0, -0.105, 0.17),
          (0.46, 0.02, 0.28), RADIO_KREM)
    for i in range(4):
        for j in range(3):
            G.cyl("HE5_radio_speaker", radio,
                  (-0.15 + i * 0.07, -0.12, 0.10 + j * 0.07),
                  0.020, 0.015, SPEAKER, rot=(math.radians(90), 0, 0))
    G.box("HE5_radio_skala", radio, (0.13, -0.12, 0.24),
          (0.18, 0.015, 0.07), JENDELA_NYALA)
    for kx in (0.07, 0.19):
        G.cyl("HE5_radio_kenop", radio, (kx, -0.13, 0.10), 0.035, 0.04,
              RADIO_KREM, rot=(math.radians(90), 0, 0))
    tube("HE5_radio_antena", radio, (0.20, 0.05, 0.34),
         (0.55, 0.14, 0.95), 0.011, BESI)
    G.sphere("HE5_radio_antena_ujung", radio, (0.55, 0.14, 0.95),
             (0.025,) * 3, BESI, 8)
    tube("HE5_radio_gagang", radio, (-0.20, 0, 0.34), (-0.20, 0, 0.46),
         0.014, BESI)
    tube("HE5_radio_gagang", radio, (0.20, 0, 0.34), (0.20, 0, 0.46),
         0.014, BESI)
    tube("HE5_radio_gagang", radio, (-0.20, 0, 0.46), (0.20, 0, 0.46),
         0.014, BESI)
    aset["radio"] = radio
    G.cyl("HE5_cangkir", meja, (0.42, -0.14, 0.82), 0.055, 0.10, RADIO_KREM)
    panci = G.empty("HE5_panci", meja, (0.40, 0.16, 0.77))
    G.cone("HE5_panci_badan", panci, (0, 0, 0.11), 0.17, 0.20, 0.22, BESI)
    G.cyl("HE5_panci_tutup", panci, (0, 0, 0.24), 0.20, 0.03, BESI)
    G.sphere("HE5_panci_knop", panci, (0, 0, 0.29), (0.035,) * 3, ARANG, 8)
    # rak piring dinding barat dapur
    rak = G.empty("HE5_rak_piring", dapur, (-7.52, -32.85, LANTAI_Z))
    for rz in (1.25, 1.62):
        G.box("HE5_rak_papan", rak, (0, 0, rz), (0.30, 1.15, 0.05), KAYU_MUDA)
    for dy in (-0.52, 0.52):
        G.box("HE5_rak_sisi", rak, (0, dy, 1.43), (0.30, 0.05, 0.82), KAYU)
    for i in range(4):
        G.cyl("HE5_piring_rak", rak, (0.02, -0.42 + i * 0.28, 1.42),
              0.115, 0.025, PIRING, rot=(0, math.radians(78), 0))
    for i in range(3):
        G.cone("HE5_mangkuk_rak", rak, (0, -0.34 + i * 0.34, 1.71),
               0.055, 0.105, 0.09, RADIO_KREM)
    # bangku dapur + lampu gantung dari balok plafon
    bangku = G.empty("HE5_bangku_dapur", dapur, (-6.15, -31.05, LANTAI_Z))
    G.box("HE5_bangku_papan", bangku, (0, 0, 0.44), (0.40, 1.05, 0.06), KAYU_MUDA)
    for dx, dy in ((-0.15, -0.44), (0.15, -0.44), (-0.15, 0.44), (0.15, 0.44)):
        G.box("HE5_bangku_kaki", bangku, (dx, dy, 0.22), (0.06, 0.06, 0.44), KAYU)
    lampu = G.empty("HE5_lampu_dapur", dapur, (-6.80, -32.95, 0))
    tube("HE5_lampu_tali", lampu, (0, 0, 2.65), (0, 0, 2.24), 0.012, ARANG)
    G.cone("HE5_lampu_kap", lampu, (0, 0, 2.17), 0.21, 0.07, 0.15, RADIO)
    G.sphere("HE5_lampu_bola", lampu, (0, 0, 2.06), (0.075,) * 3, LAMPU, 12)
    aset["lampu_dapur"] = lampu
    # keranjang ikan segar + kayu bakar tersusun di dinding selatan
    keranjang = G.empty("HE5_keranjang_ikan", dapur, (-5.95, -35.05, LANTAI_Z))
    badan_k = G.cone("HE5_keranjang_badan", keranjang, (0, 0, 0.20),
                     0.26, 0.36, 0.40, BAMBU)
    G.outline_of(badan_k, keranjang, 1.03)
    for kz in (0.10, 0.24, 0.38):
        G.cyl("HE5_keranjang_anyam", keranjang, (0, 0, kz),
              0.285 + kz * 0.22, 0.035, KAYU_MUDA)
    for i in range(5):
        a = i * 1.26
        ikan(keranjang, (0.13 * math.cos(a), 0.13 * math.sin(a), 0.42),
             math.degrees(a) + 90, 0.85, material=IKAN_SEGAR)
    aset["keranjang"] = keranjang
    kayu = G.empty("HE5_kayu_bakar", dapur, (-7.05, -35.28, LANTAI_Z))
    for i in range(9):
        kx = -0.20 + (i % 3) * 0.20
        kz = 0.08 + (i // 3) * 0.15
        G.cyl("HE5_kayu_batang", kayu, (kx, 0, kz), 0.06, 0.80, KAYU,
              rot=(0, math.radians(90), 0))
    aset["kayu_bakar"] = kayu
    # ember + gayung sudut dapur
    ember = G.empty("HE5_ember_dapur", dapur, (-7.25, -31.15, LANTAI_Z))
    G.cone("HE5_ember_badan", ember, (0, 0, 0.17), 0.16, 0.21, 0.34, BESI)
    G.cyl("HE5_ember_air", ember, (0, 0, 0.32), 0.19, 0.02,
          M("HE5_AirEmber", (0.35, 0.55, 0.70), 0.12, emit=0.10))
    # kipas + capit (root bergerak)
    kipas = G.empty("HE5_kipas", None, (-5.6, -33.8, 0.9))
    daun_k = G.box("HE5_kipas_daun", kipas, (0, 0, 0.16),
                   (0.34, 0.03, 0.30), BAMBU)
    G.outline_of(daun_k, kipas, 1.03)
    for i in range(4):
        G.box("HE5_kipas_garis", kipas, (-0.12 + i * 0.08, -0.02, 0.16),
              (0.035, 0.015, 0.28), KAYU_MUDA)
    G.cyl("HE5_kipas_gagang", kipas, (0, 0, -0.06), 0.022, 0.16, KAYU)
    ke_col(kipas); aset["kipas"] = kipas
    capit = G.empty("HE5_capit_bambu", None, (-5.7, -34.0, 1.25))
    tube("HE5_capit_bilah", capit, (0, 0.30, 0), (-0.05, -0.30, 0),
         0.016, BAMBU)
    tube("HE5_capit_bilah", capit, (0, 0.30, 0), (0.05, -0.30, 0),
         0.016, BAMBU)
    ke_col(capit); aset["capit"] = capit
    ke_col(dapur); aset["dapur"] = dapur

    # ============ RUANG DEPAN: tempat belajar ============
    belajar = G.empty("HE5_ruang_belajar", None, (0, 0, 0))
    tikar = G.box("HE5_tikar_belajar", belajar, (-4.55, -33.15, LANTAI_Z + 0.018),
                  (1.70, 2.70, 0.035), TIKAR)
    G.outline_of(tikar, belajar, 1.02)
    for i in range(5):
        G.box("HE5_tikar_garis", belajar, (-4.55, -34.25 + i * 0.55, LANTAI_Z + 0.04),
              (1.68, 0.09, 0.012), TIKAR_GARIS)
    for i, (bx, by, mat) in enumerate(((-4.90, -33.95, BUKU1),
                                       (-4.25, -32.60, BUKU2),
                                       (-4.85, -32.35, BUKU2),
                                       (-4.20, -34.05, BUKU1))):
        buku = G.box("HE5_buku", belajar, (bx, by, LANTAI_Z + 0.06),
                     (0.34, 0.46, 0.045), mat,
                     rot=(0, 0, math.radians(12 * (i % 2) - 6)))
        G.outline_of(buku, belajar, 1.04)
        G.box("HE5_buku_kertas", belajar, (bx, by, LANTAI_Z + 0.085),
              (0.30, 0.42, 0.012), KERTAS,
              rot=(0, 0, math.radians(12 * (i % 2) - 6)))
    # papan tulis menempel partisi (menghadap timur/ruang depan)
    papan = G.empty("HE5_papan_tulis", belajar, (-5.82, -34.55, LANTAI_Z))
    papan_b = G.box("HE5_papan_badan", papan, (0, 0, 1.12),
                    (0.06, 1.25, 0.90), PAPAN)
    G.outline_of(papan_b, papan, 1.03)
    for dz in (-0.48, 0.48):
        G.box("HE5_papan_bingkai", papan, (0.02, 0, 1.12 + dz),
              (0.08, 1.33, 0.08), KAYU)
    for dy in (-0.65, 0.65):
        G.box("HE5_papan_bingkai", papan, (0.02, dy, 1.12),
              (0.08, 0.08, 1.02), KAYU)
    for i in range(3):
        G.box("HE5_kapur_garis", papan, (0.045, -0.18 + i * 0.06, 1.36 - i * 0.24),
              (0.015, 0.62 - i * 0.12, 0.04), KAPUR)
    G.box("HE5_papan_rak_kapur", papan, (0.09, 0, 0.60), (0.14, 1.1, 0.04), KAYU_MUDA)
    # lampu gantung ruang depan
    lampu2 = G.empty("HE5_lampu_ruang_depan", belajar, (-4.55, -33.15, 0))
    tube("HE5_lampu2_tali", lampu2, (0, 0, 2.65), (0, 0, 2.28), 0.012, ARANG)
    G.cone("HE5_lampu2_kap", lampu2, (0, 0, 2.21), 0.21, 0.07, 0.15, RADIO)
    G.sphere("HE5_lampu2_bola", lampu2, (0, 0, 2.10), (0.075,) * 3, LAMPU, 12)
    aset["lampu_ruang_depan"] = lampu2
    ke_col(belajar); aset["belajar"] = belajar

    # ============ ASAP LUAR + JEJAK BASAH ============
    asap_luar = asap_kolom(None, (RX - 1.35, RY - 1.45, 4.74), 2.4, 1.25,
                           n=13, r0=0.17, r1=0.48)
    ke_col(asap_luar); aset["asap_luar"] = asap_luar
    # jejak basah besar terbaca: pintu belakang -> sepanjang dapur -> tungku
    jejak = G.empty("HE5_jejak_basah_dapur", None, (0, 0, 0))
    jalur = ((-7.35, -31.15), (-7.25, -31.85), (-7.15, -32.55),
             (-7.05, -33.25), (-6.95, -33.90))
    for i, (jx, jy) in enumerate(jalur):
        E4.jejak(jejak, (jx + (0.14 if i % 2 else -0.14), jy, LANTAI_Z + 0.006),
                 182, 0.48, BASAH, tepi=False)
    ke_col(jejak); aset["jejak_basah"] = jejak

    print("ASET_EP5_DIBANGUN", sorted(aset.keys()))
    return aset

if __name__ == "__main__":
    build()
