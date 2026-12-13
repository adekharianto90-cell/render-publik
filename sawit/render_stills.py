"""Render still lokasi kebun sawit 6/6 di GitHub (scene ramping).
Pakai: blender -b sawit_scene.blend --python render_stills.py -- INDEX OUTDIR
INDEX 0..5 sesuai KAMERA. Tanah cokelat bertekstur + piringan cekung +
tint sawit hijau jenuh diterapkan di sini (sama dgn kebun_sawit.py)."""
import bpy, math, os, random, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
idx, outdir = int(argv[0]), argv[1]
os.makedirs(outdir, exist_ok=True)

# tint sawit hijau jenuh
for m in bpy.data.materials:
    if m.use_nodes:
        for node in m.node_tree.nodes:
            if node.type == "HUE_SAT":
                node.inputs["Value"].default_value = 0.82
                node.inputs["Saturation"].default_value = 1.35


def soil(m, gelap, terang, skala, bump):
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 1.0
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


SOIL = {"KS_TanahKosong": ((0.15, 0.07, 0.025), (0.44, 0.21, 0.07), 55.0, 0.55),
        "KS_TanahGelap": ((0.08, 0.038, 0.015), (0.24, 0.115, 0.04), 80.0, 0.7),
        "KS_Setapak": ((0.27, 0.15, 0.06), (0.52, 0.33, 0.15), 45.0, 0.35)}
for nama, args in SOIL.items():
    m = bpy.data.materials.get(nama)
    if m:
        soil(m, *args)

# piringan cekung lebih rendah dari rumput + alas tanah + gumpalan
for o in bpy.data.objects:
    if o.name.startswith(("ks_lubang", "ks_piringan")):
        o.scale.x *= 0.55
        o.scale.y *= 0.55
        o.location.z = -0.02
rng = random.Random(1312)
tk = bpy.data.materials.get("KS_TanahKosong")
tg = bpy.data.materials.get("KS_TanahGelap")
rl = bpy.data.materials.get("KS_RumputLiar") or bpy.data.materials.new("KS_RumputLiar")
rl.use_nodes = True
rl.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.10, 0.32, 0.06, 1)


def obj(buat, loc, scale, mat, nama):
    buat(location=loc)
    o = bpy.context.object
    o.scale = scale
    o.name = nama
    if mat:
        o.data.materials.append(mat)
    return o


for loc, sx, sy, nm in (((-62, -25, 0.02), 6.0, 5.0, "ks_alas_bibit"),
                        ((-51, -37, 0.02), 5.5, 5.5, "ks_alas_muda"),
                        ((-50, -22, 0.02), 8.0, 8.0, "ks_alas_dewasa"),
                        ((-47.5, -36, 0.02), 4.5, 4.0, "ks_alas_pondok")):
    if nm not in bpy.data.objects:
        obj(bpy.ops.mesh.primitive_plane_add, loc, (sx, sy, 1), tk, nm)
if "ks_gumpalan" not in bpy.data.objects:
    for x0, x1, y0, y1 in ((-68, -56, -43, -33), (-68, -56, -30, -20),
                           (-56.5, -45.5, -42.5, -31.5), (-58, -42, -30, -14),
                           (-52, -43, -40, -32)):
        for i in range(46):
            r = rng.uniform(0.07, 0.20)
            obj(bpy.ops.mesh.primitive_uv_sphere_add,
                (rng.uniform(x0, x1), rng.uniform(y0, y1), r * 0.32),
                (r, r * rng.uniform(0.7, 1.0), r * 0.45),
                tg if i % 3 else tk, "ks_gumpalan")
        for i in range(22):
            sisi = rng.randrange(4)
            x = rng.uniform(x0, x1) if sisi < 2 else (x0 if sisi == 2 else x1)
            y = (y0 if sisi == 0 else y1) if sisi < 2 else rng.uniform(y0, y1)
            bpy.ops.mesh.primitive_cone_add(
                radius1=rng.uniform(0.10, 0.20), radius2=0.015,
                depth=rng.uniform(0.25, 0.42),
                location=(x + rng.uniform(-0.3, 0.3),
                          y + rng.uniform(-0.3, 0.3), 0.16))
            o = bpy.context.object
            o.name = "ks_rumput_liar"
            o.data.materials.append(rl)

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 16
sc.cycles.use_denoising = True
sc.cycles.device = "CPU"
sc.render.resolution_x = 720
sc.render.resolution_y = 1280
sc.render.resolution_percentage = 100
sc.frame_set(24)
KAMERA = [
    ("01_tanah_kosong", (-62, -49.5, 5.5), (-62, -37, 0.8)),
    ("02_bibit_ditanam", (-62, -33.5, 2.6), (-62, -25, 0.6)),
    ("03_sawit_muda", (-51, -46.5, 3.6), (-51, -37, 1.4)),
    ("04_hamparan_dewasa", (-50, -40, 15), (-50, -19, 1.5)),
    ("05_closeup_tandan", (-45.4, -27.2, 5.3), (-48, -24, 4.6)),
    ("06_tumpukan_panen", (-45, -37.5, 2.8), (-46, -31.5, 0.7)),
]
name, loc, target = KAMERA[idx]
cam_data = bpy.data.cameras.new("KS_Kamera")
cam = bpy.data.objects.new("KS_Kamera", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
cam_data.lens = 32
cam.location = loc
cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.render.filepath = os.path.join(outdir, name + ".png")
bpy.ops.render.render(write_still=True)
print("STILL", name, "selesai", flush=True)
