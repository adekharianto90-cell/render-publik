# -*- coding: utf-8 -*-
"""
Kartu hitam member warteg (prop chibi) - Blender 4.5, Eevee, prosedural.

Pakai di scene lain:
    import kartu_hitam_member_warteg_chibi as khm
    root = khm.buat_kartu_hitam_member(lokasi=(0, 0, 0.8), rotasi=(0, 0, 0), skala=1.0)
    khm.pasang_di_tangan(root, titik=(0.2, -0.1, 0.6), rotasi=(1.45, 0, 0))

Still contoh:
    blender -b --factory-startup -P kartu_hitam_member_warteg_chibi.py -- --still kartu.png

Konvensi:
    Kartu rebah di bidang XY, muka +Z, lebar 0,086 (X), tinggi 0,054 (Y).
    Origin root = tengah kartu, sisi bawah (punggung) berada di z = 0.
    "KHM_Grip" = tengah tepi bawah (-Y). Ibu jari di muka (+Z), jari lain di
    belakang (-Z). Jepit paling dalam ZONA_PEGANG agar stempel tidak tertutup.
"""

import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

# ---------------------------------------------------------------- ukuran (meter)
LEBAR = 0.086
TINGGI = 0.054
TEBAL = 0.001
RADIUS = 0.0034
LAPIS = 0.00004          # tebal cetakan/decal
ZONA_PEGANG = 0.006      # kedalaman aman jari dari tepi bawah

Z_BAWAH = LAPIS          # punggung badan kartu (strip belakang di bawahnya)
Z_MUKA = Z_BAWAH + TEBAL


# ---------------------------------------------------------------- material
def _mat(nama, warna, metal=0.0, rough=0.4, emisi=0.0, coat=0.0):
    m = bpy.data.materials.get(nama)
    if m:
        return m
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*warna, 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.05
    if emisi:
        b.inputs["Emission Color"].default_value = (*warna, 1.0)
        b.inputs["Emission Strength"].default_value = emisi
    m.diffuse_color = (*warna, 1.0)
    return m


def _mat_hitam():
    """Hitam glossy dengan kilau diagonal keemasan yang sangat tipis."""
    nama = "KHM_HitamGlossy"
    m = bpy.data.materials.get(nama)
    if m:
        return m
    m = _mat(nama, (0.004, 0.004, 0.005), metal=0.25, rough=0.16, coat=0.3)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0.3
    koord = nt.nodes.new("ShaderNodeTexCoord")
    peta = nt.nodes.new("ShaderNodeVectorMath")
    peta.operation = "DOT_PRODUCT"
    peta.inputs[1].default_value = (8.0, 6.0, 0.0)
    tambah = nt.nodes.new("ShaderNodeMath")
    tambah.operation = "ADD"
    tambah.inputs[1].default_value = 0.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    hitam = (0.003, 0.003, 0.004, 1)
    cr.elements[0].position, cr.elements[0].color = 0.0, hitam
    cr.elements[1].position, cr.elements[1].color = 1.0, hitam
    for pos, warna in ((0.55, hitam), (0.68, (0.030, 0.022, 0.010, 1)),
                       (0.74, hitam), (0.79, (0.014, 0.011, 0.006, 1)),
                       (0.83, hitam)):
        cr.elements.new(pos).color = warna
    nt.links.new(koord.outputs["Object"], peta.inputs[0])
    nt.links.new(peta.outputs["Value"], tambah.inputs[0])
    nt.links.new(tambah.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def _palet():
    return {
        "hitam": _mat_hitam(),
        "emas": _mat("KHM_Emas", (0.83, 0.52, 0.10), metal=0.65, rough=0.28, emisi=0.12),
        "krem": _mat("KHM_Krem", (0.90, 0.83, 0.64), rough=0.35, emisi=0.15),
        "oranye": _mat("KHM_Oranye", (0.90, 0.22, 0.01), rough=0.35, emisi=0.15),
        "putih": _mat("KHM_AyamPutih", (0.90, 0.88, 0.80), rough=0.45, emisi=0.12),
        "sayap": _mat("KHM_AyamSayap", (0.72, 0.55, 0.28), rough=0.45, emisi=0.08),
        "merah": _mat("KHM_AyamMerah", (0.75, 0.025, 0.015), rough=0.4, emisi=0.15),
        "gelap": _mat("KHM_Gelap", (0.008, 0.006, 0.004), rough=0.5),
        "strip": _mat("KHM_Strip", (0.22, 0.17, 0.08), metal=0.6, rough=0.3),
    }


# ---------------------------------------------------------------- geometri
def _kotak_bulat(w, h, r, seg=10):
    """Titik 2D persegi sudut membulat, berlawanan jarum jam."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _elips(cx, cy, rx, ry, n=32, putar=0.0):
    c, s = math.cos(putar), math.sin(putar)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        x, y = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return pts


def _objek(nama, verts, faces, mats, induk, idx=None, bayangan=False):
    me = bpy.data.meshes.new(nama)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    if idx:
        me.polygons.foreach_set("material_index", idx)
    me.update()
    ob = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(ob)
    ob.parent = induk
    ob.visible_shadow = bayangan   # decal setipis ini tak perlu bayangan
    return ob


def _decal(nama, bentuk, induk, z0=Z_MUKA, tebal=LAPIS):
    """
    Satu mesh datar dari beberapa poligon berwarna. bentuk = [(titik2d, mat)];
    urutan belakang menimpa urutan depan. Tumpang tindih dipotong dengan CDT,
    jadi tidak ada bidang yang saling menembus / z-fighting.
    """
    coords, faces_in = [], []
    for pts, _ in bentuk:
        n0 = len(coords)
        coords.extend(Vector(p) for p in pts)
        faces_in.append(list(range(n0, len(coords))))
    v2, _, tris, _, _, asal = delaunay_2d_cdt(coords, [], faces_in, 1, 1e-8)

    mats = []
    for _, m in bentuk:
        if m not in mats:
            mats.append(m)

    n = len(v2)
    verts = [(p.x, p.y, z0 + tebal) for p in v2] + [(p.x, p.y, z0) for p in v2]
    faces, idx, tepi = [], [], {}
    for tri, src in zip(tris, asal):
        mi = mats.index(bentuk[max(src)][1])
        tri = list(tri)
        a, b, c = (v2[i] for i in tri)
        if (b - a).cross(c - a) < 0:
            tri.reverse()
        faces.append(tri)
        idx.append(mi)
        for i in range(3):
            e = (tri[i], tri[(i + 1) % 3])
            tepi[e] = mi
    for (a, b), mi in tepi.items():
        if (b, a) not in tepi:          # tepi luar -> dinding samping
            faces.append([a, a + n, b + n, b])
            idx.append(mi)
    return _objek(nama, verts, faces, mats, induk, idx)


def _badan(induk, pal):
    """Lempeng kartu dengan chamfer tipis; pinggirannya emas."""
    c = 0.00018
    profil = [(c, Z_BAWAH), (0.0, Z_BAWAH + c), (0.0, Z_MUKA - c), (c, Z_MUKA)]
    verts, n = [], 0
    for inset, z in profil:
        ring = _kotak_bulat(LEBAR - 2 * inset, TINGGI - 2 * inset, RADIUS - inset)
        n = len(ring)
        verts.extend((x, y, z) for x, y in ring)
    faces, idx = [list(range(n - 1, -1, -1))], [0]
    for k in range(len(profil) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append([k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i])
            idx.append(1)
    faces.append(list(range(3 * n, 4 * n)))
    idx.append(0)
    return _objek("KHM_Badan", verts, faces, [pal["hitam"], pal["emas"]],
                  induk, idx, bayangan=True)


def _bingkai(induk, mat):
    """Garis emas tipis di sekeliling muka kartu."""
    masuk, tebal_garis = 0.0016, 0.00045
    luar = _kotak_bulat(LEBAR - 2 * masuk, TINGGI - 2 * masuk, RADIUS - masuk)
    d = masuk + tebal_garis
    dalam = _kotak_bulat(LEBAR - 2 * d, TINGGI - 2 * d, RADIUS - d)
    n = len(luar)
    z0, z1 = Z_MUKA, Z_MUKA + LAPIS
    verts = ([(x, y, z1) for x, y in luar] + [(x, y, z1) for x, y in dalam] +
             [(x, y, z0) for x, y in luar] + [(x, y, z0) for x, y in dalam])
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.append([i, j, n + j, n + i])
        faces.append([2 * n + i, 2 * n + j, j, i])
        faces.append([n + i, n + j, 3 * n + j, 3 * n + i])
    return _objek("KHM_Bingkai", verts, faces, [mat], induk)


def _teks(nama, isi, pusat, lebar_maks, tinggi_maks, mat, induk):
    """Teks font bawaan Blender -> mesh, diskalakan agar pasti muat di kotaknya."""
    cu = bpy.data.curves.new(nama + "_kurva", "FONT")
    cu.body = isi
    cu.size = 0.01
    cu.space_character = 1.04
    cu.extrude = 0.001
    cu.resolution_u = 6
    tmp = bpy.data.objects.new(nama + "_tmp", cu)
    bpy.context.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)

    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    s = min(lebar_maks / (max(xs) - min(xs)), tinggi_maks / (max(ys) - min(ys)))
    mx, my = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices:
        v.co = ((v.co.x - mx) * s + pusat[0], (v.co.y - my) * s + pusat[1],
                Z_MUKA + LAPIS if v.co.z > 0 else Z_MUKA)
    me.name = nama
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.material_index = 0
        p.use_smooth = False
    me.update()
    ob = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(ob)
    ob.parent = induk
    ob.visible_shadow = False
    return ob


def _ayam(cx, cy, induk, pal):
    """Ayam kecil menghadap kanan. Koordinat dalam milimeter, relatif pusat."""
    def mm(pts):
        return [(cx + x / 1000, cy + y / 1000) for x, y in pts]

    def el(x, y, rx, ry, putar=0.0, n=32):
        return mm(_elips(x, y, rx, ry, n, math.radians(putar)))

    kaki = pal["oranye"]
    bentuk = [
        # ekor
        (mm([(-4, -1), (-10.0, 6.0), (-6.5, 4.6), (-7.2, 8.0), (-2.5, 2.5)]), pal["emas"]),
        # kaki
        (mm([(-3.2, -5), (-2.2, -5), (-2.2, -8.2), (-0.6, -8.2), (-0.6, -9.1),
             (-3.2, -9.1)]), kaki),
        (mm([(0.8, -5), (1.8, -5), (1.8, -8.2), (3.4, -8.2), (3.4, -9.1),
             (0.8, -9.1)]), kaki),
        # jengger
        (el(2.2, 7.4, 1.3, 1.5), pal["merah"]),
        (el(3.9, 8.0, 1.3, 1.6), pal["merah"]),
        (el(5.5, 7.1, 1.2, 1.4), pal["merah"]),
        # paruh, pial
        (mm([(6.5, 4.8), (10.2, 3.2), (6.5, 1.8)]), kaki),
        (el(6.5, 0.8, 1.0, 1.5), pal["merah"]),
        # badan dan kepala
        (el(-0.8, -1.8, 6.8, 4.9), pal["putih"]),
        (el(3.6, 3.2, 3.6, 3.8), pal["putih"]),
        # sayap, mata
        (el(-1.9, -1.7, 3.7, 2.4, -15), pal["sayap"]),
        (el(4.8, 4.0, 0.75, 0.85, n=16), pal["gelap"]),
    ]
    return _decal("KHM_Ayam", bentuk, induk)


# ---------------------------------------------------------------- fungsi utama
def buat_kartu_hitam_member(lokasi=(0, 0, 0), rotasi=(0, 0, 0), skala=1.0):
    """Bangun kartu; kembalikan empty root. rotasi dalam radian (XYZ)."""
    pal = _palet()
    root = bpy.data.objects.new("KHM_Root", None)
    bpy.context.collection.objects.link(root)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.02

    _badan(root, pal)
    _bingkai(root, pal["emas"])

    # --- muka
    _teks("KHM_Judul", "MEMBER WARTEG", (0.0, 0.0182), 0.072, 0.0072,
          pal["emas"], root)
    _decal("KHM_Garis", [(_kotak_bulat(0.072, 0.0006, 0.00028, 4), pal["emas"])],
           root).location.y = 0.0119
    _teks("KHM_Nama", "QENNAN", (0.012, 0.0041), 0.042, 0.0085, pal["krem"], root)
    _ayam(-0.0258, -0.0042, root, pal)

    # --- 9 stempel: 5 atas, 4 bawah
    jarak, r = 0.0087, 0.0035
    nomor = 0
    for jumlah, y in ((5, -0.0078), (4, -0.0167)):
        for i in range(jumlah):
            nomor += 1
            x = 0.012 + (i - (jumlah - 1) / 2) * jarak
            bintang = []
            for k in range(10):
                a = math.pi / 2 + k * math.pi / 5
                rr = r * (0.55 if k % 2 == 0 else 0.25)
                bintang.append((x + rr * math.cos(a), y + rr * math.sin(a)))
            _decal(f"KHM_Stempel_{nomor}", [
                (_elips(x, y, r, r), pal["emas"]),
                (_elips(x, y, r * 0.77, r * 0.77), pal["oranye"]),
                (bintang, pal["krem"]),
            ], root)

    # --- punggung: satu strip tipis
    _decal("KHM_StripBelakang",
           [(_kotak_bulat(0.078, 0.0022, 0.0008, 4), pal["strip"])],
           root, z0=0.0, tebal=LAPIS).location.y = 0.0135

    # --- titik pegang
    grip = bpy.data.objects.new("KHM_Grip", None)
    bpy.context.collection.objects.link(grip)
    grip.empty_display_type = "ARROWS"
    grip.empty_display_size = 0.012
    grip.parent = root
    grip.location = (0.0, -TINGGI / 2, Z_BAWAH + TEBAL / 2)
    grip["zona_pegang_m"] = ZONA_PEGANG
    grip["tebal_kartu_m"] = TEBAL

    root.location = lokasi
    root.rotation_euler = Euler(rotasi, "XYZ")
    root.scale = (skala,) * 3
    return root


def ambil_grip(root):
    return next(c for c in root.children if c.name.startswith("KHM_Grip"))


def pasang_di_tangan(root, titik, rotasi=(0, 0, 0)):
    """Geser root sehingga grip tepat di 'titik' (koordinat induk root)."""
    lokal = ambil_grip(root).location
    rot = Euler(rotasi, "XYZ")
    offset = rot.to_matrix() @ Matrix.Diagonal(root.scale) @ lokal
    root.rotation_euler = rot
    root.location = Vector(titik) - offset
    return root


def periksa(root):
    """Pastikan semua elemen muka ada di dalam kartu dan tidak saling timpa."""
    kotak = {}
    for ob in root.children:
        if ob.type != "MESH" or ob.name.startswith(("KHM_Badan", "KHM_Bingkai",
                                                    "KHM_StripBelakang")):
            continue
        p = [Vector(v.co) + ob.location for v in ob.data.vertices]
        kotak[ob.name] = (min(v.x for v in p), max(v.x for v in p),
                          min(v.y for v in p), max(v.y for v in p))
    for nama, (x0, x1, y0, y1) in kotak.items():
        assert x0 > -LEBAR / 2 + 0.0025 and x1 < LEBAR / 2 - 0.0025, nama + " lari (X)"
        assert y0 > -TINGGI / 2 + 0.0025 and y1 < TINGGI / 2 - 0.0025, nama + " lari (Y)"
    daftar = list(kotak.items())
    for i, (na, a) in enumerate(daftar):
        for nb, b in daftar[i + 1:]:
            assert not (a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]), \
                f"{na} menimpa {nb}"
    print(f"[KHM] OK: {len(kotak)} elemen muka di dalam kartu, tidak saling timpa.")


# ---------------------------------------------------------------- still contoh
def _arahkan(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def _adegan_still(path):
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    sc = bpy.context.scene

    root = buat_kartu_hitam_member(rotasi=(0, 0, math.radians(-7)))
    periksa(root)

    # meja: permukaan atas tepat di z = 0
    w, d, t = 0.6, 0.9, 0.03
    v = [(x, y, z) for z in (-t, 0.0) for y in (-d / 2, d / 2) for x in (-w / 2, w / 2)]
    f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3),
         (0, 4, 6, 2), (1, 3, 7, 5)]
    kayu = _mat("KHM_Meja", (0.42, 0.20, 0.075), rough=0.6)
    _objek("KHM_Meja", v, f, [kayu], None, bayangan=True)

    cam_data = bpy.data.cameras.new("KHM_Kamera")
    cam_data.lens = 85
    cam_data.clip_start = 0.02
    cam_data.clip_end = 10
    cam = bpy.data.objects.new("KHM_Kamera", cam_data)
    sc.collection.objects.link(cam)
    jarak, elev = 0.40, math.radians(64)
    cam.location = (0.0, -jarak * math.cos(elev), jarak * math.sin(elev))
    _arahkan(cam, (0, 0, 0))
    sc.camera = cam

    world = bpy.data.worlds.new("KHM_Langit")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.75, 0.83, 1.0, 1)
    bg.inputs["Strength"].default_value = 0.55

    sun_data = bpy.data.lights.new("KHM_Matahari", "SUN")
    sun_data.energy = 2.8
    sun_data.color = (1.0, 0.95, 0.86)
    sun_data.angle = math.radians(6)
    sun_data.shadow_maximum_resolution = 0.0001
    sun = bpy.data.objects.new("KHM_Matahari", sun_data)
    sc.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(30), math.radians(-35), 0)

    area_data = bpy.data.lights.new("KHM_Kilau", "AREA")
    area_data.energy = 0.25
    area_data.size = 0.10
    area = bpy.data.objects.new("KHM_Kilau", area_data)
    sc.collection.objects.link(area)
    area.location = (0.16, 0.20, 0.30)
    _arahkan(area, (0, 0, 0))

    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 64
    sc.eevee.use_shadows = True
    sc.render.resolution_x = 720
    sc.render.resolution_y = 1280
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    print("[KHM] still tersimpan:", sc.render.filepath)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--still" in argv:
        i = argv.index("--still")
        _adegan_still(argv[i + 1] if i + 1 < len(argv) else "kartu.png")
    else:
        periksa(buat_kartu_hitam_member())


if __name__ == "__main__":
    main()
