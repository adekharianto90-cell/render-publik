"""Karakter realistis desa-tetap — perintah Yang Mulia 15 Des 2026
05:05 WIB: "Semua karakter desa tetap ubah seperti itu ya" (seperti
prototipe MPFB Pak Kardi/Slamet Sawit V6, bukan low poly).

13 penduduk dibuat dengan MPFB 2 / MakeHuman (aset CC0 dari
~/workspace/sawit-pak-kardi/karakter-realistis/aset, lisensi sama
seperti prototipe Sawit: add-on GPL-3.0-or-later, aset CC0, output
bebas komersial, bukan wajah orang asli). Tiap penduduk beda
wajah/usia/badan/kulit/pakaian sesuai identitas lama di desa_world.py
PENDUDUK + karakter_3d.py: caping oranye Rahmat (+batu di tangan),
jilbab ungu tua membingkai wajah Sari, peci hitam Darto, sanggul+rok
Yati, topi Wati/Lurah/Haji, anak Rina/Joko proporsi anak.

Dua jalur pakai:
- buat_penduduk(nama): bangun manusia MPFB baru (butuh extension MPFB
  terpasang, dipakai build_penduduk_realistis.py sekali untuk membuat
  penduduk_realistis.blend).
- pasang_penduduk(nama, x, y, z0, pose, scale, cam): append penduduk
  jadi dari penduduk_realistis.blend ke scene dunia, posisikan, beri
  TRACK_TO kamera (wajah -Y selalu menghadap kamera, pola char_desa
  lama). Dipakai desa_world.py char_desa + patch_desa_realistis.py.
Pose rig tulang asli: tegak/tunjuk/silang/bungkuk/tertawa (mulut
terbuka, tangan terangkat)/menangis (tangan ke mata), siku tekuk
ke depan wajar.
"""
import math
import os

import bpy
from mathutils import Vector, Matrix

BASE = os.path.dirname(os.path.abspath(__file__))
KR = os.path.expanduser("~/workspace/sawit-pak-kardi/karakter-realistis")
ASET = os.path.join(KR, "aset")
TEKSTUR = os.path.join(BASE, "tekstur_realistis")
PENDUDUK_BLEND = os.path.join(BASE, "penduduk_realistis.blend")

# identitas: gender 0=perempuan 1=laki-laki (macro MPFB), warna baju
# dari PENDUDUK desa_world.py, kepala dari karakter_3d.py.
IDENTITAS = {
    "rahmat": dict(gender=1.0, age=0.82, weight=0.45, muscle=0.50, height=0.45,
                   warna=(0.10, 0.42, 0.16), kepala="caping_oranye", pose="bungkuk",
                   suit="male_casualsuit01", hair="short01", brow="eyebrow003",
                   kulit="old_asian_male", tint_kulit=(0.62, 0.44, 0.34),
                   rambut_abu=True, sandal=True, batu=True),
    "sari":   dict(gender=0.0, age=0.45, weight=0.45, muscle=0.40, height=0.45,
                   warna=(0.05, 0.55, 0.62), kepala="jilbab", pose="tunjuk",
                   suit="female_casualsuit01", hair=None, brow="eyebrow001",
                   kulit="middleage_asian_female", tint_kulit=(0.72, 0.52, 0.40),
                   sandal=True),
    "darto":  dict(gender=1.0, age=0.55, weight=0.62, muscle=0.55, height=0.50,
                   warna=(0.12, 0.58, 0.24), kepala="peci", pose="silang",
                   suit="male_casualsuit02", hair="short02", brow="eyebrow005",
                   kulit="middleage_asian_male", tint_kulit=(0.68, 0.48, 0.36),
                   sandal=True),
    "yati":   dict(gender=0.0, age=0.50, weight=0.58, muscle=0.40, height=0.44,
                   warna=(0.45, 0.25, 0.55), kepala="sanggul", pose="tegak",
                   suit="female_elegantsuit01", hair="long01", brow="eyebrow002",
                   kulit="middleage_asian_female", tint_kulit=(0.70, 0.50, 0.38),
                   sandal=True),
    "budi":   dict(gender=1.0, age=0.40, weight=0.50, muscle=0.60, height=0.52,
                   warna=(0.85, 0.45, 0.15), kepala="caping", pose="tunjuk",
                   suit="male_casualsuit03", hair="short04", brow="eyebrow004",
                   kulit="young_asian_male", tint_kulit=(0.66, 0.46, 0.34),
                   sandal=True),
    "wati":   dict(gender=0.0, age=0.42, weight=0.48, muscle=0.45, height=0.47,
                   warna=(0.15, 0.35, 0.75), kepala="topi", pose="tegak",
                   suit="female_casualsuit02", hair="ponytail01", brow="eyebrow006",
                   kulit="young_asian_female", tint_kulit=(0.74, 0.54, 0.42),
                   sandal=True),
    "lastri": dict(gender=0.0, age=0.62, weight=0.62, muscle=0.38, height=0.43,
                   warna=(0.75, 0.25, 0.35), kepala="rambut_panjang", pose="tegak",
                   suit="female_elegantsuit01", hair="long01", brow="eyebrow007",
                   kulit="old_asian_female", tint_kulit=(0.68, 0.48, 0.36),
                   sandal=True),
    "slamet": dict(gender=1.0, age=0.58, weight=0.56, muscle=0.62, height=0.50,
                   warna=(0.45, 0.30, 0.15), kepala="caping", pose="bungkuk",
                   suit="male_casualsuit04", hair="short03", brow="eyebrow008",
                   kulit="middleage_asian_male", tint_kulit=(0.64, 0.45, 0.33),
                   sandal=True),
    "lurah":  dict(gender=1.0, age=0.62, weight=0.68, muscle=0.45, height=0.52,
                   warna=(0.10, 0.20, 0.45), kepala="topi", pose="tegak",
                   suit="male_casualsuit05", hair="short02", brow="eyebrow009",
                   kulit="old_asian_male", tint_kulit=(0.70, 0.50, 0.38),
                   sandal=True),
    "agus":   dict(gender=1.0, age=0.38, weight=0.46, muscle=0.58, height=0.54,
                   warna=(0.55, 0.65, 0.15), kepala="caping", pose="tegak",
                   suit="male_casualsuit06", hair="short01", brow="eyebrow010",
                   kulit="young_asian_male", tint_kulit=(0.67, 0.47, 0.35),
                   sandal=True),
    "haji":   dict(gender=1.0, age=0.76, weight=0.52, muscle=0.42, height=0.48,
                   warna=(0.85, 0.85, 0.80), kepala="topi", pose="tegak",
                   suit="male_casualsuit02", hair="short04", brow="eyebrow011",
                   kulit="old_asian_male", tint_kulit=(0.69, 0.50, 0.38),
                   rambut_abu=True, sandal=True),
    "rina":   dict(gender=0.0, age=0.24, weight=0.42, muscle=0.35, height=0.30,
                   warna=(0.80, 0.20, 0.20), kepala="rambut_panjang", pose="tegak",
                   suit="male_casualsuit01", hair="braid01", brow="eyebrow012",
                   kulit="young_asian_female", tint_kulit=(0.76, 0.56, 0.44),
                   sandal=True, anak=True),
    "joko":   dict(gender=1.0, age=0.26, weight=0.44, muscle=0.40, height=0.32,
                   warna=(0.10, 0.55, 0.50), kepala="rambut", pose="tegak",
                   suit="male_casualsuit03", hair="short02", brow="eyebrow003",
                   kulit="young_asian_male", tint_kulit=(0.70, 0.50, 0.38),
                   sandal=True, anak=True),
}
URUTAN = ["rahmat", "sari", "darto", "yati", "budi", "wati", "lastri",
          "slamet", "lurah", "agus", "haji", "rina", "joko"]

# ---------- pose rig (aim tulang absolut, pola pose_lib Sawit) ----------
def reset_pose(rig):
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()

def aim(rig, nama, arah):
    pb = rig.pose.bones[nama]
    bpy.context.view_layer.update()
    y_now = Vector(pb.matrix.col[1].xyz).normalized()
    q = y_now.rotation_difference(Vector(arah).normalized())
    pb.matrix = Matrix.Translation(pb.head) @ (q @ pb.matrix.to_quaternion()).to_matrix().to_4x4()
    bpy.context.view_layer.update()

def lengan(rig, sisi, atas, bawah):
    s = 1 if sisi == "L" else -1
    aim(rig, f"upperarm01.{sisi}", (s * atas[0], atas[1], atas[2]))
    aim(rig, f"upperarm02.{sisi}", (s * atas[0], atas[1], atas[2]))
    aim(rig, f"lowerarm01.{sisi}", (s * bawah[0], bawah[1], bawah[2]))
    aim(rig, f"lowerarm02.{sisi}", (s * bawah[0], bawah[1], bawah[2]))
    aim(rig, f"wrist.{sisi}", (s * bawah[0], bawah[1], bawah[2]))

def pose_penduduk(rig, pose):
    reset_pose(rig)
    if pose == "tegak":
        lengan(rig, "L", (0.20, -0.04, -1.0), (0.13, -0.30, -1.0))
        lengan(rig, "R", (0.20, -0.04, -1.0), (0.13, -0.30, -1.0))
    elif pose == "tunjuk":
        lengan(rig, "R", (0.14, -1.0, -0.10), (0.05, -1.0, -0.02))
        lengan(rig, "L", (0.22, 0.02, -1.0), (0.15, -0.22, -1.0))
        aim(rig, "spine01", (0, -0.05, 1.0))
        aim(rig, "head", (0, -0.10, 1.0))
    elif pose == "silang":
        # lengan menyilang di dada
        lengan(rig, "L", (0.42, -0.30, -0.72), (-0.85, -0.42, -0.10))
        lengan(rig, "R", (0.42, -0.30, -0.72), (-0.85, -0.48, 0.06))
        aim(rig, "head", (0, -0.04, 1.0))
    elif pose == "tertawa":
        lengan(rig, "L", (0.80, -0.18, 0.72), (0.52, -0.30, 1.0))
        lengan(rig, "R", (0.80, -0.18, 0.72), (0.52, -0.30, 1.0))
        aim(rig, "neck01", (0, 0.10, 1.0))
        aim(rig, "head", (0, 0.32, 1.0))
        jaw = rig.pose.bones["jaw"]
        bpy.context.view_layer.update()
        y_now = Vector(jaw.matrix.col[1].xyz).normalized()
        target = (y_now + Vector((0, -0.05, -0.27))).normalized()
        q = y_now.rotation_difference(target)
        jaw.matrix = Matrix.Translation(jaw.head) @ (q @ jaw.matrix.to_quaternion()).to_matrix().to_4x4()
        for nm, geser in (("risorius02.L", (0.020, -0.004, 0.020)),
                          ("risorius02.R", (-0.020, -0.004, 0.020)),
                          ("oris03.L", (0.016, -0.004, 0.014)),
                          ("oris03.R", (-0.016, -0.004, 0.014))):
            if nm in rig.pose.bones:
                pb = rig.pose.bones[nm]
                pb.matrix = Matrix.Translation(Vector(geser)) @ pb.matrix
    elif pose == "menangis":
        lengan(rig, "L", (0.58, -0.38, -0.52), (-0.42, -0.30, 0.95))
        lengan(rig, "R", (0.58, -0.38, -0.52), (-0.42, -0.30, 0.95))
        aim(rig, "spine01", (0, -0.16, 1.0))
        aim(rig, "neck01", (0, -0.30, 1.0))
        aim(rig, "head", (0, -0.42, 1.0))
    elif pose == "bungkuk":
        for i, miring in ((5, 0.22), (4, 0.36), (3, 0.50), (2, 0.64), (1, 0.76)):
            aim(rig, f"spine0{i}", (0, -miring, 1.0))
        aim(rig, "neck01", (0, -0.58, 1.0))
        aim(rig, "head", (0, -0.66, 1.0))
        lengan(rig, "L", (0.16, -0.62, -0.78), (0.10, -0.42, -0.90))
        lengan(rig, "R", (0.16, -0.62, -0.78), (0.10, -0.42, -0.90))
        rig.pose.bones["root"].location = (0, 0.06, 0.0)
    bpy.context.view_layer.update()

# ---------- bangun manusia MPFB ----------
def _ganti_tekstur(obj, pola, path_baru):
    img = bpy.data.images.load(path_baru)
    n = 0
    def walk(nt):
        nonlocal n
        for node in nt.nodes:
            if node.type == "TEX_IMAGE" and node.image and pola in (node.image.filepath or node.image.name):
                node.image = img; n += 1
            elif node.type == "GROUP":
                walk(node.node_tree)
    for slot in obj.material_slots:
        if slot.material and slot.material.use_nodes:
            walk(slot.material.node_tree)
    return n

def _hapus_sepatu(baju, z_maks=0.082):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(baju.data)
    buang = [f for f in bm.faces if all(v.co.z < z_maks for v in f.verts)]
    bmesh.ops.delete(bm, geom=buang, context="FACES")
    bm.to_mesh(baju.data); bm.free()

def _material_warna(nama, rgb, rough=0.8):
    m = bpy.data.materials.new(nama); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    return m

def _ikat_kepala(ob, rig, tulang="head"):
    """Vertex sudah ter-bake di koordinat dunia; weight 100% tulang."""
    vg = ob.vertex_groups.new(name=tulang)
    vg.add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    arm = ob.modifiers.new("Armature", "ARMATURE"); arm.object = rig
    ob.parent = rig
    ob.matrix_parent_inverse = rig.matrix_world.inverted()
    return ob

def _pusat_kepala(rig):
    head = rig.data.bones["head"]
    return rig.matrix_world @ ((head.head_local + head.tail_local) / 2)

def _caping(nama, rig, warna=None):
    profil = [(0.010, 0.145), (0.07, 0.108), (0.13, 0.068),
              (0.19, 0.034), (0.245, 0.006), (0.275, -0.010)]
    seg = 56; verts, faces, uvs = [], [], []
    for j, (r, z) in enumerate(profil):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
            uvs.append((i / seg, j / (len(profil) - 1)))
    for j in range(len(profil) - 1):
        for i in range(seg):
            a = j * seg + i; b = j * seg + (i + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    me = bpy.data.meshes.new(nama + "_caping"); me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        uv.data[loop.index].uv = uvs[loop.vertex_index]
    ob = bpy.data.objects.new(nama + "_caping", me)
    bpy.context.collection.objects.link(ob)
    if warna:  # caping oranye identitas Rahmat
        ob.data.materials.append(_material_warna(nama + "_caping_oranye", warna, 0.7))
    else:
        mat = bpy.data.materials.new(nama + "_caping_anyaman"); mat.use_nodes = True
        nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = 0.85
        tex = nt.nodes.new("ShaderNodeTexCoord")
        wave = nt.nodes.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"
        wave.inputs["Scale"].default_value = 60.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.36, 0.25, 0.12, 1)
        ramp.color_ramp.elements[1].color = (0.62, 0.48, 0.27, 1)
        nt.links.new(tex.outputs["UV"], wave.inputs["Vector"])
        nt.links.new(wave.outputs["Color"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        ob.data.materials.append(mat)
    sol = ob.modifiers.new("Tebal", "SOLIDIFY"); sol.thickness = 0.004
    sub = ob.modifiers.new("Halus", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    pusat = _pusat_kepala(rig)
    tilt = Matrix.Rotation(math.radians(-6), 4, "X")
    geser = Vector((pusat.x, pusat.y - 0.01, pusat.z - 0.027))
    for v in me.vertices:
        v.co = geser + (tilt @ v.co)
    return _ikat_kepala(ob, rig)

def _bola_kepala(nama, rig, offset, skala, material, tulang="head"):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1,
                                         location=_pusat_kepala(rig) + Vector(offset))
    ob = bpy.context.object; ob.name = nama; ob.scale = skala
    bpy.context.view_layer.update()
    ob.data.transform(ob.matrix_world)
    ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0); ob.scale = (1, 1, 1)
    ob.data.materials.append(material)
    for p in ob.data.polygons:
        p.use_smooth = True
    return _ikat_kepala(ob, rig, tulang)

def _penutup_kepala(nama, rig, jenis):
    hasil = []
    if jenis == "caping":
        hasil.append(_caping(nama, rig))
    elif jenis == "caping_oranye":
        hasil.append(_caping(nama, rig, warna=(0.55, 0.18, 0.01)))
    elif jenis == "peci":
        pusat = _pusat_kepala(rig)
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.105, radius2=0.098,
                                        depth=0.09,
                                        location=(pusat.x, pusat.y + 0.004, pusat.z + 0.072))
        ob = bpy.context.object; ob.name = nama + "_peci"
        bpy.context.view_layer.update()
        ob.data.transform(ob.matrix_world)
        ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0); ob.scale = (1, 1, 1)
        ob.data.materials.append(_material_warna(nama + "_peci_hitam", (0.02, 0.02, 0.02), 0.75))
        hasil.append(_ikat_kepala(ob, rig))
    elif jenis == "topi":
        hijau = _material_warna(nama + "_topi_hijau", (0.04, 0.34, 0.12), 0.7)
        hasil.append(_bola_kepala(nama + "_topi", rig, (0, 0.020, 0.045),
                                  (0.112, 0.110, 0.055), hijau))
        hasil.append(_bola_kepala(nama + "_topi_lidah", rig, (0, -0.140, 0.048),
                                  (0.082, 0.072, 0.011), hijau))
    elif jenis == "jilbab":
        # ungu tua membingkai wajah: bola di belakang wajah + juntai bahu
        ungu = _material_warna(nama + "_jilbab_ungu", (0.10, 0.03, 0.22), 0.7)
        hasil.append(_bola_kepala(nama + "_jilbab", rig, (0, 0.045, 0.008),
                                  (0.124, 0.120, 0.144), ungu))
        pusat = _pusat_kepala(rig)
        profil = [(0.104, -0.095), (0.150, -0.185), (0.195, -0.295), (0.225, -0.405)]
        seg = 36; verts, faces = [], []
        for r, dz in profil:
            for i in range(seg):
                a = 2 * math.pi * i / seg
                verts.append((pusat.x + r * math.cos(a),
                              pusat.y + 0.032 + r * 0.80 * math.sin(a),
                              pusat.z + dz))
        for j in range(len(profil) - 1):
            for i in range(seg):
                a = j * seg + i; b = j * seg + (i + 1) % seg
                faces.append((a, b, b + seg, a + seg))
        me = bpy.data.meshes.new(nama + "_jilbab_juntai")
        me.from_pydata(verts, [], faces)
        ob = bpy.data.objects.new(nama + "_jilbab_juntai", me)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(ungu)
        for p in me.polygons:
            p.use_smooth = True
        sol = ob.modifiers.new("Tebal", "SOLIDIFY"); sol.thickness = 0.004
        hasil.append(_ikat_kepala(ob, rig, tulang="neck01"))
    elif jenis == "sanggul":
        hitam = _material_warna(nama + "_sanggul_hitam", (0.03, 0.025, 0.02), 0.75)
        hasil.append(_bola_kepala(nama + "_sanggul", rig, (0, 0.115, 0.090),
                                  (0.055, 0.055, 0.055), hitam))
    return hasil

def _sandal(nama, rig):
    hasil = []
    mat_sol = _material_warna(nama + "_sandal_sol", (0.10, 0.16, 0.38), 0.7)
    mat_tali = _material_warna(nama + "_sandal_tali", (0.08, 0.12, 0.30), 0.7)
    for sisi in ("L", "R"):
        foot = rig.data.bones[f"foot.{sisi}"]
        toe = rig.data.bones[f"toe3-3.{sisi}"]
        pangkal = rig.matrix_world @ foot.head_local
        ujung = rig.matrix_world @ toe.tail_local
        cx = pangkal.x
        y_depan, y_belakang = ujung.y - 0.012, pangkal.y + 0.055
        panjang = y_belakang - y_depan
        profil = [(0.0, 0.030), (0.12, 0.052), (0.35, 0.055),
                  (0.62, 0.047), (0.85, 0.042), (1.0, 0.030)]
        outline = [(cx + w, y_depan + t * panjang) for t, w in profil]
        outline += [(cx - w, y_depan + t * panjang) for t, w in reversed(profil)]
        n = len(outline)
        verts = [(x, y, 0.016) for x, y in outline] + [(x, y, 0.002) for x, y in outline]
        faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, j, j + n, i + n))
        me = bpy.data.meshes.new(f"{nama}_sandal{sisi}")
        me.from_pydata(verts, [], faces)
        ob = bpy.data.objects.new(f"{nama}_sandal{sisi}", me)
        bpy.context.collection.objects.link(ob)
        ob.data.materials.append(mat_sol)
        bev = ob.modifiers.new("Tepi", "BEVEL"); bev.width = 0.006; bev.segments = 2
        hasil.append(_ikat_kepala(ob, rig, tulang=f"foot.{sisi}"))
        y_tiang = y_depan + 0.045
        titik = {"tiang_bawah": (cx - 0.012, y_tiang, 0.014),
                 "tiang_atas": (cx - 0.012, y_tiang + 0.028, 0.058),
                 "kiri": (cx - 0.050, y_depan + 0.115, 0.016),
                 "kanan": (cx + 0.050, y_depan + 0.115, 0.016)}
        for a, b in (("tiang_bawah", "tiang_atas"), ("tiang_atas", "kiri"),
                     ("tiang_atas", "kanan")):
            p1, p2 = Vector(titik[a]), Vector(titik[b])
            bpy.ops.mesh.primitive_cylinder_add(radius=0.0075, depth=(p2 - p1).length,
                                                location=(p1 + p2) / 2)
            tali = bpy.context.object
            tali.name = f"{nama}_tali{sisi}_{a}"
            tali.rotation_mode = "QUATERNION"
            tali.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((p2 - p1).normalized())
            bpy.context.view_layer.update()
            tali.data.transform(tali.matrix_world)
            tali.location = (0, 0, 0); tali.rotation_quaternion = (1, 0, 0, 0); tali.scale = (1, 1, 1)
            tali.data.materials.append(mat_tali)
            hasil.append(_ikat_kepala(tali, rig, tulang=f"foot.{sisi}"))
    return hasil

def buat_penduduk(nama, x=0.0):
    """Bangun satu penduduk realistis di x (rig root), pose identitasnya.
    Butuh extension MPFB aktif + tekstur turunan di TEKSTUR."""
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    idn = IDENTITAS[nama]
    macro = {"gender": idn["gender"], "age": idn["age"], "muscle": idn["muscle"],
             "weight": idn["weight"], "proportions": 0.5, "height": idn["height"],
             "cupsize": 0.5, "firmness": 0.5,
             "race": {"asian": 0.85, "caucasian": 0.05, "african": 0.10}}
    badan = HumanService.create_human(macro_detail_dict=macro, scale=0.1,
                                      feet_on_ground=True)
    badan.name = nama + "_badan"
    rig = HumanService.add_builtin_rig(badan, "default", import_weights=True)
    rig.name = nama + "_rig"
    HumanService.set_character_skin(
        os.path.join(ASET, f"skins/{idn['kulit']}/{idn['kulit']}.mhmat"),
        badan, skin_type="ENHANCED_SSS")
    _ganti_tekstur(badan, "lightskinned", os.path.join(TEKSTUR, f"kulit_{nama}.png"))
    bagian = {}
    mata = HumanService.add_mhclo_asset(
        os.path.join(ASET, "eyes/high-poly/high-poly.mhclo"), badan,
        asset_type="eyes", subdiv_levels=1, material_type="PROCEDURAL_EYES")
    mata.name = nama + "_mata"; bagian["mata"] = mata
    mat_mata = bpy.data.materials.new(nama + "_mata_cokelat"); mat_mata.use_nodes = True
    bsdf = mat_mata.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.35
    tex = mat_mata.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(KR, "tekstur/mata_cokelat.png"))
    mat_mata.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    mata.data.materials.clear(); mata.data.materials.append(mat_mata)
    alis = HumanService.add_mhclo_asset(
        os.path.join(ASET, f"eyebrows/{idn['brow']}/{idn['brow']}.mhclo"), badan,
        asset_type="eyebrows", subdiv_levels=1)
    alis.name = nama + "_alis"
    _ganti_tekstur(alis, idn["brow"], os.path.join(TEKSTUR, f"alis_{nama}.png"))
    bagian["alis"] = alis
    bulu = HumanService.add_mhclo_asset(
        os.path.join(ASET, "eyelashes/eyelashes01/eyelashes01.mhclo"), badan,
        asset_type="eyelashes", subdiv_levels=0)
    bulu.name = nama + "_bulumata"; bagian["bulumata"] = bulu
    if idn.get("hair"):
        rambut = HumanService.add_mhclo_asset(
            os.path.join(ASET, f"hair/{idn['hair']}/{idn['hair']}.mhclo"), badan,
            asset_type="hair", subdiv_levels=1)
        rambut.name = nama + "_rambut"
        _ganti_tekstur(rambut, "diffuse", os.path.join(TEKSTUR, f"rambut_{nama}.png"))
        bagian["rambut"] = rambut
    gigi = HumanService.add_mhclo_asset(
        os.path.join(ASET, "teeth/teeth_base/teeth_base.mhclo"), badan,
        asset_type="teeth", subdiv_levels=1)
    gigi.name = nama + "_gigi"; bagian["gigi"] = gigi
    lidah = HumanService.add_mhclo_asset(
        os.path.join(ASET, "tongue/tongue01/tongue01.mhclo"), badan,
        asset_type="tongue", subdiv_levels=1)
    lidah.name = nama + "_lidah"; bagian["lidah"] = lidah
    baju = HumanService.add_mhclo_asset(
        os.path.join(ASET, f"clothes/{idn['suit']}/{idn['suit']}.mhclo"), badan,
        asset_type="Clothes", subdiv_levels=1)
    baju.name = nama + "_pakaian"; bagian["pakaian"] = baju
    _ganti_tekstur(baju, "diffuse", os.path.join(TEKSTUR, f"pakaian_{nama}.png"))
    if idn.get("sandal"):
        _hapus_sepatu(baju)
    sub = badan.modifiers.new("SubdivHalus", "SUBSURF")
    sub.levels = 1; sub.render_levels = 1
    for o in bagian.values():
        if o.type == "MESH" and not any(m.type == "SUBSURF" for m in o.modifiers):
            s = o.modifiers.new("SubdivHalus", "SUBSURF")
            s.levels = 1; s.render_levels = 1
    rig.location.x += x
    bpy.context.view_layer.update()
    for ob in _penutup_kepala(nama, rig, idn["kepala"]):
        bagian[ob.name[len(nama) + 1:]] = ob
    if idn.get("sandal"):
        for ob in _sandal(nama, rig):
            bagian[ob.name[len(nama) + 1:]] = ob
    pose_penduduk(rig, idn["pose"])
    if idn.get("batu"):
        bpy.context.view_layer.update()
        # bake di posisi REST pergelangan; deformasi armature
        # memindahkannya ke tangan terpose (bake di posisi pose = dobel)
        tangan = rig.matrix_world @ rig.data.bones["wrist.L"].head_local
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.062,
                                              location=(tangan.x, tangan.y - 0.03,
                                                        tangan.z - 0.02))
        batu = bpy.context.object; batu.name = nama + "_batu_tangan"
        bpy.context.view_layer.update()
        batu.data.transform(batu.matrix_world)
        batu.location = (0, 0, 0); batu.scale = (1, 1, 1)
        batu.data.materials.append(_material_warna(nama + "_batu", (0.30, 0.29, 0.27), 0.9))
        bagian["batu_tangan"] = _ikat_kepala(batu, rig, tulang="wrist.L")
    dg = bpy.context.evaluated_depsgraph_get()
    ev = badan.evaluated_get(dg)
    zs = [(ev.matrix_world @ v.co).z for v in ev.data.vertices]
    print(f"PENDUDUK {nama}: tinggi {max(zs):.3f} m, vertex badan "
          f"{len(badan.data.vertices)}, tulang {len(rig.data.bones)}")
    return badan, rig, bagian

def pasang_penduduk(nama, x, y, z0, scale=1.0, cam=None):
    """Append penduduk dari penduduk_realistis.blend ke scene aktif,
    posisikan di (x,y,z0), TRACK_TO kamera bila diberikan.
    Anak (scale<1 dari PENDUDUK lama 0,65) sudah proporsi anak dari
    macro, jadi skala rig hanya 0,95."""
    with bpy.data.libraries.load(PENDUDUK_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(nama + "_")]
    rig = None
    for ob in dst.objects:
        if ob and ob.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(ob)
        if ob and ob.type == "ARMATURE":
            rig = ob
    rig.location = (x, y, z0)
    s = 0.95 if scale < 1.0 else scale
    rig.scale = (s, s, s)
    if cam is not None:
        c = rig.constraints.new("TRACK_TO")
        c.target = cam
        c.track_axis = "TRACK_NEGATIVE_Y"
        c.up_axis = "UP_Z"
    bpy.context.view_layer.update()
    return rig
