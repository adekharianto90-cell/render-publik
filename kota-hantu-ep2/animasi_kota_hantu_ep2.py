#!/usr/bin/env python3
"""Animasi Kota Hantu Episode 2 "Rumah Sakit yang Menyala Jam 12".
Bagian 1 = still_kota_hantu_ep2.py ronde2 yang disetujui pengguna
(25 Des 2026) verbatim (set/pose/kamera/teks papan/senter tergenggam);
bagian 2 = engine animasi 12 shot. Jalankan:
  blender -b kh_ep2_rumah_sakit.blend --python animasi_kota_hantu_ep2.py -- contoh|full [awal akhir]|qa <detik...>
Env: FRAMES_OUT, RES_X/RES_Y, SAMPLES, THREADS, BOUNCES, LIGHT_TREE.
Durasi shot dari timeline.json (folder ini / folder episode) bila ada,
default naskah [8,10,9,10,10,11,10,11,11,9,7,4]=110 dtk 24fps.
"""
#!/usr/bin/env python3
"""Still Episode 2 Kota Hantu 'Rumah Sakit yang Menyala Jam 12' (25 Des 2026).
Karakter Pak Darto+Bima casting dari kh_ep1_slim.blend (produksi Ep1);
interior rumah sakit = kode Claude web rumah_sakit_claude.py dipatenkan
ke dunia Kota Hantu (koleksi RS_Rumah_Sakit), eksterior/jalan/warung/
ambulans aset KH_ lanjutan set Episode 1. 12 still vertikal 720x1280.
Render sebagian: -- 01 04 ; SAVE_BLEND=1 menyimpan blend paten aset.
"""
import math, os, sys, random
import bpy
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
for p in (BASE, os.path.join(BASE, ".."),
          os.path.join(BASE, "..", "..", "kota-hantu-ep1-produksi"),
          os.path.join(BASE, "..", "kota-hantu-ep1-produksi"),
          os.path.expanduser("~/workspace/desa-tetap")):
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
 "basah": G.mat("KH_jejak_basah", (0.28, 0.34, 0.40), 0.15),
 "selimut_bump": G.mat("KH_selimut2", (0.44, 0.55, 0.54), 0.95),
 "tetes": emisi("KH_tetes_infus", (0.75, 0.90, 0.95), 0.8),
 "rotator_hijau": emisi("KH_rotator_hijau", (0.10, 0.95, 0.30), 7.0),
 "rotator_merah": emisi("KH_rotator_merah", (0.95, 0.10, 0.08), 7.0),
}

grup = {}
def grup_baru(nama):
    r = G.empty("KH_" + nama, None, (0, 0, 0))
    grup[nama] = r
    return r
def tampil_grup(nama_aktif):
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

def taruh(root, x, y, rotdeg, z=0.02):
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
def eksterior(r, jendela_nyala=True, ambulans_nyala=False, episode=False):
    box(r, (0, -14, -0.06), (40, 16, 0.05), M["tanah"])
    box(r, (0, -11.5, 0.0), (26, 3.2, 0.03), M["aspal"])       # jalan hitam
    for i in range(-24, 25, 4):
        box(r, (i, -11.5, 0.045), (0.85, 0.09, 0.012), M["marka"])
    box(r, (0, -7.6, 0.035), (26, 0.7, 0.05), M["trotoar"])
    box(r, (0, -5.6, 0.02), (7.5, 1.4, 0.04), M["trotoar"])    # halaman RS
    # fasad di atas dinding depan interior (y=-4): lantai 2 + atap
    box(r, (2.5, -1.0, 4.9), (8.2, 3.2, 1.7), M["dinding2"])
    box(r, (2.5, -1.0, 6.85), (8.6, 3.6, 0.25), M["atap"])
    box(r, (0, -4.35, 3.05), (2.6, 0.18, 0.42), M["hijau"])    # papan nama
    teks(r, "RUMAH SAKIT", (0, -4.56, 3.05), 0.52, M["putih"])
    if episode:
        teks(r, "EPISODE 2", (0, -4.30, 3.78), 0.55, M["merah_teks"])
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
    # tiang lampu tepi jalan, mati
    for lx in (-9, -3, 3, 9):
        cyl(r, (lx, -8.6, 2.1), 0.07, 4.2, M["besi"])
        sph(r, (lx, -8.6, 4.3), (0.2, 0.2, 0.15), M["lampu_mati"])
    # ambulans tua di halaman kanan, menghadap jalan (-Y)
    amb = G.empty("KH_ambulans", r, (5.9, -6.2, 0))
    box(amb, (0, 0.5, 1.05), (1.05, 2.3, 1.05), M["putih"])
    box(amb, (0, -1.95, 0.75), (0.98, 0.55, 0.55), M["putih"])
    box(amb, (0, -1.75, 1.45), (0.9, 0.4, 0.35), M["kaca"])
    box(amb, (0, 0.5, 1.55), (1.07, 2.32, 0.16), M["merah"])
    teks(amb, "AMBULANS", (0, -2.52, 0.95), 0.30, M["merah"])
    box(amb, (0, 2.82, 1.05), (0.5, 0.03, 0.9), M["putih"])    # pintu belakang
    for wx in (-0.95, 0.95):
        for wy in (-1.7, 1.7):
            cyl(amb, (wx, wy, 0.42), 0.42, 0.26, M["hitam"],
                rot=(0, math.radians(90), 0))
            cyl(amb, (wx * 1.02, wy, 0.42), 0.20, 0.28, M["besi"],
                rot=(0, math.radians(90), 0))
    for wx in (-0.62, 0.62):
        sph(amb, (wx, -2.52, 0.72), (0.17, 0.05, 0.14),
            M["lampu_nyala"] if ambulans_nyala else M["lampu_mati"])
    # lampu rotator hijau+merah di atap (berkedip bergantian di video)
    box(amb, (0, -0.6, 2.16), (0.72, 0.20, 0.07), M["hitam"])
    sph(amb, (-0.38, -0.6, 2.32), (0.26, 0.20, 0.16),
        M["rotator_hijau"] if ambulans_nyala else M["lampu_mati"])
    sph(amb, (0.38, -0.6, 2.32), (0.26, 0.20, 0.16),
        M["rotator_merah"] if ambulans_nyala else M["lampu_mati"])
    if ambulans_nyala:
        c = cahaya("KH_lampu_ambulans", (5.9, -9.6, 0.8), 120); c.parent = r
        ch = cahaya("KH_rotator_hijau_c", (5.3, -7.4, 2.5), 90,
                    (0.15, 1.0, 0.35)); ch.parent = r
        cm = cahaya("KH_rotator_merah_c", (6.5, -7.4, 2.5), 90,
                    (1.0, 0.15, 0.10)); cm.parent = r
    for _ in range(0):
        o = sph(r, (random.uniform(-14, 14), random.uniform(-16, -6),
                    random.uniform(3.0, 4.0)),
                (random.uniform(1.8, 3.2), random.uniform(1.2, 2.2), 0.12),
                M["kabut"])
        o.visible_shadow = False
    sph(r, (-13, -30, 17), (2.6, 2.6, 2.6), M["bulan"])
    return amb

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
        rot=(math.radians(90), 0, 0))                    # badan tabung
    cyl(g, (0, 0.10, 0), 0.064, 0.07, M["hitam"],
        rot=(math.radians(90), 0, 0))                    # cincin genggaman
    cyl(g, (0, -0.19, 0), 0.088, 0.10, M["besi"],
        rot=(math.radians(90), 0, 0))                    # kepala reflektor
    sph(g, (0, -0.25, 0), (0.072, 0.028, 0.072), M["lampu_nyala"])  # lensa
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

# ================= SHOT 1 hook eksterior =================
r = grup_baru("s01"); eksterior(r, jendela_nyala=True, episode=True)
tampil_grup({"s01"}); tampil_karakter(False, False)
set_lampu_panggil([0.15] * 5)
bidik((5.0, -24, 11), (1.8, -5.0, 2.2), lens=26, energi=30)
render("shot-01.png")

# ================= SHOT 2 kembali masuk, warung gelap =================
r = grup_baru("s02"); eksterior(r, jendela_nyala=True)
tampil_grup({"s02"}); tampil_karakter()
taruh(darto, -0.85, -9.6, 180); G.gerak_jalan(darto, 0.38, expr="kaget")
d = G._parts(darto)
d["lengan_kanan"].rotation_euler = (math.radians(-68), math.radians(-8),
                                    math.radians(-6))
if "siku_kanan" in d:
    d["siku_kanan"].rotation_euler = (math.radians(-22), 0, 0)
senter_genggam(r, darto, 180)
taruh(bima, 0.75, -9.1, 180); G.gerak_jalan(bima, 0.42, expr="kaget")
bidik((2.4, -6.0, 2.7), (-0.9, -10.6, 1.3), lens=30, energi=45)
render("shot-02.png")

# ================= SHOT 3 close-up kunci =================
r = grup_baru("s03"); eksterior(r, jendela_nyala=True)
tampil_grup({"s03"}); tampil_karakter()
taruh(bima, 1.15, -9.4, -28); pose_pegang(bima, "kaget", angkat=-96)
hp = tangan_pos(bima, "kanan")
kunci_besar(r, tuple(hp + arah_hadap(-28) * 0.22 + Vector((0, 0, 0.10))),
            skala=1.3, label=True)
taruh(darto, -0.95, -9.6, 22); G.gerak_diam_hidup(darto, 0.4, expr="kaget")
bidik((0.1, -13.9, 1.75), (0.1, -9.4, 1.0), lens=26, energi=45)
render("shot-03.png")

# ================= SHOT 4 lobi, kursi roda berhenti =================
r = grup_baru("s04"); eksterior(r, jendela_nyala=False)
for nama, sudut in (("RS_Lobi_PintuKaca_Kiri", 55),
                    ("RS_Lobi_PintuKaca_Kanan", -55)):
    bpy.data.objects[nama].rotation_euler.z = math.radians(sudut)
lampu_plafon(r, (-1.9, -1.4, 3.16), energi=30)
lampu_plafon(r, (1.8, -1.6, 3.16), energi=24)
tampil_grup({"s04"}); tampil_karakter()
taruh(darto, -2.65, -1.35, 90); G.gerak_bicara(darto, 0.4, amp=0.6)
taruh(bima, -1.25, -1.35, -90); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
bidik((2.6, -3.1, 1.7), (-2.5, -1.15, 1.0), lens=26, energi=26)
render("shot-04.png")
for nama in ("RS_Lobi_PintuKaca_Kiri", "RS_Lobi_PintuKaca_Kanan"):
    bpy.data.objects[nama].rotation_euler.z = 0

# ================= SHOT 5 koridor lampu panggil =================
r = grup_baru("s05")
for i in range(10):  # jejak kaki basah DATAR memanjang searah langkah
    sph(r, ((-0.17 if i % 2 else 0.17), 5.6 + i * 0.72, 0.004),
        (0.05, 0.135, 0.0015), M["basah"])
lampu_plafon(r, (0, 9.5, 3.16), energi=18)
tampil_grup({"s05"}); tampil_karakter()
set_lampu_panggil([4.0, 3.2, 0.1, 3.6, 0.1])  # menyala bergantian menuntun
taruh(darto, -0.55, 9.3, 172); G.gerak_jalan(darto, 0.38, expr="kaget")
d = G._parts(darto)
d["lengan_kanan"].rotation_euler = (math.radians(-68), math.radians(-8),
                                    math.radians(-6))
if "siku_kanan" in d:
    d["siku_kanan"].rotation_euler = (math.radians(-22), 0, 0)
senter_genggam(r, darto, 172)
taruh(bima, 0.55, 8.75, 188); G.gerak_jalan(bima, 0.42, expr="kaget")
bidik((0, 14.9, 1.8), (0, 7.6, 1.25), lens=30, energi=18)
render("shot-05.png")

# ================= SHOT 6 bangsal, infus menetes ke atas =================
r = grup_baru("s06")
sph(r, (6.1, 5.35, 0.72), (0.34, 0.62, 0.20), M["selimut_bump"])  # napas
for dz, rr in ((1.78, 0.052), (1.62, 0.044), (1.47, 0.036)):  # tetes naik
    sph(r, (6.85, 5.58, dz), (rr, rr, rr * 1.5), M["tetes"])
lampu_plafon(r, (5.6, 7.6, 3.16), energi=18)
tampil_grup({"s06"}); tampil_karakter()
set_lampu_panggil([0.15] * 5)
taruh(darto, 7.95, 6.7, -82); G.gerak_menunjuk(darto, 0.3, expr="kaget")
taruh(bima, 8.35, 7.8, -98); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
bidik((4.1, 10.7, 2.25), (7.1, 6.5, 0.9), lens=24, energi=18)
render("shot-06.png")

# ================= SHOT 7 papan pasien =================
r = grup_baru("s07")
box(r, (1.63, 10.0, 1.65), (0.015, 0.62, 0.48), M["putih"])
teks(r, "DAFTAR PASIEN", (1.66, 10.0, 2.02), 0.115, M["tinta"],
     rot=(math.radians(90), 0, math.radians(90)))
baris = "\n".join("%d. EVAKUASI  --------" % i for i in range(41, 48))
teks(r, baris, (1.66, 10.0, 1.68), 0.078, M["tinta"],
     rot=(math.radians(90), 0, math.radians(90)))
teks(r, "KAMAR 12 — BELUM\nDIPINDAH", (1.66, 10.0, 1.28), 0.105,
     M["merah_teks"], rot=(math.radians(90), 0, math.radians(90)))
# foto perawat di samping papan
box(r, (1.62, 11.05, 1.75), (0.03, 0.30, 0.40), M["kayu"])
box(r, (1.65, 11.05, 1.75), (0.012, 0.25, 0.34), M["kertas"])
sph(r, (1.68, 11.05, 1.88), (0.02, 0.11, 0.13), M["putih"])
box(r, (1.68, 11.05, 1.62), (0.02, 0.16, 0.16), M["putih"])
box(r, (1.68, 11.05, 2.02), (0.02, 0.13, 0.05), M["putih"])  # topi perawat
tampil_grup({"s07"}); tampil_karakter()
taruh(darto, 3.6, 9.0, -60); G.gerak_menunjuk(darto, 0.3, expr="kaget")
taruh(bima, 3.7, 11.0, -120); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
bidik((6.9, 10.0, 1.85), (2.85, 10.0, 1.5), lens=24, energi=18)
render("shot-07.png")

# ================= SHOT 8 buku jaga perawat =================
r = grup_baru("s08")
teks(r, "Obat kamar 12\nterkunci. Saya\ntunggu di sini.\n— Lastri, 1996",
     (3.52, 2.24, 0.825), 0.048, M["tinta"], rot=(0, 0, 0), extrude=0.0015)
cyl(r, (3.85, 1.98, 0.79), 0.012, 0.22, M["hitam"],
    rot=(math.radians(90), 0, math.radians(25)))
tampil_grup({"s08"}); tampil_karakter()
lampu_plafon(r, (3.4, 1.6, 3.16), energi=20)
taruh(darto, 2.35, 1.65, 72); G.gerak_menunjuk(darto, 0.3, expr="kaget")
taruh(bima, 4.5, 1.7, -72); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
bidik((5.3, -1.4, 2.65), (3.2, 2.0, 0.85), lens=24, energi=18)
render("shot-08.png")

# ================= SHOT 9 ruang obat =================
r = grup_baru("s09")
pintu_obat = bpy.data.objects["RS_Obat_Pintu_Terkunci"]
pintu_obat.rotation_euler.z = math.radians(
    pintu_obat["sudut_buka"] * 0.85)
kunci_besar(r, (-1.62, 13.35, 0.92), skala=0.85, label=False)
lampu_plafon(r, (-3.6, 12.6, 3.16), energi=18)
tampil_grup({"s09"}); tampil_karakter()
taruh(darto, -3.7, 12.35, 38); pose_nampan(darto, "kaget")
nampan_genggam(r, darto, 38)
taruh(bima, -2.35, 12.3, 60); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
bidik((-1.55, 10.3, 2.15), (-3.85, 12.7, 1.0), lens=24, energi=18)
render("shot-09.png")
pintu_obat.rotation_euler.z = 0

# ================= SHOT 10 nampan diambil Perawat Lastri =================
# Koreksi pengguna 25 Des 2026 22:02 WIB: Lastri lama terbaca robot/
# pilar putih. Penggantinya karakter Perawat Lastri kode Claude web
# (perintah pengguna "Minta kodenya ke claude", 22:10 WIB):
# perawat_lastri_claude.py dipatenkan apa adanya (kepala glowing mata/
# mulut terbaca, rambut sanggul, topi palang merah, seragam tosca +
# celemek berkantong/tali, rok, lengan stick, kaki melangkah, nampan
# obat menyatu rig). Ia melangkah masuk dari ujung kaki ranjang kamar
# 12 menghadap utara (ke kamera timur laut), mengangkat nampan dari
# meja samping ranjang dengan dua tangan, tirai RS asli
# (RS_Bangsal_Tirai_3) menutup di sisi timurnya tanpa menembus badan.
import perawat_lastri_claude as PLC
SKALA_LASTRI = 1.02
MEJA_NAMPAN = (2.80, 15.34, 0.705)  # tengah nampan di meja samping

def buat_lastri(r):
    las = PLC.bangun()          # rig LASTRI_rig + koleksi LASTRI_*
    las.parent = r
    las.scale = (SKALA_LASTRI,) * 3
    return las

def taruh_lastri(las, x, y, deg):
    las.location = (x, y, 0.02)
    las.rotation_euler = (0, 0, math.radians(deg))

def tray_offset_meja(las):
    """Geseran lokal nampan Claude supaya duduk di meja samping
    ranjang kamar 12 selagi Lastri masih melangkah masuk."""
    bpy.context.view_layer.update()
    lokal = las.matrix_world.inverted() @ Vector(MEJA_NAMPAN)
    return tuple(lokal - Vector(tuple(PLC.NAMPAN_C)))

r = grup_baru("s10")
las = buat_lastri(r)
sel10 = sph(r, (3.6, 14.75, 0.635), (0.34, 0.55, 0.055),
            M["selimut_bump"])  # selimut kamar 12 bernapas lalu berhenti
sel10.name = "KH_selimut10"
lampu_plafon(r, (3.4, 14.7, 3.16), energi=20)
tampil_grup({"s10"}); tampil_karakter()
tirai10 = bpy.data.objects["RS_Bangsal_Tirai_3"]
if tirai10.data.shape_keys and "Buka" in tirai10.data.shape_keys.key_blocks:
    tirai10.data.shape_keys.key_blocks["Buka"].value = 0.85
taruh_lastri(las, 2.80, 15.02, 175)
PLC.pose_berdiri_nampan(toleh=30, angkat=0.55)
PLC.pose_mulut(0.0); PLC.pose_kedip(0.0)
taruh(darto, 3.95, 13.15, 160); G.gerak_diam_hidup(darto, 0.4, expr="kaget")
taruh(bima, 5.15, 12.55, 172); G.gerak_diam_hidup(bima, 0.4, expr="kaget")
bidik((1.60, 15.70, 2.05), (3.05, 14.55, 0.85), lens=23, energi=24)
render("shot-10.png")
if tirai10.data.shape_keys and "Buka" in tirai10.data.shape_keys.key_blocks:
    tirai10.data.shape_keys.key_blocks["Buka"].value = 0.0

# ================= SHOT 11 keluar sebelum jam 1 =================
r = grup_baru("s11")
# jam dinding BESAR di ujung koridor menghadap kamera, mendekati jam 1
cyl(r, (0, 15.88, 2.62), 0.52, 0.07, M["putih"], rot=(math.radians(90), 0, 0))
cyl(r, (0, 15.92, 2.62), 0.56, 0.04, M["kayu"], rot=(math.radians(90), 0, 0))
box(r, (-0.10, 15.83, 2.86), (0.030, 0.018, 0.24), M["tinta"],
    rot=(0, math.radians(24), 0))   # jarum menit menuju 12
box(r, (0.11, 15.83, 2.80), (0.038, 0.018, 0.18), M["merah_teks"],
    rot=(0, math.radians(-34), 0))  # jarum jam hampir 1
teks(r, "12", (0, 15.82, 3.02), 0.16, M["tinta"])
teks(r, "1", (0.30, 15.82, 2.92), 0.16, M["tinta"])
tampil_grup({"s11"}); tampil_karakter()
set_lampu_panggil([0.05, 0.05, 0.4, 0.05, 3.8])  # padam mengejar dari ujung
taruh(darto, -0.5, 10.4, -6); G.gerak_jalan(darto, 0.3, langkah_per_detik=2.0,
                                       expr="kaget")
d = G._parts(darto)
d["lengan_kanan"].rotation_euler = (math.radians(-68), math.radians(-8),
                                    math.radians(-6))
if "siku_kanan" in d:
    d["siku_kanan"].rotation_euler = (math.radians(-22), 0, 0)
senter_genggam(r, darto, -6)
taruh(bima, 0.5, 10.95, 6); G.gerak_jalan(bima, 0.36, langkah_per_detik=2.0,
                                          expr="kaget")
bidik((0, 5.9, 1.85), (0, 12.4, 1.85), lens=26, energi=18)
render("shot-11.png")

# ================= SHOT 12 twist ambulans menyala =================
r = grup_baru("s12"); amb = eksterior(r, jendela_nyala=False,
                                       ambulans_nyala=True)
tampil_grup({"s12"}); tampil_karakter()
set_lampu_panggil([0.05] * 5)
taruh(darto, 0.35, -10.6, 62); G.gerak_menunjuk(darto, 0.3, expr="kaget")
taruh(bima, 1.4, -10.4, 40); pose_pegang(bima, "kaget", angkat=-88)
hp = tangan_pos(bima, "kanan")
kg = kunci_besar(r, tuple(hp + arah_hadap(40) * 0.18 + Vector((0, 0, 0.06))),
                 skala=1.25, label=False)
box(kg, (-0.52, -0.01, 0.30), (0.30, 0.012, 0.17), M["kertas"],
    rot=(0, 0, math.radians(-8)))  # label kini kosong
bidik((0.8, -19.5, 5.6), (2.8, -7.4, 1.1), lens=24, energi=40)
render("shot-12.png")


# ================= AUDIT penempatan+orientasi (5 sudut ruangan) =================
if os.environ.get("AUDIT"):
    tampil_karakter(False, False)
    set_lampu_panggil([3.5] * 5)
    tampil_grup({"s01"})
    bidik((-9, -26, 9), (2.5, -4, 2.0), lens=30, energi=40)
    render("audit-eksterior.png")
    tampil_grup(set())
    bidik((5.0, -3.8, 2.9), (-3.0, 0.6, 0.8), lens=24, energi=20)
    render("audit-lobi.png")
    bidik((0, 4.6, 2.2), (0, 15.5, 1.2), lens=28, energi=20)
    render("audit-koridor.png")
    bidik((9.7, 15.1, 2.6), (3.9, 8.8, 0.7), lens=24, energi=20)
    render("audit-bangsal.png")
    bidik((-1.9, 10.6, 2.2), (-5.2, 13.2, 1.1), lens=28, energi=20)
    render("audit-ruang-obat.png")
    bidik((-4.8, -3.4, 2.7), (3.6, 2.0, 0.9), lens=24, energi=20)
    render("audit-lobi2.png")

if os.environ.get("SAVE_BLEND"):
    tampil_grup(set(grup.keys()))
    tampil_karakter()
    bpy.ops.wm.save_as_mainfile(
        filepath=os.path.join(BASE, "kh_ep2_rumah_sakit.blend"))
    print("BLEND_PANTEN tersimpan", flush=True)
print("SELESAI_STILL_EP2", flush=True)


# ================= ENGINE ANIMASI EP2: 12 shot, 24fps =================
# Dibangun di atas set/pose/kamera still ronde2 yang disetujui (bagian
# atas file ini = still_kota_hantu_ep2.py verbatim; mode contoh/full/qa
# membuat render() still terlewati). Kamera bergerak halus tiap shot,
# hard cut antar-shot, lampu berkedip horor, senter/kunci/nampan
# mengikuti tangan tiap frame (tidak melayang), rotator ambulans
# hijau-merah berkedip BERGANTIAN shot 12, teks EPISODE 2 tampil 0-3 dtk
# (boleh juga dibakar di tahap mux; di sini objek teksnya dihidupkan
# 0-3 dtk shot 1). Durasi dari timeline.json bila ada (produksi/ atau
# folder episode), default naskah [8,10,9,10,10,11,10,11,11,9,7,4]=110.
# Mode: -- contoh | full [awal akhir] | qa <detik global...>
# Env: FRAMES_OUT, RES_X/RES_Y, SAMPLES, THREADS, BOUNCES, LIGHT_TREE.
import time as _time, json as _json
from mathutils import Quaternion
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
            # timeline VO final: durasi nyata per shot + ekor 0,4 dtk
            # di shot 12 (total 111,69 dtk, sirine s.d. 110,72)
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
    """Kedip horor tidak beraturan (engine Ep1): kebanyakan nyala,
    sesekali anjlok/padam; parah 0..1 menaikkan frekuensi+kedalaman."""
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
    """Envelope VO asli dari timeline.json bila ada, else sintetis."""
    d = DIALOG_ENV.get(str(shot)) or DIALOG_ENV.get(shot)
    if d and d.get("siapa") == siapa and d.get("envelope"):
        mulai = float(d.get("mulai", mulai_default))
        idx = int((u - mulai) * FPS)
        env = d["envelope"]
        return float(env[idx]) if 0 <= idx < len(env) else 0.0
    return amp_dialog(u - mulai_default) if u > mulai_default else 0.0

# ---------- registri objek bergerak dari set still ----------
def _grup(shot):
    # dict grup still (blend paten bisa berisi grup KH_ lama bernama sama)
    return grup["s%02d" % shot]
def _anak(shot):
    return list(_grup(shot).children_recursive)
def _mat_dasar(o):
    if o.type == 'MESH' and o.data.materials and o.data.materials[0]:
        return o.data.materials[0].name.split('.')[0]
    return ""
EMISI = {}   # shot -> [(obj, bsdf_node, kuat_dasar, nama_mat)]
for _s in range(1, 13):
    EMISI[_s] = []
    for _o in _anak(_s):
        _nm = _mat_dasar(_o)
        if _nm in ("KH_jendela_nyala", "KH_lampu_nyala", "KH_rotator_hijau",
                   "KH_rotator_merah", "KH_label_kunci"):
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

for _s in (2, 5, 11):
    for _o in _anak(_s):
        if _mat_dasar(_o) == "KH_berkas_senter":
            _m = _o.data.materials[0].copy(); _o.data.materials[0] = _m
            _bs = [n for n in _m.node_tree.nodes
                   if n.type == 'BSDF_PRINCIPLED'][0]
            _bs.inputs["Alpha"].default_value = 0.055
            _bs.inputs["Emission Strength"].default_value = 0.16
SENTER = {}; SENTER_CAHAYA = {}
for _s in (2, 5, 11):
    for _o in _anak(_s):
        if _o.name.startswith("KH_senter_genggam"):
            SENTER[_s] = _o
        if _o.type == 'LIGHT' and _o.name.startswith("KH_senter"):
            SENTER_CAHAYA[_s] = _o
KUNCI = {}
for _s in (3, 9, 12):
    for _o in _anak(_s):
        if _o.name.startswith("KH_kunci"):
            KUNCI[_s] = _o
NAMPAN9 = [o for o in _anak(9) if o.name.startswith("KH_nampan_genggam")][0]
LASTRI = las  # rig LASTRI_rig karakter Claude (bagian 1)
SELIMUT10 = [o for o in _anak(10)
             if o.name.startswith("KH_selimut10")][0]
SELIMUT10_SKALA = tuple(SELIMUT10.scale)
TIRAI10_RS = bpy.data.objects["RS_Bangsal_Tirai_3"]
SELIMUT6 = [o for o in _anak(6) if _mat_dasar(o) == "KH_selimut2"][0]
SELIMUT6_SKALA = tuple(SELIMUT6.scale)
TETES6 = [(o, tuple(o.scale)) for o in _anak(6)
          if _mat_dasar(o) == "KH_tetes_infus"]
EPISODE_TXT = [o for o in _anak(1) if o.type == 'FONT'
               and o.data.body.strip() == "EPISODE 2"]
PENA8 = min((o for o in _anak(8) if o.type == 'MESH'),
            key=lambda o: (o.location - Vector((3.85, 1.98, 0.79))).length)
JARUM11 = sorted((o for o in _anak(11) if o.type == 'MESH'
                  and abs(o.location.y - 15.83) < 0.05),
                 key=lambda o: o.location.x)
ROT_CAHAYA = {}
for _o in _anak(12):
    if _o.type == 'LIGHT':
        ROT_CAHAYA[_o.name.split('.')[0]] = (_o, _o.data.energy)
AMB12 = [o for o in _anak(12) if o.name.startswith("KH_ambulans")][0]
# engsel pintu belakang ambulans (terbuka dari dalam di akhir shot 12)
_pintu_amb = min((o for o in AMB12.children if o.type == 'MESH'),
                 key=lambda o: (o.location - Vector((0, 2.82, 1.05))).length)
ENGSEL_AMB = G.empty("KH_engsel_ambulans", AMB12, (0.5, 2.82, 1.05))
_pintu_amb.parent = ENGSEL_AMB
_pintu_amb.location = (-0.5, 0, 0); _pintu_amb.rotation_euler = (0, 0, 0)
RS_CAHAYA = {}
for _o in bpy.data.objects:
    if _o.type == 'LIGHT' and _o.name.startswith("RS_Cahaya"):
        RS_CAHAYA[_o.name.split('.')[0]] = (_o, _o.data.energy)
TIRAI_RS = [bpy.data.objects[n] for n in
            ("RS_Bangsal_Tirai_%d" % i for i in range(1, 5))
            if bpy.data.objects.get(n)]
KURSI_RANGKA = bpy.data.objects["RS_KursiRoda_Rangka"]
KURSI_RODA = [(bpy.data.objects["RS_KursiRoda_Roda_" + s], 0.30)
              for s in ("Kiri", "Kanan")] + \
             [(bpy.data.objects["RS_KursiRoda_RodaKecil_" + s], 0.08)
              for s in ("Kiri", "Kanan")]
BEL = bpy.data.objects.get("RS_Perawat_Bel")
PINTU_KACA = (bpy.data.objects["RS_Lobi_PintuKaca_Kiri"],
              bpy.data.objects["RS_Lobi_PintuKaca_Kanan"])
PINTU_OBAT = bpy.data.objects["RS_Obat_Pintu_Terkunci"]

_grup_aktif = [None]
def aktifkan(shot):
    if _grup_aktif[0] != shot:
        tampil_grup({"s%02d" % shot})
        _grup_aktif[0] = shot

def lampu_rs(shot, t):
    parah = {1: 0.3, 2: 0.3, 3: 0.3, 4: 0.55, 5: 0.6, 6: 0.7, 7: 0.6,
             8: 0.55, 9: 0.6, 10: 1.0, 11: 0.9, 12: 0.2}[shot]
    for i, (nama, (o, energi)) in enumerate(sorted(RS_CAHAYA.items())):
        o.data.energy = energi * kedip(31 + i * 7, t, parah)
    # lampu plafon KH_ per grup ikut berkedip
    set_emisi(shot, "KH_lampu_nyala", kedip(77 + shot, t, parah),
              cocok=lambda o: o.parent is not None
              and not o.parent.name.startswith("KH_senter")
              and not o.parent.name.startswith("KH_ambulans"))

def senter_ikut(shot, deg, t, parah=0.25):
    """Senter menempel tangan kanan Darto frame ini: badan tabung
    menembus bola tangan (genggaman), sorot searah hadap/jalan."""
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
def lengan_senter(root):
    d = G._parts(root)
    d["lengan_kanan"].rotation_euler = (math.radians(-68),
                                        math.radians(-8), math.radians(-6))
    if "siku_kanan" in d:
        d["siku_kanan"].rotation_euler = (math.radians(-22), 0, 0)
def goyang(pos, t, amp=0.035):
    return (pos[0] + amp * math.sin(t * 1.7), pos[1],
            pos[2] + amp * 0.7 * math.sin(t * 2.3 + 1.0))

def _tangkap_pose(root):
    d = G._parts(root)
    return {k: tuple(d[k].rotation_euler) for k in
            ("lengan_kiri", "lengan_kanan", "siku_kiri", "siku_kanan",
             "kaki_kiri", "kaki_kanan", "lutut_kiri", "lutut_kanan",
             "kepala", "badan") if k in d}
def _campur_pose(root, a, b, k):
    d = G._parts(root)
    for nama in a:
        if nama in d and nama in b:
            d[nama].rotation_euler = _lerp(a[nama], b[nama], k)

def pose_shot(shot, u):
    dur = DURASI[shot - 1]; p = u / dur; t = MULAI[shot - 1] + u
    k = _halus(p)
    aktifkan(shot); lampu_rs(shot, t)
    amp_d = amp_b = 0.0
    # reset keadaan bersama antar-shot (hard cut, tidak bocor)
    PINTU_KACA[0].rotation_euler.z = PINTU_KACA[1].rotation_euler.z = 0
    PINTU_OBAT.rotation_euler.z = 0
    KURSI_RANGKA.location = (-5.02, -1.6, 0)  # tepi dinding barat lobi
    for roda, _r in KURSI_RODA:
        roda.rotation_euler.x = 0
    for tr in TIRAI_RS:
        if tr.data.shape_keys:
            for kb in tr.data.shape_keys.key_blocks:
                kb.value = 0
    if shot == 1:
        tampil_karakter(False, False)
        for o in EPISODE_TXT:
            o.hide_render = u > 3.0
        # jendela bangsal menyala, lalu lantai atas, lampu panggil
        # menyala berurutan menuju bangsal; ambulans tetap gelap
        set_emisi(1, "KH_jendela_nyala",
                  (1.0 if u > 1.2 else 0.02) * kedip(3, t, 0.7 if u < 2.2 else 0.35),
                  cocok=lambda o: o.location.z < 3)
        set_emisi(1, "KH_jendela_nyala",
                  (1.0 if u > 2.6 else 0.02) * kedip(5, t, 0.7 if u < 3.6 else 0.35),
                  cocok=lambda o: o.location.z >= 3)
        set_lampu_panggil([4.0 * kedip(10 + i, t, 0.6) if u > 3.0 + i * 0.8
                           else 0.1 for i in range(5)])
        bidik(_lerp((5.0, -24, 11), (3.6, -19.5, 8.6), k),
              _lerp((1.8, -5.0, 2.2), (1.6, -5.2, 2.0), k), lens=26, energi=30)
    elif shot == 2:
        tampil_karakter()
        yd = -13.5 + 0.55 * u; yb = yd + 0.5
        taruh(darto, -0.85, yd, 180)
        G.gerak_jalan(darto, u + 0.38, langkah_per_detik=1.0, expr="kaget")
        lengan_senter(darto)
        taruh(bima, 0.75, yb, 180)
        G.gerak_jalan(bima, u + 0.42, langkah_per_detik=1.0, expr="kaget")
        if u > 6.99:  # dialog Bima berhadapan (menoleh ke Darto)
            amp_b = amp_shot(2, "bima", u, 6.99)
            d = G._parts(bima)
            d["kepala"].rotation_euler = (math.radians(4 * math.sin(u * 3)),
                                          0, math.radians(28))
        senter_ikut(2, 180, t)
        set_lampu_panggil([0.4] * 5)
        bidik(goyang(_lerp((2.4, -9.5, 2.7), (2.3, -4.6, 2.55), k), t),
              (-0.2, yd + 0.6, 1.25), lens=30, energi=45)
    elif shot == 3:
        tampil_karakter()
        taruh(bima, 1.15, -9.4, -28); pose_pegang(bima, "kaget", angkat=-96)
        hp = tangan_pos(bima, "kanan")
        kg = KUNCI[3]
        kg.location = tuple(hp + arah_hadap(-28) * 0.22 + Vector((0, 0, 0.10)))
        kg.rotation_euler = (0, 0, math.radians(6 * math.sin(u * 1.3)))
        # kilau penanda pada label saat narator menyebut labelnya
        kilau = 1.0 + 2.2 * math.exp(-((u - 4.5) ** 2) / 0.8)
        set_emisi(3, "KH_label_kunci", kilau)
        taruh(darto, -0.95, -9.6, 22)
        G.gerak_menunjuk(darto, u + 0.35, expr="kaget")
        bidik(goyang(_lerp((0.1, -14.6, 1.85), (0.3, -13.8, 1.75), k), t, 0.025),
              _lerp((0.1, -9.4, 1.0), (0.3, -9.35, 1.05), k), lens=26, energi=45)
    elif shot == 4:
        tampil_karakter()
        buka = _halus((u - 0.8) / 3.2)
        PINTU_KACA[0].rotation_euler.z = math.radians(55 * buka)
        PINTU_KACA[1].rotation_euler.z = math.radians(-55 * buka)
        # kursi roda bergeser maju pada porosnya lalu berhenti
        jarak = 1.4 * _halus((u - 2.5) / 4.5)
        KURSI_RANGKA.location.x = -4.35  # bidang pandang lobi, tepi barat
        KURSI_RANGKA.location.y = -1.6 + jarak
        for roda, r in KURSI_RODA:
            roda.rotation_euler.x = -jarak / r
        taruh(darto, -2.65, -1.35, 90)
        if u > 7.18:
            amp_d = 0.7 * amp_shot(4, "darto", u, 7.18)
            G.gerak_bicara(darto, u, semangat=0.55, amp=amp_d)
        else:
            G.gerak_diam_hidup(darto, u + 0.4, expr="kaget")
        taruh(bima, -1.25, -1.35, -90)
        if u > 2.2:
            G.gerak_kaget(bima, u - 2.2)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        set_lampu_panggil([0.4] * 5)
        bidik(goyang(_lerp((3.1, -3.5, 1.85), (2.7, -3.0, 1.75), k), t, 0.025),
              _lerp((-3.1, -1.0, 0.95), (-3.0, -1.05, 0.95), k), lens=24, energi=26)
    elif shot == 5:
        tampil_karakter()
        yd = 6.6 + 0.495 * u; yb = yd - 0.55
        taruh(darto, -0.55, yd, 172)
        G.gerak_jalan(darto, u + 0.38, langkah_per_detik=0.9, expr="kaget")
        lengan_senter(darto)
        taruh(bima, 0.55, yb, 188)
        G.gerak_jalan(bima, u + 0.42, langkah_per_detik=0.9, expr="kaget")
        senter_ikut(5, 172, t, parah=0.4)
        # lampu panggil menyala BERGANTIAN menuntun ke ujung koridor
        aktif = int(u / 1.7) % 5
        set_lampu_panggil([(4.2 if i == aktif else 0.35)
                           * kedip(20 + i, t, 0.65) for i in range(5)])
        bidik(goyang(_lerp((0, 13.4, 1.75), (0, 15.4, 1.85), k), t, 0.03),
              (0, yd + 1.2, 1.2), lens=30, energi=18)
    elif shot == 6:
        tampil_karakter()
        taruh(darto, 7.95, 6.7, -82)
        G.gerak_menunjuk(darto, u + 0.3, expr="kaget")
        taruh(bima, 8.35, 7.8, -98)
        if u > 8.89:
            amp_b = amp_shot(6, "bima", u, 8.89)
            G.gerak_bicara(bima, u, semangat=0.7, amp=amp_b)
            d = G._parts(bima)   # tetap berhadapan Darto
            d["kepala"].rotation_euler.z = math.radians(20)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        # infus menetes KE ATAS + selimut bernapas + tirai bergoyang
        for i, (o, skala0) in enumerate(TETES6):
            f = (u * 0.28 + i / max(1, len(TETES6))) % 1.0
            o.location.z = 1.32 + f * 0.62
            s = 0.7 + 0.5 * f
            o.scale = tuple(v * s for v in skala0)
        napas = 0.5 + 0.5 * math.sin(u * 2 * math.pi * 0.22)
        SELIMUT6.scale = (SELIMUT6_SKALA[0], SELIMUT6_SKALA[1],
                          SELIMUT6_SKALA[2] * (1.0 + 0.45 * napas))
        for i, tr in enumerate(TIRAI_RS):
            if tr.data.shape_keys and "Goyang" in tr.data.shape_keys.key_blocks:
                tr.data.shape_keys.key_blocks["Goyang"].value = \
                    0.45 + 0.45 * math.sin(u * 0.9 + i * 1.7)
        set_lampu_panggil([0.3] * 5)
        bidik(goyang(_lerp((4.1, 10.7, 2.25), (4.5, 10.0, 2.1), k), t, 0.025),
              _lerp((7.1, 6.5, 0.9), (6.9, 6.2, 0.95), k), lens=24, energi=18)
    elif shot == 7:
        tampil_karakter()
        taruh(darto, 3.6, 9.0, -60)
        G.gerak_menunjuk(darto, u + 0.3, expr="kaget")
        taruh(bima, 3.7, 11.0, -120)
        if u > 4.0:
            G.gerak_kaget(bima, u - 4.0)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        set_lampu_panggil([0.3] * 5)
        bidik(goyang(_lerp((7.4, 10.0, 1.9), (5.9, 10.0, 1.75), k), t, 0.025),
              _lerp((2.6, 10.0, 1.55), (1.95, 10.0, 1.6), k), lens=27, energi=18)
    elif shot == 8:
        tampil_karakter()
        taruh(darto, 2.35, 1.65, 72)
        G.gerak_menunjuk(darto, u + 0.3, expr="kaget")
        taruh(bima, 4.5, 1.7, -72)
        if u > 6.0:
            G.gerak_kaget(bima, u - 6.0)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        if BEL:   # bel meja berbunyi sendiri sekali (getar mereda)
            getar = math.exp(-max(0.0, u - 2.0) * 1.6) if u > 2.0 else 0.0
            s = 1.0 + 0.07 * getar * math.sin(u * 42)
            BEL.scale = (s, s, 2.0 - s)
        PENA8.location.x = 3.85 + 0.07 * _halus((u - 5.0) / 3.0)  # pena bergeser
        set_lampu_panggil([0.3] * 5)
        bidik(goyang(_lerp((5.3, -1.4, 2.65), (4.9, -0.7, 2.5), k), t, 0.025),
              (3.2, 2.0, 0.85), lens=24, energi=18)
    elif shot == 9:
        tampil_karakter()
        # kunci masuk lubang kunci lalu BERPUTAR SENDIRI setengah putaran
        putar = math.radians(180) * _halus((u - 2.0) / 1.5)
        kg = KUNCI[9]
        kg.location = (-1.50, 13.35, 0.98)
        kg.rotation_mode = 'QUATERNION'
        kg.rotation_quaternion = (Quaternion((1, 0, 0), putar)
                                  @ Quaternion((0, 1, 0), -math.pi / 2))
        buka = _halus((u - 3.5) / 3.5)
        PINTU_OBAT.rotation_euler.z = math.radians(
            PINTU_OBAT["sudut_buka"] * 0.85 * buka)
        taruh(darto, -3.7, 12.35, 38)
        if u > 8.34:
            amp_d = 0.7 * amp_shot(9, "darto", u, 8.34)
        pose_nampan(darto, "kaget")
        hk = tangan_pos(darto, "kanan"); hl = tangan_pos(darto, "kiri")
        tengah = (hk + hl) / 2 + arah_hadap(38) * 0.16
        tengah.z = max(hk.z, hl.z) + 0.045
        NAMPAN9.location = tuple(tengah)
        NAMPAN9.rotation_euler = (0, 0, math.radians(38))
        taruh(bima, -2.35, 12.3, 60)
        G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        set_lampu_panggil([0.3] * 5)
        bidik(goyang(_lerp((-1.55, 10.3, 2.15), (-1.8, 10.8, 2.05), k), t, 0.025),
              (-3.85, 12.7, 1.0), lens=24, energi=18)
    elif shot == 10:
        tampil_karakter()
        # Tirai RS asli kamar 12 menutup sendiri (Buka 1->0, memanjang
        # ke selatan di sisi barat Lastri, tanpa menembus badan).
        # Perawat Lastri (karakter Claude) melangkah masuk menghadap
        # utara ke kamera, meraih + mengangkat nampan dari meja
        # samping ranjang dengan dua tangan, lalu mundur perlahan
        # tetap menghadap kamera/Darto-Bima di balik tirai tertutup;
        # selimut kamar 12 berhenti bernapas.
        tutup = _halus((u - 0.8) / 3.0)
        if TIRAI10_RS.data.shape_keys:
            kb = TIRAI10_RS.data.shape_keys.key_blocks
            if "Buka" in kb:
                kb["Buka"].value = 1.0 - tutup
            if "Goyang" in kb:
                kb["Goyang"].value = 0.22 * math.sin(u * 1.1) * tutup
        if u < 2.0:  # jalan masuk 1,22 m, 2 siklus langkah 0,61 m
            jarak = 1.22 * _halus(u / 2.0)
            taruh_lastri(las, 2.80, 13.80 + jarak, 175)
            PLC.pose_melangkah(fase=(jarak / 0.61) % 1.0, nampan=False,
                               toleh=22, panjang_langkah=0.305,
                               tray_offset=tray_offset_meja(las),
                               tray_tampil=True)
        elif u < 2.6:  # berhenti di meja, dua tangan meraih nampan
            taruh_lastri(las, 2.80, 15.02, 175)
            PLC.pose_berdiri_nampan(toleh=30, angkat=0.0,
                                    tray_offset=tray_offset_meja(las),
                                    tray_tampil=True)
        elif u < 3.7:  # angkat nampan dari meja, kontak dua tangan
            taruh_lastri(las, 2.80, 15.02, 175)
            PLC.pose_berdiri_nampan(toleh=30,
                                    angkat=_halus((u - 2.6) / 1.1))
        else:  # mundur perlahan memegang nampan, tetap menghadap
            mundur = 0.42 * _halus((u - 3.7) / 3.3)
            taruh_lastri(las, 2.80, 15.02 - mundur, 175)
            PLC.pose_melangkah(fase=(-mundur / 0.42) % 1.0, nampan=True,
                               toleh=30, panjang_langkah=0.21)
        PLC.pose_mulut(0.0)
        PLC.pose_kedip(1.0 if (u % 3.7) > 3.55 else 0.0)
        # selimut kamar 12 bernapas, berhenti sesudah obat sampai
        napas_amp = 1.0 - _halus((u - 3.4) / 1.4)
        napas = 0.5 + 0.5 * math.sin(u * 2 * math.pi * 0.22)
        SELIMUT10.scale = (SELIMUT10_SKALA[0], SELIMUT10_SKALA[1],
                           SELIMUT10_SKALA[2]
                           * (1.0 + 0.35 * napas_amp * napas))
        taruh(darto, 3.95, 13.15, 160)
        if u > 3.0:
            G.gerak_kaget(darto, u - 3.0)
        else:
            G.gerak_diam_hidup(darto, u + 0.4, expr="kaget")
        taruh(bima, 5.15, 12.55, 172)
        if u > 3.3:
            G.gerak_kaget(bima, u - 3.3)
        else:
            G.gerak_diam_hidup(bima, u + 0.4, expr="kaget")
        set_lampu_panggil([3.5 * kedip(40 + i, t, 0.9) for i in range(5)])
        bidik(goyang(_lerp((1.80, 15.68, 2.08), (1.92, 15.52, 1.94), k),
                     t, 0.025),
              _lerp((2.98, 14.72, 0.90), (3.08, 14.52, 0.85), k),
              lens=23, energi=24)
    elif shot == 11:
        tampil_karakter()
        yd = 12.8 - 0.91 * u; yb = yd + 0.55
        taruh(darto, -0.5, yd, -6)
        G.gerak_jalan(darto, u * 1.65 + 0.3, langkah_per_detik=1.0,
                      expr="kaget", condong=13.0)
        lengan_senter(darto)
        taruh(bima, 0.5, yb, 6)
        G.gerak_jalan(bima, u * 1.65 + 0.36, langkah_per_detik=1.0,
                      expr="kaget", condong=13.0)
        senter_ikut(11, -6, t, parah=0.55)
        # lampu padam satu-satu MENGEJAR dari ujung koridor
        set_lampu_panggil([(0.05 if u > 1.0 + (4 - i) * 1.1
                            else 3.8 * kedip(50 + i, t, 0.9))
                           for i in range(5)])
        if len(JARUM11) >= 2:   # jarum menit menuju 12, jam hampir 1
            JARUM11[0].rotation_euler.y = math.radians(24 * (1 - k))
            JARUM11[1].rotation_euler.y = math.radians(-34 + 4 * k)
        bidik(goyang(_lerp((0, 8.6, 1.85), (0, 3.2, 1.8), k), t, 0.045),
              (0, yd + 1.0, 1.6), lens=26, energi=18)
    elif shot == 12:
        tampil_karakter()
        # rotator hijau+merah BERKEDIP BERGANTIAN (periode 0,8 dtk),
        # cahaya memantul aspal/dinding lewat point light anti-fase
        fase = (u % 0.8) / 0.8
        hijau = 1.0 if fase < 0.5 else 0.0
        merah = 1.0 - hijau
        lembut = 0.12 + 0.88 * max(hijau, merah)
        set_emisi(12, "KH_rotator_hijau", 0.005 + 0.995 * hijau)
        set_emisi(12, "KH_rotator_merah", 0.005 + 0.995 * merah)
        for nama, (o, energi) in ROT_CAHAYA.items():
            if "hijau" in nama:
                o.data.energy = energi * (0.04 + 0.96 * hijau)
            elif "merah" in nama:
                o.data.energy = energi * (0.04 + 0.96 * merah)
        # lampu depan menyala DUA KALI lalu redup menyala
        depan = 1.0 if (0.8 < u < 1.3 or 1.8 < u < 2.3) else 0.35
        set_emisi(12, "KH_lampu_nyala", depan,
                  cocok=lambda o: o.parent is not None
                  and o.parent.name.startswith("KH_ambulans"))
        if "KH_lampu_ambulans" in ROT_CAHAYA:
            o, energi = ROT_CAHAYA["KH_lampu_ambulans"]
            o.data.energy = energi * depan
        # pintu ambulans terbuka dari dalam di akhir
        ENGSEL_AMB.rotation_euler.z = math.radians(
            -150 * _halus((u - 6.8) / 2.0))
        taruh(darto, 0.35, -10.6, 62)
        G.gerak_menunjuk(darto, u + 0.3, expr="kaget")
        taruh(bima, 1.4, -10.4, 40); pose_pegang(bima, "kaget", angkat=-88)
        hp = tangan_pos(bima, "kanan")
        kg = KUNCI[12]
        kg.location = tuple(hp + arah_hadap(40) * 0.18 + Vector((0, 0, 0.06)))
        kg.rotation_euler = (0, 0, math.radians(8 * math.sin(u * 1.6)))
        set_lampu_panggil([0.05] * 5)
        bidik(_lerp((0.8, -19.5, 5.6), (4.6, -19.0, 6.6), k),
              _lerp((2.8, -7.4, 1.1), (4.2, -7.1, 1.15), k), lens=24, energi=40)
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
    out = os.environ.get("FRAMES_OUT", os.path.join(BASE, "frames-ep2"))
    os.makedirs(out, exist_ok=True)
    print("MODE", mode, "RES", scene.render.resolution_x,
          scene.render.resolution_y, "SAMPLES", scene.cycles.samples,
          "DURASI", DURASI, "TOTAL_FRAME", TOTAL_FRAME, "OUT", out,
          flush=True)
    if mode == "contoh":
        # shot1 hook+jendela menyala, shot5 lampu panggil+senter,
        # shot10 tirai+Lastri, shot12 rotator hijau-merah bergantian
        segmen = [(1, 0.0, 3.0), (5, 2.0, 2.5), (10, 2.5, 3.0), (12, 0.0, 4.0)]
        n = 0; total_waktu = 0.0
        for shot, u0, dur in segmen:
            for i in range(int(dur * FPS)):
                dt = render_frame(shot, u0 + i / FPS,
                                  os.path.join(out, "frame_%04d.png" % n))
                total_waktu += dt; n += 1
                print("FRAME", n, "shot", shot, "%.2fs" % dt,
                      "rata2 %.2fs" % (total_waktu / n), flush=True)
        print("CONTOH_SELESAI", n, "frame rata2 %.2fs/frame"
              % (total_waktu / max(1, n)), flush=True)
    elif mode == "contoh10":
        # contoh gerak shot 10 saja (Perawat Lastri), durasi penuh
        n = 0; total_waktu = 0.0
        _awal = int(os.environ.get("CONTOH10_AWAL", "0"))
        _akhir = int(os.environ.get("CONTOH10_AKHIR",
                                    str(int(DURASI[9] * FPS))))
        for i in range(_awal, _akhir):
            dt = render_frame(10, i / FPS,
                              os.path.join(out, "frame_%04d.png" % i))
            total_waktu += dt; n += 1
            print("FRAME", n, "shot 10", "%.2fs" % dt,
                  "rata2 %.2fs" % (total_waktu / n), flush=True)
        print("CONTOH10_SELESAI", n, "frame rata2 %.2fs/frame"
              % (total_waktu / max(1, n)), flush=True)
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
            dt = render_frame(shot, t - MULAI[shot - 1],
                              os.path.join(out, "frame_%04d.png" % f))
            total_waktu += dt; n += 1
            print("FRAME", f, "shot", shot, "%.2fs" % dt,
                  "rata2 %.2fs" % (total_waktu / n), flush=True)
        print("FULL_SELESAI", awal, akhir, "rata2 %.2fs/frame"
              % (total_waktu / max(1, n)), flush=True)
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

if PILIH and PILIH[0] in ("contoh", "contoh10", "full", "qa"):
    main_animasi()
