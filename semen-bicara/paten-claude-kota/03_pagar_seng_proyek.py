import bpy
import math
import random
from mathutils import Vector, noise

random.seed(21)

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
def mat(name, c1, c2, scale=3.0, rough=(0.7, 0.95), metal=0.0, bumps=(), rust=False):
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

    def mix(blend, fac, a, b):
        n = N.new('ShaderNodeMix')
        n.data_type, n.blend_type = 'RGBA', blend
        for i, v in ((0, fac), (6, a), (7, b)):
            if isinstance(v, (int, float, tuple)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[2]

    def remap(src, a, b, c, d):
        n = N.new('ShaderNodeMapRange')
        for i, v in zip((1, 2, 3, 4), (a, b, c, d)):
            n.inputs[i].default_value = v
        L.new(src, n.inputs[0])
        return n.outputs[0]

    # (1) PROCEDURAL NOISE: variasi warna tanah, batu, tembok
    nz = tex('Noise', scale)
    nz.inputs['Detail'].default_value = 9
    ramp = N.new('ShaderNodeValToRGB')
    for el, pos, col in zip(ramp.color_ramp.elements, (0.35, 0.68), (c1, c2)):
        el.position, el.color = pos, (*col, 1)
    L.new(nz.outputs[0], ramp.inputs[0])
    color = ramp.outputs[0]
    # (3) ROUGHNESS MAP: seng kinclong, karat dan kain kusam
    roughness = remap(tex('Noise', scale * 2.5).outputs[0], 0.3, 0.7, *rough)
    bsdf.inputs['Metallic'].default_value = metal
    if rust:
        mask = remap(tex('Noise', 1.3).outputs[0], 0.54, 0.64, 0.0, 1.0)
        color = mix('MIX', mask, color, (0.23, 0.065, 0.015, 1))
        for socket, base, target in (('Roughness', roughness, 0.92), ('Metallic', metal, 0.15)):
            out = mix('MIX', mask, base, (target,) * 3 + (1,))
            L.new(out, bsdf.inputs[socket])
    else:
        L.new(roughness, bsdf.inputs['Roughness'])
    # (4) AMBIENT OCCLUSION: gelap di celah dan kaki pagar
    ao = N.new('ShaderNodeAmbientOcclusion')
    ao.inputs['Distance'].default_value = 0.35
    L.new(mix('MULTIPLY', 0.85, color, ao.outputs['AO']), bsdf.inputs['Base Color'])
    # (2) BUMP MAPPING: pori batu, serat kain, ukiran, nat bata
    normal = None
    for kind, sc, strength, dist in bumps:
        bump = N.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = strength
        bump.inputs['Distance'].default_value = dist
        if kind == 'noise':
            height = tex('Noise', sc).outputs[0]
        elif kind == 'carve':
            height = tex('Voronoi', sc).outputs['Distance']
        elif kind == 'weave':
            add = N.new('ShaderNodeMath')
            for i, axis in enumerate(('X', 'Z')):
                wave = tex('Wave', sc)
                wave.bands_direction = axis
                L.new(wave.outputs[1], add.inputs[i])
            height = add.outputs[0]
        else:  # bata
            mp = N.new('ShaderNodeMapping')
            mp.inputs['Rotation'].default_value.x = math.pi / 2
            L.new(coord, mp.inputs['Vector'])
            br = tex('Brick', sc, mp.outputs[0])
            br.inputs['Mortar Size'].default_value = 0.025
            height = br.outputs[1]
            bump.invert = True
        L.new(height, bump.inputs['Height'])
        if normal:
            L.new(normal, bump.inputs['Normal'])
        normal = bump.outputs[0]
    if normal:
        L.new(normal, bsdf.inputs['Normal'])
    return m

zinc = mat("Seng", (0.42, 0.47, 0.50), (0.70, 0.73, 0.75), 2.5, (0.14, 0.38), 0.9,
           [('noise', 30, 0.15, 0.01)], rust=True)
zinc_blue = mat("Seng_Biru", (0.02, 0.12, 0.30), (0.05, 0.24, 0.48), 2.5, (0.2, 0.45), 0.55,
                [('noise', 30, 0.15, 0.01)], rust=True)
iron = mat("Besi", (0.06, 0.065, 0.07), (0.20, 0.20, 0.21), 8, (0.25, 0.55), 1.0,
           [('noise', 40, 0.3, 0.008)], rust=True)
wire = mat("Kawat", (0.45, 0.46, 0.48), (0.68, 0.69, 0.70), 9, (0.1, 0.25), 1.0)
cloth_bumps = [('weave', 16, 0.8, 0.008), ('noise', 4, 0.5, 0.05)]
banner = mat("Kain_Spanduk", (0.66, 0.62, 0.50), (0.82, 0.78, 0.66), 3, (0.85, 1.0),
             bumps=cloth_bumps)
yellow = mat("Cat_Kuning", (0.80, 0.45, 0.01), (0.95, 0.62, 0.03), 5, (0.45, 0.7))
red = mat("Cat_Merah", (0.40, 0.01, 0.008), (0.58, 0.04, 0.02), 5, (0.45, 0.7))
black = mat("Cat_Hitam", (0.008, 0.008, 0.008), (0.025, 0.025, 0.025), 5, (0.5, 0.7))
soil = mat("Tanah", (0.08, 0.035, 0.012), (0.30, 0.17, 0.07), 0.9,
           bumps=[('noise', 4, 0.8, 0.09), ('noise', 30, 0.6, 0.02)])
gravel = mat("Kerikil", (0.08, 0.075, 0.07), (0.38, 0.35, 0.30), 14,
             bumps=[('noise', 25, 0.8, 0.02)])
concrete = mat("Beton_Ukir", (0.22, 0.21, 0.19), (0.45, 0.43, 0.39), 6,
               bumps=[('carve', 12, 0.8, 0.03), ('noise', 40, 0.5, 0.01)])
brick = mat("Tembok_Bata", (0.28, 0.06, 0.025), (0.52, 0.16, 0.06), 2,
            bumps=[('brick', 2.0, 0.9, 0.035), ('noise', 25, 0.5, 0.015)])
plaster = mat("Tembok_Plester", (0.28, 0.30, 0.24), (0.55, 0.54, 0.43), 0.8,
              bumps=[('noise', 30, 0.6, 0.02)])
wood = mat("Kayu", (0.13, 0.055, 0.018), (0.38, 0.20, 0.07), 5,
           bumps=[('noise', 18, 0.7, 0.02)])

# ===== HELPER GEOMETRI =====
def link(name, data, parent=None):
    ob = bpy.data.objects.new(name, data)
    scene.collection.objects.link(ob)
    ob.parent = parent
    return ob

def obj(name, verts, faces, material, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    return link(name, me, parent)

def box(loc, size, material, parent=None, bevel=0.012):
    x, y, z = (s / 2 for s in size)
    v = [(a * x, b * y, c * z) for c in (-1, 1)
         for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    ob = obj("Balok", v, f, material, parent)
    ob.location = loc
    mod = ob.modifiers.new("Bevel", 'BEVEL')
    mod.width = min(bevel, min(size) * 0.3)
    mod.segments = 2
    return ob

def tube(points, radius, material, parent=None):
    cu = bpy.data.curves.new("Pipa", 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.use_fill_caps = '3D', radius, True
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    cu.materials.append(material)
    return link("Pipa", cu, parent)

def text(body, loc, size, material, parent=None):
    cu = bpy.data.curves.new("Teks", 'FONT')
    cu.body, cu.size, cu.extrude, cu.offset = body, size, 0.006, size * 0.012
    cu.align_x, cu.align_y = 'CENTER', 'CENTER'
    cu.materials.append(material)
    ob = link("Teks", cu, parent)
    ob.location, ob.rotation_euler.x = loc, math.pi / 2

def seng(p0, p1, material, height=2.1, parent=None):
    p0, p1 = Vector(p0), Vector(p1)
    length = (p1 - p0).length
    d = (p1 - p0) / length
    n = Vector((d.y, -d.x, 0))
    nx, nz = max(2, int(length / 0.02)), 8
    verts, faces = [], []
    for j in range(nz + 1):
        for i in range(nx + 1):
            s = length * i / nx
            wave = 0.028 * math.sin(2 * math.pi * s / 0.16)
            dent = 0.012 * noise.noise(p0 * 3 + Vector((s * 2, j * 0.6, 0)))
            verts.append(p0 + d * s + n * (wave + dent) + Vector((0, 0, 0.07 + height * j / nz)))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = obj("Seng", verts, faces, material, parent)
    for poly in ob.data.polygons:
        poly.use_smooth = True
    ob.modifiers.new("Tebal", 'SOLIDIFY').thickness = 0.004

# ===== PAGAR KELILING =====
runs = [((-6, -3), (-1.7, -3), 4), ((1.7, -3), (6, -3), 4), ((6, -3), (6, 3), 5),
        ((6, 3), (-6, 3), 10), ((-6, 3), (-6, -3), 5)]
count = 0
for a, b, parts in runs:
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d = (b - a).normalized()
    inward = Vector((-d.y, d.x, 0)) * 0.08
    for i in range(parts):
        p, q = a.lerp(b, i / parts), a.lerp(b, (i + 1) / parts)
        seng(p, q, zinc_blue if count % 4 == 1 else zinc, 2.1 + random.uniform(-0.05, 0.05))
        count += 1
    for i in range(parts + 1):
        p = a.lerp(b, i / parts) + inward
        tube([p, p + Vector((0, 0, 2.55))], 0.045, iron)
        box(p + Vector((0, 0, 0.05)), (0.24, 0.24, 0.14), concrete)
    for z in (0.4, 1.8):
        tube([a + inward + Vector((0, 0, z)), b + inward + Vector((0, 0, z))], 0.025, iron)
    # kawat berduri
    length = (b - a).length
    for z in (2.3, 2.43, 2.55):
        steps = int(length * 12)
        pts = [a.lerp(b, i / steps) + inward
               + Vector((0, 0, z - 0.035 * abs(math.sin(math.pi * length * i / steps / 1.1))))
               for i in range(steps + 1)]
        tube(pts, 0.007, wire)
        for p in pts[2::3]:
            tube([p + Vector((-0.025, -0.025, -0.025)), p + Vector((0.025, 0.025, 0.025))], 0.004, wire)
            tube([p + Vector((0.025, -0.025, -0.025)), p + Vector((-0.025, 0.025, 0.025))], 0.004, wire)

# ===== GERBANG DUA DAUN =====
for side, angle in ((-1, 0), (1, -38)):
    hinge = link("Engsel", None)
    hinge.location = (1.64 * side, -3, 0)
    hinge.rotation_euler.z = math.radians(angle)
    w = -1.62 * side
    seng((0, 0, 0), (w, 0, 0), zinc_blue, 2.0, hinge)
    for z in (0.12, 1.1, 2.08):
        tube([(0, -0.055, z), (w, -0.055, z)], 0.032, iron, hinge)
    for x in (0, w):
        tube([(x, -0.055, 0.1), (x, -0.055, 2.1)], 0.035, iron, hinge)
    tube([(0, -0.06, 0.15), (w, -0.06, 1.08)], 0.022, iron, hinge)
    box((w * 0.9, -0.1, 1.15), (0.18, 0.04, 0.06), wire, hinge)
    for i in range(8):
        box((w * (i + 0.5) / 8, -0.095, 0.3), (abs(w) / 8, 0.012, 0.2),
            yellow if i % 2 else black, hinge)
for x in (-1.7, 1.7):
    box((x, -3, 1.3), (0.14, 0.14, 2.6), iron)
    box((x, -3, 0.08), (0.34, 0.34, 0.2), concrete)

# ===== PAPAN PERINGATAN =====
def sign(x, z, w, h, bg, ink, lines):
    box((x, -3.11, z), (w, 0.05, h), bg)
    for dx in (-w / 2 + 0.07, w / 2 - 0.07):
        for dz in (-h / 2 + 0.07, h / 2 - 0.07):
            tube([(x + dx, -3.13, z + dz), (x + dx, -3.155, z + dz)], 0.022, wire)
    for body, dz, size in lines:
        text(body, (x, -3.143, z + dz), size, ink)

sign(-4.55, 1.35, 1.9, 1.1, yellow, black,
     [("AWAS!", 0.29, 0.34), ("ADA PROYEK", -0.09, 0.21), ("KONSTRUKSI", -0.35, 0.21)])
sign(2.75, 1.45, 1.55, 0.75, red, banner,
     [("DILARANG MASUK", 0.12, 0.155), ("SELAIN PETUGAS", -0.14, 0.14)])
sign(4.75, 1.2, 1.5, 1.05, yellow, black,
     [("GUNAKAN HELM", -0.19, 0.16), ("& SEPATU SAFETY", -0.39, 0.13)])
obj("Segitiga", [(4.45, -3.14, 1.27), (5.05, -3.14, 1.27), (4.75, -3.14, 1.68)],
    [(0, 1, 2)], black)
text("!", (4.75, -3.152, 1.43), 0.27, yellow)

# ===== SPANDUK KAIN BERKERUT =====
nx, ny = 80, 20
verts, faces = [], []
for j in range(ny + 1):
    for i in range(nx + 1):
        u, v = i / nx, j / ny
        x = -4.6 + 2.7 * u
        z = 0.22 + 0.5 * v - 0.05 * math.sin(math.pi * u) * v
        y = -3.11 - 0.022 * math.sin(u * 23 + v * 3) * math.sin(math.pi * u)
        verts.append((x, y, z))
for j in range(ny):
    for i in range(nx):
        a = j * (nx + 1) + i
        faces.append((a, a + 1, a + nx + 2, a + nx + 1))
obj("Spanduk", verts, faces, banner).modifiers.new("Tebal", 'SOLIDIFY').thickness = 0.006
text("PROYEK PEMBANGUNAN RUKO", (-3.25, -3.145, 0.52), 0.155, red)
text("Mohon maaf atas gangguan Anda", (-3.25, -3.145, 0.32), 0.11, black)
for x in (-4.6, -1.9):
    for z in (0.22, 0.72):
        tube([(x, -3.11, z), (x + (0.1 if x > -3 else -0.1), -3.03, z + 0.08)], 0.009, wood)

# ===== TANAH DAN KERIKIL =====
res, half = 180, 14.0
verts, faces = [], []
for j in range(res + 1):
    for i in range(res + 1):
        x, y = -half + 2 * half * i / res, -half + 2 * half * j / res
        verts.append((x, y, -0.025 + 0.025 * noise.noise(Vector((x * 1.7, y * 1.7, 0)))))
for j in range(res):
    for i in range(res):
        a = j * (res + 1) + i
        faces.append((a, a + 1, a + res + 2, a + res + 1))
obj("Tanah", verts, faces, soil)

t = (1 + 5 ** 0.5) / 2
ico = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t),
       (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
tri = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4),
       (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8),
       (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
stones = []
for k in range(5):
    pts = [Vector(p).normalized() * random.uniform(0.7, 1.3) for p in ico]
    stones.append(obj("Kerikil", pts, tri, gravel))
for i in range(1800):
    ob = stones[i] if i < 5 else link("Kerikil", random.choice(stones).data)
    near = i % 2
    ob.location = (random.uniform(-7.5, 7.5),
                   random.uniform(-4.4, -3.1) if near else random.uniform(-6.5, 2.8), 0.01)
    s = random.uniform(0.012, 0.05)
    ob.scale = (s, s * random.uniform(0.7, 1.3), s * 0.6)
    ob.rotation_euler.z = random.uniform(0, 6.28)

# ===== ISI LAHAN =====
for i in range(8):
    tube([(-4.5, -0.8 + i * 0.09, 0.08), (-1.8, -0.8 + i * 0.09, 0.08)], 0.025, iron)
for k in range(12):
    box((3.2 + (k % 4) * 0.02, 0.2 + (k % 3) * 0.02, 0.05 + k * 0.075), (2.0, 0.55, 0.065), wood)

# ===== TEMBOK TETANGGA =====
box((-3.6, 4.7, 1.8), (7.4, 0.3, 3.6), brick)
box((3.9, 4.8, 2.1), (7.4, 0.3, 4.2), plaster)
for x, w, z in ((-3.6, 7.5, 3.65), (3.9, 7.5, 4.25)):
    box((x, 4.72, z), (w, 0.5, 0.14), concrete)
for x in (2.0, 5.5):
    box((x, 4.62, 2.9), (1.1, 0.08, 0.9), iron)
    for dx in (-0.3, 0, 0.3):
        tube([(x + dx, 4.55, 2.47), (x + dx, 4.55, 3.33)], 0.018, wire)

# ===== (5) DIRECTIONAL SHADOW: SUN =====
sun = bpy.data.lights.new("Matahari", 'SUN')
sun.energy, sun.color, sun.angle = 4.0, (1.0, 0.89, 0.72), math.radians(0.8)
sun.use_shadow = True
link("Matahari", sun).rotation_euler = (math.radians(50), 0, math.radians(-35))
world = bpy.data.worlds.new("Langit")
scene.world, world.use_nodes = world, True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.40, 0.58, 0.83, 1)
bg.inputs['Strength'].default_value = 0.65

# ===== KAMERA DAN RENDER =====
cam = bpy.data.cameras.new("Kamera")
cam.lens = 35
cam_ob = link("Kamera", cam)
cam_ob.location = (8.0, -14.5, 6.0)
cam_ob.rotation_euler = (Vector((0, -0.4, 0.9)) - cam_ob.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam_ob
scene.render.engine = 'CYCLES'
scene.cycles.samples = 128
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "//pagar_seng_proyek.png"
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.region_3d.view_perspective = 'CAMERA'
            area.spaces.active.shading.type = 'MATERIAL'
print("Selesai. Tekan F12 untuk render.")
