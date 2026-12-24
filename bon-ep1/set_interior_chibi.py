# -*- coding: utf-8 -*-
"""
SET INTERIOR CHIBI: WARTEG (siang) dan RUMAH PETAK KONTRAKAN (malam)
Blender 4.5, Eevee, 720x1280, prosedural penuh tanpa file eksternal.

Jalankan:
  blender -b --python set_interior_chibi.py
  blender -b --python set_interior_chibi.py -- --set warteg --cam all --dummy
  blender -b --python set_interior_chibi.py -- --set kontrakan --anim

Opsi (setelah tanda --):
  --set   warteg | kontrakan | both        (default both)
  --cam   dialog | wide | close_a | close_b | full | kiri | kanan | laci | all   (default dialog)
  --frame nomor frame untuk gambar diam    (default 1)
  --anim  render urutan PNG frame 1-120
  --dummy tambah manekin 1,1 m untuk cek komposisi
  --out   folder hasil                     (default ./hasil_set)

Satuan meter, lantai z = 0, kamera menghadap +Y, karakter berhadapan sepanjang X.
"""
import math
import os
import sys

import bpy

FPS = 24
FRAMES = 120
CHAR_POS = {"A": (-0.42, -0.15, 0.0), "B": (0.42, -0.15, 0.0)}

_coll = None      # collection tujuan
_group = "misc"   # nama kelompok benda (jadi prefix nama objek)
_prefix = ""
_mats = {}


# ------------------------------------------------------------------ material
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def rgb(h):
    return tuple(_lin(int(h[i:i + 2], 16) / 255.0) for i in (0, 2, 4))


def mat(hexcol, rough=0.75, metal=0.0, alpha=1.0, emit=0.0, name=None):
    key = name or "M_%s_%d_%d_%d_%d" % (hexcol, rough * 100, metal * 100,
                                        alpha * 100, emit * 10)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    col = rgb(hexcol) + (1.0,)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    if emit > 0:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1.0:
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = False
    m.diffuse_color = rgb(hexcol) + (alpha,)
    _mats[key] = m
    return m


def glass():
    return mat("CFEFF5", rough=0.05, alpha=0.10, name="M_kaca")


def water():
    return mat("5CC8F2", rough=0.04, alpha=0.38, name="M_air_biru_bening")


# ------------------------------------------------------------------ objek dasar
def group(name):
    global _group
    _group = name


def _link(o, parent=None):
    _coll.objects.link(o)
    if parent is not None:
        o.parent = parent
    o["grup"] = _group
    return o


def mesh(name, verts, faces, m, parent=None, smooth=False, bevel=0.0):
    me = bpy.data.meshes.new(_prefix + name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(m)
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    o = _link(bpy.data.objects.new(_prefix + name, me), parent)
    if bevel > 0:
        md = o.modifiers.new("bevel", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    if m.name.startswith(("M_kaca", "M_air_biru_bening")):
        o.visible_shadow = False
    return o


def box(name, x0, x1, y0, y1, z0, z1, m, parent=None, bevel=0.004):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
         (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    small = min(x1 - x0, y1 - y0, z1 - z0)
    return mesh(name, v, f, m, parent, bevel=min(bevel, small * 0.25))


def lathe(name, profile, center, m, parent=None, seg=28, smooth=True,
          sx=1.0, sy=1.0):
    """profile = [(jari-jari, z), ...] diputar pada sumbu Z."""
    cx, cy, cz = center
    v, f, rings = [], [], []
    for r, z in profile:
        if r <= 1e-6:
            rings.append([len(v)])
            v.append((cx, cy, cz + z))
        else:
            rings.append(list(range(len(v), len(v) + seg)))
            for i in range(seg):
                a = 2 * math.pi * i / seg
                v.append((cx + r * sx * math.cos(a),
                          cy + r * sy * math.sin(a), cz + z))
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) > 1:
                f.append((a[0], b[j], b[i]))
            elif len(b) == 1 and len(a) > 1:
                f.append((a[i], a[j], b[0]))
            elif len(a) > 1:
                f.append((a[i], a[j], b[j], b[i]))
    o = mesh(name, v, f, m, parent, smooth=smooth)
    if smooth:
        md = o.modifiers.new("tepi_tajam", "EDGE_SPLIT")
        md.split_angle = math.radians(40)
    return o


def cyl(name, center, r, h, m, parent=None, seg=24, r2=None):
    r2 = r if r2 is None else r2
    return lathe(name, [(0, 0), (r, 0), (r2, h), (0, h)], center, m,
                 parent, seg=seg)


def ball(name, center, rx, ry, rz, m, parent=None, seg=16):
    prof = [(math.sin(math.pi * i / 10) * rx, -math.cos(math.pi * i / 10) * rz)
            for i in range(11)]
    prof[0], prof[-1] = (0, -rz), (0, rz)
    return lathe(name, prof, center, m, parent, seg=seg, sy=ry / rx)


def tube(name, pts, r, m, parent=None, seg=8):
    """Pipa mengikuti titik-titik (kawat, kabel, rangka)."""
    v, f = [], []
    n = len(pts)
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        d = [b[k] - a[k] for k in range(3)]
        ln = math.sqrt(sum(c * c for c in d)) or 1.0
        d = [c / ln for c in d]
        up = (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)
        u = (d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2],
             d[0] * up[1] - d[1] * up[0])
        lu = math.sqrt(sum(c * c for c in u))
        u = [c / lu for c in u]
        w = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2],
             d[0] * u[1] - d[1] * u[0])
        for s in range(seg):
            t = 2 * math.pi * s / seg
            v.append(tuple(p[k] + r * (math.cos(t) * u[k] + math.sin(t) * w[k])
                           for k in range(3)))
    for i in range(n - 1):
        for s in range(seg):
            a, b = i * seg + s, i * seg + (s + 1) % seg
            f.append((a, b, b + seg, a + seg))
    f.append(tuple(range(seg))[::-1])
    f.append(tuple(range((n - 1) * seg, n * seg)))
    return mesh(name, v, f, m, parent, smooth=True)


def ring_xz(name, center, radius, r, m, parent=None, seg=32):
    cx, cy, cz = center
    pts = [(cx + radius * math.cos(2 * math.pi * i / seg), cy,
            cz + radius * math.sin(2 * math.pi * i / seg))
           for i in range(seg + 1)]
    return tube(name, pts, r, m, parent, seg=6)


def empty(name, loc, parent=None):
    e = bpy.data.objects.new(_prefix + name, None)
    e.location = loc
    e.empty_display_size = 0.08
    return _link(e, parent)


def text(name, body, loc, size, m, flat=False, parent=None, maxw=None):
    """Tulisan memakai font bawaan Blender. flat=True: rebah menghadap atas."""
    cu = bpy.data.curves.new(_prefix + name, "FONT")
    cu.body = body
    cu.size = size
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.extrude = 0.001
    cu.materials.append(m)
    o = bpy.data.objects.new(_prefix + name, cu)
    _link(o, parent)
    if maxw:  # ukur lebar huruf asli, skala turun sampai muat + margin
        bpy.context.view_layer.update()
        if o.dimensions.x > maxw:
            cu.size *= maxw / o.dimensions.x
    o.location = loc
    o.rotation_euler = (0, 0, 0) if flat else (math.radians(90), 0, 0)
    return o


# ------------------------------------------------------------------ arsitektur
def wall_back(y, x0, x1, z1, holes, m, th=0.10, name="dinding_belakang"):
    """Dinding belakang dengan lubang [(hx0,hx1,hz0,hz1)] (tidak tumpang tindih di X)."""
    cur, n = x0, 0
    for hx0, hx1, hz0, hz1 in sorted(holes):
        box("%s_%d" % (name, n), cur, hx0, y, y + th, 0, z1, m, bevel=0)
        if hz0 > 0:
            box("%s_%d_bawah" % (name, n), hx0, hx1, y, y + th, 0, hz0, m, bevel=0)
        box("%s_%d_atas" % (name, n), hx0, hx1, y, y + th, hz1, z1, m, bevel=0)
        cur, n = hx1, n + 1
    box("%s_%d" % (name, n), cur, x1, y, y + th, 0, z1, m, bevel=0)


def window(x0, x1, z0, z1, y, frame):
    t = 0.045
    box("kusen_bawah", x0, x1, y - 0.03, y + 0.10, z0, z0 + t, frame)
    box("kusen_atas", x0, x1, y - 0.03, y + 0.10, z1 - t, z1, frame)
    box("kusen_kiri", x0, x0 + t, y - 0.03, y + 0.10, z0 + t, z1 - t, frame)
    box("kusen_kanan", x1 - t, x1, y - 0.03, y + 0.10, z0 + t, z1 - t, frame)
    xm = (x0 + x1) / 2
    box("palang_tegak", xm - 0.015, xm + 0.015, y + 0.02, y + 0.05,
        z0 + t, z1 - t, frame)
    box("kaca_jendela", x0 + t, x1 - t, y + 0.052, y + 0.058,
        z0 + t, z1 - t, glass(), bevel=0)


def door_right(x, y0, y1, h, frame, leaf):
    """Pintu pada dinding kanan (permukaan dalam di x)."""
    t = 0.055
    box("kusen_pintu_depan", x - 0.04, x, y0, y0 + t, 0, h, frame)
    box("kusen_pintu_blkg", x - 0.04, x, y1 - t, y1, 0, h, frame)
    box("kusen_pintu_atas", x - 0.04, x, y0 + t, y1 - t, h - t, h, frame)
    box("daun_pintu", x - 0.025, x, y0 + t, y1 - t, 0, h - t, leaf)
    for i, (za, zb) in enumerate(((0.14, 0.62), (0.76, h - 0.20))):
        box("panel_pintu_%d" % i, x - 0.032, x - 0.025, y0 + 0.14, y1 - 0.14,
            za, zb, frame)
    box("tangkai_gagang", x - 0.06, x - 0.025, y0 + 0.095, y0 + 0.115,
        0.68, 0.70, mat("D9B45B", 0.3, 0.8))
    ball("gagang_pintu", (x - 0.072, y0 + 0.105, 0.69), 0.02, 0.02, 0.02,
         mat("D9B45B", 0.3, 0.8))


def tiled_floor(x0, x1, y0, y1, c1, c2, size):
    group("ARSITEKTUR")
    box("lantai", x0, x1, y0, y1, -0.10, -0.004, mat(c2, 0.8), bevel=0)
    nx, ny = int(math.ceil((x1 - x0) / size)), int(math.ceil((y1 - y0) / size))
    for i in range(nx):
        for j in range(ny):
            xa, ya = x0 + i * size, y0 + j * size
            box("ubin_%d_%d" % (i, j), xa + 0.006, min(xa + size, x1) - 0.006,
                ya + 0.006, min(ya + size, y1) - 0.006, -0.004, 0.0,
                mat(c1 if (i + j) % 2 else c2, 0.55), bevel=0)


def hanging_lamp(name, x, y, beam_z, z, shade_hex, energy, bare=False):
    group(name)
    tube(name + "_kabel", [(x, y, beam_z), (x, y, z + 0.09)], 0.006, mat("222222"))
    cyl(name + "_fitting", (x, y, z + 0.04), 0.028, 0.06, mat("2B2B2B"))
    if bare:
        ball(name + "_bohlam", (x, y, z - 0.008), 0.05, 0.05, 0.055,
             mat("FFD58A", 0.3, emit=6.0))
    else:
        lathe(name + "_kap", [(0.03, 0.10), (0.21, -0.035), (0.20, -0.04),
                              (0.028, 0.085)], (x, y, z),
              mat(shade_hex, 0.45))
        ball(name + "_bohlam", (x, y, z - 0.006), 0.05, 0.05, 0.048,
             mat("FFF0C4", 0.3, emit=4.0))
    light(name + "_cahaya", "POINT", (x, y, z - 0.11), energy, "FFC47A", 0.08)


def light(name, kind, loc, energy, hexcol, radius=0.1, target=None, size=1.0):
    l = bpy.data.lights.new(_prefix + name, kind)
    l.energy = energy
    l.color = rgb(hexcol)
    if kind == "POINT":
        l.shadow_soft_size = radius
    if kind == "AREA":
        l.size = size
    o = bpy.data.objects.new(_prefix + name, l)
    o.location = loc
    if target:
        o.rotation_euler = look(loc, target)
    return _link(o)


def look(a, b):
    dx, dy, dz = (b[i] - a[i] for i in range(3))
    d = math.sqrt(dx * dx + dy * dy + dz * dz)
    return (math.acos(-dz / d), 0.0, math.atan2(dy, dx) - math.pi / 2)


# ------------------------------------------------------------------ animasi
def spin(obj, step_deg):
    for f in range(1, FRAMES + 1):
        obj.rotation_euler = (0, math.radians(step_deg * (f - 1)), 0)
        obj.keyframe_insert("rotation_euler", frame=f)


def fan_head(prefix, c, radius, color):
    """Baling-baling + jaring, menghadap -Y. c = pusat baling-baling."""
    cx, cy, cz = c
    wire = mat("C9CDD2", 0.35, 0.7)
    for k, dy in enumerate((-0.045, 0.045)):
        ring_xz("%s_jaring_luar_%d" % (prefix, k), (cx, cy + dy, cz), radius, 0.006, wire)
        ring_xz("%s_jaring_tengah_%d" % (prefix, k), (cx, cy + dy, cz), radius * 0.55, 0.004, wire)
        for i in range(8):
            a = math.pi * i / 4 + 0.2
            tube("%s_jari_%d_%d" % (prefix, k, i),
                 [(cx, cy + dy, cz), (cx + radius * math.cos(a), cy + dy,
                                      cz + radius * math.sin(a))], 0.003, wire)
    for i in range(4):
        a = math.pi * i / 2 + 0.6
        px, pz = cx + radius * math.cos(a), cz + radius * math.sin(a)
        tube("%s_pengikat_%d" % (prefix, i),
             [(px, cy - 0.045, pz), (px, cy + 0.045, pz)], 0.004, wire)
    piv = empty(prefix + "_ROTOR", (cx, cy, cz))
    for i in range(3):
        a0 = 2 * math.pi * i / 3
        pts = []
        for rr, da in ((0.1, -0.25), (0.55, -0.5), (0.86, -0.25), (0.86, 0.35),
                       (0.55, 0.55), (0.1, 0.3)):
            r = radius * rr
            pts.append((r * math.cos(a0 + da), 0.012 * da, r * math.sin(a0 + da)))
        n = len(pts)
        v = pts + [(x, y + 0.006, z) for x, y, z in pts]
        f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
        f += [(j, j + n, (j + 1) % n + n, (j + 1) % n) for j in range(n)]
        mesh("%s_bilah_%d" % (prefix, i), v, f, mat(color, 0.4), piv)
    ball(prefix + "_hub", (0, 0, 0), 0.035, 0.028, 0.035, mat("E8E8E8", 0.3), piv)
    ball(prefix + "_tutup", (cx, cy - 0.052, cz), 0.028, 0.012, 0.028, mat(color, 0.3))
    tube(prefix + "_as", [(cx, cy, cz), (cx, cy + 0.09, cz)], 0.012, wire)
    ball(prefix + "_motor", (cx, cy + 0.11, cz), 0.055, 0.06, 0.055, mat(color, 0.35))
    spin(piv, 47)


# ------------------------------------------------------------------ perabot
def legs(prefix, x0, x1, y0, y1, z0, z1, m, t=0.045):
    for i, (x, y) in enumerate(((x0, y0), (x1 - t, y0), (x0, y1 - t), (x1 - t, y1 - t))):
        box("%s_kaki_%d" % (prefix, i), x, x + t, y, y + t, z0, z1, m)


def plate(name, x, y, z):
    lathe(name, [(0, 0), (0.06, 0), (0.092, 0.014), (0.088, 0.018),
                 (0.058, 0.007), (0, 0.007)], (x, y, z), mat("F4F4EE", 0.3))


def glass_tea(name, x, y, z):
    cyl(name + "_teh", (x, y, z + 0.004), 0.026, 0.058, mat("B5651D", 0.15, alpha=0.85))
    lathe(name + "_gelas", [(0, 0), (0.028, 0), (0.033, 0.09), (0.030, 0.09),
                            (0.027, 0.004), (0, 0.004)], (x, y, z), glass())


def bowl(name, x, y, z, r, color):
    lathe(name, [(0, 0), (r * 0.72, 0), (r, 0.055), (r * 0.92, 0.055),
                 (r * 0.68, 0.012), (0, 0.012)], (x, y, z), mat(color, 0.35))
    return z + 0.012


def fried_chicken(name, x, y, z):
    c, b = mat("C9791F", 0.6), mat("F2E6CC", 0.5)
    ball(name + "_daging", (x - 0.012, y, z + 0.028), 0.038, 0.03, 0.028, c)
    tube(name + "_leher", [(x + 0.012, y, z + 0.028), (x + 0.048, y, z + 0.034)], 0.012, c)
    tube(name + "_tulang", [(x + 0.045, y, z + 0.033), (x + 0.07, y, z + 0.037)], 0.006, b)
    ball(name + "_sendi", (x + 0.072, y, z + 0.037), 0.01, 0.012, 0.01, b)


# ================================================================== WARTEG
def build_warteg():
    W, BACK, FRONT, H = 1.75, 1.80, -2.90, 3.0
    wood, dark = mat("B9783E", 0.6), mat("6B4023", 0.6)
    teal, cream = mat("1D6E78", 0.6), mat("E9DFC4", 0.9)
    steel = mat("C8CDD1", 0.3, 0.85)

    tiled_floor(-W, W, FRONT, BACK, "C98E58", "B87C49", 0.35)
    win = (-1.28, -0.58, 0.98, 1.60)
    wall_back(BACK, -W, W, H, [win], cream)
    box("dinding_kiri", -W - 0.1, -W, FRONT, BACK + 0.1, -0.10, H, cream, bevel=0)
    box("dinding_kanan", W, W + 0.1, FRONT, BACK + 0.1, -0.10, H, cream, bevel=0)
    for n, a, b in (("kiri", -W, win[0]), ("tengah", win[0], win[1]), ("kanan", win[1], W)):
        top = win[2] if n == "tengah" else 1.0
        box("lis_hijau_" + n, a, b, BACK - 0.012, BACK, 0, top, teal, bevel=0)
    box("balok_plafon", -W, W, 0.55, 0.67, 2.82, 2.92, dark)

    group("JENDELA_GANG")
    window(win[0], win[1], win[2], win[3], BACK, dark)
    group("GANG")
    box("gang_tanah", -1.6, -0.2, BACK + 0.10, BACK + 0.9, -0.10, 0, mat("7D7770"))
    box("gang_tembok", -1.6, -0.2, BACK + 0.8, BACK + 0.9, 0, 2.0, mat("9FC4CF", 0.9))
    box("gang_jendela_tetangga", -1.05, -0.75, BACK + 0.785, BACK + 0.8, 1.1, 1.45, mat("3D5963"))

    group("PINTU_MASUK")
    door_right(W, 0.55, 1.30, 1.65, dark, mat("2B8A8F", 0.55))

    # ---- etalase di belakang, jauh dari posisi karakter
    group("ETALASE")
    x0, x1, y0, y1 = -1.25, 0.30, 0.98, 1.42
    legs("etalase", x0, x1, y0, y1, 0, 0.08, dark, 0.06)
    box("etalase_badan", x0, x1, y0, y1, 0.08, 0.44, teal, bevel=0.01)
    box("etalase_meja", x0 - 0.03, x1 + 0.03, y0 - 0.03, y1, 0.44, 0.48, wood, bevel=0.008)
    for i in range(3):
        xa = x0 + 0.06 + i * 0.50
        box("etalase_panel_%d" % i, xa, xa + 0.43, y0 - 0.008, y0, 0.14, 0.38, mat("E8B84B"))
    z0, zs, z1 = 0.48, 0.66, 0.86
    for i, x in enumerate((x0, (x0 + x1) / 2 - 0.009, x1 - 0.018)):
        for j, y in enumerate((y0, y1 - 0.018)):
            box("etalase_tiang_%d_%d" % (i, j), x, x + 0.018, y, y + 0.018, z0, z1, steel)
    for j, y in enumerate((y0, y1 - 0.018)):
        box("etalase_rel_%d" % j, x0, x1, y, y + 0.018, z1, z1 + 0.018, steel)
    box("etalase_kaca_depan", x0 + 0.018, x1 - 0.018, y0 + 0.006, y0 + 0.010, z0, z1, glass(), bevel=0)
    box("etalase_kaca_kiri", x0 + 0.006, x0 + 0.010, y0 + 0.018, y1 - 0.018, z0, z1, glass(), bevel=0)
    box("etalase_kaca_kanan", x1 - 0.010, x1 - 0.006, y0 + 0.018, y1 - 0.018, z0, z1, glass(), bevel=0)
    box("etalase_kaca_atas", x0, x1, y0 + 0.018, y1 - 0.018, z1 + 0.004, z1 + 0.010, glass(), bevel=0)
    box("etalase_rak_tengah", x0 + 0.012, x1 - 0.012, y0 + 0.19, y1 - 0.012, zs - 0.012, zs,
        mat("DDE3E6", 0.3, 0.5))

    # rak atas (terlihat jelas): ayam goreng, telur balado, tempe
    yu = y0 + 0.309
    zi = bowl("lauk_baskom_ayam", -1.02, yu, zs, 0.115, "E7EAEC")
    for i, (dx, dy) in enumerate(((-0.04, -0.045), (-0.03, 0.04), (0.02, 0.0))):
        fried_chicken("lauk_ayam_goreng_%d" % i, -1.03 + dx, yu + dy, zi + (0.03 if i == 2 else 0))
    zi = bowl("lauk_baskom_telur", -0.60, yu, zs, 0.11, "E7EAEC")
    lathe("lauk_sambal_balado", [(0, 0), (0.072, 0), (0.05, 0.014), (0, 0.018)],
          (-0.60, yu, zi), mat("B7231A", 0.35))
    for i, (dx, dy) in enumerate(((-0.05, -0.02), (0.045, -0.035), (0.01, 0.05))):
        ball("lauk_telur_balado_%d" % i, (-0.60 + dx * 0.8, yu + dy * 0.8, zi + 0.050),
             0.033, 0.033, 0.040, mat("D9481F", 0.35))
    zi = bowl("lauk_baskom_tempe", -0.18, yu, zs, 0.115, "E7EAEC")
    for i, (dx, dz) in enumerate(((-0.05, 0), (0.04, 0), (-0.005, 0.028))):
        box("lauk_tempe_%d" % i, -0.18 + dx - 0.035, -0.18 + dx + 0.035,
            yu - 0.05, yu + 0.05, zi + dz, zi + dz + 0.028, mat("B8862F", 0.8), bevel=0.008)
    # bawah: tiga baskom sayur
    for k, (x, soup, veg) in enumerate(((-0.98, "E8C766", "4E9A3A"), (-0.48, "C9D98A", "2F7D32"),
                                        (0.02, "D98B3A", "E3631F"))):
        zi = bowl("sayur_baskom_%d" % k, x, y0 + 0.11, z0, 0.09, "B9C4CC")
        cyl("sayur_kuah_%d" % k, (x, y0 + 0.11, zi), 0.059, 0.018, mat(soup, 0.15, alpha=0.8))
        for i in range(7):
            a = 2.4 * i
            r = 0.012 + 0.005 * i
            ball("sayur_isi_%d_%d" % (k, i), (x + r * math.cos(a), y0 + 0.11 + r * math.sin(a), zi + 0.024),
                 0.017, 0.013, 0.009, mat(veg if i % 3 else "F08A24", 0.5))

    group("MEJA_KASIR")
    kx0, kx1, ky0, ky1, kz = 0.52, 1.22, 1.02, 1.46, 0.52
    box("kasir_badan", kx0 + 0.03, kx1 - 0.03, ky0 + 0.03, ky1 - 0.02, 0, kz - 0.04, wood, bevel=0.01)
    box("kasir_daun_meja", kx0, kx1, ky0, ky1, kz - 0.04, kz, dark, bevel=0.008)
    bx, by = 0.80, 1.20
    box("buku_bon_sampul", bx - 0.17, bx + 0.17, by - 0.11, by + 0.11, kz, kz + 0.008, mat("2F5FA8"))
    for s, n in ((-1, "kiri"), (1, "kanan")):
        a, b = sorted((bx + s * 0.004, bx + s * 0.158))
        box("buku_bon_halaman_" + n, a, b, by - 0.10, by + 0.10, kz + 0.008, kz + 0.018, mat("FBF8EC", 0.9))
        for i in range(5):
            yy = by - 0.07 + i * 0.028
            box("buku_bon_garis_%s_%d" % (n, i), a + 0.015, b - 0.015, yy, yy + 0.004,
                kz + 0.018, kz + 0.019, mat("6A7A99"), bevel=0)
    text("buku_bon_judul", "BON", (bx - 0.08, by + 0.078, kz + 0.0195), 0.03, mat("B3261E"), flat=True)
    tube("pulpen", [(1.02, 1.10, kz + 0.008), (1.12, 1.24, kz + 0.008)], 0.008, mat("1E3A8A", 0.3))
    tube("pulpen_ujung", [(1.12, 1.24, kz + 0.008), (1.129, 1.2526, kz + 0.008)], 0.004, steel)

    group("RAK_PIRING")
    sx0, sx1 = 0.50, 1.28
    for i, z in enumerate((1.08, 1.40)):
        box("rak_papan_%d" % i, sx0, sx1, BACK - 0.20, BACK, z, z + 0.028, wood)
        for k, x in enumerate((sx0 + 0.05, sx1 - 0.08)):
            box("rak_siku_%d_%d" % (i, k), x, x + 0.028, BACK - 0.14, BACK, z - 0.07, z, dark)
    for i in range(3):
        x = 0.66 + i * 0.23
        for j in range(4):
            plate("rak_piring_%d_%d" % (i, j), x, BACK - 0.11, 1.108 + j * 0.018)
    for i in range(5):
        glass_tea("rak_gelas_%d" % i, 0.60 + i * 0.145, BACK - 0.11, 1.428)

    group("MENU_DINDING")
    box("menu_papan", -0.42, 0.34, BACK - 0.03, BACK, 1.06, 1.78, mat("17474B", 0.8))
    text("menu_judul", "WARTEG BAHARI", (-0.04, BACK - 0.032, 1.68), 0.075, mat("F6C945"))
    for i, t in enumerate(("Nasi + Ayam   15rb", "Nasi + Telur  10rb", "Orek Tempe     3rb",
                           "Sayur Asem     4rb", "Es Teh         3rb")):
        text("menu_baris_%d" % i, t, (-0.04, BACK - 0.032, 1.54 - i * 0.095), 0.062, mat("F4F1E6"))

    group("JAM_DINDING")
    jx, jz = 0.02, 2.08
    jy = BACK - 0.03
    ring_xz("jam_bingkai", (jx, jy + 0.012, jz), 0.15, 0.018, dark)
    tube("jam_muka", [(jx, BACK, jz), (jx, jy, jz)], 0.148, mat("FBFAF4", 0.6), seg=36)
    for i in range(12):
        a = math.pi * i / 6
        ball("jam_titik_%d" % i, (jx + 0.115 * math.sin(a), jy - 0.003, jz + 0.115 * math.cos(a)),
             0.007, 0.004, 0.007, mat("222222"))
    tube("jam_jarum_pendek", [(jx, jy - 0.006, jz), (jx - 0.055, jy - 0.006, jz + 0.033)], 0.007, mat("222222"))
    tube("jam_jarum_panjang", [(jx, jy - 0.012, jz), (jx + 0.085, jy - 0.012, jz + 0.05)], 0.005, mat("222222"))
    ball("jam_pusat", (jx, jy - 0.012, jz), 0.012, 0.01, 0.012, mat("C0392B"))

    group("KIPAS_DINDING")
    fx, fz = -0.92, 1.98
    box("kipas_dudukan", fx - 0.06, fx + 0.06, BACK - 0.03, BACK, fz - 0.13, fz + 0.03, mat("E3E6E8"))
    tube("kipas_lengan", [(fx, BACK - 0.02, fz - 0.07), (fx, 1.65, fz - 0.07), (fx, 1.65, fz)],
         0.018, mat("E3E6E8"))
    fan_head("kipas_dinding", (fx, 1.54, fz), 0.21, "2E86C1")

    group("MEJA_MAKAN")
    tx0, tx1, ty0, ty1, tz = -1.68, -1.20, -0.50, 0.66, 0.50
    box("meja_makan_daun", tx0, tx1, ty0, ty1, tz - 0.045, tz, wood, bevel=0.01)
    legs("meja_makan", tx0 + 0.04, tx1 - 0.04, ty0 + 0.04, ty1 - 0.04, 0, tz - 0.045, dark)
    for i, y in enumerate((-0.22, 0.30)):
        plate("meja_piring_%d" % i, -1.42, y, tz)
        ball("meja_nasi_%d" % i, (-1.43, y, tz + 0.031), 0.042, 0.042, 0.024, mat("FFFDF5", 0.9))
        ball("meja_lauk_%d" % i, (-1.37, y, tz + 0.020), 0.020, 0.024, 0.013, mat("8A4B22", 0.7))
        glass_tea("meja_teh_%d" % i, -1.29, y + 0.15, tz)
    lathe("meja_kendi", [(0, 0), (0.05, 0), (0.085, 0.06), (0.06, 0.13), (0.028, 0.15),
                         (0.032, 0.18), (0, 0.18)], (-1.52, 0.04, tz), mat("1F7A86", 0.3))
    group("BANGKU")
    box("bangku_dudukan", -1.12, -0.90, -0.52, 0.68, 0.255, 0.30, wood, bevel=0.01)
    for i, y in enumerate((-0.45, 0.56)):
        box("bangku_kaki_%d" % i, -1.10, -0.92, y, y + 0.055, 0, 0.255, dark)
    box("bangku_palang", -1.03, -0.99, -0.395, 0.56, 0.09, 0.13, dark)

    group("DISPENSER")
    gx, gy = 1.47, 0.18
    box("dispenser_badan", gx - 0.15, gx + 0.15, gy - 0.15, gy + 0.15, 0, 0.55,
        mat("EEF0F2", 0.35), bevel=0.02)
    box("dispenser_ceruk", gx - 0.10, gx + 0.10, gy - 0.156, gy - 0.15, 0.25, 0.45, mat("55606A"))
    for i, (dx, c) in enumerate(((-0.045, "2D7FD3"), (0.045, "D9362F"))):
        box("dispenser_kran_%d" % i, gx + dx - 0.018, gx + dx + 0.018, gy - 0.19, gy - 0.156,
            0.40, 0.43, mat(c, 0.3))
    box("dispenser_tatakan", gx - 0.10, gx + 0.10, gy - 0.21, gy - 0.156, 0.25, 0.265, mat("8D969E"))
    cyl("dispenser_corong", (gx, gy, 0.55), 0.075, 0.025, mat("BFC5CA"))
    group("GALON")
    lathe("galon_air", [(0, 0.012), (0.028, 0.012), (0.032, 0.04), (0.115, 0.095), (0.115, 0.27),
                        (0, 0.27)], (gx, gy, 0.575), water())
    lathe("galon_botol", [(0, 0.0), (0.035, 0.0), (0.04, 0.04), (0.125, 0.09), (0.125, 0.34),
                          (0.11, 0.37), (0, 0.37)], (gx, gy, 0.575),
          mat("8FD6F5", 0.05, alpha=0.22))
    for i, z in enumerate((0.72, 0.84)):
        lathe("galon_alur_%d" % i, [(0.124, 0), (0.132, 0.008), (0.124, 0.016)], (gx, gy, z),
              mat("9ADBF7", 0.1, alpha=0.5))

    hanging_lamp("LAMPU_GANTUNG_KIRI", -0.55, 0.61, 2.82, 2.34, "1D6E78", 22)
    hanging_lamp("LAMPU_GANTUNG_KANAN", 0.62, 0.61, 2.82, 2.34, "1D6E78", 22)

    group("LAMPU_SUASANA")
    light("matahari", "SUN", (0, -2, 4), 1.6, "FFF1DC", target=(0.6, 0.4, 0))
    light("isi_depan", "AREA", (0.3, -2.4, 1.7), 18, "FFE8CC", target=(0, 0.3, 0.8), size=1.8)
    return ("B7C9CF", 0.55)


# ============================================================== KONTRAKAN
def build_kontrakan():
    W, BACK, FRONT, H = 1.75, 1.80, -2.90, 3.0
    wall, dark = mat("BFA982", 0.95), mat("5A3620", 0.65)
    wood, steel = mat("A8662F", 0.55), mat("BFC5CA", 0.3, 0.85)
    white = mat("E6E9EE", 0.35)

    tiled_floor(-W, W, FRONT, BACK, "A9A49A", "99948B", 0.40)
    win = (-0.17, 0.47, 0.96, 1.56)
    wall_back(BACK, -W, W, H, [win], wall)
    box("dinding_kiri", -W - 0.1, -W, FRONT, BACK + 0.1, -0.10, H, wall, bevel=0)
    box("dinding_kanan", W, W + 0.1, FRONT, BACK + 0.1, -0.10, H, wall, bevel=0)
    box("balok_plafon", -W, W, 0.45, 0.55, 2.72, 2.82, dark)

    group("JENDELA")
    window(win[0], win[1], win[2], win[3], BACK, dark)
    tube("tirai_batang", [(-0.20, BACK - 0.05, 1.61), (0.50, BACK - 0.05, 1.61)], 0.01, dark)
    for k, x in enumerate((-0.17, 0.44)):
        box("tirai_pengait_%d" % k, x, x + 0.03, BACK - 0.05, BACK, 1.60, 1.62, dark)
        for i in range(3):
            xa = (-0.19 if k == 0 else 0.37) + i * 0.04
            box("tirai_%d_%d" % (k, i), xa, xa + 0.04, BACK - 0.062 + 0.006 * (i % 2),
                BACK - 0.048 + 0.006 * (i % 2), 0.92, 1.60, mat("8C3F3A", 0.95))
    group("LUAR")
    box("luar_tanah", -0.6, 0.9, BACK + 0.10, BACK + 0.8, -0.10, 0, mat("333844"))
    box("luar_langit", -0.6, 0.9, BACK + 0.7, BACK + 0.8, 0, 2.2, mat("1B2A4E", 1.0, emit=0.6))
    ball("luar_bulan", (0.30, BACK + 0.69, 1.42), 0.06, 0.01, 0.06, mat("F4F1D0", emit=2.5))

    group("PINTU")
    door_right(W, 0.55, 1.25, 1.62, dark, mat("7A4A2A", 0.6))

    group("KASUR_LIPAT")
    ky = -0.62
    for i in range(3):
        box("kasur_bagian_%d" % i, -1.70, -1.00, ky + i * 0.47, ky + i * 0.47 + 0.46,
            0, 0.10, mat("7B4F8E" if i % 2 else "6C4580", 0.95), bevel=0.03)
    box("kasur_bantal", -1.62, -1.08, 0.42, 0.68, 0.10, 0.18, mat("E8E2D2", 0.95), bevel=0.035)
    box("kasur_selimut", -1.69, -1.01, -0.56, -0.22, 0.10, 0.135, mat("2F7A78", 0.95), bevel=0.014)

    group("DAPUR")
    x0, x1, y0, y1, hz = -1.70, -0.78, 1.30, 1.78, 0.50
    for k, x in enumerate((x0, x1 - 0.04)):
        box("dapur_sisi_%d" % k, x, x + 0.04, y0 + 0.02, y1, 0, hz - 0.04, mat("1F4E55"))
    box("dapur_ambalan", x0 + 0.04, x1 - 0.04, y0 + 0.04, y1, 0.10, 0.13, mat("1F4E55"))
    box("dapur_meja", x0, x1, y0, y1, hz - 0.04, hz, mat("8E969C", 0.35), bevel=0.008)
    lathe("tabung_gas_3kg", [(0, 0), (0.07, 0), (0.07, 0.015), (0.10, 0.04), (0.10, 0.18),
                             (0.06, 0.225), (0.03, 0.23), (0.03, 0.26), (0, 0.26)],
          (-1.45, 1.52, 0.13), mat("5DB345", 0.35))
    bowl("dapur_baskom", -1.05, 1.52, 0.13, 0.11, "C94F3D")
    box("kompor_badan", -1.63, -1.13, 1.36, 1.68, hz, hz + 0.065, steel, bevel=0.012)
    for k, x in enumerate((-1.50, -1.26)):
        cyl("kompor_tungku_%d" % k, (x, 1.53, hz + 0.065), 0.07, 0.015, mat("2A2A2A", 0.5, 0.6))
        cyl("kompor_kenop_%d" % k, (x, 1.345, hz + 0.018), 0.022, 0.03, mat("222222"))
        box("kompor_tangkai_%d" % k, x - 0.006, x + 0.006, 1.345, 1.36, hz + 0.028, hz + 0.038, mat("222222"))
    pz = hz + 0.08
    lathe("panci_badan", [(0, 0), (0.085, 0), (0.095, 0.11), (0.088, 0.11), (0.08, 0.008),
                          (0, 0.008)], (-1.50, 1.53, pz), steel)
    lathe("panci_tutup", [(0.098, 0), (0.06, 0.028), (0, 0.035)], (-1.50, 1.53, pz + 0.11), steel)
    ball("panci_knop", (-1.50, 1.53, pz + 0.155), 0.017, 0.017, 0.013, mat("222222"))
    for s in (-1, 1):
        tube("panci_telinga_%d" % (s > 0), [(-1.50 + s * 0.092, 1.53, pz + 0.085),
             (-1.50 + s * 0.128, 1.53, pz + 0.085)], 0.009, mat("222222"))
    lathe("wajan", [(0, 0), (0.05, 0), (0.11, 0.05), (0.102, 0.05), (0.048, 0.008), (0, 0.008)],
          (-1.26, 1.53, pz), mat("33363A", 0.35, 0.7))
    tube("wajan_gagang", [(-1.26, 1.43, pz + 0.045), (-1.26, 1.32, pz + 0.058)], 0.012, dark)
    cyl("dapur_ember_sendok", (-0.91, 1.60, hz), 0.045, 0.10, mat("D89B2B"))
    for i, dx in enumerate((-0.02, 0.0, 0.022)):
        tube("sendok_%d" % i, [(-0.91 + dx * 0.4, 1.60, hz + 0.10), (-0.91 + dx * 1.8, 1.60, hz + 0.21)],
             0.006, wood)
        ball("sendok_kepala_%d" % i, (-0.91 + dx * 1.8, 1.60, hz + 0.225), 0.016, 0.008, 0.022, wood)

    group("RAK_BUMBU")
    box("bumbu_papan", -1.62, -0.90, BACK - 0.14, BACK, 0.98, 1.005, wood)
    for k, x in enumerate((-1.56, -0.99)):
        box("bumbu_siku_%d" % k, x, x + 0.025, BACK - 0.10, BACK, 0.91, 0.98, dark)
    for i, c in enumerate(("C0392B", "E0A100", "6E8B3D", "F1EEE4", "6B3F22")):
        x = -1.54 + i * 0.14
        cyl("bumbu_toples_%d" % i, (x, BACK - 0.07, 1.005), 0.043, 0.10, mat(c, 0.25))
        cyl("bumbu_tutup_%d" % i, (x, BACK - 0.07, 1.105), 0.036, 0.022, mat("B03A2E" if i % 2 else "2C3E50"))

    group("KULKAS")
    box("kulkas_badan", -0.72, -0.26, 1.34, 1.76, 0.03, 0.98, white, bevel=0.025)
    legs("kulkas", -0.70, -0.28, 1.36, 1.74, 0, 0.03, mat("333333"), 0.05)
    box("kulkas_pintu_atas", -0.715, -0.265, 1.325, 1.34, 0.70, 0.965, white, bevel=0.006)
    box("kulkas_pintu_bawah", -0.715, -0.265, 1.325, 1.34, 0.05, 0.685, white, bevel=0.006)
    for k, (a, b) in enumerate(((0.73, 0.86), (0.47, 0.66))):
        box("kulkas_gagang_%d" % k, -0.33, -0.305, 1.30, 1.325, a, b, steel, bevel=0.008)

    group("METERAN_TOKEN")
    mx, mz, yf = 0.72, 1.20, BACK - 0.07
    box("meteran_kotak", mx - 0.11, mx + 0.11, yf, BACK, mz - 0.15, mz + 0.15, mat("E4E1D6", 0.45), bevel=0.012)
    box("meteran_layar", mx - 0.085, mx + 0.085, yf - 0.006, yf, mz + 0.045, mz + 0.115,
        mat("8FD18A", 0.2, emit=0.8))
    text("meteran_angka", "3.21 kWh", (mx, yf - 0.008, mz + 0.08), 0.034, mat("10240F"))
    for r in range(4):
        for c in range(3):
            xa, za = mx - 0.058 + c * 0.042, mz - 0.125 + r * 0.032
            box("meteran_tombol_%d_%d" % (r, c), xa, xa + 0.030, yf - 0.008, yf, za, za + 0.022, mat("6D737A"))
    led = mat("FF1A12", 0.3, emit=8.0, name=_prefix + "M_led_token")
    ball("meteran_LED_merah", (mx + 0.075, yf - 0.004, mz + 0.02), 0.014, 0.010, 0.014, led)
    l = light("meteran_cahaya_merah", "POINT", (mx + 0.075, yf - 0.05, mz + 0.02), 0.8, "FF2015", 0.02)
    strength = led.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    for f in range(1, FRAMES + 1):
        on = ((f - 1) // 12) % 2 == 0
        strength.default_value = 8.0 if on else 0.0
        strength.keyframe_insert("default_value", frame=f)
        l.data.energy = 0.8 if on else 0.0
        l.data.keyframe_insert("energy", frame=f)
    tube("meteran_kabel", [(mx, BACK - 0.012, mz + 0.15), (mx, BACK - 0.012, 2.72),
                           (mx, BACK - 0.012, H)], 0.009, mat("2B2B2B"))

    group("FOTO_PERNIKAHAN")
    fx, fz = -0.50, 1.55
    box("foto_bingkai", fx - 0.19, fx + 0.19, BACK - 0.025, BACK, fz - 0.23, fz + 0.23, mat("C79A45", 0.35, 0.6))
    box("foto_latar", fx - 0.16, fx + 0.16, BACK - 0.028, BACK - 0.025, fz - 0.20, fz + 0.20, mat("8E2F36", 0.9))
    y = BACK - 0.032
    for s, body in ((-1, "20242C"), (1, "F5F1E8")):
        px = fx + s * 0.065
        box("foto_badan_%d" % (s > 0), px - 0.055, px + 0.055, y - 0.004, y + 0.004, fz - 0.20, fz - 0.03,
            mat(body), bevel=0.003)
        if s > 0:
            ball("foto_kerudung", (px, y + 0.001, fz + 0.035), 0.066, 0.004, 0.077, mat("FBF8F0"))
        ball("foto_wajah_%d" % (s > 0), (px, y - 0.005, fz + 0.025), 0.045, 0.006, 0.052, mat("C68E68"))
        for e in (-1, 1):
            ball("foto_mata_%d_%d" % (s > 0, e > 0), (px + e * 0.016, y - 0.011, fz + 0.032),
                 0.006, 0.002, 0.007, mat("1A1A1A"))
    box("foto_peci", fx - 0.11, fx - 0.02, y - 0.012, y, fz + 0.064, fz + 0.108, mat("111111"), bevel=0.008)

    # ---- meja berlaci (rongga terbuka, laci tidak menembus rangka)
    group("MEJA_LACI")
    tx0, tx1, ty0, ty1, th = 0.80, 1.36, 0.02, 0.42, 0.50
    box("meja_laci_daun", tx0 - 0.02, tx1 + 0.02, ty0 - 0.02, ty1 + 0.02, th - 0.035, th, wood, bevel=0.008)
    legs("meja_laci", tx0, tx1, ty0, ty1, 0, th - 0.035, dark, 0.04)
    for k, x in enumerate((tx0 + 0.008, tx1 - 0.028)):
        box("meja_laci_sisi_%d" % k, x, x + 0.02, ty0 + 0.04, ty1 - 0.04, 0.32, th - 0.035, wood)
    box("meja_laci_belakang", tx0 + 0.04, tx1 - 0.04, ty1 - 0.03, ty1 - 0.01, 0.32, th - 0.035, wood)
    for k, x in enumerate((tx0 + 0.028, tx1 - 0.068)):
        box("meja_laci_rel_%d" % k, x, x + 0.04, ty0 + 0.04, ty1 - 0.03, 0.32, 0.335, dark)
    d = empty("LACI_PIVOT", (0, 0, 0))
    a, b = tx0 + 0.045, tx1 - 0.045
    box("laci_alas", a, b, ty0 + 0.012, ty1 - 0.045, 0.335, 0.350, wood, d)
    box("laci_kiri", a, a + 0.015, ty0 + 0.012, ty1 - 0.045, 0.350, 0.43, wood, d)
    box("laci_kanan", b - 0.015, b, ty0 + 0.012, ty1 - 0.045, 0.350, 0.43, wood, d)
    box("laci_belakang", a + 0.015, b - 0.015, ty1 - 0.060, ty1 - 0.045, 0.350, 0.43, wood, d)
    box("laci_muka", a - 0.003, b + 0.003, ty0 - 0.010, ty0 + 0.012, 0.325, 0.458, mat("B9773A", 0.5), d)
    xm = (a + b) / 2
    box("laci_gagang", xm - 0.05, xm + 0.05, ty0 - 0.032, ty0 - 0.010, 0.385, 0.405,
        mat("D9B45B", 0.3, 0.8), d)
    box("amplop_BON", xm - 0.13, xm + 0.13, ty0 + 0.04, ty0 + 0.20, 0.350, 0.362, mat("B08050", 0.9), d, bevel=0.002)
    for s in (-1, 1):
        tube("amplop_lipatan_%d" % (s > 0), [(xm + s * 0.128, ty0 + 0.198, 0.3625),
             (xm, ty0 + 0.135, 0.3625)], 0.0015, mat("7A5432"), d)
    text("amplop_tulisan_BON", "BON", (xm, ty0 + 0.09, 0.3635), 0.065, mat("7A0E0E"), flat=True, parent=d)
    for f, dy in ((1, 0.0), (40, 0.0), (70, -0.24), (FRAMES, -0.24)):
        d.location = (0, dy, 0)
        d.keyframe_insert("location", frame=f)
    glass_tea("meja_gelas", 0.90, 0.32, th)

    group("JEMURAN")
    jx0, jx1, jy, jz = 0.98, 1.62, 1.52, 0.86
    pipe = mat("AEB6BD", 0.3, 0.8)
    for k, x in enumerate((jx0, jx1)):
        for s in (-1, 1):
            tube("jemuran_kaki_%d_%d" % (k, s > 0), [(x, jy + s * 0.17, 0.02), (x, jy, jz)], 0.012, pipe)
            box("jemuran_sepatu_%d_%d" % (k, s > 0), x - 0.018, x + 0.018, jy + s * 0.17 - 0.018,
                jy + s * 0.17 + 0.018, 0, 0.022, mat("333333"))
    tube("jemuran_palang", [(jx0, jy, jz), (jx1, jy, jz)], 0.012, pipe)
    for i, (a, w, low, c) in enumerate(((1.03, 0.17, 0.46, "D8D8D2"), (1.23, 0.15, 0.36, "31589C"),
                                        (1.41, 0.17, 0.52, "C9962E"))):
        box("baju_atas_%d" % i, a, a + w, jy - 0.022, jy + 0.022, jz + 0.008, jz + 0.026, mat(c, 0.95))
        box("baju_depan_%d" % i, a, a + w, jy - 0.026, jy - 0.014, low, jz + 0.008, mat(c, 0.95))
        box("baju_belakang_%d" % i, a, a + w, jy + 0.014, jy + 0.026, low + 0.10, jz + 0.008, mat(c, 0.95))

    group("KIPAS_BERDIRI")
    kx, kyy = 1.40, -0.52
    cyl("kipas_alas", (kx, kyy + 0.06, 0), 0.17, 0.035, mat("E3E6E8"))
    tube("kipas_tiang", [(kx, kyy + 0.11, 0.035), (kx, kyy + 0.11, 0.80)], 0.018, mat("E3E6E8"))
    fan_head("kipas_berdiri", (kx, kyy, 0.80), 0.19, "3A9AD9")

    hanging_lamp("LAMPU_BOHLAM", 0.08, 0.50, 2.72, 2.05, "000000", 48, bare=True)

    group("LAMPU_SUASANA")
    light("cahaya_bulan", "AREA", (0.15, BACK + 0.45, 1.6), 8, "7FA6FF", target=(0.0, 0.0, 0.5), size=0.6)
    light("isi_depan_biru", "AREA", (-1.0, -2.4, 1.8), 12, "8CA8E8", target=(0, 0.2, 0.7), size=2.0)
    light("isi_wajah_hangat", "AREA", (0.9, -1.9, 1.4), 9, "FFC890", target=(0, -0.1, 0.8), size=1.0)
    return ("1A2340", 0.45)


# ------------------------------------------------------------------ kamera
def cameras():
    group("KAMERA")
    ax, ay, _ = CHAR_POS["A"]
    bx, by, _ = CHAR_POS["B"]
    spec = {
        "dialog": ((0, -4.35, 1.25), (0, -0.15, 0.82), 45),
        "wide": ((0, -5.30, 1.75), (0, 0.45, 0.90), 38),
        "full": ((0, -6.20, 3.00), (0, 0.45, 0.75), 27),
        "kiri": ((0.55, -3.30, 1.60), (-1.25, 0.60, 0.65), 38),
        "kanan": ((-0.55, -3.30, 1.60), (1.20, 0.50, 0.65), 38),
        "close_a": ((ax + 0.75, -1.90, 0.95), (ax, ay, 0.83), 70),
        "close_b": ((bx - 0.75, -1.90, 0.95), (bx, by, 0.83), 70),
        "laci": ((0.45, -1.15, 1.20), (1.06, 0.05, 0.38), 55),
    }
    cams = {}
    for k, (pos, tgt, lens) in spec.items():
        cd = bpy.data.cameras.new(_prefix + "CAM_" + k)
        cd.lens = lens
        cd.sensor_fit = "VERTICAL"
        cd.sensor_height = 32
        o = bpy.data.objects.new(_prefix + "CAM_" + k, cd)
        o.location = pos
        o.rotation_euler = look(pos, tgt)
        cams[k] = _link(o)
    return cams


def dummies():
    group("DUMMY")
    for k, (x, y, z) in CHAR_POS.items():
        c = mat("2E8B6A" if k == "A" else "D9A02E")
        for s in (-1, 1):
            cyl("dummy_%s_kaki_%d" % (k, s > 0), (x, y + s * 0.07, z), 0.05, 0.28, mat("26346B"))
        lathe("dummy_%s_badan" % k, [(0, 0), (0.15, 0), (0.12, 0.34), (0, 0.36)], (x, y, z + 0.28), c)
        ball("dummy_%s_kepala" % k, (x, y, z + 0.86), 0.24, 0.23, 0.24, mat("B9825E"))


# ------------------------------------------------------------------ rakit
def build_set(name, clear=True, dummy=False, prefix=""):
    """Bangun satu set. clear=False menjaga objek yang sudah ada (mis. karakter).
    Mengembalikan (collection, dict_kamera)."""
    global _coll, _prefix
    if clear:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        for c in list(bpy.data.collections):
            bpy.data.collections.remove(c)
        for store in (bpy.data.meshes, bpy.data.materials, bpy.data.curves,
                      bpy.data.lights, bpy.data.cameras, bpy.data.actions):
            for item in list(store):
                if item.users == 0:
                    store.remove(item)
    _mats.clear()
    _prefix = prefix
    sc = bpy.context.scene
    _coll = bpy.data.collections.new("SET_" + name.upper())
    sc.collection.children.link(_coll)

    sky, strength = (build_warteg if name == "warteg" else build_kontrakan)()
    cams = cameras()
    for k, pos in CHAR_POS.items():
        group("POSISI")
        e = empty("POSISI_KARAKTER_" + k, pos)
        e.empty_display_type = "ARROWS"
    if dummy:
        dummies()

    world = bpy.data.worlds.new("W_" + name)
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = rgb(sky) + (1.0,)
    bg.inputs["Strength"].default_value = strength
    sc.world = world
    sc.camera = cams["dialog"]
    setup_render(sc)
    return _coll, cams


def setup_render(sc):
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = engine
            break
        except TypeError:
            continue
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = 1, FRAMES
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "Standard"
    ee = sc.eevee
    for attr, val in (("taa_render_samples", 64), ("use_shadows", True),
                      ("use_raytracing", True)):
        if hasattr(ee, attr):
            setattr(ee, attr, val)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def opt(flag, default):
        return argv[argv.index(flag) + 1] if flag in argv else default

    which = opt("--set", "both")
    cam = opt("--cam", "dialog")
    frame = int(opt("--frame", "1"))
    out = os.path.abspath(opt("--out", "hasil_set"))
    os.makedirs(out, exist_ok=True)

    for name in (("warteg", "kontrakan") if which == "both" else (which,)):
        _, cams = build_set(name, clear=True, dummy="--dummy" in argv)
        sc = bpy.context.scene
        sc.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "set_%s.blend" % name))
        if cam == "all":
            names = [k for k in cams if k != "laci" or name == "kontrakan"]
        else:
            names = [cam]
        for k in names:
            sc.camera = cams[k]
            if "--anim" in argv:
                sc.render.filepath = os.path.join(out, "%s_%s_" % (name, k))
                bpy.ops.render.render(animation=True)
            else:
                # frame 90 untuk kamera laci supaya laci sudah terbuka
                sc.frame_set(90 if k == "laci" and frame == 1 else frame)
                sc.render.filepath = os.path.join(out, "%s_%s.png" % (name, k))
                bpy.ops.render.render(write_still=True)
    print("SELESAI ->", out)


if __name__ == "__main__":
    main()
