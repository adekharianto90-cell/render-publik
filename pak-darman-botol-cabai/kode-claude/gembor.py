"""Gembor penyiram tanaman, kartun flat + outline hitam. Blender 4.5, tanpa aset eksternal.

Uji  : blender -b --factory-startup --python-exit-code 1 -P gembor.py -- --uji
Render: tambahkan  --render /path/hasil.png
Pakai: from gembor import buat_gembor ; root = buat_gembor("Gembor", (0, 0, 0), 1.0)
Ukuran pada skala 1: tinggi +- 34 cm. Corong menghadap +X.
"""
import math
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

R, T, H = 0.110, 0.010, 0.220          # radius, tebal dinding, tinggi badan
TEBAL_GARIS = 0.0028                   # outline (meter, ikut skala)
AMBANG_BLOOM = 1.5                     # permukaan <= 1.0, jadi tidak ikut bloom

HIJAU = (0.045, 0.42, 0.075, 1)
HIJAU_TUA = (0.012, 0.19, 0.035, 1)
AIR = (0.06, 0.45, 0.90, 1)
PUTIH_AIR = (0.65, 0.88, 1.0, 1)
GELAP = (0.004, 0.012, 0.006, 1)
TANAH = (0.42, 0.25, 0.13, 1)


# ---------------------------------------------------------------- material
def _mat_baru(nama):
    m = bpy.data.materials.get(nama)
    if m is None:
        m = bpy.data.materials.new(nama)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m


def _transparan(m):
    if hasattr(m, "surface_render_method"):      # 4.2+
        m.surface_render_method = "BLENDED"
    else:
        m.blend_method = "BLEND"
        m.shadow_method = "NONE"


def mat_toon(nama, warna, skala_noise=28.0, kuat_bump=0.25, alpha=1.0):
    """Cel shading: Noise -> Bump -> Diffuse -> Shader to RGB -> ramp, lalu AO."""
    m = _mat_baru(nama)
    n, l = m.node_tree.nodes, m.node_tree.links

    koord = n.new("ShaderNodeTexCoord")
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = skala_noise
    noise.inputs["Detail"].default_value = 3.0
    l.new(koord.outputs["Object"], noise.inputs["Vector"])

    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = kuat_bump
    bump.inputs["Distance"].default_value = 0.008
    l.new(noise.outputs["Fac"], bump.inputs["Height"])

    difus = n.new("ShaderNodeBsdfDiffuse")
    difus.inputs["Color"].default_value = (1, 1, 1, 1)
    l.new(bump.outputs["Normal"], difus.inputs["Normal"])
    ke_rgb = n.new("ShaderNodeShaderToRGB")
    l.new(difus.outputs[0], ke_rgb.inputs[0])

    ramp = n.new("ShaderNodeValToRGB")           # 2 tingkat: bayang / terang
    ramp.color_ramp.interpolation = "CONSTANT"
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.48, 0.48, 0.55, 1)
    el[1].position, el[1].color = 0.45, (1, 1, 1, 1)
    l.new(ke_rgb.outputs[0], ramp.inputs["Fac"])

    ao = n.new("ShaderNodeAmbientOcclusion")     # AO kontak antar bagian
    ao.inputs["Distance"].default_value = 0.035
    peta = n.new("ShaderNodeMapRange")
    peta.inputs["To Min"].default_value = 0.6
    l.new(ao.outputs["AO"], peta.inputs["Value"])

    def kali(a, b):
        mix = n.new("ShaderNodeVectorMath")
        mix.operation = "MULTIPLY"
        l.new(a, mix.inputs[0])
        l.new(b, mix.inputs[1])
        return mix.outputs[0]

    dasar = n.new("ShaderNodeRGB")
    dasar.outputs[0].default_value = warna
    hasil = kali(kali(dasar.outputs[0], ramp.outputs["Color"]), peta.outputs["Result"])

    # Emission dipakai sebagai keluaran "unlit" (<= 1.0), bukan sumber cahaya
    keluar = n.new("ShaderNodeEmission")
    l.new(hasil, keluar.inputs["Color"])
    permukaan = keluar.outputs[0]
    if alpha < 1.0:
        tembus = n.new("ShaderNodeBsdfTransparent")
        campur = n.new("ShaderNodeMixShader")
        campur.inputs["Fac"].default_value = alpha
        l.new(tembus.outputs[0], campur.inputs[1])
        l.new(permukaan, campur.inputs[2])
        permukaan = campur.outputs[0]
        _transparan(m)
    out = n.new("ShaderNodeOutputMaterial")
    l.new(permukaan, out.inputs["Surface"])
    return m


def mat_polos(nama, warna, kuat=1.0):
    m = _mat_baru(nama)
    n, l = m.node_tree.nodes, m.node_tree.links
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = warna
    em.inputs["Strength"].default_value = kuat
    out = n.new("ShaderNodeOutputMaterial")
    l.new(em.outputs[0], out.inputs["Surface"])
    return m


def mat_garis():
    m = mat_polos("GMB_garis", (0, 0, 0, 1))
    m.use_backface_culling = True
    if hasattr(m, "use_backface_culling_shadow"):
        m.use_backface_culling_shadow = True     # cangkang tak membuat bayangan
    elif hasattr(m, "shadow_method"):
        m.shadow_method = "NONE"
    return m


def mat_kontak():
    """Bayangan AO lembut di bawah badan (gradasi radial prosedural)."""
    m = _mat_baru("GMB_kontak")
    n, l = m.node_tree.nodes, m.node_tree.links
    koord = n.new("ShaderNodeTexCoord")
    jarak = n.new("ShaderNodeVectorMath")
    jarak.operation = "LENGTH"
    l.new(koord.outputs["Object"], jarak.inputs[0])
    peta = n.new("ShaderNodeMapRange")
    peta.interpolation_type = "SMOOTHSTEP"
    peta.inputs["From Min"].default_value = R * 0.85
    peta.inputs["From Max"].default_value = R * 1.45
    peta.inputs["To Min"].default_value = 0.6
    peta.inputs["To Max"].default_value = 0.0
    l.new(jarak.outputs["Value"], peta.inputs["Value"])
    tembus = n.new("ShaderNodeBsdfTransparent")
    hitam = n.new("ShaderNodeEmission")
    hitam.inputs["Color"].default_value = (0.02, 0.01, 0.005, 1)
    campur = n.new("ShaderNodeMixShader")
    l.new(peta.outputs["Result"], campur.inputs["Fac"])
    l.new(tembus.outputs[0], campur.inputs[1])
    l.new(hitam.outputs[0], campur.inputs[2])
    out = n.new("ShaderNodeOutputMaterial")
    l.new(campur.outputs[0], out.inputs["Surface"])
    _transparan(m)
    return m


# ---------------------------------------------------------------- geometri
def _objek(nama, bm, mat, koleksi, induk, garis=True, halus=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = halus
    for e in bm.edges:                           # tepi tajam tetap tegas
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(40):
            e.smooth = False
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nama, me)
    koleksi.objects.link(ob)
    ob.parent = induk
    me.materials.append(mat)
    if garis:
        me.materials.append(mat_garis())
        s = ob.modifiers.new("outline", "SOLIDIFY")
        s.thickness = TEBAL_GARIS
        s.offset = 1.0
        s.use_flip_normals = True
        s.use_rim = False
        s.use_even_offset = True
        s.material_offset = 1
    return ob


def bubut(profil, seg=48):
    """Putar profil [(r, z), ...] terhadap sumbu Z."""
    bm = bmesh.new()
    tertutup = profil[0] == profil[-1]           # profil cincin (torus)
    cincin = []
    for r, z in profil[:-1] if tertutup else profil:
        if r == 0:
            cincin.append([bm.verts.new((0, 0, z))])
        else:
            cincin.append([bm.verts.new((r * math.cos(a), r * math.sin(a), z))
                           for a in (2 * math.pi * i / seg for i in range(seg))])
    for a, b in zip(cincin, cincin[1:] + (cincin[:1] if tertutup else [])):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1:
                bm.faces.new((a[i], b[0], a[j]))
            else:
                bm.faces.new((a[i], b[i], b[j], a[j]))
    return bm


def halus_kurva(titik, bagi=10):
    """Catmull-Rom melewati semua titik kontrol."""
    p = [Vector(t) for t in titik]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    hasil = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(bagi):
            t = k / bagi
            hasil.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                + (3 * b - a - 3 * c + d) * t ** 3))
    hasil.append(p[-2])
    return hasil


def pipa(jalur, r_awal, r_akhir=None, sisi=20):
    r_akhir = r_awal if r_akhir is None else r_akhir
    bm = bmesh.new()
    cincin, normal, arah_lama = [], None, None
    for i, p in enumerate(jalur):
        arah = (jalur[min(i + 1, len(jalur) - 1)] - jalur[max(i - 1, 0)]).normalized()
        if normal is None:
            normal = arah.orthogonal().normalized()
        else:                                    # parallel transport, tak melintir
            normal = arah_lama.rotation_difference(arah) @ normal
        arah_lama = arah
        samping = arah.cross(normal).normalized()
        r = r_awal + (r_akhir - r_awal) * i / (len(jalur) - 1)
        cincin.append([bm.verts.new(p + (normal * math.cos(a) + samping * math.sin(a)) * r)
                       for a in (2 * math.pi * k / sisi for k in range(sisi))])
    for a, b in zip(cincin, cincin[1:]):
        for k in range(sisi):
            j = (k + 1) % sisi
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(cincin[0])
    bm.faces.new(cincin[-1])
    return bm


def tutup_setengah(r, z, tebal=0.009, x0=0.0, seg=32):
    """Penutup bentuk D di sisi depan; bagian belakang tetap terbuka."""
    a0 = math.acos(x0 / r)
    titik = [(r * math.cos(a), r * math.sin(a))
             for a in (-a0 + 2 * a0 * i / seg for i in range(seg + 1))]
    bm = bmesh.new()
    bawah = [bm.verts.new((x, y, z)) for x, y in titik]
    atas = [bm.verts.new((x, y, z + tebal)) for x, y in titik]
    bm.faces.new(bawah)
    bm.faces.new(atas)
    for i in range(len(titik)):
        j = (i + 1) % len(titik)
        bm.faces.new((bawah[i], bawah[j], atas[j], atas[i]))
    return bm


# ---------------------------------------------------------------- gembor
def _koleksi_bersih(nama):
    k = bpy.data.collections.get(nama)
    if k is None:
        k = bpy.data.collections.new(nama)
        bpy.context.scene.collection.children.link(k)
    for ob in list(k.objects):
        data = ob.data
        bpy.data.objects.remove(ob)
        if data is not None and data.users == 0:
            bpy.data.meshes.remove(data)
    return k


def _titik(nama, pos, sumbu_z, koleksi, induk):
    e = bpy.data.objects.new(nama, None)
    e.empty_display_type = "ARROWS"
    e.empty_display_size = 0.05
    e.location = pos
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = Vector(sumbu_z).normalized().to_track_quat("Z", "Y")
    e.show_in_front = True
    koleksi.objects.link(e)
    e.parent = induk
    return e


def buat_gembor(nama="Gembor", lokasi=(0, 0, 0), skala=1.0):
    """Buat satu gembor dan kembalikan root Empty. Nama sama = dibangun ulang.

    Anak penting:
      <nama>_pegang_atas     tengah genggaman gagang atas (Z = arah batang)
      <nama>_pegang_belakang tengah genggaman pegangan belakang (Z = arah batang)
      <nama>_ujung_siram     muka shower (Z = arah semburan)
    """
    kol = _koleksi_bersih(nama)
    root = bpy.data.objects.new(nama, None)
    kol.objects.link(root)
    root.location = lokasi
    root.scale = (skala,) * 3

    hijau = mat_toon("GMB_hijau", HIJAU)
    tua = mat_toon("GMB_hijau_tua", HIJAU_TUA, skala_noise=90, kuat_bump=0.5)
    air = mat_toon("GMB_air", AIR, skala_noise=18, kuat_bump=0.35, alpha=0.72)

    def buat(sufiks, bm, mat, **kw):
        return _objek(f"{nama}_{sufiks}", bm, mat, kol, root, **kw)

    # badan berongga dengan bibir atas
    ri = R - T
    buat("badan", bubut([(0, 0), (R - 0.012, 0), (R, 0.012), (R, H - 0.008),
                         (R + 0.006, H - 0.004), (R + 0.006, H + 0.008),
                         (R, H + 0.012), (ri, H + 0.012), (ri, T), (0, T)]), hijau)
    buat("sabuk", bubut([(R - 0.002, 0.030), (R + 0.004, 0.033), (R + 0.004, 0.047),
                         (R - 0.002, 0.050), (R - 0.002, 0.030)]), tua)
    buat("tutup", tutup_setengah(R - 0.004, H + 0.001, x0=0.032), tua, halus=False)

    # air di dalam badan, terlihat dari lubang belakang
    za = H * 0.90
    buat("air", bubut([(0, T + 0.002), (ri - 0.002, T + 0.002),
                       (ri - 0.002, za), (0, za)]), air, garis=False)
    kilau = [Vector((0.066 * math.cos(a), 0.066 * math.sin(a), za + 0.002))
             for a in (math.radians(125 + i * 4) for i in range(16))]
    buat("kilau_air", pipa(kilau, 0.0032, sisi=8),
         mat_polos("GMB_kilau", PUTIH_AIR), garis=False)

    # corong miring, penopang, dan kepala shower
    jalur = halus_kurva([(R - 0.012, 0, 0.055), (0.165, 0, 0.110), (0.265, 0, 0.220)])
    buat("corong", pipa(jalur, 0.029, 0.017), hijau)
    buat("penopang", pipa([Vector((R - 0.004, 0, 0.180)), Vector((0.205, 0, 0.165))],
                          0.007), tua)
    ujung = jalur[-1]
    arah = (jalur[-1] - jalur[-2]).normalized()
    putar = arah.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mat4 = Matrix.Translation(ujung - arah * 0.008) @ putar
    kepala = bubut([(0, 0), (0.019, 0), (0.050, 0.040), (0.053, 0.044),
                    (0.053, 0.056), (0.048, 0.058), (0, 0.062)])
    bmesh.ops.transform(kepala, matrix=mat4, verts=kepala.verts)
    buat("shower", kepala, hijau)

    lubang = mat_polos("GMB_lubang", GELAP)
    bm = bmesh.new()
    for r_cincin, jumlah in ((0.0, 1), (0.017, 6), (0.034, 12)):
        for i in range(jumlah):
            a = 2 * math.pi * i / jumlah
            # ikuti muka kepala yang sedikit cembung (0.058 -> 0.062)
            z = 0.062 - 0.004 * (r_cincin / 0.048) + 0.0004
            bmesh.ops.create_circle(
                bm, cap_ends=True, radius=0.0052, segments=12,
                matrix=mat4 @ Matrix.Translation((r_cincin * math.cos(a),
                                                  r_cincin * math.sin(a), z)))
    me = bpy.data.meshes.new(f"{nama}_lubang")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(lubang)
    ob = bpy.data.objects.new(me.name, me)
    kol.objects.link(ob)
    ob.parent = root

    # gagang atas melengkung
    atas = halus_kurva([(0.062, 0, H + 0.006), (0.052, 0, H + 0.075), (-0.015, 0, H + 0.112),
                        (-0.082, 0, H + 0.078), (-0.101, 0, H + 0.006)])
    buat("gagang_atas", pipa(atas, 0.0125), hijau)
    buat("grip_atas", pipa(atas[14:27], 0.0155), tua)

    # pegangan belakang
    blk = halus_kurva([(-R + 0.004, 0, 0.190), (-0.165, 0, 0.190), (-0.190, 0, 0.130),
                       (-0.170, 0, 0.058), (-R + 0.004, 0, 0.042)])
    buat("pegangan_belakang", pipa(blk, 0.0135), hijau)
    buat("grip_belakang", pipa(blk[13:28], 0.0170), tua)

    pa = _titik(f"{nama}_pegang_atas", atas[20], atas[21] - atas[19], kol, root)
    pb = _titik(f"{nama}_pegang_belakang", blk[20], blk[19] - blk[21], kol, root)
    us = _titik(f"{nama}_ujung_siram", mat4 @ Vector((0, 0, 0.064)), arah, kol, root)
    root["pegang_atas"], root["pegang_belakang"], root["ujung_siram"] = pa.name, pb.name, us.name

    # AO kontak di lantai
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=R * 1.5, segments=48)
    kontak = _objek(f"{nama}_ao_kontak", bm, mat_kontak(), kol, root, garis=False)
    kontak.location.z = 0.0008
    kontak.visible_shadow = False
    return root


# ---------------------------------------------------------------- adegan
def setup_adegan():
    sc = bpy.context.scene
    for mesin in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):   # Shader to RGB = EEVEE
        try:
            sc.render.engine = mesin
            break
        except TypeError:
            pass
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1080

    kol = _koleksi_bersih("GMB_adegan")

    dunia = sc.world or bpy.data.worlds.new("GMB_dunia")
    sc.world = dunia
    dunia.use_nodes = True
    bg = dunia.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.52, 0.75, 0.90, 1)
    bg.inputs["Strength"].default_value = 0.30

    lampu = bpy.data.lights.new("GMB_matahari", "SUN")
    lampu.energy, lampu.angle, lampu.use_shadow = 3.0, math.radians(2), True
    if hasattr(lampu, "use_contact_shadow"):
        lampu.use_contact_shadow = True
    sun = bpy.data.objects.new(lampu.name, lampu)
    sun.rotation_euler = (math.radians(42), math.radians(-40), 0)
    kol.objects.link(sun)

    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3.0)
    _objek("GMB_lantai", bm, mat_toon("GMB_tanah", TANAH, skala_noise=35, kuat_bump=0.6),
           kol, None, garis=False, halus=False)

    # satu-satunya sumber cahaya terlihat (satu-satunya yang ber-bloom)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.022)
    bola = _objek("GMB_lampu_bola", bm, mat_polos("GMB_cahaya", (1.0, 0.72, 0.25, 1), 6.0),
                  kol, None, garis=False)
    bola.location = (-0.17, 0.10, 0.45)

    kam = bpy.data.cameras.new("GMB_kamera")
    kam.lens = 70
    cam = bpy.data.objects.new(kam.name, kam)
    cam.location = (0.72, -0.90, 1.02)
    cam.rotation_euler = (Vector((0.04, 0, 0.17)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    kol.objects.link(cam)
    sc.camera = cam
    atur_bloom(sc)


def atur_bloom(sc):
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl = nt.nodes.new("CompositorNodeRLayers")
    glare = nt.nodes.new("CompositorNodeGlare")
    try:
        glare.glare_type = "BLOOM"
    except TypeError:
        glare.glare_type = "FOG_GLOW"
    if "Threshold" in glare.inputs:              # 4.4+
        glare.inputs["Threshold"].default_value = AMBANG_BLOOM
    else:
        glare.threshold = AMBANG_BLOOM
    out = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], glare.inputs["Image"])
    nt.links.new(glare.outputs["Image"], out.inputs["Image"])


# ---------------------------------------------------------------- uji
def uji():
    a = buat_gembor("Gembor", (0, 0, 0), 1.0)
    b = buat_gembor("GemborKecil", (0.5, 0.3, 0), 0.6)
    bpy.context.view_layer.update()
    for root in (a, b):
        for kunci in ("pegang_atas", "pegang_belakang", "ujung_siram"):
            assert bpy.data.objects[root[kunci]].parent == root, kunci
        dg = bpy.context.evaluated_depsgraph_get()
        rendah = min((o.matrix_world @ v.co).z
                     for o in root.children if o.type == "MESH"
                     for v in o.evaluated_get(dg).data.vertices)
        assert rendah > -0.006 * root.scale.x, f"menembus lantai: {rendah}"
    for o in bpy.data.collections["Gembor"].objects:
        if o.type == "MESH" and not o.name.endswith(("_lubang", "_ao_kontak")):
            bm = bmesh.new()
            bm.from_mesh(o.data)
            assert all(e.is_manifold for e in bm.edges), f"mesh bocor: {o.name}"
            bm.free()
    jumlah = len(bpy.data.objects)
    buat_gembor("Gembor", (0, 0, 0), 1.0)
    assert len(bpy.data.objects) == jumlah, "tidak idempoten"
    setup_adegan()
    assert bpy.context.scene.view_settings.view_transform == "Standard"
    assert not any(i.source == "FILE" for i in bpy.data.images), "ada aset eksternal"
    print("UJI LULUS:", jumlah, "objek gembor, Blender", bpy.app.version_string)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for ob in list(bpy.data.objects):            # kosongkan file startup
        bpy.data.objects.remove(ob)
    if "--uji" in argv:
        uji()
        bpy.data.collections["GemborKecil"].hide_render = True
    else:
        buat_gembor("Gembor")
        setup_adegan()
    if "--render" in argv:
        bpy.context.scene.render.filepath = argv[argv.index("--render") + 1]
        bpy.ops.render.render(write_still=True)
