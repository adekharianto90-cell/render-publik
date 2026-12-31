# 08_tiang_lampu_kota.py - Tiang lampu jalan LED di kota (Blender 4.x, Run Script)
# (1) Procedural Noise (2) Bump Mapping (3) Roughness Map (4) AO (5) Sun Shadow
import bpy, bmesh, math, os, random
from mathutils import Vector
random.seed(8); RENDER = True; PI = math.pi; V = Vector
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
        n.inputs[k].default_value = v
    return n
def ramp(nt, src, c1, c2, p1=0.35, p2=0.65):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[1].position = p1, p2; e[0].color, e[1].color = (*c1, 1), (*c2, 1)
    nt.links.new(src, r.inputs["Fac"])
    return r.outputs["Color"]
def bump(nt, height, strength, dist, normal=None):
    b = node(nt, "ShaderNodeBump", Strength=strength, Distance=dist)
    nt.links.new(height, b.inputs["Height"])
    if normal:
        nt.links.new(normal, b.inputs["Normal"])
    return b.outputs["Normal"]
def material(nama, c1, c2, scale=6, rough=(0.7, 0.95), metal=0.0,
             bmp=0.5, ao=0.2, ukir=False, serat=False):
    m = bpy.data.materials.new(nama); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    bsdf = nt.nodes["Principled BSDF"]
    pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    # (1) PROCEDURAL NOISE
    besar = node(nt, "ShaderNodeTexNoise", Scale=scale, Detail=8, Roughness=0.65)
    halus = node(nt, "ShaderNodeTexNoise", Scale=scale * 10, Detail=3)
    L(pos, besar.inputs["Vector"]); L(pos, halus.inputs["Vector"])
    warna = ramp(nt, besar.outputs["Fac"], c1, c2)
    # (4) AMBIENT OCCLUSION: celah rangka, bawah roda & kaki
    if ao:
        occ = node(nt, "ShaderNodeAmbientOcclusion", Distance=ao)
        kali = nt.nodes.new("ShaderNodeVectorMath"); kali.operation = 'SCALE'
        L(warna, kali.inputs[0]); L(occ.outputs["AO"], kali.inputs["Scale"])
        warna = kali.outputs["Vector"]
    L(warna, bsdf.inputs["Base Color"])
    # (3) ROUGHNESS MAP
    L(ramp(nt, besar.outputs["Fac"], (rough[0],) * 3, (rough[1],) * 3), bsdf.inputs["Roughness"])
    bsdf.inputs["Metallic"].default_value = metal
    # (2) BUMP MAPPING: pori, ukiran retak, serat karung
    nrm = bump(nt, halus.outputs["Fac"], bmp, 0.012)
    if ukir:
        vor = node(nt, "ShaderNodeTexVoronoi", Scale=5); vor.feature = 'DISTANCE_TO_EDGE'
        L(pos, vor.inputs["Vector"])
        retak = ramp(nt, vor.outputs["Distance"], (0, 0, 0), (1, 1, 1), 0.0, 0.03)
        nrm = bump(nt, retak, 0.5, 0.01, nrm)
    if serat:
        for arah in ('X', 'Y', 'Z'):
            w = node(nt, "ShaderNodeTexWave", Scale=24, Distortion=1.5); w.bands_direction = arah
            L(pos, w.inputs["Vector"]); nrm = bump(nt, w.outputs["Fac"], 0.45, 0.005, nrm)
    L(nrm, bsdf.inputs["Normal"])
    return m
tiang = material("TiangKinclong", (.42, .45, .48), (.72, .74, .77), 3, (.06, .2), 1, .05, .12)
gelap = material("LogamGelap", (.025, .03, .035), (.09, .1, .11), 6, (.2, .42), .85, .1)
panel = material("KotakPanel", (.22, .26, .27), (.36, .41, .42), 5, (.25, .5), .8, .1)
plat = material("PlatUkir", (.55, .38, .04), (.8, .6, .1), 6, (.2, .45), .8, .1, ukir=True)
kain = material("KainSpanduk", (.35, .02, .015), (.6, .05, .03), 6, (.85, 1), serat=True)
huruf = material("Huruf", (.7, .66, .52), (.88, .84, .7), 9, (.8, .95), ao=0)
hitam = material("Hitam", (.008, .008, .008), (.03, .03, .03), 8, (.6, .85))
putih = material("CatPutih", (.45, .44, .4), (.75, .73, .66), 9, (.6, .9), ukir=True)
beton = material("Beton", (.18, .17, .15), (.45, .43, .39), 6, bmp=1, ukir=True)
paving = material("Paving", (.18, .13, .11), (.36, .3, .26), 5, bmp=1)
aspal = material("Aspal", (.012, .012, .013), (.07, .07, .072), 14, (.65, .9), bmp=1)
tembok = material("Tembok", (.32, .25, .16), (.58, .48, .32), 1.8, bmp=.8, ukir=True)
pintu = material("PintuGulung", (.04, .1, .12), (.1, .22, .24), 4, (.35, .65), .6, .2)
kaca = material("KacaGelap", (.01, .02, .03), (.05, .08, .11), 2, (.04, .12), .3, .02)
# ---------- HELPER GEOMETRI ----------
def obj(nama, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), halus=False):
    me = bpy.data.meshes.new(nama); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = halus
    o = bpy.data.objects.new(nama, me); o.location, o.rotation_euler = loc, rot
    scene.collection.objects.link(o)
    return o
def kotak(size, loc, mat, rot=(0, 0, 0), bevel=0.01):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts); o = obj("Kotak", bm, mat, loc, rot)
    mod = o.modifiers.new("Bevel", 'BEVEL'); mod.width, mod.segments = bevel, 2
    return o
def batang(p1, p2, r, mat):
    p1, p2 = V(p1), V(p2); d = p2 - p1; bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r, radius2=r, depth=d.length)
    rot = V((0, 0, 1)).rotation_difference(d.normalized()).to_euler()
    return obj("Batang", bm, mat, (p1 + p2) / 2, rot)
def pipa(titik, r, mat, tutup=False):
    cu = bpy.data.curves.new("Pipa", 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.use_fill_caps = '3D', r, True; sp = cu.splines.new('POLY')
    sp.points.add(len(titik) - 1)
    for p, t in zip(sp.points, titik):
        p.co = (*t, 1)
    sp.use_cyclic_u = tutup; cu.materials.append(mat); o = bpy.data.objects.new("Pipa", cu)
    scene.collection.objects.link(o)
    return o
def lingkar(c, r, sumbu='Y', n=40, a0=0, a1=2 * PI):
    pts = []
    for i in range(n):
        a = a0 + (a1 - a0) * i / (n - 1 if a1 - a0 < 2 * PI else n)
        u, w = r * math.cos(a), r * math.sin(a); d = V((u, 0, w)) if sumbu == 'Y' else V((u, w, 0))
        pts.append(V(c) + d)
    return pts
def putar(profil, mat, loc, rot=(0, 0, 0), n=48, tebal=0.015):
    bm = bmesh.new()
    cincin = [[bm.verts.new((r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n), z))
               for i in range(n)] for z, r in profil]
    for a, b in zip(cincin, cincin[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    o = obj("Putar", bm, mat, loc, rot, True)
    o.modifiers.new("Tebal", 'SOLIDIFY').thickness = tebal; o.modifiers.new("Tepi", 'EDGE_SPLIT')
    return o
def gumpal(skala, loc, mat, kasar=0.2, sub=4, halus=True):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    for v in bm.verts:
        v.co *= 1 + random.uniform(-kasar, kasar)
        v.co = V((v.co.x * skala[0], v.co.y * skala[1], v.co.z * skala[2]))
    return obj("Gumpal", bm, mat, loc, (0, 0, random.uniform(0, 6)), halus)
def teks(isi, loc, ukuran, mat):
    cu = bpy.data.curves.new("Teks", 'FONT')
    cu.body, cu.size, cu.align_x, cu.align_y = isi, ukuran, 'CENTER', 'CENTER'
    cu.extrude = .006
    cu.materials.append(mat)
    o = bpy.data.objects.new("Teks", cu)
    o.location, o.rotation_euler = loc, (PI / 2, 0, 0)
    scene.collection.objects.link(o)
# ---------- FONDASI BETON & BAUT ----------
kotak((.66, .66, .24), (0, 0, .12), beton, bevel=.04)
kotak((.52, .52, .07), (0, 0, .27), beton, bevel=.025)
kotak((.4, .4, .035), (0, 0, .322), gelap, bevel=.006)
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = .145 * sx, .145 * sy
        putar([(0, .045), (.012, .045)], tiang, (x, y, .34), n=24, tebal=.022)
        putar([(0, .028), (.04, .028), (.045, .012)], tiang, (x, y, .352), n=6, tebal=.012)
        batang((x, y, .34), (x, y, .43), .013, gelap)
for i in range(4):                                                    # rusuk penguat
    s = i * PI / 2
    pipa([(.17 * math.cos(s), .17 * math.sin(s), .35), (.1 * math.cos(s), .1 * math.sin(s), .56)],
         .014, tiang)
# ---------- TIANG MELENGKUNG ----------
putar([(.33, .115), (.75, .11), (4.25, .072)], tiang, (0, 0, 0), n=32, tebal=.012)
for z, r in [(.45, .128), (1.95, .104), (4.25, .09)]:
    batang((0, 0, z - .035), (0, 0, z + .035), r, gelap)
D = V((.8, -.6, 0))                                                   # arah lengan ke jalan
lengkung = []
for i in range(17):
    s = i / 16 * PI * .46
    lengkung.append(V((0, 0, 4.25)) + D * (.95 * (1 - math.cos(s))) + V((0, 0, .95 * math.sin(s))))
ujung = lengkung[-1] + D * .28 + V((0, 0, .03))
pipa(lengkung + [ujung], .058, tiang)
pipa([(0, 0, 4.3), D * .35 + V((0, 0, 5.08))], .018, gelap)
# ---------- KEPALA LED MENYALA ----------
yaw = math.atan2(D.y, D.x)
kepala = ujung + D * .28
kotak((.64, .32, .1), kepala, gelap, (0, 0, yaw), .045)
kotak((.42, .22, .05), kepala + V((0, 0, .065)), tiang, (0, 0, yaw), .022)
led = bpy.data.materials.new("LED")
led.use_nodes = True
b = led.node_tree.nodes["Principled BSDF"]
b.inputs["Emission Color"].default_value = (1, .84, .55, 1)
b.inputs["Emission Strength"].default_value = 14
samping = V((-D.y, D.x, 0))
for i in range(6):
    for j in range(3):
        p = kepala + D * (i * .072 - .14) + samping * ((j - 1) * .075) + V((0, 0, -.054))
        kotak((.048, .048, .012), p, led, (0, 0, yaw), .006)
lp = bpy.data.lights.new("SorotLED", 'AREA')
lp.energy, lp.color, lp.size = 90, (1, .82, .55), .35
lo = bpy.data.objects.new("SorotLED", lp)
lo.location = kepala + D * .04 + V((0, 0, -.09))
scene.collection.objects.link(lo)
# ---------- KOTAK PANEL & PLAT UKIR ----------
kotak((.36, .2, .52), (0, -.19, 1.25), panel, bevel=.02)
kotak((.31, .02, .46), (0, -.298, 1.25), panel, bevel=.008)
kotak((.42, .26, .035), (0, -.2, 1.53), gelap, bevel=.012)
for z in (1.1, 1.4):
    batang((-.16, -.31, z - .04), (-.16, -.31, z + .04), .012, gelap)
for k in range(5):                                                    # ventilasi
    kotak((.2, .012, .012), (0, -.312, 1.05 + k * .026), gelap, bevel=.003)
kotak((.22, .012, .13), (-.005, -.313, 1.34), plat, bevel=.004)
teks("PJU - 08\nAWAS LISTRIK", (-.005, -.322, 1.34), .029, hitam)
batang((.11, -.3, 1.22), (.11, -.335, 1.22), .018, tiang)
for x in (-.092, .082):
    for z in (1.29, 1.39):
        batang((x, -.31, z), (x, -.327, z), .008, tiang)
pipa([(.08, -.19, .99), (.11, -.18, .6), (.16, -.17, .31)], .018, hitam)
# ---------- SPANDUK KAIN ----------
for z in (2.3, 3.72):
    batang((0, 0, z), (.92, 0, z), .018, gelap)
    batang((0, 0, z - .04), (0, 0, z + .04), .11, gelap)
bm = bmesh.new()
g = []
for i in range(41):
    u = i / 40
    g.append([bm.verts.new((.16 + .7 * u + .014 * math.sin(j / 64 * 3 * PI) * (u - .5),
                            .018 * math.sin(u * 8 + j * .12) * math.sin(j / 64 * PI),
                            2.35 + 1.32 * j / 64)) for j in range(65)])
for i in range(40):
    for j in range(64):
        bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
obj("Spanduk", bm, kain, halus=True).modifiers.new("Tebal", 'SOLIDIFY').thickness = .005
for isi, z, s in [("JAGA", 3.4, .2), ("KOTA", 3.13, .2), ("KITA", 2.86, .2),
                  ("BERSIH • AMAN", 2.57, .075)]:
    teks(isi, (.51, -.028, z), s, huruf)
for x in (.18, .84):
    for z, t in [(2.3, 2.36), (3.72, 3.66)]:
        pipa([(x, -.01, t), (x, -.024, z), (x, .024, z), (x, .005, t)], .006, putih)
# ---------- TROTOAR, PEMBATAS, ASPAL ----------
for i in range(-11, 12):
    for j in range(9):
        kotak((.39, .39, .1), (i * .4, -.82 + j * .4, -.05 + random.uniform(-.003, .003)),
              paving, bevel=.012)
for i in range(-7, 8):
    kotak((.58, .2, .24), (i * .6, -1.14, -.04), putih if i % 2 else hitam, bevel=.035)
for x in (-1.5, -.85, 1.75):                                         # batu pembatas bulat
    putar([(0, .12), (.34, .1), (.42, .06), (.44, .005)], beton, (x, -.82, 0), tebal=.02)
kotak((12, 7, .1), (0, -4.74, -.2), aspal, bevel=.001)
kotak((12, .11, .006), (0, -1.6, -.148), putih, bevel=.001)
for i in range(-4, 5):
    kotak((.8, .12, .006), (i * 1.45, -3.1, -.148), putih, bevel=.001)
for _ in range(120):
    s = random.uniform(.008, .025)
    gumpal((s, s, s * .5), (random.uniform(-3, 3), random.uniform(-1.6, -1.27), -.15 + s * .3),
           beton, .35, 1, False)
# ---------- RUKO LATAR ----------
kotak((11, .3, 4.3), (0, 2.45, 2.15), tembok)
kotak((11.1, .45, .16), (0, 2.4, 4.35), beton, bevel=.03)
for cx in (-3.2, -1.05, 1.1, 3.25):
    kotak((1.75, .05, 1.85), (cx, 2.29, .95), gelap)
    for k in range(17):
        kotak((1.65, .05, .085), (cx, 2.26, .09 + k * .105), pintu, bevel=.022)
    kotak((1.3, .08, 1.0), (cx, 2.27, 3.25), putih, bevel=.015)
    for dx in (-.3, .3):
        kotak((.54, .04, .86), (cx + dx, 2.22, 3.25), kaca)
    kotak((1.45, .2, .08), (cx, 2.22, 2.71), beton, bevel=.015)
    kotak((1.0, .08, 4.3), (cx + 1.075, 2.29, 2.15), tembok) if cx < 3 else None
kotak((11, .7, .07), (0, 2.05, 2.05), gelap, (math.radians(10), 0, 0), .015)
for x, nama in [(-1.05, "TOKO SINAR JAYA"), (2.2, "FOTOCOPY • ATK")]:
    kotak((1.95, .07, .34), (x, 1.69, 2.22), kain, bevel=.02)
    teks(nama, (x, 1.645, 2.22), .17, huruf)
# ---------- (5) SUN: DIRECTIONAL SHADOW ----------
sun = bpy.data.lights.new("Matahari", 'SUN')
sun.energy, sun.angle, sun.color = 2.6, math.radians(.6), (1, .89, .73); sun.use_shadow = True
so = bpy.data.objects.new("Matahari", sun)
so.rotation_euler = (math.radians(46), math.radians(24), 0); scene.collection.objects.link(so)
w = scene.world or bpy.data.worlds.new("Langit"); scene.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.42, .56, .8, 1)
bg.inputs["Strength"].default_value = .4
# ---------- KAMERA & RENDER ----------
cam = bpy.data.cameras.new("Kamera"); cam.lens = 38; co = bpy.data.objects.new("Kamera", cam)
co.location = (1.9, -7.4, 1.8)
co.rotation_euler = (V((.4, 0, 2.7)) - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(co); scene.camera = co; scene.render.engine = 'CYCLES'
scene.cycles.samples = 96; scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.image_settings.file_format = 'PNG'
folder = bpy.path.abspath("//") if bpy.data.filepath else os.path.expanduser("~")
scene.render.filepath = os.path.join(folder, "08_tiang_lampu_kota.png")
if RENDER:
    bpy.ops.render.render(write_still=True); print("Render tersimpan:", scene.render.filepath)
