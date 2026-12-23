#!/usr/bin/env python3
"""Builder aset tetap Episode 2 horor Desa Sei Rotan (21 Des 2026).
'Mukena Putih Melayang di Pohon Mangga Bu Lastri'
Geografi dunia tetap: rumah Bu Lastri = rumah_02 (7,5,-22),
jendela kamar dinding barat (5,99,-22,95,1,25); pohon dunia
pohon_01_island (4,42,-24,65) di halaman barat-daya rumah itu
dijadikan pohon mangga Bu Lastri (buah ditambahkan, pohon asli
tidak diganti). Aset: mangga di pohon + mangga jatuh, mukena
putih tergantung di dahan + lonceng kecil + tali ke jendela,
mukena basah menetes + genangan, kelelawar, keranjang mangga,
jejak kaki basah. Koleksi Aset_Horor_Ep2, root HE2_*.
Idempoten, TIDAK menyimpan blend (pemanggil memutuskan gabung
permanen agar tidak bentrok pekerja lain di file dunia bersama).

KOREKSI MANGGA (pengguna, 21 Des 2026 07:24 WIB, still 10):
ujung tangkai tiap mangga WAJIB menempel persis di ranting
(tidak melayang, tidak menembus) dan outline hitam buah WAJIB
ikut bergoyang bersama buahnya. Mekanisme: tiap mangga tajuk
punya pivot HE2_mangga_pivot_NN tepat di titik permukaan
ranting pohon_01_island (material AM_Batang, diukur BVH
21 Des: jarak tangkai-ranting sebelum 0,043-0,872 m, sesudah
~0); tangkai + buah anak pivot itu, jadi goyang = rotasi pivot
dan ujung tangkai tetap menempel di ranting. Outline
HE2_mangga_NN_garis di-parent langsung ke mesh buah (lokasi
0, skala relatif 1,05), jadi gerak apa pun pada buah/pivot
selalu diikuti outline persis sama, tidak tertinggal.
"""
import math, os, sys, random
import bpy
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
DESA = os.path.dirname(BASE)
sys.path.insert(0, DESA)
import gaya_asalmula as G

scene = bpy.context.scene
col = bpy.data.collections.get("Aset_Horor_Ep2") or \
    bpy.data.collections.new("Aset_Horor_Ep2")
if col.name not in [c.name for c in scene.collection.children]:
    scene.collection.children.link(col)

def ke_col(root):
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    return root

def M(nama, warna, rough=0.85, emit=0.0):
    m = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    m.use_nodes = True
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Base Color"].default_value = (*G.C(warna), 1)
    bs.inputs["Roughness"].default_value = rough
    if emit:
        bs.inputs["Emission Color"].default_value = (*G.C(warna), 1)
        bs.inputs["Emission Strength"].default_value = emit
    return m

PUTIH = M("HE2_MukenaPutih", (0.96, 0.94, 0.89), 0.8, emit=0.13)
PUTIH2 = M("HE2_MukenaBayang", (0.82, 0.80, 0.74), 0.9)
BASAH_M = M("HE2_MukenaBasah", (0.88, 0.92, 0.96), 0.35, emit=0.10)
RENTA = M("HE2_RendaMukena", (0.98, 0.90, 0.72), 0.8, emit=0.08)
GELAP = M("HE2_LubangWajah", (0.05, 0.05, 0.08), 0.95)
# outline mukena: hull hitam polos backface-culling (Fresnel dunia
# jadi pita hitam lebar di kain besar); garis tipis geometris
GARIS = bpy.data.materials.get("HE2_GarisHitam") or \
    bpy.data.materials.new("HE2_GarisHitam")
GARIS.use_nodes = True
_nt = GARIS.node_tree; _nt.nodes.clear()
_out = _nt.nodes.new("ShaderNodeOutputMaterial")
_geo = _nt.nodes.new("ShaderNodeNewGeometry")
_mix = _nt.nodes.new("ShaderNodeMixShader")
_tr = _nt.nodes.new("ShaderNodeBsdfTransparent")
_bl = _nt.nodes.new("ShaderNodeEmission")
_bl.inputs[0].default_value = (0.01, 0.01, 0.01, 1)
_nt.links.new(_geo.outputs["Backfacing"], _mix.inputs[0])
_nt.links.new(_bl.outputs[0], _mix.inputs[1])
_nt.links.new(_tr.outputs[0], _mix.inputs[2])
_nt.links.new(_mix.outputs[0], _out.inputs[0])
EMAS = M("HE2_LoncengEmas", (0.95, 0.72, 0.22), 0.35, emit=0.18)
TALI = M("HE2_Tali", (0.62, 0.45, 0.24), 0.85)
MANGGA = [M("HE2_ManggaMatang", (0.98, 0.62, 0.16), 0.55, emit=0.05),
          M("HE2_ManggaKuning", (0.99, 0.82, 0.25), 0.55, emit=0.05),
          M("HE2_ManggaHijau", (0.45, 0.72, 0.28), 0.6)]
TANGKAI = M("HE2_Tangkai", (0.35, 0.42, 0.20), 0.9)
BAMBU = M("HE2_BambuKeranjang", (0.72, 0.55, 0.30), 0.9)
BAMBU2 = M("HE2_BambuGelap", (0.52, 0.38, 0.20), 0.9)
KELELAWAR = M("HE2_Kelelawar", (0.23, 0.19, 0.26), 0.9)
SAYAP = M("HE2_SayapKelelawar", (0.34, 0.27, 0.38), 0.85)
AIR = M("HE2_AirTetes", (0.55, 0.75, 0.95), 0.1, emit=0.25)
JEJAK = M("HE2_JejakBasah", (0.22, 0.28, 0.38), 0.1, emit=0.16)

POHON = (4.42, -24.65)
JENDELA = (5.99, -22.95, 1.30)
MUKENA_POS = (2.78, -24.05, 2.62)   # titik gantung di dahan barat

def tube(nama, parent, a, b, r, material):
    a, b = Vector(a), Vector(b); d = b - a
    o = G.cyl(nama, parent, (a + b) / 2, r, d.length, material)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(
        d.normalized())
    return o

# Koreksi pengguna 21 Des 2026 07:26 WIB: kain/mukena tergantung
# bagian bawahnya LENTUR bergoyang lembut halus tertiup angin dan
# saat diam jatuh wajar TIDAK mekar/mengembang seperti lonceng.
# Bentuk dasar: profil kain jatuh lurus lalu menyempit ke hem
# (radius hem 0,238 < bahu 0,298; lebar bawah +-0,48 m, dulu
# ujung = +-1,07 m mekar). Lentur via shape key gelombang: simpangan
# tumbuh ke bawah (w=u^1,6) dan fase hem tertinggal 1,9 rad dari
# atasnya, digerakkan goyang_mukena() (smootherstep gust, bukan
# rotasi kaku satu benda). Outline kain/renda salinan mesh yang sama
# + shape key sama, jadi garis hitam ikut bergerak persis.
_PROFIL_KAIN = ((-0.34, 0.245), (-0.52, 0.295), (-0.72, 0.298),
                (-0.94, 0.285), (-1.16, 0.268), (-1.33, 0.252),
                (-1.46, 0.238))  # (z, radius) bahu->hem menyempit

def _u_kain(z):
    return max(0.0, min(1.0, (-0.34 - z) / 1.12))

def _shape_key_angin(obj, sudut):
    """Shape key gelombang angin untuk mesh kain/renda/outline."""
    basis = obj.shape_key_add(name="Basis")
    kunci = {n: obj.shape_key_add(name=n) for n in
             ("angin_x_a", "angin_x_b", "angin_y_a", "angin_y_b",
              "kibas_bawah")}
    for kb in kunci.values():
        kb.slider_min, kb.slider_max = -1.3, 1.3
    for i, v in enumerate(basis.data):
        x, y, z = v.co
        u = _u_kain(z); w = u ** 1.6; amp = 0.16 * w
        kunci["angin_x_a"].data[i].co = (
            x + amp * math.cos(1.9 * u), y, z)
        kunci["angin_x_b"].data[i].co = (
            x - amp * math.sin(1.9 * u), y, z)
        kunci["angin_y_a"].data[i].co = (
            x, y + amp * math.cos(1.9 * u), z)
        kunci["angin_y_b"].data[i].co = (
            x, y - amp * math.sin(1.9 * u), z)
        a = sudut[i] if i < len(sudut) else 0.0
        dr = 0.020 * u * u * math.cos(4 * a)
        kunci["kibas_bawah"].data[i].co = (
            x + dr * math.cos(a), y + dr * math.sin(a) * 0.84,
            z + 0.045 * u * u * math.sin(4 * a))
    return obj

def _lathe_kain(nama, parent, cincin, material, gelombang_hem=0.0):
    """Mesh putar profil kain: lipatan vertikal halus (radius
    berundulasi 6 lipatan, sedikit memilin ke bawah), hem
    bergelombang lembut. cincin = [(z, radius), ...] atas->bawah."""
    seg = 36
    verts, sudut, faces = [], [], []
    for j, (z, rad) in enumerate(cincin):
        u = _u_kain(z)
        for i in range(seg):
            a = i * math.tau / seg
            rr = rad * (1 + 0.045 * math.cos(6 * a + 0.6 * u))
            zz = z + gelombang_hem * (u ** 3) * math.sin(5 * a)
            verts.append((rr * math.cos(a), 0.84 * rr * math.sin(a),
                          zz))
            sudut.append(a)
    for j in range(len(cincin) - 1):
        for i in range(seg):
            i2 = (i + 1) % seg
            faces.append((j * seg + i, (j + 1) * seg + i,
                          (j + 1) * seg + i2, j * seg + i2))
    # tutup bawah cekung ke dalam (hem tidak bolong tembus pandang)
    pusat = len(verts)
    verts.append((0, 0, cincin[-1][0] + 0.07)); sudut.append(0.0)
    j = len(cincin) - 1
    for i in range(seg):
        faces.append((j * seg + i, pusat, j * seg + (i + 1) % seg))
    me = bpy.data.meshes.new(nama + "_mesh")
    me.from_pydata(verts, [], faces); me.update()
    for p in me.polygons:
        p.use_smooth = True
    if material:
        me.materials.append(material)
    o = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return _shape_key_angin(o, sudut)

def _outline_kain(src, parent):
    """Outline hitam kain: salinan mesh+shape key sama, digeser
    radial keluar dari sumbu kain (z tetap) agar ikut lentur persis
    tanpa tertinggal dan tanpa memanjang ke bawah."""
    o = src.copy(); o.data = src.data.copy()
    o.name = src.name + "_garis"
    bpy.context.collection.objects.link(o)
    o.parent = parent
    for kb in o.data.shape_keys.key_blocks:
        for v in kb.data:
            v.co.x *= 1.035; v.co.y *= 1.035
    o.data.materials.clear(); o.data.materials.append(GARIS)
    o.data.flip_normals()
    return o

def goyang_mukena(root, t, kekuatan=1.0):
    """Gerak angin mukena tergantung pada waktu t (detik).
    kekuatan=0 -> diam jatuh wajar tidak mekar. Atas (kubah/tali)
    hampir diam, bawah lentur bergoyang lembut dengan fase
    tertinggal dari atasnya (gelombang 1,9 rad), hembusan naik-turun
    smootherstep, kibas hem kecil. Pakai ini di produksi, JANGAN
    rotasi root besar (itu kaku satu benda keras)."""
    def smootherstep(x):
        x = max(0.0, min(1.0, x))
        return x * x * x * (x * (x * 6 - 15) + 10)
    hembus = 0.55 + 0.45 * smootherstep(
        0.5 + 0.5 * math.sin(math.tau * t / 5.7 - 1.2))
    g = kekuatan * hembus
    fase = math.tau * t / 2.6
    fase_y = math.tau * t / 3.1 + 1.1
    nilai = {"angin_x_a": g * math.sin(fase),
             "angin_x_b": g * math.cos(fase),
             "angin_y_a": 0.45 * g * math.sin(fase_y),
             "angin_y_b": 0.45 * g * math.cos(fase_y),
             "kibas_bawah": 0.7 * g * math.sin(fase * 1.7 + 0.5)}
    for o in [root] + list(root.children_recursive):
        sk = o.data.shape_keys if o.type == 'MESH' else None
        if sk:
            for n, v in nilai.items():
                if n in sk.key_blocks:
                    sk.key_blocks[n].value = v
    yaw = math.radians(root.get("yaw_dasar_deg", -55))
    root.rotation_euler = (
        math.radians(2.2) * g * math.sin(fase - 0.4),
        math.radians(1.6) * g * math.sin(fase_y - 0.3), yaw)

def buat_mukena(nama, material, material2, basah=False):
    """Mukena tergantung: pivot di titik gantung, kain jatuh wajar
    menyempit ke bawah (tidak mekar), lentur via goyang_mukena().
    Menghadap -Y (pemanggil memutar root, simpan yaw_dasar_deg)."""
    r = G.empty(nama, None, MUKENA_POS)
    r["yaw_dasar_deg"] = -55
    # tali gantung dari dahan ke puncak mukena
    tube(nama + "_tali_gantung", r, (0, 0, 0.34), (0, 0, 0.02),
         0.016, TALI)
    # kubah kepala mukena + outline hitam
    kubah = G.sphere(nama + "_kubah", r, (0, 0, -0.20),
                     (0.27, 0.26, 0.30), material, 24)
    garis_kubah = G.outline_of(kubah, r, 1.02)
    garis_kubah.data.materials.clear()
    garis_kubah.data.materials.append(GARIS)
    # lubang wajah gelap di depan kubah
    G.sphere(nama + "_lubang_wajah", r, (0, -0.20, -0.22),
             (0.145, 0.10, 0.19), GELAP, 20)
    # renda keliling lubang wajah
    for i in range(12):
        a = i * math.tau / 12
        G.sphere(nama + "_renda_wajah", r,
                 (0.16 * math.cos(a), -0.235, -0.22 + 0.205 * math.sin(a)),
                 (0.020,) * 3, RENTA, 8)
    # badan kain jatuh lurus menyempit (bukan kerucut mekar),
    # lipatan dari undulasi profil, outline ikut shape key persis
    kain = _lathe_kain(nama + "_kain", r, _PROFIL_KAIN, material,
                       gelombang_hem=0.028)
    _outline_kain(kain, r)
    # renda hem: pita tipis mengikuti hem, lentur bersama kain
    renda = _lathe_kain(nama + "_renda_bawah", r,
                        ((-1.435, 0.246), (-1.505, 0.236)), RENTA,
                        gelombang_hem=0.028)
    _outline_kain(renda, r)
    if basah:
        # versi pagi mengikuti bentuk dasar sama; tetes dari hem
        # sempit + genangan di tanah
        for i, (dx, dz) in enumerate(((-0.16, -1.72), (0.03, -1.95),
                                      (0.18, -1.66), (-0.05, -2.20))):
            G.cone(nama + "_tetes", r, (dx, -0.08, dz), 0.030, 0.004,
                   0.11, AIR, rot=(math.pi, 0, 0))
        genangan = G.sphere(nama + "_genangan", r, (0, -0.05, -2.60),
                            (0.42, 0.34, 0.018), AIR, 20)
    ke_col(r)
    return r

# Titik tempel ujung tangkai di permukaan ranting pohon_01_island
# (centroid muka AM_Batang sisi bawah/samping dahan, diukur dari
# kerja_ep2.blend 21 Des 2026; buah tergantung 0,30 m di bawah
# titik ini + 0,07 m ke luar tajuk, jarak pusat buah ke daun
# >= 0,130 m dan antar-buah >= 0,48 m). Jangan digeser manual:
# titik ini yang membuat tangkai menempel, bukan melayang.
MANGGA_TITIK_RANTING = [
    (5.043, -23.328, 2.896), (2.613, -24.906, 3.270),
    (5.109, -26.384, 2.569), (4.743, -23.150, 3.560),
    (3.204, -25.207, 3.222), (5.164, -23.938, 2.805),
    (5.883, -24.040, 3.199), (3.175, -25.088, 2.450),
    (3.306, -24.702, 3.412), (3.430, -23.630, 3.212),
    (5.744, -23.535, 2.973), (3.119, -24.802, 2.885),
    (5.217, -23.576, 3.337), (4.584, -23.302, 2.887),
    (6.905, -25.704, 3.409), (4.987, -26.802, 2.799),
    (2.637, -25.795, 2.803), (2.525, -23.367, 3.325),
    (3.286, -26.461, 2.655), (5.811, -26.223, 2.672),
    (5.948, -24.307, 2.707),
]

def outline_buah(buah, grow=1.05):
    """Outline hitam anak langsung mesh buah: lokasi 0, skala
    relatif grow. Buah bergerak/bergoyang/dipindah -> outline
    ikut persis sama (aturan pengguna 21 Des 07:24 WIB)."""
    o = G.outline_of(buah, buah, grow)
    o.location = (0, 0, 0)
    o.rotation_euler = (0, 0, 0)
    o.scale = (grow, grow, grow)
    return o

def build():
    # kumpulkan root dulu: menghapus anak di tengah iterasi membuat
    # referensi objek berikutnya basi (ReferenceError)
    roots = [o for o in bpy.data.objects
             if o.parent is None and o.name.startswith("HE2_")]
    for o in roots:
        for x in [o] + list(o.children_recursive):
            try:
                bpy.data.objects.remove(x, do_unlink=True)
            except ReferenceError:
                pass
    aset = {}
    rng = random.Random(21)

    # --- mangga di pohon dunia pohon_01_island (pohon mangga Lastri) ---
    # Pivot per buah tepat di permukaan ranting; goyang = rotasi
    # pivot (ujung tangkai tetap menempel), outline anak buah.
    r = G.empty("HE2_mangga_pohon", None, (0, 0, 0))
    for i, titik in enumerate(MANGGA_TITIK_RANTING):
        pivot = G.empty(f"HE2_mangga_pivot_{i:02d}", r, titik)
        keluar = Vector((titik[0] - POHON[0], titik[1] - POHON[1], 0))
        keluar.normalize()
        pusat = keluar * 0.07 + Vector((0, 0, -0.30))  # lokal pivot
        tube(f"HE2_tangkai_mangga_{i:02d}", pivot, (0, 0, 0),
             pusat + Vector((0, 0, 0.112)), 0.016, TANGKAI)
        m = G.sphere(f"HE2_mangga_{i:02d}", pivot, pusat,
                     (0.092, 0.085, 0.118), MANGGA[i % 3], 16)
        outline_buah(m, 1.05)
    # mangga jatuh di tanah bawah pohon (tanpa tangkai melayang;
    # outline anak buah agar ikut saat diambil anak)
    for i, (x, y) in enumerate(((2.95, -23.15), (3.45, -22.75),
                                (2.60, -25.95))):
        m = G.sphere(f"HE2_mangga_jatuh_{i:02d}", r, (x, y, 0.105),
                     (0.115, 0.105, 0.13), MANGGA[i % 3], 16)
        m.rotation_euler = (math.radians(70), 0, math.radians(30 * i))
        outline_buah(m, 1.05)
    ke_col(r); aset["mangga"] = r

    # --- mukena kering + mukena basah (bergantian tampil) ---
    aset["mukena"] = buat_mukena("HE2_mukena", PUTIH, PUTIH2)
    aset["mukena"].rotation_euler = (0, 0, math.radians(-55))
    aset["mukena_basah"] = buat_mukena("HE2_mukena_basah", BASAH_M,
                                       BASAH_M, basah=True)
    aset["mukena_basah"].rotation_euler = (0, 0, math.radians(-55))

    # --- lonceng kecil di dahan dekat mukena + tali ke jendela ---
    r = G.empty("HE2_lonceng_tali", None, (0, 0, 0))
    lx, ly, lz = 2.32, -23.58, 2.38
    tube("HE2_tali_lonceng", r, (lx, ly, lz + 0.42), (lx, ly, lz + 0.10),
         0.014, TALI)
    lonceng = G.cone("HE2_lonceng", r, (lx, ly, lz - 0.02), 0.115, 0.045,
                     0.20, EMAS)
    G.outline_of(lonceng, r, 1.05)
    G.sphere("HE2_bandul_lonceng", r, (lx, ly, lz - 0.16),
             (0.040,) * 3, EMAS, 12)
    G.cyl("HE2_bibir_lonceng", r, (lx, ly, lz - 0.12), 0.118, 0.028, EMAS)
    # tali panjang: lonceng -> dahan -> jendela kamar Bu Lastri
    pts = [(lx, ly, lz + 0.10), (3.30, -23.42, 2.78), (4.05, -23.30, 2.72),
           (4.95, -23.12, 2.05), (5.70, -22.98, 1.45), JENDELA]
    G.curve("HE2_tali_ke_jendela", r, [Vector(p) for p in pts], 0.018,
            TALI)
    ke_col(r); aset["lonceng"] = r

    # --- kelelawar (3) ---
    aset["kelelawar"] = []
    for i in range(3):
        r = G.empty(f"HE2_kelelawar_{i+1}", None, (3.0, -25.5, 3.0))
        badan = G.sphere("HE2_kelelawar_badan", r, (0, 0, 0),
                         (0.11, 0.16, 0.11), KELELAWAR, 16)
        G.outline_of(badan, r, 1.05)
        G.sphere("HE2_kelelawar_kepala", r, (0, -0.17, 0.05),
                 (0.095, 0.09, 0.09), KELELAWAR, 16)
        for sx in (-1, 1):
            G.cone("HE2_kelelawar_telinga", r, (0.06 * sx, -0.15, 0.16),
                   0.035, 0.004, 0.11, KELELAWAR)
            G.sphere("HE2_kelelawar_mata", r, (0.045 * sx, -0.245, 0.07),
                     (0.018,) * 3, M("HE2_MataKelelawar",
                                     (0.95, 0.30, 0.22), 0.3, emit=0.8), 8)
            # sayap membran lebar, ujung bergerigi dua ruas
            sayap = G.sphere("HE2_kelelawar_sayap", r,
                             (0.42 * sx, 0.02, 0.06), (0.40, 0.17, 0.022),
                             SAYAP, 16)
            sayap.rotation_euler = (0, math.radians(-24 * sx),
                                    math.radians(14 * sx))
            ujung = G.sphere("HE2_kelelawar_sayap_ujung", r,
                             (0.78 * sx, 0.10, 0.20), (0.24, 0.12, 0.018),
                             SAYAP, 14)
            ujung.rotation_euler = (0, math.radians(-38 * sx),
                                    math.radians(28 * sx))
            tube("HE2_kelelawar_lengan", r, (0.08 * sx, -0.05, 0.05),
                 (0.72 * sx, 0.06, 0.22), 0.022, KELELAWAR)
        G.cone("HE2_kelelawar_hidung", r, (0, -0.27, 0.02), 0.035, 0.012,
               0.08, SAYAP, rot=(math.radians(95), 0, 0))
        ke_col(r); aset["kelelawar"].append(r)

    # --- keranjang mangga di bawah pohon ---
    r = G.empty("HE2_keranjang_mangga", None, (3.15, -22.55, 0))
    badan = G.cone("HE2_keranjang_badan", r, (0, 0, 0.24), 0.27, 0.37,
                   0.48, BAMBU)
    G.outline_of(badan, r, 1.03)
    for i, (z, rad) in enumerate(((0.08, 0.295), (0.24, 0.325),
                                  (0.40, 0.355), (0.48, 0.375))):
        G.cyl("HE2_anyaman_keranjang", r, (0, 0, z), rad, 0.035,
              BAMBU2 if i % 2 else BAMBU)
    for i in range(10):  # bilah tegak anyaman
        a = i * math.tau / 10
        tube("HE2_bilah_keranjang", r,
             (0.28 * math.cos(a), 0.28 * math.sin(a), 0.02),
             (0.37 * math.cos(a), 0.37 * math.sin(a), 0.48),
             0.016, BAMBU2)
    # gagang melengkung
    pts = [(-0.36, 0, 0.46), (-0.30, 0, 0.78), (0, 0, 0.92),
           (0.30, 0, 0.78), (0.36, 0, 0.46)]
    G.curve("HE2_gagang_keranjang", r, [Vector(p) for p in pts], 0.028,
            BAMBU2)
    # mangga penuh di dalam keranjang
    for i, (dx, dy, dz) in enumerate(((0, 0, 0.52), (-0.17, 0.08, 0.50),
                                      (0.17, 0.07, 0.50), (-0.09, -0.15, 0.51),
                                      (0.12, -0.14, 0.51), (0.02, 0.02, 0.64))):
        m = G.sphere(f"HE2_mangga_keranjang_{i:02d}", r, (dx, dy, dz),
                     (0.115, 0.105, 0.135), MANGGA[i % 3], 16)
        outline_buah(m, 1.05)  # ikut buah saat diambil dari keranjang
    ke_col(r); aset["keranjang"] = r

    # --- jejak kaki basah dari bawah pohon ke jalan barat ---
    r = G.empty("HE2_jejak_basah", None, (0, 0, 0))
    for i in range(8):
        x = 2.85 - i * 0.55
        y = -23.55 - i * 0.16 + (0.15 if i % 2 else -0.15)
        arah = math.radians(195)
        t = G.sphere("HE2_jejak_telapak", r, (x, y, 0.016),
                     (0.19, 0.082, 0.016), JEJAK, 16)
        t.rotation_euler = (0, 0, arah)
        G.sphere("HE2_jejak_tumit", r, (x + 0.16, y - 0.04, 0.016),
                 (0.072, 0.065, 0.016), JEJAK, 12)
        for dy in (-0.055, 0.0, 0.055):
            G.sphere("HE2_jejak_jari", r, (x - 0.18, y + dy + 0.05, 0.016),
                     (0.042, 0.034, 0.015), JEJAK, 10)
    ke_col(r); aset["jejak"] = r

    print("ASET_EP2_DIBANGUN", sorted(aset.keys()))
    return aset

if __name__ == "__main__":
    build()
