# dompet_kulit_chibi.py
# Prop dompet kulit cokelat lipat dua (chibi) untuk Blender 4.5, Eevee, 720x1280.
# 100% prosedural, tanpa file eksternal.
#
# Still contoh:
#   blender -b -P dompet_kulit_chibi.py -- --still
#   blender -b -P dompet_kulit_chibi.py -- --still --out //dompet.png
#   blender -b -P dompet_kulit_chibi.py -- --still --cycles     (mesin tanpa GPU)
#
# Dipakai dari skrip lain:
#   import dompet_kulit_chibi as dk
#   d = dk.buat_dompet_kulit(lokasi=(0, 0, 1), skala=1.0, buka=1.0)
#   dk.atur_lipatan(d, 0.0)                      # 0 = tertutup, 1 = terbuka
#   dk.animasikan_lipatan(d, 10, 34, 0.0, 1.0)   # buka dompet di frame 10-34
#
# Sumbu lokal dompet: X = lebar, Z = atas, -Y = sisi dalam (menghadap kamera).

import math
import os
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

P = "DMP_"

# ---------------- ukuran (meter, sebelum skala) ----------------
W = 0.100          # lebar satu sisi
H = 0.095          # tinggi
T = 0.006          # tebal kulit
G = 0.004          # setengah lebar punggung lipatan
PIVOT_Y = -0.0076  # sumbu lipat, di depan isi dompet supaya tidak saling tembus
DEPAN = 0.0071     # permukaan terluar sisi dalam (slot + jahitan)
BELAKANG = 0.0040  # permukaan terluar sisi luar (kulit + outline)
OUTLINE = 0.0008

WARNA = {
    "kulit": "#7A4524", "kulit_slot": "#94582F", "kulit_slot2": "#A4653A",
    "jahit": "#E8C48A", "kartu": "#151518", "emas": "#E3B94F",
    "putih": "#F4EFE4", "uang2": "#B9BDB4", "uang5": "#D99A55",
    "uang10": "#A98CC4", "tinta": "#3A2A24", "outline": "#1C100A",
    "tangan": "#C98A62", "latar": "#F3D9A4",
}


# ---------------- material ----------------
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _rgb(h):
    h = h.lstrip("#")
    return tuple(_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


def mat(nama, rough=0.65):
    n = P + nama
    m = bpy.data.materials.get(n)
    if m:
        return m
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = _rgb(WARNA[nama])
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = _rgb(WARNA[nama])
    return m


def mat_outline():
    """Outline inverted-hull: hanya sisi belakang cangkang yang terlihat."""
    n = P + "outline_hull"
    m = bpy.data.materials.get(n)
    if m:
        return m
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = _rgb(WARNA["outline"])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True
    return m


def beri_outline(ob, tebal=OUTLINE):
    ob.data.materials.append(mat_outline())
    s = ob.modifiers.new("outline", "SOLIDIFY")
    s.thickness = tebal
    s.offset = 1.0
    s.use_flip_normals = True
    s.use_rim = False
    s.material_offset = 1
    ob.visible_shadow = True


# ---------------- pembuat geometri ----------------
def _link(ob, col, induk=None):
    col.objects.link(ob)
    if induk:
        ob.parent = induk
    return ob


def _mesh(nama, verts, faces, m, col, induk=None, halus=False):
    me = bpy.data.meshes.new(P + nama)
    me.from_pydata(verts, [], faces)
    me.materials.append(m)
    if halus:
        for p in me.polygons:
            p.use_smooth = True
    me.update()
    return _link(bpy.data.objects.new(P + nama, me), col, induk)


def _empty(nama, col, induk=None, lok=(0, 0, 0), ukuran=0.012, tipe="PLAIN_AXES"):
    e = bpy.data.objects.new(P + nama, None)
    e.empty_display_type = tipe
    e.empty_display_size = ukuran
    e.location = lok
    return _link(e, col, induk)


def lempeng(nama, x0, x1, z0, z1, y0, y1, r, m, col, induk, outline=True, seg=6,
            r_kiri=None, r_kanan=None):
    """Lempeng bersudut membulat pada bidang XZ, tebal dari y0 sampai y1."""
    r = min(r, (x1 - x0) / 2, (z1 - z0) / 2)
    ki = r if r_kiri is None else r_kiri
    ka = r if r_kanan is None else r_kanan
    pts = []
    for cx, cz, rr, a0 in ((x1 - ka, z1 - ka, ka, 0), (x0 + ki, z1 - ki, ki, 90),
                           (x0 + ki, z0 + ki, ki, 180), (x1 - ka, z0 + ka, ka, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    n = len(pts)
    v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    ob = _mesh(nama, v, f, m, col, induk)
    if outline:
        beri_outline(ob)
    return ob


def jahitan(nama, x0, x1, z0, z1, y, col, induk, sisi="LRAB"):
    """Garis jahit putus-putus di sepanjang tepi (L kiri, R kanan, A atas, B bawah)."""
    v, f = [], []

    def strip(ax, az, bx, bz):
        d = Vector((bx - ax, bz - az))
        n = max(1, int(d.length / 0.0065))
        u = d.normalized()
        s = Vector((-u.y, u.x)) * 0.00045
        for i in range(n):
            a = Vector((ax, az)) + u * (d.length * (i + 0.2) / n)
            b = a + u * (d.length / n * 0.6)
            k = len(v)
            for q in (a - s, b - s, b + s, a + s):
                v.append((q.x, y, q.y))
            f.append((k, k + 1, k + 2, k + 3))

    if "B" in sisi:
        strip(x0, z0, x1, z0)
    if "R" in sisi:
        strip(x1, z0, x1, z1)
    if "A" in sisi:
        strip(x1, z1, x0, z1)
    if "L" in sisi:
        strip(x0, z1, x0, z0)
    return _mesh(nama, v, f, mat("jahit"), col, induk)


def teks(nama, isi, x, y, z, ukuran, m, col, induk, rata="LEFT", lebar_maks=None):
    cu = bpy.data.curves.new(P + nama, "FONT")
    cu.body = isi
    cu.size = ukuran
    cu.align_x = rata
    cu.align_y = "CENTER"
    cu.materials.append(m)
    ob = _link(bpy.data.objects.new(P + nama, cu), col, induk)
    ob.location = (x, y, z)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    if lebar_maks:
        bpy.context.view_layer.update()
        if ob.dimensions.x > lebar_maks:
            ob.scale.x = lebar_maks / ob.dimensions.x
    return ob


# ---------------- punggung lipatan ----------------
def _titik_punggung(theta, n=16):
    """Profil (x, y) punggung untuk sudut lipat theta (0 = terbuka, pi = tertutup)."""
    a = Vector((-G, 0.0))
    rot = Matrix.Rotation(-theta, 2)
    pv = Vector((0.0, PIVOT_Y))
    b = pv + rot @ (Vector((G, 0.0)) - pv)
    k = theta / math.pi
    panjang = (2 * G / 3) * (1 - k) + (4 / 3) * abs(PIVOT_Y) * k
    c1 = a + Vector((panjang, 0.0))
    c2 = b + rot @ Vector((-panjang, 0.0))
    hasil = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        hasil.append(a * u**3 + c1 * 3 * u * u * t + c2 * 3 * u * t * t + b * t**3)
    return hasil


def _verts_punggung(theta):
    pts = _titik_punggung(theta)
    depan, belakang = [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        nrm = Vector((-d.y, d.x))  # ke arah sisi luar (+Y saat terbuka)
        depan.append(p - nrm * (T / 2))
        belakang.append(p + nrm * (T / 2))
    cincin = depan + belakang[::-1]
    z0, z1 = -H / 2 + 0.0004, H / 2 - 0.0004
    return [(p.x, p.y, z0) for p in cincin] + [(p.x, p.y, z1) for p in cincin]


def _buat_punggung(col, induk):
    v = _verts_punggung(0.0)
    n = len(v) // 2
    f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    m = n // 2
    for i in range(m - 1):
        a, b, c, d = i, i + 1, n - 2 - i, n - 1 - i
        f.append((a, d, c, b))
        f.append((a + n, b + n, c + n, d + n))
    ob = _mesh("punggung", v, f, mat("kulit", 0.5), col, induk)
    ob.shape_key_add(name="Basis", from_mix=False)
    for deg in (45, 90, 135, 180):
        sk = ob.shape_key_add(name=f"lipat_{deg}", from_mix=False)
        for i, co in enumerate(_verts_punggung(math.radians(deg))):
            sk.data[i].co = co
    beri_outline(ob)
    return ob


# ---------------- dompet ----------------
def buat_dompet_kulit(lokasi=(0, 0, 0), rotasi=(0, 0, 0), skala=1.0, buka=1.0,
                      koleksi=None, nama_member="QENNAN"):
    """Buat dompet dan kembalikan empty root.

    Anak penting (ambil dengan cari(root, kunci)):
      pegang        satu tangan, tengah bawah (cocok saat tertutup)
      pegang_kiri   tangan kiri (cocok saat terbuka)
      pegang_kanan  tangan kanan (cocok saat terbuka)
      slot_kartu    posisi kartu hitam di slot teratas
    """
    col = koleksi
    if col is None:
        col = bpy.data.collections.new(P + "dompet")
        bpy.context.scene.collection.children.link(col)

    root = _empty("root", col, lok=lokasi, ukuran=0.05)
    root.rotation_euler = rotasi
    root.scale = (skala,) * 3
    badan = _empty("badan", col, root)

    kulit = mat("kulit", 0.5)

    # ---- sisi kiri (tetap): slot kartu ----
    lempeng("sisi_kiri", -W - G, -G, -H / 2, H / 2, -T / 2, T / 2, 0.011,
            kulit, col, badan, r_kanan=0.0015)
    jahitan("jahit_kiri", -W - G + 0.004, -G - 0.003, -H / 2 + 0.004, H / 2 - 0.004,
            -T / 2 - 0.0002, col, badan)
    jahitan("jahit_luar_kiri", -W - G + 0.005, -G - 0.003, -H / 2 + 0.005,
            H / 2 - 0.005, T / 2 + 0.0002, col, badan)

    cx = -G - W / 2
    # kartu hitam (0.086 x 0.054 x 0.001) di slot teratas
    kartu = _empty("slot_kartu", col, badan, (cx, -0.0036, 0.011))
    lempeng("kartu_hitam", -0.043, 0.043, -0.027, 0.027, -0.0005, 0.0005, 0.0045,
            mat("kartu", 0.3), col, kartu)
    teks("kartu_judul", "MEMBER WARTEG", -0.038, -0.00065, 0.019, 0.0078,
         mat("emas", 0.3), col, kartu, lebar_maks=0.074)
    teks("kartu_nama", nama_member, -0.038, -0.00065, 0.0075, 0.0068,
         mat("putih"), col, kartu, lebar_maks=0.05)

    # tiga kantong slot, makin bawah makin ke depan
    for i, (mulut, y, m) in enumerate(((0.009, -0.0046, "kulit_slot"),
                                       (-0.006, -0.0054, "kulit_slot2"),
                                       (-0.021, -0.0062, "kulit_slot"))):
        lempeng(f"slot_{i}", cx - 0.046, cx + 0.046, -0.042, mulut,
                y - 0.0003, y + 0.0003, 0.004, mat(m), col, badan)
        jahitan(f"jahit_slot_{i}", cx - 0.043, cx + 0.043, -0.042, mulut - 0.0028,
                y - 0.0005, col, badan, sisi="A")

    # ---- sisi kanan (berputar): uang kertas ----
    engsel = _empty("engsel", col, badan, (0, PIVOT_Y, 0))
    isi = _empty("isi_kanan", col, engsel, (0, -PIVOT_Y, 0))
    lempeng("sisi_kanan", G, W + G, -H / 2, H / 2, -T / 2, T / 2, 0.011,
            kulit, col, isi, r_kiri=0.0015)
    jahitan("jahit_kanan", G + 0.003, W + G - 0.004, -H / 2 + 0.004, H / 2 - 0.004,
            -T / 2 - 0.0002, col, isi)
    jahitan("jahit_luar_kanan", G + 0.003, W + G - 0.005, -H / 2 + 0.005,
            H / 2 - 0.005, T / 2 + 0.0002, col, isi)

    cx = G + W / 2
    # uang mainan bergaya kartun (bukan tiruan uang asli), dari belakang ke depan
    for i, (nilai, warna, atas, dx, y) in enumerate((
            ("10000", "uang10", 0.0465, 0.002, -0.0034),
            ("5000", "uang5", 0.0375, -0.001, -0.0039),
            ("2000", "uang2", 0.0285, 0.001, -0.0044))):
        x = cx + dx
        lempeng(f"uang_{nilai}", x - 0.041, x + 0.041, atas - 0.050, atas,
                y - 0.00012, y + 0.00012, 0.002, mat(warna, 0.85), col, isi)
        teks(f"nilai_{nilai}", nilai, x - 0.037, y - 0.00016, atas - 0.0045, 0.0072,
             mat("tinta"), col, isi)
        teks(f"rp_{nilai}", "Rp", x + 0.037, y - 0.00016, atas - 0.0045, 0.0062,
             mat("tinta"), col, isi, rata="RIGHT")

    lempeng("kantong_uang", cx - 0.046, cx + 0.046, -0.042, 0.020,
            -0.0058, -0.0050, 0.006, mat("kulit_slot"), col, isi)
    jahitan("jahit_kantong", cx - 0.043, cx + 0.043, -0.039, 0.017,
            -0.0061, col, isi)

    _buat_punggung(col, badan)

    for nama in ("pegang", "pegang_kiri", "pegang_kanan"):
        _empty(nama, col, badan, ukuran=0.015, tipe="ARROWS")

    atur_lipatan(root, buka)
    return root


def cari(root, kunci):
    """Cari anak dompet berdasarkan nama tanpa prefix (aman untuk dompet ganda)."""
    for ob in root.children_recursive:
        if ob.name.split(".")[0] == P + kunci:
            return ob
    raise KeyError(kunci)


def atur_lipatan(root, buka):
    """buka: 0.0 = tertutup, 1.0 = terbuka. Titik pegang ikut menyesuaikan."""
    buka = max(0.0, min(1.0, float(buka)))
    theta = (1.0 - buka) * math.pi
    badan = cari(root, "badan")
    badan.location.x = (W / 2 + G) * (1.0 - buka)  # dompet tertutup tetap di tengah
    cari(root, "engsel").rotation_euler.z = -theta

    kunci = cari(root, "punggung").data.shape_keys.key_blocks
    posisi = theta / (math.pi / 4)  # 0..4
    for i in range(1, 5):
        kunci[i].value = max(0.0, 1.0 - abs(posisi - i))

    z = -H / 2 + 0.020
    tertutup = buka < 0.5
    y_tengah = PIVOT_Y if tertutup else 0.0
    depan = abs(PIVOT_Y) + T / 2 + 0.0010 if tertutup else DEPAN
    belakang = abs(PIVOT_Y) + T / 2 + 0.0010 if tertutup else BELAKANG
    for nama, x in (("pegang", -G - W / 2),
                    ("pegang_kiri", -G - W + 0.020),
                    ("pegang_kanan", -G - W + 0.020 if tertutup else G + W - 0.020)):
        e = cari(root, nama)
        e.location = (x, y_tengah, z)
        e["jarak_depan"] = depan        # empty -> permukaan sisi jempol (-Y)
        e["jarak_belakang"] = belakang  # empty -> permukaan sisi jari (+Y)
        e["jarak_bawah"] = z + H / 2    # empty -> tepi bawah


def animasikan_lipatan(root, frame_awal, frame_akhir, dari=0.0, ke=1.0):
    """Keyframe lipatan tiap frame dengan ease in-out."""
    kunci = cari(root, "punggung").data.shape_keys.key_blocks
    bergerak = [cari(root, n) for n in ("pegang", "pegang_kiri", "pegang_kanan")]
    for f in range(frame_awal, frame_akhir + 1):
        t = (f - frame_awal) / max(1, frame_akhir - frame_awal)
        atur_lipatan(root, dari + (ke - dari) * t * t * (3 - 2 * t))
        cari(root, "engsel").keyframe_insert("rotation_euler", frame=f)
        cari(root, "badan").keyframe_insert("location", frame=f)
        for i in range(1, 5):
            kunci[i].keyframe_insert("value", frame=f)
        for e in bergerak:
            e.keyframe_insert("location", frame=f)


# ---------------- pegangan ----------------
def posisi_jari(root, grip="pegang", radius_jari=0.009, celah=0.0012):
    """Posisi dunia pusat ujung jempol dan jari agar tidak menembus dompet.

    radius_jari dalam meter dunia (jari chibi yang sudah jadi).
    """
    bpy.context.view_layer.update()
    e = cari(root, grip)
    mw = e.matrix_world
    s = mw.to_scale().x
    jempol = -(e["jarak_depan"] + (radius_jari + celah) / s)
    jari = e["jarak_belakang"] + (radius_jari + celah) / s
    return {"jempol": mw @ Vector((0, jempol, 0)), "jari": mw @ Vector((0, jari, 0))}


def pasang_ke_tangan(root, tangan, grip="pegang", jaga_rotasi=False):
    """Tempelkan dompet ke empty/objek tangan: titik grip berimpit dengan origin tangan.

    Sumbu tangan yang diharapkan sama dengan dompet (-Y sisi jempol, Z atas).
    Panggil setelah atur_lipatan(); dompet lalu ikut gerak tangan.
    """
    bpy.context.view_layer.update()
    e = cari(root, grip)
    rel = root.matrix_world.inverted() @ e.matrix_world
    lt, rt, _ = tangan.matrix_world.decompose()
    if jaga_rotasi:
        rt = root.matrix_world.to_quaternion()
    s = root.matrix_world.to_scale().x
    target = Matrix.LocRotScale(lt, rt, (s, s, s))
    lokal = rel.translation
    mw = target @ Matrix.Translation(-lokal)
    root.parent = tangan
    root.matrix_parent_inverse = tangan.matrix_world.inverted()
    root.matrix_world = mw
    bpy.context.view_layer.update()


def cek_tembus(root, daftar_tangan):
    """Kembalikan nama pasangan (bagian_dompet, tangan) yang saling berpotongan."""
    dg = bpy.context.evaluated_depsgraph_get()

    def pohon(ob):
        mati = [m for m in ob.modifiers if m.name == "outline" and m.show_viewport]
        for m in mati:
            m.show_viewport = False
        dg.update()
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        v = [ev.matrix_world @ p.co for p in me.vertices]
        f = [tuple(p.vertices) for p in me.polygons]
        ev.to_mesh_clear()
        for m in mati:
            m.show_viewport = True
        return BVHTree.FromPolygons(v, f)

    tangan = [(t.name, pohon(t)) for t in daftar_tangan]
    hasil = []
    for ob in root.children_recursive:
        if ob.type != "MESH":
            continue
        a = pohon(ob)
        hasil += [(ob.name, n) for n, b in tangan if a.overlap(b)]
    return hasil


# ---------------- tangan contoh (mitten chibi) ----------------
def _kapsul(nama, a, b, r, col, induk, seg=20, cincin=8):
    a, b = Vector(a), Vector(b)
    sumbu = (b - a)
    q = Vector((0, 0, 1)).rotation_difference(sumbu.normalized())
    v, f = [], []
    baris = [(-math.pi / 2 + math.pi / 2 * i / cincin, 0.0) for i in range(1, cincin + 1)]
    baris += [(math.pi / 2 * i / cincin, sumbu.length) for i in range(cincin)]
    for lat, z in baris:
        for j in range(seg):
            lo = 2 * math.pi * j / seg
            p = Vector((r * math.cos(lat) * math.cos(lo),
                        r * math.cos(lat) * math.sin(lo), z + r * math.sin(lat)))
            v.append(a + q @ p)
    nb = len(baris)
    for i in range(nb - 1):
        for j in range(seg):
            f.append((i * seg + j, i * seg + (j + 1) % seg,
                      (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j))
    bawah, atas = len(v), len(v) + 1
    v += [a + q @ Vector((0, 0, -r)), a + q @ Vector((0, 0, sumbu.length + r))]
    for j in range(seg):
        f.append((bawah, (j + 1) % seg, j))
        f.append((atas, (nb - 1) * seg + j, (nb - 1) * seg + (j + 1) % seg))
    ob = _mesh(nama, v, f, mat("tangan", 0.7), col, induk, halus=True)
    beri_outline(ob)
    return ob


def buat_tangan_contoh(root, grip, col, radius=0.009, sisi=1):
    """Tangan chibi sederhana di titik grip. sisi: +1 kanan, -1 kiri.

    Jempol di depan, tiga jari di belakang, telapak di bawah tepi dompet.
    Kembalikan (empty_tangan, daftar_mesh).
    """
    bpy.context.view_layer.update()
    e = cari(root, grip)
    s = root.matrix_world.to_scale().x
    r = radius / s  # satuan lokal dompet
    celah = 0.0012
    yj = -(e["jarak_depan"] + r + celah)
    yb = e["jarak_belakang"] + r + celah
    dasar = -e["jarak_bawah"]
    rt = 0.017
    zt = dasar - rt - OUTLINE - 0.002  # pusat telapak

    h = _empty("tangan_" + ("kanan" if sisi > 0 else "kiri"), col)
    h.matrix_world = e.matrix_world.copy()
    k = []
    k.append(_kapsul("jempol", (sisi * 0.008, yj, zt), (-sisi * 0.004, yj, 0.0),
                     r, col, h))
    for i, dx in enumerate((-0.017, 0.0, 0.017)):
        k.append(_kapsul(f"jari_{i}", (dx * 0.7, yb, zt),
                         (dx, yb, 0.008 - abs(dx) * 0.3), r * 0.92, col, h))
    k.append(_kapsul("telapak", (-0.008, (yj + yb) / 2, zt),
                     (0.008, (yj + yb) / 2, zt), rt, col, h))
    k.append(_kapsul("lengan", (sisi * 0.004, (yj + yb) / 2, zt - 0.006),
                     (sisi * 0.040, (yj + yb) / 2 + 0.010, zt - 0.085),
                     0.015, col, h))
    return h, k


# ---------------- still contoh ----------------
def render_still(path, pakai_cycles=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    col = bpy.data.collections.new(P + "still")
    sc.collection.children.link(col)

    # atas: terbuka, dua tangan
    buka = buat_dompet_kulit((0, 0, 0.105), buka=1.0, koleksi=col)
    tangan_a = []
    for grip, sisi in (("pegang_kiri", -1), ("pegang_kanan", 1)):
        tangan_a += buat_tangan_contoh(buka, grip, col, sisi=sisi)[1]
    # bawah: tertutup, satu tangan
    tutup = buat_dompet_kulit((0, 0, -0.085), rotasi=(0, 0, math.radians(-28)),
                              buka=0.0, koleksi=col)
    tangan_b = buat_tangan_contoh(tutup, "pegang", col, sisi=1)[1]

    bpy.context.view_layer.update()
    for label, d, t in (("terbuka", buka, tangan_a), ("tertutup", tutup, tangan_b)):
        tembus = cek_tembus(d, t)
        print(f"[DMP] cek tembus {label}: {'AMAN' if not tembus else tembus}")

    latar = lempeng("latar", -0.5, 0.5, -0.7, 0.7, 0.09, 0.095, 0.01,
                    mat("latar", 1.0), col, None, outline=False)
    latar.visible_shadow = False

    cam = bpy.data.cameras.new(P + "kamera")
    cam.lens = 85
    co = _link(bpy.data.objects.new(P + "kamera", cam), col)
    target = Vector((0, 0, 0.005))
    co.location = (0.10, -0.95, 0.20)
    co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co

    for nama, arah, kuat in (("key", (50, 0, -35), 2.6), ("fill", (70, 0, 45), 0.9)):
        l = bpy.data.lights.new(P + nama, "SUN")
        l.energy = kuat
        l.angle = math.radians(15)
        lo = _link(bpy.data.objects.new(P + nama, l), col)
        lo.rotation_euler = tuple(math.radians(a) for a in arah)

    w = bpy.data.worlds.new(P + "world")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.8, 0.82, 0.9, 1)
    bg.inputs["Strength"].default_value = 0.55
    sc.world = w

    if pakai_cycles:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 48
        sc.cycles.transparent_max_bounces = 32
    else:
        try:
            sc.render.engine = "BLENDER_EEVEE_NEXT"  # 4.2 - 4.5
        except TypeError:
            sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("[DMP] still disimpan:", bpy.path.abspath(path))


def main():
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--still" in arg:
        out = (arg[arg.index("--out") + 1] if "--out" in arg
               else os.path.join(os.getcwd(), "contoh_dompet_kulit.png"))
        render_still(out, pakai_cycles="--cycles" in arg)
    else:
        # tanpa --still: taruh satu dompet terbuka di scene yang sedang aktif
        buat_dompet_kulit()


if __name__ == "__main__":
    main()
