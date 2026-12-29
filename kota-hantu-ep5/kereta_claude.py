"""
KERETA PENUMPANG INDONESIA 90-an (lokomotif diesel + 2 gerbong) untuk Blender 4.5 (bpy)
Satu aset, semua objek berawalan KRT_. Tanpa tekstur / aset eksternal.

Sumbu  : maju = +X, lebar rel = sumbu Y, atas = +Z
Origin : tengah rangkaian, z=0 = permukaan kepala rel
Rel    : lebar sepur 1,435 m (sisi dalam kepala rel di Y = +/-0,7175)

Pemakaian:
    Jalankan di Text Editor (Run Script), lalu:
    gerakkan(12.0, frame=120)        # posisi 12 m dari titik awal (nilai absolut)
    buka_pintu_gerbong(1.0)          # 0 = tertutup, 1 = terbuka penuh
    nyalakan_lampu(malam=True)

Untuk menempatkan kereta di stasiun, pindahkan/putar KRT_Root saja,
dengan Z = tinggi permukaan kepala rel.
"""
import bpy
import bmesh
import math
from mathutils import Vector

AWALAN = "KRT_"
TEBAL_OUTLINE = 0.012
R_LOKO, R_GERBONG = 0.46, 0.40      # jari-jari tapak roda
X_LOKO, X_GERBONG = 16.7, (1.5, -15.2)
GESER_PINTU = 1.0

# ------------------------------------------------------------ material
def _linear(c):
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mat(nama, rgb, kasar=0.65, logam=0.0, pancar=None, kuat=0.0):
    m = bpy.data.materials.get(AWALAN + nama) or bpy.data.materials.new(AWALAN + nama)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*_linear(rgb), 1)
    b.inputs["Roughness"].default_value = kasar
    b.inputs["Metallic"].default_value = logam
    b.inputs["Specular IOR Level"].default_value = 0.25
    b.inputs["Emission Color"].default_value = (*_linear(pancar or rgb), 1)
    b.inputs["Emission Strength"].default_value = kuat
    m.diffuse_color = (*rgb, 1)
    return m


def mat_outline():
    """Hull terbalik: hanya sisi jauh yang hitam, dan hanya terlihat oleh sinar kamera."""
    m = bpy.data.materials.get(AWALAN + "Outline") or bpy.data.materials.new(AWALAN + "Outline")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    keluar = N("ShaderNodeOutputMaterial")
    campur = N("ShaderNodeMixShader")
    hitam = N("ShaderNodeEmission")
    hitam.inputs["Color"].default_value = (0, 0, 0, 1)
    tembus = N("ShaderNodeBsdfTransparent")
    geo, lp = N("ShaderNodeNewGeometry"), N("ShaderNodeLightPath")
    bukan_kamera = N("ShaderNodeMath")
    bukan_kamera.operation = "SUBTRACT"
    bukan_kamera.inputs[0].default_value = 1.0
    L(lp.outputs["Is Camera Ray"], bukan_kamera.inputs[1])
    atau = N("ShaderNodeMath")
    atau.operation = "MAXIMUM"
    L(geo.outputs["Backfacing"], atau.inputs[0])
    L(bukan_kamera.outputs[0], atau.inputs[1])
    L(atau.outputs[0], campur.inputs["Fac"])
    L(hitam.outputs[0], campur.inputs[1])
    L(tembus.outputs[0], campur.inputs[2])
    L(campur.outputs[0], keluar.inputs["Surface"])
    m.use_backface_culling = True   # untuk EEVEE / viewport
    return m


def buat_material():
    return dict(
        hijau=mat("Hijau", (0.04, 0.40, 0.22)),
        hijau_tua=mat("HijauTua", (0.02, 0.22, 0.13)),
        kuning=mat("Kuning", (0.98, 0.76, 0.05)),
        krem=mat("Krem", (0.93, 0.86, 0.62)),
        atap=mat("Atap", (0.45, 0.47, 0.48), 0.8),
        hitam=mat("Hitam", (0.06, 0.06, 0.07)),
        rangka=mat("Rangka", (0.14, 0.14, 0.15)),
        baja=mat("Baja", (0.50, 0.50, 0.52), 0.4, 0.6),
        merah=mat("Merah", (0.75, 0.05, 0.04)),
        putih=mat("Putih", (0.95, 0.93, 0.85)),
        jendela=mat("JendelaGerbong", (0.10, 0.16, 0.20), 0.2, pancar=(1.0, 0.72, 0.32)),
        kabin=mat("JendelaKabin", (0.10, 0.16, 0.20), 0.2, pancar=(0.55, 0.75, 0.55)),
        lensa=mat("LensaUtama", (0.80, 0.80, 0.75), 0.2, pancar=(1.0, 0.92, 0.70)),
        ekor=mat("LampuEkor", (0.45, 0.03, 0.02), 0.3, pancar=(1.0, 0.05, 0.02)),
    )


# ------------------------------------------------------------ pembuat mesh
KOLEKSI = None


def _objek(nama, me, induk, loc=(0, 0, 0)):
    o = bpy.data.objects.new(AWALAN + nama, me)
    KOLEKSI.objects.link(o)
    o.parent = induk
    o.location = loc
    return o


def _outline(o):
    """Salinan mesh yang digembungkan dan normalnya dibalik, sebagai anak objek."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    geser = [v.normal * TEBAL_OUTLINE * min(v.calc_shell_factor(), 2.0) for v in bm.verts]
    for v, g in zip(bm.verts, geser):
        v.co += g
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(o.name + "_OL")
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(mat_outline())
    for p in me.polygons:
        p.material_index = 0
    ol = _objek(o.name[len(AWALAN):] + "_OL", me, o)
    ol.visible_diffuse = ol.visible_glossy = ol.visible_transmission = False
    ol.visible_shadow = ol.visible_volume_scatter = False
    ol.hide_select = True


def jadi(nama, bm, mats, induk, loc=(0, 0, 0), outline=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(AWALAN + nama)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = _objek(nama, me, induk, loc)
    if outline:
        _outline(o)
    return o


def _isi_balok(bm, x0, x1, y0, y1, z0, z1, idx=0):
    v = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([v[i] for i in f]).material_index = idx


def balok(nama, x, y, z, m, induk, outline=True):
    """x, y, z berupa pasangan (min, maks) dalam koordinat induk."""
    bm = bmesh.new()
    _isi_balok(bm, min(x), max(x), min(y), max(y), min(z), max(z))
    return jadi(nama, bm, [m], induk, outline=outline)


def _isi_silinder(bm, pusat, r, panjang, sumbu="Z", sisi=20, idx=0):
    a, b = [], []
    for i in range(sisi):
        t = math.tau * i / sisi
        u, w = r * math.cos(t), r * math.sin(t)
        for ring, h in ((a, -panjang / 2), (b, panjang / 2)):
            p = {"X": (h, u, w), "Y": (u, h, w), "Z": (u, w, h)}[sumbu]
            ring.append(bm.verts.new(Vector(pusat) + Vector(p)))
    for i in range(sisi):
        j = (i + 1) % sisi
        bm.faces.new((a[i], a[j], b[j], b[i])).material_index = idx
    bm.faces.new(a).material_index = idx
    bm.faces.new(b).material_index = idx


def silinder(nama, pusat, r, panjang, sumbu, m, induk, outline=True):
    bm = bmesh.new()
    _isi_silinder(bm, pusat, r, panjang, sumbu)
    return jadi(nama, bm, [m], induk, outline=outline)


def prisma(nama, x0, x1, profil, m, induk):
    """Profil (y, z) diekstrusi sepanjang X: atap dan kap melengkung."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in profil]
    b = [bm.verts.new((x1, y, z)) for y, z in profil]
    n = len(profil)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(a)
    bm.faces.new(b)
    return jadi(nama, bm, [m], induk)


def dinding(nama, xb, zb, y0, y1, lubang, mats, pilih_mat, induk):
    """Dinding tebal (bidang XZ) dengan lubang jendela/pintu, sebagai satu mesh rapat."""
    xs = sorted(set(round(v, 4) for v in list(xb) + [h[i] for h in lubang for i in (0, 1)]))
    zs = sorted(set(round(v, 4) for v in list(zb) + [h[i] for h in lubang for i in (2, 3)]))

    def padat(i, k):
        if not (0 <= i < len(xs) - 1 and 0 <= k < len(zs) - 1):
            return False
        cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[k] + zs[k + 1]) / 2
        return not any(a < cx < b and c < cz < d for a, b, c, d in lubang)

    bm = bmesh.new()
    cache = {}

    def V(x, y, z):
        if (x, y, z) not in cache:
            cache[(x, y, z)] = bm.verts.new((x, y, z))
        return cache[(x, y, z)]

    for i in range(len(xs) - 1):
        for k in range(len(zs) - 1):
            if not padat(i, k):
                continue
            a, b, c, d = xs[i], xs[i + 1], zs[k], zs[k + 1]
            muka = [[(a, y0, c), (b, y0, c), (b, y0, d), (a, y0, d)],
                    [(a, y1, d), (b, y1, d), (b, y1, c), (a, y1, c)]]
            if not padat(i - 1, k):
                muka.append([(a, y0, c), (a, y0, d), (a, y1, d), (a, y1, c)])
            if not padat(i + 1, k):
                muka.append([(b, y0, c), (b, y1, c), (b, y1, d), (b, y0, d)])
            if not padat(i, k - 1):
                muka.append([(a, y0, c), (a, y1, c), (b, y1, c), (b, y0, c)])
            if not padat(i, k + 1):
                muka.append([(a, y0, d), (b, y0, d), (b, y1, d), (a, y1, d)])
            for q in muka:
                bm.faces.new([V(*p) for p in q]).material_index = pilih_mat((c + d) / 2)
    return jadi(nama, bm, mats, induk)


def tulisan(nama, isi, posisi, tinggi, lebar_maks, hadap, m, induk):
    """hadap: '-Y', '+Y', atau '+X' (arah muka huruf). Tidak pernah cermin."""
    cu = bpy.data.curves.new(AWALAN + nama + "_kurva", "FONT")
    cu.body, cu.size = isi, 1.0
    cu.align_x = cu.align_y = "CENTER"
    sementara = bpy.data.objects.new(AWALAN + nama + "_tmp", cu)
    KOLEKSI.objects.link(sementara)
    me = bpy.data.meshes.new_from_object(sementara.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(sementara)
    bpy.data.curves.remove(cu)
    xs, ys = [v.co.x for v in me.vertices], [v.co.y for v in me.vertices]
    s = min(tinggi / (max(ys) - min(ys)), lebar_maks / (max(xs) - min(xs)))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices:
        v.co = ((v.co.x - cx) * s, (v.co.y - cy) * s, 0)
    me.materials.append(m)
    me.name = AWALAN + nama
    o = _objek(nama, me, induk, posisi)
    o.rotation_euler = (math.pi / 2, 0, {"-Y": 0, "+Y": math.pi, "+X": math.pi / 2}[hadap])
    return o


def kosong(nama, induk, loc=(0, 0, 0)):
    o = _objek(nama, None, induk, loc)
    o.empty_display_size = 0.5
    return o


def lampu(nama, jenis, loc, warna, daya, induk):
    d = bpy.data.lights.new(AWALAN + nama, jenis)
    d.color = warna
    d.energy = daya
    o = _objek(nama, d, induk, loc)
    o["daya"] = daya
    return o


# ------------------------------------------------------------ roda & bogie
def pasangan_roda(nama, x, r, M, induk):
    """Satu as + dua roda berflensa. Origin di sumbu as, berputar pada Y."""
    bm = bmesh.new()
    _isi_silinder(bm, (0, 0, 0), 0.07, 1.37, "Y", 12, 1)                   # as
    for s in (-1, 1):
        _isi_silinder(bm, (0, s * 0.6985, 0), r + 0.028, 0.027, "Y", 32, 1)  # flensa (di dalam rel)
        _isi_silinder(bm, (0, s * 0.7635, 0), r, 0.103, "Y", 32, 0)          # tapak di atas rel
        _isi_silinder(bm, (0, s * 0.8175, 0), r * 0.82, 0.005, "Y", 32, 2)   # muka roda
        _isi_silinder(bm, (0, s * 0.840, 0), 0.08, 0.040, "Y", 12, 1)        # ujung as
        for i in range(5):                                                    # penanda putaran
            t = math.tau * i / 5
            _isi_silinder(bm, (r * 0.62 * math.cos(t), s * 0.822, r * 0.62 * math.sin(t)),
                          r * 0.13, 0.004, "Y", 10, 0)
    o = jadi(nama, bm, [M["baja"], M["rangka"], M["hitam"]], induk, (x, 0, r), outline=False)
    o["jari"] = r
    return o


def bogie(nama, xc, r, posisi_as, atas, M, induk, roda):
    for i, dx in enumerate(posisi_as):
        roda.append(pasangan_roda(f"{nama}_Roda{i}", xc + dx, r, M, induk))
    setengah = max(posisi_as) + 0.5
    for s, sisi in ((-1, "Ka"), (1, "Ki")):
        balok(f"{nama}_Rangka{sisi}", (xc - setengah, xc + setengah), (s * 0.86, s * 0.96),
              (r - 0.09, r + 0.12), M["rangka"], induk)
        for i, dx in enumerate(posisi_as):
            balok(f"{nama}_Bantalan{sisi}{i}", (xc + dx - 0.13, xc + dx + 0.13),
                  (s * 0.96, s * 1.02), (r - 0.13, r + 0.13), M["hitam"], induk)
    tengah = ([(a + b) / 2 for a, b in zip(posisi_as, posisi_as[1:])])
    for i, dx in enumerate(tengah):
        lebar = 0.08 if len(tengah) > 1 else 0.2
        balok(f"{nama}_Palang{i}", (xc + dx - lebar, xc + dx + lebar), (-0.86, 0.86),
              (r + 0.09, r + 0.22), M["rangka"], induk)
        silinder(f"{nama}_Pivot{i}", (xc + dx, 0, (r + 0.22 + atas) / 2), lebar,
                 atas - r - 0.22, "Z", M["hitam"], induk)


# ------------------------------------------------------------ lokomotif
def buat_loko(M, g, roda, lampu_list):
    L = kosong("Loko", g, (X_LOKO, 0, 0))
    bogie("Loko_BogieDepan", 4.0, R_LOKO, (-1.6, 0, 1.6), 1.08, M, L, roda)
    bogie("Loko_BogieBelakang", -4.0, R_LOKO, (-1.6, 0, 1.6), 1.08, M, L, roda)
    balok("Loko_Dek", (-6.5, 6.5), (-1.35, 1.35), (1.08, 1.35), M["hijau_tua"], L)
    balok("Loko_Tangki", (-1.7, 1.7), (-1.0, 1.0), (0.45, 1.08), M["hitam"], L)

    # kap panjang (hidung) di depan, kap pendek di belakang kabin
    kap = lambda z: [(-0.95, 1.35), (0.95, 1.35), (0.95, z - 0.2), (0.7, z), (-0.7, z), (-0.95, z - 0.2)]
    prisma("Loko_KapPanjang", -1.2, 6.1, kap(3.15), M["hijau"], L)
    prisma("Loko_KapPendek", -6.1, -3.8, kap(2.75), M["hijau"], L)
    prisma("Loko_Kabin", -3.8, -1.2,
           [(-1.35, 1.35), (1.35, 1.35), (1.35, 3.5), (0.9, 3.72), (0.35, 3.8),
            (-0.35, 3.8), (-0.9, 3.72), (-1.35, 3.5)], M["hijau"], L)

    for s, sisi, hadap in ((-1, "Ka", "-Y"), (1, "Ki", "+Y")):
        balok(f"Loko_StripDek{sisi}", (-6.5, 6.5), (s * 1.35, s * 1.362), (1.15, 1.28), M["kuning"], L, False)
        for nm, x in (("Depan", (-1.2, 6.1)), ("Blk", (-6.1, -3.8))):
            balok(f"Loko_StripKap{nm}{sisi}", x, (s * 0.95, s * 0.962), (1.75, 2.12), M["kuning"], L, False)
        balok(f"Loko_StripKabin{sisi}", (-3.8, -1.2), (s * 1.35, s * 1.362), (2.12, 2.45), M["kuning"], L, False)
        for i, x in enumerate((-3.15, -1.85)):
            balok(f"Loko_JendelaSamping{sisi}{i}", (x - 0.45, x + 0.45), (s * 1.35, s * 1.365),
                  (2.65, 3.3), M["kabin"], L)
        for i in range(9):
            x = -0.85 + i * 0.28
            balok(f"Loko_Kisi{sisi}{i}", (x, x + 0.16), (s * 0.95, s * 0.965), (2.25, 2.85), M["hitam"], L, False)
        tulisan(f"Loko_PJKA{sisi}", "PJKA", (3.8, s * 0.953, 2.6), 0.5, 2.6, hadap, M["kuning"], L)
        tulisan(f"Loko_Nomor{sisi}", "CC 201 17", (-2.5, s * 1.353, 1.75), 0.3, 1.9, hadap, M["kuning"], L)
        # pagar dek
        for i, x in enumerate((-1.0, 0.8, 2.6, 4.4, 6.3)):
            silinder(f"Loko_Tiang{sisi}{i}", (x, s * 1.28, 1.825), 0.025, 0.95, "Z", M["kuning"], L, False)
        balok(f"Loko_Pagar{sisi}", (-1.025, 6.325), (s * 1.255, s * 1.305), (2.3, 2.34), M["kuning"], L)
        # pijakan kabin
        balok(f"Loko_PijakGantung{sisi}", (-1.60, -1.56), (s * 1.05, s * 1.35), (0.5, 1.08), M["hitam"], L)
        for i, z in enumerate((0.5, 0.82)):
            balok(f"Loko_Pijak{sisi}{i}", (-1.90, -1.60), (s * 1.05, s * 1.35), (z, z + 0.04), M["kuning"], L)

    # jendela kabin menghadap depan (kiri-kanan hidung) dan belakang
    for s in (-1, 1):
        balok(f"Loko_KacaDepan{s}", (-1.2, -1.185), (s * 1.0, s * 1.28), (2.55, 3.3), M["kabin"], L)
        balok(f"Loko_KacaBlk{s}", (-3.815, -3.8), (s * 1.0, s * 1.28), (2.55, 3.3), M["kabin"], L)

    # muka hidung + lampu utama
    balok("Loko_PapanMuka", (6.1, 6.112), (-0.9, 0.9), (1.5, 2.3), M["kuning"], L, False)
    tulisan("Loko_NomorMuka", "CC 201 17", (6.114, 0, 1.9), 0.3, 1.5, "+X", M["hitam"], L)
    silinder("Loko_RumahLampu", (6.18, 0, 2.68), 0.29, 0.16, "X", M["hitam"], L)
    silinder("Loko_Lensa", (6.275, 0, 2.68), 0.23, 0.03, "X", M["lensa"], L, False)
    for s in (-1, 1):
        silinder(f"Loko_LampuKecil{s}", (6.13, s * 0.72, 2.5), 0.09, 0.06, "X", M["ekor"], L)

    sorot = lampu("Loko_Sorot", "SPOT", (6.4, 0, 2.68), (1.0, 0.90, 0.68), 40000.0, L)
    sorot.rotation_euler = (0, -(math.pi / 2 - math.atan(2.68 / 13.0)), 0)
    sorot.data.spot_size = math.radians(42)
    sorot.data.spot_blend = 0.45
    sorot.data.shadow_soft_size = 0.12
    lampu_list.append(sorot)

    # cerobong dan kipas atap
    silinder("Loko_Cerobong", (1.6, 0, 3.39), 0.24, 0.48, "Z", M["hitam"], L)
    silinder("Loko_CerobongBibir", (1.6, 0, 3.67), 0.30, 0.08, "Z", M["rangka"], L)
    for i, x in enumerate((3.4, 4.8)):
        silinder(f"Loko_Kipas{i}", (x, 0, 3.18), 0.55, 0.06, "Z", M["rangka"], L)
    silinder("Loko_Klakson", (-2.0, 0.2, 3.86), 0.06, 0.12, "Z", M["baja"], L)

    for s, nm in ((1, "Depan"), (-1, "Blk")):
        balok(f"Loko_Balok{nm}", (s * 6.35, s * 6.5), (-1.3, 1.3), (0.55, 1.08), M["merah"], L)
        balok(f"Loko_Penghalau{nm}", (s * 6.38, s * 6.47), (-1.15, 1.15), (0.16, 0.55), M["hitam"], L)
        balok(f"Loko_Kopler{nm}", (s * 6.5, s * 6.85), (-0.14, 0.14), (0.80, 1.00), M["rangka"], L)


# ------------------------------------------------------------ gerbong
def buat_gerbong(n, xg, M, g, roda, pintu, lampu_list):
    G = kosong(f"Gerbong{n}", g, (xg, 0, 0))
    nama = f"G{n}"
    bogie(nama + "_BogieDepan", 5.5, R_GERBONG, (-1.1, 1.1), 1.05, M, G, roda)
    bogie(nama + "_BogieBelakang", -5.5, R_GERBONG, (-1.1, 1.1), 1.05, M, G, roda)
    balok(nama + "_Lantai", (-8, 8), (-1.4, 1.4), (1.05, 1.25), M["rangka"], G)
    for s in (-1, 1):
        balok(f"{nama}_KotakAki{s}", (-2.2, 2.2), (s * 0.45, s * 1.2), (0.55, 1.05), M["hitam"], G)

    jendela = [(x - 0.475, x + 0.475, 2.15, 2.85) for x in [-5.2 + 1.3 * i for i in range(9)]]
    bukaan_pintu = [(-7.6, -6.6, 1.25, 3.05), (6.6, 7.6, 1.25, 3.05)]
    wm = [M["hijau"], M["kuning"], M["krem"]]
    pilih = lambda z: 0 if z < 1.95 else (1 if z < 2.05 else 2)

    for s, sisi, hadap in ((-1, "Ka", "-Y"), (1, "Ki", "+Y")):
        dinding(f"{nama}_Dinding{sisi}", (-8, 8), (1.25, 1.95, 2.05, 3.25), s * 1.34, s * 1.40,
                jendela + bukaan_pintu, wm, pilih, G)
        for i, (a, b, c, d) in enumerate(jendela):
            balok(f"{nama}_Kaca{sisi}{i}", (a, b), (s * 1.350, s * 1.368), (c, d), M["jendela"], G, False)
            xm = (a + b) / 2
            balok(f"{nama}_Kisi{sisi}{i}", (a, b), (s * 1.368, s * 1.382), (2.60, 2.64), M["hitam"], G, False)
            balok(f"{nama}_Tiang{sisi}{i}", (xm - 0.02, xm + 0.02), (s * 1.368, s * 1.382), (c, 2.60),
                  M["hitam"], G, False)

        luar = s * 1.403
        tulisan(f"{nama}_Kelas{sisi}", "EKONOMI", (0, luar, 1.6), 0.34, 3.0, hadap, M["kuning"], G)
        tulisan(f"{nama}_No{sisi}", f"K3 9010{n}", (-4.0, luar, 1.6), 0.22, 1.8, hadap, M["putih"], G)
        tulisan(f"{nama}_Jawatan{sisi}", "PERUSAHAAN JAWATAN KERETA API", (0, luar, 3.05),
                0.2, 8.0, hadap, M["hijau_tua"], G)

        for ujung, e in (("Blk", -1), ("Dpn", 1)):
            # pintu geser: berada di sisi DALAM dinding, meluncur ke tengah gerbong
            p = kosong(f"{nama}_Pintu{sisi}{ujung}", G, (e * 7.1, s * 1.30, 0))
            p["x_tutup"], p["arah"] = e * 7.1, -e
            lubang = [(-0.28, 0.28, 2.15, 2.80)]
            dinding(f"{nama}_DaunPintu{sisi}{ujung}", (-0.53, 0.53), (1.252, 3.10), -0.02, 0.02,
                    lubang, [M["hijau_tua"]], lambda z: 0, p)
            balok(f"{nama}_KacaPintu{sisi}{ujung}", (-0.28, 0.28), (-0.008, 0.008), (2.15, 2.80),
                  M["jendela"], p, False)
            balok(f"{nama}_Gagang{sisi}{ujung}", (e * 0.32, e * 0.38), (s * 0.02, s * 0.035),
                  (1.95, 2.20), M["baja"], p, False)
            pintu.append(p)

            # tangga naik
            for k, x in enumerate((6.62, 7.54)):
                balok(f"{nama}_Tangga{sisi}{ujung}Sisi{k}", (e * x, e * (x + 0.04)),
                      (s * 1.40, s * 1.43), (0.33, 1.25), M["rangka"], G)
            for k, z in enumerate((0.33, 0.63, 0.93)):
                balok(f"{nama}_Anak{sisi}{ujung}{k}", (e * 6.66, e * 7.54), (s * 1.40, s * 1.66),
                      (z, z + 0.04), M["kuning"], G)
            # pegangan tangan di kiri-kanan pintu
            for k, x in enumerate((6.50, 7.70)):
                balok(f"{nama}_Pegang{sisi}{ujung}{k}", (e * x - 0.018, e * x + 0.018),
                      (s * 1.45, s * 1.485), (1.45, 2.65), M["baja"], G, False)
                for j, z in enumerate((1.5, 2.56)):
                    balok(f"{nama}_Dudukan{sisi}{ujung}{k}{j}", (e * x - 0.018, e * x + 0.018),
                          (s * 1.40, s * 1.45), (z, z + 0.04), M["baja"], G, False)

    for e, ujung in ((-1, "Blk"), (1, "Dpn")):
        balok(f"{nama}_DindingUjung{ujung}", (e * 7.94, e * 8.0), (-1.34, 1.34), (1.25, 3.25), M["krem"], G)
        balok(f"{nama}_Sekat{ujung}", (e * 5.50, e * 5.56), (-1.26, 1.26), (1.25, 3.25), M["krem"], G, False)
        balok(f"{nama}_Kopler{ujung}", (e * 7.8, e * 8.35), (-0.14, 0.14), (0.85, 1.05), M["rangka"], G)
        for s in (-1, 1):
            l = lampu(f"{nama}_Bordes{ujung}{s}", "POINT", (e * 6.6, s * 0.45, 2.95),
                      (1.0, 0.70, 0.35), 30.0, G)
            l.data.shadow_soft_size = 0.1
            lampu_list.append(l)

    prisma(nama + "_Atap", -8, 8,
           [(-1.45, 3.25), (1.45, 3.25), (1.45, 3.34), (1.20, 3.55), (0.80, 3.69), (0.35, 3.75),
            (-0.35, 3.75), (-0.80, 3.69), (-1.20, 3.55), (-1.45, 3.34)], M["atap"], G)
    for i, x in enumerate((-5.2, -2.6, 0, 2.6, 5.2)):
        balok(f"{nama}_Ventilasi{i}", (x - 0.35, x + 0.35), (-0.25, 0.25), (3.75, 3.87), M["rangka"], G)

    # sambungan bordes karet antar gerbong (masing-masing setengah, bertemu di tengah)
    e = -1 if n == 1 else 1
    balok(nama + "_Sambungan", (e * 8.0, e * 8.35), (-0.72, 0.72), (1.15, 3.05), M["hitam"], G)
    if n == 2:  # ujung paling belakang
        balok(nama + "_PintuBelakang", (-8.02, -8.0), (-0.55, 0.55), (1.25, 3.05), M["hijau_tua"], G)
        for s in (-1, 1):
            silinder(f"{nama}_LampuEkor{s}", (-8.04, s * 1.05, 2.1), 0.11, 0.08, "X", M["ekor"], G)


# ------------------------------------------------------------ API
def hapus_kereta():
    for o in [o for o in bpy.data.objects if o.name.startswith(AWALAN)]:
        bpy.data.objects.remove(o, do_unlink=True)
    for blok in (bpy.data.meshes, bpy.data.lights, bpy.data.materials,
                 bpy.data.curves, bpy.data.collections, bpy.data.actions):
        for d in [d for d in blok if d.name.startswith(AWALAN)]:
            blok.remove(d)


def buat_kereta():
    global KOLEKSI
    hapus_kereta()
    scn = bpy.context.scene
    KOLEKSI = bpy.data.collections.new(AWALAN + "Kereta")
    scn.collection.children.link(KOLEKSI)
    M = buat_material()
    root = kosong("Root", None)
    g = kosong("Gerak", root)
    roda, pintu, lampu_list = [], [], []
    buat_loko(M, g, roda, lampu_list)
    for n, xg in enumerate(X_GERBONG, 1):
        buat_gerbong(n, xg, M, g, roda, pintu, lampu_list)

    scn.render.resolution_x, scn.render.resolution_y = 720, 1280
    # outline bertumpuk butuh pantulan transparan yang cukup agar tidak jadi hitam
    scn.cycles.transparent_max_bounces = max(scn.cycles.transparent_max_bounces, 64)
    nyalakan_lampu(True)
    return {"root": root, "gerak": g, "roda": roda, "pintu": pintu, "lampu": lampu_list}


def _objek_krt(syarat):
    return [o for o in bpy.data.objects if o.name.startswith(AWALAN) and syarat(o)]


def _linearkan(obj):
    """Interpolasi LINEAR agar putaran roda selalu sebanding jarak (Blender 4.x dan 5.x)."""
    ad = obj.animation_data
    if not ad or not ad.action:
        return
    aksi = ad.action
    if hasattr(aksi, "layers") and len(aksi.layers):
        kurva = [fc for lay in aksi.layers for st in lay.strips
                 for bag in st.channelbags for fc in bag.fcurves]
    else:
        kurva = list(aksi.fcurves)
    for fc in kurva:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def gerakkan(jarak, frame=None):
    """Posisi rangkaian = 'jarak' meter dari titik awal (+ maju). Roda ikut berputar."""
    g = bpy.data.objects[AWALAN + "Gerak"]
    g.location.x = jarak
    roda = _objek_krt(lambda o: "jari" in o)
    for r in roda:
        r.rotation_euler.y = jarak / r["jari"]
    if frame is not None:
        g.keyframe_insert("location", index=0, frame=frame)
        _linearkan(g)
        for r in roda:
            r.keyframe_insert("rotation_euler", index=1, frame=frame)
            _linearkan(r)


def buka_pintu_gerbong(fraksi, frame=None, sisi=None):
    """fraksi 0..1. sisi: None = dua sisi, 'Ka' = sisi -Y, 'Ki' = sisi +Y."""
    f = max(0.0, min(1.0, fraksi))
    for p in _objek_krt(lambda o: "x_tutup" in o):
        if sisi and f"_Pintu{sisi}" not in p.name:
            continue
        p.location.x = p["x_tutup"] + p["arah"] * GESER_PINTU * f
        if frame is not None:
            p.keyframe_insert("location", index=0, frame=frame)


def nyalakan_lampu(malam=True, frame=None):
    """Lampu utama, lampu bordes, jendela gerbong/kabin, dan lampu ekor."""
    for nama, kuat in (("JendelaGerbong", 2.2), ("JendelaKabin", 0.35),
                       ("LensaUtama", 25.0), ("LampuEkor", 4.0)):
        soket = bpy.data.materials[AWALAN + nama].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        soket.default_value = kuat if malam else 0.0
        if frame is not None:
            soket.keyframe_insert("default_value", frame=frame)
    for o in _objek_krt(lambda o: o.type == "LIGHT" and "daya" in o):
        o.data.energy = o["daya"] if malam else 0.0
        if frame is not None:
            o.data.keyframe_insert("energy", frame=frame)


if __name__ == "__main__":
    buat_kereta()
