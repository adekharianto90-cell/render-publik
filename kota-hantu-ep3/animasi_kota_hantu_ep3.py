#!/usr/bin/env python3
"""Still Episode 3 Kota Hantu 'Ambulans yang Menjemput Jam 12' (26 Des 2026).
Adaptasi still_kota_hantu_ep2.py: casting Darto+Bima dari kh_ep1_slim.blend,
interior RS Claude (rumah_sakit_claude.py), Lastri Claude
(perawat_lastri_claude.py) transparan hantu alpha 0,30 (pengguna
26 Des 19:15), ambulans Claude ambulans_claude.py (kode Claude,
pengguna 26 Des 19:15) menggantikan ambulans KH_ lama, eksterior/
warung KH_ Episode 1-2. Baru di ep3 hanya papan manifest (pola papan
pasien Ep2) + lampu jalan menyala berurutan. 12 still vertikal 720x1280, render InstaBox.
Render sebagian: -- 01 04 ; AUDIT=1 menjalankan audit anti-tembus per shot.
"""
import math, os, sys, random
import bpy
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
for p in (BASE, os.path.join(BASE, ".."),
          os.path.join(BASE, "..", "..", "kota-hantu-ep2"),
          os.path.join(BASE, "..", "kota-hantu-ep2"),
          os.path.join(BASE, "..", "..", "kota-hantu-ep1-produksi"),
          os.path.join(BASE, "..", "kota-hantu-ep1-produksi"),
          os.path.expanduser("~/workspace/desa-tetap"),
          os.path.expanduser("~/workspace/audit-anti-tembus")):
    if os.path.isdir(p):
        sys.path.insert(0, os.path.abspath(p))
import gaya_asalmula as G

OUT = os.environ.get("OUTDIR", os.path.join(BASE, "stills"))
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = int(os.environ.get("SAMPLES", "16"))
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.04
scene.cycles.use_light_tree = False
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.view_settings.view_transform = 'Standard'
random.seed(12)

AKTOR = {"AM_darto", "AM_anak_bima"}
lindung = set()
for o in bpy.data.objects:
    if o.parent is None and o.name in AKTOR:
        lindung.add(o.name)
        lindung.update(c.name for c in o.children_recursive)
for o in bpy.data.objects:
    if o.name not in lindung:
        o.hide_render = True

def ambil(nama):
    o = bpy.data.objects.get("AM_" + nama)
    assert o, nama
    return o
darto = ambil("darto"); bima = ambil("anak_bima")
for o in (darto, bima):
    for x in [o] + list(o.children_recursive):
        if not x.name.startswith("wajah_"):
            x.hide_render = False

# ---------- patenkan interior rumah sakit Claude ----------
import rumah_sakit_claude as RS  # bangun() jalan saat import
RS_ROOT = bpy.data.objects["RS_ROOT"]

# Outline tipis interior RS (perbaikan ronde 2, pengguna 26 Des 18:27):
# shell garis tepi standar desa (G.outline_of, ramp tipis) pada perabot/
# pintu/kursi roda/ranjang interior, bentuk aset terpaten tidak diubah.
# Dinding/lantai/plafon/teks/lampu/kaca dilewati (bidang besar/label).
def outline_interior():
    lewati = ("Lantai", "Dinding", "Plafon", "Teks", "Lampu", "Kaca",
              "Jendela", "Noda", "Cahaya", "World")
    n = 0
    for o in list(RS_ROOT.children_recursive):
        if o.type != 'MESH' or any(k in o.name for k in lewati):
            continue
        if max(o.dimensions) > 3.6 or max(o.dimensions) < 0.04:
            continue
        if o.data.shape_keys:  # tirai: shell tidak ikut shape key
            continue
        shell = G.outline_of(o, o.parent, grow=1.018)
        shell.name = o.name + "_garis"
        n += 1
    print("OUTLINE_INTERIOR", n, flush=True)
outline_interior()

# lampu panggil: nyalakan berurutan (shot 5/11 diatur per shot)
def set_lampu_panggil(kuat_list):
    for i, k in enumerate(kuat_list, 1):
        m = bpy.data.materials.get("RS_Mat_Lampu_%02d" % i)
        if not m:
            continue
        b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
        b.inputs["Emission Strength"].default_value = k

# ---------- dunia malam (sama Episode 1) ----------
w = scene.world; w.use_nodes = True
def dunia(atas, bawah, kuat=1.0):
    w.node_tree.nodes.clear()
    tc = w.node_tree.nodes.new('ShaderNodeTexCoord')
    sep = w.node_tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = w.node_tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (*bawah, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (*atas, 1)
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[1].default_value = kuat
    out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
    for a, b in ((tc.outputs["Normal"], sep.inputs[0]),
                 (sep.outputs["Z"], ramp.inputs[0]),
                 (ramp.outputs[0], bg.inputs[0]),
                 (bg.outputs[0], out.inputs[0])):
        w.node_tree.links.new(a, b)
dunia((0.008, 0.018, 0.07), (0.05, 0.07, 0.14), 1.35)

ld = bpy.data.lights.new("KH_bulan", 'SUN')
ld.energy = 0.95; ld.color = (0.5, 0.65, 1.0); ld.angle = 0.4
bulan = bpy.data.objects.new("KH_bulan", ld)
bulan.rotation_euler = Vector((0.5, -0.4, -0.75)).normalized(
    ).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(bulan)

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    d = bpy.data.lights.new(nama, 'POINT')
    d.energy = energi; d.color = warna; d.shadow_soft_size = 0.35
    o = bpy.data.objects.new(nama, d); o.location = loc
    scene.collection.objects.link(o); return o
isi = cahaya("KH_isi", (0, -6, 4), 30, (0.55, 0.68, 1.0))

def emisi(nama, warna, kuat):
    m = G.mat(nama, warna, 0.5)
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Emission Color"].default_value = (*warna, 1)
    bs.inputs["Emission Strength"].default_value = kuat
    return m
def tembus(nama, warna, alpha, emisi_kuat=0.0):
    m = G.mat(nama, warna, 0.6)
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Alpha"].default_value = alpha
    if emisi_kuat:
        bs.inputs["Emission Color"].default_value = (*warna, 1)
        bs.inputs["Emission Strength"].default_value = emisi_kuat
    m.surface_render_method = 'DITHERED'
    return m

M = {
 "aspal": G.mat("KH_aspal", (0.10, 0.10, 0.12), 0.95),
 "trotoar": G.mat("KH_trotoar", (0.32, 0.31, 0.30), 0.95),
 "tanah": G.mat("KH_tanah", (0.13, 0.16, 0.12), 1.0),
 "marka": emisi("KH_marka", (0.75, 0.62, 0.18), 0.12),
 "dinding2": G.mat_noise("KH_plester", (0.55, 0.50, 0.42),
                         (0.38, 0.36, 0.32), 2.5),
 "dinding3": G.mat_noise("KH_beton", (0.40, 0.42, 0.44),
                         (0.26, 0.30, 0.28), 2.0),
 "atap": G.mat("KH_atap", (0.30, 0.13, 0.10), 0.9),
 "kayu": G.mat("KH_kayu", (0.36, 0.24, 0.14), 0.9),
 "papan": G.mat("KH_papan", (0.45, 0.33, 0.20), 0.95),
 "besi": G.mat("KH_besi", (0.22, 0.23, 0.25), 0.55),
 "karat": G.mat_noise("KH_karat", (0.45, 0.25, 0.13), (0.28, 0.16, 0.10), 4),
 "kaca": G.mat("KH_kaca", (0.08, 0.13, 0.18), 0.25),
 "jendela_nyala": emisi("KH_jendela_nyala", (1.0, 0.72, 0.32), 3.2),
 "lampu_nyala": emisi("KH_lampu_nyala", (1.0, 0.80, 0.45), 6.0),
 "lampu_mati": G.mat("KH_lampu_mati", (0.16, 0.17, 0.19), 0.6),
 "putih": G.mat("KH_putih", (0.88, 0.87, 0.82), 0.8),
 "merah": G.mat("KH_merah", (0.62, 0.12, 0.10), 0.7),
 "hijau": G.mat("KH_hijau", (0.14, 0.34, 0.20), 0.8),
 "hitam": G.mat("KH_hitam", (0.05, 0.05, 0.06), 0.8),
 "bulan": emisi("KH_bulan_purnama", (0.92, 0.95, 1.0), 2.4),
 "hantu": tembus("KH_hantu", (0.72, 0.85, 1.0), 0.34, 0.55),
 "kabut": tembus("KH_kabut", (0.62, 0.72, 0.88), 0.006, 0.05),
 "teks_warung": emisi("KH_teks_warung", (0.82, 0.72, 0.50), 0.30),
 "berkas": tembus("KH_berkas_senter", (1.0, 0.82, 0.45), 0.10, 0.35),
 "tirai_tembus": tembus("KH_tirai_tembus", (0.44, 0.55, 0.54), 0.55, 0.05),
 "seragam": G.mat("KH_seragam_perawat", (0.90, 0.90, 0.86), 0.85),
 "kulit_hantu": emisi("KH_kulit_hantu", (0.88, 0.92, 0.95), 0.35),
 "emas_tua": G.mat("KH_kunci", (0.62, 0.44, 0.16), 0.45),
 "kertas": G.mat("KH_kertas", (0.84, 0.78, 0.62), 0.9),
 "label_kunci": emisi("KH_label_kunci", (0.88, 0.82, 0.66), 0.22),
 "tinta": G.mat("KH_tinta", (0.10, 0.09, 0.10), 0.9),
 "merah_teks": emisi("KH_merah_teks", (0.85, 0.10, 0.08), 0.35),
 "basah": emisi("KH_jejak_basah", (0.16, 0.22, 0.28), 0.25),
 "selimut_bump": G.mat("KH_selimut2", (0.44, 0.55, 0.54), 0.95),
 "tetes": emisi("KH_tetes_infus", (0.75, 0.90, 0.95), 0.8),
 "rotator_hijau": emisi("KH_rotator_hijau", (0.03, 0.85, 0.20), 2.2),
 "rotator_merah": emisi("KH_rotator_merah", (0.88, 0.04, 0.04), 2.2),
}

grup = {}
def grup_baru(nama):
    r = G.empty("KH_" + nama, None, (0, 0, 0))
    grup[nama] = r
    return r
GRUP_AKTIF = set()
def tampil_grup(nama_aktif):
    GRUP_AKTIF.clear(); GRUP_AKTIF.update(nama_aktif)
    for nama, r in grup.items():
        for x in [r] + list(r.children_recursive):
            x.hide_render = nama not in nama_aktif

def box(parent, loc, scale, mat, rot=(0, 0, 0)):
    return G.box("KH_b", parent, loc, tuple(v * 2 for v in scale), mat, rot)
def cyl(parent, loc, r, d, mat, rot=(0, 0, 0), scale=(1, 1, 1)):
    return G.cyl("KH_c", parent, loc, r, d, mat, rot, scale)
def sph(parent, loc, scale, mat):
    return G.sphere("KH_s", parent, loc, scale, mat, 20)
def teks(parent, isi_teks, loc, ukuran, mat, rot=(math.radians(90), 0, 0),
         align='CENTER', extrude=0.012):
    cu = bpy.data.curves.new("KH_teks", 'FONT')
    cu.body = isi_teks; cu.size = ukuran; cu.align_x = align
    cu.align_y = 'CENTER'; cu.extrude = extrude
    o = bpy.data.objects.new("KH_teks", cu)
    o.location = loc; o.rotation_euler = rot
    scene.collection.objects.link(o)
    if mat:
        cu.materials.append(mat)
    if parent:
        o.parent = parent
    return o

def taruh(root, x, y, rotdeg, z=None):
    if z is None:  # permukaan: aspal .03, halaman .06, tanah -.01, lantai 0
        if y < -8.3:
            z = 0.055
        elif y < -7.0:
            z = 0.108
        elif y < -4.2 and abs(x) < 7.5:
            z = 0.085
        elif y < -1.0 and x > 5.5:
            z = 0.015
        elif y < -4.0:
            z = 0.015
        else:
            z = 0.02
    root.location = (x, y, z)
    root.rotation_euler = (0, 0, math.radians(rotdeg))
def tampil_karakter(darto_on=True, bima_on=True):
    for root, on in ((darto, darto_on), (bima, bima_on)):
        for x in [root] + list(root.children_recursive):
            if not x.name.startswith("wajah_"):
                x.hide_render = not on

cam = bpy.data.objects.new("KH_Kamera", bpy.data.cameras.new("KH_Kamera"))
scene.collection.objects.link(cam); scene.camera = cam
def bidik(pos, target, lens=32, energi=30):
    cam.location = pos; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(pos)).to_track_quat(
        "-Z", "Y").to_euler()
    isi.location = (pos[0] * 0.5 + target[0] * 0.5,
                    pos[1] * 0.5 + target[1] * 0.5,
                    max(pos[2], target[2]) + 1.6)
    isi.data.energy = energi

# ---------- eksterior: jalan hitam, fasad RS, warung gelap, ambulans ----------
AMB_STATE = {}
def eksterior(r, jendela_nyala=True, ambulans_nyala=False, episode=False,
              pintu_buka=False, lampu_jalan=(), amb_pos=(7.2, -7.0),
              amb_rot=0):
    ax, ay = amb_pos
    ca, sa = math.cos(math.radians(amb_rot)), math.sin(math.radians(amb_rot))
    def amb_xy(dx, dy):
        return (ax + dx * ca - dy * sa, ay + dx * sa + dy * ca)
    box(r, (0, -14, -0.06), (40, 16, 0.05), M["tanah"]).name = "KH_tanah_dasar"
    box(r, (0, -11.5, 0.0), (26, 3.2, 0.03), M["aspal"]).name = "KH_aspal_jalan"
    for i in range(-24, 25, 4):
        box(r, (i, -11.5, 0.032), (0.85, 0.09, 0.004), M["marka"])
    box(r, (0, -7.6, 0.035), (26, 0.7, 0.05), M["trotoar"]).name = "KH_trotoar_jalan"
    box(r, (0, -5.6, 0.02), (7.5, 1.4, 0.04), M["trotoar"]).name = "KH_halaman_rs"
    # fasad di atas dinding depan interior (y=-4): lantai 2 + atap
    box(r, (2.5, -1.0, 4.9), (8.2, 3.2, 1.7), M["dinding2"])
    box(r, (2.5, -1.0, 6.85), (8.6, 3.6, 0.25), M["atap"])
    box(r, (0, -4.35, 3.05), (2.6, 0.18, 0.42), M["hijau"])    # papan nama
    teks(r, "RUMAH SAKIT", (0, -4.56, 3.05), 0.52, M["putih"])
    if episode:  # EPISODE 3 di badan ambulans, bukan papan RS
        pass
    box(r, (0, -4.9, 2.62), (1.7, 0.85, 0.07), M["atap"])      # kanopi pintu
    for sx in (-1.55, 1.55):
        cyl(r, (sx, -5.6, 1.3), 0.06, 2.6, M["besi"])
    # jendela fasad: satu menyala (bangsal), sisanya gelap
    for i, wx in enumerate((-4.4, -3.0, 3.0, 4.4)):
        box(r, (wx, -4.12, 1.8), (0.5, 0.05, 0.75),
            M["jendela_nyala"] if (jendela_nyala and wx == 4.4) else M["kaca"])
        box(r, (wx, -4.14, 1.8), (0.55, 0.03, 0.06), M["kayu"])
    for wx in (-3.6, -1.2, 1.2, 3.6, 6.0, 8.4):
        box(r, (wx, -4.24, 5.0), (0.5, 0.05, 0.7),
            M["jendela_nyala"] if (jendela_nyala and wx == 6.0) else M["kaca"])
    if jendela_nyala:
        c = cahaya("KH_jendela_rs", (4.4, -5.2, 1.9), 60); c.parent = r
    # warung gelap seberang jalan (kiri)
    box(r, (-8.5, -16.5, 1.5), (2.6, 1.8, 1.5), M["kayu"])
    box(r, (-8.5, -16.5, 3.25), (3.0, 2.2, 0.18), M["atap"])
    box(r, (-8.5, -14.65, 1.15), (2.2, 0.06, 0.85), M["kaca"])
    box(r, (-8.5, -14.68, 2.55), (1.05, 0.04, 0.34), M["kayu"])
    teks(r, "WARUNG", (-8.5, -14.60, 2.55), 0.38, M["teks_warung"],
         rot=(math.radians(90), 0, math.radians(180)))
    box(r, (-8.5, -14.2, 0.55), (2.3, 0.35, 0.08), M["papan"])
    # gedung kota gelap latar
    for gx, gh in ((-18, 11), (-14, 8), (14, 13), (18, 9)):
        box(r, (gx, -19, gh / 2), (2.6, 2.6, gh / 2), M["dinding3"])
    # tiang lampu tepi jalan (mati, kecuali yang menyala berurutan Ep3)
    for i, lx in enumerate((-9, -3, 3, 9)):
        cyl(r, (lx, -8.6, 2.1), 0.07, 4.2, M["besi"])
        sph(r, (lx, -8.6, 4.3), (0.2, 0.2, 0.15),
            M["lampu_nyala"] if i in lampu_jalan else M["lampu_mati"])
        if i in lampu_jalan:
            c = cahaya("KH_lampu_jalan_%d" % i, (lx, -8.6, 4.0), 70)
            c.parent = r
    # ambulans Claude (ambulans_claude.py, paten 26 Des 19:15):
    # satu aset global, keadaan per shot dicatat di sini dan diterapkan
    # render2() sebelum audit/render (posisi/rotasi/pintu/lampu/rotator)
    AMB_STATE[r.name] = dict(nyala=ambulans_nyala, episode=episode,
                             pintu=pintu_buka, pos=amb_pos, rot=amb_rot)
    for _ in range(0):
        o = sph(r, (random.uniform(-14, 14), random.uniform(-16, -6),
                    random.uniform(3.0, 4.0)),
                (random.uniform(1.8, 3.2), random.uniform(1.2, 2.2), 0.12),
                M["kabut"])
        o.visible_shadow = False
    sph(r, (-13, -30, 17), (2.6, 2.6, 2.6), M["bulan"])
    return None

def kunci_besar(r, loc, skala=1.0, label=True):
    root = G.empty("KH_kunci", r, loc)
    root.scale = (skala, skala, skala)
    cyl(root, (0, 0, 0.34), 0.16, 0.045, M["emas_tua"],
        rot=(math.radians(90), 0, 0))
    cyl(root, (0, 0, 0.34), 0.09, 0.055, M["hitam"],
        rot=(math.radians(90), 0, 0))
    box(root, (0, 0, 0.02), (0.035, 0.025, 0.20), M["emas_tua"])
    box(root, (0.09, 0, -0.10), (0.06, 0.025, 0.035), M["emas_tua"])
    box(root, (0.09, 0, -0.20), (0.06, 0.025, 0.035), M["emas_tua"])
    if label:
        box(root, (-0.52, -0.01, 0.30), (0.39, 0.012, 0.21), M["label_kunci"])
        teks(root, "RS — RUANG\nOBAT", (-0.52, -0.035, 0.30), 0.105, M["tinta"],
             extrude=0.002)
    return root

def arah_hadap(deg):
    a = math.radians(deg)
    return Vector((math.sin(a), -math.cos(a), 0))
def tangan_pos(root, sisi="kanan"):
    bpy.context.view_layer.update()
    d = G._parts(root)
    # tangan = mesh anak siku sisi itu
    siku = d["siku_" + sisi]
    for c in siku.children:
        if c.name.startswith("tangan"):
            return c.matrix_world.translation.copy()
    return siku.matrix_world.translation.copy()
def pose_pegang(root, expr="kaget", angkat=-68):
    """Lengan kanan ke depan memegang senter/kunci, kiri alami."""
    G.gerak_diam_hidup(root, 0.4, expr=expr); d = G._parts(root)
    d["lengan_kanan"].rotation_euler = (math.radians(angkat),
                                        math.radians(-8), math.radians(-6))
    if "siku_kanan" in d:
        d["siku_kanan"].rotation_euler = (math.radians(-22), 0, 0)
def pose_nampan(root, expr="kaget"):
    """Dua lengan ke depan menopang nampan."""
    G.gerak_diam_hidup(root, 0.4, expr=expr); d = G._parts(root)
    d["lengan_kanan"].rotation_euler = (math.radians(-62),
                                        math.radians(-20), math.radians(-8))
    d["lengan_kiri"].rotation_euler = (math.radians(-62),
                                       math.radians(20), math.radians(8))
    for k in ("siku_kanan", "siku_kiri"):
        if k in d:
            d[k].rotation_euler = (math.radians(-28), 0, 0)
def senter_genggam(r, root, deg):
    """Senter tergenggam tangan kanan: badan tabung menembus bola tangan
    (kontak genggaman), kepala reflektor + lensa menyala di depan,
    berkas menyorot arah hadap/jalan karakter."""
    f = arah_hadap(deg); hp = tangan_pos(root, "kanan")
    g = G.empty("KH_senter_genggam", r, tuple(hp + f * 0.05))
    g.rotation_euler = (0, 0, math.radians(deg))
    cyl(g, (0, 0.02, 0), 0.058, 0.30, M["merah"],
        rot=(math.radians(90), 0, 0)).name = "KH_senter_badan"
    cyl(g, (0, 0.10, 0), 0.064, 0.07, M["hitam"],
        rot=(math.radians(90), 0, 0)).name = "KH_senter_cincin"
    cyl(g, (0, -0.19, 0), 0.088, 0.10, M["besi"],
        rot=(math.radians(90), 0, 0)).name = "KH_senter_reflektor"
    sph(g, (0, -0.25, 0), (0.072, 0.028, 0.072),
        M["lampu_nyala"]).name = "KH_senter_lensa"
    berkas = G.cone("KH_berkas", g, (0, -1.05, -0.10), 0.05, 0.42, 1.6,
                    M["berkas"], rot=(math.radians(96), 0, 0))
    berkas.visible_shadow = False
    c = cahaya("KH_senter", tuple(hp + f * 0.7 + Vector((0, 0, -0.05))), 80)
    c.parent = r
    return g
def nampan_genggam(r, root, deg, label="KAMAR 12"):
    """Nampan ditopang dua tangan (kontak di bawah tepi nampan),
    botol berlabel muat di labelnya."""
    f = arah_hadap(deg)
    hk = tangan_pos(root, "kanan"); hl = tangan_pos(root, "kiri")
    tengah = (hk + hl) / 2 + f * 0.16
    tengah.z = max(hk.z, hl.z) + 0.045
    g = G.empty("KH_nampan_genggam", r, tuple(tengah))
    g.rotation_euler = (0, 0, math.radians(deg))
    box(g, (0, 0, 0), (0.31, 0.23, 0.022), M["besi"])
    box(g, (0, -0.23, 0.035), (0.31, 0.015, 0.035), M["besi"])
    box(g, (0, 0.23, 0.035), (0.31, 0.015, 0.035), M["besi"])
    cyl(g, (0, 0, 0.17), 0.06, 0.28, M["merah"])
    cyl(g, (0, 0, 0.33), 0.035, 0.05, M["putih"])
    box(g, (0, -0.062, 0.17), (0.085, 0.008, 0.10), M["putih"])
    teks(g, "KAMAR\n12", (0, -0.075, 0.17), 0.052, M["tinta"],
         extrude=0.0015)
    return g
def lampu_plafon(r, loc, energi=26):
    box(r, loc, (0.42, 0.16, 0.035), M["besi"])
    box(r, (loc[0], loc[1], loc[2] - 0.045), (0.38, 0.13, 0.02),
        M["lampu_nyala"])
    c = cahaya("KH_plafon", (loc[0], loc[1], loc[2] - 0.35), energi)
    c.parent = r

PILIH = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def render(nama):
    if PILIH and nama[5:7] not in PILIH and nama[:-4] not in PILIH:
        return
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(OUT, nama)
    bpy.ops.render.render(write_still=True)
    print("STILL", nama, flush=True)

# ================= EP3: manifest, Lastri, kursi roda, audit =================
import perawat_lastri_claude as PLC
las = PLC.bangun()
las.scale = (1.02, 1.02, 1.02)
def tampil_lastri(on):
    for x in [las] + list(las.children_recursive):
        x.hide_render = not on
tampil_lastri(False)

kursi = bpy.data.objects["RS_KursiRoda_Rangka"]
def taruh_kursi(x, y, deg, z=0):
    kursi.location = (x, y, z)
    kursi.rotation_euler = (0, 0, math.radians(deg))
def kursi_default():
    taruh_kursi(-5.02, -1.6, 0)
def selimut_kursi(r, x, y, z=0.66):
    """Lekuk selimut di jok kursi roda: pasien tak terlihat duduk."""
    o = sph(r, (x, y, z), (0.20, 0.23, 0.19), M["selimut_bump"])
    o.name = "KH_selimut_kursi"
    return o

def manifest(r, loc, deg, skala=1.0, coret=False, belakang=False):
    """Papan DAFTAR JEMPUT (pola papan pasien Ep2): 44-47 TERANTAR
    dicoret, KAMAR 12 merah belum dicoret. Teks muat di papan."""
    g = G.empty("KH_manifest", r, loc)
    g.rotation_euler = (0, 0, math.radians(deg))
    g.scale = (skala, skala, skala)
    box(g, (0, 0, 0), (0.42, 0.02, 0.40), M["kayu"]).name = "KH_manifest_papan"
    box(g, (0, -0.022, 0), (0.38, 0.008, 0.36), M["kertas"]).name = "KH_manifest_kertas"
    if belakang:
        teks(g, "ALAMAT\nTERAKHIR", (0, -0.04, 0.24), 0.10, M["tinta"],
             extrude=0.002)
        teks(g, "STASIUN", (0, -0.04, -0.06), 0.15, M["merah_teks"],
             extrude=0.002)
        teks(g, "12.00", (0, -0.04, -0.27), 0.15, M["merah_teks"],
             extrude=0.002)
        return g
    teks(g, "DAFTAR JEMPUT", (0, -0.04, 0.30), 0.095, M["tinta"],
         extrude=0.002)
    for i, no in enumerate((44, 45, 46, 47)):
        z = 0.16 - i * 0.105
        teks(g, "%d. TERANTAR" % no, (0, -0.04, z), 0.085, M["tinta"],
             extrude=0.002)
        box(g, (0, -0.045, z), (0.30, 0.006, 0.012), M["merah"],
            rot=(0, math.radians(5), 0))
    teks(g, "KAMAR 12", (0, -0.04, -0.25), 0.12, M["merah_teks"],
         extrude=0.002)
    if coret:
        box(g, (0, -0.05, -0.25), (0.32, 0.008, 0.02), M["merah"],
            rot=(0, math.radians(-7), 0))
    return g

def pegang_manifest(r, root, deg, skala=1.0, coret=False, belakang=False):
    pose_nampan(root, "kaget")
    hk = tangan_pos(root, "kanan"); hl = tangan_pos(root, "kiri")
    tengah = (hk + hl) / 2 + arah_hadap(deg) * 0.28
    tengah.z = max(hk.z, hl.z) - 0.10 * skala
    return manifest(r, tuple(tengah), deg, skala, coret, belakang)

def toleh_kepala(root, deg):
    """Kepala menoleh ke kamera/lawan bicara, badan tetap arah logika."""
    d = G._parts(root)
    d["kepala"].rotation_euler = (0, 0, math.radians(deg))
def pose_senter(root, deg):
    G.gerak_diam_hidup(root, 0.4, expr="kaget")
    d = G._parts(root)
    d["lengan_kanan"].rotation_euler = (math.radians(-68), math.radians(-8),
                                        math.radians(-6))
    if "siku_kanan" in d:
        d["siku_kanan"].rotation_euler = (math.radians(-22), 0, 0)


# ---------- Lastri transparan hantu (pengguna 26 Des 19:15) ----------
# Alpha sekitar 30% karena dia hantu; emission dinaikkan supaya wajah/
# topi palang merah/seragam tosca/celemek tetap terbaca di alpha 0,30.
# Nampan yang dipegang tetap padat (materialnya diklon sebelum hantu).
ALPHA_LASTRI = float(os.environ.get("ALPHA_LASTRI", "0.30"))
def lastri_hantu(alpha=ALPHA_LASTRI):
    for o in bpy.data.collections["LASTRI_NAMPAN"].objects:
        if o.type != 'MESH':
            continue
        for i, m in enumerate(o.data.materials):
            if m and not m.name.endswith("_padat"):
                o.data.materials[i] = m.copy()
                o.data.materials[i].name = m.name + "_padat"
    for m in list(bpy.data.materials):
        if not m.name.startswith("LASTRI_mat_") or m.name.endswith("_padat"):
            continue
        nt = m.node_tree
        out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
        lama = out.inputs["Surface"].links[0].from_socket
        for n in nt.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                n.inputs["Emission Strength"].default_value *= 2.4
        trans = nt.nodes.new("ShaderNodeBsdfTransparent")
        campur = nt.nodes.new("ShaderNodeMixShader")
        campur.inputs["Fac"].default_value = alpha
        nt.links.new(trans.outputs[0], campur.inputs[1])
        nt.links.new(lama, campur.inputs[2])
        nt.links.new(campur.outputs[0], out.inputs["Surface"])
        m.surface_render_method = 'DITHERED'
    for o in las.children_recursive:
        if o.type == 'MESH' and "nampan" not in o.name.lower():
            o.visible_shadow = False  # hantu tidak membuang bayangan padat
    print("LASTRI_HANTU alpha=%.2f" % alpha, flush=True)
lastri_hantu()

# ---------- ambulans Claude terpaten (pengguna 26 Des 19:15) ----------
import ambulans_claude as AMB
amb_root = AMB.buat_ambulans()
# EPISODE 3 di sisi kiri badan (shot 1), muat di panel atas RUMAH SAKIT
amb_episode = AMB.teks("Teks_Episode3", "EPISODE 3", (-1.35, 0.908, 2.16),
                       (-1, 0, 0), (0, 1, 0), 1.50, 0.17,
                       emisi("KH_episode3_teks", (0.85, 0.10, 0.08), 0.5),
                       amb_root)
def terapkan_ambulans():
    st = None
    for g in GRUP_AKTIF:
        st = AMB_STATE.get("KH_" + g, st)
    tampil = st is not None
    for x in [amb_root] + list(amb_root.children_recursive):
        x.hide_render = not tampil
    if not tampil:
        return
    ax, ay = st["pos"]
    # ban tepat menyentuh permukaan: jalan aspal 0,03, halaman 0,055
    amb_root.location = (ax, ay, 0.03 if ay < -8.3 else 0.055)
    # depan Claude +X; rot lama 0 = menghadap jalan (-Y)
    amb_root.rotation_euler = (0, 0, math.radians(st["rot"] - 90))
    AMB.buka_pintu(1.0 if st["pintu"] else 0.0)
    AMB.nyalakan_lampu(malam=st["nyala"])
    AMB.kedip_rotator(3)  # fase hijau menyala, merah mati (anti-fase)
    if not st["nyala"]:
        for nm in ("Hijau", "Merah"):
            AMB._kunci_emisi(bpy.data.materials["AMB_M_rot_" + nm], 0.05, None)
            for suf in ("Rot_Cahaya_", "Rot_Berkas_%s_0", "Rot_Berkas_%s_1"):
                bpy.data.objects[(suf % nm) if "%s" in suf else suf + nm].data.energy = 0.0
    amb_episode.hide_render = not st["episode"]

AUDIT = bool(os.environ.get("AUDIT"))
def render2(nama, karakter):
    terapkan_ambulans()
    if AUDIT and (not PILIH or nama[5:7] in PILIH):
        import audit_kota_hantu as AKH
        AKH.audit_shot_kh(karakter, kamera=cam, label=nama)
    render(nama)

D, B, L = "AM_darto", "AM_anak_bima", "LASTRI_rig"

# ================= SHOT 1 hook: ambulans menyala, pintu terbuka =================
r = grup_baru("s01")
eksterior(r, jendela_nyala=False, ambulans_nyala=True, episode=True,
          pintu_buka=True)
tampil_grup({"s01"}); tampil_karakter(); tampil_lastri(False); kursi_default()
set_lampu_panggil([0.05] * 5)
taruh(darto, 5.6, -10.8, 45); G.gerak_menunjuk(darto, 0.3, expr="kaget")
toleh_kepala(darto, -20)
taruh(bima, 6.6, -11.7, 35); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
bidik((13.2, -15.2, 3.1), (5.9, -8.1, 1.15), lens=27, energi=40)
render2("shot-01.png", [D, B])

# ================= SHOT 2 pintu belakang, senter tergenggam =================
r = grup_baru("s02")
eksterior(r, jendela_nyala=False, ambulans_nyala=True, pintu_buka=True)
tampil_grup({"s02"}); tampil_karakter(); tampil_lastri(False); kursi_default()
taruh(darto, 8.6, -3.1, -42); pose_senter(darto, -42); toleh_kepala(darto, 38)
senter_genggam(r, darto, -42)
taruh(bima, 9.3, -2.55, -50); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
toleh_kepala(bima, 45)
bidik((13.4, -8.2, 2.7), (8.6, -3.8, 1.05), lens=27, energi=40)
render2("shot-02.png", [D, B])

# ================= SHOT 3 close-up manifest =================
r = grup_baru("s03")
eksterior(r, jendela_nyala=False, ambulans_nyala=True, pintu_buka=True)
tampil_grup({"s03"}); tampil_karakter(); tampil_lastri(False); kursi_default()
taruh(darto, 4.35, -5.7, -14); pegang_manifest(r, darto, -14, skala=1.1)
taruh(bima, 5.5, -5.35, -38); G.gerak_menunjuk(bima, 0.3, expr="kaget")
bidik((4.7, -9.5, 1.75), (4.75, -5.7, 0.95), lens=28, energi=45)
render2("shot-03.png", [D, B])

# ================= SHOT 4 dialog samping ambulans =================
r = grup_baru("s04")
eksterior(r, jendela_nyala=False, ambulans_nyala=True, pintu_buka=True)
tampil_grup({"s04"}); tampil_karakter(); tampil_lastri(False); kursi_default()
taruh(darto, 4.35, -6.85, 82); G.gerak_bicara(darto, 0.4, amp=0.6)
toleh_kepala(darto, -40)
taruh(bima, 5.65, -6.85, -82); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
toleh_kepala(bima, 40)
bidik((5.0, -11.4, 1.85), (5.0, -6.85, 1.0), lens=30, energi=45)
render2("shot-04.png", [D, B])

# ================= SHOT 5 koridor, lampu ke pasien =================
r = grup_baru("s05")
# jejak roda basah realistis: dua jalur gelap mengkilap beralur ban
# (strip memanjang + palang tread miring), memudar menjauh ke bangsal
for sx in (-0.31, 0.31):
    jalur = box(r, (sx, 11.8, 0.0015), (0.08, 1.9, 0.0015), M["basah"])
    jalur.name = "KH_jejak_basah_jalur"
    for i in range(20):
        y = 10.05 + i * 0.19
        palang = box(r, (sx, y, 0.0034), (0.06, 0.032, 0.0014),
                     M["basah"], rot=(0, 0, math.radians(24)))
        palang.name = "KH_jejak_basah_tread"
lampu_plafon(r, (0, 9.5, 3.16), energi=18)
tampil_grup({"s05"}); tampil_karakter(); tampil_lastri(False); kursi_default()
set_lampu_panggil([0.1, 0.1, 3.4, 0.1, 3.8])
taruh(darto, -0.55, 9.3, 172); pose_senter(darto, 172)
senter_genggam(r, darto, 172)
taruh(bima, 0.55, 8.75, 188); pegang_manifest(r, bima, 188, skala=0.8)
bidik((0, 14.9, 1.8), (0, 7.8, 1.2), lens=30, energi=18)
render2("shot-05.png", [D, B])

# ================= SHOT 6 bangsal: Lastri mengantar pulang =================
r = grup_baru("s06")
sph(r, (3.6, 14.75, 0.635), (0.34, 0.55, 0.055),
    M["selimut_bump"]).name = "KH_selimut_kamar12"
lampu_plafon(r, (3.4, 14.7, 3.16), energi=20)
tampil_grup({"s06"}); tampil_karakter(); kursi_default()
set_lampu_panggil([0.15] * 5)
tirai = bpy.data.objects["RS_Bangsal_Tirai_3"]
if tirai.data.shape_keys and "Buka" in tirai.data.shape_keys.key_blocks:
    tirai.data.shape_keys.key_blocks["Buka"].value = 0.85
tampil_lastri(True)
las.location = (3.0, 14.9, 0.0)
las.rotation_euler = (0, 0, math.radians(-150))
PLC.pose_santai(toleh=10); PLC.pose_mulut(0.0); PLC.pose_kedip(0.0)
taruh(darto, 4.7, 13.9, -150); G.gerak_diam_hidup(darto, 0.4, expr="kaget")
taruh(bima, 5.6, 12.35, -165); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
bidik((1.7, 15.6, 2.1), (4.3, 13.9, 0.75), lens=20, energi=24)
render2("shot-06.png", [D, B, L])
if tirai.data.shape_keys and "Buka" in tirai.data.shape_keys.key_blocks:
    tirai.data.shape_keys.key_blocks["Buka"].value = 0.0

# ================= SHOT 7 papan pasien sudah dicoret =================
r = grup_baru("s07")
box(r, (1.63, 10.0, 1.65), (0.015, 0.62, 0.48), M["putih"])
teks(r, "DAFTAR PASIEN", (1.66, 10.0, 2.02), 0.115, M["tinta"],
     rot=(math.radians(90), 0, math.radians(90)))
baris = "\n".join("%d. EVAKUASI  --------" % i for i in range(41, 48))
teks(r, baris, (1.66, 10.0, 1.68), 0.078, M["tinta"],
     rot=(math.radians(90), 0, math.radians(90)))
teks(r, "KAMAR 12 — SUDAH\nDIJEMPUT", (1.66, 10.0, 1.28), 0.105,
     M["merah_teks"], rot=(math.radians(90), 0, math.radians(90)))
box(r, (1.68, 10.0, 1.28), (0.012, 0.44, 0.02), M["merah"],
    rot=(math.radians(7), 0, 0))  # coretan merah nama terakhir
box(r, (1.62, 11.05, 1.75), (0.03, 0.30, 0.40), M["kayu"])
box(r, (1.65, 11.05, 1.75), (0.012, 0.25, 0.34), M["kertas"])
sph(r, (1.68, 11.05, 1.88), (0.02, 0.11, 0.13), M["putih"])
box(r, (1.68, 11.05, 1.62), (0.02, 0.16, 0.16), M["putih"])
box(r, (1.68, 11.05, 2.02), (0.02, 0.13, 0.05), M["putih"])
tampil_grup({"s07"}); tampil_karakter(); tampil_lastri(False); kursi_default()
taruh(darto, 3.05, 8.85, 155); G.gerak_bicara(darto, 0.4, amp=0.6)
toleh_kepala(darto, -38)
taruh(bima, 3.25, 11.15, 38); pegang_manifest(r, bima, 38, skala=0.85)
toleh_kepala(bima, -42)
bidik((7.6, 9.1, 1.95), (2.8, 10.1, 1.3), lens=24, energi=18)
render2("shot-07.png", [D, B])

# ================= SHOT 8 kursi roda jalan sendiri di koridor =================
r = grup_baru("s08")
lampu_plafon(r, (0, 9.5, 3.16), energi=18)
tampil_grup({"s08"}); tampil_karakter()
set_lampu_panggil([0.1, 0.1, 0.1, 2.8, 3.6])  # padam di belakang mereka
taruh_kursi(0, 10.6, 180); selimut_kursi(r, 0, 10.44)
tampil_lastri(True)
las.location = (-0.95, 10.7, 0.0)
las.rotation_euler = (0, 0, math.radians(8))
PLC.pose_melangkah(fase=0.25, nampan=False, toleh=-12)
PLC.pose_mulut(0.0); PLC.pose_kedip(0.0)
taruh(darto, 0.85, 12.6, -6); pose_senter(darto, -6)
senter_genggam(r, darto, -6)
taruh(bima, -0.75, 12.9, 6); pegang_manifest(r, bima, 6, skala=0.8)
bidik((0.4, 5.4, 1.75), (0, 11.0, 1.0), lens=28, energi=18)
render2("shot-08.png", [D, B, L])

# ================= SHOT 9 keluar lobi sebelum jam 1 =================
r = grup_baru("s09")
eksterior(r, jendela_nyala=True, ambulans_nyala=True, pintu_buka=True)
for nama, sudut in (("RS_Lobi_PintuKaca_Kiri", 55),
                    ("RS_Lobi_PintuKaca_Kanan", -55)):
    bpy.data.objects[nama].rotation_euler.z = math.radians(sudut)
lampu_plafon(r, (-1.9, -1.4, 3.16), energi=26)
lampu_plafon(r, (1.8, -1.6, 3.16), energi=20)
tampil_grup({"s09"}); tampil_karakter()
taruh_kursi(-0.55, -5.35, 180, z=0.06); selimut_kursi(r, -0.55, -5.51, z=0.72)
tampil_lastri(True)
las.location = (0.45, -5.3, 0.06)
las.rotation_euler = (0, 0, math.radians(6))
PLC.pose_melangkah(fase=0.3, nampan=False, toleh=10)
PLC.pose_mulut(0.0); PLC.pose_kedip(0.0)
taruh(darto, -1.65, -4.75, 42); pose_senter(darto, 42); toleh_kepala(darto, -28)
senter_genggam(r, darto, 42)
taruh(bima, 1.4, -4.85, -12); pegang_manifest(r, bima, -12, skala=0.85)
bidik((0.2, -11.9, 2.3), (0, -5.1, 1.3), lens=28, energi=35)
render2("shot-09.png", [D, B, L])
for nama in ("RS_Lobi_PintuKaca_Kiri", "RS_Lobi_PintuKaca_Kanan"):
    bpy.data.objects[nama].rotation_euler.z = 0

# ================= SHOT 10 kursi roda di pintu ambulans =================
r = grup_baru("s10")
eksterior(r, jendela_nyala=False, ambulans_nyala=True, pintu_buka=True)
tampil_grup({"s10"}); tampil_karakter()
taruh_kursi(7.95, -3.55, 180); selimut_kursi(r, 7.95, -3.71)
tampil_lastri(True)
las.location = (6.6, -3.05, -0.01)
las.rotation_euler = (0, 0, math.radians(158))
PLC.pose_santai(toleh=-14); PLC.pose_mulut(0.0); PLC.pose_kedip(0.0)
taruh(darto, 9.2, -4.6, -158); G.gerak_menunjuk(darto, 0.3, expr="kaget")
taruh(bima, 10.0, -5.5, -135); pegang_manifest(r, bima, -135, skala=0.9)
bidik((12.4, 0.8, 2.5), (8.4, -4.4, 1.0), lens=20, energi=40)
render2("shot-10.png", [D, B, L])

# ================= SHOT 11 coret manifest, tutup pintu =================
r = grup_baru("s11")
eksterior(r, jendela_nyala=False, ambulans_nyala=True, pintu_buka=True)
tampil_grup({"s11"}); tampil_karakter(); kursi_default()
tampil_lastri(True)
las.location = (6.55, -3.0, -0.01)
las.rotation_euler = (0, 0, math.radians(165))
PLC.pose_santai(toleh=12); PLC.pose_mulut(0.0); PLC.pose_kedip(0.0)
taruh(darto, 8.85, -4.55, 155); pose_pegang(darto, "kaget", angkat=-70)
taruh(bima, 10.15, -5.5, -148)
pegang_manifest(r, bima, -148, skala=1.05, coret=True)
bidik((12.6, 0.6, 2.5), (8.3, -4.4, 1.05), lens=19, energi=40)
render2("shot-11.png", [D, B, L])

# ================= SHOT 12 twist: pergi, lampu jalan, STASIUN =================
r = grup_baru("s12")
eksterior(r, jendela_nyala=False, ambulans_nyala=True, pintu_buka=False,
          lampu_jalan=(0, 1, 2), amb_pos=(1.5, -11.5), amb_rot=-90)
tampil_grup({"s12"}); tampil_karakter(); tampil_lastri(False); kursi_default()
taruh(darto, 2.75, -13.7, -70, z=0.055); G.gerak_menunjuk(darto, 0.3, expr="kaget")
taruh(bima, 2.8, -14.45, -55, z=0.045)
pegang_manifest(r, bima, -55, skala=1.45, belakang=True)
bidik((-5.0, -17.8, 3.0), (2.5, -11.9, 1.1), lens=25, energi=40)
render2("shot-12.png", [D, B])



# ================= ENGINE ANIMASI EP3: 12 shot, 24fps =================
# Bagian atas file ini = still_kota_hantu_ep3.py ronde 3 disetujui
# pengguna (ambulans Claude, Lastri alpha 0,30, EPISODE 3 badan
# ambulans); mode contoh/full/qa/audit membuat render() still
# terlewati. Gerak cekatan pose-to-pose transisi halus 0,45 dtk,
# dialog mulut bergerak berhadapan, narasi mulut tertutup, rotator
# hijau-merah berkedip bergantian anti-fase (kedip_rotator Claude,
# periode 6 frame/fase) memantul, senter tergenggam mengikuti tangan
# berkas searah jalan, roda kursi roda/ambulans berputar pada poros
# searah gerak (jarak/jari-jari), posisi kontinu dalam shot, hard cut
# antar-shot, semua elemen hidup bergerak. Durasi dari timeline.json
# (produksi/ atau folder episode, env TIMELINE_JSON) bila ada;
# default naskah [8,10,9,10,10,11,10,11,11,9,7,4]=110 dtk.
# Mode: -- contoh | full [awal akhir] | qa <detik...> | audit
# Env: FRAMES_OUT, RES_X/RES_Y, SAMPLES, THREADS, BOUNCES, LIGHT_TREE.
# Restart-safe: frame yang sudah ada di FRAMES_OUT dilewati.
import time as _time, json as _json
FPS = 24
DURASI = [8, 10, 9, 10, 10, 11, 10, 11, 11, 9, 7, 4]
DIALOG_ENV = {}
_kandidat_timeline = [os.path.join(BASE, "timeline.json")]
if os.path.basename(BASE) == "produksi":
    _kandidat_timeline.append(os.path.join(BASE, "..", "timeline.json"))
if os.environ.get("TIMELINE_JSON"):
    _kandidat_timeline.insert(0, os.environ["TIMELINE_JSON"])
for _cand in _kandidat_timeline:
    if os.path.isfile(_cand):
        _tl = _json.load(open(_cand))
        if _tl.get("durasi") and len(_tl["durasi"]) == 12:
            DURASI = [float(x) for x in _tl["durasi"]]
        elif _tl.get("shots") and len(_tl["shots"]) == 12:
            DURASI = [float(x["dur"]) for x in _tl["shots"]]
            DURASI[11] += max(0.0, float(_tl.get("total_dur", 0))
                               - sum(DURASI))
        DIALOG_ENV = _tl.get("dialog", {}) or {}
        print("TIMELINE", _cand, DURASI, flush=True)
        break
MULAI = [sum(DURASI[:i]) for i in range(12)]
TOTAL_FRAME = int(round(sum(DURASI) * FPS))
scene.render.resolution_x = int(os.environ.get("RES_X", "720"))
scene.render.resolution_y = int(os.environ.get("RES_Y", "1280"))
scene.cycles.samples = int(os.environ.get("SAMPLES", "8"))
scene.cycles.max_bounces = int(os.environ.get("BOUNCES", "3"))
scene.cycles.use_light_tree = os.environ.get("LIGHT_TREE", "0") == "1"
if os.environ.get("THREADS"):
    scene.render.threads_mode = 'FIXED'
    scene.render.threads = int(os.environ["THREADS"])
G.pastikan_lipsync(darto); G.pastikan_lipsync(bima)

def _halus(x):
    x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def _lerp(a, b, k):
    if isinstance(a, (tuple, list)):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k
def _acak(seed, seg):
    v = math.sin(seed * 127.1 + seg * 311.7) * 43758.5453
    return v - math.floor(v)
def kedip(seed, t, parah):
    """Kedip horor tidak beraturan (engine Ep1/Ep2)."""
    if parah <= 0.01:
        return 1.0
    seg = int(t * 14 + seed * 0.37)
    r = _acak(seed, seg); r2 = _acak(seed + 500, seg)
    if _acak(seed + 900, int(t * 2.2 + seed * 0.11)) < 0.07 * parah:
        return 0.05 + 0.15 * r2
    if r < 0.17 * parah:
        return 0.03 + 0.22 * r2
    if r < 0.43 * parah:
        return 0.32 + 0.45 * r2
    return 0.86 + 0.14 * math.sin(t * 23 + seed * 1.7)
def amp_dialog(t):
    gerbang = 0.0 if (t * 0.9) % 1.0 > 0.82 else 1.0
    return gerbang * max(0.0, 0.55 + 0.45 * math.sin(t * 2 * math.pi * 3.1)
                         * math.sin(t * 2 * math.pi * 0.83 + 1.0))
def amp_shot(shot, siapa, u, mulai_default):
    d = DIALOG_ENV.get(str(shot)) or DIALOG_ENV.get(shot)
    if d and d.get("siapa") == siapa and d.get("envelope"):
        mulai = float(d.get("mulai", mulai_default))
        idx = int((u - mulai) * FPS)
        env = d["envelope"]
        return float(env[idx]) if 0 <= idx < len(env) else 0.0
    return amp_dialog(u - mulai_default) if u > mulai_default else 0.0

# ---------- registri objek bergerak dari set still ----------
def _grup(shot):
    return grup["s%02d" % shot]
def _anak(shot):
    return list(_grup(shot).children_recursive)
def _mat_dasar(o):
    if o.type == 'MESH' and o.data.materials and o.data.materials[0]:
        return o.data.materials[0].name.split('.')[0]
    return ""
EMISI = {}
for _s in range(1, 13):
    EMISI[_s] = []
    for _o in _anak(_s):
        _nm = _mat_dasar(_o)
        if _nm in ("KH_jendela_nyala", "KH_lampu_nyala", "KH_merah_teks"):
            _m = _o.data.materials[0].copy()
            _o.data.materials[0] = _m
            _bs = [n for n in _m.node_tree.nodes
                   if n.type == 'BSDF_PRINCIPLED'][0]
            EMISI[_s].append((_o, _bs,
                              _bs.inputs["Emission Strength"].default_value,
                              _nm))
def set_emisi(shot, nama_mat, faktor, cocok=None):
    for o, bs, kuat, nm in EMISI[shot]:
        if nm == nama_mat and (cocok is None or cocok(o)):
            bs.inputs["Emission Strength"].default_value = kuat * faktor
for _s in (2, 5, 8, 9):
    for _o in _anak(_s):
        if _mat_dasar(_o) == "KH_berkas_senter":
            _m = _o.data.materials[0].copy(); _o.data.materials[0] = _m
            _bs = [n for n in _m.node_tree.nodes
                   if n.type == 'BSDF_PRINCIPLED'][0]
            _bs.inputs["Alpha"].default_value = 0.055
            _bs.inputs["Emission Strength"].default_value = 0.16
SENTER = {}; SENTER_CAHAYA = {}; MANIFEST = {}; SELIMUT_KURSI = {}
for _s in range(1, 13):
    for _o in _anak(_s):
        if _o.name.startswith("KH_senter_genggam"):
            SENTER[_s] = _o
        if _o.type == 'LIGHT' and _o.name.startswith("KH_senter"):
            SENTER_CAHAYA[_s] = _o
        if _o.name.startswith("KH_manifest") and _o.parent is _grup(_s):
            MANIFEST[_s] = _o
        if _o.name.startswith("KH_selimut_kursi"):
            SELIMUT_KURSI[_s] = (_o, tuple(_o.scale))
SELIMUT6 = [o for o in _anak(6)
            if o.name.startswith("KH_selimut_kamar12")][0]
SELIMUT6_SKALA = tuple(SELIMUT6.scale)
# coretan merah KAMAR 12 shot 11 (tumbuh saat Bima mencoret)
CORET11 = None; CORET11_SKALA = None
for _o in MANIFEST[11].children:
    if _o.type == 'MESH' and abs(_o.location.z + 0.25) < 0.02 \
            and _o.location.y < -0.04:
        CORET11 = _o; CORET11_SKALA = tuple(_o.scale)
# lampu jalan shot 12 (menyala berurutan ke arah stasiun)
LAMPU_JALAN12 = []
for _o in _anak(12):
    if _o.type == 'MESH' and abs(_o.location.y + 8.6) < 0.05 \
            and _o.location.z > 4.0:
        _m = emisi("KH_lampu_jalan_%d" % len(LAMPU_JALAN12),
                   (1.0, 0.80, 0.45), 6.0)
        _o.data.materials[0] = _m
        _bs = [n for n in _m.node_tree.nodes
               if n.type == 'BSDF_PRINCIPLED'][0]
        LAMPU_JALAN12.append((_o.location.x, _bs))
LAMPU_JALAN12.sort()
CAHAYA_JALAN12 = {}
for _o in _anak(12):
    if _o.type == 'LIGHT' and _o.name.startswith("KH_lampu_jalan"):
        CAHAYA_JALAN12[_o.location.x] = _o
RS_CAHAYA = {}
for _o in bpy.data.objects:
    if _o.type == 'LIGHT' and _o.name.startswith("RS_Cahaya"):
        RS_CAHAYA[_o.name.split('.')[0]] = (_o, _o.data.energy)
TIRAI6 = bpy.data.objects["RS_Bangsal_Tirai_3"]
KURSI_RANGKA = kursi
KURSI_RODA = [(bpy.data.objects["RS_KursiRoda_Roda_" + s], 0.30)
              for s in ("Kiri", "Kanan")] + \
             [(bpy.data.objects["RS_KursiRoda_RodaKecil_" + s], 0.08)
              for s in ("Kiri", "Kanan")]
PINTU_KACA = (bpy.data.objects["RS_Lobi_PintuKaca_Kiri"],
              bpy.data.objects["RS_Lobi_PintuKaca_Kanan"])

_grup_aktif = [None]
def aktifkan(shot):
    if _grup_aktif[0] != shot:
        tampil_grup({"s%02d" % shot})
        _grup_aktif[0] = shot
def lampu_rs(shot, t):
    parah = {1: 0.3, 2: 0.3, 3: 0.3, 4: 0.45, 5: 0.6, 6: 0.7, 7: 0.6,
             8: 0.65, 9: 0.55, 10: 0.4, 11: 0.4, 12: 0.2}[shot]
    for i, (nama, (o, energi)) in enumerate(sorted(RS_CAHAYA.items())):
        o.data.energy = energi * kedip(31 + i * 7, t, parah)
    set_emisi(shot, "KH_lampu_nyala", kedip(77 + shot, t, parah),
              cocok=lambda o: o.parent is not None
              and not o.parent.name.startswith("KH_senter")
              and abs(o.location.y + 8.6) > 0.05)
def lengan_senter(root):
    d = G._parts(root)
    d["lengan_kanan"].rotation_euler = (math.radians(-68),
                                        math.radians(-8), math.radians(-6))
    if "siku_kanan" in d:
        d["siku_kanan"].rotation_euler = (math.radians(-22), 0, 0)
def lengan_manifest(root):
    d = G._parts(root)
    d["lengan_kanan"].rotation_euler = (math.radians(-62),
                                        math.radians(-20), math.radians(-8))
    d["lengan_kiri"].rotation_euler = (math.radians(-62),
                                       math.radians(20), math.radians(8))
    for k in ("siku_kanan", "siku_kiri"):
        if k in d:
            d[k].rotation_euler = (math.radians(-28), 0, 0)
def senter_ikut(shot, deg, t, parah=0.25):
    hp = tangan_pos(darto, "kanan"); f = arah_hadap(deg)
    g = SENTER[shot]
    g.location = tuple(hp + f * 0.05)
    g.rotation_euler = (0, 0, math.radians(deg))
    c = SENTER_CAHAYA.get(shot)
    if c:
        c.location = tuple(hp + f * 0.7 + Vector((0, 0, -0.05)))
        c.data.energy = 80 * kedip(9, t, parah)
    set_emisi(shot, "KH_lampu_nyala", kedip(9, t, parah),
              cocok=lambda o: o.parent is not None
              and o.parent.name.startswith("KH_senter"))
def manifest_ikut(shot, root, deg, skala):
    hk = tangan_pos(root, "kanan"); hl = tangan_pos(root, "kiri")
    tengah = (hk + hl) / 2 + arah_hadap(deg) * 0.28
    tengah.z = max(hk.z, hl.z) - 0.10 * skala
    g = MANIFEST[shot]
    g.location = tuple(tengah)
    g.rotation_euler = (0, 0, math.radians(deg))
def goyang(pos, t, amp=0.03):
    return (pos[0] + amp * math.sin(t * 1.7), pos[1],
            pos[2] + amp * 0.7 * math.sin(t * 2.3 + 1.0))
def ambulans_shot(shot, u, t):
    st = AMB_STATE.get("KH_s%02d" % shot)
    for x in [amb_root] + list(amb_root.children_recursive):
        x.hide_render = st is None
    if st is None:
        return
    ax, ay = st["pos"]
    jarak = 0.0
    if shot == 12:  # pergi sendiri ke barat di jalan hitam
        jarak = 0.62 * u
        ax = 4.2 - jarak
    amb_root.location = (ax, ay, 0.03 if ay < -8.3 else 0.055)
    amb_root.rotation_euler = (0, 0, math.radians(st["rot"] - 90))
    AMB.putar_roda(jarak, pindahkan=False)
    if shot == 1:
        fraksi = _halus((u - 0.5) / 1.6)  # pintu terbuka, sirine 0,05-1,75
    elif shot == 11:
        fraksi = 1.0 - _halus((u - 0.3) / 2.2)  # Darto menutup pintu (sfx u0,05)
    elif shot == 12:
        fraksi = 0.0
    else:
        fraksi = 1.0 if st["pintu"] else 0.0
    AMB.buka_pintu(fraksi)
    AMB.nyalakan_lampu(malam=st["nyala"])
    if st["nyala"]:
        AMB.kedip_rotator(int(round(t * FPS)))  # anti-fase hijau/merah
    else:
        for nm in ("Hijau", "Merah"):
            AMB._kunci_emisi(bpy.data.materials["AMB_M_rot_" + nm],
                             0.05, None)
            for suf in ("Rot_Cahaya_", "Rot_Berkas_%s_0",
                        "Rot_Berkas_%s_1"):
                bpy.data.objects[(suf % nm) if "%s" in suf
                                 else suf + nm].data.energy = 0.0
    amb_episode.hide_render = not (shot == 1 and u <= 3.0)
def kursi_gerak(shot, x, y, deg, jarak, z=0.0, napas=0.0, u=0.0):
    """Kursi roda + selimut lekuk bergerak; roda berputar jarak/r
    pada poros searah gerak (travel -Y: rotasi x positif)."""
    taruh_kursi(x, y, deg, z=z)
    for roda, r in KURSI_RODA:
        roda.rotation_euler.x = jarak / r
    if shot in SELIMUT_KURSI:
        o, skala0 = SELIMUT_KURSI[shot]
        f = arah_hadap(deg)
        o.location = (x + f.x * 0.16, y + f.y * 0.16, z + 0.66)
        s = 1.0 + napas * (0.5 + 0.5 * math.sin(u * 2 * math.pi * 0.3))
        o.scale = (skala0[0], skala0[1], skala0[2] * s)
def lastri_pose(u, mode="santai", fase=0.0, toleh=0.0):
    if mode == "jalan":
        PLC.pose_melangkah(fase=fase % 1.0, nampan=False, toleh=toleh)
    else:
        PLC.pose_santai(toleh=toleh)
    PLC.pose_mulut(0.0)  # Lastri tidak berdialog
    PLC.pose_kedip(1.0 if (u % 3.7) > 3.55 else 0.0)

def pose_shot(shot, u):
    dur = DURASI[shot - 1]; p = u / dur; t = MULAI[shot - 1] + u
    k = _halus(p)
    aktifkan(shot); lampu_rs(shot, t); ambulans_shot(shot, u, t)
    amp_d = amp_b = 0.0
    PINTU_KACA[0].rotation_euler.z = PINTU_KACA[1].rotation_euler.z = 0
    kursi_default()
    for roda, _r in KURSI_RODA:
        roda.rotation_euler.x = 0
    if TIRAI6.data.shape_keys:
        for kb in TIRAI6.data.shape_keys.key_blocks:
            kb.value = 0
    tampil_lastri(shot in (6, 8, 9, 10, 11))
    if shot == 1:
        tampil_karakter()
        taruh(darto, 5.6, -10.8, 45)
        G.gerak_menunjuk(darto, u + 0.3, expr="kaget")
        toleh_kepala(darto, -20)
        taruh(bima, 6.6, -11.7, 35)
        if u > 1.0:
            G.gerak_kaget(bima, u - 1.0)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        set_lampu_panggil([0.05] * 5)
        bidik((13.2, -15.2, 3.1), (5.9, -8.1, 1.15), lens=27, energi=40)
    elif shot == 2:
        tampil_karakter()
        maju = 1.15 * _halus(u / (dur * 0.55))
        taruh(darto, 8.6 + 0.55 * (1 - maju / 1.15), -3.1 - 0.8 * (1 - maju / 1.15), -42)
        if u < dur * 0.55:
            G.gerak_jalan(darto, u * 1.5 + 0.38, langkah_per_detik=1.0,
                          expr="kaget")
        else:
            G.gerak_diam_hidup(darto, u + 0.4, expr="kaget")
        lengan_senter(darto); toleh_kepala(darto, 38)
        senter_ikut(2, -42, t)
        taruh(bima, 9.3 + 0.5 * (1 - maju / 1.15), -2.55 - 0.75 * (1 - maju / 1.15), -50)
        if u < dur * 0.55:
            G.gerak_jalan(bima, u * 1.5 + 0.42, langkah_per_detik=1.0,
                          expr="kaget")
        elif 0.40 < u < 3.69:  # dialog Bima u0,40-3,69 (timeline VO nyata)
            amp_b = amp_shot(2, "bima", u, 0.40)
            G.gerak_bicara(bima, u, semangat=0.7, amp=amp_b)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        toleh_kepala(bima, 45)
        set_lampu_panggil([0.05] * 5)
        bidik(goyang(_lerp((13.4, -8.2, 2.7), (13.0, -7.9, 2.65), k), t),
              (8.6, -3.8, 1.05), lens=27, energi=40)
    elif shot == 3:
        tampil_karakter()
        taruh(darto, 4.35, -5.7, -14)
        G.gerak_diam_hidup(darto, u + 0.4, expr="kaget")
        lengan_manifest(darto); manifest_ikut(3, darto, -14, 1.1)
        taruh(bima, 5.5, -5.35, -38)
        G.gerak_menunjuk(bima, u + 0.3, expr="kaget")
        set_lampu_panggil([0.05] * 5)
        bidik(goyang(_lerp((4.7, -9.5, 1.75), (4.72, -9.15, 1.72), k), t, 0.02),
              (4.75, -5.7, 0.95), lens=28, energi=45)
    elif shot == 4:
        tampil_karakter()
        taruh(darto, 4.35, -6.85, 82)
        if 0.40 < u < 6.03:  # dialog Darto u0,40-6,03
            amp_d = amp_shot(4, "darto", u, 0.40)
            G.gerak_bicara(darto, u, semangat=0.6, amp=amp_d)
        else:
            G.gerak_diam_hidup(darto, u + 0.4, expr="kaget")
        toleh_kepala(darto, -40)
        taruh(bima, 5.65, -6.85, -82)
        if 6.58 < u < 7.89:  # dialog Bima u6,58-7,89
            amp_b = amp_shot(4, "bima", u, 6.58)
            G.gerak_bicara(bima, u, semangat=0.7, amp=amp_b)
        elif u >= 7.89:
            G.gerak_kaget(bima, u - 7.89)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        toleh_kepala(bima, 40)
        set_lampu_panggil([0.05] * 5)
        bidik(goyang(_lerp((5.0, -11.4, 1.85), (5.0, -11.05, 1.82), k), t, 0.02),
              (5.0, -6.85, 1.0), lens=30, energi=45)
    elif shot == 5:
        tampil_karakter()
        yd = 5.6 + 0.40 * u; yb = yd - 0.55
        taruh(darto, -0.55, yd, 172)
        G.gerak_jalan(darto, u * 1.45 + 0.38, langkah_per_detik=1.0,
                      expr="kaget")
        lengan_senter(darto); senter_ikut(5, 172, t, parah=0.4)
        taruh(bima, 0.55, yb, 188)
        G.gerak_jalan(bima, u * 1.45 + 0.42, langkah_per_detik=1.0,
                      expr="kaget")
        lengan_manifest(bima); manifest_ikut(5, bima, 188, 0.8)
        aktif = int(u / 1.7) % 5  # lampu menuntun ke pasien
        set_lampu_panggil([(4.2 if i == aktif else 0.35)
                           * kedip(20 + i, t, 0.65) for i in range(5)])
        bidik(goyang(_lerp((0, 14.9, 1.8), (0, 14.6, 1.85), k), t),
              (0, yd + 0.9, 1.2), lens=30, energi=18)
    elif shot == 6:
        tampil_karakter()
        if TIRAI6.data.shape_keys and "Buka" in TIRAI6.data.shape_keys.key_blocks:
            TIRAI6.data.shape_keys.key_blocks["Buka"].value = 0.85
            if "Goyang" in TIRAI6.data.shape_keys.key_blocks:
                TIRAI6.data.shape_keys.key_blocks["Goyang"].value = \
                    0.4 + 0.4 * math.sin(u * 0.9)
        las.location = (3.0, 14.9, 0.0)
        las.rotation_euler = (0, 0, math.radians(-150 + 4 * math.sin(u * 0.6)))
        lastri_pose(u, "santai", toleh=10 + 6 * math.sin(u * 0.8))
        napas = 0.5 + 0.5 * math.sin(u * 2 * math.pi * 0.22)
        SELIMUT6.scale = (SELIMUT6_SKALA[0], SELIMUT6_SKALA[1],
                          SELIMUT6_SKALA[2] * (1.0 + 0.5 * napas))
        taruh(darto, 4.7, 13.9, -150)
        G.gerak_diam_hidup(darto, u + 0.4, expr="kaget")
        taruh(bima, 5.6, 12.35, -165)
        if u > 2.0:
            G.gerak_kaget(bima, u - 2.0)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        set_lampu_panggil([0.15 * kedip(30 + i, t, 0.7) for i in range(5)])
        bidik(goyang(_lerp((1.7, 15.6, 2.1), (1.85, 15.45, 2.05), k), t, 0.02),
              (4.3, 13.9, 0.75), lens=20, energi=24)
    elif shot == 7:
        tampil_karakter()
        taruh(darto, 3.05, 8.85, 155)
        G.gerak_menunjuk(darto, u + 0.3, expr="kaget")
        toleh_kepala(darto, -38)
        taruh(bima, 3.25, 11.15, 38)
        if 7.76 < u < 9.77:  # dialog Bima u7,76-9,77
            amp_b = amp_shot(7, "bima", u, 7.76)
            G.gerak_bicara(bima, u, semangat=0.65, amp=amp_b)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        lengan_manifest(bima); toleh_kepala(bima, -42)
        manifest_ikut(7, bima, 38, 0.85)
        set_lampu_panggil([0.3 * kedip(35 + i, t, 0.6) for i in range(5)])
        bidik(goyang((7.6, 9.1, 1.95), t, 0.01),
              (2.8, 10.1, 1.3), lens=24, energi=18)
    elif shot == 8:
        tampil_karakter()
        jarak = 0.34 * u  # kursi roda jalan sendiri ke pintu keluar
        yk = 12.3 - jarak
        kursi_gerak(8, 0, yk, 180, jarak, napas=0.18, u=u)
        las.location = (-0.95, yk + 0.1, 0.0)
        las.rotation_euler = (0, 0, math.radians(8))
        lastri_pose(u, "jalan", fase=jarak / 0.61, toleh=-12)
        taruh(darto, 0.85, yk + 2.0, -6)
        G.gerak_jalan(darto, u * 1.35 + 0.38, langkah_per_detik=1.0,
                      expr="kaget")
        lengan_senter(darto); senter_ikut(8, -6, t, parah=0.4)
        taruh(bima, -0.75, yk + 2.3, 6)
        G.gerak_jalan(bima, u * 1.35 + 0.42, langkah_per_detik=1.0,
                      expr="kaget")
        lengan_manifest(bima); manifest_ikut(8, bima, 6, 0.8)
        set_lampu_panggil([(0.1 if i < 3 else 3.2) * kedip(40 + i, t, 0.65)
                           for i in range(5)])
        bidik(goyang(_lerp((0.4, 5.4, 1.75), (0.35, 5.15, 1.7), k), t),
              (0, yk - 0.4, 1.0), lens=28, energi=18)
    elif shot == 9:
        tampil_karakter()
        buka = _halus((u - 0.5) / 2.5)
        PINTU_KACA[0].rotation_euler.z = math.radians(55 * buka)
        PINTU_KACA[1].rotation_euler.z = math.radians(-55 * buka)
        jarak = 1.9 * _halus(u / (dur * 0.8))
        yk = -3.45 - jarak
        kursi_gerak(9, -0.55, yk, 180, jarak, z=0.06, napas=0.15, u=u)
        las.location = (0.45, yk + 0.05, 0.06)
        las.rotation_euler = (0, 0, math.radians(6))
        lastri_pose(u, "jalan", fase=jarak / 0.61, toleh=10)
        taruh(darto, -1.65, yk + 0.6, 42, z=0.075)
        G.gerak_jalan(darto, u * 1.2 + 0.38, langkah_per_detik=1.0,
                      expr="kaget")
        lengan_senter(darto); toleh_kepala(darto, -28)
        senter_ikut(9, 42, t)
        taruh(bima, 1.4, yk + 0.5, -12, z=0.075)
        G.gerak_jalan(bima, u * 1.2 + 0.42, langkah_per_detik=1.0,
                      expr="kaget")
        lengan_manifest(bima); manifest_ikut(9, bima, -12, 0.85)
        set_lampu_panggil([0.2 * kedip(45 + i, t, 0.55) for i in range(5)])
        bidik(goyang(_lerp((0.2, -11.9, 2.3), (0.2, -11.55, 2.25), k), t),
              (0, -5.1, 1.3), lens=28, energi=35)
    elif shot == 10:
        tampil_karakter()
        jarak = 0.85 * _halus(u / (dur * 0.45))  # berhenti di pintu
        kursi_gerak(10, 7.95, -2.70 - jarak, 180, jarak, napas=0.22, u=u)
        las.location = (6.6, -3.05, -0.01)
        las.rotation_euler = (0, 0, math.radians(158))
        lastri_pose(u, "santai", toleh=-14)
        taruh(darto, 9.2, -4.6, -158)
        if 2.20 < u < 4.55:  # dialog Darto u2,20-4,55: coret namanya
            amp_d = amp_shot(10, "darto", u, 2.20)
            G.gerak_bicara(darto, u, semangat=0.65, amp=amp_d)
        else:
            G.gerak_menunjuk(darto, u + 0.3, expr="kaget")
        taruh(bima, 10.0, -5.5, -135)
        G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        lengan_manifest(bima); manifest_ikut(10, bima, -135, 0.9)
        set_lampu_panggil([0.05] * 5)
        bidik(goyang((12.4, 0.8, 2.5), t, 0.01),
              (8.4, -4.4, 1.0), lens=20, energi=40)
    elif shot == 11:
        tampil_karakter()
        if CORET11:  # Bima mencoret KAMAR 12, garis merah tumbuh
            tumbuh = 0.02 + 0.98 * _halus((u - 2.8) / 1.5)
            CORET11.scale = (CORET11_SKALA[0] * tumbuh,
                             CORET11_SKALA[1], CORET11_SKALA[2])
        las.location = (6.55, -3.0, -0.01)
        las.rotation_euler = (0, 0, math.radians(165))
        lastri_pose(u, "santai", toleh=12)
        taruh(darto, 8.85, -4.55, 155)
        pose_pegang(darto, "kaget", angkat=-70)  # tangan menutup pintu
        taruh(bima, 10.15, -5.5, -148)
        G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        lengan_manifest(bima); manifest_ikut(11, bima, -148, 1.05)
        set_lampu_panggil([0.05] * 5)
        bidik(goyang(_lerp((12.6, 0.6, 2.5), (12.35, 0.45, 2.45), k), t, 0.02),
              (8.3, -4.4, 1.05), lens=19, energi=40)
    elif shot == 12:
        tampil_karakter()
        # lampu jalan menyala berurutan menjauh ke arah stasiun
        for i, (lx, bs) in enumerate(LAMPU_JALAN12):
            nyala = _halus((u - 0.4 - i * 1.3) / 0.45)
            bs.inputs["Emission Strength"].default_value = \
                0.05 + 5.95 * nyala * kedip(60 + i, t, 0.25)
            c = CAHAYA_JALAN12.get(lx)
            if c:
                c.data.energy = 70 * nyala
        # halaman belakang manifest menyala STASIUN 12.00
        set_emisi(12, "KH_merah_teks",
                  1.0 + 1.6 * _halus((u - 1.2) / 1.0)
                  * (0.75 + 0.25 * math.sin(u * 5.0)))
        taruh(darto, 2.75, -13.7, -70, z=0.055)
        G.gerak_menunjuk(darto, u + 0.3, expr="kaget")
        taruh(bima, 2.8, -14.45, -55, z=0.045)
        G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        lengan_manifest(bima); manifest_ikut(12, bima, -55, 1.45)
        set_lampu_panggil([0.05] * 5)
        bidik(_lerp((-5.0, -17.8, 3.0), (-5.4, -18.2, 3.7), k),
              _lerp((2.5, -11.9, 1.1), (1.7, -11.9, 1.1), k),
              lens=25, energi=40)
    G.set_lipsync(darto, amp_d)
    G.set_lipsync(bima, amp_b)
    bpy.context.view_layer.update()

def render_frame(shot, u, path):
    pose_shot(shot, u)
    scene.render.filepath = path
    t0 = _time.time()
    bpy.ops.render.render(write_still=True)
    return _time.time() - t0

def main_animasi():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    mode = argv[0] if argv else "contoh"
    out = os.environ.get("FRAMES_OUT", os.path.join(BASE, "frames-ep3"))
    os.makedirs(out, exist_ok=True)
    print("MODE", mode, "RES", scene.render.resolution_x,
          scene.render.resolution_y, "SAMPLES", scene.cycles.samples,
          "DURASI", DURASI, "TOTAL_FRAME", TOTAL_FRAME, "OUT", out,
          flush=True)
    if mode == "contoh":
        # shot1 rotator+pintu terbuka, shot8 kursi roda+Lastri
        # transparan, shot11 coret+tutup pintu, shot12 ambulans pergi
        segmen = [(1, 0.0, 3.0), (8, 2.0, 2.5), (11, 0.8, 5.0),
                  (12, 0.0, min(3.5, DURASI[11]))]
        n = 0; total_waktu = 0.0
        for shot, u0, dur in segmen:
            for i in range(int(dur * FPS)):
                path = os.path.join(out, "frame_%04d.png" % n)
                if os.path.isfile(path) and os.path.getsize(path) > 0:
                    print("LEWATI frame", n, "shot", shot, flush=True)
                else:
                    dt = render_frame(shot, u0 + i / FPS, path)
                    total_waktu += dt
                    print("FRAME", n, "shot", shot, "%.2fs" % dt,
                          flush=True)
                n += 1
        print("CONTOH_SELESAI", n, "frame", flush=True)
    elif mode == "full":
        awal = int(argv[1]) if len(argv) > 1 else 0
        akhir = int(argv[2]) if len(argv) > 2 else TOTAL_FRAME
        awal = max(0, awal); akhir = min(TOTAL_FRAME, akhir)
        n = 0; total_waktu = 0.0
        for f in range(awal, akhir):
            t = f / FPS; shot = 12
            for i in range(12):
                if t < MULAI[i] + DURASI[i]:
                    shot = i + 1; break
            path = os.path.join(out, "frame_%04d.png" % f)
            if os.path.isfile(path) and os.path.getsize(path) > 0:
                print("LEWATI frame", f, "shot", shot, flush=True)
                continue
            dt = render_frame(shot, t - MULAI[shot - 1], path)
            total_waktu += dt; n += 1
            print("FRAME", f, "shot", shot, "%.2fs" % dt,
                  "rata2 %.2fs" % (total_waktu / n), flush=True)
        print("FULL_SELESAI", awal, akhir, flush=True)
    elif mode == "qa":
        for i, ts in enumerate(argv[1:]):
            t = float(ts); shot = 12
            for j in range(12):
                if t < MULAI[j] + DURASI[j]:
                    shot = j + 1; break
            dt = render_frame(shot, t - MULAI[shot - 1],
                              os.path.join(out, "qa_%02d_t%.2f.png" % (i, t)))
            print("QA", t, "shot", shot, "%.2fs" % dt, flush=True)
        print("QA_SELESAI", flush=True)
    elif mode == "audit":
        # gerbang anti-tembus: frame kunci 12 shot, temuan harus 0
        sys.path.insert(0, os.path.join(BASE, ".."))
        import audit_kota_hantu as AKH
        fraksi = [0.6, 0.8, 0.5, 0.5, 0.6, 0.5, 0.5, 0.5, 0.6, 0.7,
                  0.8, 0.5]
        total_temuan = 0
        for shot in range(1, 13):
            pose_shot(shot, DURASI[shot - 1] * fraksi[shot - 1])
            karakter = [D, B, L] if shot in (6, 8, 9, 10, 11) else [D, B]
            temuan = AKH.audit_shot_kh(
                karakter, kamera=cam,
                label="ep3-shot-%02d" % shot)
            total_temuan += len(temuan)
            for who, msg in temuan:
                print("TEMUAN", shot, who, msg, flush=True)
        print("AUDIT_GERBANG_TOTAL", total_temuan, flush=True)

if PILIH and PILIH[0] in ("contoh", "full", "qa", "audit"):
    main_animasi()
