# ambulans_90an.py  -  Ambulans rumah sakit Indonesia era 1990-an (kartun 3D, Cycles)
# Blender 4.5 / 5.x.  Depan = +X, kiri = +Y, atas = +Z, origin di tanah tengah bodi.
# Setir kanan (-Y).  Semua objek/data berprefix AMB_.
#
#   buat_ambulans()                   bangun ulang (aman dipanggil berkali-kali)
#   buka_pintu(fraksi, frame=None)    0 = tutup, 1 = buka penuh
#   kedip_rotator(frame, kunci=False) hijau & merah bergantian
#   animasi_rotator(awal, akhir)      keyframe kedip untuk rentang frame
#   putar_roda(jarak, frame=None)     jarak total (m), + maju / - mundur
#   belok(derajat, frame=None)        + kiri / - kanan (roda depan + setir)
#   nyalakan_lampu(malam=True)        lampu depan, belakang, plafon

import bpy
import bmesh
import math
from mathutils import Vector, Matrix

P = "AMB_"
R_RODA = 0.345
X_DEPAN, X_BLK = 1.55, -1.35          # posisi poros
Y_RODA = 0.74
TEBAL_OUTLINE = 0.007
SUDUT_PINTU = 100.0                   # derajat saat buka_pintu(1)
PERIODE_KEDIP = 6                     # frame per fase

WARNA = {
    "krem": "#F4EDD6", "merah": "#D8141C", "hijau": "#0FBF3F", "hitam": "#141414",
    "ban": "#1E1E22", "abu": "#8C929A", "perak": "#C9CED4", "gelap": "#3B3F46",
    "jok": "#2F5D8C", "putih": "#FAFAF7", "biru": "#2C8FD6", "lantai": "#7C8A84",
    "kuning": "#F5B418", "lampu": "#FFF3C4",
}
_MAT = {}


# ------------------------------------------------------------------ material
def _lin(h):
    def f(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255.0) for i in (1, 3, 5)) + (1.0,)


def _mat(nama, warna=None, rough=0.55, emisi=0.0, alpha=1.0, metal=0.0):
    if nama in _MAT:
        return _MAT[nama]
    m = bpy.data.materials.new(P + "M_" + nama)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = _lin(WARNA[warna or nama])
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = emisi
    m.diffuse_color = c[:3] + (alpha,)
    _MAT[nama] = m
    return m


def _mat_outline():
    """Inverted hull: sisi yang terlihat dari belakang (Backfacing) dibuat tembus."""
    if "outline" in _MAT:
        return _MAT["outline"]
    m = bpy.data.materials.new(P + "M_outline")
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    hitam = nt.nodes.new("ShaderNodeEmission")
    hitam.inputs["Color"].default_value = (0.004, 0.004, 0.004, 1)
    tembus = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs[0])
    nt.links.new(hitam.outputs[0], mix.inputs[1])    # muka depan hull = hitam
    nt.links.new(tembus.outputs[0], mix.inputs[2])   # backface = transparan
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.use_backface_culling = True                    # untuk viewport
    _MAT["outline"] = m
    return m


# ------------------------------------------------------------------ objek dasar
def _koleksi():
    k = bpy.data.collections.get(P + "Ambulans")
    if k is None:
        k = bpy.data.collections.new(P + "Ambulans")
        bpy.context.scene.collection.children.link(k)
    return k


def _tautkan(ob, induk, asal):
    """Pasang ke induk; 'asal' adalah posisi origin dalam koordinat mobil."""
    ob["amb_asal"] = list(asal)
    _koleksi().objects.link(ob)
    if induk is not None:
        ob.parent = induk
        ob.location = Vector(asal) - Vector(induk["amb_asal"])
    else:
        ob.location = Vector(asal)
    return ob


def _empty(nama, asal, induk=None, ukuran=0.1):
    ob = bpy.data.objects.new(P + nama, None)
    ob.empty_display_size = ukuran
    return _tautkan(ob, induk, asal)


def _hanya_kamera(ob):
    for attr in ("visible_shadow", "visible_diffuse", "visible_glossy",
                 "visible_transmission", "visible_volume_scatter"):
        if hasattr(ob, attr):
            setattr(ob, attr, False)


def _mesh(nama, verts, faces, mat, induk, asal=(0, 0, 0), outline=TEBAL_OUTLINE, bevel=0.0):
    """verts dalam koordinat mobil. Satu-satunya pintu pembuatan geometri."""
    bm = bmesh.new()
    o = Vector(asal)
    bv = [bm.verts.new(Vector(v) - o) for v in verts]
    for f in faces:
        bm.faces.new([bv[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2,
                        profile=0.5, affect="EDGES", clamp_overlap=True)
    me = bpy.data.meshes.new(P + nama)
    bm.to_mesh(me)
    me.materials.append(mat)
    ob = _tautkan(bpy.data.objects.new(P + nama, me), induk, asal)

    if outline > 0:
        bm.normal_update()
        geser = [v.normal * min(v.calc_shell_factor(), 2.0) * outline for v in bm.verts]
        for v, g in zip(bm.verts, geser):
            v.co += g
        for f in bm.faces:
            f.normal_flip()
        mh = bpy.data.meshes.new(P + nama + "_garis")
        bm.to_mesh(mh)
        mh.materials.clear()
        mh.materials.append(_mat_outline())
        for poly in mh.polygons:
            poly.material_index = 0
        h = bpy.data.objects.new(P + nama + "_garis", mh)
        _koleksi().objects.link(h)
        h.parent = ob
        h.hide_select = True
        _hanya_kamera(h)
    bm.free()
    return ob


def kotak(nama, x0, x1, y0, y1, z0, z1, mat, induk, **kw):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    kw.setdefault("asal", ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return _mesh(nama, v, f, mat, induk, **kw)


def prisma(nama, titik_xz, y0, y1, mat, induk, **kw):
    """Poligon tampak samping (x,z) diekstrusi sepanjang Y."""
    n = len(titik_xz)
    v = [(x, y0, z) for x, z in titik_xz] + [(x, y1, z) for x, z in titik_xz]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return _mesh(nama, v, f, mat, induk, **kw)


def silinder(nama, p0, p1, r, mat, induk, seg=20, **kw):
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    v = []
    for c in (a, b):
        for i in range(seg):
            t = 2 * math.pi * i / seg
            v.append(tuple(c + u * math.cos(t) * r + w * math.sin(t) * r))
    f = [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))]
    f += [(i, (i + 1) % seg, (i + 1) % seg + seg, i + seg) for i in range(seg)]
    kw.setdefault("asal", tuple((a + b) / 2))
    return _mesh(nama, v, f, mat, induk, **kw)


def cincin(nama, pusat, sumbu, profil, mat, induk, seg=48, **kw):
    """Benda putar tertutup. profil = [(radius, offset_sumbu), ...] berupa loop."""
    c, d = Vector(pusat), Vector(sumbu).normalized()
    u = d.orthogonal().normalized()
    if abs(d.y) > 0.99:                      # roda: pastikan ada vertex tepat di bawah
        u = Vector((0, 0, -1))
    w = d.cross(u)
    n = len(profil)
    v = []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        arah = u * math.cos(t) + w * math.sin(t)
        v += [tuple(c + arah * r + d * s) for r, s in profil]
    f = []
    for i in range(seg):
        j = (i + 1) % seg
        f += [(i * n + k, j * n + k, j * n + (k + 1) % n, i * n + (k + 1) % n) for k in range(n)]
    kw.setdefault("asal", tuple(c))
    return _mesh(nama, v, f, mat, induk, **kw)


def teks(nama, isi, pusat, kanan, normal, lebar, tinggi, mat, induk):
    """Teks dari objek Font, diskalakan agar muat di lebar x tinggi.
    'kanan' = arah baca, 'normal' = arah muka tulisan (ke pembaca)."""
    cu = bpy.data.curves.new(P + nama + "_font", "FONT")
    cu.body = isi
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.size = 1.0
    cu.offset = 0.016                         # menebalkan huruf
    tmp = bpy.data.objects.new(P + nama + "_tmp", cu)
    bpy.context.scene.collection.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)

    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    s = min(lebar / (max(xs) - min(xs)), tinggi / (max(ys) - min(ys)))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    for v in me.vertices:
        v.co = ((v.co.x - cx) * s, (v.co.y - cy) * s, 0.0)
    me.name = P + nama
    me.materials.clear()
    me.materials.append(mat)

    ob = _tautkan(bpy.data.objects.new(P + nama, me), induk, pusat)
    ex = Vector(kanan).normalized()
    ez = Vector(normal).normalized()
    ey = ez.cross(ex).normalized()
    ob.rotation_euler = Matrix((ex, ey, ez)).transposed().to_euler()
    return ob


def palang(nama, bidang, pos, a, b, ukuran, mat, induk):
    """Palang merah 12 sudut (satu mesh). bidang 'y': di (x=a,z=b); 'x': di (y=a,z=b)."""
    h, t = ukuran / 2, ukuran / 6
    bentuk = [(-t, h), (t, h), (t, t), (h, t), (h, -t), (t, -t),
              (t, -h), (-t, -h), (-t, -t), (-h, -t), (-h, t), (-t, t)]
    n = len(bentuk)
    v = []
    for q in pos:
        for i, j in bentuk:
            v.append((a + i, q, b + j) if bidang == "y" else (q, a + i, b + j))
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    asal = (a, sum(pos) / 2, b) if bidang == "y" else (sum(pos) / 2, a, b)
    return _mesh(nama, v, f, mat, induk, asal=asal, outline=0.0)


def lampu(nama, jenis, asal, induk, warna, energi=0.0, arah=None, **attr):
    d = bpy.data.lights.new(P + nama, jenis)
    d.color = _lin(warna)[:3]
    d.energy = energi
    for k, val in attr.items():
        setattr(d, k, val)
    ob = _tautkan(bpy.data.objects.new(P + nama, d), induk, asal)
    if arah is not None:
        ob.rotation_euler = Vector(arah).to_track_quat("-Z", "Y").to_euler()
    return ob


def _bersihkan():
    for ob in list(bpy.data.objects):
        if ob.name.startswith(P):
            bpy.data.objects.remove(ob, do_unlink=True)
    for blok in (bpy.data.meshes, bpy.data.curves, bpy.data.lights,
                 bpy.data.cameras, bpy.data.materials, bpy.data.actions,
                 bpy.data.worlds, bpy.data.collections):
        for d in list(blok):
            if d.name.startswith(P):
                blok.remove(d)
    _MAT.clear()


# ------------------------------------------------------------------ bagian mobil
def _lengkung(cx, r=0.43, z_bawah=0.45, n=14):
    a0 = math.asin((z_bawah - R_RODA) / r)
    return [(cx + r * math.cos(t), R_RODA + r * math.sin(t))
            for t in (math.pi - a0 - (math.pi - 2 * a0) * i / n for i in range(n + 1))]


def _bodi(root):
    krem, merah = _mat("krem", rough=0.35), _mat("merah", rough=0.35)
    kaca = _mat("kaca", "biru", rough=0.05, alpha=0.14)

    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        y0, y1 = sorted((s * 0.86, s * 0.90))
        # ruang belakang
        prisma("Sisi_Blk_" + nm,
               [(-2.35, 0.45)] + _lengkung(X_BLK) + [(0.30, 0.45), (0.30, 2.30), (-2.35, 2.30)],
               y0, y1, krem, root)
        # kabin: panel bawah, tiang, rel atap
        prisma("Pintu_Kabin_" + nm,
               [(0.30, 0.45)] + _lengkung(X_DEPAN) +
               [(2.35, 0.45), (2.35, 1.08), (1.95, 1.28), (0.30, 1.28)], y0, y1, krem, root)
        prisma("Tiang_B_" + nm, [(0.30, 1.28), (0.42, 1.28), (0.42, 2.04), (0.30, 2.04)],
               y0, y1, krem, root)
        prisma("Tiang_A_" + nm, [(1.85, 1.28), (1.95, 1.28), (1.437, 2.04), (1.337, 2.04)],
               y0, y1, krem, root)
        prisma("Rel_Atap_" + nm, [(0.30, 2.04), (1.437, 2.04), (1.40, 2.12), (0.30, 2.12)],
               y0, y1, krem, root)
        g = prisma("Kaca_Samping_" + nm, [(0.42, 1.28), (1.85, 1.28), (1.337, 2.04), (0.42, 2.04)],
                   *sorted((s * 0.874, s * 0.882)), kaca, root, outline=0)
        g.visible_shadow = False

        # garis merah
        prisma("Garis_Blk_" + nm, [(-2.34, 1.00), (0.29, 1.00), (0.29, 1.16), (-2.34, 1.16)],
               *sorted((s * 0.9005, s * 0.904)), merah, root, outline=0)
        prisma("Garis_Kab_" + nm,
               [(0.31, 1.00), (2.33, 1.00), (2.33, 1.08), (2.18, 1.155), (0.31, 1.155)],
               *sorted((s * 0.9005, s * 0.904)), merah, root, outline=0)
        # gagang pintu kabin
        kotak("Gagang_" + nm, 0.50, 0.66, *sorted((s * 0.90, s * 0.925)), 1.19, 1.23,
              _mat("gelap"), root, outline=0.004)

        # tulisan sisi (terbaca benar di kedua sisi)
        teks("Teks_Sisi_" + nm, "AMBULANS", (-1.35, s * 0.905, 1.50), (-s, 0, 0), (0, s, 0),
             1.45, 0.30, merah, root)
        teks("Teks_RS_" + nm, "RUMAH SAKIT UMUM", (-1.35, s * 0.905, 1.93), (-s, 0, 0), (0, s, 0),
             1.40, 0.13, merah, root)
        palang("Palang_Sisi_" + nm, "y", (s * 0.9005, s * 0.905), -0.17, 1.66, 0.48, merah, root)

    # atap, dinding, lantai
    kotak("Atap_Blk", -2.35, 0.30, -0.86, 0.86, 2.26, 2.30, krem, root)
    kotak("Sekat", 0.26, 0.30, -0.86, 0.86, 0.55, 2.26, krem, root, outline=0)
    kotak("Lantai_Blk", -2.35, 0.26, -0.86, 0.86, 0.74, 0.80, _mat("lantai"), root, outline=0)
    kotak("Ambang_Blk", -2.35, -2.31, -0.86, 0.86, 0.45, 0.74, krem, root)
    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        kotak("Kusen_" + nm, -2.35, -2.31, *sorted((s * 0.79, s * 0.86)), 0.80, 2.26, krem, root)
    kotak("Kusen_Atas", -2.35, -2.31, -0.79, 0.79, 2.09, 2.26, krem, root)

    kotak("Atap_Kabin", 0.30, 1.39, -0.86, 0.86, 2.08, 2.12, krem, root)
    prisma("Lis_Kaca_Atas", [(1.39, 2.04), (1.437, 2.04), (1.40, 2.12), (1.39, 2.12)],
           -0.86, 0.86, krem, root)
    g = prisma("Kaca_Depan", [(1.95, 1.28), (1.437, 2.04), (1.427, 2.034), (1.94, 1.274)],
               -0.86, 0.86, kaca, root, outline=0)
    g.visible_shadow = False
    for y in (-0.55, 0.15):
        silinder("Wiper_%d" % int(y * 100 + 100), (1.955, y, 1.295), (1.80, y + 0.36, 1.52),
                 0.008, _mat("hitam"), root, outline=0)

    prisma("Kap", [(1.95, 1.24), (2.35, 1.04), (2.35, 1.08), (1.95, 1.28)],
           -0.86, 0.86, krem, root)
    n = Vector((0.20, 0, 0.40)).normalized()
    teks("Teks_Kap", "AMBULANS", tuple(Vector((2.15, 0, 1.18)) + n * 0.004),
         (0, 1, 0), tuple(n), 1.20, 0.24, merah, root)
    kotak("Muka", 2.31, 2.35, -0.86, 0.86, 0.45, 1.04, krem, root)

    kotak("Gril", 2.35, 2.365, -0.40, 0.40, 0.72, 0.96, _mat("gelap"), root)
    for i in range(3):
        kotak("Gril_Bilah_%d" % i, 2.365, 2.375, -0.37, 0.37, 0.76 + i * 0.065, 0.785 + i * 0.065,
              _mat("perak", metal=0.6, rough=0.3), root, outline=0)
    kotak("Bumper_Dpn", 2.35, 2.40, -0.90, 0.90, 0.45, 0.62, _mat("gelap"), root, bevel=0.015)
    kotak("Bumper_Blk", -2.40, -2.35, -0.90, 0.90, 0.45, 0.60, _mat("gelap"), root, bevel=0.015)

    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        # spion
        silinder("Spion_Lengan_" + nm, (1.845, s * 0.90, 1.34), (1.845, s * 1.02, 1.38),
                 0.015, _mat("hitam"), root, outline=0)
        kotak("Spion_" + nm, 1.815, 1.875, *sorted((s * 1.02, s * 1.15)), 1.29, 1.53,
              _mat("gelap"), root, bevel=0.012)
        kotak("Spion_Cermin_" + nm, 1.808, 1.814, *sorted((s * 1.032, s * 1.138)), 1.31, 1.51,
              _mat("cermin", "perak", rough=0.05, metal=1.0), root, outline=0)
        # sein & lampu belakang
        kotak("Sein_" + nm, 2.35, 2.372, *sorted((s * 0.73, s * 0.84)), 0.80, 0.93,
              _mat("kuning", emisi=0.2), root, outline=0.004)
        kotak("Lampu_Blk_" + nm, -2.372, -2.35, *sorted((s * 0.66, s * 0.82)), 0.63, 0.73,
              _mat("lampu_blk", "merah", emisi=0.4), root, outline=0.004)

    # rangka bawah & poros
    kotak("Sasis", -2.25, 1.08, -0.35, 0.35, 0.42, 0.50, _mat("hitam"), root, outline=0)
    silinder("Poros_Dpn", (X_DEPAN, -0.60, R_RODA), (X_DEPAN, 0.60, R_RODA), 0.045,
             _mat("hitam"), root, outline=0)
    silinder("Poros_Blk", (X_BLK, -0.60, R_RODA), (X_BLK, 0.60, R_RODA), 0.045,
             _mat("hitam"), root, outline=0)


def _kabin(root):
    jok, gelap = _mat("jok", rough=0.8), _mat("gelap", rough=0.6)
    kotak("Lantai_Kabin", 0.30, 1.10, -0.86, 0.86, 0.55, 0.61, gelap, root, outline=0)
    kotak("Lantai_Kaki", 1.10, 1.98, -0.45, 0.45, 0.55, 0.61, gelap, root, outline=0)
    kotak("Dinding_Api", 1.98, 2.02, -0.86, 0.86, 0.55, 1.04, gelap, root, outline=0)
    for s, nm, orang in ((-1, "Kanan", "Sopir"), (1, "Kiri", "Penumpang")):
        y = s * 0.42
        kotak("Sepatbor_" + nm, 1.13, 1.97, *sorted((s * 0.50, s * 0.86)), 0.80, 0.84,
              gelap, root, outline=0)
        kotak("Jok_Kaki_" + orang, 0.58, 0.92, y - 0.18, y + 0.18, 0.61, 0.86, gelap, root)
        kotak("Jok_Duduk_" + orang, 0.52, 1.00, y - 0.23, y + 0.23, 0.86, 0.98, jok, root, bevel=0.03)
        kotak("Jok_Sandar_" + orang, 0.40, 0.52, y - 0.22, y + 0.22, 0.98, 1.60, jok, root, bevel=0.03)
        kotak("Jok_Kepala_" + orang, 0.41, 0.51, y - 0.12, y + 0.12, 1.64, 1.84, jok, root, bevel=0.03)
        for dy in (-0.06, 0.06):
            silinder("Tiang_Kepala_%s_%d" % (orang, int(dy > 0)), (0.46, y + dy, 1.60),
                     (0.46, y + dy, 1.64), 0.012, _mat("perak"), root, outline=0)
        _empty("Titik_Duduk_" + orang, (0.72, y, 0.98), root)

    kotak("Dasbor", 1.62, 1.90, -0.84, 0.84, 1.04, 1.24, gelap, root, bevel=0.03)
    for i, y in enumerate((-0.52, -0.32)):
        silinder("Speedo_%d" % i, (1.608, y, 1.19), (1.62, y, 1.19), 0.035, _mat("putih"),
                 root, outline=0.004)

    # setir
    pusat = Vector((1.45, -0.42, 1.24))
    pangkal = Vector((1.606, -0.42, 1.145))
    sumbu = (pusat - pangkal).normalized()
    silinder("Setir_Kolom", pangkal, pusat - sumbu * 0.025, 0.025, _mat("hitam"), root, outline=0)
    pivot = _empty("Setir_Pivot", tuple(pusat), root)
    pivot.rotation_euler = sumbu.to_track_quat("Z", "Y").to_euler()
    putar = bpy.data.objects.new(P + "Setir_Putar", None)
    _koleksi().objects.link(putar)
    putar.parent = pivot
    putar["amb_asal"] = [0, 0, 0]
    bulat = [(0.165 + 0.018 * math.cos(a), 0.018 * math.sin(a))
             for a in (2 * math.pi * i / 8 for i in range(8))]
    cincin("Setir", (0, 0, 0), (0, 0, 1), bulat, _mat("hitam"), putar, seg=28, outline=0.004)
    silinder("Setir_Hub", (0, 0, -0.02), (0, 0, 0.02), 0.045, _mat("hitam"), putar, outline=0)
    for i, a in enumerate((math.pi, 0.0, -math.pi / 2)):
        silinder("Setir_Jari_%d" % i, (0.045 * math.cos(a), 0.045 * math.sin(a), 0),
                 (0.148 * math.cos(a), 0.148 * math.sin(a), 0), 0.012, _mat("hitam"),
                 putar, outline=0)


def _ruang_belakang(root):
    perak = _mat("perak", metal=0.7, rough=0.3)
    putih, merah, gelap = _mat("putih"), _mat("merah"), _mat("gelap")

    # brankar (kepala ke arah kabin)
    yc = 0.34
    for i, (x, y) in enumerate((a, b) for a in (-2.05, -0.55) for b in (yc - 0.24, yc + 0.24)):
        silinder("Brankar_Roda_%d" % i, (x, y - 0.025, 0.87), (x, y + 0.025, 0.87), 0.07,
                 _mat("ban"), root, outline=0.004)
        silinder("Brankar_Kaki_%d" % i, (x, y, 0.94), (x, y, 1.06), 0.02, perak, root, outline=0.003)
    kotak("Brankar_Rangka", -2.22, -0.38, yc - 0.29, yc + 0.29, 1.06, 1.11, perak, root)
    kotak("Kasur", -2.20, -0.40, yc - 0.27, yc + 0.27, 1.11, 1.21, _mat("kasur", "biru"),
          root, bevel=0.035)
    kotak("Bantal", -0.78, -0.45, yc - 0.20, yc + 0.20, 1.21, 1.29, putih, root, bevel=0.035)

    # dua tabung oksigen
    for i, y in enumerate((0.72, 0.47)):
        x = 0.12
        silinder("O2_Badan_%d" % i, (x, y, 0.80), (x, y, 1.55), 0.10, _mat("putih_o2", "putih"),
                 root)
        silinder("O2_Bahu_%d" % i, (x, y, 1.55), (x, y, 1.61), 0.065, _mat("hijau"), root)
        silinder("O2_Katup_%d" % i, (x, y, 1.61), (x, y, 1.70), 0.025, perak, root, outline=0.004)
        kotak("O2_Label_%d" % i, x - 0.104, x - 0.100, y - 0.025, y + 0.025, 1.10, 1.35,
              _mat("hijau"), root, outline=0)

    # lemari obat (dinding kanan)
    kotak("Lemari", -0.50, 0.24, -0.86, -0.54, 0.80, 1.72, putih, root, bevel=0.012)
    for i, (x0, x1) in enumerate(((-0.48, -0.135), (-0.125, 0.22))):
        kotak("Lemari_Pintu_%d" % i, x0, x1, -0.54, -0.525, 0.84, 1.68, _mat("krem"), root,
              outline=0.004)
        xg = x1 - 0.05 if i == 0 else x0 + 0.05
        kotak("Lemari_Gagang_%d" % i, xg - 0.012, xg + 0.012, -0.525, -0.505, 1.16, 1.34,
              gelap, root, outline=0)
    palang("Palang_Lemari", "y", (-0.5245, -0.521), -0.31, 1.52, 0.18, merah, root)

    # bangku pendamping
    kotak("Bangku", -1.80, -0.70, -0.86, -0.50, 0.80, 1.08, gelap, root)
    kotak("Bangku_Busa", -1.80, -0.70, -0.86, -0.50, 1.08, 1.17, _mat("jok"), root, bevel=0.025)
    _empty("Titik_Duduk_Perawat", (-1.25, -0.68, 1.17), root)
    _empty("Titik_Pasien", (-1.30, yc, 1.21), root)

    # lampu plafon
    kotak("Plafon_Lampu", -1.45, -0.75, -0.14, 0.14, 2.23, 2.26,
          _mat("plafon", "lampu", emisi=6.0), root, outline=0.004)
    lampu("Plafon_Cahaya", "AREA", (-1.10, 0, 2.21), root, WARNA["lampu"], 25.0,
          shape="RECTANGLE", size=0.65, size_y=0.25)


def _pintu_belakang(root):
    krem, merah = _mat("krem"), _mat("merah")
    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        engsel = (-2.39, s * 0.80, 1.45)
        piv = _empty("Engsel_" + nm, engsel, root)
        kotak("Pintu_" + nm, -2.39, -2.35, *sorted((s * 0.004, s * 0.80)), 0.80, 2.09, krem, piv)
        kotak("Pintu_Garis_" + nm, -2.394, -2.3905, *sorted((s * 0.012, s * 0.79)), 1.00, 1.16,
              merah, piv, outline=0)
        palang("Pintu_Palang_" + nm, "x", (-2.3905, -2.395), s * 0.40, 1.62, 0.42, merah, piv)
        kotak("Pintu_Gagang_" + nm, -2.40, -2.39, *sorted((s * 0.05, s * 0.09)), 1.22, 1.38,
              _mat("gelap"), piv, outline=0)


def _roda(root):
    ban, perak = _mat("ban", rough=0.85), _mat("perak", metal=0.7, rough=0.3)
    profil = [(0.215, -0.11), (0.315, -0.11), (R_RODA, -0.075), (R_RODA, 0.075),
              (0.315, 0.11), (0.215, 0.11)]
    for x, nx in ((X_DEPAN, "Dpn"), (X_BLK, "Blk")):
        for s, ny in ((1, "Kiri"), (-1, "Kanan")):
            n = nx + "_" + ny
            c = Vector((x, s * Y_RODA, R_RODA))
            steer = _empty("Roda_Belok_" + n, tuple(c), root)
            spin = _empty("Roda_Putar_" + n, tuple(c), steer)
            cincin("Ban_" + n, c, (0, 1, 0), profil, ban, spin)
            silinder("Velg_" + n, c + Vector((0, -0.07, 0)), c + Vector((0, 0.07, 0)), 0.214,
                     perak, spin, seg=32, outline=0.003)
            yl = s * 0.07
            for i in range(5):              # lubang velg, membuat putaran terlihat
                a = 2 * math.pi * i / 5
                q = c + Vector((0.135 * math.cos(a), yl, 0.135 * math.sin(a)))
                silinder("Velg_Lubang_%s_%d" % (n, i), q, q + Vector((0, s * 0.006, 0)), 0.038,
                         _mat("hitam"), spin, seg=12, outline=0)
            silinder("Dop_" + n, c + Vector((0, yl, 0)), c + Vector((0, s * 0.105, 0)), 0.065,
                     _mat("krem"), spin, outline=0.004)


def _lampu_luar(root):
    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        y = s * 0.60
        silinder("Ring_" + nm, (2.35, y, 0.84), (2.37, y, 0.84), 0.115,
                 _mat("perak"), root)
        silinder("Lensa_" + nm, (2.37, y, 0.84), (2.385, y, 0.84), 0.09,
                 _mat("lensa", "lampu", emisi=0.1), root, outline=0)
        lampu("Sorot_" + nm, "SPOT", (2.43, y, 0.84), root, "#FFF0C8", 0.0,
              arah=(1.0, 0.0, -0.13), spot_size=math.radians(55), spot_blend=0.4,
              shadow_soft_size=0.05)


def _rotator(root):
    kotak("Rotator_Dudukan", -0.12, 0.16, -0.56, 0.56, 2.30, 2.36, _mat("perak"), root, bevel=0.012)
    for s, nm, warna in ((1, "Hijau", "hijau"), (-1, "Merah", "merah")):
        m = _mat("rot_" + nm, warna, rough=0.2, emisi=0.2)
        murni = (0.0, 1.0, 0.05, 1.0) if nm == "Hijau" else (1.0, 0.0, 0.0, 1.0)
        b = next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED")
        b.inputs["Emission Color"].default_value = murni    # tidak pudar saat terang
        c = Vector((0.02, s * 0.34, 2.36))
        r = 0.11
        prof = [(r, 0.0), (r, 0.08)] + [(r * math.cos(a), 0.08 + r * math.sin(a))
                                        for a in (math.pi / 2 * i / 6 for i in range(1, 6))]
        seg, n = 24, len(prof)
        v = [(c.x + pr * math.cos(2 * math.pi * i / seg), c.y + pr * math.sin(2 * math.pi * i / seg),
              c.z + h) for i in range(seg) for pr, h in prof]
        puncak = len(v)
        v.append((c.x, c.y, c.z + 0.08 + r))
        f = [tuple(i * n for i in range(seg - 1, -1, -1))]
        for i in range(seg):
            j = (i + 1) % seg
            f += [(i * n + k, j * n + k, j * n + k + 1, i * n + k + 1) for k in range(n - 1)]
            f.append((i * n + n - 1, j * n + n - 1, puncak))
        kubah = _mesh("Rotator_" + nm, v, f, m, root, asal=tuple(c))
        kubah.visible_shadow = False            # cahaya di dalam kubah bisa keluar
        pusat = (c.x, c.y, c.z + 0.10)
        lampu("Rot_Cahaya_" + nm, "POINT", pusat, root, WARNA[warna], 0.0, shadow_soft_size=0.06)
        putar = _empty("Rot_Putar_" + nm, pusat, root)
        for i, ax in enumerate((1.0, -1.0)):    # dua berkas berputar, menyapu aspal/dinding
            lampu("Rot_Berkas_%s_%d" % (nm, i), "SPOT", pusat, putar, WARNA[warna], 0.0,
                  arah=(ax, 0, -0.22), spot_size=math.radians(50), spot_blend=0.5)


# ------------------------------------------------------------------ API
def buat_ambulans():
    """Bangun ambulans (menghapus versi AMB_ lama). Mengembalikan objek root."""
    _bersihkan()
    root = _empty("Root", (0, 0, 0), ukuran=0.6)
    _bodi(root)
    _kabin(root)
    _ruang_belakang(root)
    _pintu_belakang(root)
    _roda(root)
    _lampu_luar(root)
    _rotator(root)
    sc = bpy.context.scene
    if hasattr(sc, "cycles"):
        sc.cycles.transparent_max_bounces = 32
    kedip_rotator(0)
    nyalakan_lampu(malam=False)
    return root


def _ob(nama):
    return bpy.data.objects[P + nama]


def buka_pintu(fraksi, frame=None):
    f = max(0.0, min(1.0, float(fraksi)))
    for s, nm in ((1, "Kiri"), (-1, "Kanan")):
        ob = _ob("Engsel_" + nm)
        ob.rotation_euler.z = -s * math.radians(SUDUT_PINTU) * f
        if frame is not None:
            ob.keyframe_insert("rotation_euler", index=2, frame=frame)


def _kunci_emisi(mat, nilai, frame):
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    inp = b.inputs["Emission Strength"]
    inp.default_value = nilai
    if frame is not None:
        inp.keyframe_insert("default_value", frame=frame)


def kedip_rotator(frame, kunci=False):
    """Anti-fase: saat hijau menyala merah mati, lalu sebaliknya."""
    hijau = (int(frame) // PERIODE_KEDIP) % 2 == 0
    fk = frame if kunci else None
    for nm, nyala in (("Hijau", hijau), ("Merah", not hijau)):
        _kunci_emisi(bpy.data.materials[P + "M_rot_" + nm], 8.0 if nyala else 0.05, fk)
        daftar = [(_ob("Rot_Cahaya_" + nm), 220.0),
                  (_ob("Rot_Berkas_%s_0" % nm), 500.0), (_ob("Rot_Berkas_%s_1" % nm), 500.0)]
        for ob, watt in daftar:
            ob.data.energy = watt if nyala else 0.0
            if fk is not None:
                ob.data.keyframe_insert("energy", frame=fk)
        putar = _ob("Rot_Putar_" + nm)
        putar.rotation_euler.z = (1 if nm == "Hijau" else -1) * frame * math.radians(20)
        if fk is not None:
            putar.keyframe_insert("rotation_euler", index=2, frame=fk)


def animasi_rotator(awal, akhir):
    for f in range(int(awal), int(akhir) + 1):
        kedip_rotator(f, kunci=True)


def belok(derajat, frame=None):
    """Belok roda depan (maks 30 derajat). Positif = kiri."""
    d = math.radians(max(-30.0, min(30.0, float(derajat))))
    _ob("Root")["amb_belok"] = d
    target = [(_ob("Roda_Belok_Dpn_Kiri"), d), (_ob("Roda_Belok_Dpn_Kanan"), d),
              (_ob("Setir_Putar"), d * 8.0)]
    for ob, a in target:
        ob.rotation_euler.z = a
        if frame is not None:
            ob.keyframe_insert("rotation_euler", index=2, frame=frame)


def putar_roda(jarak, frame=None, pindahkan=True):
    """Putar roda sejauh 'jarak' meter (nilai total, bukan tambahan) dan gerakkan mobil.
    Untuk kecepatan v (m/s): jarak = v * frame / fps. Posisi awal disimpan saat
    panggilan pertama; lintasan melengkung mengikuti sudut belok() saat ini."""
    root = _ob("Root")
    if "amb_awal" not in root:
        root["amb_awal"] = [root.location.x, root.location.y, root.rotation_euler.z]
    for n in ("Dpn_Kiri", "Dpn_Kanan", "Blk_Kiri", "Blk_Kanan"):
        ob = _ob("Roda_Putar_" + n)
        ob.rotation_euler.y = jarak / R_RODA
        if frame is not None:
            ob.keyframe_insert("rotation_euler", index=1, frame=frame)
    if not pindahkan:
        return
    x0, y0, h0 = root["amb_awal"]
    d = root.get("amb_belok", 0.0)
    a = -X_BLK                                     # jarak origin ke poros belakang
    rx, ry = x0 - a * math.cos(h0), y0 - a * math.sin(h0)
    if abs(d) < 1e-4:
        h = h0
        rx += jarak * math.cos(h0)
        ry += jarak * math.sin(h0)
    else:
        rad = (X_DEPAN - X_BLK) / math.tan(d)
        h = h0 + jarak / rad
        rx += rad * (math.sin(h) - math.sin(h0))
        ry -= rad * (math.cos(h) - math.cos(h0))
    root.location.x = rx + a * math.cos(h)
    root.location.y = ry + a * math.sin(h)
    root.rotation_euler.z = h
    if frame is not None:
        root.keyframe_insert("location", frame=frame)
        root.keyframe_insert("rotation_euler", index=2, frame=frame)


def nyalakan_lampu(malam=True):
    for nm in ("Kiri", "Kanan"):
        _ob("Sorot_" + nm).data.energy = 450.0 if malam else 0.0
    _kunci_emisi(bpy.data.materials[P + "M_lensa"], 12.0 if malam else 0.1, None)
    _kunci_emisi(bpy.data.materials[P + "M_lampu_blk"], 4.0 if malam else 0.4, None)
    _kunci_emisi(bpy.data.materials[P + "M_plafon"], 6.0, None)
    _ob("Plafon_Cahaya").data.energy = 25.0 if malam else 40.0


# ------------------------------------------------------------------ adegan contoh
def buat_adegan_contoh(malam=True):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = "Standard"
    k = _koleksi()

    for nama in ("Cube", "Light"):    # objek bawaan hanya disembunyikan, tidak dihapus
        if nama in bpy.data.objects:
            bpy.data.objects[nama].hide_render = True
            bpy.data.objects[nama].hide_viewport = True

    def bidang(nama, v, warna):
        me = bpy.data.meshes.new(P + nama)
        me.from_pydata(v, [], [(0, 1, 2, 3)])
        me.materials.append(_mat(nama, warna, rough=0.75))
        k.objects.link(bpy.data.objects.new(P + nama, me))

    bidang("Aspal", [(-25, -25, 0), (25, -25, 0), (25, 25, 0), (-25, 25, 0)], "gelap")
    bidang("Dinding", [(-10, 4.5, 0), (10, 4.5, 0), (10, 4.5, 4), (-10, 4.5, 4)], "abu")

    w = bpy.data.worlds.new(P + "Langit")
    if w.node_tree is None:
        w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.02, 0.03, 0.08, 1) if malam else (0.45, 0.65, 0.9, 1)
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w

    lampu("Matahari", "SUN", (0, 0, 8), None, "#AFC4FF" if malam else "#FFF4E0",
          0.35 if malam else 3.0, arah=(-0.4, 0.6, -0.7))

    cam = bpy.data.cameras.new(P + "Kamera")
    cam.lens = 45
    ob = bpy.data.objects.new(P + "Kamera", cam)
    k.objects.link(ob)
    ob.location = (6.2, -6.2, 2.7)
    ob.rotation_euler = (Vector((0.0, 0, 1.1)) - ob.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = ob
    nyalakan_lampu(malam)


if __name__ == "__main__":
    buat_ambulans()
    buat_adegan_contoh(malam=True)
    buka_pintu(0.0)
    animasi_rotator(1, 96)
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, 96
    bpy.context.scene.frame_set(1)
    print("AMBULANS siap.")
