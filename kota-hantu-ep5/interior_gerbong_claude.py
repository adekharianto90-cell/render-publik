"""
INTERIOR GERBONG TERAKHIR - kereta ekonomi Indonesia 1990-an
Gaya kartun flat, garis hitam tipis, dunia 3D. Blender 4.5 / 5.x (headless).

Jalankan:
  blender -b -P interior_gerbong_terakhir.py
  blender -b -P interior_gerbong_terakhir.py -- --render gerbong.png --blend gerbong.blend

Opsi (setelah "--"):
  --render FILE.png    render satu frame
  --blend FILE.blend   simpan file blend
  --frame N            frame yang dirender (default 1)
  --samples N          sample Cycles (default 64)
  --res LEBAR TINGGI   resolusi (default 1920 1080)
  --buka-pintu DERAJAT buka pintu ujung (0..100)
  --kamera lorong|kursi  sudut pandang (default lorong)
  --karakter           tampilkan boneka ukur 1,65 m di lorong

Orientasi: X = lebar, Y = panjang (pintu ujung di +Y), Z = tinggi.
Origin (0,0,0) = tengah lantai.
"""

import argparse
import math
import random
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

# ---------------------------------------------------------------- UKURAN (meter)
PANJANG = 18.0            # ruang penumpang
LEBAR = 2.80              # lebar dalam
TEBAL = 0.06
HW = LEBAR / 2            # 1.40
HL = PANJANG / 2          # 9.00
Z_DINDING = 2.28          # tinggi dinding samping
Z_PUNCAK = 2.58           # puncak atap lengkung

LORONG = 0.72
X_BANGKU0 = LORONG / 2    # 0.36
X_BANGKU1 = HW - 0.015    # 1.385 (ada celah, tidak tembus dinding)
PANJANG_BAY = 1.60
JUMLAH_BAY = 10
Y_BAY0 = -JUMLAH_BAY * PANJANG_BAY / 2   # -8.0

JEN_LEBAR = 1.16
JEN_Z0, JEN_Z1 = 0.88, 1.62

PINTU_L, PINTU_T = 0.80, 1.98
TINGGI_KARAKTER = 1.65

ROOT = None
KOL = None          # collection utama (diberi garis)
KOL_TANPA = None    # collection tanpa garis (kaca, kabut, huruf)
MAT = {}


# ---------------------------------------------------------------- MATERIAL
def hex_lin(h, a=1.0):
    def f(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    h = h.lstrip("#")
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (a,)


def node_mat(nama):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m, m.node_tree.nodes, m.node_tree.links


def mix_rgb(N, L, mode, fac, a, b):
    """Node Mix warna. fac/a/b boleh nilai atau socket."""
    n = N.new("ShaderNodeMix")
    n.data_type = "RGBA"
    n.blend_type = mode
    for idx, val in ((0, fac), (6, a), (7, b)):
        if isinstance(val, bpy.types.NodeSocket):
            L.new(val, n.inputs[idx])
        else:
            n.inputs[idx].default_value = val
    return n.outputs[2]


def mat_toon(nama, warna, kotor=None, skala=4.0, batas=0.55, bump=0.25,
             ao=True, kasar=0.92, metal=0.0):
    """Warna flat + bercak Noise bertepi tegas + Bump + AO kontak."""
    m, N, L = node_mat(nama)
    out = N.new("ShaderNodeOutputMaterial")
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = kasar
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.15

    geo = N.new("ShaderNodeNewGeometry")   # posisi dunia: skala noise konsisten
    noise = N.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = skala
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.62
    L.new(geo.outputs["Position"], noise.inputs["Vector"])

    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, hex_lin(warna)
    e[1].position, e[1].color = batas, hex_lin(kotor or warna)
    L.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    col = ramp.outputs["Color"]

    if ao:
        aon = N.new("ShaderNodeAmbientOcclusion")
        aon.inputs["Distance"].default_value = 0.22
        aon.samples = 8
        mr = N.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.35
        mr.inputs["From Max"].default_value = 0.85
        mr.inputs["To Min"].default_value = 0.38
        mr.inputs["To Max"].default_value = 1.0
        L.new(aon.outputs["AO"], mr.inputs["Value"])
        abu = N.new("ShaderNodeCombineColor")
        for i in range(3):
            L.new(mr.outputs["Result"], abu.inputs[i])
        col = mix_rgb(N, L, "MULTIPLY", 1.0, col, abu.outputs["Color"])

    L.new(col, bsdf.inputs["Base Color"])

    halus = N.new("ShaderNodeTexNoise")
    halus.inputs["Scale"].default_value = skala * 14
    halus.inputs["Detail"].default_value = 3.0
    L.new(geo.outputs["Position"], halus.inputs["Vector"])
    bmp = N.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump * 0.55
    bmp.inputs["Distance"].default_value = 0.02
    L.new(halus.outputs["Fac"], bmp.inputs["Height"])
    L.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    L.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def mat_emisi(nama, warna, kuat):
    m, N, L = node_mat(nama)
    out = N.new("ShaderNodeOutputMaterial")
    em = N.new("ShaderNodeEmission")
    em.name = "EMISI"
    em.inputs["Color"].default_value = hex_lin(warna)
    em.inputs["Strength"].default_value = kuat
    L.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


def mat_kaca_buram(nama):
    """Kaca buram berdebu: campuran transparan + pendar pucat bernoise."""
    m, N, L = node_mat(nama)
    out = N.new("ShaderNodeOutputMaterial")
    geo = N.new("ShaderNodeNewGeometry")
    noise = N.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.5
    noise.inputs["Detail"].default_value = 7.0
    L.new(geo.outputs["Position"], noise.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.40, hex_lin("#6d7d7c")
    e[1].position, e[1].color = 0.68, hex_lin("#939686")
    L.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    em = N.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 0.55
    L.new(ramp.outputs["Color"], em.inputs["Color"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.82
    L.new(tr.outputs["BSDF"], mix.inputs[1])
    L.new(em.outputs["Emission"], mix.inputs[2])
    L.new(mix.outputs["Shader"], out.inputs["Surface"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m


def siapkan_material():
    d = MAT
    d["dinding_bawah"] = mat_toon("DindingBawah", "#5f7468", "#4a5749", 3.0, 0.54)
    d["dinding_atas"] = mat_toon("DindingAtas", "#b9b08f", "#968c6c", 2.2, 0.56)
    d["plafon"] = mat_toon("Plafon", "#a9a48e", "#7d7663", 1.6, 0.57)
    d["lantai"] = mat_toon("Lantai", "#554d42", "#322c25", 2.6, 0.50, 0.6)
    d["noda"] = mat_toon("Noda", "#29231d", "#1d1915", 9.0, 0.5)
    d["kertas"] = mat_toon("Kertas", "#b7ae92", "#8a7f64", 12.0, 0.52)
    d["jok"] = mat_toon("JokMerahTua", "#70211f", "#80483d", 7.0, 0.57, 0.5)
    d["besi"] = mat_toon("BesiTua", "#4b5052", "#6b4330", 6.0, 0.56, 0.5,
                         kasar=0.7, metal=0.3)
    d["pintu"] = mat_toon("BesiPintu", "#596566", "#7a4a2e", 3.5, 0.55, 0.6,
                          kasar=0.7, metal=0.25)
    d["rak"] = mat_toon("BesiRak", "#80847f", "#6e5440", 10.0, 0.57,
                        kasar=0.55, metal=0.5)
    d["kayu"] = mat_toon("Bingkai", "#5a4634", "#413126", 8.0, 0.52)
    d["tas_coklat"] = mat_toon("TasCoklat", "#7a5330", "#5b3f29", 9.0, 0.52, 0.5)
    d["tas_hijau"] = mat_toon("TasHijau", "#4d5436", "#6a6247", 9.0, 0.55, 0.5)
    d["tas_biru"] = mat_toon("TasBiru", "#33475a", "#545b5e", 9.0, 0.55, 0.5)
    d["papan"] = mat_toon("Papan", "#d8ca9a", "#c2b282", 14.0, 0.6, 0.1, ao=False)
    d["hitam"] = mat_toon("Hitam", "#14110f", ao=False, bump=0.0)
    d["huruf"] = mat_emisi("Huruf", "#2a0806", 1.0)
    d["kaca"] = mat_kaca_buram("KacaBuram")
    d["gelap"] = mat_emisi("LuarGelap", "#070a0e", 1.0)
    d["boneka"] = mat_toon("Boneka", "#d0a070", ao=False)


# ---------------------------------------------------------------- GEOMETRI
def pasang(ob, induk=None, garis=True):
    (KOL if garis else KOL_TANPA).objects.link(ob)
    ob.parent = induk or ROOT
    return ob


def mesh_obj(nama, bm, mat, induk=None, garis=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return pasang(bpy.data.objects.new(nama, me), induk, garis)


def kotak(nama, pusat, ukuran, mat, induk=None, bevel=0.0, rot=(0, 0, 0),
          garis=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=ukuran, verts=bm.verts)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2,
                        affect="EDGES", profile=0.5)
    ob = mesh_obj(nama, bm, mat, induk, garis)
    ob.location = pusat
    ob.rotation_euler = rot
    return ob


def tabung(nama, a, b, r, mat, induk=None, sisi=10, garis=True):
    a, b = Vector(a), Vector(b)
    arah = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sisi, radius1=r,
                          radius2=r, depth=arah.length)
    ob = mesh_obj(nama, bm, mat, induk, garis)
    ob.location = (a + b) / 2
    ob.rotation_euler = arah.to_track_quat("Z", "Y").to_euler()
    return ob


def prisma(nama, titik_xz, y0, y1, mat, induk=None):
    """Poligon pada bidang XZ, diekstrusi sepanjang Y."""
    bm = bmesh.new()
    v0 = [bm.verts.new((x, y0, z)) for x, z in titik_xz]
    v1 = [bm.verts.new((x, y1, z)) for x, z in titik_xz]
    n = len(titik_xz)
    bm.faces.new(v0)
    bm.faces.new(list(reversed(v1)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v1[i], v1[j], v0[j]))
    return mesh_obj(nama, bm, mat, induk)


def z_atap(x):
    t = max(-1.0, min(1.0, x / HW))
    return Z_DINDING + (Z_PUNCAK - Z_DINDING) * math.cos(t * math.pi / 2)


def titik_lengkung(xa, xb, n=14):
    return [(xa + (xb - xa) * i / n, z_atap(xa + (xb - xa) * i / n))
            for i in range(n + 1)]


# ---------------------------------------------------------------- BAGIAN GERBONG
def buat_lantai_atap():
    rng = random.Random(7)
    kotak("Lantai", (0, 0, -0.05), (LEBAR + 2 * TEBAL, PANJANG, 0.10), MAT["lantai"])
    bawah = titik_lengkung(-HW, HW, 24)
    atas = [(x, z + TEBAL) for x, z in reversed(bawah)]
    prisma("Atap", bawah + atas, -HL, HL, MAT["plafon"])
    for i in range(11):                       # rusuk plafon
        y = -8.0 + i * 1.6
        luar = titik_lengkung(-HW + 0.004, HW - 0.004, 24)
        dalam = [(x, z - 0.018) for x, z in reversed(luar)]
        prisma(f"Rusuk_{i}", luar + dalam, y - 0.02, y + 0.02, MAT["dinding_atas"])
    for i in range(70):                       # sampah kertas & noda
        x = rng.uniform(-0.31, 0.31) if i % 3 else rng.uniform(-1.25, 1.25)
        y = rng.uniform(-8.8, 8.8)
        if i % 2:
            kotak(f"Kertas_{i}", (x, y, 0.004 + i * 1e-5),
                  (rng.uniform(.03, .09), rng.uniform(.02, .06), 0.004),
                  MAT["kertas"], rot=(0, 0, rng.uniform(0, math.pi)))
        else:
            bm = bmesh.new()
            bmesh.ops.create_circle(bm, cap_ends=True, segments=9,
                                    radius=rng.uniform(.03, .10))
            for v in bm.verts:
                v.co *= rng.uniform(0.6, 1.25)
            ob = mesh_obj(f"Noda_{i}", bm, MAT["noda"], garis=False)
            ob.location = (x, y, 0.0015 + i * 1e-5)
    for s in (-1, 1):                         # strip logam tepi lorong
        kotak(f"StripLorong_{s}", (s * 0.34, 0, 0.003), (0.018, PANJANG, 0.006),
              MAT["rak"])


def buat_dinding_samping():
    pusat = [Y_BAY0 + PANJANG_BAY * (i + 0.5) for i in range(JUMLAH_BAY)]
    for s in (-1, 1):
        x = s * (HW + TEBAL / 2)
        t = "L" if s < 0 else "R"
        kotak(f"Dinding{t}_bawah", (x, 0, JEN_Z0 / 2), (TEBAL, PANJANG, JEN_Z0),
              MAT["dinding_bawah"])
        kotak(f"Dinding{t}_atas", (x, 0, (JEN_Z1 + Z_DINDING + TEBAL) / 2),
              (TEBAL, PANJANG, Z_DINDING + TEBAL - JEN_Z1), MAT["dinding_atas"])
        tepi = [-HL]
        for yc in pusat:
            tepi += [yc - JEN_LEBAR / 2, yc + JEN_LEBAR / 2]
        tepi.append(HL)
        for k in range(0, len(tepi), 2):      # pilar antar jendela
            a, b = tepi[k], tepi[k + 1]
            kotak(f"Pilar{t}_{k//2}", (x, (a + b) / 2, (JEN_Z0 + JEN_Z1) / 2),
                  (TEBAL, b - a, JEN_Z1 - JEN_Z0), MAT["dinding_atas"])
        xi = s * (HW - 0.010)
        for i, yc in enumerate(pusat):
            zm, tg = (JEN_Z0 + JEN_Z1) / 2, JEN_Z1 - JEN_Z0
            kaca = kotak(f"Kaca{t}_{i}", (s * (HW + 0.025), yc, zm),
                         (0.006, JEN_LEBAR, tg), MAT["kaca"], garis=False)
            kaca.visible_shadow = False       # cahaya matahari tetap masuk
            for z in (JEN_Z0, JEN_Z1, JEN_Z0 + tg * 0.66):
                kotak(f"Kusen{t}_{i}_{z:.2f}", (xi, yc, z),
                      (0.022, JEN_LEBAR + 0.05, 0.035), MAT["kayu"], bevel=0.004)
            for dy in (-JEN_LEBAR / 2, 0, JEN_LEBAR / 2):
                kotak(f"Tiang{t}_{i}_{dy:.2f}", (xi, yc + dy, zm),
                      (0.020, 0.035, tg), MAT["kayu"], bevel=0.004)


def buat_dinding_ujung():
    hp = PINTU_L / 2 + 0.01
    for nama, s in (("Belakang", 1), ("Depan", -1)):
        y0, y1 = sorted((s * HL, s * (HL + TEBAL)))
        for k, (xa, xb) in enumerate(((-HW, -hp), (hp, HW))):
            prisma(f"Ujung{nama}_{k}",
                   [(xa, 0), (xb, 0)] + list(reversed(titik_lengkung(xa, xb))),
                   y0, y1, MAT["dinding_atas"])
        atas = [(-hp, PINTU_T + 0.01), (hp, PINTU_T + 0.01)]
        prisma(f"Ujung{nama}_atas", atas + list(reversed(titik_lengkung(-hp, hp))),
               y0, y1, MAT["dinding_atas"])
        yk = s * (HL - 0.012)
        for x in (-hp - 0.025, hp + 0.025):   # kusen besi
            kotak(f"KusenPintu{nama}_{x:.2f}", (x, yk, (PINTU_T + .01) / 2),
                  (0.05, 0.024, PINTU_T + .01), MAT["besi"], bevel=0.004)
        kotak(f"KusenPintu{nama}_atas", (0, yk, PINTU_T + 0.035),
              (2 * hp + 0.10, 0.024, 0.05), MAT["besi"], bevel=0.004)


def buat_pintu(nama, y, induk_nama):
    """Daun pintu besi. Engsel di x = -lebar/2; rotasi Z positif = ke arah +Y."""
    engsel = bpy.data.objects.new(induk_nama, None)
    pasang(engsel)
    engsel.location = (-PINTU_L / 2, y, 0)
    L, T, tb = PINTU_L, PINTU_T, 0.045
    zk0, zk1 = 1.15, 1.72                     # bukaan kaca
    p = MAT["pintu"]
    kotak(f"{nama}_bawah", (L / 2, 0, (zk0 + .01) / 2), (L, tb, zk0 - .01), p,
          engsel, 0.006)
    kotak(f"{nama}_atas", (L / 2, 0, (zk1 + T) / 2), (L, tb, T - zk1), p,
          engsel, 0.006)
    for k, x in enumerate((0.07, L - 0.07)):
        kotak(f"{nama}_sisi{k}", (x, 0, (zk0 + zk1) / 2), (0.14, tb, zk1 - zk0),
              p, engsel, 0.004)
    kaca = kotak(f"{nama}_kaca", (L / 2, 0, (zk0 + zk1) / 2),
                 (L - 0.28, 0.008, zk1 - zk0), MAT["kaca"], engsel, garis=False)
    kaca.visible_shadow = False
    for k, x in enumerate((0.31, 0.49)):
        tabung(f"{nama}_teralis{k}", (x, -0.02, zk0), (x, -0.02, zk1), 0.008,
               MAT["besi"], engsel)
    for k, z in enumerate((0.18, 0.62)):
        kotak(f"{nama}_panel{k}", (L / 2, -tb / 2 - .004, z + .15),
              (L - 0.16, 0.008, 0.34), p, engsel, 0.003)
    for i in range(7):                        # paku keling
        for x in (0.035, L - 0.035):
            z = 0.12 + i * 0.29
            tabung(f"{nama}_keling{i}_{x:.2f}", (x, -0.032, z), (x, -0.02, z),
                   0.011, MAT["besi"], engsel, 8)
    tabung(f"{nama}_gagang", (L - 0.17, -0.065, 1.00), (L - 0.06, -0.065, 1.00),
           0.014, MAT["rak"], engsel)
    tabung(f"{nama}_as", (L - 0.07, -0.02, 1.00), (L - 0.07, -0.07, 1.00),
           0.014, MAT["rak"], engsel)
    return engsel


def buka_pintu(derajat, nama="ENGSEL_PINTU_UJUNG"):
    """Buka pintu ujung: 0 = tertutup, 100 = maksimum (ke arah luar)."""
    bpy.data.objects[nama].rotation_euler.z = math.radians(max(0, min(100, derajat)))


def buat_bangku():
    lebar = X_BANGKU1 - X_BANGKU0
    for i in range(JUMLAH_BAY):
        y0 = Y_BAY0 + i * PANJANG_BAY
        for s in (-1, 1):
            xc = s * (X_BANGKU0 + lebar / 2)
            for arah, tepi in ((1, y0), (-1, y0 + PANJANG_BAY)):
                t = f"{i}_{'L' if s < 0 else 'R'}_{'A' if arah > 0 else 'B'}"
                y_dud = tepi + arah * (0.115 + 0.22)
                kotak(f"Dudukan_{t}", (xc, y_dud, 0.395), (lebar, 0.44, 0.11),
                      MAT["jok"], bevel=0.030)
                kotak(f"Sandaran_{t}", (xc, tepi + arah * 0.070, 0.83),
                      (lebar, 0.085, 0.66), MAT["jok"], bevel=0.028)
                tabung(f"Pegangan_{t}",
                       (s * (X_BANGKU0 + .03), tepi + arah * .07, 1.185),
                       (s * (X_BANGKU1 - .05), tepi + arah * .07, 1.185),
                       0.016, MAT["besi"])
                kotak(f"Rangka_{t}", (xc, y_dud, 0.315), (lebar, 0.42, 0.04),
                      MAT["besi"])
                for k, x in enumerate((X_BANGKU0 + .05, X_BANGKU1 - .06)):
                    kotak(f"Kaki_{t}_{k}", (s * x, y_dud, 0.148),
                          (0.045, 0.30, 0.296), MAT["besi"], bevel=0.006)
                for k in (1, 2):              # jahitan jok
                    x = s * (X_BANGKU0 + lebar * k / 3)
                    kotak(f"Jahit_{t}_{k}", (x, tepi + arah * 0.115, 0.83),
                          (0.008, 0.006, 0.56), MAT["hitam"], garis=False)


def buat_rak():
    for s in (-1, 1):
        t = "L" if s < 0 else "R"
        for k, x in enumerate((1.04, 1.15, 1.26, 1.36)):
            z = 1.80 if k else 1.835
            tabung(f"Rak{t}_batang{k}", (s * x, -8.0, z), (s * x, 8.0, z),
                   0.012, MAT["rak"])
        for i in range(JUMLAH_BAY + 1):
            y = Y_BAY0 + i * PANJANG_BAY
            tabung(f"Rak{t}_lengan{i}", (s * HW, y, 1.785), (s * 1.04, y, 1.785),
                   0.015, MAT["besi"])
            tabung(f"Rak{t}_siku{i}", (s * HW, y, 1.66), (s * 1.10, y, 1.78),
                   0.012, MAT["besi"])


def buat_tas(nama, pos, ukuran, mat, rz=0.0, koper=True):
    """Tas/koper tua; pos = titik tengah alas."""
    akar = bpy.data.objects.new(nama, None)
    pasang(akar)
    akar.location = pos
    akar.rotation_euler.z = rz
    w, d, h = ukuran
    kotak(f"{nama}_badan", (0, 0, h / 2), ukuran, mat, akar,
          0.025 if koper else min(d, h) * 0.30)
    for k, x in enumerate((-w * 0.24, w * 0.24)):
        kotak(f"{nama}_sabuk{k}", (x, 0, h / 2), (0.035, d + .008, h + .008),
              MAT["kayu"], akar, 0.006)
    for x in (-0.07, 0.07):
        tabung(f"{nama}_kait{x}", (x, 0, h), (x, 0, h + .05), 0.011,
               MAT["hitam"], akar)
    tabung(f"{nama}_gagang", (-0.08, 0, h + .05), (0.08, 0, h + .05), 0.013,
           MAT["hitam"], akar)


def buat_barang():
    def y_dudukan(i):
        return Y_BAY0 + i * PANJANG_BAY + 0.34
    # Bay 8-9 (paling belakang) sengaja dibiarkan kosong.
    buat_tas("TasTua_1", (-0.78, y_dudukan(7), 0.45), (0.50, 0.24, 0.32),
             MAT["tas_coklat"], 0.12)
    buat_tas("TasTua_2", (0.90, y_dudukan(6), 0.45), (0.46, 0.26, 0.26),
             MAT["tas_hijau"], -0.18, False)
    buat_tas("TasTua_3", (0.70, y_dudukan(3), 0.45), (0.42, 0.22, 0.30),
             MAT["tas_biru"], 0.08)
    rng = random.Random(19)
    mats = ("tas_coklat", "tas_hijau", "tas_biru")
    for i, (s, y) in enumerate(((-1, -6.2), (1, -3.9), (-1, -0.9), (1, 1.4),
                                (-1, 3.7), (1, 5.4), (-1, 6.9))):
        buat_tas(f"Bagasi_{i}", (s * 1.205, y, 1.813),
                 (rng.uniform(.38, .55), 0.26, rng.uniform(.18, .27)),
                 MAT[mats[i % 3]], math.pi / 2 + rng.uniform(-.08, .08), i % 3 != 1)


def buat_papan():
    """Papan di atas pintu ujung. Huruf diskalakan agar pasti muat."""
    lp, tp = 0.86, 0.17
    zc, y = 2.215, HL - 0.020
    kotak("Papan_bingkai", (0, y + 0.006, zc), (lp + .035, 0.026, tp + .035),
          MAT["kayu"], bevel=0.005)
    papan = kotak("Papan", (0, y - 0.010, zc), (lp, 0.012, tp), MAT["papan"])

    cu = bpy.data.curves.new("teks_papan", "FONT")
    cu.body = "GERBONG TERAKHIR"
    cu.size = 0.09
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.offset = 0.0009                        # sedikit tebal agar terbaca
    tmp = bpy.data.objects.new("tmp_teks", cu)
    KOL.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)

    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    k = min((lp - 0.07) / (max(xs) - min(xs)), (tp - 0.06) / (max(ys) - min(ys)))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    me.transform(Matrix.Scale(k, 4) @ Matrix.Translation((-cx, -cy, 0)))
    me.materials.clear()
    me.materials.append(MAT["huruf"])
    huruf = pasang(bpy.data.objects.new("Papan_teks", me), garis=False)
    huruf.location = (0, y - 0.0175, zc)
    huruf.rotation_euler = (math.radians(90), 0, 0)
    return papan, huruf


# ---------------------------------------------------------------- CAHAYA & KABUT
def pola_kedip(rng, frame_akhir, parah):
    """Daftar (frame, faktor) untuk kedipan horor."""
    hasil, f = [(1, 1.0)], 4
    while f < frame_akhir:
        if rng.random() < parah:
            for _ in range(rng.randint(2, 6)):
                hasil.append((f, rng.choice((0.04, 0.12, 1.15, 0.55))))
                f += rng.randint(1, 2)
            hasil.append((f, 1.0))
        f += rng.randint(5, 14)
    return hasil


def buat_lampu(frame_akhir=120):
    rng = random.Random(1998)
    for i, y in enumerate((-6.4, -3.2, 0.0, 3.2, 6.4)):
        z = Z_PUNCAK - 0.045
        kotak(f"RumahLampu_{i}", (0, y, z), (0.22, 0.92, 0.05), MAT["besi"],
              bevel=0.012)
        m = mat_emisi(f"Neon_{i}", "#dcefc4", 5.0)
        for x in (-0.05, 0.05):
            tabung(f"Neon_{i}_{x}", (x, y - .40, z - .045), (x, y + .40, z - .045),
                   0.020, m, garis=False)
        ld = bpy.data.lights.new(f"CahayaNeon_{i}", "AREA")
        ld.shape, ld.size, ld.size_y = "RECTANGLE", 0.18, 0.85
        ld.color = (0.80, 0.93, 0.66)
        dasar = (26, 11, 24, 20, 28)[i]        # lampu 1 sengaja redup
        ld.energy = dasar
        lo = pasang(bpy.data.objects.new(ld.name, ld))
        lo.location = (0, y, z - 0.085)
        kuat = m.node_tree.nodes["EMISI"].inputs["Strength"]
        for f, faktor in pola_kedip(rng, frame_akhir, (0.2, 0.9, 0.3, 0.5, 0.15)[i]):
            ld.energy = dasar * faktor
            ld.keyframe_insert("energy", frame=f)
            kuat.default_value = 5.0 * faktor
            kuat.keyframe_insert("default_value", frame=f)


def buat_matahari():
    """Cahaya senja miring dari jendela kanan: bayangan berarah."""
    sd = bpy.data.lights.new("CahayaJendela", "SUN")
    sd.energy, sd.color, sd.angle = 3.2, (1.0, 0.62, 0.36), math.radians(0.6)
    so = pasang(bpy.data.objects.new(sd.name, sd))
    so.rotation_euler = Vector((-0.80, 0.34, -0.48)).to_track_quat("-Z", "Y").to_euler()
    for i, y in enumerate((-4.0, 0.5, 5.0, 8.4)):   # pengisi redup kebiruan
        ld = bpy.data.lights.new(f"Pengisi_{i}", "AREA")
        ld.size, ld.energy, ld.color = 0.6, 6.0, (0.45, 0.58, 0.85)
        ld.use_shadow = False
        lo = pasang(bpy.data.objects.new(ld.name, ld))
        lo.location = (0, y, 2.05)


def buat_kabut(frame_akhir=120):
    """Kabut volume tipis, rendah, noise bergerak (merayap)."""
    m, N, L = node_mat("Kabut")
    out = N.new("ShaderNodeOutputMaterial")
    geo = N.new("ShaderNodeNewGeometry")
    peta = N.new("ShaderNodeMapping")
    peta.name = "PETA"
    peta.inputs["Scale"].default_value = (1.3, 0.8, 3.0)
    L.new(geo.outputs["Position"], peta.inputs["Vector"])
    noise = N.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.4
    noise.inputs["Detail"].default_value = 3.0
    L.new(peta.outputs["Vector"], noise.inputs["Vector"])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.44
    mr.inputs["From Max"].default_value = 0.68
    mr.inputs["To Max"].default_value = 1.1
    L.new(noise.outputs["Fac"], mr.inputs["Value"])
    pisah = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], pisah.inputs[0])
    tinggi = N.new("ShaderNodeMapRange")      # memudar ke atas
    tinggi.inputs["From Min"].default_value = 0.04
    tinggi.inputs["From Max"].default_value = 0.30
    tinggi.inputs["To Min"].default_value = 1.0
    tinggi.inputs["To Max"].default_value = 0.0
    L.new(pisah.outputs["Z"], tinggi.inputs["Value"])
    kali = N.new("ShaderNodeMath")
    kali.operation = "MULTIPLY"
    L.new(mr.outputs["Result"], kali.inputs[0])
    L.new(tinggi.outputs["Result"], kali.inputs[1])
    vol = N.new("ShaderNodeVolumePrincipled")
    vol.inputs["Color"].default_value = (0.68, 0.76, 0.80, 1)
    L.new(kali.outputs[0], vol.inputs["Density"])
    L.new(vol.outputs["Volume"], out.inputs["Volume"])
    kab = kotak("KabutLantai", (0, 0, 0.17),
                (LEBAR - 0.02, PANJANG - 0.02, 0.33), m, garis=False)
    kab.visible_shadow = False
    loc = peta.inputs["Location"]
    for f, v in ((1, (0, 0, 0)), (frame_akhir, (0.35, -1.6, 0.0))):
        loc.default_value = v
        loc.keyframe_insert("default_value", frame=f)
    return kab


# ---------------------------------------------------------------- ROOT
def buat_interior_gerbong(nama="GERBONG_ROOT"):
    """Membangun seluruh interior; mengembalikan Empty root di tengah lantai."""
    global ROOT, KOL, KOL_TANPA
    sc = bpy.context.scene
    KOL = bpy.data.collections.new("GERBONG")
    KOL_TANPA = bpy.data.collections.new("GERBONG_TANPA_GARIS")
    sc.collection.children.link(KOL)
    sc.collection.children.link(KOL_TANPA)
    ROOT = bpy.data.objects.new(nama, None)
    KOL.objects.link(ROOT)

    siapkan_material()
    buat_lantai_atap()
    buat_dinding_samping()
    buat_dinding_ujung()
    buat_pintu("PintuUjung", HL + 0.025, "ENGSEL_PINTU_UJUNG")
    buat_pintu("PintuDepan", -HL - 0.025, "ENGSEL_PINTU_DEPAN")
    buat_bangku()
    buat_rak()
    buat_barang()
    buat_papan()
    buat_lampu()
    buat_matahari()
    buat_kabut()
    # Kegelapan di balik pintu ujung (terlihat saat dibuka)
    kotak("LuarGelap", (0, HL + 1.15, 1.2), (3.2, 0.05, 2.8), MAT["gelap"],
          garis=False)
    return ROOT


def buat_boneka(y=4.6):
    """Boneka ukur 1,65 m (di luar root)."""
    b = [
        kotak("BonekaBadan", (0, y, 1.08), (0.40, 0.22, 0.58), MAT["boneka"], bevel=0.08),
        tabung("BonekaKakiL", (-.10, y, 0), (-.10, y, .80), .065, MAT["boneka"]),
        tabung("BonekaKakiR", (.10, y, 0), (.10, y, .80), .065, MAT["boneka"]),
        kotak("BonekaKepala", (0, y, TINGGI_KARAKTER - .13), (.23, .22, .26),
              MAT["boneka"], bevel=0.09),
    ]
    for o in b:
        o.parent = None


# ---------------------------------------------------------------- SCENE & RENDER
def bersihkan():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def buat_kamera():
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("CAM_LORONG")
    cd.lens = 25
    cam = bpy.data.objects.new("CAM_LORONG", cd)
    sc.collection.objects.link(cam)
    cam.location = (0.10, 2.0, 1.55)
    arah = Vector((0.0, HL, 1.30)) - cam.location
    cam.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    # Kamera kedua: detail tas tua di kursi
    cd2 = bpy.data.cameras.new("CAM_KURSI")
    cd2.lens = 28
    c2 = bpy.data.objects.new("CAM_KURSI", cd2)
    sc.collection.objects.link(c2)
    c2.location = (0.22, 4.55, 1.62)
    arah = Vector((-0.72, 3.45, 0.62)) - c2.location
    c2.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()


def atur_garis():
    """Garis hitam tipis (Freestyle)."""
    sc = bpy.context.scene
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = max(0.7, sc.render.resolution_x / 1400)
    vl = bpy.context.view_layer
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(130)
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("GarisToon")
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("GarisHitam")
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.select_by_collection = True
    ls.collection = KOL_TANPA
    ls.collection_negation = "EXCLUSIVE"
    ls.linestyle.color = (0.004, 0.003, 0.003)
    ls.linestyle.thickness = 1.0


def atur_bloom():
    """Bloom emisif lewat compositor (API 4.5 dan 5.x)."""
    sc = bpy.context.scene
    baru = hasattr(sc, "compositing_node_group")     # Blender 5.x
    if baru:
        nt = bpy.data.node_groups.new("KompositBloom", "CompositorNodeTree")
        sc.compositing_node_group = nt
        nt.interface.new_socket("Image", in_out="OUTPUT",
                                socket_type="NodeSocketColor")
        keluar = nt.nodes.new("NodeGroupOutput")
    else:
        sc.use_nodes = True
        nt = sc.node_tree
        nt.nodes.clear()
        keluar = nt.nodes.new("CompositorNodeComposite")
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")

    def atur(socket, attr, nilai_socket, nilai_attr=None):
        s = gl.inputs.get(socket)
        if s is not None:
            s.default_value = nilai_socket
        elif hasattr(gl, attr):
            setattr(gl, attr, nilai_socket if nilai_attr is None else nilai_attr)

    atur("Type", "glare_type", "Bloom", "BLOOM")
    atur("Quality", "quality", "High", "HIGH")
    atur("Threshold", "threshold", 1.1)
    atur("Strength", "mix", 0.55, -0.4)
    atur("Size", "size", 0.45, 7)
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], keluar.inputs[0])
    sc.render.use_compositing = True


def atur_render(samples, res):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"               # andal di headless tanpa GPU
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.transparent_max_bounces = 16
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.frame_start, sc.frame_end = 1, 120
    sc.render.fps = 24
    sc.view_settings.view_transform = "Standard"   # bukan AgX / ACES
    sc.view_settings.look = "None"
    w = bpy.data.worlds.new("Malam")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.020, 0.030, 0.055, 1)
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w
    atur_garis()
    atur_bloom()


# ---------------------------------------------------------------- PEMERIKSAAN
def batas_dunia(ob):
    p = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return (Vector(min(v[i] for v in p) for i in range(3)),
            Vector(max(v[i] for v in p) for i in range(3)))


def periksa():
    bpy.context.view_layer.update()
    objek = [o for o in list(KOL.objects) + list(KOL_TANPA.objects) if o.type == "MESH"]
    galat = []
    for o in objek:
        lo, hi = batas_dunia(o)
        if o.name.startswith(("Dudukan", "Sandaran", "Kaki", "Rangka", "Pegangan",
                              "TasTua", "Bagasi")):
            if max(abs(lo.x), abs(hi.x)) > HW + 1e-4:
                galat.append(f"{o.name} tembus dinding")
        # Kolom lorong selebar 0,56 m, tinggi karakter + 10 cm, harus kosong
        if (lo.x < 0.28 and hi.x > -0.28 and lo.y < HL - 0.2 and hi.y > -HL + 0.2
                and lo.z < TINGGI_KARAKTER + 0.10 and hi.z > 0.05
                and not o.name.startswith(("Kabut", "Atap", "Rusuk", "Lantai"))):
            galat.append(f"{o.name} menghalangi lorong")
    plo, phi = batas_dunia(bpy.data.objects["Papan"])
    tlo, thi = batas_dunia(bpy.data.objects["Papan_teks"])
    if tlo.x < plo.x or thi.x > phi.x or tlo.z < plo.z or thi.z > phi.z:
        galat.append("teks keluar papan")
    if galat:
        raise RuntimeError("Pemeriksaan gagal: " + "; ".join(galat))
    print(f"CEK OK: lorong {LORONG:.2f} m, plafon {Z_PUNCAK:.2f} m, "
          f"teks {thi.x - tlo.x:.3f} m di papan {phi.x - plo.x:.3f} m")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--render")
    ap.add_argument("--blend")
    ap.add_argument("--frame", type=int, default=1)
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--res", type=int, nargs=2, default=(1920, 1080))
    ap.add_argument("--buka-pintu", type=float, default=0.0)
    ap.add_argument("--karakter", action="store_true")
    ap.add_argument("--kamera", choices=("lorong", "kursi"), default="lorong")
    a = ap.parse_args(argv)

    bersihkan()
    buat_interior_gerbong()
    buat_kamera()
    atur_render(a.samples, a.res)
    periksa()
    buka_pintu(a.buka_pintu)
    if a.karakter:
        buat_boneka()
    sc = bpy.context.scene
    sc.camera = bpy.data.objects["CAM_" + a.kamera.upper()]
    sc.frame_set(a.frame)

    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath(
            __import__("os").path.abspath(a.blend)))
    if a.render:
        sc.render.filepath = __import__("os").path.abspath(a.render)
        sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(write_still=True)
    print("INTERIOR_GERBONG_SELESAI")


if __name__ == "__main__":
    main()
