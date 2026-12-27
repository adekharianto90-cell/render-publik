"""Fasad stasiun kereta Jakarta arah timur, fajar mendung (Blender 4.5.17).

API : buat_stasiun_timur() -> {'semua': [obj, ...]}
Fasad menghadap -Y, tanah z = 0, timur = +X, barat = -X.
"""
import math
import random

import bpy

KOLEKSI = "STASIUN"
AWALAN = "STN_"

_semua = []
_mat = {}
_col = None


# ----------------------------------------------------------------- material
def _lin(hexa):
    def f(c):
        c /= 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(int(hexa[i:i + 2], 16)) for i in (0, 2, 4)) + (1.0,)


def _bahan(hexa, rough=0.85, emisi=0.0, variasi=0.14, skala=1.6, spek=0.2):
    """Material datar painterly: dua nada warna yang dicampur noise."""
    kunci = (hexa, rough, emisi, variasi, skala, spek)
    if kunci in _mat:
        return _mat[kunci]
    m = bpy.data.materials.new(f"{AWALAN}M_{hexa}_{len(_mat)}")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    dasar = _lin(hexa)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = spek
    if emisi > 0:
        bsdf.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
        bsdf.inputs["Emission Color"].default_value = dasar
        bsdf.inputs["Emission Strength"].default_value = emisi
    else:
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = skala
        noise.inputs["Detail"].default_value = 3.0
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        e = ramp.color_ramp.elements
        e[0].position, e[1].position = 0.38, 0.62
        e[0].color = tuple(c * (1 - variasi) for c in dasar[:3]) + (1,)
        e[1].color = tuple(min(1.0, c * (1 + variasi)) for c in dasar[:3]) + (1,)
        nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
        nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    _mat[kunci] = m
    return m


def _bahan_outline():
    """Inverted hull: sisi belakang transparan, berlaku di EEVEE dan Cycles."""
    if "outline" in _mat:
        return _mat["outline"]
    m = bpy.data.materials.new(AWALAN + "M_outline")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    gelap = nt.nodes.new("ShaderNodeEmission")
    gelap.inputs["Color"].default_value = _lin("17131a")
    bening = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Fac"])
    nt.links.new(gelap.outputs["Emission"], mix.inputs[1])
    nt.links.new(bening.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m.use_backface_culling = True
    _mat["outline"] = m
    return m


# ----------------------------------------------------------------- geometri
def _daftar(obj):
    _col.objects.link(obj)
    _semua.append(obj)
    return obj


def _mesh(nama, verts, faces, mat):
    me = bpy.data.meshes.new(AWALAN + nama)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    me.update()
    return _daftar(bpy.data.objects.new(AWALAN + nama, me))


_SISI = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def _sudut(x0, x1, y0, y1, z0, z1):
    return [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
            (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]


def _kotak(nama, x0, x1, y0, y1, z0, z1, mat, outline=0.0):
    obj = _mesh(nama, _sudut(x0, x1, y0, y1, z0, z1), _SISI, mat)
    if outline > 0:
        t = outline
        hull = _mesh(nama + "_outline",
                     _sudut(x0 - t, x1 + t, y0 - t, y1 + t,
                            max(0.0, z0 - t), z1 + t),
                     [tuple(reversed(f)) for f in _SISI], _bahan_outline())
        hull.visible_shadow = False
        hull.visible_diffuse = False
        hull.visible_glossy = False
    return obj


def _silinder(nama, x, y, z0, z1, r0, r1, mat, n=8):
    v = []
    for z, r in ((z0, r0), (z1, r1)):
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((x + r * math.cos(a), y + r * math.sin(a), z))
    f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    f.append(tuple(reversed(range(n))))
    f.append(tuple(range(n, 2 * n)))
    return _mesh(nama, v, f, mat)


def _bola(nama, x, y, z, r, mat, n=8, m=5):
    v = [(x, y, z - r)]
    for j in range(1, m):
        t = math.pi * j / m
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((x + r * math.sin(t) * math.cos(a),
                      y + r * math.sin(t) * math.sin(a),
                      z - r * math.cos(t)))
    atas = len(v)
    v.append((x, y, z + r))
    f = []
    for i in range(n):
        k = (i + 1) % n
        f.append((0, 1 + k, 1 + i))
        for j in range(m - 2):
            a = 1 + j * n
            f.append((a + i, a + k, a + n + k, a + n + i))
        a = 1 + (m - 2) * n
        f.append((a + i, a + k, atas))
    return _mesh(nama, v, f, mat)


def _poligon_xz(nama, titik, y, mat):
    """Bidang tegak menghadap -Y; titik = [(x, z), ...] berlawanan jarum jam."""
    return _mesh(nama, [(x, y, z) for x, z in titik],
                 [tuple(range(len(titik)))], mat)


def _teks(nama, isi, x, y, z, ukuran, mat, tebal=0.02, lebar_maks=None,
          dasar="CENTER"):
    cu = bpy.data.curves.new(AWALAN + nama, "FONT")
    cu.body = isi
    cu.size = ukuran
    cu.extrude = tebal
    cu.resolution_u = 4
    cu.align_x = "CENTER"
    cu.align_y = dasar
    cu.materials.append(mat)
    obj = bpy.data.objects.new(AWALAN + nama, cu)
    obj.location = (x, y, z)
    obj.rotation_euler = (math.radians(90), 0, 0)
    _daftar(obj)
    if lebar_maks:
        bpy.context.view_layer.update()
        lebar = obj.dimensions.x
        if lebar > lebar_maks:
            cu.size = ukuran * lebar_maks / lebar
    return obj


def _lampu(nama, jenis, loc, energi, warna, rot=(0, 0, 0), radius=0.15):
    data = bpy.data.lights.new(AWALAN + nama, jenis)
    data.energy = energi
    data.color = warna
    if jenis == "POINT":
        data.shadow_soft_size = radius
    obj = bpy.data.objects.new(AWALAN + nama, data)
    obj.location = loc
    obj.rotation_euler = rot
    return _daftar(obj)


# ----------------------------------------------------------------- langit
def _langit():
    w = bpy.data.worlds.get(AWALAN + "Langit") or bpy.data.worlds.new(AWALAN + "Langit")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    koord = N("ShaderNodeTexCoord")
    peta = N("ShaderNodeMapping")
    peta.inputs["Scale"].default_value = (1.0, 1.0, 4.5)  # awan berlapis
    noise = N("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.2
    noise.inputs["Detail"].default_value = 6.0
    ramp = N("ShaderNodeValToRGB")
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.36, _lin("77777f")
    el[1].position, el[1].color = 0.68, _lin("b9b6b4")
    tengah = el.new(0.51)
    tengah.color = _lin("959398")
    pisah = N("ShaderNodeSeparateXYZ")
    barat = N("ShaderNodeMapRange")
    barat.inputs["From Min"].default_value = -1.0
    barat.inputs["From Max"].default_value = 1.0
    barat.inputs["To Min"].default_value = 1.3   # barat lebih terang
    barat.inputs["To Max"].default_value = 0.82
    kali = N("ShaderNodeVectorMath")
    kali.operation = "SCALE"
    bg = N("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.65
    out = N("ShaderNodeOutputWorld")
    L(koord.outputs["Generated"], peta.inputs["Vector"])
    L(peta.outputs["Vector"], noise.inputs["Vector"])
    L(noise.outputs["Fac"], ramp.inputs["Fac"])
    L(koord.outputs["Generated"], pisah.inputs["Vector"])
    L(pisah.outputs["X"], barat.inputs["Value"])
    L(ramp.outputs["Color"], kali.inputs[0])
    L(barat.outputs["Result"], kali.inputs["Scale"])
    L(kali.outputs["Vector"], bg.inputs["Color"])
    L(bg.outputs["Background"], out.inputs["Surface"])


# ----------------------------------------------------------------- bagian
def _tanah():
    _kotak("tanah", -40, 40, -40, 30, -0.3, 0.0, _bahan("343337", 0.75, skala=0.5))
    garis = _bahan("29282c", 0.8)
    for i in range(-12, 13):
        _kotak(f"nat_x{i}", i * 1.6 - 0.012, i * 1.6 + 0.012, -20, -1.6, 0.0, 0.003, garis)
    for j in range(1, 12):
        y = -1.6 - j * 1.6
        _kotak(f"nat_y{j}", -20, 20, y - 0.012, y + 0.012, 0.0, 0.0031, garis)


def _gedung():
    yk, x0, x1 = 10.0, -12.0, 12.0
    lantai, tl, nb = 9, 2.55, 12
    tinggi = lantai * tl
    lb = (x1 - x0) / nb
    sx, sz = 6.6, 16.8  # pusat matahari di pantulan
    _kotak("gedung_badan", x0, x1, yk, yk + 5, 0, tinggi,
           _bahan("34343b", 0.6), outline=0.07)

    # panel kaca: gradasi emas menurut jarak ke matahari
    gradasi = [(3.0, "ffd27a", 1.0), (5.5, "d9a455", 0.75), (8.5, "a67f4c", 0.55),
               (12.5, "776650", 0.4), (99.0, "55565c", 0.3)]
    for j in range(lantai * 2):
        for i in range(nb * 2):
            a, b = x0 + i * lb / 2, x0 + (i + 1) * lb / 2
            c, d = j * tl / 2, (j + 1) * tl / 2
            jarak = math.hypot((a + b) / 2 - sx, (c + d) / 2 - sz)
            jarak += random.uniform(-0.6, 0.6)
            for batas, warna, kuat in gradasi:
                if jarak < batas:
                    break
            _poligon_xz(f"kaca_{i}_{j}", [(a, c), (b, c), (b, d), (a, d)],
                        yk - 0.01, _bahan(warna, 0.25, emisi=kuat))

    # siluet gedung lain di dalam pantulan
    bayang = _bahan("615750", 0.5, emisi=0.45)
    for k, (bx, lw, h) in enumerate([(-11.2, 2.4, 13.5), (-8.3, 1.8, 17.0),
                                     (-5.8, 3.0, 11.0), (-1.9, 2.0, 14.5),
                                     (1.2, 1.6, 10.2), (9.7, 1.9, 9.4)]):
        _poligon_xz(f"siluet_{k}", [(bx, 0), (bx + lw, 0), (bx + lw, h),
                                    (bx, h)], yk - 0.03, bayang)

    # cakram matahari
    for nama, r, y, warna, kuat in [("halo", 2.45, yk - 0.05, "ffc766", 1.2),
                                    ("matahari", 1.65, yk - 0.07, "fff0bd", 3.0)]:
        titik = [(sx + r * math.cos(2 * math.pi * i / 40),
                  sz + r * math.sin(2 * math.pi * i / 40)) for i in range(40)]
        _poligon_xz(nama, titik, y, _bahan(warna, 0.3, emisi=kuat))

    mull = _bahan("1f1e24", 0.5)
    for i in range(nb + 1):
        x = x0 + i * lb
        _kotak(f"mullion_v{i}", x - 0.07, x + 0.07, yk - 0.18, yk, 0, tinggi, mull)
    for j in range(lantai + 1):
        z = j * tl
        _kotak(f"mullion_h{j}", x0, x1, yk - 0.16, yk, max(0, z - 0.09), z + 0.09, mull)


def _fasad():
    dinding = _bahan("6b5e56")
    gelap = _bahan("453d3a")
    atap = _bahan("514743")
    for s in (-1, 1):
        a, b = sorted((s * 3.6, s * 10.0))
        _kotak(f"dinding_{s}", a, b, 0.0, 0.4, 0, 5.6, dinding, outline=0.04)
        _kotak(f"dasar_{s}", a, b, -0.08, 0.0, 0, 0.55, gelap)
        _kotak(f"samping_{s}", s * 10 - 0.2, s * 10 + 0.2, 0.4, 4.2, 0, 5.6, gelap, outline=0.04)
        for k in range(2):
            cx = s * (5.3 + k * 3.0)
            _kotak(f"bingkai_{s}_{k}", cx - 0.95, cx + 0.95, -0.06, 0.0, 1.35, 3.55, gelap)
            _kotak(f"jendela_{s}_{k}", cx - 0.82, cx + 0.82, -0.08, -0.06, 1.48, 3.42,
                   _bahan("8a6a45", 0.3, emisi=0.35))
            _kotak(f"kisi_{s}_{k}", cx - 0.03, cx + 0.03, -0.1, -0.08, 1.48, 3.42, gelap)
    _kotak("ambang", -3.6, 3.6, 0.0, 0.4, 3.8, 5.6, dinding, outline=0.04)
    _kotak("atap", -10.6, 10.6, -1.6, 4.4, 5.6, 6.2, atap, outline=0.05)
    _kotak("lisplang", -10.6, 10.6, -1.66, -1.6, 5.72, 5.9, _bahan("8a6f55"))
    for i, x in enumerate((-9.8, -6.9, -3.6, 3.6, 6.9, 9.8)):
        _kotak(f"kolom_{i}", x - 0.22, x + 0.22, -1.4, -0.96, 0, 5.6,
               _bahan("776a61"), outline=0.03)
        _kotak(f"umpak_{i}", x - 0.32, x + 0.32, -1.5, -0.86, 0, 0.3, gelap)

    # interior: dinding belakang, plafon, loket, gate
    _kotak("belakang", -9.8, 9.8, 4.0, 4.2, 0, 5.6, _bahan("4b423d"))
    _kotak("plafon", -3.6, 3.6, 0.4, 4.0, 3.8, 3.95, gelap)
    lampu = _bahan("ffbd70", 0.4, emisi=1.8)
    for i, y in enumerate((0.9, 2.2, 3.4)):
        _kotak(f"strip_dalam_{i}", -2.9, 2.9, y - 0.07, y + 0.07, 3.76, 3.8, lampu)
    for i, x in enumerate((-8.3, -5.2, -1.8, 1.8, 5.2, 8.3)):
        _kotak(f"strip_teras_{i}", x - 1.2, x + 1.2, -0.72, -0.56, 5.56, 5.6, lampu)
    for i, x in enumerate((-2.0, 2.0)):
        _lampu(f"cahaya_dalam_{i}", "POINT", (x, 1.6, 3.3), 70, (1.0, 0.62, 0.32))
    for i, x in enumerate((-6.0, 0.0, 6.0)):
        _lampu(f"cahaya_teras_{i}", "POINT", (x, -0.7, 5.1), 45, (1.0, 0.64, 0.34))

    _kotak("loket", -3.3, -1.7, 3.0, 4.0, 0, 2.5, _bahan("5d4a3e"))
    _kotak("loket_kaca", -3.0, -2.0, 2.97, 3.0, 1.15, 1.95, _bahan("c99a60", 0.3, emisi=0.6))
    _kotak("loket_meja", -3.15, -1.85, 2.8, 3.0, 1.02, 1.12, gelap)
    _teks("loket_teks", "LOKET", -2.5, 2.96, 2.2, 0.3, _bahan("f2dfb8", emisi=0.9))
    for i, x in enumerate((-0.7, 0.35, 1.4, 2.45)):
        _kotak(f"gate_{i}", x, x + 0.25, 1.9, 2.7, 0, 1.0, _bahan("6d7076", 0.45))
        _kotak(f"gate_led_{i}", x + 0.06, x + 0.19, 1.88, 1.9, 0.82, 0.92,
               _bahan("63d98a", emisi=1.2))


def _petugas(x=1.1, y=-0.15):
    baju, celana = _bahan("24365a"), _bahan("1b2338")
    kulit, hitam = _bahan("a8714f"), _bahan("121216", 0.5)
    for s in (-1, 1):
        cx = x + s * 0.13
        _kotak(f"sepatu_{s}", cx - 0.1, cx + 0.1, y - 0.2, y + 0.1, 0, 0.1, hitam)
        _kotak(f"kaki_{s}", cx - 0.09, cx + 0.09, y - 0.08, y + 0.09, 0.1, 0.9, celana)
        ax = x + s * 0.34
        _kotak(f"lengan_{s}", ax - 0.07, ax + 0.07, y - 0.07, y + 0.08, 0.86, 1.48, baju)
        _bola(f"tangan_{s}", ax, y, 0.81, 0.07, kulit)
    _kotak("sabuk", x - 0.26, x + 0.26, y - 0.13, y + 0.13, 0.9, 0.98, hitam)
    _kotak("badan", x - 0.27, x + 0.27, y - 0.13, y + 0.13, 0.98, 1.5, baju)
    _kotak("lencana", x + 0.08, x + 0.17, y - 0.145, y - 0.13, 1.3, 1.39,
           _bahan("e0b85a", 0.35))
    _silinder("leher", x, y, 1.5, 1.58, 0.07, 0.07, kulit)
    _bola("kepala", x, y, 1.71, 0.15, kulit, 10, 7)
    for s in (-1, 1):
        _bola(f"mata_{s}", x + s * 0.05, y - 0.142, 1.72, 0.016, hitam, 6, 4)
    _silinder("topi", x, y, 1.8, 1.9, 0.16, 0.17, celana, 10)
    _kotak("lidah_topi", x - 0.11, x + 0.11, y - 0.24, y - 0.1, 1.8, 1.83, hitam)


def _huruf_atap():
    _kotak("rel_huruf", -5.8, 5.8, -1.35, -0.95, 6.2, 6.4, _bahan("2c2829"))
    huruf = _teks("huruf_STASIUN", "STASIUN", 0, -1.15, 6.4, 2.2,
                  _bahan("ffe9bd", emisi=1.35), tebal=0.16,
                  lebar_maks=11.0, dasar="BOTTOM_BASELINE")
    bpy.context.view_layer.update()
    huruf.data.offset = 0.015


def _papan_petunjuk():
    """Di pagar pembatas depan, dekat tengah agar tidak terpotong frame."""
    cx, y = -3.9, -6.5
    besi = _bahan("232329", 0.45)
    for i in range(7):
        x = -6.6 + i * 0.9
        _silinder(f"pagar_depan_tiang{i}", x, y, 0, 1.05, 0.04, 0.04, besi)
    for i, z in enumerate((0.55, 1.0)):
        _kotak(f"pagar_depan_rel{i}", -6.6, -1.2, y - 0.025, y + 0.025, z, z + 0.05, besi)
    _kotak("papan", cx - 2.3, cx + 2.3, y - 0.14, y - 0.04, 0.82, 1.82,
           _bahan("181b24", 0.6), outline=0.025)
    for s in (-1, 1):
        _kotak(f"papan_kaki{s}", cx + s * 1.9 - 0.05, cx + s * 1.9 + 0.05,
               y - 0.12, y - 0.06, 0, 0.82, besi)
    putih = _bahan("f1ead8", emisi=0.95)
    ax, az = cx - 1.82, 1.32
    _poligon_xz("panah", [(ax - 0.3, az), (ax, az - 0.24), (ax, az - 0.09),
                          (ax + 0.3, az - 0.09), (ax + 0.3, az + 0.09),
                          (ax, az + 0.09), (ax, az + 0.24)], y - 0.15, putih)
    _teks("papan_teks", "PINTU TIMUR / PERON", cx + 0.4, y - 0.16, az, 0.34,
          putih, tebal=0.004, lebar_maks=3.5)


def _pagar_antrean():
    besi, pita = _bahan("8b8c90", 0.35), _bahan("8c3a32")
    ys = (-2.3, -3.7, -5.1, -6.5)
    for i, x in enumerate((-0.2, 2.3, 4.8)):
        for j, y in enumerate(ys):
            _silinder(f"antre_kaki{i}_{j}", x, y, 0, 0.05, 0.2, 0.18, besi, 10)
            _silinder(f"antre_tiang{i}_{j}", x, y, 0.05, 1.0, 0.035, 0.035, besi)
            _bola(f"antre_tutup{i}_{j}", x, y, 1.02, 0.055, besi, 8, 4)
        _kotak(f"antre_pita{i}", x - 0.012, x + 0.012, ys[-1], ys[0], 0.86, 0.94, pita)


def _bangku(nama, x, y):
    kayu, besi = _bahan("66452f", 0.65, skala=6), _bahan("222227", 0.45)
    for s in (-1, 1):
        cx = x + s * 0.85
        _kotak(f"{nama}_kakiD{s}", cx - 0.04, cx + 0.04, y - 0.24, y - 0.16, 0, 0.46, besi)
        _kotak(f"{nama}_kakiB{s}", cx - 0.04, cx + 0.04, y + 0.18, y + 0.26, 0, 0.95, besi)
    for k in range(3):
        a = y - 0.27 + k * 0.17
        _kotak(f"{nama}_dudukan{k}", x - 1.0, x + 1.0, a, a + 0.14, 0.45, 0.5, kayu)
    for k in range(2):
        z = 0.62 + k * 0.18
        _kotak(f"{nama}_sandaran{k}", x - 1.0, x + 1.0, y + 0.14, y + 0.19, z, z + 0.13, kayu)


def _pot(nama, x, y, s=1.0):
    _silinder(nama + "_pot", x, y, 0, 0.55 * s, 0.24 * s, 0.34 * s, _bahan("7a4a37"), 10)
    _silinder(nama + "_tanah", x, y, 0.55 * s, 0.57 * s, 0.3 * s, 0.3 * s,
              _bahan("2b201a"), 10)
    _silinder(nama + "_batang", x, y, 0.56 * s, 0.9 * s, 0.035 * s, 0.025 * s,
              _bahan("43352a"))
    for k, (dx, dy, dz, r) in enumerate([(0, 0, 1.05, 0.32), (-0.2, 0.05, 0.85, 0.24),
                                         (0.22, -0.04, 0.88, 0.23), (0.05, 0, 1.33, 0.2)]):
        _bola(f"{nama}_daun{k}", x + dx * s, y + dy * s, dz * s, r * s,
              _bahan("354a32" if k % 2 else "42573a", skala=9, variasi=0.35), 8, 5)


def _tiang_lampu(nama, x, y):
    besi = _bahan("26262c", 0.45)
    _silinder(nama + "_dasar", x, y, 0, 0.25, 0.2, 0.14, besi, 10)
    _silinder(nama + "_tiang", x, y, 0.25, 3.5, 0.065, 0.05, besi)
    _silinder(nama + "_leher", x, y, 3.5, 3.56, 0.12, 0.17, besi)
    _silinder(nama + "_kaca", x, y, 3.56, 3.9, 0.16, 0.21, _bahan("ffc478", emisi=3.0))
    _silinder(nama + "_tudung", x, y, 3.9, 4.08, 0.3, 0.05, besi, 10)
    # titik cahaya sedikit di depan lentera agar tidak terkurung geometri
    _lampu(nama + "_cahaya", "POINT", (x, y - 0.34, 3.7), 55, (1.0, 0.62, 0.3))


def _papan_jadwal(x=6.4, y=-6.0):
    besi = _bahan("25252b", 0.45)
    for s in (-1, 1):
        _kotak(f"jadwal_kaki{s}", x + s * 0.6 - 0.04, x + s * 0.6 + 0.04,
               y - 0.03, y + 0.05, 0, 0.9, besi)
    _kotak("jadwal_panel", x - 0.85, x + 0.85, y - 0.06, y + 0.06, 0.85, 2.05,
           _bahan("151a22", 0.55), outline=0.02)
    kuning = _bahan("ffc766", emisi=1.1)
    for i, (isi, uk) in enumerate([("JADWAL KERETA", 0.18), ("05.12   BOGOR", 0.15),
                                   ("05.27   BEKASI", 0.15), ("05.40   CIKARANG", 0.15)]):
        _teks(f"jadwal_teks{i}", isi, x, y - 0.075, 1.84 - i * 0.25, uk, kuning,
              tebal=0.003, lebar_maks=1.5)


def _genangan():
    air = _bahan("23252c", 0.04, variasi=0.0, spek=0.9)
    pantul = [_bahan("a87845", 0.05, emisi=0.3), _bahan("8d8a8c", 0.05, emisi=0.22)]
    daftar = [(-2.4, -9.2, 1.5, 0.8), (3.4, -10.5, 1.9, 0.9), (-7.4, -9.4, 1.1, 0.7),
              (7.2, -8.8, 1.3, 0.75), (0.9, -4.6, 0.7, 0.55), (-5.6, -3.4, 1.0, 0.6),
              (0.2, -14.0, 2.2, 1.1), (-6.0, -13.5, 1.2, 0.8)]
    for k, (x, y, rx, ry) in enumerate(daftar):
        z = 0.006 + k * 0.0001
        n = 18
        v = []
        for i in range(n):
            a = 2 * math.pi * i / n
            r = random.uniform(0.75, 1.1)
            v.append((x + rx * r * math.cos(a), y + ry * r * math.sin(a), z))
        _mesh(f"genangan{k}", v, [tuple(range(n))], air)
        # goresan pantulan cahaya, tetap terlihat tanpa ray tracing
        for j in range(3):
            px = x + random.uniform(-0.45, 0.45) * rx
            lw = random.uniform(0.025, 0.06)
            p = random.uniform(0.3, 0.6) * ry
            _mesh(f"pantul{k}_{j}", [(px, y - p, z + 0.001), (px + lw, y, z + 0.001),
                                     (px, y + p, z + 0.001), (px - lw, y, z + 0.001)],
                  [(0, 1, 2, 3)], pantul[(k + j) % 2])


def _sampah():
    warna = ["b9b3a4", "a89f8a", "9b6a5a", "6f7f8c", "b7a15f"]
    for k in range(34):
        x = random.uniform(-9.0, 9.0)
        y = random.uniform(-13.0, -2.2)
        a = random.uniform(0, math.pi)
        p, l = random.uniform(0.07, 0.16), random.uniform(0.05, 0.1)
        ca, sa = math.cos(a), math.sin(a)
        v = []
        for i, (u, w) in enumerate([(-p, -l), (p, -l), (p, l), (-p, l)]):
            z = 0.008 if i != 2 else 0.008 + random.uniform(0.01, 0.04)
            v.append((x + u * ca - w * sa, y + u * sa + w * ca, z))
        _mesh(f"sampah{k}", v, [(0, 1, 2), (0, 2, 3)], _bahan(warna[k % len(warna)]))


def _pelataran():
    _pagar_antrean()
    for i, (x, y) in enumerate([(-8.0, -3.6), (8.0, -3.6), (-7.8, -10.6), (7.6, -10.8)]):
        _bangku(f"bangku{i}", x, y)
    for i, (x, y, s) in enumerate([(-4.4, -1.9, 1.0), (4.4, -1.6, 1.0), (-9.4, -2.2, 1.2),
                                   (9.4, -2.2, 1.2), (-7.6, -6.4, 0.9), (8.6, -6.2, 0.9),
                                   (-9.8, -10.2, 1.1), (9.8, -10.0, 1.1)]):
        _pot(f"tanaman{i}", x, y, s)
    for i, (x, y) in enumerate([(-8.8, -8.0), (8.8, -8.0), (-6.8, -12.2), (6.8, -12.2)]):
        _tiang_lampu(f"tiang{i}", x, y)
    _papan_jadwal()
    _genangan()
    _sampah()


# ----------------------------------------------------------------- API
def _bersihkan():
    col = bpy.data.collections.get(KOLEKSI)
    if col:
        for obj in list(col.objects):
            if obj.name.startswith(AWALAN):
                bpy.data.objects.remove(obj, do_unlink=True)
    for blok in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.materials):
        for d in list(blok):
            if d.name.startswith(AWALAN) and d.users == 0:
                blok.remove(d)
    if not col:
        col = bpy.data.collections.new(KOLEKSI)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    return col


def buat_stasiun_timur():
    """Bangun fasad stasiun timur saat fajar. Return {'semua': [obj, ...]}."""
    global _col
    random.seed(17)
    _semua.clear()
    _mat.clear()
    _col = _bersihkan()

    _langit()
    _tanah()
    _gedung()
    _fasad()
    _petugas()
    _huruf_atap()
    _papan_petunjuk()
    _pelataran()

    # fajar keemasan rendah dari timur (+X), agak dari depan
    _lampu("matahari_fajar", "SUN", (20, -18, 12), 1.1, (1.0, 0.66, 0.38),
           rot=(math.radians(72), 0, math.radians(48)))

    scene = bpy.context.scene
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.exposure = -0.1
    except (AttributeError, TypeError):
        pass
    try:
        scene.eevee.use_raytracing = True  # pantulan genangan di EEVEE
    except AttributeError:
        pass

    return {"semua": list(_semua)}


# ----------------------------------------------------------------- uji mandiri
if __name__ == "__main__":
    import sys

    for o in list(bpy.data.objects):
        if o.name in ("Cube", "Light", "Camera"):
            bpy.data.objects.remove(o, do_unlink=True)
    buat_stasiun_timur()

    # opsional: blender -b -P buat_stasiun_timur.py -- --render /tmp/stasiun.png
    if "--render" in sys.argv:
        sc = bpy.context.scene
        cam_data = bpy.data.cameras.new("UJI_kamera")
        cam_data.lens = 28
        cam = bpy.data.objects.new("UJI_kamera", cam_data)
        cam.location = (0, -36, 6)
        cam.rotation_euler = (math.radians(94), 0, 0)
        sc.collection.objects.link(cam)
        sc.camera = cam
        sc.render.engine = "BLENDER_EEVEE_NEXT"
        sc.render.resolution_x, sc.render.resolution_y = 1600, 900
        sc.render.filepath = sys.argv[sys.argv.index("--render") + 1]
        bpy.ops.render.render(write_still=True)
