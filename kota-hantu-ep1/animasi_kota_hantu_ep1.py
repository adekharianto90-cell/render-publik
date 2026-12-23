#!/usr/bin/env python3
"""Animasi Episode 1 Kota Hantu (dikembangkan dari still disetujui) 'Kota yang Hilang Jam 12' (23 Des 2026).
Karakter Pak Darto+Bima casting dari desa_gaya_asalmula.blend; set kota
hantu dibangun prosedural di script ini (aset KH_ permanen di file ini,
blend desa tidak disimpan/diubah agar tidak mengganggu produksi lain).
10 still vertikal 720x1280, malam biru gelap, teknik Guffro.
Render sebagian: -- 01 04
"""
import math, os, sys, random
import bpy
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
for p in (BASE, os.path.join(BASE, "..", "desa-tetap"),
          os.path.expanduser("~/workspace/desa-tetap")):
    if os.path.isdir(p):
        sys.path.insert(0, os.path.abspath(p))
import gaya_asalmula as G

OUT = os.environ.get("OUTDIR", os.path.join(BASE, "stills-kota-hantu-ep1"))
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = int(os.environ.get("SAMPLES", "16"))
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.04
scene.cycles.use_light_tree = False
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.render.resolution_x = int(os.environ.get('RES_X', '720'))
scene.render.resolution_y = int(os.environ.get('RES_Y', '1280'))
scene.render.resolution_percentage = 100
scene.render.fps = 24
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

# ---------- dunia malam ----------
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

# ---------- material ----------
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
 "dinding1": G.mat_brick("KH_bata", (0.42, 0.24, 0.17), (0.36, 0.20, 0.15),
                         (0.45, 0.42, 0.38)),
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
 "lumut": G.mat_noise("KH_lumut", (0.18, 0.34, 0.16), (0.10, 0.20, 0.10), 5),
 "sepia": G.mat("KH_sepia", (0.72, 0.58, 0.38), 0.9),
 "hitam": G.mat("KH_hitam", (0.05, 0.05, 0.06), 0.8),
 "bulan": emisi("KH_bulan_purnama", (0.92, 0.95, 1.0), 2.4),
 "mata_merah": emisi("KH_mata_merah", (1.0, 0.06, 0.04), 9.0),
 "hantu": tembus("KH_hantu", (0.72, 0.85, 1.0), 0.34, 0.55),
 "kabut": tembus("KH_kabut", (0.62, 0.72, 0.88), 0.020, 0.02),
 "uap": tembus("KH_uap", (0.95, 0.97, 1.0), 0.30, 0.25),
 "teh": emisi("KH_teh", (0.85, 0.45, 0.12), 0.35),
 "emas_tua": G.mat("KH_kunci", (0.62, 0.44, 0.16), 0.45),
 # papan evakuasi buluk 30 tahun (revisi 23 Des: "buat jadi buluk")
 "papan_buluk": G.mat_noise("KH_papan_buluk", (0.62, 0.56, 0.45),
                            (0.40, 0.36, 0.28), 3.5),
 "merah_pudar": G.mat_noise("KH_merah_pudar", (0.50, 0.20, 0.14),
                            (0.34, 0.16, 0.11), 4),
 "huruf_pudar": G.mat("KH_huruf_pudar", (0.78, 0.72, 0.60), 0.9),
 "huruf_gelap": G.mat("KH_huruf_gelap", (0.16, 0.13, 0.10), 0.9),
 "karat_tua": G.mat_noise("KH_karat_tua", (0.38, 0.20, 0.10),
                          (0.22, 0.12, 0.07), 6),
 "cat_kelupas": G.mat_noise("KH_cat_kelupas", (0.48, 0.38, 0.26),
                            (0.32, 0.24, 0.16), 5),
 "lumpur": G.mat_noise("KH_lumpur", (0.30, 0.23, 0.15),
                       (0.18, 0.14, 0.09), 5),
}

# registri objek yang digerakkan engine animasi (lampu berkedip horor dll)
LAMPU = []; JENDELA = []; KABUT_OBJS = []; UAP = []; MATA = []
SILUET = []; KURSI = []; SENTER = {}; SPOT = {}; JARUM = {}
RODA_KERETA = []; KERETA = {"root": None}; KUNCI = None
LINGKAR_FOTO = None
_seed = [100]
def seed_baru():
    _seed[0] += 1
    return _seed[0]
def klon_emisi(mat, kuat):
    m = mat.copy()
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Emission Strength"].default_value = kuat
    return m, bs
def daftar_cahaya(daftar, obj, mat_nyala, kuat_emisi, grup_nama, x, y,
                  light=None, energi=0.0, tag=""):
    m, bs = klon_emisi(mat_nyala, kuat_emisi)
    obj.data.materials[0] = m
    daftar.append({"obj": obj, "mat": m, "bs": bs, "emisi": kuat_emisi,
                   "grup": grup_nama, "x": x, "y": y, "light": light,
                   "energi": energi, "seed": seed_baru(), "tag": tag})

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
    # scale di script ini = setengah ukuran; kubus satuan G.box = ukuran penuh
    return G.box("KH_b", parent, loc, tuple(v * 2 for v in scale), mat, rot)
def cyl(parent, loc, r, d, mat, rot=(0, 0, 0), scale=(1, 1, 1)):
    return G.cyl("KH_c", parent, loc, r, d, mat, rot, scale)
def sph(parent, loc, scale, mat):
    return G.sphere("KH_s", parent, loc, scale, mat, 20)
def teks(parent, isi_teks, loc, ukuran, mat, rot=(math.radians(90), 0, 0),
         align='CENTER'):
    cu = bpy.data.curves.new("KH_teks", 'FONT')
    cu.body = isi_teks; cu.size = ukuran; cu.align_x = align
    cu.align_y = 'CENTER'; cu.extrude = 0.012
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
def hadap(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))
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

# ---------- pembangun aset kota ----------
def tanah_jalan(r, panjang=90, lebar_jalan=6.4):
    box(r, (0, 0, -0.06), (70, panjang / 2, 0.05), M["tanah"])
    box(r, (0, 0, 0.0), (lebar_jalan / 2, panjang / 2, 0.03), M["aspal"])
    for sx in (-1, 1):
        box(r, (sx * (lebar_jalan / 2 + 0.55), 0, 0.035),
            (0.55, panjang / 2, 0.05), M["trotoar"])
    for i in range(-int(panjang / 2) + 2, int(panjang / 2) - 1, 4):
        box(r, (0, i, 0.045), (0.09, 0.85, 0.012), M["marka"])

def gedung(r, x, y, lebar, dalam, tinggi, mat, jendela_nyala=0.0,
           papan=False, atap=True):
    box(r, (x, y, tinggi / 2), (lebar / 2, dalam / 2, tinggi / 2), mat)
    if atap:
        box(r, (x, y, tinggi + 0.16), (lebar / 2 + 0.25, dalam / 2 + 0.25, 0.16),
            M["atap"])
    sisi = -1 if x > 0 else 1
    muka_x = x + sisi * (lebar / 2 + 0.03)
    kolom = max(2, int(dalam // 1.7))
    lantai = max(1, int(tinggi // 2.6))
    for f in range(lantai):
        for c in range(kolom):
            wy = y - dalam / 2 + (c + 0.5) * dalam / kolom
            wz = 1.5 + f * 2.6
            if wz > tinggi - 0.7:
                continue
            nyala = random.random() < jendela_nyala
            _jw = box(r, (muka_x, wy, wz), (0.035, 0.42, 0.58),
                      M["jendela_nyala"] if nyala else M["kaca"])
            if nyala or r.name in ("KH_s08", "KH_s09"):
                daftar_cahaya(JENDELA, _jw, M["jendela_nyala"], 3.2,
                              r.name, muka_x, wy,
                              tag="jendela" if nyala else "jendela_mati")
            if papan and random.random() < 0.45:
                box(r, (muka_x + sisi * 0.05, wy, wz), (0.03, 0.55, 0.11),
                    M["papan"], rot=(0, 0, random.uniform(-0.35, 0.35)))
    box(r, (muka_x, y, 0.95), (0.04, 0.5, 0.95), M["kayu"])

def deret_gedung(r, nyala=0.0, papan=False, y0=-34, y1=38):
    mats = [M["dinding1"], M["dinding2"], M["dinding3"]]
    for sx in (-1, 1):
        y = y0
        while y < y1:
            dalam = random.uniform(6, 10)
            tinggi = random.choice([4.5, 6, 7.5, 9, 12, 15])
            lebar = random.uniform(6, 9)
            gedung(r, sx * (4.6 + lebar / 2), y + dalam / 2, lebar, dalam,
                   tinggi, random.choice(mats), nyala, papan)
            y += dalam + random.uniform(0.4, 1.4)

def lampu_jalan(r, x, y, nyala=True, energi=55):
    cyl(r, (x, y, 2.1), 0.07, 4.2, M["besi"])
    arah = -1 if x > 0 else 1
    cyl(r, (x + arah * 0.55, y, 4.22), 0.045, 1.15, M["besi"],
        rot=(0, math.radians(90), 0))
    bohlam = sph(r, (x + arah * 1.1, y, 4.12), (0.20, 0.20, 0.15),
                 M["lampu_nyala"] if nyala else M["lampu_mati"])
    o = cahaya("KH_lampu", (x + arah * 1.1, y, 4.0),
               energi if nyala else 0.0)
    o.parent = r
    daftar_cahaya(LAMPU, bohlam, M["lampu_nyala"], 6.0, r.name, x, y,
                  light=o, energi=max(energi, 42.0),
                  tag="lampu" if nyala else "lampu_mati")

def deret_lampu(r, y0=-30, y1=34, pola=None):
    i = 0
    y = y0
    while y <= y1:
        for sx in (-3.95, 3.95):
            nyala = True if pola is None else pola(i, sx)
            lampu_jalan(r, sx, y, nyala, 42 if nyala else 0)
        y += 8; i += 1

def kabut(r, n=16, x0=-9, x1=9, y0=-30, y1=34, z=1.0):
    for _ in range(n):
        o = sph(r, (random.uniform(x0, x1), random.uniform(y0, y1),
                z + random.uniform(-0.3, 0.9)),
            (random.uniform(1.8, 3.4), random.uniform(1.3, 2.4), 0.18),
            M["kabut"])
        o.visible_shadow = False
        KABUT_OBJS.append((o, tuple(o.location), seed_baru()))

def bulan_purnama(r, loc=(-16, 52, 26), rj=3.2):
    sph(r, loc, (rj, rj, rj), M["bulan"])

def mobil(r, x, y, rot, warna):
    root = G.empty("KH_mobil", r, (x, y, 0))
    root.rotation_euler = (0, 0, math.radians(rot))
    mat = G.mat("KH_mobil_" + str(abs(hash(warna)) % 9999), warna, 0.6)
    box(root, (0, 0, 0.55), (0.85, 2.0, 0.34), mat)
    box(root, (0, -0.1, 1.08), (0.76, 1.05, 0.34), M["kaca"])
    box(root, (0, -0.1, 1.45), (0.80, 1.10, 0.05), mat)
    for wx in (-0.82, 0.82):
        for wy in (-1.35, 1.35):
            cyl(root, (wx, wy, 0.36), 0.36, 0.22, M["hitam"],
                rot=(0, math.radians(90), 0))
            cyl(root, (wx * 1.02, wy, 0.36), 0.17, 0.24, M["besi"],
                rot=(0, math.radians(90), 0))
    for wx in (-0.55, 0.55):
        sph(root, (wx, -2.02, 0.62), (0.16, 0.05, 0.13), M["lampu_mati"])
    return root

def siluet_hantu(r, x, y, rot=180, skala=1.0):
    root = G.empty("KH_siluet", r, (x, y, 0))
    root.rotation_euler = (0, 0, math.radians(rot))
    root.scale = (skala, skala, skala)
    sph(root, (0, 0, 1.42), (0.34, 0.32, 0.38), M["hantu"])
    cyl(root, (0, 0, 0.72), 0.34, 1.05, M["hantu"], scale=(1, 0.82, 1))
    sph(root, (0, 0, 0.22), (0.40, 0.34, 0.24), M["hantu"])
    for sx in (-1, 1):
        sph(root, (0.12 * sx, -0.30, 1.48), (0.045, 0.03, 0.07), M["hitam"])
    SILUET.append((root, tuple(root.location), seed_baru()))
    return root

def senter(parent, loc, arah_deg):
    root = G.empty("KH_senter", parent, loc)
    root.rotation_euler = (0, 0, math.radians(arah_deg))
    cyl(root, (0, -0.02, 0), 0.055, 0.26, M["merah"],
        rot=(math.radians(90), 0, 0))
    G.cone("KH_kepala_senter", root, (0, -0.16, 0), 0.075, 0.045, 0.09,
           M["putih"], rot=(math.radians(-90), 0, 0))
    _sb = sph(root, (0, -0.21, 0), (0.045, 0.02, 0.045), M["lampu_nyala"])
    daftar_cahaya(JENDELA, _sb, M["lampu_nyala"], 6.0,
                  parent.name if parent else "", 0, 0, tag="senter")
    SENTER[parent.name if parent else ""] = (root, tuple(root.location))
    return root

def spot_senter(r, dari, ke, energi=650):
    d = bpy.data.lights.new("KH_spot", 'SPOT')
    d.energy = energi; d.color = (1.0, 0.92, 0.78)
    d.spot_size = math.radians(36); d.spot_blend = 0.55
    o = bpy.data.objects.new("KH_spot", d); o.location = dari
    o.rotation_euler = (Vector(ke) - Vector(dari)).to_track_quat(
        "-Z", "Y").to_euler()
    scene.collection.objects.link(o); o.parent = r
    SPOT[r.name] = o
    return o

def teks_barat(parent, isi_teks, loc, ukuran, mat, miring=0.0):
    from mathutils import Matrix
    o = teks(parent, isi_teks, loc, ukuran, mat, rot=(0, 0, 0))
    # lokal X-> -Y (arah baca), Y-> +Z (atas), Z-> -X (normal ke barat);
    # miring>0: sisi +Y papan melorot turun (papan lapuk miring)
    c, s = math.cos(miring), math.sin(miring)
    o.matrix_world = Matrix(((0, 0, -1, loc[0]), (-c, s, 0, loc[1]),
                             (s, c, 0, loc[2]), (0, 0, 0, 1)))
    return o

PILIH = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def render(nama):
    if PILIH and nama[5:7] not in PILIH:
        return
    bpy.context.view_layer.update()
    scene.render.filepath = os.path.join(OUT, nama)
    bpy.ops.render.render(write_still=True)
    print("STILL", nama, flush=True)

# ================= SHOT 1 diorama =================
r = grup_baru("s01"); tanah_jalan(r, 110)
deret_gedung(r, nyala=0.05, papan=True, y0=-44, y1=48)
for sx in (-1, 1):  # blok belakang agar kota terasa 500 hektar
    for i in range(26):
        x = sx * random.uniform(17, 42); y = random.uniform(-48, 52)
        h = random.uniform(5, 22)
        box(r, (x, y, h / 2), (random.uniform(3, 6), random.uniform(3, 6),
                               h / 2),
            random.choice([M["dinding1"], M["dinding2"], M["dinding3"]]))
deret_lampu(r, -36, 40)
kabut(r, 22, -16, 16, -42, 46, 1.4)
bulan_purnama(r)
tampil_grup({"s01"}); tampil_karakter(False, False)
bidik((15, -46, 30), (-2, 6, 0), lens=30, energi=0)
render("shot-01.png")

# ================= SHOT 2 gerbang =================
r = grup_baru("s02"); tanah_jalan(r, 80)
deret_gedung(r, nyala=0.22, papan=True, y0=-6, y1=40)
deret_lampu(r, -2, 34)
for sx in (-1, 1):  # gerbang kota
    box(r, (sx * 4.3, 3.2, 2.6), (0.55, 0.55, 2.6), M["dinding1"])
    box(r, (sx * 4.3, 3.2, 5.35), (0.75, 0.75, 0.18), M["atap"])
box(r, (0, 3.2, 5.0), (4.9, 0.42, 0.62), M["kayu"])
teks(r, "SELAMAT DATANG", (0, 2.74, 5.0), 0.62, M["putih"])
mobil(r, -2.2, 10.5, 8, (0.45, 0.16, 0.12))
mobil(r, 2.4, 18, -6, (0.16, 0.28, 0.42))
kabut(r, 10, -8, 8, 4, 34)
bulan_purnama(r, (-13, 48, 24))
tampil_grup({"s02"}); tampil_karakter()
taruh(darto, -0.85, 0.4, 0); G.gerak_jalan(darto, 0.38, expr="kaget")
taruh(bima, 0.75, 0.9, 0); G.gerak_jalan(bima, 0.42, expr="kaget")
senter(r, (-1.25, -0.15, 1.12), 0)
spot_senter(r, (-1.25, -0.3, 1.12), (-0.6, -9, 0.2), 500)
bidik((0.4, -8.6, 3.4), (0, 6.5, 2.2), lens=31, energi=42)
render("shot-02.png")

# ================= SHOT 3 jam balai kota =================
r = grup_baru("s03"); tanah_jalan(r, 60)
# menara jam di ujung jalan
box(r, (0, 13, 5.5), (3.4, 2.2, 5.5), M["dinding2"])
box(r, (0, 13, 11.4), (3.8, 2.6, 0.45), M["atap"])
G.cone("KH_atap_menara", r, (0, 13, 13.6), 3.4, 0.0, 3.6, M["atap"],
       scale=(1, 0.72, 1))
# muka jam: permukaan depan y=10.45; penanda/angka/jarum di depannya
cyl(r, (0, 10.56, 8.6), 2.05, 0.22,
    emisi("KH_muka_jam", (0.92, 0.90, 0.82), 0.35),
    rot=(math.radians(90), 0, 0))
cyl(r, (0, 10.74, 8.6), 2.22, 0.14, M["karat"], rot=(math.radians(90), 0, 0))
for i in range(12):  # penanda jam, menempel di depan muka (tidak tertanam)
    a = math.radians(i * 30)
    box(r, (1.80 * math.sin(a), 10.405, 8.6 + 1.80 * math.cos(a)),
        (0.075 if i % 3 == 0 else 0.045, 0.035,
         0.20 if i % 3 == 0 else 0.12), M["hitam"], rot=(0, a, 0))
for angka, a_deg in (("12", 0), ("3", 90), ("6", 180), ("9", 270)):
    a = math.radians(a_deg)
    teks(r, angka, (1.42 * math.sin(a), 10.42, 8.6 + 1.42 * math.cos(a)),
         0.44, M["hitam"])
def jarum(nama, sudut_deg, panjang, lebar, mat, y, ekor=0.30):
    """Jarum jam berporos di (0, y, 8.6): pivot empty, badan menunjuk +Z
    lokal, pivot.rotation_euler.y = sudut (positif searah jarum jam dari
    kamera; animasi menguranginya = bergerak MUNDUR dari 11:56)."""
    pivot = G.empty("KH_jarum_" + nama, r, (0, y, 8.6))
    total = panjang + ekor
    geser = (panjang - ekor) / 2
    box(pivot, (0, 0, geser), (lebar / 2, 0.035, total / 2), mat)
    G.cone("KH_ujung_jarum", pivot, (0, 0, panjang + 0.13),
           lebar * 0.62, 0.0, 0.30, mat, scale=(1, 0.30, 1))
    pivot.rotation_euler = (0, math.radians(sudut_deg), 0)
    JARUM[nama] = (pivot, sudut_deg)
    return pivot
# pukul 11:56 — jarum pendek hampir di 12, jarum panjang di angka 11,2
jarum("jam", -2, 1.02, 0.21, M["hitam"], 10.35)            # jarum jam (pendek, tebal)
jarum("menit", -24, 1.52, 0.125, M["hitam"], 10.305)         # jarum menit (panjang)
jarum("detik", 150, 1.62, 0.05, M["merah"], 10.27, ekor=0.38)  # jarum detik merah
cyl(r, (0, 10.33, 8.6), 0.17, 0.20, M["hitam"],     # poros tengah
    rot=(math.radians(90), 0, 0))
sph(r, (0, 10.21, 8.6), (0.085, 0.05, 0.085), M["merah"])
teks(r, "BALAI KOTA", (0, 10.72, 4.6), 0.72, M["putih"])
for sx in (-1, 1):
    gedung(r, sx * 8.5, 12, 7, 9, 8, M["dinding1"], 0.15, True)
deret_lampu(r, -8, 8)
kabut(r, 8, -8, 8, -4, 12)
tampil_grup({"s03"}); tampil_karakter(True, False)
taruh(darto, 1.12, 0.0, hadap(2.55, 2.2, -1, -6))
G.gerak_menunjuk(darto, 0.35, "kaget")
bidik((-1.0, -7.4, 2.6), (0.2, 11.5, 6.2), lens=30, energi=55)
render("shot-03.png")

# ================= SHOT 4 warung teh =================
r = grup_baru("s04"); tanah_jalan(r, 50)
deret_gedung(r, nyala=0.18, papan=True, y0=-14, y1=22)
deret_lampu(r, -10, 18)
# warung tepi jalan kiri
wx, wy = -5.6, 4.0
box(r, (wx, wy, 1.35), (1.7, 2.4, 1.35), M["kayu"])
box(r, (wx + 0.4, wy, 3.05), (2.3, 2.9, 0.10), M["atap"],
    rot=(0, math.radians(10), 0))
_wj = box(r, (wx + 1.72, wy, 1.55), (0.06, 2.25, 0.95), emisi("KH_jendela_warung", (1.0, 0.72, 0.32), 1.1))
daftar_cahaya(JENDELA, _wj, M["jendela_nyala"], 1.35, r.name, wx + 1.72, wy,
              tag="warung")
teks(r, "WARUNG", (wx + 1.78, wy, 2.72), 0.5, M["putih"],
     rot=(math.radians(90), 0, math.radians(90)))
box(r, (wx + 2.15, wy, 0.92), (0.55, 2.2, 0.07), M["papan"])   # meja
for dy in (-1.5, 0, 1.5):
    cyl(r, (wx + 2.15, wy + dy, 0.45), 0.06, 0.9, M["kayu"])
    _kursi = G.empty("KH_kursi", r, (wx + 2.95, wy + dy, 0))
    cyl(_kursi, (0, 0, 0.28), 0.30, 0.09, M["kayu"])  # kursi
    cyl(_kursi, (0, 0, 0.14), 0.05, 0.28, M["kayu"])
    KURSI.append((_kursi, tuple(_kursi.location)))
# gelas teh + uap + piring + radio
for dy in (-1.1, 0.2, 1.3):
    cyl(r, (wx + 2.15, wy + dy, 1.06), 0.13, 0.20, M["putih"])
    cyl(r, (wx + 2.15, wy + dy, 1.17), 0.115, 0.025, M["teh"])
    for k in range(3):
        _u = sph(r, (wx + 2.15 + 0.07 * math.sin(k * 2.1), wy + dy,
                     1.38 + k * 0.30), (0.11 + k * 0.05,) * 2 + (0.16,),
                 M["uap"])
        UAP.append((_u, tuple(_u.location), tuple(_u.scale), k))
cyl(r, (wx + 2.15, wy - 0.45, 1.0), 0.30, 0.05, M["putih"])
box(r, (wx + 2.1, wy + 1.95, 1.22), (0.30, 0.48, 0.26), M["karat"])
cyl(r, (wx + 1.78, wy + 1.95, 1.22), 0.16, 0.05, M["hitam"],
    rot=(0, math.radians(90), 0))
cyl(r, (wx + 2.1, wy + 2.25, 1.85), 0.018, 1.1, M["besi"],
    rot=(math.radians(24), 0, 0))
_rd = sph(r, (wx + 1.76, wy + 1.62, 1.38), (0.035, 0.09, 0.05),
          M["jendela_nyala"])
daftar_cahaya(JENDELA, _rd, M["jendela_nyala"], 2.6, r.name, wx, wy,
              tag="radio")
siluet_hantu(r, wx + 1.05, wy - 0.6, 90, 0.98)   # penjual bayangan
cahaya("KH_warung", (wx + 2.6, wy, 2.4), 70)
bpy.context.scene.objects[-1].parent = r
kabut(r, 7, -4, 8, 7, 18)
tampil_grup({"s04"}); tampil_karakter()
taruh(darto, -1.5, 0.9, hadap(-0.9, 1.4, 2.5, -6))
G.gerak_menunjuk(darto, 0.35, "kaget")
taruh(bima, -1.9, 2.5, hadap(0.75, 2.2, 2.5, -6))
G.gerak_kaget(bima, 0.42)
bidik((2.9, -4.4, 2.6), (-3.4, 4.2, 1.5), lens=31, energi=45)
render("shot-04.png")

# ================= SHOT 5 kereta hantu =================
r = grup_baru("s05"); tanah_jalan(r, 50)
# rel melintang di y=7, bantalan + dua rel baja
box(r, (0, 7, 0.10), (26, 1.55, 0.10), M["karat"])
for x in range(-24, 25, 2):
    box(r, (x, 7, 0.24), (0.55, 1.25, 0.07), M["kayu"])
for dy in (-0.75, 0.75):
    box(r, (0, 7 + dy, 0.36), (26, 0.09, 0.10), M["besi"])
# peron + papan stasiun
box(r, (0, 10.6, 0.45), (16, 1.5, 0.45), M["trotoar"])
gedung(r, 0, 16.5, 15, 5, 6.5, M["dinding2"], 0.3, False)
teks(r, "STASIUN", (0, 13.9, 5.4), 0.95, M["putih"])
# kereta: loko + 2 gerbong, jendela menyala, siluet penumpang
def gerbong(cx, loko=False):
    root = G.empty("KH_gerbong", KERETA["root"], (cx, 0, 0))
    box(root, (0, 0, 1.95), (4.4, 1.35, 1.25), M["hijau"] if not loko
        else M["merah"])
    box(root, (0, 0, 3.32), (4.55, 1.45, 0.14), M["besi"])
    box(root, (0, 0, 0.62), (4.3, 1.2, 0.30), M["hitam"])
    for wx in (-3.4, -1.7, 0, 1.7, 3.4):
        _jw = box(root, (wx, -1.38, 2.35), (0.55, 0.05, 0.62),
                  M["jendela_nyala"])
        daftar_cahaya(JENDELA, _jw, M["jendela_nyala"], 3.2, r.name,
                      cx + wx, 7, tag="kereta")
        if not loko and abs(wx) > 0.1:
            sph(root, (wx, -1.44, 2.32), (0.30, 0.04, 0.42), M["hitam"])
    for wx in (-3.2, 3.2):
        for wy in (-0.75, 0.75):
            # roda di rel (y=7+-0.75 dunia), poros sejajar Y; jari-jari
            # di sisi luar agar putaran terbaca; berputar v/r pada poros
            poros = G.empty("KH_poros_roda", root, (wx, wy, 0.42))
            cyl(poros, (0, 0, 0), 0.42, 0.16, M["hitam"],
                rot=(math.radians(90), 0, 0))
            luar = 0.10 if wy > 0 else -0.10
            for _a in (0, 60, 120):
                box(poros, (0, luar, 0), (0.36, 0.022, 0.05), M["marka"],
                    rot=(0, math.radians(_a), 0))
            cyl(poros, (0, luar, 0), 0.11, 0.06, M["karat"],
                rot=(math.radians(90), 0, 0))
            RODA_KERETA.append(poros)
    if loko:
        cyl(root, (3.6, 0, 3.75), 0.34, 0.8, M["hitam"])
        _hl = sph(root, (4.45, 0, 2.2), (0.10, 0.34, 0.34),
                  M["lampu_nyala"])
        daftar_cahaya(JENDELA, _hl, M["lampu_nyala"], 6.0, r.name,
                      cx + 4.45, 7, tag="loko")
        _lc = cahaya("KH_loko", (cx + 5.2, 7, 2.2), 90)
        _lc.parent = KERETA["root"]
        _lc.location = (cx + 5.2, 0, 2.2)
    return root
KERETA["root"] = G.empty("KH_kereta", r, (0, 7, 0))
gerbong(-9.6); gerbong(0); gerbong(9.6, loko=True)
deret_lampu(r, -12, -4)
kabut(r, 9, -14, 14, -6, 13)
bulan_purnama(r, (14, 44, 25))
tampil_grup({"s05"}); tampil_karakter()
taruh(darto, -0.65, -1.9, hadap(-1.7, -1.6, 1.5, -9))
G.gerak_kaget(darto, 0.35)
taruh(bima, 0.75, -1.4, hadap(0.2, -1.1, 1.5, -9))
G.gerak_menunjuk(bima, 0.40, "kaget")
bidik((1.7, -7.8, 2.9), (-0.8, 7.5, 2.3), lens=30, energi=48)
render("shot-05.png")

# ================= SHOT 6 foto 1996 =================
r = grup_baru("s06"); tanah_jalan(r, 44)
box(r, (0, 6.2, 2.6), (5.2, 0.35, 2.6), M["dinding2"])       # dinding stasiun
box(r, (0, 6.2, 5.45), (5.6, 0.7, 0.28), M["atap"])
teks(r, "STASIUN", (0, 5.78, 4.72), 0.62, M["putih"])
# bingkai foto besar
box(r, (-0.7, 5.80, 2.55), (2.05, 0.09, 1.42), M["kayu"])
box(r, (-0.7, 5.74, 2.55), (1.88, 0.06, 1.26), M["sepia"])
# jalan + gedung mini di dalam foto
box(r, (-0.7, 5.68, 1.78), (1.8, 0.04, 0.42), M["trotoar"])
for gx, gh in ((-2.15, 0.95), (-1.55, 1.25), (0.25, 1.1), (0.85, 0.8)):
    box(r, (gx, 5.68, 2.15 + gh / 2), (0.26, 0.04, gh / 2), M["karat"])
# warga berfoto: kepala bulat + badan, satu dilingkari merah
for i, fx in enumerate((-1.95, -1.45, -0.95, -0.45, 0.05, 0.55)):
    sph(r, (fx, 5.66, 2.52), (0.20, 0.05, 0.22), M["putih"])
    box(r, (fx, 5.67, 2.08), (0.17, 0.04, 0.24),
        [M["merah"], M["hijau"], M["kayu"], M["besi"], M["atap"],
         M["dinding1"]][i])
    for sx in (-1, 1):
        sph(r, (fx + 0.07 * sx, 5.60, 2.56), (0.028, 0.02, 0.04), M["hitam"])
LINGKAR_FOTO = cyl(r, (-0.45, 5.70, 2.42), 0.40, 0.03, M["merah"],
                   rot=(math.radians(90), 0, 0))
teks(r, "1996", (0.95, 5.66, 1.52), 0.42, M["hitam"])
siluet_hantu(r, -3.2, 4.4, 165, 1.0)      # bayangan penjual di sisi
deret_lampu(r, -10, -2)
kabut(r, 0, -7, 7, 2, 5)
tampil_grup({"s06"}); tampil_karakter()
taruh(darto, 0.35, 0.9, hadap(1.85, 0.9, -1, -6))
G.gerak_menunjuk(darto, 0.35, "kaget")
taruh(bima, 0.85, 1.3, hadap(2.9, 1.7, -1, -6))
G.gerak_kaget(bima, 0.42)
bidik((-1.9, -5.6, 2.8), (0.2, 5.8, 2.4), lens=30, energi=52)
render("shot-06.png")

# ================= SHOT 7 papan evakuasi =================
r = grup_baru("s07"); tanah_jalan(r, 50)
deret_gedung(r, nyala=0.12, papan=True, y0=-12, y1=24)
for ly in (-10, -2, 6, 14):         # tiang kanan y=6 dilewati: menutup huruf
    for sx in (-3.95, 3.95):
        if not (ly == 6 and sx > 0):
            lampu_jalan(r, sx, ly, True, 42)
# papan pengumuman besar tepi jalan kanan — BULUK 30 tahun (revisi pengguna):
# cat mengelupas, karat tepi+baut, lumut, miring melorot, retak, huruf pudar;
# kata kunci EVAKUASI + BENDUNGAN RETAK tetap terbaca
px, py = 4.35, 5.0
MIRING = 0.085                      # ~5 derajat, sisi +Y melorot turun
def mz(y):                          # geser z mengikuti kemiringan papan
    return -math.tan(MIRING) * (y - py)
acak = random.Random(30)
# tiang berkarat: kiri tegak, kanan bengkok mengikuti papan melorot
cyl(r, (px, py - 1.7, 1.5), 0.09, 3.0, M["karat_tua"])
cyl(r, (px, py + 1.78, 1.42), 0.09, 2.9, M["karat_tua"],
    rot=(-MIRING * 1.6, 0, 0))
for dy in (-1.7, 1.7):             # lumut + lumpur di kaki tiang
    for _ in range(5):
        sph(r, (px + acak.uniform(-0.22, 0.1), py + dy + acak.uniform(-0.25, 0.25),
                acak.uniform(0.05, 0.35)), (0.16, 0.20, 0.12),
            M["lumut"] if acak.random() < 0.6 else M["lumpur"])
# badan papan kotor miring + pita merah pudar
box(r, (px, py, 2.75), (0.10, 2.25, 1.35), M["papan_buluk"],
    rot=(-MIRING, 0, 0))
box(r, (px - 0.07, py, 3.78), (0.05, 2.25, 0.34), M["merah_pudar"],
    rot=(-MIRING, 0, 0))
# bingkai karat di sekeliling tepi depan (segmen putus-putus, tidak rapi)
for i in range(9):
    y = py - 2.05 + i * 0.52
    if acak.random() < 0.85:
        box(r, (px - 0.12, y, 4.06 + mz(y)), (0.035, 0.27, 0.07),
            M["karat_tua"], rot=(-MIRING, 0, 0))
    if acak.random() < 0.9:
        box(r, (px - 0.12, y, 1.46 + mz(y)), (0.035, 0.27, 0.09),
            M["karat_tua"], rot=(-MIRING, 0, 0))
for i in range(6):
    z = 1.65 + i * 0.5
    box(r, (px - 0.12, py - 2.2, z + mz(py - 2.2)), (0.035, 0.07, 0.27),
        M["karat_tua"], rot=(-MIRING, 0, 0))
    if i != 2:                      # satu segmen kanan hilang (lapuk)
        box(r, (px - 0.12, py + 2.2, z + mz(py + 2.2)), (0.035, 0.07, 0.27),
            M["karat_tua"], rot=(-MIRING, 0, 0))
# huruf pudar mengikuti kemiringan papan
teks_barat(r, "EVAKUASI", (px - 0.14, py, 3.78), 0.52, M["huruf_pudar"],
           miring=MIRING)
teks_barat(r, "BENDUNGAN RETAK", (px - 0.13, py, 3.12), 0.40,
           M["huruf_gelap"], miring=MIRING)
teks_barat(r, "KEMBALI BESOK PAGI", (px - 0.13, py, 2.52), 0.40,
           M["merah_pudar"], miring=MIRING)
for i in range(4):  # daftar nama belum kembali, pudar + sebagian tertutup
    y = py - 1.2 + (i % 2) * 2.0
    box(r, (px - 0.12, y, 1.95 - (i // 2) * 0.42 + mz(y)),
        (0.03, 0.72, 0.07), M["huruf_gelap"], rot=(-MIRING, 0, 0))
# baut karat + lelehan karat ke bawah; satu baut hilang tinggal lubang
for by, bz in ((-2.0, 3.95), (0.0, 3.98), (2.0, 3.92),
               (-2.0, 1.62), (2.0, 1.60)):
    cyl(r, (px - 0.14, py + by, bz + mz(py + by)), 0.075, 0.07,
        M["karat_tua"], rot=(0, math.radians(90), 0))
    box(r, (px - 0.125, py + by, bz - 0.42 + mz(py + by)),
        (0.02, 0.055, 0.42), M["karat"], rot=(-MIRING, 0, 0))
cyl(r, (px - 0.12, py + 0.1, 1.60), 0.06, 0.05, M["hitam"],
    rot=(0, math.radians(90), 0))   # lubang baut hilang
# cat mengelupas: bercak pipih di tepi/sudut/pita merah/bawah, menjauhi
# tengah kata kunci; sedikit menyentuh ujung huruf baris ketiga saja
for _ in range(46):
    zona = acak.random()
    if zona < 0.35:                 # tepi atas/bawah
        y = py + acak.uniform(-2.2, 2.2)
        z = acak.choice([acak.uniform(3.92, 4.08), acak.uniform(1.42, 1.72)])
    elif zona < 0.55:               # pita merah, di sela huruf EVAKUASI
        y = py + acak.choice([acak.uniform(-2.2, -1.55),
                              acak.uniform(1.55, 2.2)])
        z = acak.uniform(3.5, 4.05)
    elif zona < 0.75:               # sisi kiri/kanan
        y = py + acak.choice([acak.uniform(-2.25, -1.95),
                              acak.uniform(1.95, 2.25)])
        z = acak.uniform(1.6, 3.4)
    else:                           # area daftar nama bawah
        y = py + acak.uniform(-2.1, 2.1)
        z = acak.uniform(1.45, 2.25)
    sph(r, (px - 0.115, y, z + mz(y)),
        (0.025, acak.uniform(0.10, 0.30), acak.uniform(0.06, 0.18)),
        acak.choice([M["cat_kelupas"], M["karat"], M["karat_tua"],
                     M["lumpur"]]))
# retak diagonal dari sudut kanan bawah + sudut kiri atas
for i in range(5):
    y = py + 2.15 - i * 0.30
    box(r, (px - 0.13, y, 1.52 + i * 0.24 + mz(y)), (0.02, 0.20, 0.028),
        M["hitam"], rot=(-MIRING - 0.65, 0, 0))
for i in range(3):
    y = py - 2.15 + i * 0.28
    box(r, (px - 0.13, y, 4.02 - i * 0.20 + mz(y)), (0.02, 0.18, 0.025),
        M["hitam"], rot=(-MIRING + 0.6, 0, 0))
# lumut rumpun kecil di tepi bawah + sudut, tidak menutup kata kunci
for _ in range(26):
    y = py + acak.uniform(-2.25, 2.25)
    z = acak.uniform(1.40, 1.78) if acak.random() < 0.75 else \
        acak.uniform(1.8, 2.3)
    if z > 1.8:
        y = py + acak.choice([acak.uniform(-2.25, -1.9),
                              acak.uniform(1.9, 2.25)])
    sph(r, (px - 0.13, y, z + mz(y)),
        (0.045, acak.uniform(0.12, 0.26), acak.uniform(0.08, 0.16)),
        M["lumut"])
# rambatan tanaman di tiang kiri naik ke sudut papan
for i in range(7):
    y = py - 1.78 + 0.05 * math.sin(i * 1.7)
    cyl(r, (px - 0.10, y, 0.35 + i * 0.34), 0.022, 0.38, M["lumut"],
        rot=(0.25 * math.sin(i * 2.0), 0, 0))
    sph(r, (px - 0.13, y - 0.18 + acak.uniform(-0.08, 0.08), 0.45 + i * 0.34),
        (0.04, 0.10, 0.08), M["lumut"])
# serpihan papan lapuk jatuh bersandar di kaki tiang kanan
box(r, (px - 0.38, py + 1.55, 0.34), (0.05, 0.55, 0.36), M["papan_buluk"],
    rot=(0, math.radians(38), 0.3))
box(r, (px - 0.30, py + 0.9, 0.06), (0.04, 0.42, 0.05), M["karat_tua"],
    rot=(0, 0, 0.7))
# kabut latar saja, jauh dari kamera/karakter (deterministik, anti gumpalan)
for kx, ky, kz, ks in ((-5, 12, 1.3, 2.6), (2, 16, 1.6, 3.0),
                        (-7, 6, 1.1, 2.2), (0, 21, 1.9, 3.2),
                        (-4, 18, 1.2, 2.4)):
    o = sph(r, (kx, ky, kz), (ks, ks * 0.7, 0.18), M["kabut"])
    o.visible_shadow = False
tampil_grup({"s07"}); tampil_karakter()
taruh(darto, 0.9, 1.6, hadap(0.9, 1.6, -2.5, -6))
G.gerak_menunjuk(darto, 0.35, "kaget")
taruh(bima, 2.0, 2.6, hadap(2.0, 2.6, -2.5, -6))
G.gerak_kaget(bima, 0.42)
senter(r, (0.45, 1.15, 1.12), 205)
spot_senter(r, (0.45, 1.0, 1.12), (4.2, 5.0, 2.7), 550)
bidik((-2.4, -4.0, 2.8), (2.8, 5.2, 2.4), lens=30, energi=45)
render("shot-07.png")

# ================= SHOT 8 mata merah =================
r = grup_baru("s08"); tanah_jalan(r, 70)
deret_gedung(r, nyala=0.06, papan=True, y0=-10, y1=36)
# lampu padam satu-satu: dekat nyala, jauh mati
deret_lampu(r, -8, 32, pola=lambda i, sx: i < 2)
kabut(r, 18, -9, 9, 2, 34, 1.2)
bulan_purnama(r, (-14, 50, 27))
# mata merah berpasangan di kabut jauh
for ex, ey, ez in ((-2.2, 15, 1.7), (2.6, 19, 2.0), (0.2, 24, 1.6),
                   (-3.4, 27, 2.2)):
    for sx in (-1, 1):
        _mt = sph(r, (ex + 0.26 * sx, ey, ez), (0.15, 0.09, 0.17),
                  M["mata_merah"])
        MATA.append((_mt, tuple(_mt.scale), r.name, seed_baru()))
siluet_hantu(r, -2.2, 15.6, 180, 1.05)
siluet_hantu(r, 2.6, 19.6, 180, 1.1)
tampil_grup({"s08"}); tampil_karakter()
taruh(darto, -0.8, 0.2, hadap(-0.8, 0.2, 1.5, -8))
G.gerak_kaget(darto, 0.38)
taruh(bima, 0.8, 0.7, hadap(0.8, 0.7, 1.5, -8))
G.gerak_kaget(bima, 0.44)
senter(r, (-1.25, -0.25, 1.15), 168)
spot_senter(r, (-1.25, -0.4, 1.15), (-1.8, 14, 1.2), 800)
bidik((1.8, -8.4, 3.0), (-0.6, 9, 2.0), lens=30, energi=40)
render("shot-08.png")

# ================= SHOT 9 lari keluar =================
r = grup_baru("s09"); tanah_jalan(r, 70)
deret_gedung(r, nyala=0.10, papan=True, y0=2, y1=38)
deret_lampu(r, 0, 32, pola=lambda i, sx: i == 0)
for sx in (-1, 1):  # gerbang di depan (dekat kamera)
    box(r, (sx * 4.3, -4.6, 2.6), (0.55, 0.55, 2.6), M["dinding1"])
box(r, (0, -4.6, 5.0), (4.9, 0.42, 0.62), M["kayu"])
teks(r, "SELAMAT DATANG", (0, -5.06, 5.0), 0.62, M["putih"])
mobil(r, -2.3, 12, 10, (0.45, 0.16, 0.12))
kabut(r, 14, -9, 9, 0, 34, 1.2)
for ex, ey in ((-2.0, 17), (2.4, 21)):
    for sx in (-1, 1):
        _mt = sph(r, (ex + 0.2 * sx, ey, 1.8), (0.10, 0.06, 0.12),
                  M["mata_merah"])
        MATA.append((_mt, tuple(_mt.scale), r.name, seed_baru()))
tampil_grup({"s09"}); tampil_karakter()
taruh(darto, -0.75, -1.2, 0); G.gerak_jalan(darto, 0.62, expr="kaget")
taruh(bima, 0.65, -0.9, 0); G.gerak_jalan(bima, 0.66, expr="kaget")
senter(r, (-1.2, -1.7, 1.1), 0)
spot_senter(r, (-1.2, -1.85, 1.1), (-0.5, -10, 0.2), 500)
bidik((0.2, -13.2, 3.2), (0, 4, 2.1), lens=31, energi=46)
render("shot-09.png")

# ================= SHOT 10 kunci + rumah sakit =================
r = grup_baru("s10"); tanah_jalan(r, 60)
# rumah sakit di latar, satu jendela menyala
box(r, (1.5, 17, 5.0), (6.5, 2.6, 5.0), M["putih"])
box(r, (1.5, 17, 10.25), (6.9, 3.0, 0.28), M["atap"])
teks(r, "RUMAH SAKIT", (1.5, 14.32, 8.9), 0.85, M["merah"])
box(r, (1.5, 14.30, 7.55), (0.22, 0.06, 0.75), M["merah"])
box(r, (1.5, 14.30, 7.55), (0.75, 0.06, 0.22), M["merah"])
for f in range(3):
    for c in range(5):
        nyala = (f == 1 and c == 3)
        _jw = box(r, (-3.3 + c * 2.4, 14.34, 2.2 + f * 2.2),
                  (0.62, 0.06, 0.78),
                  M["jendela_nyala"] if nyala else M["kaca"])
        if nyala:
            daftar_cahaya(JENDELA, _jw, M["jendela_nyala"], 3.6, r.name,
                          -3.3 + c * 2.4, 14.34, tag="rs")
cahaya("KH_rs", (3.9, 13.2, 4.4), 65)
bpy.context.scene.objects[-1].parent = r
for sx in (-1, 1):
    gedung(r, sx * 10.5, 14, 7, 9, 9, M["dinding3"], 0.0, True)
deret_lampu(r, -6, 6, pola=lambda i, sx: False)
kabut(r, 9, -10, 10, 5, 15)
bulan_purnama(r, (-15, 48, 26))
tampil_grup({"s10"}); tampil_karakter()
taruh(bima, -1.35, -0.6, hadap(-0.55, -0.6, 0.8, -8))
G.gerak_menunjuk(bima, 0.40, "kaget")
taruh(darto, 1.35, -0.3, hadap(1.15, 0.4, 0.8, -8))
G.gerak_kaget(darto, 0.36)
# kunci warung besar di tangan terulur Bima (foreground terbaca)
kunci = G.empty("KH_kunci_root", r, (0.05, -2.9, 1.30))
kunci.scale = (1.15, 1.15, 1.15)
KUNCI = kunci
kunci.rotation_euler = (math.radians(18), 0, math.radians(-24))
cyl(kunci, (0, 0, 0.34), 0.17, 0.055, M["emas_tua"],
    rot=(math.radians(90), 0, 0))
cyl(kunci, (0, 0.01, 0.34), 0.105, 0.065, M["hitam"],
    rot=(math.radians(90), 0, 0))
box(kunci, (0, 0, -0.08), (0.045, 0.03, 0.30), M["emas_tua"])
box(kunci, (0.10, 0, -0.28), (0.10, 0.03, 0.045), M["emas_tua"])
box(kunci, (0.085, 0, -0.13), (0.085, 0.03, 0.04), M["emas_tua"])
bidik((0.7, -6.6, 2.8), (0.2, 6.5, 3.2), lens=31, energi=50)
render("shot-10.png")

print("SELESAI_STILL_KOTA_HANTU_EP1", OUT)

# ================= ENGINE ANIMASI 10 shot ±105 dtk 24fps =================
# Kamera Guffro tidak pernah diam; lampu berkedip horor tidak beraturan
# (catatan pengguna 23 Des 13:22 WIB), makin parah menjelang jam 1 lalu
# padam satu-satu. Mode: -- contoh | full [frame_awal frame_akhir] |
# qa <detik global...> ; env OUTDIR, RES_X/RES_Y, SAMPLES.
import time as _time
FPS = 24
DURASI = [8, 10, 10, 12, 12, 13, 15, 12, 8, 5]          # total 105 dtk
MULAI = [sum(DURASI[:i]) for i in range(10)]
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
    """Faktor nyala 0..1 berkedip horor tidak beraturan: kebanyakan
    nyala, sesekali anjlok/padam sesaat; parah 0..1 menaikkan frekuensi
    dan kedalaman kedip (menjelang jam 1 parah -> 1)."""
    if parah <= 0.01:
        return 1.0
    seg = int(t * 14 + seed * 0.37)
    r = _acak(seed, seg); r2 = _acak(seed + 500, seg)
    if _acak(seed + 900, int(t * 2.2 + seed * 0.11)) < 0.07 * parah:
        return 0.05 + 0.15 * r2                      # padam agak lama
    if r < 0.17 * parah:
        return 0.03 + 0.22 * r2                      # anjlok dalam
    if r < 0.17 * parah + 0.26 * parah:
        return 0.32 + 0.45 * r2                      # kedip separuh
    return 0.86 + 0.14 * math.sin(t * 23 + seed * 1.7)

def set_cahaya(e, f):
    f = max(0.0, min(1.0, f))
    if f < 0.04:
        e["obj"].data.materials[0] = (M["lampu_mati"] if e["tag"].startswith("lampu")
                                      or e["tag"] in ("senter", "loko")
                                      else M["kaca"])
    else:
        e["obj"].data.materials[0] = e["mat"]
        e["bs"].inputs["Emission Strength"].default_value = e["emisi"] * f
    if e["light"] is not None:
        e["light"].data.energy = e["energi"] * f

def amp_dialog(t):
    """Amplitudo mulut dialog sintetis (envelope VO asli menyusul saat
    audio final siap): buka-tutup mengikuti suku kata + jeda."""
    gerbang = 0.0 if (t * 0.9) % 1.0 > 0.82 else 1.0
    return gerbang * max(0.0, 0.55 + 0.45 * math.sin(t * 2 * math.pi * 3.1)
                         * math.sin(t * 2 * math.pi * 0.83 + 1.0))

def bagian(root, nama):
    for c in root.children_recursive:
        if c.name.split('.')[0] == nama:
            return c
    return None

_grup_aktif = [None]
def aktifkan(shot):
    nama = "s%02d" % shot
    if _grup_aktif[0] != nama:
        tampil_grup({nama})
        _grup_aktif[0] = nama
    return "KH_" + nama

def lampu_shot(shot, u, p, t):
    """Atur semua lampu+jendela grup aktif: pola nyala per shot x kedip."""
    gname = "KH_s%02d" % shot
    parah_dasar = {1: 0.55, 2: 0.35, 3: 0.6, 4: 0.65, 5: 0.4, 6: 0.5,
                   7: 0.55 + 0.45 * p, 8: 1.0, 9: 1.0, 10: 0.8}[shot]
    for daftar in (LAMPU, JENDELA):
        for e in daftar:
            if e["grup"] != gname:
                continue
            tag, y = e["tag"], e["y"]
            nyala = 1.0
            if tag == "senter":
                nyala = kedip(e["seed"], t, 0.25 if shot < 8 else 0.7)
                set_cahaya(e, nyala); continue
            if shot == 1:      # jalan menyala sendiri lampu demi lampu
                saat = 0.3 + (y + 36) / 76.0 * 2.2 if tag.startswith("lampu") else 0.9
                nyala = 0.0 if u < saat else 1.0
                if 0 <= u - saat < 0.5:
                    parah = 1.0     # kedip liar saat baru menyala
                else:
                    parah = parah_dasar
            elif shot == 8:    # padam satu-satu dari ujung jauh
                ambang = 24 - p * 36
                nyala = 1.0 if y < ambang else 0.0
                if tag == "jendela_mati":
                    nyala = 0.0
                parah = 1.0 if abs(y - ambang) < 9 else 0.75
            elif shot == 9:    # padam mengejar di belakang mereka
                y_darto = 1.8 - 1.85 * u
                nyala = 1.0 if y < y_darto + 4.5 else 0.0
                if tag == "jendela_mati":
                    nyala = 0.0
                parah = 1.0
            elif shot == 10:   # jalan gelap; jendela RS menyala
                if tag == "rs":
                    nyala = 0.0 if u < 1.8 else 1.0
                    parah = 0.9 if u < 2.6 else 0.55
                else:
                    nyala = 0.0; parah = parah_dasar
            elif tag in ("lampu_mati", "jendela_mati"):
                nyala = 0.0; parah = parah_dasar
            else:
                parah = parah_dasar
                if tag == "kereta":
                    parah = 0.35
                elif tag == "radio":
                    parah = 0.85
                elif tag == "warung":
                    parah = 0.7
            set_cahaya(e, nyala * kedip(e["seed"], t, parah))

def hidup_lingkungan(shot, u, t):
    gname = "KH_s%02d" % shot
    for o, loc, sd in KABUT_OBJS:
        if o.parent and o.parent.name == gname:
            o.location = (loc[0] + 0.7 * math.sin(t * 0.13 + sd),
                          loc[1] + 0.4 * math.sin(t * 0.09 + sd * 2), loc[2])
    for root, loc, sd in SILUET:
        if root.parent and root.parent.name == gname:
            root.location = (loc[0] + 0.08 * math.sin(t * 0.8 + sd),
                             loc[1], loc[2] + 0.03 * math.sin(t * 1.3 + sd))
            root.rotation_euler = (0, 0, root.rotation_euler.z)
    for o, skala, g, sd in MATA:
        if g == gname:
            k = 0.75 + 0.45 * max(0.0, math.sin(t * 1.9 + sd))
            o.scale = (skala[0] * k, skala[1], skala[2] * k)

def goyang_kamera(pos, t, amp=0.05):
    return (pos[0] + amp * math.sin(t * 1.7), pos[1],
            pos[2] + amp * 0.7 * math.sin(t * 2.3 + 1.0))

def pose_shot(shot, u):
    """Satu frame: shot 1..10, u detik lokal. Mengatur kamera, karakter,
    prop, lampu. t global = MULAI[shot-1]+u (kedip kontinu)."""
    dur = DURASI[shot - 1]; p = u / dur; t = MULAI[shot - 1] + u
    k = _halus(p)
    aktifkan(shot)
    lampu_shot(shot, u, p, t)
    hidup_lingkungan(shot, u, t)
    amp_d = amp_b = 0.0
    if shot == 1:
        tampil_karakter(False, False)
        bidik(_lerp((16.5, -48, 32), (14.0, -43, 27), k),
              _lerp((-2, 8, 0), (-1, 4, 0), k), lens=30, energi=0)
    elif shot == 2:
        tampil_karakter()
        yd, yb = 1.6 - 0.62 * u, 2.1 - 0.62 * u
        taruh(darto, -0.85, yd, 0)
        G.gerak_jalan(darto, u + 0.38, langkah_per_detik=1.15, expr="kaget")
        taruh(bima, 0.75, yb, 0)
        G.gerak_jalan(bima, u + 0.42, langkah_per_detik=1.25, expr="kaget")
        if u > 6.2:
            amp_b = amp_dialog(u - 6.2)
            kp = bagian(bima, "kepala")
            if kp:
                kp.rotation_euler = (math.radians(6 * math.sin(u * 3.0)),
                                     0, math.radians(-16))
        _lk = bagian(darto, "lengan_kanan")
        if _lk:
            _lk.rotation_euler = (math.radians(-72), math.radians(-10), 0)
        sr = SENTER.get("KH_s02")
        if sr:
            sr[0].location = (-1.25, yd - 0.55, 1.12)
        sp = SPOT.get("KH_s02")
        if sp:
            sp.location = (-1.25, yd - 0.7, 1.12)
            sp.rotation_euler = (Vector((-0.6, yd - 9, 0.2))
                                 - sp.location).to_track_quat("-Z", "Y").to_euler()
        bidik(goyang_kamera((0.4, -7.2 - 0.55 * u, 3.2), t),
              (0, 5 - 0.5 * u, 2.0), lens=31, energi=42)
    elif shot == 3:
        tampil_karakter(True, False)
        taruh(darto, 1.55, -0.9 - 0.12 * k, hadap(2.55, 2.2, -1, -6))
        G.gerak_menunjuk(darto, u + 0.35, "kaget")
        # jarum MUNDUR dari 11:56: menit -24 -> makin negatif, detik
        # berputar mundur 1 putaran/10 dtk, jam ikut mundur pelan
        JARUM["menit"][0].rotation_euler = (0, math.radians(-24 - 2.2 * u), 0)
        JARUM["jam"][0].rotation_euler = (0, math.radians(-2 - 0.18 * u), 0)
        JARUM["detik"][0].rotation_euler = (0, math.radians(150 - 36 * u), 0)
        bidik(goyang_kamera(_lerp((-1.6, -9.5, 3.4), (-0.7, -6.0, 4.8), k), t, 0.04),
              _lerp((0.2, 11.5, 6.8), (0, 10.6, 8.4), k),
              lens=_lerp(30, 35, k), energi=55)
    elif shot == 4:
        tampil_karakter()
        taruh(darto, -1.5, 0.9, hadap(-0.9, 1.4, 2.5, -6))
        G.gerak_menunjuk(darto, u + 0.35, "kaget")
        taruh(bima, -0.55, 2.2, hadap(0.75, 2.2, 2.5, -6))
        G.gerak_kaget(bima, u + 0.42)
        if u > 8.0:
            amp_d = 0.55 * amp_dialog(u - 8.0)      # berbisik
        for o, loc, skala, kk in UAP:                # uap teh naik
            f = (u * 0.30 + kk / 3.0) % 1.0
            o.location = (loc[0] + 0.10 * math.sin(u * 2.0 + kk * 2.1 + f * 4),
                          loc[1], 1.30 + f * 1.05)
            s = 0.42 + f * 0.55
            o.scale = (skala[0] * s, skala[1] * s, skala[2] * (0.8 + f * 0.6))
        if KURSI:                                    # kursi bergeser sendiri
            kursi, loc = KURSI[1]
            geser = _halus((u - 4.5) / 3.0)
            kursi.location = (loc[0] + 0.38 * geser, loc[1] - 0.15 * geser, 0)
            kursi.rotation_euler = (0, 0, math.radians(26 * geser))
        sudut = math.radians(_lerp(38, 2, k))
        pusat = (-2.6, 3.4, 1.4); radius = 7.6
        bidik((pusat[0] + radius * math.sin(sudut),
               pusat[1] - radius * math.cos(sudut), _lerp(2.5, 3.2, k)),
              pusat, lens=31, energi=45)
    elif shot == 5:
        tampil_karakter()
        x_kereta = _lerp(-7.5, 8.0, p)              # kereta jalan di rel
        KERETA["root"].location = (x_kereta, 7, 0)
        for poros in RODA_KERETA:                    # roda v/r pada poros
            poros.rotation_euler = (0, x_kereta / 0.42, 0)
        taruh(darto, -0.65, -1.9, hadap(-1.7, -1.6, 1.5, -9))
        G.gerak_kaget(darto, u + 0.35)
        taruh(bima, 0.75, -1.4, hadap(0.2, -1.1, 1.5, -9))
        G.gerak_menunjuk(bima, u + 0.40, "kaget")
        bidik(goyang_kamera((-5.5 + 0.85 * u, -8.2, 3.0), t),
              (-2.5 + 0.8 * u, 7, 2.2), lens=30, energi=48)
    elif shot == 6:
        tampil_karakter()
        taruh(darto, 0.05 - 0.2 * k, 0.7, hadap(1.85, 0.9, -1, -6))
        G.gerak_menunjuk(darto, u + 0.35, "kaget")
        taruh(bima, 0.85, 1.3, hadap(2.9, 1.7, -1, -6))
        G.gerak_kaget(bima, u + 0.42)
        if LINGKAR_FOTO:
            s = 1 + 0.07 * math.sin(u * 2.6)
            LINGKAR_FOTO.scale = (0.40 * s, 0.40 * s, 0.03)
        bidik(goyang_kamera(_lerp((-2.6, -7.5, 3.2), (-0.9, -1.0, 2.7), k), t, 0.035),
              _lerp((0, 5.8, 2.5), (-0.45, 5.66, 2.42), k),
              lens=_lerp(30, 37, k), energi=52)
    elif shot == 7:
        tampil_karakter()
        taruh(darto, 0.9, 1.6, hadap(0.9, 1.6, -2.5, -6))
        G.gerak_menunjuk(darto, u + 0.35, "kaget")
        taruh(bima, 2.0, 2.6 - 0.5 * k, hadap(2.0, 2.6, -2.5, -6))
        G.gerak_kaget(bima, u + 0.42)
        sp = SPOT.get("KH_s07")
        if sp:                                       # senter ke papan buluk
            sp.rotation_euler = (Vector((4.2 + 0.15 * math.sin(t * 5.1),
                                         5.0 + 0.2 * math.sin(t * 4.3), 2.7))
                                 - sp.location).to_track_quat("-Z", "Y").to_euler()
        bidik(goyang_kamera(_lerp((-3.4, -5.5, 3.0), (-1.2, -1.4, 2.8), k), t, 0.04),
              _lerp((2.8, 5.2, 2.4), (4.2, 5.0, 2.75), k),
              lens=_lerp(30, 34, k), energi=45)
    elif shot == 8:
        tampil_karakter()
        mundur = 0.9 * k
        getar = 0.02 * math.sin(t * 31) * (0.4 + p)
        taruh(darto, -0.8 + getar, 0.2 - mundur, hadap(-0.8, 0.2, 1.5, -8))
        G.gerak_kaget(darto, u + 0.38)
        taruh(bima, 0.8 - getar, 0.7 - mundur, hadap(0.8, 0.7, 1.5, -8))
        G.gerak_kaget(bima, u + 0.44)
        if u > 8.5:
            amp_b = amp_dialog(u - 8.5)              # "Pak! Lampunya mati.."
            kp = bagian(bima, "kepala")
            if kp:
                kp.rotation_euler = (math.radians(8 * math.sin(u * 6.0)),
                                     0, math.radians(18))
        _lk = bagian(darto, "lengan_kanan")
        if _lk:
            _lk.rotation_euler = (math.radians(-74 + 6 * math.sin(t * 27)),
                                  math.radians(-10), 0)
        sr = SENTER.get("KH_s08")
        if sr:                                       # senter bergetar
            sr[0].location = (-1.08 + 0.05 * math.sin(t * 27) * (0.4 + p),
                              -0.25 - mundur, 1.15 + 0.04 * math.sin(t * 33))
        sp = SPOT.get("KH_s08")
        if sp:
            sp.location = (-1.25, -0.4 - mundur, 1.15)
            tujuan = Vector((-1.8 + 0.9 * math.sin(t * 13.7) * (0.3 + p),
                             14, 1.2 + 0.6 * math.sin(t * 17.3) * (0.3 + p)))
            sp.rotation_euler = (tujuan - sp.location).to_track_quat(
                "-Z", "Y").to_euler()
        bidik(goyang_kamera(_lerp((2.4, -9.5, 3.2), (1.2, -7.4, 2.7), k), t, 0.07),
              (-0.6, 9, 2.0), lens=30, energi=40)
    elif shot == 9:
        tampil_karakter()
        yd, yb = 1.8 - 1.85 * u, 2.1 - 1.85 * u      # lari keluar gerbang
        taruh(darto, -0.75, yd, 0)
        G.gerak_jalan(darto, u * 2.8 + 0.62, langkah_per_detik=1.0,
                      expr="kaget", condong=15.0)
        taruh(bima, 0.65, yb, 0)
        G.gerak_jalan(bima, u * 3.0 + 0.66, langkah_per_detik=1.0,
                      expr="kaget", condong=15.0)
        sr = SENTER.get("KH_s09")
        if sr:
            sr[0].location = (-1.2, yd - 0.5, 1.1)
        sp = SPOT.get("KH_s09")
        if sp:
            sp.location = (-1.2, yd - 0.65, 1.1)
            sp.rotation_euler = (Vector((-0.5, yd - 9, 0.2))
                                 - sp.location).to_track_quat("-Z", "Y").to_euler()
        bidik(goyang_kamera((0.2, -10.2 - 1.55 * u, 3.0), t, 0.09),
              (0, yd + 4.2, 2.0), lens=31, energi=46)
    elif shot == 10:
        tampil_karakter()
        taruh(bima, -1.35, -0.6, hadap(-0.55, -0.6, 0.8, -8))
        G.gerak_menunjuk(bima, u + 0.40, "kaget")
        taruh(darto, 1.35, -0.3, hadap(1.15, 0.4, 0.8, -8))
        G.gerak_kaget(darto, u + 0.36)
        if KUNCI:
            KUNCI.location = (-0.62, -2.75, 1.28)
            KUNCI.rotation_euler = (math.radians(18 + 5 * math.sin(u * 2.2)),
                                    0, math.radians(-24 + 7 * math.sin(u * 1.7)))
        if p < 0.55:                                 # close-up kunci + RS
            kk = _halus(p / 0.55)
            bidik(goyang_kamera(_lerp((0.7, -6.6, 2.8), (0.25, -4.4, 2.0), kk), t, 0.03),
                  _lerp((-0.55, -2.8, 1.3), (1.1, 6, 3.0), kk),
                  lens=31, energi=50)
        else:                                        # naik high-angle loop
            kk = _halus((p - 0.55) / 0.45)
            bidik(_lerp((0.25, -4.4, 2.0), (11, -21, 17), kk),
                  _lerp((1.1, 6, 3.0), (0.5, 8, 2), kk),
                  lens=_lerp(31, 30, kk), energi=_lerp(50, 10, kk))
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
    out = os.environ.get("FRAMES_OUT", os.path.join(BASE, "frames"))
    os.makedirs(out, exist_ok=True)
    if os.environ.get("LIGHT_TREE"):
        scene.cycles.use_light_tree = True
    if os.environ.get("BOUNCES"):
        scene.cycles.max_bounces = int(os.environ["BOUNCES"])
    if os.environ.get("THREADS"):
        scene.render.threads_mode = "FIXED"
        scene.render.threads = int(os.environ["THREADS"])
    print("MODE", mode, "RES", scene.render.resolution_x,
          scene.render.resolution_y, "SAMPLES", scene.cycles.samples,
          "OUT", out, flush=True)
    if mode == "contoh":
        # potongan paling membuktikan: diorama lampu menyala+berkedip,
        # jarum mundur, senter bergetar + lampu padam satu-satu
        segmen = [(1, 0.0, 3.0), (3, 0.0, 3.0), (8, 5.0, 4.0)]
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
    elif mode == "full":
        awal = int(argv[1]) if len(argv) > 1 else 0
        akhir = int(argv[2]) if len(argv) > 2 else int(sum(DURASI) * FPS)
        n = 0; total_waktu = 0.0
        for f in range(awal, akhir):
            t = f / FPS
            shot = 10
            for i in range(10):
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
            t = float(ts); shot = 10
            for j in range(10):
                if t < MULAI[j] + DURASI[j]:
                    shot = j + 1; break
            dt = render_frame(shot, t - MULAI[shot - 1],
                              os.path.join(out, "qa_%02d_t%.2f.png" % (i, t)))
            print("QA", t, "shot", shot, "%.2fs" % dt, flush=True)
        print("QA_SELESAI", flush=True)

if PILIH and PILIH[0] in ("contoh", "full", "qa"):
    main_animasi()
