# 05_molen.py - Molen pengaduk semen di proyek (Blender 4.x, Run Script)
# (1) Procedural Noise (2) Bump Mapping (3) Roughness Map (4) AO (5) Sun Shadow
import bpy, bmesh, math, os, random
from mathutils import Vector
random.seed(5); RENDER = True; PI = math.pi; V = Vector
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
drum = material("DrumKinclong", (.55, .22, .02), (.85, .45, .04), 4, (.06, .22), .85, .05, .15)
baja = material("BajaKinclong", (.35, .36, .38), (.65, .66, .68), 5, (.1, .28), 1, .08, .1)
cat = material("CatRangka", (.02, .07, .16), (.05, .17, .32), 7, (.3, .65), .5, .25)
karet = material("Karet", (.008, .008, .008), (.03, .028, .025), 12, (.7, .9))
kayu = material("Kayu", (.11, .05, .015), (.34, .18, .07), 9, (.5, .75), ukir=True)
tanah = material("Tanah", (.09, .042, .018), (.27, .14, .06), 2.5, bmp=1, ukir=True)
adukan = material("Adukan", (.12, .12, .11), (.3, .29, .27), 7, (.25, .7), bmp=1)
mortar = material("Mortar", (.25, .24, .21), (.45, .43, .38), 10)
bata = [material(f"Bata{i}", a, b, 8, ukir=True) for i, (a, b) in enumerate([
    ((.22, .05, .02), (.48, .14, .05)), ((.3, .09, .03), (.55, .22, .08))])]
semen = material("KarungSemen", (.36, .29, .18), (.58, .5, .34), 6, (.85, 1), serat=True)
goni = material("Goni", (.16, .1, .04), (.4, .27, .12), 9, (.88, 1), serat=True)
label = material("Label", (.3, .02, .015), (.5, .05, .03), 9, (.8, .95), serat=True, ao=0)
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
# ---------- DRUM MIRING ----------
C = V((0, 0, 1.15)); rotD = (0, math.radians(55), 0)
a = V((math.sin(rotD[1]), 0, math.cos(rotD[1])))
putar([(-.5, .02), (-.48, .28), (-.3, .48), (.05, .52), (.3, .42), (.55, .27)], drum, C, rotD)
for s, r in [(-.3, .485), (.3, .425), (.55, .275)]:        # ring penguat
    o = pipa(lingkar((0, 0, s), r, 'Z'), 0.016, baja, True); o.location, o.rotation_euler = C, rotD
o = pipa(lingkar((0, 0, .02), .545, 'Z', 64), 0.025, cat, True)   # roda gigi
o.location, o.rotation_euler = C, rotD; mat_rot = V((0, 0, 1)).rotation_difference(a)
for i in range(48):
    t = 2 * PI * i / 48; arah = mat_rot @ V((math.cos(t), math.sin(t), 0))
    batang(C + a * .02 + arah * .55, C + a * .02 + arah * .6, .014, baja)
gumpal((.26, .26, .12), C + V((.1, 0, -.17)), adukan)
# ---------- RANGKA, KAKI, RODA ----------
for s in (-1, 1):
    y = .66 * s; batang((-1.25, y, .42), (.72, y, .42), .04, cat)
    batang((0, y, .42), (0, y, 1.15), .045, cat)
    for x in (-.5, .5):
        batang((x, y, .42), (0, y, 1.08), .028, cat)
    batang((0, .46 * s, 1.15), (0, .74 * s, 1.15), .055, baja)
    batang((.66, y, .42), (.72, y, .04), .032, cat)        # kaki depan
    kotak((.18, .14, .035), (.72, y, .018), baja); pusat = (-.6, .82 * s, .31)
    pipa(lingkar(pusat, .25), .06, karet, True)            # roda
    pipa(lingkar(pusat, .185), .022, baja, True)
    for p in lingkar(pusat, .185, n=8):
        batang(pusat, p, .016, baja)
    batang((-.6, .62 * s, .31), (-.6, .91 * s, .31), .045, cat)
    batang((-.6, y, .31), (-.6, y, .42), .035, cat)
for x in (-1.25, -.6, .72):
    batang((x, -.66, .42), (x, .66, .42), .032, cat)
# roda putar (setir pemiring drum)
setir = (0, -.86, 1.15); pipa(lingkar(setir, .25), .022, baja, True)
for p in lingkar(setir, .25, n=6):
    batang(setir, p, .012, baja)
batang((0, -.74, 1.15), (0, -.9, 1.15), .04, cat)
batang((.25, -.86, 1.15), (.25, -.98, 1.15), .022, kayu)
# ---------- MESIN DIESEL ----------
kotak((.42, .42, .28), (-.98, 0, .6), cat, bevel=.035)
batang((-.98, 0, .72), (-.98, 0, .92), .11, baja)
for k in range(5):
    batang((-.98, 0, .76 + k * .035), (-.98, 0, .772 + k * .035), .145, baja)
kotak((.26, .3, .13), (-1.03, 0, 1.02), drum, bevel=.05)       # tangki solar
batang((-1.03, 0, 1.08), (-1.03, 0, 1.12), .035, karet)
pipa([(-1.12, .18, .66), (-1.3, .25, .7), (-1.3, .25, 1.25)], .035, karet)
for x, r in [(-.95, .12), (-.3, .09)]:                     # puli + sabuk
    batang((x, -.27, .6), (x, -.22, .6), r, baja); batang((x, -.3, .6), (x, 0, .6), .025, baja)
pipa([(-.95, -.25, .725), (-.3, -.25, .695), (-.205, -.25, .6), (-.3, -.25, .505),
      (-.95, -.25, .475), (-1.075, -.25, .6)], .012, karet, True)
# ---------- CORONG ----------
putar([(-.22, .13), (-.1, .16), (.2, .36), (.23, .37)], baja,
      (.78, 0, 1.82), (0, math.radians(-30), PI / 4), n=4, tebal=.018)
for s in (-1, 1):
    batang((0, .66 * s, 1.15), (.8, .2 * s, 1.78), .022, cat)
# ---------- TANAH PROYEK & TUMPAHAN ----------
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=150, y_segments=150, size=6)
for v in bm.verts:
    v.co.z = random.uniform(-.008, .004) + .004 * math.sin(v.co.x * 5) * math.sin(v.co.y * 4)
obj("TanahProyek", bm, tanah, halus=True); gumpal((.55, .4, .07), (.98, -.05, .01), adukan, .15)
for i in range(22):                                        # aliran adukan
    t = i / 21; p = V((.6 + .36 * t, random.uniform(-.025, .025), 1.23 - 1.16 * t * t))
    gumpal((.05, .055, .08), p, adukan, .2, 2)
for _ in range(260):
    s = random.uniform(.012, .04)
    gumpal((s, s, s * .7), (random.uniform(-2.5, 2.5), random.uniform(-2.8, 1.5), s * .3),
           random.choice([tanah, mortar, adukan]), .35, 1, False)
# ---------- SEKOP ----------
gumpal((.38, .34, .17), (1.05, -.85, .0), adukan, .1); bm = bmesh.new()
g = [[bm.verts.new(((i / 8 - .5) * .24, 0, j / 8 * .3)) for j in range(9)] for i in range(9)]
for i in range(9):
    for j in range(9):
        g[i][j].co.y = 1.8 * g[i][j].co.x ** 2
for i in range(8):
    for j in range(8):
        bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
bilah = obj("BilahSekop", bm, baja, (1.05, -.85, .08), (math.radians(-18), 0, 0), True)
bilah.modifiers.new("Tebal", 'SOLIDIFY').thickness = .008; atas = V((1.05, -.54, 1.08))
batang((1.05, -.76, .35), atas, .022, kayu)
pipa([atas, atas + V((-.08, .03, .12)), atas + V((.08, .03, .12))], .016, kayu, True)
# ---------- EMBER LOGAM ----------
e = V((.42, -1.25, 0))
putar([(.012, 0.01), (.015, .16), (.34, .21), (.36, .22)], baja, e, tebal=.01)
for z, r in [(.1, .178), (.25, .198)]:
    pipa(lingkar(e + V((0, 0, z)), r, 'Z'), .007, baja, True)
pipa(lingkar(e + V((0, 0, .34)), .22, 'Y', 24, 0, PI), .008, cat)
gumpal((.17, .17, .045), e + V((0, 0, .27)), adukan)
# ---------- KARUNG SEMEN & KAIN GONI ----------
def karung(loc, sudut):
    o = kotak((.66, .42, .17), loc, semen, (0, 0, sudut), .075); o.modifiers["Bevel"].segments = 5
    for p in o.data.polygons:
        p.use_smooth = True
    kotak((.3, .2, .004), V(loc) + V((0, 0, .087)), label, (0, 0, sudut), .001)
karung((-.72, -1.4, .086), .25); karung((-.7, -1.38, .262), -.05); karung((-.76, -1.41, .438), .38)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=36, y_segments=36, size=.38)
for v in bm.verts:
    v.co.z = .045 + .022 * math.sin(v.co.x * 19 + v.co.y * 7) + .016 * math.sin(v.co.y * 29)
kain = obj("KainGoni", bm, goni, (-.15, -1.85, 0), (0, 0, .5), True)
kain.modifiers.new("Tebal", 'SOLIDIFY').thickness = .008
# ---------- TEMBOK BATA ----------
for baris in range(21):
    z = .06 + baris * .13
    for k in range(-7, 8):
        x = k * .45 + (.225 if baris % 2 else 0)
        if baris > 16 and random.random() < (baris - 16) * .22 + max(0, x) * .1:
            continue
        kotak((.43, .17, .115), (x, 1.75 + random.uniform(-.008, .008), z),
              random.choice(bata), bevel=.012)
        kotak((.45, .13, .135), (x, 1.76, z), mortar, bevel=.002)
# ---------- (5) SUN: DIRECTIONAL SHADOW ----------
sun = bpy.data.lights.new("Matahari", 'SUN')
sun.energy, sun.angle, sun.color = 4.0, math.radians(.6), (1, .89, .73); sun.use_shadow = True
so = bpy.data.objects.new("Matahari", sun)
so.rotation_euler = (math.radians(46), math.radians(24), 0); scene.collection.objects.link(so)
w = scene.world or bpy.data.worlds.new("Langit"); scene.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.42, .56, .8, 1)
bg.inputs["Strength"].default_value = .65
# ---------- KAMERA & RENDER ----------
cam = bpy.data.cameras.new("Kamera"); cam.lens = 40; co = bpy.data.objects.new("Kamera", cam)
co.location = (3.3, -5.7, 2.6)
co.rotation_euler = (V((-.05, -.3, .9)) - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(co); scene.camera = co; scene.render.engine = 'CYCLES'
scene.cycles.samples = 96; scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.image_settings.file_format = 'PNG'
folder = bpy.path.abspath("//") if bpy.data.filepath else os.path.expanduser("~")
scene.render.filepath = os.path.join(folder, "05_molen.png")
if RENDER:
    bpy.ops.render.render(write_still=True); print("Render tersimpan:", scene.render.filepath)
