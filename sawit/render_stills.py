"""Render still lokasi kebun sawit 6/6 di GitHub (scene ramping).
Pakai: blender -b sawit_scene.blend --python render_stills.py -- INDEX OUTDIR
INDEX 0..5 sesuai KAMERA.

Scene ramping TIDAK membawa tekstur gambar/world HDRI (path relatif
//../polyhaven-test, tidak ter-pack) — di runner GitHub semua itu
magenta + tanpa cahaya ambient. Karena itu script ini membangun ulang
semuanya prosedural: langit biru, rumput/tanah/kayu/genteng bernoise,
sawit hijau jenuh, TBS oranye-merah. Tanah cokelat bertekstur +
piringan cekung lebih rendah dari rumput (perintah 21:34 + 21:46)
tetap diterapkan. Benda asing (pinus kartu-alpha, kerucut rumput
kering/liar, serpihan daun/burung/kupu) disembunyikan dari still."""
import bpy, math, os, random, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
idx, outdir = int(argv[0]), argv[1]
os.makedirs(outdir, exist_ok=True)
TEST = os.environ.get("SAWIT_TEST") == "1"


def noise_mat(m, gelap, terang, skala, bump=0.4, kasar=0.95):
    """Material prosedural noise->ramp dua warna (pengganti tekstur gambar)."""
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = kasar
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = skala
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.85
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (*gelap, 1)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = (*terang, 1)
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.06
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(b.outputs["BSDF"], out.inputs["Surface"])
    return m


# --- 1. World: langit biru cerah prosedural (pengganti HDRI hilang) ---
world = bpy.data.worlds.new("Langit_Prosedural")
bpy.context.scene.world = world
world.use_nodes = True
wnt = world.node_tree
wnt.nodes.clear()
wout = wnt.nodes.new("ShaderNodeOutputWorld")
bg = wnt.nodes.new("ShaderNodeBackground")
bg.inputs["Strength"].default_value = 0.15
sky = wnt.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"  # Nishita di Blender 5.3
sky.sun_elevation = math.radians(52)
sky.sun_rotation = math.radians(35)
sky.altitude = 300.0
sky.air_density = 1.0
wnt.links.new(sky.outputs["Color"], bg.inputs["Color"])
wnt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

# matahari diperkuat (dulu mengandalkan HDRI untuk ambient)
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type == "SUN":
        o.data.energy = 2.4
        o.data.color = (1.0, 0.96, 0.88)

# --- 2. Material: semua tekstur gambar hilang -> prosedural jenuh ---
# tanah (perbaikan 21:34: cokelat jenuh bertekstur)
PROSEDURAL = {
    "KS_TanahKosong": ((0.15, 0.07, 0.025), (0.46, 0.23, 0.08), 55.0, 0.55),
    "KS_TanahGelap": ((0.10, 0.05, 0.02), (0.30, 0.16, 0.06), 80.0, 0.7),
    "KS_Setapak": ((0.27, 0.15, 0.06), (0.54, 0.35, 0.16), 45.0, 0.35),
    # rumput desa (dulu leafy_grass PBR -> magenta)
    "Rumput_Desa_PBR": ((0.006, 0.055, 0.004), (0.02, 0.13, 0.012), 120.0, 0.25),
    "Tanah_Setapak_PBR": ((0.30, 0.19, 0.09), (0.55, 0.40, 0.22), 30.0, 0.4),
    "Lumpur_Sawah": ((0.07, 0.06, 0.025), (0.15, 0.14, 0.06), 20.0, 0.3),
    # bangunan (dulu Poly Haven PBR -> magenta)
    "Genteng_PH": ((0.42, 0.16, 0.07), (0.68, 0.32, 0.16), 18.0, 0.5),
    "Kayu_PH": ((0.30, 0.18, 0.08), (0.52, 0.35, 0.18), 12.0, 0.4),
    "Plester_PH": ((0.72, 0.62, 0.45), (0.88, 0.80, 0.64), 10.0, 0.2),
    # sawit hijau jenuh (tanpa HUE_SAT global yang menggeser hue)
    "Daun": ((0.006, 0.065, 0.006), (0.028, 0.20, 0.018), 3.0, 0.15),
    "DaunMuda": ((0.018, 0.125, 0.01), (0.065, 0.30, 0.03), 3.0, 0.15),
    "TulangPelepah": ((0.05, 0.13, 0.015), (0.13, 0.24, 0.04), 4.0, 0.2),
    "Batang": ((0.16, 0.10, 0.05), (0.34, 0.22, 0.11), 8.0, 0.6),
    "batang_pohon": ((0.20, 0.12, 0.06), (0.40, 0.26, 0.13), 8.0, 0.6),
    # TBS oranye-merah matang
    "TBS_Cokelat": ((0.40, 0.07, 0.01), (0.80, 0.26, 0.02), 6.0, 0.35),
    "TBS_Krem": ((0.65, 0.22, 0.02), (0.95, 0.52, 0.07), 6.0, 0.35),
    # pinus (disembunyikan di bawah, tetap aman bila terlihat)
    "fir_sapling_branches": ((0.02, 0.14, 0.03), (0.08, 0.34, 0.07), 5.0, 0.2),
    "fir_sapling_twigs": ((0.10, 0.06, 0.03), (0.28, 0.18, 0.09), 5.0, 0.3),
}
for nama, args in PROSEDURAL.items():
    m = bpy.data.materials.get(nama)
    if m:
        noise_mat(m, *args)
# varian .001/.002 material pinus ikut diganti
for m in bpy.data.materials:
    for dasar in ("fir_sapling_branches", "fir_sapling_twigs"):
        if m.name.startswith(dasar + "."):
            noise_mat(m, *PROSEDURAL[dasar])

# warna polos yang terlalu gelap/pucat dijenuhkan seperlunya
POLOS = {"KS_Kayu": (0.42, 0.27, 0.13), "KS_KayuTua": (0.34, 0.21, 0.11),
         "KS_Genteng": (0.62, 0.28, 0.13), "KS_Papan": (0.78, 0.63, 0.40),
         "KS_TandanKosong": (0.50, 0.34, 0.15), "KS_Kotoran": (0.28, 0.18, 0.09),
         "atap_seng_bergelombang": (0.55, 0.58, 0.62)}
for nama, rgb in POLOS.items():
    m = bpy.data.materials.get(nama)
    if m:
        noise_mat(m, tuple(c * 0.72 for c in rgb), rgb, 9.0, 0.3)

# --- 3. Benda asing disembunyikan dari still ---
# pinus = kartu alpha (tekstur alpha hilang -> bidang padat magenta/hitam);
# kerucut rumput kering + serpihan daun/burung/kupu terbaca benda asing.
for o in bpy.data.objects:
    if o.name.startswith(("pinus", "ks_rumput_kering", "ks_daun_jatuh",
                          "ks_burung", "ks_kupu")):
        o.hide_render = True

# --- 4. Piringan cekung: tanah cokelat LEBIH RENDAH dari rumput ---
# Cakram tanah di z rendah + bingkai rumput (torus hijau) yang lebih
# tinggi mengelilinginya, jadi cekungnya terbaca dari kamera.
rumput = bpy.data.materials.new("KS_RumputBingkai")
noise_mat(rumput, (0.008, 0.085, 0.005), (0.04, 0.23, 0.02), 20.0, 0.3)
piringan = [o for o in bpy.data.objects
            if o.name.startswith(("ks_lubang", "ks_piringan"))]
for o in piringan:
    o.scale.x *= 0.85
    o.scale.y *= 0.85
    o.location.z = -0.015          # permukaan tanah di bawah rumput (z=0)
    r = max(o.dimensions.x, o.dimensions.y) / 2
    bpy.ops.mesh.primitive_torus_add(
        major_radius=r + 0.06, minor_radius=0.09,
        major_segments=28, minor_segments=8,
        location=(o.location.x, o.location.y, 0.035))
    bingkai = bpy.context.object
    bingkai.name = "ks_bingkai_rumput"
    bingkai.scale.z = 0.75
    bingkai.data.materials.append(rumput)

# gumpalan tanah hanya di petak tanah kosong (bukan kerucut, bukan
# berserak di rumput) supaya tekstur tanahnya terbaca
rng = random.Random(1312)
tk = bpy.data.materials.get("KS_TanahKosong")
tg = bpy.data.materials.get("KS_TanahGelap")
if "ks_gumpalan" not in bpy.data.objects:
    for i in range(90):
        r = rng.uniform(0.07, 0.20)
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=6,
            location=(rng.uniform(-68, -56), rng.uniform(-43, -33), r * 0.30))
        o = bpy.context.object
        o.scale = (r, r * rng.uniform(0.7, 1.0), r * 0.45)
        o.name = "ks_gumpalan"
        o.data.materials.append(tg if i % 3 else tk)

# --- 5. Render + kamera (05 TBS, 06 tumpukan diperbaiki) ---
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 8 if TEST else 16
sc.cycles.use_denoising = True
sc.cycles.device = "CPU"
sc.render.resolution_x = 360 if TEST else 720
sc.render.resolution_y = 640 if TEST else 1280
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "Standard"
sc.frame_set(24)
KAMERA = [
    ("01_tanah_kosong", (-62, -49.5, 5.5), (-62, -37, 0.8), 32),
    ("02_bibit_ditanam", (-62, -33.5, 2.6), (-62, -25, 0.6), 32),
    ("03_sawit_muda", (-51, -46.5, 3.6), (-51, -37, 1.4), 32),
    ("04_hamparan_dewasa", (-50, -40, 15), (-50, -19, 1.5), 32),
    # TBS di pohon dewasa pojok tenggara (-44, -28, z~4,3): kamera dari
    # tenggara agak di bawah mahkota, tandan oranye jadi subjek utama
    ("05_closeup_tandan", (-42.3, -28.0, 3.25), (-44.05, -28.0, 4.25), 40),
    # tumpukan TBS (-45,-32) + gerobak (-47.2,-29.6) dari timur; kamera
    # lama di dalam pondok (-46,-38) sehingga hitam total
    ("06_tumpukan_panen", (-41.6, -35.8, 2.5), (-45.9, -30.9, 0.6), 32),
]
name, loc, target, lens = KAMERA[idx]
cam_data = bpy.data.cameras.new("KS_Kamera")
cam = bpy.data.objects.new("KS_Kamera", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam_data.lens = lens
cam.location = loc
cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(outdir, name + ".png")
bpy.ops.render.render(write_still=True)
print("STILL", name, "selesai", flush=True)
