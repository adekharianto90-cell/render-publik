"""
GANG KONTRAKAN - set 3D chibi prosedural untuk Blender 4.5 (Eevee, 720x1280).
Tanpa file eksternal. Satuan meter, karakter acuan 1,1 m. Gang memanjang ke +Y.

  blender -b -P gang_kontrakan.py -- --mode keduanya --render
  blender -b -P gang_kontrakan.py -- --mode malam --blend gang.blend
  blender -b -P gang_kontrakan.py -- --mode siang --anim --kamera Cam_Dialog
"""
import bpy, math, os, sys, random
from math import sin, cos, pi, radians

random.seed(7)
FRAME_AKHIR = 120          # 5 detik @24 fps, jemuran looping mulus

# ------------------------------------------------------------ util dasar
MAT = {}
KOL = {}

def rgb(h):
    def lin(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)

def mat(warna, kasar=0.75, nama=None):
    nama = nama or f"M_{warna}_{int(kasar * 100)}"
    if nama not in MAT:
        m = bpy.data.materials.new(nama)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = rgb(warna)
        b.inputs["Roughness"].default_value = kasar
        b.inputs["Emission Color"].default_value = rgb(warna)
        b.inputs["Emission Strength"].default_value = 0.0
        MAT[nama] = m
    return MAT[nama]

def koleksi(nama):
    if nama not in KOL:
        c = bpy.data.collections.new(nama)
        bpy.context.scene.collection.children.link(c)
        KOL[nama] = c
    return KOL[nama]

def obj(nama, data, kol, loc=(0, 0, 0), induk=None):
    o = bpy.data.objects.new(nama, data)
    koleksi(kol).objects.link(o)
    o.location = loc              # jika ber-induk: koordinat lokal thd induk
    if induk is not None:
        o.parent = induk
    return o

def kosong(nama, kol, loc, induk=None):
    return obj(nama, None, kol, loc, induk)

def mesh(nama, verts, faces, m, kol, loc=(0, 0, 0), induk=None, halus=False):
    me = bpy.data.meshes.new(nama)
    me.from_pydata(verts, [], faces)
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = halus
    me.update()
    return obj(nama, me, kol, loc, induk)

def kotak(nama, ukuran, pusat, m, kol, induk=None, bevel=0.0):
    x, y, z = (u / 2 for u in ukuran)
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z),
         (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = mesh(nama, v, f, m, kol, pusat, induk)
    if bevel:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width, md.segments = bevel, 2
    return o

def batang(nama, p0, p1, r0, m, kol, r1=None, induk=None, n=12, halus=True):
    """Silinder/kerucut tertutup dari titik p0 ke p1."""
    r1 = r0 if r1 is None else r1
    d = [p1[i] - p0[i] for i in range(3)]
    L = math.sqrt(sum(c * c for c in d))
    d = [c / L for c in d]
    a = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
    u = [d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0]]
    lu = math.sqrt(sum(c * c for c in u))
    u = [c / lu for c in u]
    w = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]
    v = []
    for p, r in ((p0, r0), (p1, r1)):
        for i in range(n):
            t = 2 * pi * i / n
            v.append(tuple(p[k] - p0[k] + r * (u[k] * cos(t) + w[k] * sin(t)) for k in range(3)))
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    o = mesh(nama, v, f, m, kol, p0, induk)
    if halus:
        for p in o.data.polygons:
            p.use_smooth = len(p.vertices) == 4
    return o

def bola(nama, pusat, r, m, kol, skala=(1, 1, 1), induk=None, seg=16, ring=10):
    sx, sy, sz = (r * s for s in skala)
    v = [(0, 0, -sz)]
    for j in range(1, ring):
        a = -pi / 2 + pi * j / ring
        for i in range(seg):
            t = 2 * pi * i / seg
            v.append((sx * cos(a) * cos(t), sy * cos(a) * sin(t), sz * sin(a)))
    v.append((0, 0, sz))
    f = [(0, 1 + (i + 1) % seg, 1 + i) for i in range(seg)]
    for j in range(ring - 2):
        for i in range(seg):
            a, b = 1 + j * seg + i, 1 + j * seg + (i + 1) % seg
            f.append((a, b, b + seg, a + seg))
    top, base = len(v) - 1, 1 + (ring - 2) * seg
    f += [(base + i, base + (i + 1) % seg, top) for i in range(seg)]
    return mesh(nama, v, f, m, kol, pusat, induk, halus=True)

def cincin(nama, pusat, R, r, m, kol, induk=None, n=28, k=10):
    """Torus pada bidang YZ (sumbu roda = X)."""
    v, f = [], []
    for i in range(n):
        t = 2 * pi * i / n
        for j in range(k):
            p = 2 * pi * j / k
            d = R + r * cos(p)
            v.append((r * sin(p), d * cos(t), d * sin(t)))
    for i in range(n):
        for j in range(k):
            a, b = i * k + j, ((i + 1) % n) * k + j
            c, e = ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k
            f.append((a, b, c, e))
    return mesh(nama, v, f, m, kol, pusat, induk, halus=True)

def teks(nama, isi, pusat, ukuran, m, kol, rot=(radians(90), 0, 0), maxw=None):
    cu = bpy.data.curves.new(nama, "FONT")   # font bawaan Blender
    cu.body, cu.size = isi, ukuran
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(m)
    o = obj(nama, cu, kol, pusat)
    if maxw:  # ukur lebar huruf asli sebelum diputar, skala turun sampai muat
        bpy.context.view_layer.update()
        if o.dimensions.x > maxw:
            cu.size *= maxw / o.dimensions.x
    o.rotation_euler = rot
    return o

# ------------------------------------------------------------ tanah & jalan
def buat_jalan():
    kotak("Tanah", (60, 70, 0.2), (0, 20, -0.14), mat("6f9e55", 0.95), "Jalan")
    kotak("Alas_Gang", (2.6, 18.0, 0.04), (0, 3.0, -0.03), mat("3c3d40", 0.9), "Jalan")
    warna = ("77767a", "6c6b70", "828085")
    baris, kolom = 72, 8
    pl, pp = 2.6 / kolom, 18.0 / baris
    for j in range(baris):                     # paving susun bata
        geser = pl / 2 if j % 2 else 0
        tepi = [-1.3] + [-1.3 + geser + i * pl for i in range(kolom + 1)
                         if -1.3 < -1.3 + geser + i * pl < 1.3] + [1.3]
        for i in range(len(tepi) - 1):
            a, b = tepi[i], tepi[i + 1]
            kotak(f"Paving_{j}_{i}", (b - a - 0.012, pp - 0.012, 0.02),
                  ((a + b) / 2, -6.0 + (j + 0.5) * pp, -0.01),
                  mat(random.choice(warna), 0.9), "Jalan")

# ------------------------------------------------------------ rumah petak
LEBAR_UNIT = 2.2
Y_AWAL = 1.0
JML_UNIT = 4
T_DINDING = 1.9
WARNA_DINDING = ["e8d9b5", "e6c9bd", "cfe0d0", "d5dbe8"]
WARNA_PINTU = ["7a4a2e", "2f6d73", "8a3b34", "5b6b45"]

def jendela(tag, sisi, y, kol):
    s = sisi
    kaca = mat("9fc7d6", 0.2, "M_Kaca_Rumah")
    kayu = mat("5a3a26", 0.6)
    kotak(f"{tag}_Kaca", (0.015, 0.66, 0.56), (s * 2.0925, y, 1.05), kaca, kol)
    for dz in (-0.3, 0.3):
        kotak(f"{tag}_KusenH{dz}", (0.05, 0.76, 0.05), (s * 2.075, y, 1.05 + dz), kayu, kol)
    for dy in (-0.355, 0.0, 0.355):
        kotak(f"{tag}_KusenV{dy}", (0.05, 0.05, 0.55), (s * 2.075, y + dy, 1.05), kayu, kol)
    for dz in (-0.1, 0.1):
        batang(f"{tag}_Teralis{dz}", (s * 2.04, y - 0.36, 1.05 + dz),
               (s * 2.04, y + 0.36, 1.05 + dz), 0.01, mat("2b2b2b", 0.4), kol)

def unit_rumah(sisi, i, buka):
    s = sisi
    tag = f"Rumah_{'Kiri' if s < 0 else 'Kanan'}_{i + 1}"
    kol = "Rumah"
    y0 = Y_AWAL + i * LEBAR_UNIT
    y1 = y0 + LEBAR_UNIT
    idx = (i + (0 if s < 0 else 2)) % 4
    wm = mat(WARNA_DINDING[idx], 0.9)
    lp, tp = 0.66, 1.45                       # lebar & tinggi bukaan pintu
    pa = y0 + 0.22
    pb = pa + lp

    def dinding(nm, ya, yb, za, zb):
        kotak(f"{tag}_{nm}", (0.1, yb - ya, zb - za),
              (s * 2.15, (ya + yb) / 2, (za + zb) / 2), wm, kol)
    dinding("DindingA", y0, pa, 0, T_DINDING)
    dinding("DindingB", pb, y1, 0, T_DINDING)
    dinding("DindingAtas", pa, pb, tp, T_DINDING)
    kotak(f"{tag}_Belakang", (0.1, LEBAR_UNIT, T_DINDING),
          (s * 3.85, (y0 + y1) / 2, T_DINDING / 2), wm, kol)
    for n, y in (("SekatA", y0 + 0.03), ("SekatB", y1 - 0.03)):
        kotak(f"{tag}_{n}", (1.6, 0.06, T_DINDING), (s * 3.0, y, T_DINDING / 2), wm, kol)
    kotak(f"{tag}_Lantai", (1.7, LEBAR_UNIT, 0.08), (s * 2.95, (y0 + y1) / 2, 0.04),
          mat("b9a489", 0.6), kol)
    kayu = mat("4a2f1f", 0.6)
    for n, y in (("KusenPintuA", pa - 0.025), ("KusenPintuB", pb + 0.025)):
        kotak(f"{tag}_{n}", (0.04, 0.05, tp - 0.08), (s * 2.08, y, 0.08 + (tp - 0.08) / 2), kayu, kol)
    kotak(f"{tag}_KusenPintuAtas", (0.04, lp + 0.1, 0.05), (s * 2.08, (pa + pb) / 2, tp + 0.025), kayu, kol)

    # pintu: engsel di sisi dalam dinding, membuka ke dalam rumah
    ya = pa + 0.06
    nama_engsel = "Pintu_Buka_Engsel" if buka else f"{tag}_Engsel"
    eng = kosong(nama_engsel, kol, (s * 2.2, ya, 0.0))
    dm = mat(WARNA_PINTU[idx], 0.55)
    pj = pb - ya - 0.008
    kotak(f"{tag}_DaunPintu", (0.045, pj, tp - 0.1), (-s * 0.0225, pj / 2, 0.085 + (tp - 0.1) / 2),
          dm, kol, induk=eng)
    bola(f"{tag}_Gagang", (-s * 0.07, pj - 0.09, 0.75), 0.028, mat("d9b44a", 0.3), kol, induk=eng)
    # bukaan di celah dekat engsel ditutup lis supaya tidak bolong
    kotak(f"{tag}_LisEngsel", (0.02, 0.06, tp - 0.08), (s * 2.11, pa + 0.03, 0.08 + (tp - 0.08) / 2), kayu, kol)
    if buka:
        for fr, sudut in ((1, 0), (24, 0), (60, 80), (FRAME_AKHIR, 80)):
            eng.rotation_euler = (0, 0, radians(-s * sudut))
            eng.keyframe_insert("rotation_euler", frame=fr)

    jendela(tag, s, y0 + 1.55, kol)
    # teras keramik
    kotak(f"{tag}_Teras", (0.8, LEBAR_UNIT - 0.02, 0.08), (s * 1.7, (y0 + y1) / 2, 0.04),
          mat("c9b7a0" if i % 2 else "b8c2bd", 0.5), kol, bevel=0.008)
    # lampu teras menempel di dinding, di antara pintu dan jendela
    ly = y0 + 1.03
    kotak(f"{tag}_LampuDudukan", (0.03, 0.09, 0.09), (s * 2.085, ly, 1.6), mat("333333", 0.5), kol)
    bola(f"{tag}_LampuTeras", (s * 2.02, ly, 1.6), 0.05,
         mat("fff0c0", 0.4, "M_Bohlam"), kol)
    lampu(f"Cahaya_Teras_{tag}", (s * 1.92, ly, 1.57), 9, "ffc070")
    teks(f"{tag}_Nomor", str(i * 2 + (1 if s < 0 else 2)), (s * 2.097, (pa + pb) / 2, 1.68), 0.14,
         mat("222222"), kol, (radians(90), 0, radians(-90 * s)))

def atap(sisi):
    s = sisi
    y0, y1 = Y_AWAL - 0.15, Y_AWAL + JML_UNIT * LEBAR_UNIT + 0.15
    prof = [(1.75, T_DINDING), (3.0, 2.75), (4.15, T_DINDING)]
    v = [(s * x, y, z) for y in (y0, y1) for x, z in prof]
    f = [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (0, 2, 1), (3, 4, 5)]
    nm = "Kiri" if s < 0 else "Kanan"
    mesh(f"Atap_{nm}", v, f, mat("9c4a37" if s < 0 else "6d7790", 0.7), "Rumah")
    for k in range(1, 6):                    # garis genteng
        t = k / 6
        x, z = 1.75 + 1.25 * t, T_DINDING + 0.85 * t
        batang(f"Genteng_{nm}_{k}", (s * x, y0, z + 0.008), (s * x, y1, z + 0.008), 0.016,
               mat("7e3a2b" if s < 0 else "565f76", 0.7), "Rumah")

# ------------------------------------------------------------ jemuran
def pakaian(nama, jenis, warna, induk):
    """Lembaran tipis menggantung di bawah tali (origin = titik tali)."""
    if jenis == "kaos":
        p = [(-.09, 0), (.09, 0), (.21, -.09), (.17, -.17), (.11, -.13), (.11, -.42),
             (-.11, -.42), (-.11, -.13), (-.17, -.17), (-.21, -.09)]
    elif jenis == "celana":
        p = [(-.12, 0), (.12, 0), (.14, -.46), (.03, -.46), (0, -.18), (-.03, -.46), (-.14, -.46)]
    else:                                     # handuk / sarung
        p = [(-.14, 0), (.14, 0), (.14, -.44), (-.14, -.44)]
    n, t = len(p), 0.006
    v = [(-t, y, z) for y, z in p] + [(t, y, z) for y, z in p]
    f = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    f += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh(nama, v, f, mat(warna, 0.95), "Jemuran", induk=induk)

def jemuran(tag, sisi, y_tengah, daftar):
    s, x, tinggi = sisi, sisi * 1.46, 1.15
    a, b = y_tengah - 0.8, y_tengah + 0.8
    for n, y in (("A", a), ("B", b)):
        batang(f"{tag}_Tiang{n}", (x, y, 0.08), (x, y, tinggi + 0.04), 0.022, mat("6b4a2f"), "Jemuran")
        kotak(f"{tag}_Kaki{n}", (0.16, 0.06, 0.03), (x, y, 0.095), mat("6b4a2f"), "Jemuran")
    batang(f"{tag}_Tali", (x, a, tinggi), (x, b, tinggi), 0.006, mat("e8e8e8"), "Jemuran")
    for k, (jenis, warna) in enumerate(daftar):
        y = a + (k + 0.5) * (b - a) / len(daftar)
        piv = kosong(f"{tag}_Gantung{k + 1}", "Jemuran", (x, y, tinggi))
        pakaian(f"{tag}_Baju{k + 1}", jenis, warna, piv)
        for dy in (-0.06, 0.06):
            kotak(f"{tag}_Jepit{k + 1}{dy}", (0.026, 0.02, 0.05), (0, dy, 0), mat("f2b233"),
                  "Jemuran", induk=piv)
        fase = random.random() * 2 * pi
        for fr in range(1, FRAME_AKHIR + 2, 6):
            sudut = 5 * sin(2 * pi * 2 * (fr - 1) / FRAME_AKHIR + fase)
            piv.rotation_euler = (0, radians(sudut), 0)
            piv.keyframe_insert("rotation_euler", frame=fr)

# ------------------------------------------------------------ pot & kucing
def pot(nama, x, y, skala=1.0):
    k = "Tanaman"
    batang(f"{nama}_Pot", (x, y, 0.08), (x, y, 0.08 + 0.2 * skala), 0.085 * skala,
           mat("b0473a", 0.8), k, r1=0.12 * skala)
    z = 0.08 + 0.2 * skala
    bola(f"{nama}_Daun", (x, y, z + 0.11 * skala), 0.135 * skala, mat("2f8a43", 0.9), k)
    for j in range(3):
        t = j * 2.1
        bola(f"{nama}_Daun{j}", (x + 0.07 * skala * cos(t), y + 0.07 * skala * sin(t), z + 0.19 * skala),
             0.08 * skala, mat("46a552", 0.9), k)

def kucing(x, y, z_lantai=0.08):
    k = "Kucing"
    akar = kosong("Kucing_Tidur", k, (x, y, z_lantai))
    orange, krem = mat("e08a3c", 0.95), mat("f4e3c8", 0.95)
    badan = bola("Kucing_Badan", (0, 0, 0.085), 0.085, orange, k, (1.25, 1.7, 1.0), akar)
    bola("Kucing_Kepala", (-0.02, -0.15, 0.078), 0.075, orange, k, induk=akar)
    bola("Kucing_Moncong", (-0.035, -0.212, 0.062), 0.03, krem, k, induk=akar)
    for dx in (-0.065, 0.025):
        batang(f"Kucing_Telinga{dx}", (dx, -0.145, 0.135), (dx, -0.15, 0.2), 0.028, orange, k,
               r1=0.002, induk=akar)
    for dx in (-0.058, -0.008):   # mata terpejam
        kotak(f"Kucing_Mata{dx}", (0.025, 0.005, 0.005), (dx, -0.222, 0.092), mat("3a2a20"), k, induk=akar)
    ekor = [(0.0, 0.14, 0.035), (-0.09, 0.14, 0.028), (-0.135, 0.05, 0.028), (-0.125, -0.06, 0.028)]
    for j in range(3):
        batang(f"Kucing_Ekor{j}", ekor[j], ekor[j + 1], 0.028, orange, k, induk=akar)
    for fr in range(1, FRAME_AKHIR + 2, 12):   # napas; dasar tetap menempel lantai
        e = 0.5 - 0.5 * cos(2 * pi * 2 * (fr - 1) / FRAME_AKHIR)
        badan.scale = (1, 1, 1 + 0.06 * e)
        badan.location = (0, 0, 0.085 + 0.085 * 0.06 * e)
        badan.keyframe_insert("scale", frame=fr)
        badan.keyframe_insert("location", frame=fr)

# ------------------------------------------------------------ motor bebek
def motor(x, y):
    """Depan motor menghadap +Y (sejajar gang). Ban menyentuh z=0."""
    k = "Motor"
    a = kosong("Motor_Bebek", k, (x, y, 0.0))
    ban, pelek = mat("151515", 0.9), mat("b9bcc2", 0.3)
    merah, putih, hitam = mat("b8262b", 0.3), mat("ececec", 0.3), mat("1d1d20", 0.6)
    for nm, yy in (("Depan", 0.44), ("Belakang", -0.42)):
        cincin(f"Motor_Ban{nm}", (0, yy, 0.21), 0.162, 0.048, ban, k, a)
        cincin(f"Motor_Pelek{nm}", (0, yy, 0.21), 0.11, 0.014, pelek, k, a)
        batang(f"Motor_Hub{nm}", (-0.075, yy, 0.21), (0.075, yy, 0.21), 0.03, pelek, k, induk=a)
        for j in range(3):
            t = j * pi / 3
            batang(f"Motor_Jari{nm}{j}", (0, yy - 0.11 * cos(t), 0.21 - 0.11 * sin(t)),
                   (0, yy + 0.11 * cos(t), 0.21 + 0.11 * sin(t)), 0.008, pelek, k, induk=a)
    for dx in (-0.065, 0.065):
        batang(f"Motor_Garpu{dx}", (dx, 0.44, 0.21), (dx, 0.33, 0.62), 0.02, pelek, k, induk=a)
        batang(f"Motor_Lengan{dx}", (dx, -0.42, 0.21), (dx, -0.08, 0.27), 0.024, hitam, k, induk=a)
    kotak("Motor_SpakborDepan", (0.11, 0.3, 0.035), (0, 0.44, 0.445), merah, k, a, 0.015)
    kotak("Motor_Mesin", (0.17, 0.26, 0.17), (0, 0.02, 0.25), mat("55585e", 0.4), k, a, 0.04)
    batang("Motor_Rangka", (0, 0.31, 0.6), (0, 0.04, 0.3), 0.055, merah, k, induk=a)
    kotak("Motor_Tameng", (0.27, 0.07, 0.34), (0, 0.27, 0.46), putih, k, a, 0.03)
    kotak("Motor_Bodi", (0.22, 0.54, 0.2), (0, -0.29, 0.45), merah, k, a, 0.07)
    kotak("Motor_Jok", (0.19, 0.56, 0.075), (0, -0.27, 0.58), hitam, k, a, 0.03)
    kotak("Motor_Behel", (0.16, 0.14, 0.03), (0, -0.6, 0.55), hitam, k, a, 0.01)
    kotak("Motor_LampuBelakang", (0.1, 0.04, 0.05), (0, -0.57, 0.48), mat("e0322e", 0.3), k, a, 0.01)
    kotak("Motor_Kepala", (0.19, 0.15, 0.15), (0, 0.32, 0.68), putih, k, a, 0.055)
    bola("Motor_LampuDepan", (0, 0.4, 0.68), 0.045, mat("fff6d5", 0.2, "M_LampuMotor"), k,
         (1.2, 0.5, 0.8), a)
    batang("Motor_Setang", (-0.25, 0.3, 0.72), (0.25, 0.3, 0.72), 0.018, pelek, k, induk=a)
    for dx in (-0.25, 0.19):
        batang(f"Motor_Grip{dx}", (dx, 0.3, 0.72), (dx + 0.06, 0.3, 0.72), 0.027, ban, k, induk=a)
    batang("Motor_Knalpot", (0.11, -0.02, 0.2), (0.12, -0.58, 0.27), 0.028, pelek, k, r1=0.042, induk=a)
    batang("Motor_Standar", (-0.07, -0.06, 0.23), (-0.19, -0.08, 0.012), 0.014, hitam, k, induk=a)
    kotak("Motor_TapakStandar", (0.06, 0.05, 0.012), (-0.19, -0.08, 0.006), hitam, k, a)

# ------------------------------------------------------------ tiang, kabel, lampu
def lampu(nama, loc, daya, warna="ffb860", radius=0.08):
    l = bpy.data.lights.new(nama, "POINT")
    l.color = rgb(warna)[:3]
    l.energy = 0.0
    l.shadow_soft_size = radius
    o = obj(nama, l, "Lampu", loc)
    o["daya_malam"] = daya
    return o

def kabel(nama, p0, p1, kendur=0.12, n=14):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                    p0[2] + (p1[2] - p0[2]) * t - 4 * kendur * t * (1 - t)))
    for i in range(n):
        batang(f"{nama}_{i}", pts[i], pts[i + 1], 0.009, mat("111111", 0.5), "Listrik", n=6)

def tiang(nama, x, y, t=3.6):
    s = 1 if x > 0 else -1
    k = "Listrik"
    batang(nama, (x, y, 0.0), (x, y, t), 0.07, mat("9a9da3", 0.6), k, r1=0.05)
    kotak(f"{nama}_Palang", (0.44, 0.06, 0.06), (x, y, t - 0.12), mat("5d4030"), k)
    for dx in (-0.18, 0.18):
        batang(f"{nama}_Isolator{dx}", (x + dx, y, t - 0.09), (x + dx, y, t - 0.02), 0.025,
               mat("e9e9e4", 0.2), k)
    lx = x - s * 0.42
    batang(f"{nama}_LenganLampu", (x - s * 0.05, y, 2.55), (lx, y, 2.68), 0.018, mat("55585e"), k)
    batang(f"{nama}_Tudung", (lx, y, 2.69), (lx, y, 2.6), 0.04, mat("2f4a3a", 0.5), k, r1=0.14)
    bola(f"{nama}_Bohlam", (lx, y, 2.575), 0.055, mat("fff0c0", 0.4, "M_Bohlam"), k)
    lampu(f"Cahaya_Gang_{nama}", (lx, y, 2.47), 75)

def buat_listrik():
    tiang("Tiang_Kanan", 1.18, 2.3)
    tiang("Tiang_Kiri", -1.18, 8.2)
    for dx in (-0.18, 0.18):
        kabel(f"Kabel_Lintang{dx}", (1.18 + dx, 2.3, 3.58), (-1.18 + dx, 8.2, 3.58), 0.18)
        kabel(f"Kabel_Depan{dx}", (1.18 + dx, 2.3, 3.58), (-2.6 + dx, -3.0, 3.9), 0.15)
        kabel(f"Kabel_Ujung{dx}", (-1.18 + dx, 8.2, 3.58), (1.8 + dx, 13.5, 3.7), 0.15)
    kabel("Kabel_Rumah_Kanan", (1.18, 2.3, 3.2), (1.76, 3.6, 1.93), 0.05)
    kabel("Kabel_Rumah_Kiri", (-1.18, 8.2, 3.2), (-1.76, 6.9, 1.93), 0.05)

# ------------------------------------------------------------ warung & kemasan
# Kemasan bergaya khas warung Indonesia (bentuk & skema warna), tanpa logo/merek.
def mie_instan(nama, pusat, dasar, aksen):
    """Bungkus bantal referensi Google terbaring: goreng merah-putih / kuah hijau-kuning."""
    x, y, z = pusat
    k = "Kemasan"
    goreng = aksen == "c8262c" and dasar != "2f8f4e"
    badan = "d63a2f" if goreng else "2e8b57"
    kotak(f"{nama}", (0.13, 0.095, 0.044), pusat, mat(badan, 0.35), k, bevel=0.018)
    for dx in (-0.074, 0.074):
        kotak(f"{nama}_Las{dx}", (0.018, 0.088, 0.008), (x + dx, y, z), mat("e8e8e8", 0.3), k)
    if goreng:
        kotak(f"{nama}_Putih", (0.11, 0.030, 0.002), (x, y + 0.030, z + 0.023), mat("ffffff", 0.35), k)
        kotak(f"{nama}_Pita", (0.11, 0.012, 0.002), (x, y + 0.010, z + 0.023), mat("1e8a49", 0.35), k)
        teks(f"{nama}_Label", "MI GORENG", (x, y - 0.008, z + 0.025), 0.020, mat("ffd23f"), k, (0, 0, 0), maxw=0.102)
    else:
        kotak(f"{nama}_Pita", (0.11, 0.016, 0.002), (x, y + 0.036, z + 0.023), mat("d63a2f", 0.35), k)
        kotak(f"{nama}_Panel", (0.055, 0.055, 0.002), (x - 0.026, y - 0.008, z + 0.023), mat("f6c945", 0.35), k)
        teks(f"{nama}_Label", "MI\nKUAH", (x - 0.026, y - 0.008, z + 0.025), 0.016, mat("c0392b"), k, (0, 0, 0), maxw=0.044)
    bola(f"{nama}_Mangkuk", (x + 0.032, y - 0.020, z + 0.022), 0.024, mat("2b2b2b", 0.5), k, (1.3, 1, 0.12))
    bola(f"{nama}_GambarMie", (x + 0.032, y - 0.020, z + 0.024), 0.020, mat("e8b23f", 0.5), k, (1.3, 1, 0.12))
    bola(f"{nama}_Telur", (x + 0.026, y - 0.014, z + 0.026), 0.010, mat("ffffff", 0.5), k, (1.2, 1, 0.15))

def sabun(nama, pusat, warna):
    x, y, z = pusat
    k = "Kemasan"
    kotak(nama, (0.11, 0.065, 0.045), pusat, mat(warna, 0.35), k, bevel=0.008)
    bola(f"{nama}_Oval", (x, y - 0.033, z), 0.018, mat("f7f7f2", 0.3), k, (2.0, 0.15, 0.9))
    teks(f"{nama}_Label", "SABUN", (x, y - 0.037, z), 0.014, mat("333333"), k, maxw=0.060)

def renteng_kopi(nama, x, y, z_atas, dasar, aksen, n=5):
    """Rentengan sachet referensi Google: hitam-merah / cokelat-emas, segel foil, cangkir."""
    k = "Kemasan"
    susu = dasar in ("f1e6c8", "b8860b") or aksen == "b8860b"
    batang(f"{nama}_Tali", (x, y, z_atas), (x, y, z_atas - 0.05), 0.004, mat("dddddd"), k)
    for i in range(n):
        z = z_atas - 0.05 - i * 0.108 - 0.054
        atas = "4a2a14" if susu else "1a1a1a"
        bawah = "d9a62e" if susu else "b03a2e"
        kotak(f"{nama}_Sachet{i}", (0.066, 0.012, 0.049), (x, y, z + 0.0245), mat(atas, 0.25), k, bevel=0.004)
        kotak(f"{nama}_Bawah{i}", (0.066, 0.012, 0.049), (x, y, z - 0.0245), mat(bawah, 0.25), k, bevel=0.004)
        for dz in (-0.052, 0.052):
            kotak(f"{nama}_Segel{i}{dz}", (0.07, 0.004, 0.01), (x, y, z + dz), mat("c9ccd1", 0.25), k)
        kotak(f"{nama}_Pita{i}", (0.055, 0.002, 0.014), (x, y - 0.007, z - 0.006), mat("f1e3c0", 0.3), k)
        bola(f"{nama}_Cangkir{i}", (x, y - 0.008, z - 0.030), 0.016, mat("ffffff", 0.4), k, (1.3, 0.2, 0.8))
        teks(f"{nama}_Teks{i}", "KOPI\nSUSU" if susu else "KOPI", (x, y - 0.009, z + 0.026),
             0.015 if susu else 0.022, mat("ffd23f" if susu else "ffffff"), k, maxw=0.050)

def warung():
    k = "Warung"
    yd, yb = 10.6, 11.7          # muka depan & belakang
    cat, kayu = mat("7fb8a4", 0.8), mat("8a5a34", 0.6)
    kotak("Warung_Lantai", (2.3, yb - yd, 0.06), (0, (yd + yb) / 2, 0.03), mat("9a948a"), k)
    kotak("Warung_Belakang", (2.3, 0.08, 1.9), (0, yb - 0.04, 0.95), mat("d9cfa8"), k)
    for s in (-1, 1):
        kotak(f"Warung_Samping{s}", (0.08, yb - yd - 0.08, 1.9), (s * 1.11, (yd + yb - 0.08) / 2, 0.95), cat, k)
    kotak("Warung_Etalase", (2.14, 0.08, 0.54), (0, yd + 0.04, 0.33), cat, k)
    kotak("Warung_Meja", (2.14, 0.3, 0.05), (0, yd + 0.07, 0.625), kayu, k, bevel=0.008)
    kotak("Warung_Balok", (2.14, 0.08, 0.26), (0, yd + 0.04, 1.77), cat, k)
    kotak("Warung_Atap", (2.6, 1.6, 0.09), (0, yd + 0.45, 1.945), mat("8b4535"), k)
    for i in range(12):                     # lisplang belang merah-putih
        kotak(f"Warung_Lis{i}", (2.6 / 12, 0.03, 0.14), (-1.3 + (i + 0.5) * 2.6 / 12, yd - 0.365, 1.87),
              mat("c8332e" if i % 2 else "f4f1e8"), k)
    kotak("Warung_Papan", (1.1, 0.03, 0.2), (0, yd - 0.015, 1.76), mat("234a86"), k)
    teks("Warung_Nama", "WARUNG", (0, yd - 0.033, 1.76), 0.16, mat("fff2c4"), k)
    batang("Warung_Rel", (-1.07, yd + 0.04, 1.6), (1.07, yd + 0.04, 1.6), 0.012, mat("888c92", 0.3), k)
    kopi = [("b21f24", "f2c230"), ("5a3420", "e8d3a8"), ("b21f24", "f2c230"), ("f1e6c8", "b8860b")]
    for i, (d, a) in enumerate(kopi):
        renteng_kopi(f"Kopi_Kiri{i}", -0.95 + i * 0.13, yd + 0.04, 1.6, d, a)
        renteng_kopi(f"Kopi_Kanan{i}", 0.56 + i * 0.13, yd + 0.04, 1.6, a if i == 1 else d, d if i == 1 else a)
    mie = [("f4ead2", "c8262c"), ("e9b824", "2f7d3b"), ("2f8f4e", "c8262c")]
    for i, (d, a) in enumerate(mie):        # tumpukan mi di meja
        for j in range(3):
            mie_instan(f"Mie_{i}_{j}", (-0.55 + i * 0.17, yd + 0.05, 0.65 + 0.022 + j * 0.046), d, a)
    for i, w in enumerate(("c4252b", "e58fb1", "f0f0ea", "3f9b62")):
        for j in range(2):
            sabun(f"Sabun_{i}_{j}", (0.12 + i * 0.125, yd + 0.04, 0.65 + 0.0225 + j * 0.046), w)
    for r, z in enumerate((0.8, 1.15)):     # rak belakang
        kotak(f"Warung_Rak{r}", (2.14, 0.2, 0.035), (0, yb - 0.18, z), kayu, k)
        for i in range(11):
            x = -0.9 + i * 0.18
            top = z + 0.0175
            if (i + r) % 3 == 0:
                batang(f"Toples_{r}_{i}", (x, yb - 0.18, top), (x, yb - 0.18, top + 0.15), 0.06,
                       mat("cfe3ea", 0.1), "Kemasan")
                batang(f"Tutup_{r}_{i}", (x, yb - 0.18, top + 0.15), (x, yb - 0.18, top + 0.18), 0.045,
                       mat("c8332e", 0.4), "Kemasan")
            elif (i + r) % 3 == 1:
                mie_instan(f"MieRak_{r}_{i}", (x, yb - 0.18, top + 0.022), *mie[i % 3])
            else:
                sabun(f"SabunRak_{r}_{i}", (x, yb - 0.18, top + 0.0225), ("c4252b", "e58fb1", "3f9b62")[i % 3])
    lampu("Cahaya_Warung", (0, yd + 0.4, 1.45), 22, "ffd090")
    bola("Warung_Bohlam", (0, yd + 0.4, 1.845), 0.055, mat("fff0c0", 0.4, "M_Bohlam"), k)

# ------------------------------------------------------------ latar
def latar():
    for i in range(14):
        x = -13 + i * 2.0 + random.uniform(-0.4, 0.4)
        y = 19 + random.uniform(0, 5)
        h = random.uniform(1.6, 2.2)
        kotak(f"Latar_Rumah{i}", (1.6, 1.4, h), (x, y, h / 2 - 0.04),
              mat(random.choice(WARNA_DINDING)), "Latar")
        v = [(-0.9, -0.8, 0), (0.9, -0.8, 0), (0.9, 0.8, 0), (-0.9, 0.8, 0), (-0.5, 0, 0.65), (0.5, 0, 0.65)]
        f = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (0, 3, 2, 1)]
        mesh(f"Latar_Atap{i}", v, f, mat(random.choice(("9c4a37", "6d7790", "b5603c"))), "Latar",
             (x, y, h - 0.04))
    for i in range(10):
        x, y = -10 + i * 2.3, 26 + random.uniform(0, 3)
        batang(f"Latar_Batang{i}", (x, y, -0.04), (x, y, 1.8), 0.14, mat("6b4a2f"), "Latar")
        bola(f"Latar_Tajuk{i}", (x, y, 2.3), 0.9, mat("356f3b", 0.95), "Latar")

# ------------------------------------------------------------ kamera, posisi, mode
def arahkan(o, target):
    dx, dy, dz = (target[i] - o.location[i] for i in range(3))
    o.rotation_euler = (math.atan2(math.hypot(dx, dy), -dz), 0, math.atan2(-dx, dy))

def kamera(nama, loc, target, lensa):
    c = bpy.data.cameras.new(nama)
    c.lens, c.sensor_fit, c.sensor_height = lensa, "VERTICAL", 36
    o = obj(nama, c, "Kamera", loc)
    arahkan(o, target)
    return o

def posisi_karakter():
    for nm, x, rz in (("POS_Karakter_A", -0.42, 90), ("POS_Karakter_B", 0.42, -90)):
        e = kosong(nm, "Posisi", (x, 4.0, 0.0))
        e.rotation_euler = (0, 0, radians(rz))   # asumsi muka karakter = -Y
        e.empty_display_type, e.empty_display_size = "ARROWS", 0.3

def set_mode(mode):
    sc = bpy.context.scene
    malam = mode == "malam"
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = rgb("2a3866" if malam else "b5cbe0")
    bg.inputs["Strength"].default_value = 0.55 if malam else 0.75
    matahari = bpy.data.objects["Matahari"].data
    matahari.energy = 0.25 if malam else 2.8
    matahari.color = rgb("8fa8ff" if malam else "fff1da")[:3]
    for o in KOL["Lampu"].objects:
        o.data.energy = o["daya_malam"] if malam else 0.0
    for nama, kuat in (("M_Bohlam", 7.0), ("M_Kaca_Rumah", 1.6), ("M_LampuMotor", 0.0)):
        b = MAT[nama].node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Strength"].default_value = kuat if malam else 0.0
    kaca = MAT["M_Kaca_Rumah"].node_tree.nodes["Principled BSDF"]
    warna = rgb("ffc468" if malam else "9fc7d6")
    kaca.inputs["Base Color"].default_value = warna
    kaca.inputs["Emission Color"].default_value = warna

def atur_render():
    sc = bpy.context.scene
    for mesin in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = mesin
            break
        except TypeError:
            pass
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, FRAME_AKHIR
    sc.eevee.taa_render_samples = 48
    sc.view_settings.view_transform = "Standard"

def bangun():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    MAT.clear(); KOL.clear()
    sc = bpy.context.scene
    buat_jalan()
    for s in (-1, 1):
        for i in range(JML_UNIT):
            unit_rumah(s, i, buka=(s == 1 and i == 1))
        atap(s)
    # jemuran: kiri unit 2, kanan unit 3
    jemuran("Jemuran_Kiri", -1, Y_AWAL + 1.5 * LEBAR_UNIT,
            [("kaos", "d83a3a"), ("celana", "2f5fb3"), ("handuk", "f3f3ee"), ("kaos", "f2b233")])
    jemuran("Jemuran_Kanan", 1, Y_AWAL + 2.5 * LEBAR_UNIT,
            [("handuk", "2f9a8f"), ("kaos", "8d5bc1"), ("celana", "444a5c"), ("kaos", "ef7f9f")])
    # pot di teras, merapat ke dinding sisi jendela
    for s in (-1, 1):
        for i in range(JML_UNIT):
            y0 = Y_AWAL + i * LEBAR_UNIT
            tag = f"Tanaman_{'Ki' if s < 0 else 'Ka'}{i + 1}"
            pot(tag + "a", s * 1.91, y0 + 1.38, 1.0)
            if i % 2 == 0:
                pot(tag + "b", s * 1.93, y0 + 1.8, 0.75)
    kucing(-1.55, Y_AWAL + 1.55)
    motor(-0.95, 6.3)
    buat_listrik()
    warung()
    latar()
    posisi_karakter()
    s = bpy.data.lights.new("Matahari", "SUN")
    s.angle = radians(4)
    obj("Matahari", s, "Lampu_Langit").rotation_euler = (radians(42), radians(18), 0)
    w = bpy.data.worlds.new("Langit")
    w.use_nodes = True
    sc.world = w
    sc.camera = kamera("Cam_Utama", (0.0, -4.6, 1.9), (0.0, 5.0, 1.15), 32)
    kamera("Cam_Dialog", (0.0, 0.0, 1.15), (0.0, 4.0, 0.8), 55)
    kamera("Cam_Warung", (0.0, 8.0, 1.25), (0.0, 10.8, 1.05), 45)
    atur_render()

def main():
    import argparse
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=("siang", "malam", "keduanya"), default="siang")
    p.add_argument("--render", action="store_true", help="render gambar PNG")
    p.add_argument("--anim", action="store_true", help="render 120 frame PNG")
    p.add_argument("--blend", help="simpan file .blend")
    p.add_argument("--kamera", default="Cam_Utama", choices=("Cam_Utama", "Cam_Dialog", "Cam_Warung"))
    p.add_argument("--keluar", default=".", help="folder hasil render")
    a = p.parse_args(argv)
    bangun()
    sc = bpy.context.scene
    sc.camera = bpy.data.objects[a.kamera]
    folder = os.path.abspath(a.keluar)
    for mode in (("siang", "malam") if a.mode == "keduanya" else (a.mode,)):
        set_mode(mode)
        if a.render:
            sc.frame_set(1)
            sc.render.filepath = os.path.join(folder, f"gang_{mode}_{a.kamera}.png")
            bpy.ops.render.render(write_still=True)
        if a.anim:
            sc.render.filepath = os.path.join(folder, f"anim_{mode}", "f_")
            bpy.ops.render.render(animation=True)
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))

if __name__ == "__main__":
    main()
