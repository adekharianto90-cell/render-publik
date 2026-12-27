# -*- coding: utf-8 -*-
"""
WARUNG BON - SEMUA KAIN CHIBI (Blender 4.5, Eevee, headless, 720x1280)
Jalankan:  blender --background --python warung_bon_semua_kain.py

10 HUKUM KAIN (dipatuhi di kode ini)
 1. Anti-tembus badan/benda   -> offset permukaan + fungsi jaga_jarak().
 2. Tidak melayang            -> tiap kain punya titik tumpu/sentuh nyata.
 3. Bentuk asli benda nyata   -> celemek persegi sudut membulat, bukan oval.
 4. Jatuh mengikuti gravitasi -> drape selalu ke bawah.
 5. Lipatan dari titik tumpu  -> amplitudo ~0 di tumpuan, membesar di ujung bebas.
 6. Tepi tipis                -> Solidify tipis + bevel kecil.
 7. Mengikuti tulang          -> Armature + vertex group berbobot halus.
 8. Proporsional chibi        -> kepala besar, kain tidak menelan badan.
 9. Pola mengikuti permukaan  -> UV dalam satuan meter (panjang busur).
10. Ringan & deterministik    -> seed tetap, tanpa simulasi/aset luar.

PILIHAN TEKNIK
 * Pakaian di badan: skinned (Armature modifier), BUKAN cloth simulation,
   agar deterministik, cepat di headless, tanpa bake, dan tidak meledak.
 * Gerak ujung kain, gorden, jemuran: shape key ber-keyframe (loop mulus).
   Bobot goyang = 0 di titik tumpu sehingga titik gantung tetap diam.
 * Anti-tembus dihitung pada pose istirahat. Untuk pose ekstrem, tambah jarak
   (JARAK_KAIN) atau pasang Shrinkwrap/cloth collision di rig Anda.
"""
import bpy
import math
import os
import random

# =====================================================================
# PARAMETER TERPUSAT
# =====================================================================
RENDER_CONTOH = True
FRAME_CONTOH = 16
FOLDER_OUTPUT = "output_warung_bon"
RES_X, RES_Y = 720, 1280
FPS = 24
FRAME_AWAL, FRAME_AKHIR = 1, 120
SIKLUS_GOYANG = 2            # jumlah ayunan per loop (bilangan bulat = mulus)
AMP_GOYANG = 1.0             # pengali kekuatan goyang
KEKUATAN_LIPATAN = 1.0       # pengali kedalaman lipatan
TEBAL_KAIN = 0.004
JARAK_KAIN = 0.012           # jarak kain dari kulit (meter)
UKURAN_KARAKTER = 1.0        # 1.0 = tinggi karakter sekitar 1,1 m
SEED = 2026

# pola: polos, garis, kotak, polkadot, bunga, kawung, mega_mendung, parang
# skala = jumlah motif per meter
KAIN = {
    "celemek":  dict(warna="#B23A2E", warna_pola="#F3E3C3", pola="polos",        skala=14),
    "saku":     dict(warna="#9A2F26", warna_pola="#F3E3C3", pola="polos",        skala=14),
    "kerudung": dict(warna="#2F6F73", warna_pola="#8FC1B5", pola="bunga",        skala=13),
    "blus":     dict(warna="#D9A21B", warna_pola="#F4D77A", pola="polos",        skala=14),
    "tunik":    dict(warna="#E7C9A9", warna_pola="#B5654A", pola="polkadot",     skala=17),
    "kaos":     dict(warna="#2E8B57", warna_pola="#F4F4EC", pola="garis",        skala=16),
    "kaos2":    dict(warna="#D8DEE9", warna_pola="#4C6A92", pola="polos",        skala=12),
    "celana":   dict(warna="#34455E", warna_pola="#5A6F8E", pola="polos",        skala=12),
    "rok":      dict(warna="#5B3A29", warna_pola="#D9B77E", pola="kawung",       skala=13),
    "sarung":   dict(warna="#27476E", warna_pola="#E8DCC0", pola="kotak",        skala=11),
    "handuk":   dict(warna="#F1EFE6", warna_pola="#3F7CAC", pola="garis",        skala=9),
    "taplak":   dict(warna="#F5EBD8", warna_pola="#C2453A", pola="kotak",        skala=9),
    "gorden":   dict(warna="#C96F4A", warna_pola="#F2D0A4", pola="mega_mendung", skala=6),
    "selimut":  dict(warna="#6C4A7E", warna_pola="#D9C2E3", pola="parang",       skala=7),
    "sprei":    dict(warna="#BFDCE5", warna_pola="#FFFFFF", pola="bunga",        skala=9),
    "lap":      dict(warna="#F2F2EA", warna_pola="#3C8D5A", pola="kotak",        skala=22),
}

TAG = "wb_kain"

# =====================================================================
# MATEMATIKA KECIL
# =====================================================================
def lerp(a, b, t):
    return a + (b - a) * t

def jepit(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def halus(t):
    t = jepit(t)
    return t * t * (3 - 2 * t)

def interp(tabel, z):
    """Interpolasi tabel [(z, a, b, ...)] yang urut naik menurut z."""
    if z <= tabel[0][0]:
        return tabel[0][1:]
    for p, q in zip(tabel, tabel[1:]):
        if z <= q[0]:
            t = (z - p[0]) / (q[0] - p[0])
            return tuple(lerp(a, b, t) for a, b in zip(p[1:], q[1:]))
    return tabel[-1][1:]

def acak(x, seed=0):
    """Value-noise 1D deterministik, rentang -1..1."""
    def h(n):
        v = math.sin(n * 127.1 + (seed + SEED) * 311.7) * 43758.5453
        return (v - math.floor(v)) * 2 - 1
    i = math.floor(x)
    return lerp(h(i), h(i + 1), halus(x - i))

def lipatan(u, jumlah, seed=0):
    """Gelombang lipatan 0..1 (hanya ke luar agar tidak menembus badan)."""
    g = math.sin(2 * math.pi * u * jumlah + acak(u * 7, seed) * 1.3)
    return jepit(0.5 + 0.5 * g + 0.15 * acak(u * jumlah * 2, seed + 5))

def jarak3(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

# =====================================================================
# MATERIAL PROSEDURAL
# =====================================================================
def warna_linear(hx):
    hx = hx.lstrip("#")
    hasil = []
    for i in (0, 2, 4):
        c = int(hx[i:i + 2], 16) / 255.0
        hasil.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (hasil[0], hasil[1], hasil[2], 1.0)

def _set_input(node, nama, nilai):
    soket = node.inputs.get(nama)
    if soket is not None:
        soket.default_value = nilai

def _soket(daftar, identifier):
    for s in daftar:
        if s.identifier == identifier:
            return s
    raise KeyError(identifier)

def mat_polos(nama, hx, kasar=0.85, kilap_kain=0.0):
    nama = "WB_" + nama
    mat = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    keluar = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _set_input(bsdf, "Base Color", warna_linear(hx))
    _set_input(bsdf, "Roughness", kasar)
    _set_input(bsdf, "Sheen Weight", kilap_kain)
    _set_input(bsdf, "Sheen Roughness", 0.5)
    nt.links.new(bsdf.outputs["BSDF"], keluar.inputs["Surface"])
    mat.diffuse_color = warna_linear(hx)
    return mat

def mat_kain(nama, warna, warna_pola, pola="polos", skala=10):
    """Material kain: Principled + pola dari UV (UV dalam meter)."""
    mat = mat_polos(nama, warna, 0.9, 0.25)
    if pola == "polos":
        return mat
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")

    def M(op, a, b=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, val in enumerate((a, b)):
            if val is None:
                continue
            if isinstance(val, (int, float)):
                n.inputs[i].default_value = val
            else:
                nt.links.new(val, n.inputs[i])
        return n.outputs[0]

    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    pisah = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv.outputs["UV"], pisah.inputs[0])
    u = M("MULTIPLY", pisah.outputs[0], skala)
    v = M("MULTIPLY", pisah.outputs[1], skala)
    cx = M("SUBTRACT", M("FRACT", u), 0.5)
    cy = M("SUBTRACT", M("FRACT", v), 0.5)

    def panjang(a, b):
        return M("SQRT", M("ADD", M("MULTIPLY", a, a), M("MULTIPLY", b, b)))

    if pola == "garis":
        m = M("LESS_THAN", M("FRACT", v), 0.4)
    elif pola == "kotak":
        a = M("LESS_THAN", M("FRACT", u), 0.5)
        b = M("LESS_THAN", M("FRACT", v), 0.5)
        m = M("MULTIPLY", M("ADD", a, b), 0.5)
    elif pola == "polkadot":
        m = M("LESS_THAN", panjang(cx, cy), 0.22)
    elif pola == "bunga":
        sudut = M("ARCTAN2", cy, cx)
        tepi = M("ADD", 0.22, M("MULTIPLY", M("COSINE", M("MULTIPLY", sudut, 5)), 0.10))
        luar = M("LESS_THAN", panjang(cx, cy), tepi)
        inti = M("LESS_THAN", panjang(cx, cy), 0.07)
        m = M("SUBTRACT", luar, inti)
    elif pola == "kawung":
        p = M("MULTIPLY", M("ADD", cx, cy), 0.7071)
        q = M("MULTIPLY", M("SUBTRACT", cx, cy), 0.7071)

        def kelopak(a, b):
            da = M("DIVIDE", M("SUBTRACT", M("ABSOLUTE", a), 0.29), 0.24)
            db = M("DIVIDE", b, 0.13)
            d = panjang(da, db)
            # cincin luar + titik tengah kelopak
            isi = M("SUBTRACT", M("LESS_THAN", d, 1.0), M("LESS_THAN", d, 0.55))
            return M("ADD", isi, M("LESS_THAN", d, 0.2))

        m = M("MINIMUM", M("ADD", kelopak(p, q), kelopak(q, p)), 1.0)
    elif pola == "mega_mendung":
        gel = M("ABSOLUTE", M("SINE", M("MULTIPLY", u, math.pi)))
        y = M("ADD", v, M("MULTIPLY", gel, 0.45))
        m = M("LESS_THAN", M("FRACT", M("MULTIPLY", y, 2.5)), 0.3)
    elif pola == "parang":
        d = M("ADD", u, v)
        e = M("SUBTRACT", u, v)
        g = M("ADD", d, M("MULTIPLY", M("SINE", M("MULTIPLY", e, 2 * math.pi)), 0.2))
        m = M("LESS_THAN", M("FRACT", g), 0.35)
    else:
        raise ValueError("Pola tidak dikenal: " + pola)

    campur = nt.nodes.new("ShaderNodeMix")
    campur.data_type = "RGBA"
    nt.links.new(m, _soket(campur.inputs, "Factor_Float"))
    _soket(campur.inputs, "A_Color").default_value = warna_linear(warna)
    _soket(campur.inputs, "B_Color").default_value = warna_linear(warna_pola)
    nt.links.new(_soket(campur.outputs, "Result_Color"), bsdf.inputs["Base Color"])
    return mat

def bahan(kunci):
    return mat_kain("Kain_" + kunci, **KAIN[kunci])

# =====================================================================
# PEMBANGUN MESH
# =====================================================================
def objek_mesh(nama, verts, faces, mat, uvs=None, induk=None):
    """Buat objek mesh; uvs = daftar UV per loop (urut mengikuti faces)."""
    me = bpy.data.meshes.new("WB_" + nama)
    me.from_pydata(verts, [], faces)
    me.update()
    lapis = me.uv_layers.new(name="UVMap")
    if uvs is None:
        uvs = [(verts[i][0] + verts[i][1], verts[i][2]) for f in faces for i in f]
    for i, uv in enumerate(uvs):
        lapis.data[i].uv = uv
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    ob = bpy.data.objects.new("WB_" + nama, me)
    ob[TAG] = 1
    bpy.context.scene.collection.objects.link(ob)
    if induk is not None:
        ob.parent = induk
    return ob

def grid(nama, fn, nu, nv, mat, tutup=False, induk=None):
    """Permukaan parametrik fn(u, v), u,v dalam 0..1. UV = panjang busur."""
    P = [[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
    lebar = sum(sum(jarak3(r[i], r[i + 1]) for i in range(nu)) for r in P) / (nv + 1)
    tinggi = sum(sum(jarak3(P[j][i], P[j + 1][i]) for j in range(nv))
                 for i in range(nu + 1)) / (nu + 1)
    kol = nu if tutup else nu + 1
    verts = [P[j][i] for j in range(nv + 1) for i in range(kol)]
    faces, uvs = [], []
    for j in range(nv):
        for i in range(nu):
            a, b = i, (i + 1) % kol
            faces.append((j * kol + a, j * kol + b, (j + 1) * kol + b, (j + 1) * kol + a))
            for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1)):
                uvs.append(((i + di) / nu * lebar, (j + dj) / nv * tinggi))
    return objek_mesh(nama, verts, faces, mat, uvs, induk)

def tabung(nama, titik, jari, mat, sisi=8, induk=None):
    """Tabung mengikuti polyline; jari = angka atau daftar per titik."""
    n = len(titik)
    jj = jari if isinstance(jari, (list, tuple)) else [jari] * n
    verts, faces = [], []
    for k, p in enumerate(titik):
        a, b = titik[max(k - 1, 0)], titik[min(k + 1, n - 1)]
        t = [b[i] - a[i] for i in range(3)]
        L = math.sqrt(sum(c * c for c in t)) or 1.0
        t = [c / L for c in t]
        r = (0.0, 0.0, 1.0) if abs(t[2]) < 0.9 else (1.0, 0.0, 0.0)
        s = [t[1] * r[2] - t[2] * r[1], t[2] * r[0] - t[0] * r[2], t[0] * r[1] - t[1] * r[0]]
        L = math.sqrt(sum(c * c for c in s))
        s = [c / L for c in s]
        q = [t[1] * s[2] - t[2] * s[1], t[2] * s[0] - t[0] * s[2], t[0] * s[1] - t[1] * s[0]]
        for i in range(sisi):
            an = 2 * math.pi * i / sisi
            verts.append(tuple(p[c] + jj[k] * (math.cos(an) * s[c] + math.sin(an) * q[c])
                               for c in range(3)))
    for k in range(n - 1):
        for i in range(sisi):
            a, b = k * sisi + i, k * sisi + (i + 1) % sisi
            faces.append((a, b, b + sisi, a + sisi))
    faces.append(tuple(range(sisi))[::-1])
    faces.append(tuple(range((n - 1) * sisi, n * sisi)))
    return objek_mesh(nama, verts, faces, mat, None, induk)

def elips(nama, pusat, r, mat, induk=None, seg=24, ring=14):
    """Elipsoid tertutup."""
    def fn(u, v):
        a, b = 2 * math.pi * u, math.pi * (v - 0.5)
        return (pusat[0] + r[0] * math.cos(b) * math.cos(a),
                pusat[1] + r[1] * math.cos(b) * math.sin(a),
                pusat[2] + r[2] * math.sin(b))
    return grid(nama, fn, seg, ring, mat, True, induk)

def kotak_bulat(nama, pusat, ukuran, radius, mat, induk=None):
    """Balok bersudut tegak membulat (denah persegi membulat)."""
    w, d, h = ukuran
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(6):
            a = math.radians(a0 + k * 18)
            pts.append((pusat[0] + sx * (w / 2 - radius) + radius * math.cos(a),
                        pusat[1] + sy * (d / 2 - radius) + radius * math.sin(a)))
    n = len(pts)
    verts = [(x, y, pusat[2] + s * h / 2) for s in (-1, 1) for x, y in pts]
    faces = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    faces += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    ob = objek_mesh(nama, verts, faces, mat, None, induk)
    for p in ob.data.polygons:
        p.use_smooth = False
    return ob

def jahitan(nama, jalur, mat, induk=None, langkah=0.014):
    """Jahitan putus-putus sepanjang jalur (digabung dalam satu mesh)."""
    titik = [jalur[0]]
    for a, b in zip(jalur, jalur[1:]):
        n = max(1, int(jarak3(a, b) / langkah))
        titik += [tuple(lerp(a[c], b[c], k / n) for c in range(3)) for k in range(1, n + 1)]
    verts, faces, r = [], [], 0.0014
    for a, b in list(zip(titik, titik[1:]))[::2]:
        i0 = len(verts)
        for p in (a, b):
            verts += [(p[0] + r, p[1], p[2]), (p[0], p[1] - r, p[2]),
                      (p[0] - r, p[1], p[2]), (p[0], p[1], p[2] + r)]
        faces += [(i0 + k, i0 + (k + 1) % 4, i0 + 4 + (k + 1) % 4, i0 + 4 + k) for k in range(4)]
    return objek_mesh(nama, verts, faces, mat, None, induk)

def tepi_tipis(ob, tebal=None):
    """Solidify tipis + bevel kecil (panggil SETELAH pemasangan armature)."""
    s = ob.modifiers.new("Tebal", "SOLIDIFY")
    s.thickness = tebal or TEBAL_KAIN
    s.offset = 0.0
    b = ob.modifiers.new("TepiHalus", "BEVEL")
    b.width = (tebal or TEBAL_KAIN) * 0.25
    b.segments = 1
    b.limit_method = "ANGLE"
    return ob

# =====================================================================
# ANTI-TEMBUS
# =====================================================================
# Profil badan: (z, setengah_lebar, setengah_tebal)
PROFIL = [(0.34, 0.112, 0.090), (0.40, 0.128, 0.100), (0.46, 0.120, 0.094),
          (0.54, 0.132, 0.100), (0.59, 0.122, 0.090), (0.63, 0.062, 0.056)]
KEPALA_C = (0.0, 0.0, 0.86)
KEPALA_R = (0.22, 0.205, 0.215)

def jaga_jarak(titik, jarak=JARAK_KAIN, pakai_kepala=True):
    """Dorong titik ke luar badan/kepala sampai jarak minimum terpenuhi."""
    x, y, z = titik
    if PROFIL[0][0] <= z <= PROFIL[-1][0]:
        rx, ry = interp(PROFIL, z)
        rx, ry = rx + jarak, ry + jarak
        k = math.hypot(x / rx, y / ry)
        if 1e-6 < k < 1.0:
            x, y = x / k, y / k
    if pakai_kepala:
        d = [(p - c) for p, c in zip((x, y, z), KEPALA_C)]
        k = math.sqrt(sum((d[i] / (KEPALA_R[i] + jarak)) ** 2 for i in range(3)))
        if 1e-6 < k < 1.0:
            x, y, z = (KEPALA_C[i] + d[i] / k for i in range(3))
    return (x, y, z)

def periksa_jarak(ob, minimum=0.004):
    """Hitung vertex yang masih di dalam badan (seharusnya 0)."""
    n = sum(1 for v in ob.data.vertices
            if jarak3(tuple(v.co), jaga_jarak(tuple(v.co), minimum)) > 0.001)
    if n:
        print("[PERINGATAN] %s: %d vertex terlalu dekat badan" % (ob.name, n))
    return n

# =====================================================================
# RIG + PEMASANGAN KAIN
# =====================================================================
TULANG = {  # nama_logis: (kepala, ekor, induk)
    "pinggang": ((0, 0, 0.36), (0, 0, 0.46), None),
    "dada": ((0, 0, 0.46), (0, 0, 0.62), "pinggang"),
    "leher": ((0, 0, 0.62), (0, 0, 0.66), "dada"),
    "kepala": ((0, 0, 0.66), (0, 0, 1.08), "leher"),
}
for _s, _n in ((-1, "R"), (1, "L")):
    TULANG["lengan_atas." + _n] = ((_s * 0.145, 0, 0.575), (_s * 0.20, 0, 0.465), "dada")
    TULANG["lengan_bawah." + _n] = ((_s * 0.20, 0, 0.465), (_s * 0.245, 0, 0.355), "lengan_atas." + _n)
    TULANG["paha." + _n] = ((_s * 0.068, 0, 0.36), (_s * 0.068, 0, 0.21), "pinggang")
    TULANG["betis." + _n] = ((_s * 0.068, 0, 0.21), (_s * 0.068, 0, 0.05), "paha." + _n)

def buat_armature(nama, induk=None):
    data = bpy.data.armatures.new("WB_" + nama)
    arm = bpy.data.objects.new("WB_" + nama, data)
    arm[TAG] = 1
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (a, b, p) in TULANG.items():
        t = data.edit_bones.new(n)
        t.head, t.tail = a, b
        if p:
            t.parent = data.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    if induk is not None:
        arm.parent = induk
    return arm

def _jarak_segmen(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    L2 = sum(c * c for c in ab) or 1e-9
    t = jepit(sum((p[i] - a[i]) * ab[i] for i in range(3)) / L2)
    return jarak3(p, [a[i] + ab[i] * t for i in range(3)])

def pasang_ke_karakter(objek_kain, armature, peta_tulang=None, tulang=None):
    """Skinning otomatis berbasis jarak ke segmen tulang.
    peta_tulang : {nama_logis: nama_tulang_di_rig_anda}, default nama sama.
    tulang      : daftar nama logis yang boleh memengaruhi kain ini.
    Bobot: 2 tulang terdekat, proporsional 1/jarak^4 (halus di sambungan)."""
    peta = peta_tulang or {n: n for n in TULANG}
    bpy.context.view_layer.update()
    segmen = []
    for logis in (tulang or list(peta)):
        nama = peta.get(logis)
        b = armature.data.bones.get(nama) if nama else None
        if b is not None:
            segmen.append((nama, tuple(armature.matrix_world @ b.head_local),
                           tuple(armature.matrix_world @ b.tail_local)))
    if not segmen:
        raise ValueError("Tidak ada tulang cocok untuk " + objek_kain.name)
    grup = {s[0]: objek_kain.vertex_groups.get(s[0]) or objek_kain.vertex_groups.new(name=s[0])
            for s in segmen}
    for v in objek_kain.data.vertices:
        p = tuple(objek_kain.matrix_world @ v.co)
        dekat = sorted((_jarak_segmen(p, a, b), n) for n, a, b in segmen)[:2]
        bobot = [(n, 1.0 / max(d, 0.01) ** 4) for d, n in dekat]
        total = sum(w for _, w in bobot)
        for n, w in bobot:
            grup[n].add([v.index], w / total, "REPLACE")
    m = objek_kain.modifiers.new("Rig", "ARMATURE")
    m.object = armature
    return objek_kain

# =====================================================================
# ANIMASI GOYANG (shape key, loop mulus)
# =====================================================================
def beri_goyang(ob, bobot, amp, arah=(0.0, 1.0, 0.0), fase=0.0):
    """bobot(x,y,z) 0..1 ; 0 = titik tumpu yang tidak bergerak."""
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    for nama, geser in (("GoyangA", 0.0), ("GoyangB", math.pi / 2)):
        k = ob.shape_key_add(name=nama, from_mix=False)
        k.slider_min, k.slider_max = -1.0, 1.0
        for i, v in enumerate(ob.data.vertices):
            x, y, z = v.co
            w = bobot(x, y, z) * amp * AMP_GOYANG
            g = math.cos(x * 9 + z * 6 + geser)   # gelombang merambat
            k.data[i].co = (x + arah[0] * w * g, y + arah[1] * w * g, z + arah[2] * w * g)
        for f in range(FRAME_AWAL, FRAME_AKHIR + 2, 4):
            t = (f - FRAME_AWAL) / (FRAME_AKHIR - FRAME_AWAL + 1)
            sudut = 2 * math.pi * SIKLUS_GOYANG * t + fase
            k.value = math.sin(sudut) if nama == "GoyangA" else math.cos(sudut) * 0.6
            k.keyframe_insert("value", frame=f)

# =====================================================================
# 1. CELEMEK WARTEG
# =====================================================================
def selubung_rok(z):
    """Setengah lebar/tebal terluar pakaian bawah pada ketinggian z."""
    if z >= 0.43:
        rx, ry = interp(PROFIL, z)
        return rx + 0.016 + 0.008 * KEKUATAN_LIPATAN, ry + 0.016 + 0.008 * KEKUATAN_LIPATAN
    t = jepit((0.43 - z) / 0.29)
    return lerp(0.145, 0.205, t), lerp(0.118, 0.172, t)

def buat_celemek(nama, arm, induk, selubung=selubung_rok):
    mat, mat_saku = bahan("celemek"), bahan("saku")
    benang = mat_polos("Benang", "#F3E3C3")
    atas, pinggang, bawah = 0.585, 0.43, 0.185

    def setengah(z):
        # dada persegi, lalu melebar ke panel bawah; sudut membulat
        if z >= 0.47:
            w = 0.082
        elif z >= pinggang:
            w = lerp(0.128, 0.082, halus((z - pinggang) / 0.04))
        else:
            w = lerp(0.128, 0.158, (pinggang - z) / (pinggang - bawah))
        for tepi, r in ((atas, 0.022), (bawah, 0.032)):
            d = abs(z - tepi)
            if d < r:
                w -= r - math.sqrt(max(0.0, r * r - (r - d) ** 2))
        return w

    def depan(x, z, lebih=0.0):
        rx, ry = selubung(z)
        k = jepit(x / (rx + 0.02), -0.96, 0.96)
        y = -(ry + 0.02) * math.sqrt(1 - k * k)
        jatuh = halus((pinggang - z) / (pinggang - bawah))
        y -= 0.014 * KEKUATAN_LIPATAN * jatuh * lipatan(x / 0.32, 4, 1)
        return (x, y - lebih, z)

    def panel(u, v):
        z = lerp(atas, bawah, v)
        return depan(lerp(-1, 1, u) * setengah(z), z)

    bagian = [grid(nama + "_Panel", panel, 30, 48, mat, induk=induk)]
    bagian.append(grid(nama + "_Saku",
        lambda u, v: _saku(depan, u, v), 16, 10, mat_saku, induk=induk))
    # jahitan tepi celemek dan saku
    vs = [i / 40 for i in range(41)]
    keliling = [panel(0.035, v * 0.97 + 0.015) for v in vs]
    keliling += [panel(u, 0.985) for u in vs[2:-1]]
    keliling += [panel(0.965, 0.985 - v * 0.97) for v in vs]
    keliling += [panel(u, 0.015) for u in reversed(vs[2:-1])]
    bagian.append(jahitan(nama + "_JahitTepi",
                          [(p[0], p[1] - 0.004, p[2]) for p in keliling], benang, induk))
    sk = ([(0.06, 0.05), (0.06, 0.8), (0.14, 0.93), (0.86, 0.93), (0.94, 0.8), (0.94, 0.05)]
          + [(0.06, 0.05)])
    jalur = []
    for (u0, v0), (u1, v1) in zip(sk, sk[1:]):
        for k in range(10):
            p = _saku(depan, lerp(u0, u1, k / 10), lerp(v0, v1, k / 10))
            jalur.append((p[0], p[1] - 0.004, p[2]))
    bagian.append(jahitan(nama + "_JahitSaku", jalur, benang, induk, 0.011))

    # tali leher: dari sudut dada, lewat bahu, ke belakang leher
    kiri = [depan(-0.064, 0.58), (-0.072, -0.082, 0.628), (-0.074, -0.02, 0.648),
            (-0.062, 0.045, 0.652), (-0.03, 0.074, 0.652), (0.0, 0.08, 0.652)]
    leher = kiri + [(-x, y, z) for x, y, z in reversed(kiri[:-1])]
    bagian.append(tabung(nama + "_TaliLeher", leher, 0.0085, mat, induk=induk))

    # tali pinggang melingkar
    def cincin(a, z):
        rx, ry = selubung(z)
        return ((rx + 0.022) * math.sin(a), -(ry + 0.022) * math.cos(a), z)

    bagian.append(grid(nama + "_TaliPinggang",
        lambda u, v: cincin(2 * math.pi * u, pinggang + 0.011 - 0.022 * v),
        64, 2, mat, True, induk))

    # simpul, dua loop, dua ujung menjuntai di belakang
    yb = selubung(pinggang)[1] + 0.034
    bagian.append(elips(nama + "_Simpul", (0, yb, pinggang), (0.02, 0.014, 0.017), mat, induk))
    for s in (-1, 1):
        loop = [(s * 0.038 * (1 - math.cos(t)), yb + 0.006,
                 pinggang + 0.02 * math.sin(t)) for t in [2 * math.pi * k / 16 for k in range(17)]]
        bagian.append(tabung("%s_Loop%d" % (nama, s), loop, 0.007, mat, induk=induk))
        ekor = []
        for k in range(12):
            t = k / 11
            z = pinggang - 0.008 - 0.17 * t
            ekor.append((s * (0.01 + 0.05 * t + 0.006 * math.sin(t * 7)),
                         selubung(z)[1] + 0.03 + 0.008 * t, z))
        e = tabung("%s_Ujung%d" % (nama, s), ekor, 0.008, mat, induk=induk)
        beri_goyang(e, lambda x, y, z: halus((pinggang - z) / 0.17), 0.012, fase=s)
        bagian.append(e)

    for ob in bagian:
        pasang_ke_karakter(ob, arm, tulang=["pinggang", "dada"])
    for ob in bagian[:2]:
        tepi_tipis(ob)
    for ob in bagian[:4]:        # panel, saku, dan kedua jahitan bergerak bersama
        beri_goyang(ob, lambda x, y, z: halus((pinggang - z) / 0.24) ** 2, 0.007,
                    arah=(0.0, -0.5, 0.0))
    return bagian

def _saku(depan, u, v):
    """Kantong depan persegi membulat (v=0 atas)."""
    w = 0.082
    if v > 0.7:
        w -= 0.022 * (1 - math.sqrt(max(0.0, 1 - ((v - 0.7) / 0.3) ** 2)))
    return depan(lerp(-w, w, u), lerp(0.385, 0.285, v), 0.008)

# =====================================================================
# 2. KERUDUNG
# =====================================================================
def buat_kerudung(nama, arm, induk):
    mat = bahan("kerudung")
    buka = math.radians(49)      # setengah sudut lubang wajah

    def tudung(u, v):
        a = 2 * math.pi * u
        b = lerp(buka, math.pi - 0.02, v)
        d = (math.sin(b) * math.cos(a), -math.cos(b), math.sin(b) * math.sin(a))
        g = 0.018 + 0.007 * KEKUATAN_LIPATAN * halus(v * 2) * (1 - v) * lipatan(u, 9, 2)
        p = tuple(KEPALA_C[i] + (KEPALA_R[i] + g) * d[i] for i in range(3))
        return jaga_jarak(p, 0.014)

    TIRAI = [(0.44, 0.205, 0.165), (0.52, 0.218, 0.168), (0.59, 0.212, 0.160),
             (0.65, 0.180, 0.165), (0.715, 0.160, 0.165)]

    def tirai(u, v):
        a = 2 * math.pi * u              # a = 0 di depan
        ujung = 0.50 - 0.055 * max(0.0, math.cos(a)) ** 4 - 0.02 * max(0.0, -math.cos(a)) ** 2
        z = lerp(0.715, ujung, v)
        rx, ry = interp(TIRAI, z)
        g = 0.016 * KEKUATAN_LIPATAN * halus(v) * lipatan(u, 11, 3)
        return jaga_jarak(((rx + g) * math.sin(a), -(ry + g) * math.cos(a), z), 0.022)

    t = grid(nama + "_Tudung", tudung, 56, 22, mat, True, induk)
    r = grid(nama + "_Tirai", tirai, 72, 20, mat, True, induk)
    rim = [tudung(k / 48, 0.0) for k in range(49)]
    lis = tabung(nama + "_LisWajah", rim, 0.009, mat, induk=induk)
    pasang_ke_karakter(t, arm, tulang=["kepala"])
    pasang_ke_karakter(lis, arm, tulang=["kepala"])
    pasang_ke_karakter(r, arm, tulang=["dada", "kepala"])
    for ob in (t, r):
        tepi_tipis(ob)
    beri_goyang(r, lambda x, y, z: halus((0.63 - z) / 0.18), 0.008)
    return [t, r, lis]

# =====================================================================
# 3. BAJU / KAOS
# =====================================================================
def buat_baju(nama, arm, induk, kunci="kaos", bawah=0.385):
    mat = bahan(kunci)

    def badan(u, v):
        a = 2 * math.pi * u
        z = lerp(0.628, bawah, v)
        rx, ry = interp(PROFIL, z)
        kerut = lipatan(u, 13, 4) * (math.exp(-((z - 0.425) / 0.028) ** 2)
                + math.exp(-((z - 0.54) / 0.025) ** 2) * abs(math.sin(a)) ** 3)
        g = 0.015 + 0.008 * KEKUATAN_LIPATAN * kerut
        return ((rx + g) * math.sin(a), -(ry + g) * math.cos(a), z)

    b = grid(nama + "_Badan", badan, 64, 30, mat, True, induk)
    kerah = tabung(nama + "_Kerah", [badan(k / 40, 0.0) for k in range(41)], 0.01, mat, induk=induk)
    kelim = tabung(nama + "_Kelim", [badan(k / 64, 1.0) for k in range(65)], 0.0055, mat, induk=induk)
    pasang_ke_karakter(b, arm, tulang=["pinggang", "dada"])
    pasang_ke_karakter(kerah, arm, tulang=["dada"])
    pasang_ke_karakter(kelim, arm, tulang=["pinggang"])
    tepi_tipis(b)
    hasil = [b, kerah, kelim]
    for sisi, s in (("R", -1), ("L", 1)):
        a0, a1, _ = TULANG["lengan_atas." + sisi]

        def lengan(u, v, a0=a0, a1=a1, s=s):
            t = v * 0.66 - 0.08
            pusat = [lerp(a0[i], a1[i], t) for i in range(3)]
            r = lerp(0.052, 0.05, v) + 0.005 * lipatan(u, 6, 7) * math.exp(-((v - 0.2) / 0.18) ** 2)
            an = 2 * math.pi * u
            # sumbu penampang tegak lurus lengan
            return (pusat[0] + r * math.cos(an) * 0.894 * s * -1,
                    pusat[1] + r * math.sin(an),
                    pusat[2] - r * math.cos(an) * 0.447)

        l = grid(nama + "_Lengan" + sisi, lengan, 24, 10, mat, True, induk)
        u_ = tabung(nama + "_KelimLengan" + sisi, [lengan(k / 24, 1.0) for k in range(25)],
                    0.005, mat, induk=induk)
        for ob in (l, u_):
            pasang_ke_karakter(ob, arm, tulang=["lengan_atas." + sisi])
        tepi_tipis(l)
        hasil += [l, u_]
    return hasil

# =====================================================================
# 4. CELANA
# =====================================================================
def buat_celana(nama, arm, induk, kunci="celana"):
    mat = bahan(kunci)

    def pinggul(u, v):
        a = 2 * math.pi * u
        z = lerp(0.425, 0.335, v)
        rx, ry = interp(PROFIL, z)
        return ((rx + 0.01) * math.sin(a), -(ry + 0.01) * math.cos(a), z)

    p = grid(nama + "_Pinggul", pinggul, 48, 8, mat, True, induk)
    ban = tabung(nama + "_Ban", [pinggul(k / 48, 0.02) for k in range(49)], 0.008, mat, induk=induk)
    for ob in (p, ban):
        pasang_ke_karakter(ob, arm, tulang=["pinggang"])
    tepi_tipis(p)
    hasil = [p, ban]
    for sisi, s in (("R", -1), ("L", 1)):
        def kaki(u, v, s=s):
            a = 2 * math.pi * u
            z = lerp(0.36, 0.07, v)
            lutut = math.exp(-((z - 0.21) / 0.04) ** 2) * (0.5 + 0.5 * math.sin(z * 230 + 2 * a))
            r = lerp(0.066, 0.061, v) + 0.006 * KEKUATAN_LIPATAN * lutut
            return (s * 0.069 + r * math.sin(a), -r * math.cos(a), z)

        k = grid(nama + "_Kaki" + sisi, kaki, 32, 40, mat, True, induk)
        h = tabung(nama + "_Kelim" + sisi, [kaki(i / 32, 1.0) for i in range(33)], 0.006, mat, induk=induk)
        for ob in (k, h):
            pasang_ke_karakter(ob, arm, tulang=["paha." + sisi, "betis." + sisi])
        tepi_tipis(k)
        hasil += [k, h]
    return hasil

# =====================================================================
# 5. ROK
# =====================================================================
def buat_rok(nama, arm, induk, kunci="rok"):
    mat = bahan(kunci)

    def rok(u, v):
        a = 2 * math.pi * u
        z = lerp(0.43, 0.14, v)
        if v > 0.97:
            z += 0.008 * math.sin(a * 14)        # kelim bergelombang
        rx = lerp(0.138, 0.192, v)
        ry = lerp(0.112, 0.160, v)
        g = 0.014 * KEKUATAN_LIPATAN * v * (0.5 + 0.5 * math.cos(a * 14))  # plisket
        return ((rx + g) * math.sin(a), -(ry + g) * math.cos(a), z)

    r = grid(nama + "_Rok", rok, 112, 24, mat, True, induk)
    ban = tabung(nama + "_Ban", [rok(k / 56, 0.0) for k in range(57)], 0.008, mat, induk=induk)
    pasang_ke_karakter(r, arm, tulang=["pinggang", "paha.L", "paha.R"])
    pasang_ke_karakter(ban, arm, tulang=["pinggang"])
    tepi_tipis(r)
    beri_goyang(r, lambda x, y, z: halus((0.43 - z) / 0.29) ** 2, 0.006, arah=(1.0, 0.0, 0.0))
    return [r, ban]

# =====================================================================
# 6. SARUNG
# =====================================================================
def buat_sarung(nama, arm, induk):
    mat = bahan("sarung")

    def lingkar(a, z, g):
        t = (0.43 - z) / 0.33
        return ((lerp(0.142, 0.150, t) + g) * math.sin(a), -(lerp(0.116, 0.128, t) + g) * math.cos(a), z)

    def badan(u, v):
        a = 2 * math.pi * u
        g = 0.007 * KEKUATAN_LIPATAN * halus(v * 1.5) * lipatan(u, 8, 8)
        return lingkar(a, lerp(0.43, 0.10, v), g)

    def lipat_depan(u, v):
        a = lerp(-0.15, 0.85, u)
        pleat = 0.012 * KEKUATAN_LIPATAN * (0.3 + 0.7 * v) * (0.5 + 0.5 * math.sin(u * math.pi * 6))
        return lingkar(a, lerp(0.425, 0.105, v), 0.011 + pleat * (1 - u * 0.6))

    b = grid(nama + "_Badan", badan, 64, 28, mat, True, induk)
    f = grid(nama + "_Lipatan", lipat_depan, 30, 28, mat, False, induk)
    gulung = tabung(nama + "_Gulungan", [lingkar(2 * math.pi * k / 48, 0.428, 0.012) for k in range(49)],
                    0.013, mat, induk=induk)
    for ob in (b, f):
        pasang_ke_karakter(ob, arm, tulang=["pinggang", "paha.L", "paha.R"])
        tepi_tipis(ob)
    pasang_ke_karakter(gulung, arm, tulang=["pinggang"])
    return [b, f, gulung]

# =====================================================================
# 7. HANDUK DI BAHU
# =====================================================================
def buat_handuk(nama, arm, induk, sisi=1):
    mat = bahan("handuk")
    # jalur (y, z): depan bawah -> atas bahu -> belakang bawah
    jalur = [(-0.142, 0.36), (-0.140, 0.47), (-0.134, 0.55), (-0.112, 0.604), (-0.065, 0.636),
             (0.0, 0.646), (0.065, 0.636), (0.112, 0.604), (0.134, 0.55), (0.14, 0.41)]

    def kain(u, v):
        t = v * (len(jalur) - 1)
        i = min(int(t), len(jalur) - 2)
        y = lerp(jalur[i][0], jalur[i + 1][0], t - i)
        z = lerp(jalur[i][1], jalur[i + 1][1], t - i)
        x = sisi * 0.088 + lerp(-0.042, 0.042, u) * (0.9 + 0.1 * abs(2 * v - 1))
        g = 0.008 * KEKUATAN_LIPATAN * abs(2 * v - 1) * lipatan(u, 2, 9)
        y += g if y > 0 else -g
        return jaga_jarak((x, y, z), 0.027, False)

    h = grid(nama + "_Handuk", kain, 14, 60, mat, induk=induk)
    bagian = [h]
    for v in (0.0, 1.0):
        for k in range(12):
            a = kain((k + 0.5) / 12, v)
            b = (a[0] + 0.003 * acak(k, int(v)), a[1], a[2] - 0.028)
            bagian.append(tabung("%s_Rumbai%d_%d" % (nama, int(v), k), [a, b], 0.0022, mat, 5, induk))
    for ob in bagian:
        pasang_ke_karakter(ob, arm, tulang=["dada"])
        beri_goyang(ob, lambda x, y, z: halus((0.55 - z) / 0.19), 0.01)
    tepi_tipis(h, 0.009)
    return bagian

# =====================================================================
# DRAPE KOTAK: mesin bersama taplak, sprei, selimut
# =====================================================================
def drape_kotak(nama, mat, pusat, lebar, dalam, jatuh, sudut=0.04, mekar=0.1,
                lipat=0.02, kerut=0.003, induk=None, seed=10, jarak=0.008, n=(60, 48),
                jatuh_kiri=True):
    """Kain persegi di atas balok (lebar x dalam, permukaan atas di pusat.z),
    menggantung sepanjang `jatuh`. Tumpuan = permukaan atas.
    jatuh_kiri=False: sisi -X tetap rebah di atas (ujung selimut di kasur)."""
    cx, cy, ztop = pusat
    hx, hy = lebar / 2 - sudut, dalam / 2 - sudut   # persegi dalam
    lekuk = 0.006                  # tepi atas balok: ditekuk rapat, tak tertembus
    rata = sudut - lekuk           # bagian datar sebelum mulai menekuk
    tekuk = jarak + lekuk
    busur = tekuk * math.pi / 2
    total = rata + busur + jatuh
    kiri = -hx - total if jatuh_kiri else -lebar / 2
    batas_kiri = -hx if jatuh_kiri else -lebar / 2

    def fn(u, v):
        s = lerp(kiri, hx + total, u)
        t = lerp(-hy - total, hy + total, v)
        qx, qy = jepit(s, batas_kiri, hx), jepit(t, -hy, hy)
        ex, ey = s - qx, t - qy
        e = math.hypot(ex, ey)
        datar = kerut * (0.5 + 0.5 * acak(s * 17 + 3.1 * acak(t * 13, seed), seed))
        if e < 1e-9:
            return (cx + s, cy + t, ztop + jarak + datar)
        dx, dy = ex / e, ey / e
        e = min(e, total)                 # sudut tidak menjuntai lebih panjang
        if e <= rata:
            return (cx + qx + dx * e, cy + qy + dy * e, ztop + jarak + datar)
        if e <= rata + busur:
            a = (e - rata) / tekuk
            luar, z = rata + tekuk * math.sin(a), ztop - lekuk + tekuk * math.cos(a)
            z += datar * math.cos(a)
        else:
            h = e - rata - busur
            sisa = halus(h / max(jatuh, 1e-6))
            keliling = math.atan2(dy, dx) + (qx + qy) * 6
            gelombang = 0.5 + 0.5 * math.sin(keliling * 5 + acak((qx - qy) * 8, seed))
            pojok = abs(2 * dx * dy)      # lipatan ekstra di 4 sudut
            luar = rata + tekuk + mekar * h + lipat * KEKUATAN_LIPATAN * sisa * (gelombang + 1.3 * pojok)
            z = ztop - lekuk - h
        return (cx + qx + dx * luar, cy + qy + dy * luar, z)

    return grid(nama, fn, n[0], n[1], mat, False, induk)

# =====================================================================
# 8. TAPLAK MEJA
# =====================================================================
def buat_taplak(nama, pusat, lebar, dalam, induk=None):
    ob = drape_kotak(nama, bahan("taplak"), pusat, lebar, dalam, 0.22,
                     sudut=0.02, mekar=0.14, lipat=0.028, kerut=0.0015, induk=induk)
    beri_goyang(ob, lambda x, y, z: halus((pusat[2] - 0.08 - z) / 0.16), 0.004)
    tepi_tipis(ob)
    return ob

# =====================================================================
# 9. GORDEN
# =====================================================================
def buat_gorden(nama, pusat_atas, lebar, tinggi, induk=None):
    """Dua panel bergelombang + rel + ring. pusat_atas = tengah rel."""
    mat, logam = bahan("gorden"), mat_polos("Logam", "#7A6A58", 0.35)
    cx, cy, cz = pusat_atas
    hasil = [tabung(nama + "_Rel", [(cx - lebar / 2 - 0.08, cy, cz), (cx + lebar / 2 + 0.08, cy, cz)],
                    0.018, logam, induk=induk)]
    pw = lebar * 0.36
    for idx, s in enumerate((-1, 1)):
        x0 = cx + s * (lebar / 2 - pw / 2)

        def panel(u, v, x0=x0, s=s):
            sebar = 1 + 0.08 * v
            amp = (0.022 + 0.022 * v) * KEKUATAN_LIPATAN
            return (x0 + (u - 0.5) * pw * sebar,
                    cy + amp * math.sin(u * 2 * math.pi * 5),
                    cz - 0.045 - v * tinggi)

        p = grid("%s_Panel%d" % (nama, idx), panel, 60, 36, mat, induk=induk)
        beri_goyang(p, lambda x, y, z: halus((cz - 0.1 - z) / tinggi) ** 1.5, 0.045, fase=idx * 1.4)
        tepi_tipis(p)
        hasil.append(p)
        for k in range(6):
            x = panel((k * 4 + 1) / 24.0, 0)[0]
            ring = [(x, cy + 0.03 * math.cos(a), cz - 0.008 + 0.03 * math.sin(a))
                    for a in [2 * math.pi * i / 16 for i in range(17)]]
            hasil.append(tabung("%s_Ring%d_%d" % (nama, idx, k), ring, 0.005, logam, 6, induk))
            kait = [(x, cy, cz - 0.035), panel((k * 4 + 1) / 24.0, 0)]
            hasil.append(tabung("%s_Kait%d_%d" % (nama, idx, k), kait, 0.004, logam, 5, induk))
    return hasil

# =====================================================================
# 10. JEMURAN
# =====================================================================
def buat_jemuran(nama, x0, x1, y, z, induk=None):
    """Tali dari x0 ke x1 di ketinggian z + kaos, celana, handuk + jepitan."""
    tali_m = mat_polos("Tali", "#C9B48A")
    jepit_m = mat_polos("Jepitan", "#E9B93C", 0.5)
    tiang = mat_polos("Kayu", "#8A5A36", 0.7)

    def z_tali(x):
        t = (x - x0) / (x1 - x0)
        return z - 0.04 * 4 * t * (1 - t)

    hasil = [tabung(nama + "_Tali", [(lerp(x0, x1, k / 30), y, z_tali(lerp(x0, x1, k / 30)))
                                     for k in range(31)], 0.006, tali_m, induk=induk)]
    for i, x in enumerate((x0, x1)):
        hasil.append(tabung("%s_Tiang%d" % (nama, i), [(x, y, z - 0.95), (x, y, z + 0.04)],
                            0.022, tiang, induk=induk))

    def gantung(label, cx, fn, mat, pin_dx, fase, nu=24, nv=28):
        def f(u, v):
            dx, turun = fn(u, v)
            px = cx + dx
            g = 0.012 * KEKUATAN_LIPATAN * halus(turun / 0.3) * math.sin(u * 17 + turun * 8)
            return (px, y + g, z_tali(px) - turun)

        ob = grid(label, f, nu, nv, mat, induk=induk)
        beri_goyang(ob, lambda px, py, pz: halus((z_tali(px) - pz) / 0.32), 0.05, fase=fase)
        tepi_tipis(ob)
        hasil.append(ob)
        for s in pin_dx:
            px = cx + s
            hasil.append(kotak_bulat(label + "_Jepit%d" % int(s * 1000),
                                     (px, y - 0.012, z_tali(px) + 0.008),
                                     (0.022, 0.022, 0.07), 0.006, jepit_m, induk))

    lebar = x1 - x0

    def kaos(u, v):
        w = lerp(0.19, 0.115, halus((v - 0.26) / 0.1))
        lengkung = 0.035 * max(0.0, 1 - abs(u - 0.5) * 5) * max(0.0, 1 - v * 8)  # lubang leher
        return ((u - 0.5) * 2 * w, v * 0.36 + lengkung)

    gantung(nama + "_Kaos", x0 + lebar * 0.2, kaos, bahan("kaos2"), (-0.09, 0.09), 0.0)

    cx_cel = x0 + lebar * 0.52
    gantung(nama + "_CelanaBan", cx_cel, lambda u, v: ((u - 0.5) * 0.24, v * 0.11),
            bahan("celana"), (-0.1, 0.1), 1.3, 16, 8)
    for s in (-1, 1):
        def kaki(u, v, s=s):
            dalam_x = 0.0 if s > 0 else 1.0
            celah = 0.014 * halus(v * 3)
            tepi_luar = lerp(0.12, 0.11, v)
            tepi_dalam = celah
            a = u if dalam_x == 0.0 else 1 - u
            return (s * lerp(tepi_dalam, tepi_luar, a), 0.11 + v * 0.3)

        gantung(nama + "_CelanaKaki%d" % s, cx_cel, kaki, bahan("celana"), (), 1.3, 10, 22)

    gantung(nama + "_Handuk", x0 + lebar * 0.82,
            lambda u, v: ((u - 0.5) * (0.24 + 0.02 * v), v * 0.42), bahan("handuk"), (-0.095, 0.095), 2.4)
    return hasil

# =====================================================================
# 11 & 12. SELIMUT DAN SPREI
# =====================================================================
def buat_sprei(nama, pusat, lebar, dalam, tebal_kasur, induk=None):
    ob = drape_kotak(nama, bahan("sprei"), pusat, lebar, dalam, tebal_kasur - 0.05,
                     sudut=0.05, mekar=0.0, lipat=0.003, kerut=0.004, induk=induk, seed=21)
    tepi_tipis(ob)
    return ob

def buat_selimut(nama, pusat, lebar, dalam, induk=None):
    ob = drape_kotak(nama, bahan("selimut"), pusat, lebar, dalam, 0.17, sudut=0.075,
                     mekar=0.12, lipat=0.022, kerut=0.035, induk=induk, seed=31, jarak=0.022,
                     jatuh_kiri=False)
    beri_goyang(ob, lambda x, y, z: halus((pusat[2] - 0.1 - z) / 0.15), 0.004)
    tepi_tipis(ob, 0.014)
    return ob

# =====================================================================
# 13. KAIN LAP
# =====================================================================
def buat_lap(nama, posisi, mode="meja", arm=None, induk=None, tulang="lengan_bawah.L"):
    """mode 'meja': posisi = titik di permukaan meja.
       mode 'gantung': posisi = titik genggam/kait (lipatan mengumpul di sana)."""
    px, py, pz = posisi

    def meja(u, v):
        a = 0.45
        x, y = (u - 0.5) * 0.2, (v - 0.5) * 0.18
        kerut = 0.024 * KEKUATAN_LIPATAN * max(0.0, acak(u * 4 + 2 * acak(v * 3, 40), 41))
        return (px + x * math.cos(a) - y * math.sin(a),
                py + x * math.sin(a) + y * math.cos(a), pz + 0.006 + kerut)

    def gantung(u, v):
        w = lerp(0.014, 0.085, halus(v * 1.3))
        g = 0.016 * KEKUATAN_LIPATAN * halus(v * 2) * (1 + math.sin(u * math.pi * 5))
        return (px + (u - 0.5) * 2 * w, py - g, pz - v * 0.19 - 0.025 * v * abs(u - 0.5))

    ob = grid(nama, meja if mode == "meja" else gantung, 24, 24, bahan("lap"), induk=induk)
    if mode == "gantung":
        if arm is not None:
            pasang_ke_karakter(ob, arm, tulang=[tulang])
        beri_goyang(ob, lambda x, y, z: halus((pz - z) / 0.19), 0.012)
    tepi_tipis(ob)
    return ob

# =====================================================================
# KARAKTER CHIBI CONTOH
# =====================================================================
def buat_karakter(nama, posisi, rambut="pendek", putar=0.0):
    akar = bpy.data.objects.new("WB_" + nama + "_Akar", None)
    akar[TAG] = 1
    bpy.context.scene.collection.objects.link(akar)
    arm = buat_armature(nama + "_Rig", akar)
    kulit = mat_polos("Kulit", "#E8B48C", 0.65)
    hitam = mat_polos("Hitam", "#17120F", 0.55)
    pipi = mat_polos("Pipi", "#E0736A", 0.8)

    def pasang(ob, *tulang):
        pasang_ke_karakter(ob, arm, tulang=list(tulang))

    def torso(u, v):
        a = 2 * math.pi * u
        z = lerp(0.34, 0.63, v)
        rx, ry = interp(PROFIL, z)
        k = 0.3 if v in (0.0, 1.0) else 1.0
        return (rx * k * math.sin(a), -ry * k * math.cos(a), z)

    pasang(grid(nama + "_Torso", torso, 40, 24, kulit, True, akar), "pinggang", "dada")
    pasang(tabung(nama + "_Leher", [(0, 0, 0.6), (0, 0, 0.68)], 0.047, kulit, 16, akar), "leher")
    pasang(elips(nama + "_Kepala", KEPALA_C, KEPALA_R, kulit, akar, 40, 24), "kepala")
    for s, sisi in ((-1, "R"), (1, "L")):
        for x, z, r, m in ((0.075, 0.85, (0.021, 0.012, 0.03), hitam),
                           (0.125, 0.80, (0.026, 0.008, 0.016), pipi)):
            k = math.sqrt(max(0.0, 1 - (x / KEPALA_R[0]) ** 2 - ((z - 0.86) / KEPALA_R[2]) ** 2))
            pasang(elips("%s_Wajah%s%d" % (nama, sisi, int(z * 100)),
                         (s * x, -KEPALA_R[1] * k, z), r, m, akar, 12, 8), "kepala")
        for bagian, r in (("lengan_atas.", 0.037), ("lengan_bawah.", 0.033),
                          ("paha.", 0.052), ("betis.", 0.045)):
            a, b, _ = TULANG[bagian + sisi]
            pasang(tabung(nama + bagian + sisi, [a, b], r, kulit, 14, akar), bagian + sisi)
        pasang(elips(nama + "_Tangan" + sisi, (s * 0.252, 0, 0.34), (0.037, 0.037, 0.042), kulit, akar),
               "lengan_bawah." + sisi)
        pasang(elips(nama + "_Sepatu" + sisi, (s * 0.069, -0.025, 0.035), (0.06, 0.085, 0.038), hitam, akar),
               "betis." + sisi)
    mulut = [(x, -KEPALA_R[1] * math.sqrt(1 - (x / 0.22) ** 2 - 0.08) - 0.003, 0.79 + 9 * x * x)
             for x in (-0.028, -0.014, 0.0, 0.014, 0.028)]
    pasang(tabung(nama + "_Mulut", mulut, 0.0045, hitam, 6, akar), "kepala")

    if rambut in ("pendek", "panjang"):
        def topi(u, v):
            a = 2 * math.pi * u
            b = lerp(math.radians(55), math.pi - 0.02, v)
            d = (math.sin(b) * math.cos(a), -math.cos(b), math.sin(b) * math.sin(a))
            c = [KEPALA_C[i] + (KEPALA_R[i] + 0.012) * d[i] for i in range(3)]
            if rambut == "pendek" and c[2] < 0.80:
                c = [c[0] * 0.95, c[1] * 0.95, 0.80]
            return tuple(c)

        pasang(grid(nama + "_Rambut", topi, 40, 18, hitam, True, akar), "kepala")
    if rambut == "panjang":
        pasang(grid(nama + "_RambutBelakang",
                    lambda u, v: (lerp(-0.18, 0.18, u) * (1 - 0.2 * v),
                                  0.12 + 0.09 * math.sin(u * math.pi) * (1 - 0.35 * v),
                                  lerp(0.87, 0.55, v)), 20, 16, hitam, False, akar), "kepala", "dada")
        kuning = mat_polos("JepitRambut", "#F2C230", 0.4)
        pasang(elips(nama + "_Jepit", (0.155, -0.14, 0.975), (0.035, 0.018, 0.015), kuning, akar), "kepala")

    akar.location = posisi
    akar.rotation_euler = (0.0, 0.0, putar)
    akar.scale = (UKURAN_KARAKTER,) * 3
    return akar, arm

def animasi_tubuh(arm, fase=0.0):
    """Gerak halus kepala, dada, lengan agar kain terlihat mengikuti tulang."""
    gerak = {"kepala": (1, 0.05), "dada": (0, 0.025),
             "lengan_atas.L": (2, 0.07), "lengan_atas.R": (2, -0.07)}
    for nama, (sumbu, besar) in gerak.items():
        pb = arm.pose.bones[nama]
        pb.rotation_mode = "XYZ"
        for f in range(FRAME_AWAL, FRAME_AKHIR + 2, 6):
            t = (f - FRAME_AWAL) / (FRAME_AKHIR - FRAME_AWAL + 1)
            rot = [0.0, 0.0, 0.0]
            rot[sumbu] = besar * math.sin(2 * math.pi * SIKLUS_GOYANG * t + fase)
            pb.rotation_euler = rot
            pb.keyframe_insert("rotation_euler", frame=f)

# =====================================================================
# ADEGAN CONTOH
# =====================================================================
def bersihkan():
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    bawaan = () if bpy.data.filepath else ("Cube", "Camera", "Light")
    for ob in list(bpy.data.objects):
        if ob.get(TAG) or ob.name in bawaan:
            bpy.data.objects.remove(ob, do_unlink=True)
    for kumpulan in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials,
                     bpy.data.cameras, bpy.data.lights, bpy.data.worlds):
        for d in list(kumpulan):
            if d.name.startswith("WB_") and d.users == 0:
                kumpulan.remove(d)

def buat_adegan():
    kayu = mat_polos("Kayu", "#8A5A36", 0.7)
    lantai = mat_polos("Lantai", "#B89471", 0.8)
    dinding = mat_polos("Dinding", "#E9DCC3", 0.95)
    kasur = mat_polos("Kasur", "#D8D2C4", 0.9)
    kaca = mat_polos("Kaca", "#8CC4E8", 0.2)

    kotak_bulat("Dinding", (0, 0.72, 2.5), (3.5, 0.06, 5.8), 0.02, dinding)
    for i, z in enumerate((0.0, 1.45, 2.62, 3.62)):
        kotak_bulat("Lantai%d" % i, (0, 0.2, z - 0.035), (3.1, 0.98, 0.06), 0.02, lantai)

    # --- baris bawah: 4 karakter ---
    # A: celemek + blus + rok
    a, ra = buat_karakter("A", (-1.08, 0, 0), "panjang", math.radians(-8))
    buat_baju("A_Blus", ra, a, "blus")
    buat_rok("A_Rok", ra, a)
    buat_celemek("A_Celemek", ra, a)
    # B: kerudung + tunik + celana
    b, rb = buat_karakter("B", (-0.36, 0, 0), None)
    buat_baju("B_Tunik", rb, b, "tunik", bawah=0.33)
    buat_celana("B_Celana", rb, b)
    buat_kerudung("B_Kerudung", rb, b)
    # C: kaos + celana + handuk
    c, rc = buat_karakter("C", (0.36, 0, 0), "pendek")
    buat_baju("C_Kaos", rc, c, "kaos")
    buat_celana("C_Celana", rc, c)
    buat_handuk("C_Handuk", rc, c, sisi=1)
    # D: kaos + sarung + lap di tangan
    d, rd = buat_karakter("D", (1.06, 0, 0), "pendek", math.radians(8))
    buat_baju("D_Kaos", rd, d, "kaos2")
    buat_sarung("D_Sarung", rd, d)
    buat_lap("D_Lap", (0.258, -0.042, 0.34), "gantung", rd, d)
    for i, r in enumerate((ra, rb, rc, rd)):
        animasi_tubuh(r, i * 1.3)

    # --- baris kedua: meja + celemek tampak belakang ---
    z0 = 1.45
    mx, mw, md, mh = -0.66, 0.9, 0.52, 0.55
    kotak_bulat("Meja", (mx, 0.1, z0 + mh - 0.025), (mw, md, 0.05), 0.02, kayu)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kotak_bulat("Kaki%d%d" % (sx, sy), (mx + sx * 0.37, 0.1 + sy * 0.18, z0 + (mh - 0.05) / 2),
                        (0.055, 0.055, mh - 0.05), 0.012, kayu)
    buat_taplak("Taplak", (mx, 0.1, z0 + mh), mw, md)
    buat_lap("LapMeja", (mx + 0.14, 0.04, z0 + mh + 0.011), "meja")
    e, re_ = buat_karakter("E", (0.72, 0.05, z0), "pendek", math.radians(180))
    buat_baju("E_Blus", re_, e, "blus")
    buat_rok("E_Rok", re_, e)
    buat_celemek("E_Celemek", re_, e)

    # --- baris ketiga: kasur + sprei + selimut ---
    z1 = 2.62
    bw, bd, bt, atas = 1.8, 0.58, 0.2, z1 + 0.32
    kotak_bulat("Dipan", (0, 0.15, z1 + 0.06), (bw + 0.1, bd + 0.06, 0.12), 0.04, kayu)
    kotak_bulat("Kasur", (0, 0.15, atas - bt / 2), (bw, bd, bt), 0.05, kasur)
    kotak_bulat("Sandaran", (-bw / 2 - 0.09, 0.15, z1 + 0.29), (0.07, bd + 0.06, 0.58), 0.025, kayu)
    buat_sprei("Sprei", (0, 0.15, atas), bw, bd, bt)
    buat_selimut("Selimut", (0.31, 0.15, atas + 0.006), 1.2, bd + 0.02)
    elips("Bantal", (-0.63, 0.15, atas + 0.075), (0.18, 0.21, 0.062), mat_polos("Bantal", "#FBF7EE", 0.9))

    # --- baris atas: jendela bergorden + jemuran ---
    z2 = 3.62
    kotak_bulat("Kusen", (-0.82, 0.67, z2 + 0.76), (0.9, 0.04, 0.9), 0.01, kayu)
    kotak_bulat("Kaca", (-0.82, 0.645, z2 + 0.76), (0.8, 0.02, 0.8), 0.005, kaca)
    for ukuran in ((0.035, 0.02, 0.8), (0.8, 0.02, 0.035)):
        kotak_bulat("Palang%d" % int(ukuran[0] * 100), (-0.82, 0.63, z2 + 0.76), ukuran, 0.005, kayu)
    buat_gorden("Gorden", (-0.82, 0.50, z2 + 1.33), 1.04, 1.12)
    buat_jemuran("Jemuran", -0.08, 1.4, 0.15, z2 + 0.95)

def buat_kamera_cahaya():
    sc = bpy.context.scene
    cam = bpy.data.cameras.new("WB_Kamera")
    cam.type = "ORTHO"
    cam.ortho_scale = 5.45               # sisi terpanjang (tinggi) dalam meter
    ko = bpy.data.objects.new("WB_Kamera", cam)
    ko[TAG] = 1
    sc.collection.objects.link(ko)
    miring, jauh, pusat_z = math.radians(11), 8.0, 2.5
    ko.location = (0.0, -jauh * math.cos(miring), pusat_z + jauh * math.sin(miring))
    ko.rotation_euler = (math.radians(90) - miring, 0.0, 0.0)
    sc.camera = ko
    for nama, energi, rot, warna in (("Utama", 2.4, (48, 0, -28), (1.0, 0.93, 0.85)),
                                     ("Isi", 0.9, (65, 0, 40), (0.82, 0.88, 1.0))):
        l = bpy.data.lights.new("WB_" + nama, "SUN")
        l.energy, l.color, l.angle = energi, warna, math.radians(20)
        o = bpy.data.objects.new("WB_" + nama, l)
        o[TAG] = 1
        sc.collection.objects.link(o)
        o.rotation_euler = tuple(math.radians(v) for v in rot)
    w = bpy.data.worlds.get("WB_Dunia") or bpy.data.worlds.new("WB_Dunia")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.bl_idname == "ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.75, 0.73, 0.70, 1.0)
    bg.inputs["Strength"].default_value = 0.55
    sc.world = w

def atur_render():
    sc = bpy.context.scene
    for mesin in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = mesin
            break
        except TypeError:
            continue
    sc.render.resolution_x, sc.render.resolution_y = RES_X, RES_Y
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = FRAME_AWAL, FRAME_AKHIR
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"

# =====================================================================
# CETAK TEKS MENYATU KAIN (sablon shader, bukan tempelan melayang)
# Aturan 26 Des 2026: mulai Ep5 teks "Qennan" di depan baju Raka
# (pengguna mengganti "Karbon" menjadi "Qennan" 12:47 WIB),
# menyatu dengan kain. Masker huruf dipatenkan di file kain ini;
# cetakan hidup di material kaos itu sendiri dan dipetakan dari
# koordinat rest badan, jadi mengikuti lengkung dada + deformasi
# tulang persis seperti kainnya. Tidak ada objek/planel teks terpisah.
# =====================================================================
_QENNAN_W, _QENNAN_H = 384, 96
_QENNAN_MASK_B85 = (
    "c-"
    "rmOJ96VN3<h9vSg_;~kYjAeqmf%}xkrkQq9dqO!3g^Uk`s%ec7>Tukr{Dpk8FRIL4dDexZB<C_SMbtWb(wT$!F$b3WrSr1^C6_BY"
    "ZV=mrWf`@N7$uDM6V_=JC2m@MQ1~$%%#nI3z!aCoO{0RC!5o+On39ee*o)(@B!z8W0-"
    "Qhy+9_yXT+y?&v4jS;{=Z6W&ryxK2`b&%c`DKRn7d!za0{86PGoyXW6c@ilhbLvI&Xd8Ie`t<(|zwJE*?EIzX)N?u7v;O^VvKfI2"
    "j)|XT7-"
    "u<e+svrHQ!4l+cUOX?vM_*#kNA(qH!d2usi=W_sAb9vnU5~JW_>shyREHN?I8e!O;?Xzwf~fG&v7mkm$HDmS<?l5l@uW#t@4Ft%i"
    "65fk4?kY^Na)|Zr2E-"
    "RD*x$M^;LY_d};h%FZI*2r!%kP;j_<Q?Ahw;(DVCzj5^Anyv$LXpH954Cq3_aeqXP)QG4*?iP!Z|eYtS|eZ7@5`NsRcm-"
    "W0zx9R9HvwD8pFECLZA3YX;p5OK(r@y*T-^YG;+3)*lZvDx4)BSqh!fJf&`u#jWtxvpk{eIpEx_%z!*WCA{-fjEEhe!7N-"
    "m!i{?V*7G*8yv=`aB!`V)LomJlPJ2Lu8u|rURv{5#w;TyWQ<OwLfI~_w)"
)

def _gambar_teks_qennan():
    import base64 as _b64, zlib as _zlib
    nama = "WB_Teks_Qennan_Masker"
    img = bpy.data.images.get(nama)
    if img is not None:
        return img
    mentah = _zlib.decompress(_b64.b85decode(_QENNAN_MASK_B85.encode()))
    img = bpy.data.images.new(nama, _QENNAN_W, _QENNAN_H, alpha=True)
    px = [0.0] * (_QENNAN_W * _QENNAN_H * 4)
    for y in range(_QENNAN_H):
        # baris masker atas->bawah; piksel Blender bawah->atas
        yy = _QENNAN_H - 1 - y
        for x in range(_QENNAN_W):
            bit = (mentah[y * (_QENNAN_W // 8) + x // 8] >> (7 - x % 8)) & 1
            i = (yy * _QENNAN_W + x) * 4
            px[i:i + 4] = (1.0, 1.0, 1.0, float(bit))
    img.pixels = px
    img.pack()
    return img

def cetak_teks_kain(mat, badan, teks="Qennan", warna="#FFFFFF",
                    pusat_x=0.0, pusat_z=0.98, lebar=0.44, tinggi=0.13,
                    y_maks=-0.10):
    """Sablon teks ke material kain badan (depan = y negatif).

    badan: objek mesh kaos/badan; koordinat rest vertex disimpan
    sebagai atribut, lalu shader memetakan masker huruf ke dada.
    Karena cetakan bagian dari Base Color material kaos, teks
    melengkung + bergerak bersama kain, bukan tempelan melayang.
    """
    if teks != "Qennan":
        raise ValueError("Masker terpaten saat ini hanya teks Qennan")
    if mat is None or badan is None or badan.type != "MESH":
        raise ValueError("cetak_teks_kain butuh material + mesh badan")
    nt = mat.node_tree
    if any(n.label == "WB_TeksQennan_Campur" for n in nt.nodes):
        return mat
    me = badan.data
    for nama, idx in (("wb_rest_x", 0), ("wb_rest_y", 1), ("wb_rest_z", 2)):
        if me.attributes.get(nama) is None:
            at = me.attributes.new(nama, "FLOAT", "POINT")
            for i, v in enumerate(me.vertices):
                at.data[i].value = v.co[idx]
    bsdf = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
    tautan = next((l for l in nt.links if l.to_node == bsdf
                   and l.to_socket.name == "Base Color"), None)
    sumber = None
    if tautan is not None:
        sumber = tautan.from_socket
        nt.links.remove(tautan)

    def attr(nama):
        n = nt.nodes.new("ShaderNodeAttribute"); n.attribute_name = nama
        n.label = "WB_TeksQennan_" + nama
        return n.outputs["Fac"]
    def math(op, a, b):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = float(v)
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    u = math("DIVIDE", math("SUBTRACT", attr("wb_rest_x"), pusat_x - lebar / 2), lebar)
    v = math("DIVIDE", math("SUBTRACT", attr("wb_rest_z"), pusat_z - tinggi / 2), tinggi)
    gabung = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(u, gabung.inputs["X"]); nt.links.new(v, gabung.inputs["Y"])
    tek = nt.nodes.new("ShaderNodeTexImage")
    tek.label = "WB_TeksQennan_Masker"; tek.image = _gambar_teks_qennan()
    tek.interpolation = "Linear"; tek.extension = "CLIP"
    nt.links.new(gabung.outputs["Vector"], tek.inputs["Vector"])
    depan = math("LESS_THAN", attr("wb_rest_y"), y_maks)
    faktor = math("MULTIPLY", tek.outputs["Alpha"], depan)
    campur = nt.nodes.new("ShaderNodeMix"); campur.data_type = "RGBA"
    campur.label = "WB_TeksQennan_Campur"
    nt.links.new(faktor, campur.inputs[0])
    if sumber is not None:
        nt.links.new(sumber, campur.inputs[6])
    else:
        campur.inputs[6].default_value = bsdf.inputs["Base Color"].default_value
    campur.inputs[7].default_value = warna_linear(warna)
    nt.links.new(campur.outputs[2], bsdf.inputs["Base Color"])
    print("TEKS QENNAN menyatu kain:", badan.name, mat.name, flush=True)
    return mat


def main():
    random.seed(SEED)
    bersihkan()
    atur_render()
    buat_adegan()
    buat_kamera_cahaya()
    bpy.context.view_layer.update()

    pelanggaran = sum(periksa_jarak(o) for o in bpy.data.objects
                      if o.type == "MESH" and o.name.startswith(("WB_A_Blus_Badan", "WB_C_Kaos_Badan",
                                                                 "WB_B_Kerudung", "WB_C_Handuk_Handuk",
                                                                 "WB_A_Celemek_Panel")))
    print("Pemeriksaan jarak minimum, vertex bermasalah:", pelanggaran)
    bpy.context.scene.frame_set(FRAME_CONTOH)

    if RENDER_CONTOH:
        dasar = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
        folder = os.path.join(dasar, FOLDER_OUTPUT)
        os.makedirs(folder, exist_ok=True)
        bpy.context.scene.render.filepath = os.path.join(folder, "contoh_semua_kain.png")
        bpy.ops.render.render(write_still=True)
        print("Render tersimpan:", bpy.context.scene.render.filepath)

if __name__ == "__main__":
    main()
