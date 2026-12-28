# -*- coding: utf-8 -*-
"""Lumpur + pematang nyata Desa Sei Rotan (dipatenkan 28 Des 2026).

Perintah pengguna: lumpur harus bertekstur lumpur (basah mengkilap tidak
rata, gumpalan, alur cangkul/garu wajar, bukan rata polos) dan pematang
jangan kaku seperti balok (tepi membulat tidak beraturan, rumput, tanah
alami).

- Material lumpur prosedural: noise -> warna cokelat basah berlapis,
  roughness rendah di bagian basah (mengkilap), bump noise+voronoi.
- Petak lumpur: bidang bergelombang halus + gumpalan lumpur separuh
  tenggelam + genangan tipis mengkilap + alur garu/cangkul gelap.
- Pematang: profil trapesium membulat menyusuri garis bergelombang,
  tinggi/lebar berubah-ubah, rumput di tepi, material tanah bertekstur.
Deterministik (seed tetap) agar audit/render ulang sama.
"""
import math
import random
import bpy
import karakter_desa_claude_v3 as K


def _mat_lumpur(nama, gelap, terang, kasar_min=0.22, kasar_maks=0.62,
                skala=6.0, bump=0.55):
    """Material lumpur/tanah basah prosedural (noise+voronoi, mengkilap)."""
    if nama in bpy.data.materials:
        return bpy.data.materials[nama]
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = skala
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.85
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = skala * 2.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = gelap + (1,)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = terang + (1,)
    kasar = nt.nodes.new("ShaderNodeMapRange")
    kasar.inputs["From Min"].default_value = 0.25
    kasar.inputs["From Max"].default_value = 0.85
    kasar.inputs["To Min"].default_value = kasar_min   # basah: mengkilap
    kasar.inputs["To Max"].default_value = kasar_maks   # kering: kasar
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = bump
    bmp.inputs["Distance"].default_value = 0.06
    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(tex.outputs["Object"], vor.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], kasar.inputs["Value"])
    nt.links.new(kasar.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(vor.outputs["Distance"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


MAT_LUMPUR = None
MAT_TANAH = None
MAT_GENANGAN = None
MAT_RUMPUT = None
MAT_RUMPUT_MUDA = None
MAT_ALUR = None


def _mats():
    global MAT_LUMPUR, MAT_TANAH, MAT_GENANGAN, MAT_RUMPUT, MAT_RUMPUT_MUDA, MAT_ALUR
    if MAT_LUMPUR is None:
        MAT_LUMPUR = _mat_lumpur("LP_lumpur_basah", (0.045, 0.026, 0.012),
                                 (0.20, 0.12, 0.055), 0.18, 0.55, 5.0, 0.7)
        MAT_TANAH = _mat_lumpur("LP_tanah_pematang", (0.10, 0.065, 0.03),
                                (0.30, 0.20, 0.09), 0.45, 0.9, 7.0, 0.6)
        MAT_GENANGAN = K._mat((0.16, 0.22, 0.20), 0.08)   # air tipis mengkilap
        MAT_RUMPUT = K._mat((0.05, 0.34, 0.04), 0.75)
        MAT_RUMPUT_MUDA = K._mat((0.13, 0.48, 0.06), 0.75)
        MAT_ALUR = _mat_lumpur("LP_alur_cangkul", (0.03, 0.018, 0.008),
                               (0.09, 0.055, 0.025), 0.3, 0.6, 9.0, 0.5)
    return MAT_LUMPUR, MAT_TANAH, MAT_GENANGAN, MAT_RUMPUT, MAT_RUMPUT_MUDA, MAT_ALUR


def _mesh(nm, verts, faces, mat, props):
    me = bpy.data.meshes.new(nm)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(nm, me)
    bpy.context.scene.collection.objects.link(o)
    if mat:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    props.append(o)
    return o


def _gelombang(x, y, seed):
    return (0.007 * math.sin(x * 2.1 + seed) * math.cos(y * 1.7 - seed)
            + 0.0045 * math.sin(x * 5.3 - y * 3.1 + seed * 2)
            + 0.0025 * math.cos(x * 11.0 + y * 7.0))


def petak_lumpur(nm, cx, cy, sx, sy, z=-0.03, props=None, seed=3,
                 gumpalan=55, genangan=12, alur=6):
    """Petak sawah berlumpur nyata: permukaan bergelombang basah mengkilap,
    gumpalan separuh tenggelam, genangan tipis, alur garu/cangkul."""
    props = props if props is not None else []
    lumpur, _, genang, _, _, alur_mat = _mats()
    rng = random.Random(seed * 7919)
    nx, ny = 36, 36
    verts, faces = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = cx - sx / 2 + sx * i / nx
            y = cy - sy / 2 + sy * j / ny
            tepi = min(i, nx - i, j, ny - j) / 4.0
            zz = z + _gelombang(x, y, seed) * min(1.0, tepi)
            verts.append((x, y, zz))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    _mesh(nm + "_lumpur_permukaan", verts, faces, lumpur, props)
    # gumpalan lumpur: bola pipih tidak beraturan separuh tenggelam
    for g in range(gumpalan):
        x = cx + rng.uniform(-sx / 2 + 0.25, sx / 2 - 0.25)
        y = cy + rng.uniform(-sy / 2 + 0.25, sy / 2 - 0.25)
        r = rng.uniform(0.09, 0.30)
        o = K.G.bola("%s_lumpur_gumpal%d" % (nm, g),
                     (x, y, z + _gelombang(x, y, seed) - r * 0.18),
                     (r, r * rng.uniform(0.7, 1.15), r * rng.uniform(0.32, 0.5)),
                     lumpur)
        o.rotation_euler = (0, 0, rng.uniform(0, math.pi))
        props.append(o)
    # genangan air tipis mengkilap di cekungan
    for g in range(genangan):
        x = cx + rng.uniform(-sx / 2 + 0.5, sx / 2 - 0.5)
        y = cy + rng.uniform(-sy / 2 + 0.5, sy / 2 - 0.5)
        r = rng.uniform(0.35, 0.85)
        o = K.G.cyl("%s_genangan%d" % (nm, g), r, 0.012,
                    (x, y, z + 0.018 + _gelombang(x, y, seed) * 0.4), genang)
        o.scale = (1.0, rng.uniform(0.55, 0.85), 1.0)
        o.rotation_euler = (0, 0, rng.uniform(0, math.pi))
        props.append(o)
    # alur garu/cangkul: garis gelap cekung memanjang tidak lurus sempurna
    for a in range(alur):
        y0 = cy - sy / 2 + sy * (a + 0.5) / alur
        pts = []
        for s in range(13):
            x = cx - sx / 2 + 0.3 + (sx - 0.6) * s / 12
            y = y0 + 0.05 * math.sin(s * 1.3 + a * 2.0)
            pts.append((x, y, z + 0.006 + _gelombang(x, y, seed) * 0.5))
        for s in range(len(pts) - 1):
            o = K.G.kapsul("%s_alur%d_%d" % (nm, a, s), pts[s], pts[s + 1],
                           0.045, 0.045, alur_mat)
            o.scale = (1.0, 1.0, 0.35)
            props.append(o)
    return props


def _rumput(nm, x, y, z, rng, props):
    _, _, _, rumput, muda, _ = _mats()
    for b in range(5):
        a = rng.uniform(0, 2 * math.pi)
        miring = rng.uniform(0.05, 0.16)
        o = K.G.kapsul("%s_r%d" % (nm, b), (x, y, z),
                       (x + miring * math.cos(a), y + miring * math.sin(a),
                        z + rng.uniform(0.14, 0.30)),
                       0.012, 0.002, muda if b % 2 else rumput)
        props.append(o)


def pematang(nm, awal, akhir, z_atas=0.17, lebar=0.62, props=None, seed=5,
             rumput=True):
    """Pematang alami: profil membulat, garis tengah bergelombang, lebar &
    tinggi berubah, rumput di tepi. Bukan balok. z_atas = tinggi punggung
    (tempat kaki menapak, dijaga rata di tengah agar tidak melayang)."""
    props = props if props is not None else []
    _, tanah, _, _, _, _ = _mats()
    rng = random.Random(seed * 104729)
    ax, ay = awal; bx, by = akhir
    panjang = math.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / panjang, (by - ay) / panjang
    px, py = -dy, dx                     # tegak lurus arah pematang
    n = max(10, int(panjang / 0.35))
    # profil melintang: (geser/lebar, tinggi relatif) membulat
    profil = [(-0.66, -0.34), (-0.54, -0.15), (-0.42, -0.04), (-0.26, -0.006),
              (0.0, 0.0), (0.26, -0.006), (0.42, -0.04), (0.54, -0.15),
              (0.66, -0.34)]
    verts, faces = [], []
    for i in range(n + 1):
        t = i / n
        goyang = 0.014 * math.sin(t * panjang * 1.4 + seed) \
            + 0.008 * math.sin(t * panjang * 3.7 - seed)
        cx = ax + (bx - ax) * t + px * goyang
        cy = ay + (by - ay) * t + py * goyang
        lebar_i = lebar * (1 + 0.16 * math.sin(t * panjang * 2.3 + seed * 2))
        for geser, dz in profil:
            kasar = 0.012 * math.sin(i * 2.7 + geser * 9 + seed) \
                if abs(geser) > 0.2 else 0.0
            verts.append((cx + px * geser * lebar_i,
                          cy + py * geser * lebar_i,
                          z_atas + dz + kasar))
    m = len(profil)
    for i in range(n):
        for j in range(m - 1):
            a = i * m + j
            faces.append((a, a + m, a + m + 1, a + 1))
    _mesh(nm, verts, faces, tanah, props)
    if rumput:
        for i in range(0, n + 1, 3):
            t = i / n
            goyang = 0.014 * math.sin(t * panjang * 1.4 + seed) \
                + 0.008 * math.sin(t * panjang * 3.7 - seed)
            cx = ax + (bx - ax) * t + px * goyang
            cy = ay + (by - ay) * t + py * goyang
            for sisi in (-1, 1):
                if rng.random() < 0.35:
                    continue
                off = sisi * lebar * rng.uniform(0.34, 0.52)
                _rumput("%s_rumput%d_%d" % (nm, i, sisi),
                        cx + px * off, cy + py * off, z_atas - 0.07, rng, props)
    return props


def gumpalan_lumpur(nm, x, y, z, r=0.45, props=None, seed=7):
    """Gundukan lumpur basah bertekstur (sumbatan saluran / lumpur angkat)."""
    props = props if props is not None else []
    lumpur = _mats()[0]
    rng = random.Random(seed * 31)
    for g in range(9):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0, r * 0.75)
        rr = r * rng.uniform(0.38, 0.62)
        o = K.G.bola("%s_%d" % (nm, g),
                     (x + d * math.cos(a), y + d * math.sin(a),
                      z + rr * rng.uniform(0.1, 0.42)),
                     (rr, rr * rng.uniform(0.75, 1.1), rr * 0.55), lumpur)
        o.rotation_euler = (0, 0, rng.uniform(0, math.pi))
        props.append(o)
    return props
