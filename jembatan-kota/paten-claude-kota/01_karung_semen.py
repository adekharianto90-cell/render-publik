import bpy
import bmesh
import math
import random
from mathutils import Vector, noise

random.seed(7)

# =========================================================
# BERSIHKAN SCENE
# =========================================================
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')

for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
for col in list(bpy.data.collections):
    bpy.data.collections.remove(col)
for block in (bpy.data.meshes, bpy.data.curves, bpy.data.materials,
              bpy.data.lights, bpy.data.cameras, bpy.data.worlds):
    for item in list(block):
        if item.users == 0:
            block.remove(item)

scene = bpy.context.scene


def link(ob):
    scene.collection.objects.link(ob)
    return ob


# =========================================================
# MATERIAL PROSEDURAL (menerapkan teknik 1 sampai 4)
# =========================================================
def make_mat(name, col1, col2, scale=8.0, rough=(0.7, 0.9), metal=0.0,
             bumps=(), ao_dist=0.18):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    coord = N.new('ShaderNodeTexCoord')

    def noise_tex(sc, detail=8.0, vec=None):
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = sc
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = 0.65
        L.new(vec or coord.outputs['Object'], n.inputs['Vector'])
        return n.outputs[0]

    def math_node(op, a, b):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    # [TEKNIK 1] PROCEDURAL NOISE untuk variasi warna
    base_noise = noise_tex(scale)
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (*col1, 1)
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = (*col2, 1)
    L.new(base_noise, ramp.inputs[0])

    # [TEKNIK 4] AMBIENT OCCLUSION menggelapkan celah dan bawah objek
    ao = N.new('ShaderNodeAmbientOcclusion')
    ao.samples = 16
    ao.inputs['Distance'].default_value = ao_dist
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 0.85
    L.new(ramp.outputs[0], mix.inputs[6])
    L.new(ao.outputs['AO'], mix.inputs[7])
    L.new(mix.outputs[2], bsdf.inputs['Base Color'])

    # [TEKNIK 3] ROUGHNESS MAP: nilai rendah = kinclong, tinggi = kusam
    mr = N.new('ShaderNodeMapRange')
    mr.inputs[1].default_value = 0.3
    mr.inputs[2].default_value = 0.7
    mr.inputs[3].default_value = rough[0]
    mr.inputs[4].default_value = rough[1]
    L.new(noise_tex(scale * 2.3, 5.0), mr.inputs[0])
    L.new(mr.outputs[0], bsdf.inputs['Roughness'])
    bsdf.inputs['Metallic'].default_value = metal

    # [TEKNIK 2] BUMP MAPPING: serat kain, ukiran kayu, pori batu, nat bata
    normal = None
    for kind, sc, strength, dist in bumps:
        if kind == 'noise':
            height = noise_tex(sc, 10.0)
        elif kind == 'weave':
            waves = []
            for axis in ('X', 'Y', 'Z'):
                w = N.new('ShaderNodeTexWave')
                w.wave_type = 'BANDS'
                w.bands_direction = axis
                w.inputs['Scale'].default_value = sc
                w.inputs['Distortion'].default_value = 1.2
                L.new(coord.outputs['Object'], w.inputs['Vector'])
                waves.append(w.outputs[1])
            height = math_node('MULTIPLY', math_node('ADD', math_node(
                'ADD', waves[0], waves[1]), waves[2]), 0.33)
        elif kind == 'wood':
            w = N.new('ShaderNodeTexWave')
            w.wave_type = 'BANDS'
            w.bands_direction = 'Y'
            w.inputs['Scale'].default_value = sc
            w.inputs['Distortion'].default_value = 7.0
            w.inputs['Detail'].default_value = 3.0
            L.new(coord.outputs['Object'], w.inputs['Vector'])
            height = w.outputs[1]
        else:  # 'brick'
            sep = N.new('ShaderNodeSeparateXYZ')
            comb = N.new('ShaderNodeCombineXYZ')
            L.new(coord.outputs['Object'], sep.inputs[0])
            L.new(sep.outputs['X'], comb.inputs['X'])
            L.new(sep.outputs['Z'], comb.inputs['Y'])
            br = N.new('ShaderNodeTexBrick')
            br.inputs['Scale'].default_value = sc
            br.inputs['Mortar Size'].default_value = 0.025
            L.new(comb.outputs[0], br.inputs['Vector'])
            height = math_node('SUBTRACT', 1.0, br.outputs[1])
            mortar = N.new('ShaderNodeMix')
            mortar.data_type = 'RGBA'
            L.new(br.outputs[1], mortar.inputs[0])
            L.new(ramp.outputs[0], mortar.inputs[6])
            mortar.inputs[7].default_value = (0.32, 0.30, 0.27, 1)
            L.new(mortar.outputs[2], mix.inputs[6])

        bump = N.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = strength
        bump.inputs['Distance'].default_value = dist
        L.new(height, bump.inputs['Height'])
        if normal:
            L.new(normal, bump.inputs['Normal'])
        normal = bump.outputs['Normal']
    if normal:
        L.new(normal, bsdf.inputs['Normal'])
    return m


paper = make_mat("Kertas_Karung", (0.36, 0.24, 0.12), (0.55, 0.41, 0.23), 5,
                 (0.75, 0.95), bumps=[('weave', 22, 0.35, 0.004),
                                      ('noise', 9, 0.5, 0.025)])
label_white = make_mat("Label_Putih", (0.68, 0.66, 0.58), (0.82, 0.80, 0.72), 14,
                       (0.65, 0.85), bumps=[('weave', 22, 0.25, 0.003)])
label_red = make_mat("Label_Merah", (0.40, 0.015, 0.01), (0.55, 0.035, 0.02), 16,
                     (0.55, 0.75), bumps=[('weave', 22, 0.2, 0.003)])
ink = make_mat("Tinta", (0.008, 0.012, 0.04), (0.02, 0.03, 0.08), 20, (0.5, 0.7))
cement = make_mat("Semen_Bubuk", (0.20, 0.20, 0.19), (0.40, 0.39, 0.37), 18,
                  (0.9, 1.0), bumps=[('noise', 45, 0.8, 0.018),
                                     ('noise', 220, 0.6, 0.004)])
wood = make_mat("Kayu_Palet", (0.15, 0.065, 0.022), (0.40, 0.22, 0.085), 4,
                (0.6, 0.85), bumps=[('wood', 9, 0.7, 0.008),
                                    ('noise', 60, 0.35, 0.006)])
steel = make_mat("Logam_Kinclong", (0.52, 0.54, 0.56), (0.72, 0.73, 0.75), 7,
                 (0.08, 0.28), metal=1.0, bumps=[('noise', 90, 0.08, 0.002)])
burlap = make_mat("Kain_Goni_Kusam", (0.20, 0.13, 0.055), (0.34, 0.24, 0.11), 12,
                  (0.88, 1.0), bumps=[('weave', 18, 0.9, 0.007)])
dirt = make_mat("Tanah_Proyek", (0.075, 0.035, 0.014), (0.27, 0.15, 0.065), 1.6,
                (0.85, 1.0), bumps=[('noise', 6, 0.7, 0.06),
                                    ('noise', 38, 0.6, 0.015)])
stone = make_mat("Batu", (0.09, 0.085, 0.075), (0.30, 0.28, 0.25), 11,
                 (0.75, 0.95), bumps=[('noise', 25, 0.9, 0.025)])
sand = make_mat("Pasir", (0.30, 0.19, 0.08), (0.52, 0.36, 0.17), 30,
                (0.9, 1.0), bumps=[('noise', 110, 0.8, 0.008)])
brick = make_mat("Tembok_Bata", (0.27, 0.055, 0.022), (0.47, 0.13, 0.05), 3,
                 (0.75, 0.95), bumps=[('brick', 3.0, 0.8, 0.025),
                                      ('noise', 30, 0.5, 0.012)])


# =========================================================
# HELPER GEOMETRI
# =========================================================
def mesh_obj(name, verts, faces, mat, smooth=True, recalc=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if recalc:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    me.update()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = smooth
    return link(bpy.data.objects.new(name, me))


def box(name, size, loc, mat, rot_z=0.0, bevel=0.006):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler.z = rot_z
    if bevel:
        mod = ob.modifiers.new("Bevel", 'BEVEL')
        mod.width = bevel
        mod.segments = 2
    return ob


def tube(name, points, radius, mat, cyclic=False):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    sp.use_cyclic_u = cyclic
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))


def patch(name, mapping, x0, x1, y0, y1, mat, parent, nx=30, ny=20):
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            verts.append(mapping(x0 + (x1 - x0) * i / nx,
                                 y0 + (y1 - y0) * j / ny, 0))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = mesh_obj(name, verts, faces, mat, recalc=False)
    ob.parent = parent
    return ob


def text_on(body, size, cx, cy, mapping, parent, mat, layer=2):
    cu = bpy.data.curves.new("TeksKurva", 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.offset = size * 0.012
    tmp = link(bpy.data.objects.new("TeksTmp", cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(cu)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=3, use_grid_fill=True)
    for v in bm.verts:
        v.co = mapping(v.co.x + cx, v.co.y + cy, layer)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = link(bpy.data.objects.new("Teks_" + body, me))
    ob.parent = parent
    return ob


# =========================================================
# KARUNG SEMEN TERTUTUP (bentuk bantal + label)
# =========================================================
SL, SW, SH = 0.80, 0.50, 0.19


def sack_point(u, v, side, seed):
    x = SL / 2 * u * (1 - 0.045 * (1 - v * v))
    y = SW / 2 * v * (1 - 0.07 * (1 - u * u))
    f = max(0.0, (1 - abs(u) ** 6) * (1 - abs(v) ** 4)) ** 0.42
    z = side * SH * (0.58 if side > 0 else 0.42) * f
    z += noise.noise(Vector((x * 7 + seed, y * 7, side))) * 0.012 * f
    return Vector((x, y, z))


def make_sack(name, loc, rot, seed, labeled=True):
    nx, ny = 48, 36
    verts, faces, index = [], [], {}

    def vid(i, j, side):
        edge = i in (0, nx) or j in (0, ny)
        key = (i, j, 0 if edge else side)
        if key not in index:
            index[key] = len(verts)
            verts.append(sack_point(2 * i / nx - 1, 2 * j / ny - 1, side, seed))
        return index[key]

    for side in (1, -1):
        for j in range(ny):
            for i in range(nx):
                q = [vid(i, j, side), vid(i + 1, j, side),
                     vid(i + 1, j + 1, side), vid(i, j + 1, side)]
                faces.append(q if side > 0 else q[::-1])
    ob = mesh_obj(name, verts, faces, paper)
    ob.location = loc
    ob.rotation_euler = rot

    # jahitan di kedua ujung karung
    for u in (-0.91, 0.91):
        pts = [sack_point(u, -0.94 + 1.88 * k / 30, 1, seed) + Vector((0, 0, 0.003))
               for k in range(31)]
        tube(name + "_Jahitan", pts, 0.0035, burlap).parent = ob

    if labeled:
        def top(x, y, layer):
            u, v = x / (SL / 2), y / (SW / 2)
            u = x / (SL / 2 * (1 - 0.045 * (1 - v * v)))
            v = y / (SW / 2 * (1 - 0.07 * (1 - u * u)))
            return sack_point(u, v, 1, seed) + Vector((0, 0, 0.005 + 0.002 * layer))

        patch(name + "_Label", top, -0.27, 0.27, -0.17, 0.17, label_white, ob)
        patch(name + "_Pita", lambda x, y, l: top(x, y, 1),
              -0.27, 0.27, 0.0, 0.105, label_red, ob)
        text_on("SEMEN", 0.095, 0, 0.053, top, ob, label_white, 2)
        text_on("PORTLAND", 0.058, 0, -0.050, top, ob, ink, 1)
        text_on("BERAT BERSIH 50 kg", 0.030, 0, -0.120, top, ob, ink, 1)
    return ob


# =========================================================
# PALET KAYU + PAKU LOGAM
# =========================================================
for y in (-0.44, 0.0, 0.44):
    box("Palet_Bawah", (1.20, 0.12, 0.024), (0, y, 0.012), wood)
    for x in (-0.54, 0.0, 0.54):
        box("Palet_Balok", (0.12, 0.12, 0.09), (x, y, 0.069), wood)
for x in (-0.54, 0.0, 0.54):
    box("Palet_Penyambung", (0.12, 1.00, 0.018), (x, 0, 0.123), wood)
for k in range(7):
    y = -0.44 + k * (0.88 / 6)
    box("Palet_Atas", (1.20, 0.115, 0.024), (0, y, 0.144), wood)
    for x in (-0.54, 0.0, 0.54):
        for dy in (-0.03, 0.03):
            tube("Paku", [(x, y + dy, 0.153), (x, y + dy, 0.159)], 0.008, steel)

# =========================================================
# TUMPUKAN KARUNG
# =========================================================
z0, step = 0.156 + SH * 0.42, 0.155
n = 0
for layer in range(3):
    for s in (-0.25, 0.25):
        n += 1
        jit = random.uniform(-0.015, 0.015)
        if layer % 2 == 0:
            loc, rz = (s + jit, jit, z0 + layer * step), math.pi / 2
        else:
            loc, rz = (jit, s + jit, z0 + layer * step), 0.0
        make_sack(f"Karung_{n}", loc,
                  (0, 0, rz + random.uniform(-0.04, 0.04)), n * 3.1,
                  labeled=(layer == 2))
make_sack("Karung_Puncak", (-0.04, 0.02, z0 + 3 * step),
          (0, 0, math.radians(12)), 31.0)
make_sack("Karung_Sandar", (-0.16, -0.66, 0.25),
          (math.radians(75), 0, math.radians(-3)), 43.0)

# =========================================================
# KARUNG TERBUKA
# =========================================================
OH, OP = 0.56, 4.0


def open_radii(t):
    bulge = math.sin(math.pi * min(t, 1.0))
    flare = max(0.0, t - 0.82)
    return (0.215 * (1 + 0.07 * bulge + 0.45 * flare),
            0.140 * (1 + 0.22 * bulge + 0.70 * flare))


def open_point(a, t):
    rx, ry = open_radii(t)
    c, s = math.cos(a), math.sin(a)
    w = 1 + 0.045 * noise.noise(Vector((c * 3, s * 3, t * 7)))
    x = math.copysign(abs(c) ** (2 / OP), c) * rx * w
    y = math.copysign(abs(s) ** (2 / OP), s) * ry * w
    z = t * OH
    if t > 0.8:
        z += (t - 0.8) * 0.36 * noise.noise(Vector((c * 4, s * 4, 2.0)))
    return Vector((x, y, z))


seg, rings = 72, 32
verts = [open_point(2 * math.pi * i / seg, j / rings)
         for j in range(rings + 1) for i in range(seg)]
faces = []
for j in range(rings):
    for i in range(seg):
        a, b = j * seg + i, j * seg + (i + 1) % seg
        faces.append((a, b, b + seg, a + seg))
faces.append(tuple(range(seg))[::-1])
opened = mesh_obj("Karung_Terbuka", verts, faces, paper, recalc=False)
opened.location = (0.98, -0.38, 0.006)
opened.rotation_euler.z = math.radians(8)
sol = opened.modifiers.new("Tebal", 'SOLIDIFY')
sol.thickness = 0.008
sol.offset = 0

tube("Lipatan_Bibir", [open_point(2 * math.pi * i / seg, 1.0) for i in range(seg)],
     0.011, paper, cyclic=True).parent = opened


def front(x, z, layer):
    t = z / OH
    rx, _ = open_radii(t)
    c = max(-1.0, min(1.0, math.copysign(abs(x / rx) ** (OP / 2), x)))
    p = open_point(-math.acos(c), t)
    p.y -= 0.007 + 0.002 * layer
    return p


patch("Buka_Label", front, -0.16, 0.16, 0.11, 0.37, label_white, opened)
patch("Buka_Pita", lambda x, z, l: front(x, z, 1),
      -0.16, 0.16, 0.245, 0.335, label_red, opened)
text_on("SEMEN", 0.072, 0, 0.29, front, opened, label_white, 2)
text_on("PORTLAND", 0.045, 0, 0.202, front, opened, ink, 1)
text_on("50 kg", 0.040, 0, 0.145, front, opened, ink, 1)


def mound(name, rx, ry, height, loc, mat, p=2.0, rough=0.012, segs=72, rings=18):
    verts = [(0, 0, height)]
    faces = []
    for j in range(1, rings + 1):
        r = j / rings
        for i in range(segs):
            a = 2 * math.pi * i / segs
            c, s = math.cos(a), math.sin(a)
            x = math.copysign(abs(c) ** (2 / p), c) * rx * r
            y = math.copysign(abs(s) ** (2 / p), s) * ry * r
            z = height * (1 - r ** 1.6)
            z += rough * noise.noise(Vector((x * 18, y * 18, 1.3))) * (1 - r * r)
            verts.append((x, y, max(z, 0.0)))
    for i in range(segs):
        faces.append((0, 1 + i, 1 + (i + 1) % segs))
    for j in range(rings - 1):
        for i in range(segs):
            a = 1 + j * segs + i
            b = 1 + j * segs + (i + 1) % segs
            faces.append((a, a + segs, b + segs, b))
    ob = mesh_obj(name, verts, faces, mat, recalc=False)
    ob.location = loc
    return ob


rx, ry = open_radii(0.86)
isi = mound("Isi_Semen", rx * 0.99, ry * 0.99, 0.085, (0, 0, 0.47),
            cement, p=OP, rough=0.025)
isi.parent = opened

# =========================================================
# TUMPAHAN DAN DEBU SEMEN
# =========================================================
mound("Tumpahan_Utama", 0.27, 0.19, 0.075, (0.83, -0.69, 0.004), cement, rough=0.022)
mound("Tumpahan_Kecil", 0.15, 0.11, 0.028, (0.56, -0.86, 0.004), cement)

bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
dust_me = bpy.data.meshes.new("Butiran")
bm.to_mesh(dust_me)
bm.free()
dust_me.materials.append(cement)
for i in range(1400):
    ob = link(bpy.data.objects.new("Debu", dust_me))
    ob.location = (random.gauss(0.72, 0.30), random.gauss(-0.73, 0.20), 0.004)
    s = random.uniform(0.002, 0.009)
    ob.scale = (s, s, s * 0.5)

# =========================================================
# LANTAI TANAH, BATU, DAN TEMBOK BATA
# =========================================================
res, half = 160, 8.0
verts, faces = [], []
for j in range(res + 1):
    for i in range(res + 1):
        x = -half + 2 * half * i / res
        y = -half + 2 * half * j / res
        z = -0.012 + 0.012 * noise.noise(Vector((x * 2.2, y * 2.2, 0)))
        verts.append((x, y, z))
for j in range(res):
    for i in range(res):
        a = j * (res + 1) + i
        faces.append((a, a + 1, a + res + 2, a + res + 1))
mesh_obj("Lantai_Tanah", verts, faces, dirt, recalc=False)


def rock(loc, size):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=size)
    offset = Vector((random.random() * 20, random.random() * 20, 0))
    for v in bm.verts:
        v.co *= 1 + 0.45 * noise.noise(v.co.normalized() * 1.8 + offset)
        v.co.z *= 0.6
    me = bpy.data.meshes.new("Batu")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(stone)
    ob = link(bpy.data.objects.new("Batu", me))
    ob.location = (loc[0], loc[1], size * 0.3)
    ob.rotation_euler.z = random.uniform(0, 6.28)


for i in range(160):
    x, y = random.uniform(-2.8, 2.8), random.uniform(-2.2, 1.2)
    if abs(x) < 0.75 and abs(y) < 0.75:
        continue
    rock((x, y), random.uniform(0.008, 0.045))

box("Tembok", (4.2, 0.18, 1.05), (-0.2, 1.25, 0.52), brick, bevel=0.01)
for k in range(9):
    box("Bata_Lepas", (0.23, 0.11, 0.065),
        (1.45 + (k % 3) * 0.02, 0.45 + (k % 3) * 0.13, 0.033 + (k // 3) * 0.066),
        brick, rot_z=random.uniform(-0.12, 0.12), bevel=0.008)

# =========================================================
# PASIR, SEKOP, EMBER LOGAM, KAIN GONI
# =========================================================
mound("Gundukan_Pasir", 0.46, 0.38, 0.23, (-1.22, 0.15, 0.0), sand, rough=0.035)

grip_top = Vector((-0.98, 0.04, 0.92))
neck = Vector((-1.19, 0.08, 0.34))
axis = (neck - grip_top).normalized()
side_dir = axis.cross(Vector((0, -1, 0))).normalized()
face_dir = side_dir.cross(axis).normalized()
tube("Sekop_Gagang", [grip_top, neck], 0.022, wood)
tube("Sekop_Leher", [neck - axis * 0.08, neck + axis * 0.07], 0.027, steel)
tube("Sekop_Pegangan", [grip_top - side_dir * 0.085, grip_top + side_dir * 0.085],
     0.022, wood)

verts, faces = [], []
for j in range(13):
    t = j / 12
    width = 0.12 * (1 - 0.35 * t ** 3)
    for i in range(13):
        u = i / 6 - 1
        verts.append(neck + axis * (0.04 + 0.28 * t) + side_dir * (u * width)
                     + face_dir * (0.035 * u * u))
for j in range(12):
    for i in range(12):
        a = j * 13 + i
        faces.append((a, a + 1, a + 14, a + 13))
blade = mesh_obj("Sekop_Mata", verts, faces, steel)
blade.modifiers.new("Tebal", 'SOLIDIFY').thickness = 0.006

bx, by = -0.99, -0.45
verts, faces = [], []
for j, (r, z) in enumerate(((0.135, 0.006), (0.18, 0.31))):
    for i in range(64):
        a = 2 * math.pi * i / 64
        verts.append((bx + r * math.cos(a), by + r * math.sin(a), z))
for i in range(64):
    faces.append((i, (i + 1) % 64, 64 + (i + 1) % 64, 64 + i))
faces.append(tuple(range(64))[::-1])
ember = mesh_obj("Ember", verts, faces, steel, smooth=False, recalc=False)
ember.modifiers.new("Tebal", 'SOLIDIFY').thickness = 0.006
for r, z in ((0.181, 0.31), (0.15, 0.09)):
    tube("Ember_Ring",
         [(bx + r * math.cos(i / 48 * 6.283), by + r * math.sin(i / 48 * 6.283), z)
          for i in range(48)], 0.008, steel, cyclic=True)
tube("Ember_Pegangan",
     [(bx + 0.183 * math.cos(math.pi * i / 24),
       by - 0.17 * math.sin(math.pi * i / 24),
       0.30 - 0.11 * math.sin(math.pi * i / 24) + 0.015) for i in range(25)],
     0.006, steel)
mound("Semen_Ember", 0.163, 0.163, 0.04, (bx, by, 0.23), cement)

verts, faces = [], []
for j in range(31):
    for i in range(41):
        x = -0.24 + 0.48 * i / 40
        y = -0.17 + 0.34 * j / 30
        fold = abs(noise.noise(Vector((x * 9, y * 9, 4.0))))
        verts.append((x, y, 0.012 + 0.065 * fold))
for j in range(30):
    for i in range(40):
        a = j * 41 + i
        faces.append((a, a + 1, a + 42, a + 41))
kain = mesh_obj("Kain_Goni", verts, faces, burlap, recalc=False)
kain.location = (-0.58, -0.96, 0.0)
kain.rotation_euler.z = math.radians(18)
kain.modifiers.new("Tebal", 'SOLIDIFY').thickness = 0.005

# =========================================================
# PENCAHAYAAN
# =========================================================
# [TEKNIK 5] DIRECTIONAL SHADOW dari lampu matahari (Sun)
sun_data = bpy.data.lights.new("Matahari", 'SUN')
sun_data.energy = 4.2
sun_data.color = (1.0, 0.91, 0.77)
sun_data.angle = math.radians(1.0)   # sudut kecil = bayangan tegas
sun_data.use_shadow = True
sun = link(bpy.data.objects.new("Matahari", sun_data))
sun.rotation_euler = (math.radians(50), 0, math.radians(-42))

fill_data = bpy.data.lights.new("Pengisi", 'AREA')
fill_data.energy = 18
fill_data.size = 2.5
fill_data.color = (0.72, 0.82, 1.0)
fill = link(bpy.data.objects.new("Pengisi", fill_data))
fill.location = (2.5, -1.2, 2.2)
fill.rotation_euler = (-fill.location).to_track_quat('-Z', 'Y').to_euler()

world = bpy.data.worlds.new("Langit")
scene.world = world
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.42, 0.58, 0.82, 1)
bg.inputs['Strength'].default_value = 0.55

# =========================================================
# KAMERA
# =========================================================
cam_data = bpy.data.cameras.new("Kamera")
cam_data.lens = 55
cam = link(bpy.data.objects.new("Kamera", cam_data))
cam.location = (2.25, -4.15, 2.30)
target = Vector((-0.05, -0.15, 0.40))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = (Vector((0.1, -0.5, 0.4)) - cam.location).length
cam_data.dof.aperture_fstop = 4.0

# =========================================================
# RENDER SETTINGS
# =========================================================
scene.render.engine = 'CYCLES'
scene.cycles.samples = 160
scene.cycles.preview_samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "//karung_semen.png"

try:
    scene.view_settings.view_transform = 'AgX'
except TypeError:
    scene.view_settings.view_transform = 'Filmic'

# tampilan viewport langsung dari kamera dengan mode Rendered
if bpy.context.screen:
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.shading.type = 'RENDERED'
            space.region_3d.view_perspective = 'CAMERA'

print("Selesai. Tekan F12 untuk render.")
