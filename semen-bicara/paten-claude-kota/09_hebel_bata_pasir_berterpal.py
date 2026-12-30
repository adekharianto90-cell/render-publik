# 09_hebel_bata_pasir_berterpal.py - Material proyek: hebel, bata, pasir berterpal (Blender 4.x)
# (1) Procedural Noise (2) Bump Mapping (3) Roughness Map (4) AO (5) Sun Shadow
import bpy, bmesh, math, os, random
from mathutils import Vector
random.seed(9); RENDER = True; PI = math.pi; V = Vector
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
baja = material("BajaKinclong", (.42, .44, .47), (.72, .74, .76), 5, (.06, .2), 1, .06, .1)
kayu = material("Kayu", (.14, .07, .025), (.42, .25, .1), 9, (.6, .85), ukir=True)
terpal = material("TerpalBiru", (.008, .07, .3), (.02, .16, .55), 4, (.75, .95), bmp=.3, serat=True)
semen = material("KarungSemen", (.36, .29, .18), (.58, .5, .34), 6, (.85, 1), serat=True)
label = material("Label", (.3, .02, .015), (.5, .05, .03), 9, (.8, .95), serat=True, ao=0)
hebel = material("Hebel", (.38, .38, .36), (.68, .67, .63), 9, bmp=1, ao=.12, ukir=True)
bata = [material(f"Bata{i}", a, b, 8, ao=.1, ukir=True) for i, (a, b) in enumerate([
    ((.25, .055, .02), (.5, .15, .055)), ((.34, .1, .03), (.58, .23, .08))])]
pasir = material("Pasir", (.25, .17, .08), (.52, .39, .21), 14, (.85, 1), bmp=1)
tanah = material("Tanah", (.09, .042, .018), (.27, .14, .06), 2.5, bmp=1, ukir=True)
batu = material("Batu", (.1, .095, .09), (.34, .32, .29), 9, bmp=1)
adukan = material("Adukan", (.12, .12, .11), (.3, .29, .27), 7, (.25, .7), bmp=1)
tembok = material("Tembok", (.3, .27, .2), (.56, .52, .42), 2, bmp=.8, ukir=True)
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
def lembar(nx, ny, fungsi, mat, tebal=0.0):
    bm = bmesh.new()
    g = [[bm.verts.new(fungsi(i / nx, j / ny)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    o = obj("Lembar", bm, mat, halus=True)
    if tebal:
        o.modifiers.new("Tebal", 'SOLIDIFY').thickness = tebal
    return o
# ---------- PALET KAYU ----------
PX, PY = -.9, .62
for y in (-.34, 0, .34):
    kotak((1.24, .12, .022), (PX, PY + y, .011), kayu, bevel=.004)        # papan bawah
    for x in (-.55, 0, .55):
        kotak((.12, .12, .085), (PX + x, PY + y, .064), kayu, bevel=.006)  # kaki palet
for i in range(7):
    kotak((.15, .82, .025), (PX - .54 + i * .18, PY, .119), kayu, bevel=.005)
# ---------- TUMPUKAN HEBEL ----------
for lapis in range(5):
    z = .132 + .1 + lapis * .203
    for i in range(2):
        for j in range(3):
            if lapis == 4 and (i + j) > 1:
                continue
            kotak((.585, .2, .198), (PX - .298 + i * .596 + random.uniform(-.008, .008),
                  PY - .21 + j * .21 + random.uniform(-.006, .006), z), hebel,
                  (0, 0, random.uniform(-.012, .012)), .006)
for x, y, s in [(-1.25, -.05, .4), (-.55, .02, -.15)]:                    # hebel lepas
    kotak((.585, .2, .198), (x, y, .1), hebel, (0, 0, s), .008)
# ---------- TUMPUKAN BATA MERAH ----------
for lapis in range(11):
    n = 4 if lapis < 8 else 11 - lapis
    for k in range(n):
        x = .55 + k * .235 + (4 - n) * .117
        for j in range(2 if lapis % 2 else 4):
            silang = lapis % 2
            ukuran = (.11, .23, .056) if silang else (.225, .112, .056)
            y = .9 + (j * .24 - .12 if silang else j * .12 - .18)
            kotak(ukuran, (x + random.uniform(-.006, .006), y, .03 + lapis * .06),
                  random.choice(bata), (0, 0, random.uniform(-.04, .04)), .006)
# ---------- GUNDUKAN PASIR & TERPAL ----------
CX, CY, R, H = .45, -.2, .85, .56
def tinggi(x, y):
    r = math.hypot(x - CX, y - CY)
    h = H * max(0, 1 - math.sqrt(r * r + .012) / R)
    return h + .012 * math.sin(x * 17 + y * 5) * math.sin(y * 13) * min(1, h * 6)
def titik(sudut, r, angkat):
    x, y = CX + r * math.cos(sudut), CY + r * math.sin(sudut)
    return V((x, y, tinggi(x, y) + angkat))
lembar(160, 50, lambda u, v: titik(u * 2 * PI, .004 + v * .92, -.004), pasir)
def terpal_titik(u, v):
    s = math.radians(-45 + 190 * u)
    r = .06 + v * (.92 + .09 * math.sin(u * 17))
    kerut = .016 * math.sin(u * 40 + v * 5) * v + .009 * math.sin(v * 31 + u * 9)
    return titik(s, r, .04 + kerut)
lembar(100, 60, terpal_titik, terpal, .006)
for i in range(6):                                                        # mata ayam
    p = terpal_titik(.04 + i * .184, .96) + V((0, 0, .012))
    pipa(lingkar(p, .022, 'Z', 16), .006, baja, True)
for u, v in [(.08, .8), (.45, .85), (.3, .25)]:                           # pemberat bata
    p = terpal_titik(u, v)
    kotak((.22, .11, .055), p + V((0, 0, .04)), bata[1], (0, 0, u * 7), .008)
# ---------- SEKOP ----------
def bilah(u, v):
    x = (u - .5) * .24
    return V((.02 + x, -.82 + 1.8 * x * x + .12 * v, .03 + .29 * v))
lembar(10, 10, bilah, baja, .008)
atas = V((-.08, -.62, 1.08))
leher = V((.02, -.71, .29))
batang(leher, leher.lerp(atas, .2), .032, baja)
batang(leher, atas, .022, kayu)
pipa([atas, atas + V((-.09, -.01, .13)), atas + V((.07, .03, .13))], .017, kayu, True)
# ---------- EMBER LOGAM ----------
e = V((-.55, -.95, 0))
putar([(.012, .01), (.015, .16), (.34, .21), (.36, .22)], baja, e, tebal=.01)
for z, r in [(.1, .178), (.25, .198)]:
    pipa(lingkar(e + V((0, 0, z)), r, 'Z'), .007, baja, True)
pipa(lingkar(e + V((0, 0, .34)), .22, 'Y', 24, 0, PI), .008, baja)
gumpal((.18, .18, .055), e + V((0, 0, .27)), adukan)
# ---------- KARUNG SEMEN ----------
def karung(loc, sudut):
    o = kotak((.64, .4, .165), loc, semen, (0, 0, sudut), .072)
    o.modifiers["Bevel"].segments = 5
    for p in o.data.polygons:
        p.use_smooth = True
    kotak((.3, .2, .004), V(loc) + V((0, 0, .085)), label, (0, 0, sudut), .001)
karung((-1.15, -.5, .083), .55)
karung((-1.13, -.48, .255), .32)
# ---------- TANAH, BATU, PECAHAN ----------
lembar(150, 150, lambda u, v: V((-3 + 6 * u, -3.5 + 5.4 * v,
       -.006 + random.uniform(-.007, .004))), tanah)
for _ in range(300):
    s = random.uniform(.01, .04)
    x, y = random.uniform(-2.3, 2.3), random.uniform(-2.7, 1.3)
    gumpal((s, s * .8, s * .6), (x, y, tinggi(x, y) + s * .25),
           random.choice([batu, batu, tanah, pasir]), .4, 1, False)
for x, y, s in [(1.15, -1.15, .7), (-.1, -1.35, 2.1), (1.4, .25, 1.2)]:
    kotak((.17, .11, .056), (x, y, .026), bata[0], (0, 0, s), .012)
# ---------- TEMBOK LATAR ----------
kotak((8, .2, 3.6), (0, 1.55, 1.7), tembok)
kotak((8.1, .3, .12), (0, 1.52, 3.55), batu, bevel=.03)
for cx, cz in [(-.35, 1.65), (1.05, 1.0), (-1.7, 2.5)]:                   # plester terkelupas
    for baris in range(4):
        for k in range(3 - baris % 2):
            kotak((.23, .025, .085), (cx + k * .245 + (baris % 2) * .12, 1.445, cz + baris * .1),
                  random.choice(bata), bevel=.008)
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
co.location = (2.3, -5.4, 2.8)
co.rotation_euler = (V((-.05, -.05, .55)) - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(co); scene.camera = co; scene.render.engine = 'CYCLES'
scene.cycles.samples = 96; scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.image_settings.file_format = 'PNG'
folder = bpy.path.abspath("//") if bpy.data.filepath else os.path.expanduser("~")
scene.render.filepath = os.path.join(folder, "09_hebel_bata_pasir_berterpal.png")
if RENDER:
    bpy.ops.render.render(write_still=True); print("Render tersimpan:", scene.render.filepath)
