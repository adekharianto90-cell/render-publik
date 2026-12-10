"""Dunia 1 Komplek Perumahan ala Jadi Gini Ya ("Bapak yang Tiap Subuh Nyepam Grup WA").
SATU dunia tetap yang dipakai ulang untuk banyak cerita (seperti desa-tetap):
eksterior komplek + interior rumah Pak Yusuf + properti HP (UI WA) sebagai satu
dunia yang koheren. TANPA KARAKTER di tahap ini (karakter 2.5D menyusul atas
perintah pengguna) — still verifikasi dunia saja.

Jalankan 2x (satu per mode) — TAHAP INI HANYA 2 STILL DUNIA:
blender -b --python dunia_perumahan.py --render-output ~/workspace/dunia-perumahan/still_exterior_#### --render-format PNG --render-frame 1 -- exterior
blender -b --python dunia_perumahan.py --render-output ~/workspace/dunia-perumahan/still_interior_#### --render-format PNG --render-frame 1 -- interior

Mode: exterior | interior
(PROPS HP + UI WA + still close-up DITUNDA ke tahap berikutnya.)
Koordinat dunia (X = kiri/kanan, Y = dalam/luar, Z = atas; kamera di -Y/-X):
- Jalan utama di sepanjang sumbu X (x -20..+21, y -3..+3), aspal + garis putih.
- Deretan rumah Blok C di kedua sisi jalan (utara y=+7.5, selatan y=-7.5).
  Rumah Pak Yusuf = utara, x=-1 (ke-3 dari barat), dinding krem, atap genting.
- Gapura BLOK C di x=-6 (melintang jalan), gerbang + pos satpam di ujung timur x=+20.
- Taman kecil di selatan x +8..+16, y -7..-12.5.
- Interior rumah Pak Yusuf = set terpisah di x -40..-34, y -3..+3 (satu rumah
  yang sama dengan eksteriornya; dipindah ke set demi kemudahan kamera).
- Properti HP = set terpisah di (0, -25), layar menghadap -Y.
Suasana: pagi subuh terang dan bersih, langit biru muda. 720x1280, Cycles 16,
Standard. Detail lengkap: ~/workspace/dunia-perumahan/LOKATIONS.md
ATURAN WARNA (koreksi pengguna 10 Des 11:45 — "Masih terlalu pucat"):
colour management WAJIB 'Standard' (bukan AgX) DAN semua warna mengikuti PALET
REFERENSI video Jadi Gini Ya TAPI DIDALAMKAN ~35% (hue sama, saturasi +
kedalaman naik — krem hangat yang JELAS hangat, bukan abu-beige):
dinding krem hangat #D4B37A-#C9A86A, lantai keramik hangat #D6D0C6 dengan nat
tegas (roughness 0.5, jangan menyilaukan), pintu kayu cokelat dalam #733D1F,
pot terakota #A85717, rumput/daun hijau natural JELAS hijau (daun gelap kaya),
langit biru siang nyata #73AEEB, atap terakota tegas, mobil merah tegas,
karpet merah kaya, sofa biru tegas. Palet kartun jenuh tetap DIBATALKAN.
Tekstur nyata Poly Haven (lihat helper pbr_mat).
"""
import bpy
import bmesh
import math
import mathutils
import os
import sys

MODE = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "exterior"

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()
for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    for b in list(blk):
        blk.remove(b)

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 16
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = False
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'


def flat(name, color, rough=0.8, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if alpha < 1.0:
        m.blend_method = 'BLEND'
    return m


# Folder tekstur Poly Haven. Lokal: ~/workspace/polyhaven-test/.
# Di GitHub Actions: diisi workflow lewat env POLYHAVEN_DIR.
PH = os.environ.get("POLYHAVEN_DIR", "/home/hatch/workspace/polyhaven-test/")
if not PH.endswith("/"):
    PH += "/"


def keramik_mat(name, c1=(0.84, 0.82, 0.78), c2=(0.74, 0.71, 0.67), scale=6.0):
    """Lantai keramik: ubin kotak dengan NAT (garis antar ubin) via Brick.
    Ubin ~0.6 m, nat abu hangat tipis."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.5
    coord = m.node_tree.nodes.new("ShaderNodeTexCoord")
    mapping = m.node_tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (scale, scale, scale)
    brick = m.node_tree.nodes.new("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.offset_frequency = 1
    brick.inputs["Scale"].default_value = 1.6
    brick.inputs["Mortar Size"].default_value = 0.02
    brick.inputs["Mortar Smooth"].default_value = 0.0
    brick.inputs["Color1"].default_value = (*c1, 1)
    brick.inputs["Color2"].default_value = (*c2, 1)
    brick.inputs["Mortar"].default_value = (0.58, 0.56, 0.52, 1)
    brick.inputs["Bias"].default_value = 0.0
    m.node_tree.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    m.node_tree.links.new(mapping.outputs[0], brick.inputs["Vector"])
    m.node_tree.links.new(brick.outputs[0], bsdf.inputs["Base Color"])
    return m


def pbr_mat(name, slug, scale=4.0, tint=None, tint_fac=0.0):
    """Material tekstur Poly Haven nyata (diff + normal), koordinat Generated
    supaya jalan di semua mesh termasuk atap prisma (tanpa UV). tint = warna
    yang dicampur ke tekstur (fac 0..1) supaya nuansa mengikuti palet."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(f"{PH}{slug}_diff_1k.jpg")
    tex.image.colorspace_settings.name = 'sRGB'
    nor = m.node_tree.nodes.new("ShaderNodeTexImage")
    nor.image = bpy.data.images.load(f"{PH}{slug}_nor_gl_1k.jpg")
    nor.image.colorspace_settings.name = 'Non-Color'
    nmap = m.node_tree.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.6
    coord = m.node_tree.nodes.new("ShaderNodeTexCoord")
    mapping = m.node_tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (scale, scale, scale)
    m.node_tree.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    m.node_tree.links.new(mapping.outputs[0], tex.inputs["Vector"])
    m.node_tree.links.new(mapping.outputs[0], nor.inputs["Vector"])
    m.node_tree.links.new(nor.outputs[0], nmap.inputs["Color"])
    m.node_tree.links.new(nmap.outputs[0], bsdf.inputs["Normal"])
    col = tex.outputs[0]
    if tint is not None:
        mix = m.node_tree.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = 'MIX'
        mix.inputs["Fac"].default_value = tint_fac
        mix.inputs["Color2"].default_value = (*tint, 1)
        m.node_tree.links.new(tex.outputs[0], mix.inputs["Color1"])
        col = mix.outputs[0]
    m.node_tree.links.new(col, bsdf.inputs["Base Color"])
    return m


def variasi_mat(name, base, scale=4.0, amt=0.2):
    """Warna dasar + variasi noise halus (rumput, seng) supaya tidak datar polos."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    coord = m.node_tree.nodes.new("ShaderNodeTexCoord")
    mapping = m.node_tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (scale, scale, scale)
    noise = m.node_tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 2.0
    mult = m.node_tree.nodes.new("ShaderNodeMath")
    mult.operation = 'MULTIPLY'
    mult.inputs[1].default_value = amt
    mix = m.node_tree.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = 'MIX'
    mix.inputs["Color1"].default_value = (*base, 1)
    mix.inputs["Color2"].default_value = (base[0] * 0.72, base[1] * 0.72,
                                           base[2] * 0.72, 1)
    m.node_tree.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    m.node_tree.links.new(mapping.outputs[0], noise.inputs["Vector"])
    m.node_tree.links.new(noise.outputs["Fac"], mult.inputs[0])
    m.node_tree.links.new(mult.outputs[0], mix.inputs["Fac"])
    m.node_tree.links.new(mix.outputs[0], bsdf.inputs["Base Color"])
    return m


def fabric_mat(name, base, rough=0.95):
    """Kain (sofa/karpet): warna dasar + bump noise halus seperti anyaman."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base, 1)
    bsdf.inputs["Roughness"].default_value = rough
    coord = m.node_tree.nodes.new("ShaderNodeTexCoord")
    mapping = m.node_tree.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (8.0, 8.0, 8.0)
    noise = m.node_tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 2.0
    bump = m.node_tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    bump.inputs["Distance"].default_value = 0.02
    m.node_tree.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
    m.node_tree.links.new(mapping.outputs[0], noise.inputs["Vector"])
    m.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    m.node_tree.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    return m


def box(loc, scale, m, name="box", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(m)
    return o


def sphere(loc, scale, m, name="bola"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(m)
    return o


def cyl(loc, r, depth, m, name="silinder", rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc,
                                        rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(m)
    return o


def limb(p1, p2, r, m, name):
    """Silinder tipis dari p1 ke p2 (kabel, tiang miring, gagang)."""
    p1 = mathutils.Vector(p1)
    p2 = mathutils.Vector(p2)
    d = p2 - p1
    L = d.length
    if L < 1e-6:
        return None
    mid = (p1 + p2) / 2
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, location=mid)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.data.materials.append(m)
    return o


def capsule(p1, p2, r, m, name):
    """Kapsul: silinder + 2 bola ujung (jari tangan, dsb)."""
    p1 = mathutils.Vector(p1)
    p2 = mathutils.Vector(p2)
    d = p2 - p1
    L = d.length
    mid = (p1 + p2) / 2
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, location=mid)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.data.materials.append(m)
    sphere(p1, (r, r, r), m, name + "_cap_a")
    sphere(p2, (r, r, r), m, name + "_cap_b")
    return o


def prism_gable(name, loc, w, d, h, m):
    """Atap pelana: penampang segitiga di X-Z (lebar w, puncak h), diekstrusi
    sepanjang Y sedalam d. loc = titik tengah alas."""
    bm = bmesh.new()
    vs = [(-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (0, -d / 2, h),
          (-w / 2, d / 2, 0), (w / 2, d / 2, 0), (0, d / 2, h)]
    verts = [bm.verts.new(v) for v in vs]
    bm.verts.ensure_lookup_table()
    bm.faces.new((verts[0], verts[1], verts[2]))   # segitiga depan (-Y)
    bm.faces.new((verts[3], verts[5], verts[4]))   # segitiga belakang (+Y)
    bm.faces.new((verts[0], verts[2], verts[5], verts[3]))  # lereng kiri
    bm.faces.new((verts[1], verts[4], verts[5], verts[2]))  # lereng kanan
    bm.faces.new((verts[0], verts[3], verts[4], verts[1]))  # alas
    me = bpy.data.meshes.new(name + "_mesh")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = loc
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def text3d(body, loc, size, m, normal, name, align='CENTER'):
    """Objek teks Blender menghadap ke arah `normal` (vektor), atas = +Z.
    Teks WAJIB dari objek teks (bukan tekstur) supaya terbaca jelas."""
    bpy.ops.object.text_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.data.body = body
    o.data.size = size
    o.data.align_x = align
    o.data.align_y = 'CENTER'
    o.data.extrude = 0.004
    o.data.materials.append(m)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = mathutils.Vector(normal).to_track_quat('Z', 'Y')
    return o


def look_at(cam, target):
    d = mathutils.Vector(target) - cam.location
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')


# ---------------- PALET ----------------
KREM = (0.83, 0.70, 0.48)
KREM2 = (0.87, 0.74, 0.52)
PEACH = (0.88, 0.60, 0.36)
KUNING = (0.88, 0.70, 0.40)
BIRU_MUDA = (0.60, 0.68, 0.66)
MINT = (0.60, 0.72, 0.50)
GENTENG = (0.62, 0.28, 0.14)
SENG_ABU = (0.40, 0.41, 0.43)
SENG_COKLAT = (0.38, 0.24, 0.13)
KAYU = (0.45, 0.26, 0.12)
KAYU_GELAP = (0.28, 0.17, 0.08)
ASPAL = (0.26, 0.27, 0.29)
TROTOAR = (0.62, 0.60, 0.55)
PUTIH = (0.88, 0.87, 0.84)
RUMPUT = (0.28, 0.46, 0.18)
DAUN = (0.18, 0.36, 0.12)
DAUN2 = (0.22, 0.40, 0.14)
BATANG = (0.36, 0.24, 0.13)
PAGAR_TERAKOTA = (0.58, 0.26, 0.12)
KACA = (0.15, 0.20, 0.28)
POT = (0.66, 0.34, 0.09)
HITAM = (0.05, 0.05, 0.06)
KULIT = (0.98, 0.84, 0.68)
WA_HIJAU = (0.0, 0.50, 0.42)
WA_HIJAU_TUA = (0.0, 0.42, 0.35)
LAYAR = (0.96, 0.95, 0.92)
ABU_TUA = (0.30, 0.30, 0.33)
MERAH = (0.66, 0.12, 0.12)
BIRU = (0.14, 0.26, 0.44)

M = {k: flat("m_" + k.lower(), v, 0.85) for k, v in [
    ("KREM", KREM), ("KREM2", KREM2), ("PEACH", PEACH), ("KUNING", KUNING),
    ("BIRU_MUDA", BIRU_MUDA), ("MINT", MINT), ("GENTENG", GENTENG),
    ("SENG_ABU", SENG_ABU), ("SENG_COKLAT", SENG_COKLAT), ("KAYU", KAYU),
    ("KAYU_GELAP", KAYU_GELAP), ("ASPAL", ASPAL), ("TROTOAR", TROTOAR),
    ("PUTIH", PUTIH), ("RUMPUT", RUMPUT), ("DAUN", DAUN), ("DAUN2", DAUN2),
    ("BATANG", BATANG), ("PAGAR_TERAKOTA", PAGAR_TERAKOTA), ("KACA", KACA),
    ("POT", POT), ("HITAM", HITAM), ("KULIT", KULIT), ("WA_HIJAU", WA_HIJAU),
    ("WA_HIJAU_TUA", WA_HIJAU_TUA), ("LAYAR", LAYAR), ("ABU_TUA", ABU_TUA),
    ("MERAH", MERAH), ("BIRU", BIRU)]}
M["KACA"] = flat("m_kaca", KACA, 0.15)
M["KERAMIK"] = keramik_mat("m_keramik")
M["KERAMIK_ABU"] = keramik_mat("m_keramik_abu", (0.62, 0.62, 0.62),
                               (0.50, 0.50, 0.50), 6.0)
# --- tekstur nyata Poly Haven menggantikan warna datar ---
M["KREM"] = variasi_mat("m_krem", (0.83, 0.70, 0.48), 4.0, 0.12)
M["KREM2"] = variasi_mat("m_krem2", (0.87, 0.74, 0.52), 4.0, 0.12)
M["PEACH"] = variasi_mat("m_peach", (0.88, 0.60, 0.36), 4.0, 0.12)
M["KUNING"] = variasi_mat("m_kuning", (0.88, 0.70, 0.40), 4.0, 0.12)
M["BIRU_MUDA"] = variasi_mat("m_birumuda", (0.60, 0.68, 0.66), 4.0, 0.12)
M["MINT"] = variasi_mat("m_mint", (0.60, 0.72, 0.50), 4.0, 0.12)
M["GENTENG"] = pbr_mat("m_genteng", "clay_roof_tiles_02", 4.0,
                       tint=(0.62, 0.28, 0.14), tint_fac=0.35)
M["KAYU"] = pbr_mat("m_kayu", "japanese_cedar_planks", 2.0,
                    tint=(0.45, 0.26, 0.12), tint_fac=0.30)
M["KAYU_GELAP"] = pbr_mat("m_kayu_gelap", "japanese_cedar_planks", 2.0,
                          tint=(0.28, 0.17, 0.08), tint_fac=0.50)
M["ASPAL"] = pbr_mat("m_aspal", "asphalt_01", 6.0,
                     tint=(0.26, 0.27, 0.29), tint_fac=0.40)
M["RUMPUT"] = variasi_mat("m_rumput", (0.28, 0.46, 0.18), 4.0, 0.25)
M["SENG_ABU"] = variasi_mat("m_seng_abu", (0.40, 0.41, 0.43), 4.0, 0.15)
M["SENG_COKLAT"] = variasi_mat("m_seng_coklat", (0.38, 0.24, 0.13), 4.0, 0.15)
M["DAUN"] = variasi_mat("m_daun", (0.18, 0.36, 0.12), 4.0, 0.30)
M["DAUN2"] = variasi_mat("m_daun2", (0.22, 0.40, 0.14), 4.0, 0.30)

# ---------------- LANGIT + MATAHARI PAGI ----------------
world = bpy.data.worlds.new("langit_pagi")
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.45, 0.68, 0.92, 1)
bg.inputs["Strength"].default_value = 0.6
scene.world = world

bpy.ops.object.light_add(type='SUN', location=(25, -15, 30))
sun = bpy.context.object
sun.name = "matahari_pagi"
sun.data.energy = 2.2
sun.data.color = (1.0, 0.96, 0.88)
sun.rotation_euler = (math.radians(65), 0, math.radians(35))

# ---------------- TANAH + JALAN ----------------
box((0, 0, -0.05), (60, 45, 0.05), M["RUMPUT"], "tanah_rumput")
# jalan aspal (x -20..+21, y -3..+3)
box((0.5, 0, 0.03), (20.5, 3, 0.03), M["ASPAL"], "jalan_aspal")
# trotoar kedua sisi
for sy in (1, -1):
    box((0.5, sy * 3.8, 0.06), (20.5, 0.8, 0.06), M["TROTOAR"],
        "trotoar_%s" % ("utara" if sy > 0 else "selatan"))
# garis putih putus-putus di tengah jalan
for gx in range(-19, 21, 3):
    box((gx, 0, 0.065), (0.7, 0.06, 0.005), M["PUTIH"], "garis_tengah_%d" % gx)


def rumah(x, y, s, dinding, atap, pagar, nama):
    """Satu rumah tipe perumahan. s=+1: depan menghadap -Y (sisi utara);
    s=-1: depan menghadap +Y (sisi selatan). Lebar 6, dalam 5, tinggi 3.2."""
    fy = -s  # arah depan dalam Y lokal
    box((x, y, 1.6), (3, 2.5, 1.6), dinding, nama + "_badan")
    prism_gable(nama + "_atap", (x, y, 3.2), 6.8, 5.8, 1.5, atap)
    # pintu kayu berpanel di depan (kiri)
    box((x - 1.2, y + fy * 2.55, 1.05), (0.48, 0.05, 1.05), M["KAYU"],
        nama + "_pintu")
    box((x - 1.2, y + fy * 2.62, 1.55), (0.30, 0.02, 0.4), M["KAYU"],
        nama + "_pintu_panel_atas")
    box((x - 1.2, y + fy * 2.62, 0.5), (0.30, 0.02, 0.35), M["KAYU"],
        nama + "_pintu_panel_bawah")
    sphere((x - 0.85, y + fy * 2.62, 1.05), (0.035, 0.035, 0.035),
           flat("kuningan", (0.8, 0.65, 0.3), 0.4), nama + "_gagang")
    # jendela depan (bingkai putih + kaca gelap)
    for wx in (0.8, 2.1):
        box((x + wx, y + fy * 2.55, 1.7), (0.62, 0.05, 0.55), M["PUTIH"],
            nama + "_jendela_bingkai_%d" % int(wx * 10))
        box((x + wx, y + fy * 2.58, 1.7), (0.5, 0.02, 0.45), M["KACA"],
            nama + "_jendela_kaca_%d" % int(wx * 10))
    # teras di depan
    box((x, y + fy * 3.4, 0.17), (2.25, 0.9, 0.05), M["TROTOAR"],
        nama + "_teras")
    # carport kanan depan: 2 tiang + atap datar
    for cx in (x + 1.4, x + 3.0):
        box((cx, y + fy * 4.5, 1.25), (0.06, 0.06, 1.25), M["PUTIH"],
            nama + "_carport_tiang_%d" % int(cx * 10))
    box((x + 2.2, y + fy * 3.9, 2.52), (1.7, 1.5, 0.04), M["SENG_ABU"],
        nama + "_carport_atap")
    # pagar depan rendah (2 segmen + celah gerbang) + 2 pilar
    for (px0, px1) in ((x - 3, x - 0.7), (x + 0.7, x + 3)):
        box(((px0 + px1) / 2, y + fy * 5.3, 0.6), ((px1 - px0) / 2, 0.08, 0.5),
            pagar, nama + "_pagar_%d" % int(px0 * 10))
    for px in (x - 0.7, x + 0.7):
        box((px, y + fy * 5.3, 0.65), (0.12, 0.12, 0.65), M["PUTIH"],
            nama + "_pilar_pagar_%d" % int(px * 10))
    # pot bunga di teras
    for px in (x - 2.4, x + 2.6):
        cyl((px, y + fy * 3.3, 0.45), 0.16, 0.3, M["POT"],
            nama + "_pot_%d" % int(px * 10))
        sphere((px, y + fy * 3.3, 0.68), (0.16, 0.16, 0.14), M["DAUN"],
               nama + "_pot_daun_%d" % int(px * 10))


# deretan utara (depan -Y), Pak Yusuf = x=-1
rumah(-15, 7.5, 1, M["KREM2"], M["GENTENG"], M["PUTIH"], "rumah_u1")
rumah(-8, 7.5, 1, M["PEACH"], M["SENG_ABU"], M["PAGAR_TERAKOTA"], "rumah_u2")
rumah(-1, 7.5, 1, M["KREM"], M["GENTENG"], M["PUTIH"], "rumah_pak_yusuf")
rumah(6, 7.5, 1, M["KUNING"], M["SENG_COKLAT"], M["PUTIH"], "rumah_u4")
rumah(13, 7.5, 1, M["BIRU_MUDA"], M["GENTENG"], M["PAGAR_TERAKOTA"], "rumah_u5")
# deretan selatan (depan +Y)
rumah(-12, -7.5, -1, M["MINT"], M["SENG_ABU"], M["PUTIH"], "rumah_s1")
rumah(-5, -7.5, -1, M["KREM"], M["GENTENG"], M["PAGAR_TERAKOTA"], "rumah_s2")
rumah(2, -7.5, -1, M["PEACH"], M["SENG_COKLAT"], M["PUTIH"], "rumah_s3")


# ---------------- PROPS CERITA C: rumah Pak Yusuf ----------------
# Cerita C (dipilih pengguna 10 Des 11:57 WIB):
# "Kenapa Lampu Teras Pak Yusuf Tidak Pernah Mati, Tapi Tagihannya Paling Murah?"
# 1) Panel surya bekas di atap (LERENG BARAT, menghadap jalan dari barat).
#    PERHATIAN: bubungan atap berjalan sepanjang Y (prism_gable: penampang
#    segitiga di X-Z), jadi lereng atap menghadap TIMUR/BARAT, bukan selatan!
#    Lereng barat naik 1.5 m per 3.4 m horizontal -> sudut 23.8 derajat.
#    Panel sebesar pintu (1.1 x 1.8 m, sisi panjang sepanjang bubungan),
#    biru jelas + rangka abu + grid sel surya.
SURYA_BIRU = flat("panel_surya", (0.10, 0.22, 0.45), 0.15)
SURYA_RANGKA = flat("panel_surya_rangka", (0.45, 0.47, 0.48), 0.4)
SURYA_GRID = flat("panel_surya_grid", (0.35, 0.55, 0.75), 0.3)
_angY = math.radians(-23.8)
box((-2.7, 6.0, 3.95), (0.6, 0.95, 0.02), SURYA_RANGKA, "panel_surya_rangka",
    rot=(0, _angY, 0))
box((-2.7, 6.0, 3.98), (0.55, 0.9, 0.03), SURYA_BIRU, "panel_surya",
    rot=(0, _angY, 0))
# garis grid sel surya di atas permukaan panel (miring sama seperti panel)
box((-2.71, 6.0, 4.03), (0.01, 0.9, 0.005), SURYA_GRID,
    "panel_surya_grid_memajang", rot=(0, _angY, 0))
box((-2.71, 6.0, 4.03), (0.55, 0.01, 0.005), SURYA_GRID,
    "panel_surya_grid_melintang", rot=(0, _angY, 0))
# 2) Lampu teras LED di dinding depan, di kanan pintu rumah Pak Yusuf.
#    Kaca kuning hangat + emisi lembut (menyala di adegan malam nanti;
#    untuk still siang cukup terlihat fisik lampunya).
LAMPU_KUNING = flat("lampu_teras_kaca", (0.95, 0.72, 0.30), 0.4)
_lbsdf = LAMPU_KUNING.node_tree.nodes["Principled BSDF"]
_lbsdf.inputs["Emission Color"].default_value = (0.95, 0.72, 0.30, 1)
_lbsdf.inputs["Emission Strength"].default_value = 0.8
LAMPU_HITAM = flat("lampu_teras_bodi", (0.12, 0.12, 0.13), 0.6)
box((-1.55, 4.94, 2.32), (0.04, 0.06, 0.04), LAMPU_HITAM, "lampu_teras_braket")
box((-1.55, 4.88, 2.25), (0.09, 0.07, 0.12), LAMPU_HITAM, "lampu_teras_bodi")
box((-1.55, 4.84, 2.22), (0.07, 0.05, 0.09), LAMPU_KUNING, "lampu_teras_kaca")
box((-1.55, 4.88, 2.40), (0.10, 0.08, 0.03), LAMPU_HITAM, "lampu_teras_tudung")


def pohon(x, y, h=1.0, nama="pohon", varian=0):
    """Pohon rindang: batang lurus + tajuk BERVARIASI (bukan semua bola sama).
    varian 0 = bulat 3 bola, 1 = lebar/rimbun, 2 = tinggi."""
    cyl((x, y, 0.8 * h), 0.09, 1.6 * h, M["BATANG"], nama + "_batang")
    if varian == 1:
        sphere((x, y, 1.8 * h), (0.95 * h, 0.8 * h, 0.55 * h), M["DAUN"],
               nama + "_tajuk1")
        sphere((x + 0.6 * h, y + 0.1, 1.55 * h), (0.55 * h, 0.5 * h, 0.45 * h),
               M["DAUN2"], nama + "_tajuk2")
        sphere((x - 0.55 * h, y - 0.15, 1.6 * h), (0.5 * h, 0.5 * h, 0.42 * h),
               M["DAUN"], nama + "_tajuk3")
        sphere((x + 0.05 * h, y + 0.45 * h, 1.6 * h), (0.45 * h, 0.45 * h, 0.4 * h),
               M["DAUN2"], nama + "_tajuk4")
    elif varian == 2:
        sphere((x, y, 2.0 * h), (0.7 * h, 0.7 * h, 0.7 * h), M["DAUN"],
               nama + "_tajuk1")
        sphere((x, y, 2.55 * h), (0.45 * h, 0.45 * h, 0.4 * h), M["DAUN2"],
               nama + "_tajuk2")
        sphere((x + 0.45 * h, y + 0.1, 1.7 * h), (0.5 * h, 0.5 * h, 0.45 * h),
               M["DAUN"], nama + "_tajuk3")
    else:
        sphere((x, y, 1.9 * h), (0.75 * h, 0.75 * h, 0.65 * h), M["DAUN"],
               nama + "_tajuk1")
        sphere((x + 0.45 * h, y + 0.15, 1.6 * h), (0.5 * h, 0.5 * h, 0.45 * h),
               M["DAUN2"], nama + "_tajuk2")
        sphere((x - 0.4 * h, y - 0.1, 1.65 * h), (0.45 * h, 0.45 * h, 0.4 * h),
               M["DAUN"], nama + "_tajuk3")


# pohon pinggir jalan
for i, (px, py, ph) in enumerate([
        (-18, 5.1, 1.1), (-11, 5.1, 0.9), (-4, 5.1, 1.2), (3, 5.1, 1.0),
        (10, 5.1, 1.1), (17, 5.1, 0.9), (-16, -5.1, 1.0), (-9, -5.1, 1.2),
        (-2, -5.1, 0.9), (5, -5.1, 1.1), (18, -5.1, 1.0)]):
    pohon(px, py, ph, "pohon_jalan_%d" % i, i % 3)


def lampu_jalan(x, y, nama):
    cyl((x, y, 2.1), 0.06, 4.2, M["ABU_TUA"], nama + "_tiang")
    box((x, y + (0.5 if y < 0 else -0.5), 4.2), (0.06, 0.55, 0.06), M["ABU_TUA"],
        nama + "_lengan")
    box((x, y + (0.9 if y < 0 else -0.9), 4.15), (0.22, 0.35, 0.1),
        M["PUTIH"], nama + "_kepala")


for i, (lx, ly) in enumerate([(-14, 4.9), (-2, 4.9), (10, 4.9),
                              (-8, -4.9), (4, -4.9), (16, -4.9)]):
    lampu_jalan(lx, ly, "lampu_%d" % i)


# ---------------- GAPURA BLOK C (x=-6, melintang jalan) ----------------
for gy in (3.3, -3.3):
    box((-6, gy, 1.8), (0.25, 0.25, 1.8), M["KREM"], "gapura_pilar_%d" % int(gy * 10))
    box((-6, gy, 3.7), (0.3, 0.3, 0.1), M["GENTENG"], "gapura_tudung_%d" % int(gy * 10))
box((-6, 0, 3.55), (0.3, 3.6, 0.35), M["KREM"], "gapura_balok")
box((-6.2, 0, 4.35), (0.08, 1.7, 0.5), M["WA_HIJAU_TUA"], "gapura_papan_blokc")
text3d("BLOK C", (-6.32, 0, 4.35), 0.55, M["PUTIH"], (-1, 0, 0),
       "teks_blok_c")

# papan BLOK C kedua (berdiri sendiri, menghadap selatan ke arah jalan/kamera)
for px in (-9.4, -6.6):
    box((px, 4.6, 0.85), (0.08, 0.08, 0.85), M["PUTIH"], "papan_blokc_tiang_%d" % int(px * 10))
box((-8, 4.6, 2.2), (1.6, 0.05, 0.5), M["WA_HIJAU_TUA"], "papan_blokc_selatan")
text3d("BLOK C", (-8, 4.52, 2.2), 0.55, M["PUTIH"], (0, -1, 0),
       "teks_blok_c_selatan")

# ---------------- GERBANG + POS SATPAM (ujung timur x=+20) ----------------
for gy in (3.4, -3.4):
    box((20, gy, 1.7), (0.3, 0.3, 1.7), M["KREM"], "gerbang_pilar_%d" % int(gy * 10))
    box((20, gy, 3.5), (0.35, 0.35, 0.12), M["GENTENG"], "gerbang_tudung_%d" % int(gy * 10))
box((20, 0, 3.3), (0.25, 3.7, 0.3), M["KREM"], "gerbang_balok")
# pos satpam di sisi utara gerbang
box((21.5, 5.5, 1.3), (1.1, 1.1, 1.3), M["KREM"], "pos_satpam_badan")
prism_gable("pos_satpam_atap", (21.5, 5.5, 2.6), 2.8, 2.8, 0.8, M["GENTENG"])
box((21.5, 4.36, 1.6), (0.6, 0.05, 0.7), M["KACA"], "pos_satpam_jendela")
box((20.36, 5.5, 1.05), (0.05, 0.5, 1.05), M["KAYU"], "pos_satpam_pintu")
box((20.1, 5.5, 2.1), (0.04, 0.9, 0.35), M["WA_HIJAU_TUA"], "pos_satpam_papan")
text3d("POS SATPAM", (20.03, 5.5, 2.1), 0.16, M["PUTIH"], (-1, 0, 0),
       "teks_pos_satpam")

# ---------------- TAMAN KECIL (selatan, x +8..+16, y -7..-12.5) ----------------
box((12, -9.8, 0.02), (4, 2.8, 0.02), M["RUMPUT"], "taman_rumput")
pohon(9.5, -11, 1.2, "pohon_taman1", 1)
pohon(14.5, -8.2, 1.0, "pohon_taman2", 2)
# bangku taman
box((12, -9.0, 0.45), (0.9, 0.25, 0.06), M["KAYU"], "bangku_duduk")
box((12, -9.0, 0.75), (0.9, 0.06, 0.35), M["KAYU"], "bangku_sandar")
for bx in (11.3, 12.7):
    box((bx, -9.0, 0.225), (0.07, 0.07, 0.225), M["ABU_TUA"], "bangku_kaki_%d" % int(bx * 10))
lampu_jalan(12, -6.2, "lampu_taman")

# ---------------- KENDARAAN ----------------
def mobil(x, y, rot_z, warna, panjang, nama):
    """Mobil sederhana tapi terbaca: bodi, kabin kaca, atap, 4 roda, lampu.
    Panjang sepanjang Y lokal; rot_z memutar (90 = parkir sejajar jalan)."""
    import math as _m
    grp = []
    # bodi + kabin: dibuat sebagai grup berotasi lewat empty poros
    bpy.ops.object.empty_add(location=(x, y, 0))
    poros = bpy.context.object
    poros.name = nama + "_poros"
    poros.rotation_euler = (0, 0, _m.radians(rot_z))
    bpy.context.view_layer.update()

    def _b(loc, scale, m, nm, rot=(0, 0, 0)):
        o = box((x + loc[0], y + loc[1], loc[2]), scale, m, nm, rot)
        o.parent = poros
        o.matrix_parent_inverse = poros.matrix_world.inverted()
        return o

    def _c(loc, r, depth, m, nm, rot=(0, 0, 0)):
        o = cyl((x + loc[0], y + loc[1], loc[2]), r, depth, m, nm, rot)
        o.parent = poros
        o.matrix_parent_inverse = poros.matrix_world.inverted()
        return o

    _b((0, 0, 0.45), (0.85, panjang / 2, 0.28), warna, nama + "_bodi")
    _b((0, -panjang * 0.08, 0.88), (0.65, panjang * 0.28, 0.18), M["KACA"],
       nama + "_kabin")
    _b((0, -panjang * 0.08, 1.08), (0.68, panjang * 0.24, 0.04), warna,
       nama + "_atap_kabin")
    for sx in (-0.78, 0.78):
        for sy in (-panjang * 0.32, panjang * 0.32):
            _c((sx, sy, 0.32), 0.32, 0.18, M["HITAM"], nama + "_roda",
               rot=(0, _m.radians(90), 0))
    for sx in (-0.5, 0.5):
        _b((sx, -panjang / 2 - 0.01, 0.45), (0.14, 0.02, 0.08),
           flat("lampu_kuning", (0.95, 0.85, 0.5), 0.3), nama + "_lampu_depan")
        _b((sx, panjang / 2 + 0.01, 0.45), (0.14, 0.02, 0.08), M["MERAH"],
           nama + "_lampu_belakang")
    return poros


# MPV putih di carport rumah Pak Yusuf (depan menghadap jalan/-Y)
mobil(1.2, 3.9, 0, M["PUTIH"], 4.4, "mobil_mpv_putih")
# hatchback merah parkir sejajar di pinggir jalan selatan
mobil(8, -2.2, 90, M["MERAH"], 3.6, "mobil_hatch_merah")
# sedan silver parkir sejajar di pinggir jalan utara
mobil(2, 2.2, 90, flat("silver", (0.62, 0.63, 0.65), 0.4), 4.0,
     "mobil_sedan_silver")


def motor(x, y, rot_z, warna, nama):
    """Motor: 2 roda, rangka, jok, tangki, setang, lampu."""
    import math as _m
    bpy.ops.object.empty_add(location=(x, y, 0))
    poros = bpy.context.object
    poros.name = nama + "_poros"
    poros.rotation_euler = (0, 0, _m.radians(rot_z))
    bpy.context.view_layer.update()

    def _b(loc, scale, m, nm, rot=(0, 0, 0)):
        o = box((x + loc[0], y + loc[1], loc[2]), scale, m, nm, rot)
        o.parent = poros
        o.matrix_parent_inverse = poros.matrix_world.inverted()
        return o

    def _t(loc, r, depth, m, nm, rot=(0, 0, 0)):
        o = cyl((x + loc[0], y + loc[1], loc[2]), r, depth, m, nm, rot)
        o.parent = poros
        o.matrix_parent_inverse = poros.matrix_world.inverted()
        return o

    for wy in (-0.65, 0.65):
        _t((0, wy, 0.28), 0.28, 0.07, M["HITAM"], nama + "_roda",
           rot=(_m.radians(90), 0, 0))
    _b((0, 0, 0.62), (0.09, 0.7, 0.09), warna, nama + "_rangka")
    _b((0, -0.28, 0.72), (0.16, 0.3, 0.1), warna, nama + "_tangki")
    _b((0, 0.42, 0.68), (0.2, 0.35, 0.07), M["HITAM"], nama + "_jok")
    _t((0, -0.75, 0.85), 0.02, 0.5, M["ABU_TUA"], nama + "_setang",
       rot=(0, _m.radians(90), 0))
    sphere((x, -0.78, 0.62), (0.05, 0.05, 0.05),
           flat("lampu_kuning2", (0.95, 0.85, 0.5), 0.3), nama + "_lampu")
    bpy.context.object.parent = poros
    bpy.context.object.matrix_parent_inverse = poros.matrix_world.inverted()
    return poros


motor(-2.8, 4.6, 15, M["MERAH"], "motor_merah")
motor(-5, -4.6, -10, M["BIRU"], "motor_biru")
motor(12, 2.4, 90, M["HITAM"], "motor_hitam")
motor(10, -5.5, 40, flat("silver2", (0.62, 0.63, 0.65), 0.4), "motor_silver")


def sepeda(x, y, rot_z, warna, nama):
    """Sepeda bersandar: 2 roda ring + rangka batang + jok + setang."""
    import math as _m
    bpy.ops.object.empty_add(location=(x, y, 0))
    poros = bpy.context.object
    poros.name = nama + "_poros"
    poros.rotation_euler = (0, 0, _m.radians(rot_z))
    poros.rotation_euler = (0, _m.radians(12), _m.radians(rot_z))
    bpy.context.view_layer.update()

    def _t(loc, r, m, nm, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.02,
                                         location=(x + loc[0], y + loc[1], loc[2]),
                                         rotation=rot)
        o = bpy.context.object
        o.name = nm
        o.data.materials.append(m)
        o.parent = poros
        o.matrix_parent_inverse = poros.matrix_world.inverted()
        return o

    def _l(p1, p2, m, nm):
        o = limb((x + p1[0], y + p1[1], p1[2]), (x + p2[0], y + p2[1], p2[2]),
                 0.018, m, nm)
        o.parent = poros
        o.matrix_parent_inverse = poros.matrix_world.inverted()
        return o

    _t((0, -0.55, 0.32), 0.32, M["HITAM"], nama + "_roda_dpn")
    _t((0, 0.55, 0.32), 0.32, M["HITAM"], nama + "_roda_blk")
    _l((0, -0.55, 0.32), (0, 0.1, 0.62), warna, nama + "_rangka1")
    _l((0, 0.55, 0.32), (0, 0.1, 0.62), warna, nama + "_rangka2")
    _l((0, -0.55, 0.32), (0, 0.55, 0.32), warna, nama + "_rangka3")
    _l((0, 0.1, 0.62), (0, -0.5, 0.85), warna, nama + "_rangka4")
    box((x, 0.3, 0.68), (0.1, 0.16, 0.03), M["HITAM"], nama + "_jok")
    bpy.context.object.parent = poros
    bpy.context.object.matrix_parent_inverse = poros.matrix_world.inverted()
    return poros


sepeda(-8, 4.85, 80, flat("hijau_sepeda", (0.12, 0.36, 0.18), 0.6), "sepeda_hijau")
sepeda(-12, -4.85, -70, M["BIRU"], "sepeda_biru")


# ---------------- ASET KECIL KOMPLEK ----------------
# tempat sampah tiap rumah (di dekat pagar)
BIN_WARNA = [flat("bin_hijau", (0.12, 0.30, 0.16), 0.8),
             flat("bin_abu", (0.32, 0.32, 0.34), 0.8),
             flat("bin_biru", (0.12, 0.26, 0.44), 0.8)]
for i, (bx, by) in enumerate([(-13.5, 4.85), (-6.5, 4.85), (0.5, 4.85), (7.5, 4.85),
                              (14.5, 4.85), (-10.5, -4.85), (-3.5, -4.85), (3.5, -4.85)]):
    cyl((bx, by, 0.35), 0.24, 0.6, BIN_WARNA[i % 3], "tong_sampah_%d" % i)
    cyl((bx, by, 0.68), 0.25, 0.05, BIN_WARNA[i % 3], "tong_tutup_%d" % i)

# kotak pos/surat MENEMPEL di pilar pagar (bukan melayang di jalan)
POS_WARNA = [M["MERAH"], M["BIRU"], M["HITAM"], M["PUTIH"]]
for i, (px, py) in enumerate([(-15.7, 5.26), (-8.7, 5.26), (-1.7, 5.26),
                              (5.3, 5.26), (-12.7, -5.26), (-5.7, -5.26)]):
    box((px, py, 1.15), (0.14, 0.09, 0.18), POS_WARNA[i % 4],
        "kotak_pos_%d" % i)

# jemuran di halaman samping rumah selatan x=-5
for px in (-7.2, -3.6):
    cyl((px, -9.6, 0.9), 0.035, 1.8, M["ABU_TUA"], "jemuran_tiang_%d" % int(px * 10))
limb((-7.2, -9.6, 1.78), (-3.6, -9.6, 1.78), 0.008, M["HITAM"], "jemuran_tali")
for i, (jx, jc) in enumerate([(-6.6, M["PUTIH"]), (-5.4, flat("biru_muda_kain", (0.45, 0.60, 0.78), 0.9)),
                              (-4.4, flat("pink_kain", (0.82, 0.50, 0.56), 0.9))]):
    box((jx, -9.6, 1.45), (0.28, 0.015, 0.6), jc, "jemuran_kain_%d" % i)

# tiang listrik + kabel (2 kabel, sedikit melengkung via 2 segmen)
for tx, ty in [(-18, 4.9), (0, -4.9), (16, 4.9)]:
    cyl((tx, ty, 3.5), 0.09, 7.0, M["KAYU_GELAP"], "tiang_listrik_%d" % int(tx))
    box((tx, ty, 6.8), (0.7, 0.07, 0.07), M["KAYU_GELAP"], "tiang_palangan_%d" % int(tx))
for (a, b) in [((-18, 4.9), (0, -4.9)), ((0, -4.9), (16, 4.9))]:
    for off in (-0.6, 0.6):
        mid = ((a[0] + b[0]) / 2 + off * 0.3, (a[1] + b[1]) / 2, 6.35)
        limb((a[0], a[1] + off, 6.8), mid, 0.012, M["HITAM"], "kabel_a")
        limb(mid, (b[0], b[1] + off, 6.8), 0.012, M["HITAM"], "kabel_b")

# ---------------- INTERIOR RUMAH PAK YUSUF (set terpisah x -40..-34, y -3..+3) ----------------
# Lantai keramik kotak-kotak
box((-37, 0, 0.0), (3, 3, 0.05), M["KERAMIK"], "interior_lantai")
# Dinding: belakang (y=+3), kiri (x=-40), kanan (x=-34); depan terbuka (kamera)
box((-37, 3.0, 1.575), (3, 0.075, 1.575), M["KREM"], "interior_dinding_belakang")
box((-40, 0, 1.575), (0.075, 3, 1.575), M["KREM"], "interior_dinding_kiri")
box((-34, 0, 1.575), (0.075, 3, 1.575), M["KREM"], "interior_dinding_kanan")
# langit-langit (supaya langit luar tidak terlihat dari dalam)
box((-37, 0, 3.05), (3, 3, 0.05), M["KREM"], "interior_langit")
# lis bawah dinding (putih)
box((-37, 2.92, 0.06), (3, 0.02, 0.06), M["PUTIH"], "interior_lis_belakang")
box((-39.92, 0, 0.06), (0.02, 3, 0.06), M["PUTIH"], "interior_lis_kiri")
box((-34.08, 0, 0.06), (0.02, 3, 0.06), M["PUTIH"], "interior_lis_kanan")
# Pintu kayu berpanel di dinding belakang (kiri)
box((-39.2, 2.9, 1.05), (0.5, 0.05, 1.05), M["KAYU"], "interior_pintu")
box((-39.2, 2.84, 1.55), (0.3, 0.02, 0.4), M["KAYU"], "interior_pintu_panel_atas")
box((-39.2, 2.84, 0.5), (0.3, 0.02, 0.35), M["KAYU"], "interior_pintu_panel_bawah")
sphere((-38.85, 2.84, 1.05), (0.035, 0.035, 0.035),
       flat("kuningan2", (0.8, 0.65, 0.3), 0.4), "interior_gagang")
# Jendela terang di dinding kiri (bidang terang + bingkai putih)
box((-39.9, 0, 1.8), (0.02, 0.65, 0.65),
    flat("jendela_terang", (0.75, 0.88, 1.0), 0.2), "interior_jendela_kaca")
for (fz, fy) in [(2.45, 0), (1.15, 0), (1.8, 0.65), (1.8, -0.65)]:
    box((-39.88, fy, fz), (0.02, 0.7 if fy == 0 else 0.05, 0.05 if fz in (2.45, 1.15) else 1.35),
        M["PUTIH"], "interior_jendela_bingkai")
# Lampu area hangat di dalam ruangan
bpy.ops.object.light_add(type='AREA', location=(-37, 0, 2.7))
area = bpy.context.object
area.name = "lampu_ruang_tamu"
area.data.energy = 70
area.data.color = (1.0, 0.98, 0.92)
area.data.shape = 'SQUARE'
area.data.size = 3.0

# ---- JAM DINDING hero prop: menunjukkan 05:00, di dinding belakang ----
JC = (-36.3, 2.0)  # pusat jam (x, z); y di depan dinding
cyl((JC[0], 2.90, JC[1]), 0.34, 0.03, M["HITAM"], "jam_rim",
    rot=(math.radians(90), 0, 0))
cyl((JC[0], 2.88, JC[1]), 0.30, 0.03, flat("jam_muka", (0.96, 0.90, 0.72), 0.6),
    "jam_muka", rot=(math.radians(90), 0, 0))
for n in range(1, 13):
    a = math.radians(n * 30)
    nx = JC[0] + 0.235 * math.sin(a)
    nz = JC[1] + 0.235 * math.cos(a)
    text3d(str(n), (nx, 2.86, nz), 0.055, M["HITAM"], (0, -1, 0),
           "jam_angka_%d" % n)
# jarum jam ke angka 5 (150 derajat dari jam 12), jarum menit ke 12
box((JC[0] + 0.0425, 2.855, JC[1] - 0.0737), (0.016, 0.008, 0.085), M["HITAM"],
    "jam_jarum_jam", rot=(0, math.radians(150), 0))
box((JC[0], 2.855, JC[1] + 0.12), (0.013, 0.008, 0.12), M["HITAM"],
    "jam_jarum_menit")
sphere((JC[0], 2.85, JC[1]), (0.03, 0.03, 0.03), M["MERAH"], "jam_titik_tengah")

# ---- Pot tanaman di sudut kiri dekat pintu ----
cyl((-39.4, 2.4, 0.18), 0.22, 0.36, M["POT"], "interior_pot")
sphere((-39.4, 2.4, 0.55), (0.2, 0.2, 0.16), M["DAUN"], "interior_tanaman1")
sphere((-39.25, 2.55, 0.62), (0.16, 0.16, 0.13), M["DAUN2"], "interior_tanaman2")
sphere((-39.55, 2.3, 0.6), (0.15, 0.15, 0.12), M["DAUN"], "interior_tanaman3")
sphere((-39.4, 2.4, 0.72), (0.14, 0.14, 0.12), M["DAUN2"], "interior_tanaman4")

# ---- Sofa di dinding kanan + meja kopi + karpet ----
SOFA = fabric_mat("sofa", (0.30, 0.42, 0.52))
box((-34.7, 0.5, 0.27), (0.45, 1.1, 0.22), SOFA, "sofa_dasar")
box((-34.28, 0.5, 0.8), (0.14, 1.1, 0.45), SOFA, "sofa_sandar")
for sy in (-0.55, 1.55):
    box((-34.7, sy, 0.65), (0.45, 0.14, 0.18), SOFA, "sofa_tangan_%d" % int(sy * 10))
for sy in (0.0, 1.0):
    box((-34.72, sy, 0.5), (0.4, 0.42, 0.1),
        fabric_mat("sofa_bantal", (0.38, 0.50, 0.58)), "sofa_bantal_%d" % int(sy * 10))
box((-37, 0.3, 0.42), (0.6, 1.2, 0.02), M["KAYU_GELAP"], "meja_kopi_atas")
for (lx, ly) in [(-37.5, -0.2), (-36.5, -0.2), (-37.5, 0.8), (-36.5, 0.8)]:
    box((lx, ly, 0.2), (0.03, 0.03, 0.2), M["KAYU_GELAP"], "meja_kopi_kaki")
box((-37, 0.3, 0.06), (1.2, 0.8, 0.015),
    fabric_mat("karpet", (0.68, 0.30, 0.26)), "karpet")
box((-37, 0.3, 0.078), (1.0, 0.6, 0.005),
    fabric_mat("karpet_dalam", (0.74, 0.38, 0.32)), "karpet_dalam")

# ---------------- KAMERA ----------------
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = "kamera"
if MODE == "exterior":
    cam.location = (-22, 0, 3.5)
    look_at(cam, (10, 0, 1.0))
    cam.data.lens = 35
elif MODE == "interior":
    cam.location = (-36.2, -5.5, 1.6)
    look_at(cam, (-36.6, 2.5, 0.4))
    cam.data.lens = 28
else:
    cam.location = (-17, 0, 3.0)
    look_at(cam, (10, 0, 1.2))
    cam.data.lens = 30
scene.camera = cam

print("Selesai. Mode: %s | Objek: %d" % (MODE, len(bpy.context.scene.objects)))
