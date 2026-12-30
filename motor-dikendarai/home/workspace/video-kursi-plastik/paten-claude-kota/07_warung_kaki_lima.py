# 07_warung_kaki_lima.py - Warung kaki lima tepi jalan (Blender 4.x, Run Script)
# (1) Procedural Noise (2) Bump Mapping (3) Roughness Map (4) AO (5) Sun Shadow
import bpy, bmesh, math, os, random
from mathutils import Vector
random.seed(7); RENDER = True; PI = math.pi; V = Vector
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
panci = material("PanciKinclong", (.55, .56, .58), (.82, .83, .85), 4, (.05, .18), 1, .03, .08)
seng = material("Seng", (.3, .32, .34), (.6, .62, .64), 3, (.1, .3), 1, .1, .15)
besi = material("BesiCat", (.02, .02, .022), (.08, .08, .085), 7, (.3, .55), .7, .2)
cat = material("CatGerobak", (.015, .12, .16), (.04, .26, .32), 5, (.4, .7))
kayu = material("Kayu", (.11, .05, .015), (.34, .18, .07), 9, (.5, .75), ukir=True)
karet = material("Karet", (.008, .008, .008), (.03, .028, .025), 12, (.7, .9))
kain = material("KainSpanduk", (.55, .38, .04), (.85, .62, .09), 6, (.85, 1), serat=True)
serbet = material("Serbet", (.3, .3, .28), (.55, .53, .48), 9, (.88, 1), serat=True)
merah = material("PlastikMerah", (.35, .01, .008), (.55, .03, .02), 6, (.2, .4), ao=.15)
hijau = material("BotolHijau", (.01, .12, .04), (.03, .25, .08), 6, (.08, .2), ao=.1)
saus = material("Saus", (.28, .006, .004), (.45, .02, .008), 8, (.1, .25), ao=.08)
huruf = material("Huruf", (.25, .008, .005), (.4, .02, .01), 9, (.8, .95), ao=0)
krem = material("HurufKrem", (.7, .62, .4), (.85, .78, .55), 9, (.6, .85), ao=0)
gorengan = material("Gorengan", (.3, .11, .01), (.7, .38, .06), 22, (.45, .7), bmp=1)
tembok = material("Tembok", (.3, .27, .2), (.56, .52, .42), 2, bmp=.8, ukir=True)
paving = material("Paving", (.18, .13, .11), (.36, .3, .26), 5, bmp=1)
aspal = material("Aspal", (.012, .012, .013), (.07, .07, .072), 14, (.65, .9), bmp=1)
beton = material("Beton", (.18, .17, .15), (.45, .43, .39), 6, bmp=.8)
bata = material("Bata", (.22, .05, .02), (.48, .15, .06), 8, ukir=True)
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
def bahan(nama, warna, **nilai):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*warna, 1)
    for k, v in nilai.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m
kaca = bahan("Kaca", (.85, .95, .95), Roughness=.02, IOR=1.1, Transmission_Weight=1.0)
pijar = bahan("Pijar", (1, .7, .3), Emission_Color=(1, .65, .25, 1), Emission_Strength=12.0)
def teks(isi, loc, ukuran, mat):
    cu = bpy.data.curves.new("Teks", 'FONT')
    cu.body, cu.size, cu.align_x, cu.align_y = isi, ukuran, 'CENTER', 'CENTER'
    cu.extrude = .005
    cu.materials.append(mat)
    o = bpy.data.objects.new("Teks", cu)
    o.location, o.rotation_euler = loc, (PI / 2, 0, 0)
    scene.collection.objects.link(o)
# ---------- GEROBAK ----------
kotak((1.8, .62, .06), (0, 0, .38), cat)
kotak((1.92, .72, .06), (0, 0, .95), kayu)
kotak((1.76, .04, .52), (0, .28, .66), cat)
for x in (-.87, .87):
    kotak((.04, .56, .52), (x, 0, .66), cat)
    for y in (-.29, .29):
        batang((x, y, .35), (x, y, 2.1), .022, besi)
for y in (-.37, .37):
    pusat = (.65, y, .27)
    pipa(lingkar(pusat, .235), .035, karet, True)
    pipa(lingkar(pusat, .19), .014, panci, True)
    for p in lingkar(pusat, .19, n=8):
        batang(pusat, p, .01, panci)
    batang((-.75, y * .75, .38), (-.75, y * .75, .025), .03, besi)        # kaki
    kotak((.11, .09, .025), (-.75, y * .75, .013), besi)
batang((.65, -.4, .27), (.65, .4, .27), .025, besi)
pipa([(-.87, -.27, .9), (-1.14, -.27, .98), (-1.14, .27, .98), (-.87, .27, .9)], .022, besi)
# ---------- ETALASE KACA ----------
for x in (-.85, -.04):
    for y in (-.3, .2):
        batang((x, y, .98), (x, y, 1.48), .013, panci)
    kotak((.006, .5, .5), (x, -.05, 1.23), kaca, bevel=.001)
    batang((x, -.3, 1.48), (x, .2, 1.48), .013, panci)
for y in (-.3, .2):
    batang((-.85, y, 1.48), (-.04, y, 1.48), .013, panci)
kotak((.8, .006, .5), (-.445, -.3, 1.23), kaca, bevel=.001)
kotak((.8, .5, .008), (-.445, -.05, 1.485), kaca, bevel=.001)
for z in (1.0, 1.22):
    kotak((.76, .42, .012), (-.445, -.04, z), panci, bevel=.003)
    for i in range(16):
        gumpal((.055, .04, .03), (-.76 + (i % 8) * .09, -.15 + (i // 8) * .17, z + .035),
               gorengan, .25, 3, False)
# ---------- KOMPOR, PANCI, WAJAN, BOTOL ----------
kotak((.34, .34, .09), (.3, 0, 1.025), besi)
pipa(lingkar((.3, 0, 1.085), .11, 'Z'), .014, besi, True)
putar([(0, .005), (.005, .14), (.24, .15), (.255, .165)], panci, (.3, 0, 1.095))
putar([(0, .165), (.03, .12), (.055, .01)], panci, (.3, 0, 1.352))
gumpal((.025, .025, .022), (.3, 0, 1.43), karet, 0, 3)
putar([(0, .03), (.03, .12), (.09, .19)], besi, (.66, -.06, 1.0))
batang((.82, -.1, 1.085), (1.04, -.19, 1.13), .018, kayu)
def botol(x, y, z, isi):
    putar([(0, .002), (.004, .034), (.14, .034), (.18, .014), (.22, .013)], isi, (x, y, z), tebal=.004)
    batang((x, y, z + .21), (x, y, z + .235), .017, merah)
for i, m in enumerate([saus, hijau, saus]):
    botol(.56 + i * .11, .22, .98, m)
kotak((.26, .2, .012), (.08, -.24, .986), serbet, (0, 0, .25), .004)
kotak((.012, .2, .16), (.02, -.366, .9), serbet, bevel=.004)
# ---------- ATAP SENG, PAPAN NAMA, SPANDUK ----------
def lembar(nx, ny, fungsi, mat, tebal, halus=True):
    bm = bmesh.new()
    g = [[bm.verts.new(fungsi(i / nx, j / ny)) for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]))
    obj("Lembar", bm, mat, halus=halus).modifiers.new("Tebal", 'SOLIDIFY').thickness = tebal
lembar(220, 8, lambda u, v: (-1.15 + 2.3 * u, -.55 + 1.05 * v,
                             2.07 + .13 * v + .02 * math.sin(u * 2 * PI * 24)), seng, .006)
for y, z in [(-.29, 2.07), (.29, 2.14)]:
    batang((-.95, y, z), (.95, y, z), .022, besi)
kotak((1.66, .045, .25), (0, -.34, 1.9), kayu, bevel=.018)
for z in (1.79, 2.01):
    batang((-.79, -.367, z), (.79, -.367, z), .009, krem)                 # lis ukiran
teks("WARUNG MAKAN", (0, -.368, 1.9), .15, krem)
lembar(60, 24, lambda u, v: (-.89 + 1.25 * u,
       -.345 - .012 * math.sin(u * 19) * (1 - v) - .006 * math.sin(v * 9 + u * 7),
       .39 + .53 * v - .025 * math.sin(u * PI) * (1 - v)), kain, .004)
for isi, z, s in [("NASI GORENG", .81, .13), ("MIE GORENG  •  SOTO", .65, .085),
                  ("ES TEH MANIS", .52, .085)]:
    teks(isi, (-.24, -.375, z), s, huruf)
# ---------- LAMPU GANTUNG ----------
pipa([(.16, -.18, 2.1), (.16, -.19, 1.74)], .005, karet)
putar([(0, .09), (.05, .06), (.08, .015)], besi, (.16, -.19, 1.66), tebal=.005)
gumpal((.038, .038, .048), (.16, -.19, 1.65), pijar, 0, 3)
lp = bpy.data.lights.new("Lampu", 'POINT')
lp.energy, lp.color, lp.shadow_soft_size = 14, (1, .66, .3), .04
lo = bpy.data.objects.new("Lampu", lp)
lo.location = (.16, -.19, 1.58)
scene.collection.objects.link(lo)
# ---------- MEJA & BANGKU PLASTIK ----------
def bangku(x, y, sudut):
    R = lambda dx, dy, z: V((x + dx * math.cos(sudut) - dy * math.sin(sudut),
                             y + dx * math.sin(sudut) + dy * math.cos(sudut), z))
    kotak((.34, .34, .05), (x, y, .445), merah, (0, 0, sudut), .022)
    for sx in (-1, 1):
        for sy in (-1, 1):
            batang(R(sx * .17, sy * .17, .012), R(sx * .12, sy * .12, .43), .022, merah)
        batang(R(sx * .145, -.145, .18), R(sx * .145, .145, .18), .012, merah)
bangku(.75, -1.3, .3)
bangku(1.45, -1.22, -.2)
bangku(-1.05, -.85, .5)
kotak((.75, .55, .045), (1.3, -.65, .72), kayu)
for x in (1.0, 1.6):
    for y in (-.86, -.44):
        batang((x, y, 0), (x, y, .71), .022, besi)
botol(1.12, -.6, .742, hijau)
botol(1.22, -.5, .742, saus)
putar([(0, .03), (.02, .07), (.065, .1)], panci, (1.45, -.72, .745), tebal=.006)
# ---------- TROTOAR, ASPAL, TEMBOK ----------
for i in range(-9, 10):
    for j in range(9):
        kotak((.39, .39, .1), (i * .4, -1.73 + j * .4, -.05 + random.uniform(-.003, .003)),
              paving, bevel=.012)
for i in range(-5, 6):
    kotak((.78, .14, .16), (i * .8, -2.0, -.06), beton, bevel=.02)
kotak((9, 5, .1), (0, -4.57, -.17), aspal, bevel=0.001)
kotak((8, .2, 3.8), (0, 1.45, 1.8), tembok)
for cx, cz in [(-1.55, 1.45), (1.6, .45), (1.25, 2.5)]:                   # plester terkelupas
    for baris in range(4):
        for k in range(3 - baris % 2):
            kotak((.23, .025, .085), (cx + k * .245 + (baris % 2) * .12, 1.345, cz + baris * .1),
                  bata, bevel=.008)
for _ in range(110):
    s = random.uniform(.008, .025)
    gumpal((s, s, s * .5), (random.uniform(-2.5, 2.5), random.uniform(-2.6, -2.1), -.12 + s * .3),
           beton, .35, 1, False)
# ---------- (5) SUN: DIRECTIONAL SHADOW ----------
sun = bpy.data.lights.new("Matahari", 'SUN')
sun.energy, sun.angle, sun.color = 4.0, math.radians(.6), (1, .89, .73); sun.use_shadow = True
so = bpy.data.objects.new("Matahari", sun)
so.rotation_euler = (math.radians(46), math.radians(24), 0); scene.collection.objects.link(so)
w = scene.world or bpy.data.worlds.new("Langit"); scene.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (.42, .56, .8, 1)
bg.inputs["Strength"].default_value = .65
# ---------- KAMERA & RENDER ----------
cam = bpy.data.cameras.new("Kamera"); cam.lens = 37; co = bpy.data.objects.new("Kamera", cam)
co.location = (1.7, -6.4, 2.3)
co.rotation_euler = (V((.15, -.3, 1.0)) - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.collection.objects.link(co); scene.camera = co; scene.render.engine = 'CYCLES'
scene.cycles.samples = 96; scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.image_settings.file_format = 'PNG'
folder = bpy.path.abspath("//") if bpy.data.filepath else os.path.expanduser("~")
scene.render.filepath = os.path.join(folder, "07_warung_kaki_lima.png")
if RENDER:
    bpy.ops.render.render(write_still=True); print("Render tersimpan:", scene.render.filepath)
