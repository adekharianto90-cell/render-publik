# 06_gerobak_dorong.py - Gerobak dorong/artco di proyek (Blender 4.x, Run Script)
# (1) Procedural Noise (2) Bump Mapping (3) Roughness Map (4) AO (5) Sun Shadow
import bpy, bmesh, math, os, random
from mathutils import Vector
random.seed(6); RENDER = True; PI = math.pi; V = Vector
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
bak = material("BakKinclong", (.04, .2, .12), (.09, .34, .2), 4, (.06, .22), .85, .05, .15)
baja = material("BajaKinclong", (.35, .36, .38), (.65, .66, .68), 5, (.1, .28), 1, .08, .1)
cat = material("CatRangka", (.02, .02, .022), (.07, .07, .075), 7, (.25, .55), .7, .2)
karet = material("Karet", (.008, .008, .008), (.03, .028, .025), 12, (.7, .9))
kayu = material("Kayu", (.11, .05, .015), (.34, .18, .07), 9, (.5, .75), ukir=True)
tanah = material("Tanah", (.09, .042, .018), (.27, .14, .06), 2.5, bmp=1, ukir=True)
batu = material("Batu", (.1, .095, .09), (.34, .32, .29), 9, bmp=1, ukir=True)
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
# ---------- BAK LOGAM ----------
def oval(cx, z, hx, hy, n=48):
    pang = lambda v: math.copysign(abs(v) ** .5, v)
    return [V((cx + hx * pang(math.cos(2 * PI * i / n)), hy * pang(math.sin(2 * PI * i / n)), z))
            for i in range(n)]
def loft(cincin, mat, halus=True):
    bm = bmesh.new()
    r = [[bm.verts.new(p) for p in c] for c in cincin]
    n = len(r[0])
    for a, b in zip(r, r[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(r[0][::-1])
    return obj("Loft", bm, mat, halus=halus)
t = loft([oval(0, .46, .36, .23), oval(.02, .5, .41, .27), oval(.08, .8, .62, .42)], bak)
t.modifiers.new("Tebal", 'SOLIDIFY').thickness = .016
t.modifiers.new("Tepi", 'EDGE_SPLIT')
pipa(oval(.08, .8, .625, .425), .022, baja, True)
# adukan di dalam bak (permukaan bergelombang)
cincin = []
for s in (1, .82, .62, .42, .22, .002):
    c = oval(.06, .72, .555 * s, .37 * s)
    for p in c:
        if s < 1:
            p.z += (1 - s) * .08 + random.uniform(-.022, .022)
    cincin.append(c)
o = loft([oval(.05, .66, .5, .33)] + cincin, adukan)
o.modifiers.new("Halus", 'SUBSURF').render_levels = 2
# ---------- GAGANG, RODA, KAKI ----------
for s in (-1, 1):
    pipa([(.72, .12 * s, .2), (.35, .21 * s, .43), (-.4, .26 * s, .45),
          (-1.05, .32 * s, .66)], .026, cat)
    batang((-1.02, .317 * s, .65), (-1.25, .34 * s, .722), .037, karet)     # pegangan
    pipa([(-.28, .25 * s, .45), (-.45, .29 * s, .03)], .024, cat)           # kaki
    pipa([(-.04, .25 * s, .45), (-.43, .285 * s, .1)], .018, cat)
    kotak((.14, .09, .025), (-.45, .29 * s, .013), baja)
    pipa([(.52, .2 * s, .62), (.72, .12 * s, .2)], .018, cat)
    for x in (-.25, .25):                                                    # baut
        batang((x, .2 * s, .44), (x, .2 * s, .475), .022, baja)
for x in (-.43, -.25, .3):
    batang((x, -.27, .15 if x == -.43 else .44), (x, .27, .15 if x == -.43 else .44), .018, cat)
as_roda = V((.72, 0, .2))
pipa(lingkar(as_roda, .137), .063, karet, True)
for r in (.07, .09, .11):                                                    # alur ban
    for s in (-1, 1):
        pipa(lingkar(as_roda + V((0, .045 * s, 0)), r + .072, 'Y'), .004, karet, True)
pipa(lingkar(as_roda, .085), .016, baja, True)
for p in lingkar(as_roda, .085, n=6):
    batang(as_roda, p, .014, baja)
batang((.72, -.15, .2), (.72, .15, .2), .022, baja)
batang((.72, -.06, .2), (.72, .06, .2), .04, baja)
# ---------- SEKOP DI ADUKAN ----------
bilah = putar([(0, .03), (.05, .1), (.22, .11)], baja, (.22, .06, .62),
              (math.radians(-24), math.radians(-28), 0), n=4, tebal=.008)
bilah.scale = (1, .25, 1)
pangkal = V((.14, .1, .8))
ujung = V((-.3, .36, 1.34))
batang(pangkal, ujung, .022, kayu)
batang((.22, .06, .65), pangkal, .03, baja)
pipa([ujung, ujung + V((-.14, .03, .08)), ujung + V((-.04, .09, .17))], .016, kayu, True)
# ---------- TANAH, TUMPAHAN, BATU ----------
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=150, y_segments=150, size=6)
for v in bm.verts:
    v.co.z = random.uniform(-.008, .003) + .004 * math.sin(v.co.x * 5) * math.sin(v.co.y * 4)
obj("TanahProyek", bm, tanah, halus=True)
gumpal((.34, .24, .045), (.25, -.62, .008), adukan, .2)
gumpal((.2, .16, .03), (.55, -.45, .006), adukan, .25)
for x, z in [(.02, .8), (.1, .74), (.14, .66)]:                              # lelehan bibir bak
    gumpal((.055, .022, .075), (x, -.42 + (.8 - z) * .5, z), adukan, .2, 3)
for i in range(7):                                                           # tetesan jatuh
    gumpal((.018, .018, .026), (.16 + i * .012, -.44 - i * .025, .56 - i * .083), adukan, .2, 2)
for _ in range(230):
    s = random.uniform(.012, .04) if random.random() < .93 else random.uniform(.07, .12)
    x, y = random.uniform(-2.3, 2.3), random.uniform(-2.6, 1.15)
    if s > .06 and -1.4 < x < 1.1 and -.7 < y < .9:
        continue
    gumpal((s, s * .8, s * .6), (x, y, s * .3), random.choice([batu, batu, tanah]), .4, 1, False)
for x, y, sdt in [(.95, -.75, .7), (-1.0, -.45, 2.1), (1.05, .45, 1.2)]:     # pecahan bata
    kotak((.2, .12, .09), (x, y, .042), bata[0], (0, 0, sdt), .018)
# ---------- KARUNG SEMEN & KAIN GONI ----------
def karung(loc, sudut):
    o = kotak((.66, .42, .17), loc, semen, (0, 0, sudut), .075)
    o.modifiers["Bevel"].segments = 5
    for p in o.data.polygons:
        p.use_smooth = True
    kotak((.3, .2, .004), V(loc) + V((0, 0, .087)), label, (0, 0, sudut), .001)
karung((-.9, .72, .086), .2)
karung((-.87, .73, .262), -.1)
karung((-.93, .71, .438), .3)
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=36, y_segments=36, size=.33)
for v in bm.verts:
    v.co.z = .045 + .022 * math.sin(v.co.x * 19 + v.co.y * 7) + .016 * math.sin(v.co.y * 29)
kain = obj("KainGoni", bm, goni, (-.45, -.95, 0), (0, 0, .5), True)
kain.modifiers.new("Tebal", 'SOLIDIFY').thickness = .008
# ---------- TEMBOK BATA ----------
for baris in range(21):
    z = .06 + baris * .13
    for k in range(-7, 8):
        x = k * .45 + (.225 if baris % 2 else 0)
        if baris > 16 and random.random() < (baris - 16) * .22 + max(0, x) * .1:
            continue
        kotak((.43, .17, .115), (x, 1.4 + random.uniform(-.008, .008), z),
              random.choice(bata), bevel=.012)
        kotak((.45, .13, .135), (x, 1.41, z), mortar, bevel=.002)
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
co.location = (2.9, -4.7, 2.5)
co.rotation_euler = (V((-.12, -.05, .6)) - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(co); scene.camera = co; scene.render.engine = 'CYCLES'
scene.cycles.samples = 96; scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.image_settings.file_format = 'PNG'
folder = bpy.path.abspath("//") if bpy.data.filepath else os.path.expanduser("~")
scene.render.filepath = os.path.join(folder, "06_gerobak_dorong.png")
if RENDER:
    bpy.ops.render.render(write_still=True); print("Render tersimpan:", scene.render.filepath)
