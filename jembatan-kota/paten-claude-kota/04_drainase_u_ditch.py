# 04_drainase_u_ditch.py - Drainase U-Ditch tepi jalan (Blender 4.x, Run Script)
# Teknik: (1) Procedural Noise  (2) Bump Mapping  (3) Roughness Map
#         (4) Ambient Occlusion (5) Directional Shadow Sun
import bpy, bmesh, math, os, random
from mathutils import Vector

random.seed(4)
RENDER = True                      # False jika hanya ingin membangun scene
SEG, GAP, N, Y0 = 1.2, 0.025, 12, -4.8
PENUTUP = {2, 6, 7, 9}             # indeks segmen yang diberi penutup

# ---------- BERSIHKAN SCENE ----------
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for data in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
    for d in list(data):
        if d.users == 0:
            data.remove(d)
scene = bpy.context.scene

# ---------- MATERIAL ----------
def node(nt, tipe, **inputs):
    n = nt.nodes.new(tipe)
    for k, v in inputs.items():
        n.inputs[k.replace("_", " ")].default_value = v
    return n

def ramp(nt, src, c1, c2, p1=0.3, p2=0.7):
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[1].position = p1, p2
    e[0].color, e[1].color = (*c1, 1), (*c2, 1)
    nt.links.new(src, r.inputs["Fac"])
    return r.outputs["Color"]

def bump(nt, height, strength, dist, normal=None):
    b = node(nt, "ShaderNodeBump", Strength=strength, Distance=dist)
    nt.links.new(height, b.inputs["Height"])
    if normal:
        nt.links.new(normal, b.inputs["Normal"])
    return b.outputs["Normal"]

def material(nama, c1, c2, scale=6, rough=(0.7, 0.95), metal=0.0,
             bmp=0.5, ao=0.25, ukir=False, serat=False):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    bsdf = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    pos = geo.outputs["Position"]
    # (1) PROCEDURAL NOISE: warna dasar berbintik/bernoda
    besar = node(nt, "ShaderNodeTexNoise", Scale=scale, Detail=8, Roughness=0.65)
    halus = node(nt, "ShaderNodeTexNoise", Scale=scale * 9, Detail=3)
    L(pos, besar.inputs["Vector"])
    L(pos, halus.inputs["Vector"])
    warna = ramp(nt, besar.outputs["Fac"], c1, c2)
    # (4) AMBIENT OCCLUSION: gelapkan celah saluran & bawah kaki penutup
    if ao:
        occ = node(nt, "ShaderNodeAmbientOcclusion", Distance=ao)
        kali = nt.nodes.new("ShaderNodeVectorMath")
        kali.operation = 'SCALE'
        L(warna, kali.inputs[0])
        L(occ.outputs["AO"], kali.inputs["Scale"])
        warna = kali.outputs["Vector"]
    L(warna, bsdf.inputs["Base Color"])
    # (3) ROUGHNESS MAP: logam kinclong (rendah) vs kain kusam (tinggi)
    rg = ramp(nt, besar.outputs["Fac"], (rough[0],) * 3, (rough[1],) * 3)
    L(rg, bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metal
    # (2) BUMP MAPPING: pori beton, ukiran alur, serat karung
    nrm = bump(nt, halus.outputs["Fac"], bmp, 0.015)
    if ukir:
        vor = node(nt, "ShaderNodeTexVoronoi", Scale=2.5)
        vor.feature = 'DISTANCE_TO_EDGE'
        L(pos, vor.inputs["Vector"])
        retak = ramp(nt, vor.outputs["Distance"], (0, 0, 0), (1, 1, 1), 0.0, 0.025)
        nrm = bump(nt, retak, 0.6, 0.012, nrm)
        alur = node(nt, "ShaderNodeTexWave", Scale=3.5)
        alur.bands_direction = 'Y'
        L(pos, alur.inputs["Vector"])
        garis = ramp(nt, alur.outputs["Fac"], (0, 0, 0), (1, 1, 1), 0.05, 0.2)
        nrm = bump(nt, garis, 0.8, 0.015, nrm)
    if serat:
        for arah in ('X', 'Y'):
            w = node(nt, "ShaderNodeTexWave", Scale=22, Distortion=1.5)
            w.bands_direction = arah
            L(pos, w.inputs["Vector"])
            nrm = bump(nt, w.outputs["Fac"], 0.7, 0.006, nrm)
    L(nrm, bsdf.inputs["Normal"])
    return m

beton = material("Beton", (.16, .15, .13), (.42, .40, .36), 5, bmp=.7)
tutup = material("BetonTutup", (.22, .21, .19), (.48, .46, .42), 6, ukir=True)
paving = material("Trotoar", (.24, .17, .13), (.40, .31, .25), 4, ukir=True)
aspal = material("Aspal", (.012, .012, .013), (.07, .07, .072), 14, (.65, .9), bmp=1.0)
tanah = material("Lumpur", (.02, .014, .008), (.09, .065, .035), 3, (.45, .8))
logam = material("PipaBesi", (.32, .33, .35), (.62, .63, .66), 3, (.08, .24), 1.0, .08, .12)
karung = material("Karung", (.22, .14, .06), (.48, .34, .16), 8, (.85, 1.0), serat=True, ao=.1)
marka = material("Marka", (.5, .48, .4), (.8, .78, .68), 12, ao=0)
daun = [material(f"Daun{i}", a, b, 25, (.5, .75), ao=.05) for i, (a, b) in enumerate([
    ((.08, .12, .01), (.2, .28, .03)), ((.3, .16, .01), (.55, .34, .03)),
    ((.1, .04, .01), (.26, .12, .03))])]
plastik = material("Plastik", (.02, .12, .4), (.05, .25, .65), 5, (.2, .4), ao=.05)
kertas = material("Kertas", (.45, .45, .42), (.75, .74, .7), 9, ao=.05)

# ---------- HELPER GEOMETRI ----------
def obj(nama, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), halus=False):
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    if halus:
        for p in me.polygons:
            p.use_smooth = True
    o = bpy.data.objects.new(nama, me)
    o.location, o.rotation_euler = loc, rot
    scene.collection.objects.link(o)
    return o

def kotak(nama, size, loc, mat, bevel=0.01, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    o = obj(nama, bm, mat, loc, rot)
    if bevel:
        mod = o.modifiers.new("Bevel", 'BEVEL')
        mod.width, mod.segments = bevel, 2
    return o

def silinder(nama, r, p, panjang, mat, rot=(math.pi / 2, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r, radius2=r, depth=panjang)
    o = obj(nama, bm, mat, p, rot)
    mod = o.modifiers.new("Bevel", 'BEVEL')
    mod.width, mod.limit_method = 0.006, 'ANGLE'
    return o

def gumpal(nama, skala, loc, mat, kasar=0.15, sub=3, halus=True):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        v.co *= 1 + random.uniform(-kasar, kasar)
        v.co = Vector((v.co.x * skala[0], v.co.y * skala[1], v.co.z * skala[2]))
    return obj(nama, bm, mat, loc, (0, 0, random.uniform(0, 6.3)), halus)

# ---------- SALURAN U-DITCH BERDERET ----------
for i in range(N):
    y = Y0 + SEG * (i + 0.5)
    p = SEG - GAP
    geser = random.uniform(-0.006, 0.006)
    kotak("Dasar", (1.04, p, 0.12), (geser, y, -0.76), beton)
    for s in (-1, 1):
        kotak("Dinding", (0.12, p, 0.79), (s * 0.46 + geser, y, -0.315), beton, 0.018)
        kotak("Haunch", (0.1, p, 0.1), (s * 0.40 + geser, y, -0.70), beton, 0,
              (0, math.pi / 4, 0))
    if i in PENUTUP:
        for sx in (-1, 1):
            for sy in (-1, 1):
                kotak("KakiTutup", (0.09, 0.12, 0.035),
                      (sx * 0.455, y + sy * 0.45, 0.095), beton, 0.006)
        t = kotak("Penutup", (1.06, p - 0.03, 0.1), (geser, y, 0.161), tutup, 0.016)
        for sx in (-0.25, 0.25):
            lubang = kotak("LubangAngkat", (0.16, 0.05, 0.08), (sx, y, 0.2), tanah, 0)
            mod = t.modifiers.new("Lubang", 'BOOLEAN')
            mod.operation, mod.object = 'DIFFERENCE', lubang
            lubang.hide_render = True
            lubang.hide_set(True)

# ---------- ASPAL, TROTOAR, TANAH ----------
panjang, tengah = N * SEG, Y0 + N * SEG / 2
kotak("Aspal", (4.0, panjang, 0.6), (2.53, tengah, -0.29), aspal, 0)
kotak("TanahDasar", (9, panjang + 6, 0.2), (0, tengah, -0.93), tanah, 0)
kotak("BahuTanah", (1.8, panjang, 0.8), (-3.43, tengah, -0.4), tanah, 0)
for k in range(int(panjang / 0.6)):
    for j in range(4):
        kotak("Paving", (0.49, 0.585, 0.6),
              (-0.775 - j * 0.5, Y0 + 0.3 + k * 0.6, -0.24 + random.uniform(-.004, .004)),
              paving, 0.012)
for k in range(8):
    kotak("MarkaJalan", (0.12, 0.9, 0.008), (2.9, Y0 + 0.8 + k * 1.8, 0.012), marka, 0)

# ---------- AIR MENGALIR ----------
air = bpy.data.materials.new("Air")
air.use_nodes = True
nt = air.node_tree
bsdf = nt.nodes["Principled BSDF"]
for k, v in {"Base Color": (.16, .2, .13, 1), "Roughness": 0.04, "IOR": 1.333,
             "Transmission Weight": 0.85}.items():
    bsdf.inputs[k].default_value = v
geo = nt.nodes.new("ShaderNodeNewGeometry")
mp = nt.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (1.6, 0.7, 1)
riak = node(nt, "ShaderNodeTexNoise", Scale=4, Detail=3, Distortion=0.6)
nt.links.new(geo.outputs["Position"], mp.inputs["Vector"])
nt.links.new(mp.outputs["Vector"], riak.inputs["Vector"])
nt.links.new(bump(nt, riak.outputs["Fac"], 0.5, 0.08), bsdf.inputs["Normal"])
mp.inputs["Location"].driver_add("default_value", 1).driver.expression = "frame*0.02"
kotak("AirSaluran", (0.8, panjang, 0.24), (0, tengah, -0.58), air, 0)
scene.frame_start, scene.frame_end = 1, 120

# ---------- PIPA BESI ----------
silinder("Pipa", 0.085, (-1.78, tengah, 0.21), panjang, logam)
for k in range(9):
    y = Y0 + 0.9 + k * 1.6
    silinder("Flensa", 0.115, (-1.78, y, 0.21), 0.06, logam)
    kotak("Dudukan", (0.24, 0.14, 0.09), (-1.78, y + 0.3, 0.1), beton)
silinder("PipaBuang", 0.065, (-0.36, 0.9, -0.2), 0.16, logam, (0, math.pi / 2, 0))

# ---------- KAIN KARUNG ----------
def kain(cx, cy, lebar=0.75, panj=0.85, res=44):
    bm = bmesh.new()
    grid = []
    for i in range(res + 1):
        baris = []
        for j in range(res + 1):
            u, v = i / res, j / res
            x = cx + (u - 0.5) * lebar
            y = cy + (v - 0.5) * panj + 0.03 * math.sin(u * 9)
            lipat = 0.018 * math.sin(u * 17 + v * 6) + 0.012 * math.sin(v * 23 - u * 4)
            z = 0.105 + lipat
            if x > -0.39:                      # menjuntai ke dalam saluran
                turun = x + 0.39
                x = -0.375 + turun * 0.12 + lipat * 0.3
                z = 0.105 - turun
            baris.append(bm.verts.new((x, y, z)))
        grid.append(baris)
    for i in range(res):
        for j in range(res):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    o = obj("KainKarung", bm, karung, halus=True)
    o.modifiers.new("Tebal", 'SOLIDIFY').thickness = 0.008

kain(-0.55, -0.15)
gumpal("KarungIsi", (0.3, 0.4, 0.17), (-1.2, 0.75, 0.2), karung, 0.08, 4)
gumpal("IkatKarung", (0.07, 0.07, 0.08), (-1.2, 0.75, 0.38), karung, 0.25)

# ---------- DAUN & SAMPAH ----------
def lembar_daun(loc):
    bm = bmesh.new()
    pts = [(-.07, 0, .012), (-.03, .032, 0), (.025, .03, 0), (.075, 0, .016),
           (.025, -.03, 0), (-.03, -.032, 0)]
    bm.faces.new([bm.verts.new(p) for p in pts])
    o = obj("Daun", bm, random.choice(daun), loc,
            (random.uniform(-.2, .2), random.uniform(-.2, .2), random.uniform(0, 6.3)))
    s = random.uniform(0.6, 1.2)
    o.scale = (s, s, s)

for _ in range(45):                                    # mengapung di air
    lembar_daun((random.uniform(-.34, .34), random.uniform(Y0, 8), -0.45))
for _ in range(170):                                   # trotoar
    lembar_daun((random.triangular(-2.6, -.6, -.6), random.uniform(Y0, 8), 0.075))
for _ in range(90):                                    # tepi aspal
    lembar_daun((random.triangular(.6, 2.3, .6), random.uniform(Y0, 8), 0.025))
for x, y, z in [(.18, .3, -.44), (-.95, -1.3, .1), (.8, 1.7, .05), (-.15, 2.0, -.44)]:
    r = (math.pi / 2, 0, random.uniform(0, 3))
    silinder("Botol", 0.042, (x, y, z), 0.2, plastik, r)
    arah = Vector((math.sin(r[2]), -math.cos(r[2]), 0))
    silinder("TutupBotol", 0.018, Vector((x, y, z)) + arah * 0.12, 0.045, marka, r)
for x, y, z in [(.65, -.7, .04), (-.7, 1.4, .09), (-.2, -.2, -.43), (1.1, .5, .04)]:
    gumpal("KertasRemas", (.07, .06, .04), (x, y, z), kertas, 0.35, 2, False)
for _ in range(120):                                   # kerikil
    s = random.uniform(.008, .025)
    gumpal("Kerikil", (s, s, s * .7), (random.triangular(.55, 1.6, .55),
           random.uniform(Y0, 7), 0.01 + s * .4), beton, 0.3, 1, False)

# ---------- (5) SUN: DIRECTIONAL SHADOW ----------
sun = bpy.data.lights.new("Matahari", 'SUN')
sun.energy, sun.angle, sun.color = 4.0, math.radians(0.6), (1.0, 0.9, 0.76)
sun.use_shadow = True
so = bpy.data.objects.new("Matahari", sun)
so.rotation_euler = (math.radians(28), math.radians(46), math.radians(12))
scene.collection.objects.link(so)
w = scene.world or bpy.data.worlds.new("Langit")
scene.world = w
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.42, 0.55, 0.75, 1)
bg.inputs["Strength"].default_value = 0.6

# ---------- KAMERA & RENDER ----------
cam = bpy.data.cameras.new("Kamera")
cam.lens = 35
cam.dof.use_dof = True
cam.dof.aperture_fstop = 4.0
co = bpy.data.objects.new("Kamera", cam)
co.location = (1.55, -3.7, 2.15)
target = Vector((-0.3, 0.45, -0.2))
arah = target - co.location
co.rotation_euler = arah.to_track_quat('-Z', 'Y').to_euler()
cam.dof.focus_distance = arah.length
scene.collection.objects.link(co)
scene.camera = co

scene.render.engine = 'CYCLES'
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.image_settings.file_format = 'PNG'
folder = bpy.path.abspath("//") if bpy.data.filepath else os.path.expanduser("~")
scene.render.filepath = os.path.join(folder, "04_drainase_u_ditch.png")
if RENDER:
    bpy.ops.render.render(write_still=True)
    print("Render tersimpan:", scene.render.filepath)
