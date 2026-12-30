import bpy
import math
import random
from mathutils import Vector

random.seed(12)

# ===== BERSIHKAN SCENE =====
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for data in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
             bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
    for item in list(data):
        if item.users == 0:
            data.remove(item)
scene = bpy.context.scene

# ===== MATERIAL: TEKNIK 1-4 =====
def mat(name, c1, c2, scale=3.0, rough=(0.7, 0.95), metal=0.0, bumps=()):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    coord = N.new('ShaderNodeTexCoord').outputs['Object']

    def tex(kind, sc, vec=coord):
        t = N.new('ShaderNodeTex' + kind)
        t.inputs['Scale'].default_value = sc
        L.new(vec, t.inputs['Vector'])
        return t

    # (1) PROCEDURAL NOISE: variasi warna batu, lantai, tembok
    noise = tex('Noise', scale)
    noise.inputs['Detail'].default_value = 9
    ramp = N.new('ShaderNodeValToRGB')
    for el, pos, col in zip(ramp.color_ramp.elements, (0.35, 0.68), (c1, c2)):
        el.position, el.color = pos, (*col, 1)
    L.new(noise.outputs[0], ramp.inputs[0])
    # (4) AMBIENT OCCLUSION: gelap di celah dan kaki bangunan
    ao = N.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = 0.45
    mix = N.new('ShaderNodeMix')
    mix.data_type, mix.blend_type = 'RGBA', 'MULTIPLY'
    mix.inputs[0].default_value = 0.85
    L.new(ramp.outputs[0], mix.inputs[6])
    L.new(ao.outputs['AO'], mix.inputs[7])
    L.new(mix.outputs[2], bsdf.inputs['Base Color'])
    # (3) ROUGHNESS MAP: logam kinclong, kain dan tembok kusam
    mr = N.new('ShaderNodeMapRange')
    for i, v in zip((1, 2, 3, 4), (0.3, 0.7, *rough)):
        mr.inputs[i].default_value = v
    L.new(tex('Noise', scale * 2.5).outputs[0], mr.inputs[0])
    L.new(mr.outputs[0], bsdf.inputs['Roughness'])
    bsdf.inputs['Metallic'].default_value = metal
    # (2) BUMP MAPPING: pori, serat kain, ukiran, nat keramik/bata
    normal = None
    for kind, sc, strength, dist in bumps:
        bump = N.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = strength
        bump.inputs['Distance'].default_value = dist
        if kind == 'noise':
            height = tex('Noise', sc).outputs[0]
        elif kind == 'weave':
            add = N.new('ShaderNodeMath')
            for i, axis in enumerate(('X', 'Y')):
                wave = tex('Wave', sc)
                wave.bands_direction = axis
                add.inputs[i].default_value = 0
                L.new(wave.outputs[1], add.inputs[i])
            height = add.outputs[0]
        elif kind == 'carve':
            height = tex('Voronoi', sc).outputs['Distance']
        else:  # 'tile' (lantai) atau 'brick' (tembok tegak)
            vec = coord
            if kind == 'brick':
                mp = N.new('ShaderNodeMapping')
                mp.inputs['Rotation'].default_value.x = math.pi / 2
                L.new(coord, mp.inputs['Vector'])
                vec = mp.outputs[0]
            br = tex('Brick', sc, vec)
            br.inputs['Mortar Size'].default_value = 0.02
            height = br.outputs[1]
            bump.invert = True
        L.new(height, bump.inputs['Height'])
        if normal:
            L.new(normal, bump.inputs['Normal'])
        normal = bump.outputs[0]
    if normal:
        L.new(normal, bsdf.inputs['Normal'])
    return m

plaster = [('noise', 35, 0.5, 0.02), ('noise', 4, 0.3, 0.05)]
walls = [mat("Tembok_Krem", (0.45, 0.32, 0.17), (0.70, 0.55, 0.32), 1.4, bumps=plaster),
         mat("Tembok_Tosca", (0.08, 0.23, 0.22), (0.17, 0.40, 0.37), 1.4, bumps=plaster),
         mat("Tembok_Bata", (0.36, 0.09, 0.045), (0.58, 0.20, 0.10), 1.4, bumps=plaster)]
trim = mat("Lis_Putih", (0.55, 0.53, 0.47), (0.76, 0.73, 0.66), 4, bumps=plaster)
carved = mat("Batu_Ukir", (0.30, 0.25, 0.18), (0.55, 0.48, 0.36), 6,
             bumps=[('carve', 9, 1.0, 0.07), ('noise', 40, 0.4, 0.01)])
stone = mat("Batu_Kaki", (0.08, 0.075, 0.065), (0.25, 0.23, 0.20), 7,
            bumps=[('brick', 2.2, 0.9, 0.03), ('noise', 20, 0.7, 0.02)])
paving = mat("Trotoar", (0.22, 0.19, 0.16), (0.42, 0.37, 0.31), 2.5,
             bumps=[('tile', 1.6, 0.8, 0.02), ('noise', 30, 0.4, 0.01)])
asphalt = mat("Aspal", (0.012, 0.012, 0.014), (0.06, 0.06, 0.065), 9, (0.65, 0.92),
              bumps=[('noise', 55, 0.8, 0.02)])
steel = mat("Logam_Kinclong", (0.50, 0.52, 0.55), (0.72, 0.73, 0.76), 5, (0.08, 0.25), 1.0)
ac_metal = mat("Logam_AC", (0.62, 0.64, 0.62), (0.78, 0.79, 0.76), 6, (0.22, 0.4), 0.6)
dark = mat("Logam_Gelap", (0.012, 0.012, 0.015), (0.04, 0.04, 0.045), 5, (0.3, 0.5), 0.7)
glass = mat("Kaca", (0.015, 0.05, 0.08), (0.05, 0.13, 0.18), 0.7, (0.03, 0.12), 0.6)
cloth = [('weave', 14, 0.7, 0.008), ('noise', 5, 0.5, 0.05)]
red = mat("Kain_Merah", (0.32, 0.015, 0.01), (0.50, 0.04, 0.025), 4, (0.85, 1.0), bumps=cloth)
blue = mat("Kain_Biru", (0.008, 0.045, 0.20), (0.025, 0.11, 0.36), 4, (0.85, 1.0), bumps=cloth)
cream = mat("Kain_Krem", (0.62, 0.55, 0.38), (0.82, 0.75, 0.56), 4, (0.85, 1.0), bumps=cloth)
yellow = mat("Cat_Kuning", (0.75, 0.42, 0.01), (0.90, 0.58, 0.03), 8, (0.5, 0.7))
white = mat("Cat_Putih", (0.70, 0.70, 0.66), (0.86, 0.85, 0.80), 8, (0.6, 0.85))
leaf = mat("Daun", (0.015, 0.09, 0.01), (0.07, 0.25, 0.03), 9, bumps=[('noise', 18, 1.0, 0.08)])

# ===== HELPER GEOMETRI =====
def obj(name, verts, faces, material):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob

def box(loc, size, material, bevel=0.01):
    x, y, z = (s / 2 for s in size)
    v = [(a * x, b * y, c * z) for c in (-1, 1)
         for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = obj("Balok", v, f, material)
    ob.location = loc
    if bevel:
        mod = ob.modifiers.new("Bevel", 'BEVEL')
        mod.width = min(bevel, min(size) * 0.3)
        mod.segments = 2
    return ob

def tube(points, radius, material, closed=False):
    cu = bpy.data.curves.new("Pipa", 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.use_fill_caps = '3D', radius, True
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    sp.use_cyclic_u = closed
    cu.materials.append(material)
    scene.collection.objects.link(bpy.data.objects.new("Pipa", cu))

def text(body, loc, size, material):
    cu = bpy.data.curves.new("Teks", 'FONT')
    cu.body, cu.size, cu.extrude = body, size, 0.012
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.materials.append(material)
    ob = bpy.data.objects.new("Teks", cu)
    scene.collection.objects.link(ob)
    ob.location, ob.rotation_euler.x = loc, math.pi / 2

def window(x, z, w=1.25, h=1.65):
    box((x, -0.02, z), (w, 0.05, h), glass, 0)
    for dx in (-w / 2, 0, w / 2):
        box((x + dx, -0.075, z), (0.065, 0.08, h), steel)
    for dz in (-h / 2, h * 0.22, h / 2):
        box((x, -0.08, z + dz), (w + 0.065, 0.08, 0.065), steel)
    box((x, -0.13, z - h / 2 - 0.09), (w + 0.3, 0.28, 0.1), trim)
    box((x, -0.11, z + h / 2 + 0.13), (w + 0.34, 0.24, 0.14), carved)

def ac_unit(x, z):
    box((x, -0.25, z), (0.85, 0.34, 0.55), ac_metal, 0.04)
    cx = x - 0.14
    for r in (0.07, 0.14, 0.21):
        tube([(cx + r * math.cos(a * math.pi / 16), -0.43, z + r * math.sin(a * math.pi / 16))
              for a in range(32)], 0.009, dark, True)
    for i in range(6):
        box((x + 0.27, -0.425, z - 0.17 + i * 0.068), (0.2, 0.015, 0.022), dark, 0)
    for dx in (-0.3, 0.3):
        box((x + dx, -0.22, z - 0.31), (0.05, 0.44, 0.05), dark)
    tube([(x + 0.43, -0.22, z), (x + 0.55, -0.12, z - 0.1),
          (x + 0.57, -0.05, z - 0.9)], 0.022, white)

def awning(x, width, z, main):
    nx, ny = 48, 12
    def pos(i, j):
        t = j / ny
        sag = 0.06 * math.sin(math.pi * t) * abs(math.sin(math.pi * i / 6))
        return (x - width / 2 + width * i / nx, -0.08 - 1.15 * t, z - 0.5 * t - sag)
    for s in range(8):
        material = main if s % 2 == 0 else cream
        v = [pos(s * 6 + i, j) for j in range(ny + 1) for i in range(7)]
        f = [(j * 7 + i, (j + 1) * 7 + i, (j + 1) * 7 + i + 1, j * 7 + i + 1)
             for j in range(ny) for i in range(6)]
        obj("Awning", v, f, material).modifiers.new("Tebal", 'SOLIDIFY').thickness = 0.012
        top = [pos(s * 6 + i, ny) for i in range(7)]
        low = [(p[0], p[1], p[2] - 0.14 - 0.09 * math.sin(math.pi * i / 6))
               for i, p in enumerate(top)]
        obj("Rumbai", top + low, [(i, i + 7, i + 8, i + 1) for i in range(6)], material)
    for dx in (-width / 2, width / 2):
        tube([(x + dx, 0, z - 0.85), (x + dx, -1.23, z - 0.5), (x + dx, 0, z)], 0.022, steel)

# ===== TIGA UNIT RUKO =====
B, W = 0.18, 4.0
shops = [("TOKO MAJU JAYA", red, red), ("WARUNG KOPI", blue, blue),
         ("APOTEK SEHAT", dark, red)]
for n, (title, sign, fabric) in enumerate(shops):
    x = (n - 1) * W
    top = B + 9.4 + (0.35 if n == 1 else 0)
    box((x, 2.5, (B + top) / 2), (W - 0.04, 5.0, top - B), walls[n], 0.025)
    for dx in (-1.9, 1.9):
        box((x + dx, -0.09, (B + top) / 2), (0.18, 0.18, top - B), trim, 0.025)
        box((x + dx, -0.15, B + 0.35), (0.3, 0.3, 0.7), stone, 0.02)
    for z in (B + 3.45, B + 6.4, top - 0.55):
        box((x, -0.15, z), (W, 0.3, 0.14), trim, 0.03)
    box((x, -0.07, top - 0.25), (3.55, 0.14, 0.42), carved)
    box((x, -0.02, top + 0.08), (W, 0.34, 0.16), trim, 0.03)
    for z in (B + 4.9, B + 7.9):
        for dx in (-0.95, 0.95):
            window(x + dx, z)
    ac_unit(x - 1.05 if n != 1 else x + 0.95, B + 3.95)
    if n != 1:
        ac_unit(x + 0.85, B + 6.8)
    # lantai dasar: rolling door atau etalase kaca
    if n == 2:
        box((x, -0.025, B + 1.25), (3.35, 0.05, 2.45), glass, 0)
        for dx in (-1.68, -0.55, 0.55, 1.68):
            box((x + dx, -0.08, B + 1.25), (0.075, 0.09, 2.5), steel)
        for dx in (-0.1, 0.1):
            tube([(x + dx, -0.16, B + 0.9), (x + dx, -0.16, B + 1.45)], 0.022, steel)
    else:
        for i in range(23):
            box((x, -0.05, B + 0.07 + i * 0.11), (3.35, 0.08, 0.098), steel, 0.025)
        box((x, -0.11, B + 0.16), (0.3, 0.05, 0.08), dark)
    box((x, -0.11, B + 2.66), (3.5, 0.22, 0.22), dark, 0.04)
    awning(x, 3.55, B + 2.72, fabric)
    box((x, -0.16, B + 3.02), (3.45, 0.12, 0.54), sign, 0.03)
    text(title, (x, -0.235, B + 3.02), 0.3, yellow)
    tube([(x + 1.72, -0.22, top), (x + 1.72, -0.22, B)], 0.045, ac_metal)
    for dz in (1.2, 3.9, 6.9):
        box((x + 1.72, -0.2, B + dz), (0.14, 0.08, 0.05), dark)

# spanduk kain vertikal dan tandon air
box((-2.12, -0.32, B + 6.0), (0.55, 0.02, 2.5), blue, 0)
for i, huruf in enumerate("PROMO"):
    text(huruf, (-2.12, -0.345, B + 6.9 - i * 0.45), 0.34, white)
for dz in (7.27, 4.73):
    tube([(-2.42, -0.32, B + dz), (-1.82, -0.32, B + dz), (-1.82, 0, B + dz)], 0.02, steel)
tube([(3.6, 2.0, 9.55), (3.6, 2.0, 10.75)], 0.6, steel)

# ===== TROTOAR, ASPAL, MARKA, POT =====
box((0, -1.25, B / 2), (22, 2.7, B), paving, 0.02)
box((0, -6.6, -0.1), (30, 8.0, 0.2), asphalt, 0)
box((0, 3.0, -0.12), (30, 11.5, 0.2), asphalt, 0)
for i in range(44):
    box((-10.75 + i * 0.5, -2.66, 0.11), (0.49, 0.18, 0.22),
        yellow if i % 2 else dark, 0.025)
for i in range(9):
    box((-12 + i * 3, -6.0, 0.004), (1.5, 0.12, 0.008), white, 0)
for x in (-5.6, -2.0, 2.0, 5.6):
    tube([(x, -0.55, B), (x, -0.55, B + 0.38)], 0.2, stone)
    for i in range(22):
        p = Vector((x + random.uniform(-0.2, 0.2), -0.55 + random.uniform(-0.18, 0.18),
                    B + random.uniform(0.48, 0.85)))
        tube([(x, -0.55, B + 0.35), p], 0.012, leaf)
        tube([p, p + Vector((random.uniform(-0.1, 0.1), -0.05, 0.08))], 0.04, leaf)

# ===== TIANG DAN KABEL =====
for x in (-6.7, 6.7):
    tube([(x, -2.3, 0), (x, -2.3, 9.3)], 0.11, stone)
    for z in (8.7, 9.15):
        box((x, -2.3, z), (0.12, 1.0, 0.08), dark)
for k in range(5):
    y, z, sag = -2.75 + k * 0.22, 8.75 + (k % 2) * 0.45, 0.35 + k * 0.09
    tube([(-13 + 6.3 * s + (13.4 * i / 30 if s == 1 else 6.3 * i / 30 * (1 - s / 2) * (1 if s == 0 else 0)), y, z)
          for s in (1,) for i in range(31)], 0.001, dark) if False else None
    tube([(-6.7 + 13.4 * i / 30, y, z - sag * 4 * (i / 30) * (1 - i / 30))
          for i in range(31)], 0.014, dark)
    for x in (-6.7, 6.7):
        tube([(x, y, z), (x * 2, y, z - 0.2)], 0.014, dark)
for x in (-4.5, 0.3, 4.4):
    tube([(-6.7, -2.3, 8.7), ((x - 6.7) / 2, -1.2, 6.9), (x, -0.15, B + 6.5)], 0.012, dark)

# ===== (5) DIRECTIONAL SHADOW: MATAHARI =====
sun = bpy.data.lights.new("Matahari", 'SUN')
sun.energy, sun.color, sun.angle = 4.0, (1.0, 0.89, 0.72), math.radians(0.8)
sun.use_shadow = True
sun_ob = bpy.data.objects.new("Matahari", sun)
sun_ob.rotation_euler = (math.radians(48), 0, math.radians(-35))
scene.collection.objects.link(sun_ob)
world = bpy.data.worlds.new("Langit")
scene.world, world.use_nodes = world, True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.38, 0.58, 0.85, 1)
bg.inputs['Strength'].default_value = 0.65

# ===== KAMERA DAN RENDER =====
cam = bpy.data.cameras.new("Kamera")
cam.lens = 35
cam_ob = bpy.data.objects.new("Kamera", cam)
scene.collection.objects.link(cam_ob)
cam_ob.location = (8.5, -19.5, 4.8)
cam_ob.rotation_euler = (Vector((0, -0.5, 4.8)) - cam_ob.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam_ob

scene.render.engine = 'CYCLES'
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "//ruko_kota.png"
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
            area.spaces.active.shading.type = 'MATERIAL'
print("Selesai. Tekan F12 untuk render.")
