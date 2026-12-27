import bpy
import math
import random
from mathutils import Vector

DEK_Z = 4.2
LEBAR = 3.2
PANJANG = 26.0

_col = None
_semua = []


# ---------------- material ----------------
def _mat_baru(nama):
    m = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    m.use_nodes = True
    m.node_tree.nodes.clear()
    return m


def _mat(nama, warna, rough=0.85, metal=0.0, emisi=None, kuat=0.0):
    m = _mat_baru(nama)
    nt = m.node_tree
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*warna, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = 0.15
    if emisi:
        b.inputs['Emission Color'].default_value = (*emisi, 1)
        b.inputs['Emission Strength'].default_value = kuat
    nt.links.new(b.outputs[0], out.inputs[0])
    m.diffuse_color = (*warna, 1)
    return m


def _math(nt, op, a, b=None):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _mix(nt, fac, a, b):
    n = nt.nodes.new('ShaderNodeMix')
    n.data_type = 'RGBA'
    for i, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        elif isinstance(v, tuple):
            n.inputs[i].default_value = (*v, 1)
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[2]


def _ramp(nt, fac, stops):
    n = nt.nodes.new('ShaderNodeValToRGB')
    el = n.color_ramp.elements
    while len(el) < len(stops):
        el.new(0.5)
    for e, (pos, c) in zip(el, stops):
        e.position = pos
        e.color = (*c, 1)
    nt.links.new(fac, n.inputs[0])
    return n.outputs[0]


def _mat_diamond():
    """Diamond plate rapat (sel 6 cm), kontras rendah."""
    m = _mat('JBT_LantaiBaja', (0.03, 0.033, 0.038), 0.6, 0.35)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Object'], sep.inputs[0])
    sx = _math(nt, 'DIVIDE', sep.outputs[0], 0.06)
    sy = _math(nt, 'DIVIDE', sep.outputs[1], 0.06)
    fx = _math(nt, 'FLOOR', sx)
    fy = _math(nt, 'FLOOR', sy)
    u = _math(nt, 'SUBTRACT', _math(nt, 'SUBTRACT', sx, fx), 0.5)
    v = _math(nt, 'SUBTRACT', _math(nt, 'SUBTRACT', sy, fy), 0.5)
    par = _math(nt, 'PINGPONG', _math(nt, 'ADD', fx, fy), 1.0)
    a = _math(nt, 'MULTIPLY', _math(nt, 'ADD', u, v), 0.7071)
    b = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', u, v), 0.7071)
    ba = _math(nt, 'SUBTRACT', b, a)
    p = _math(nt, 'ADD', a, _math(nt, 'MULTIPLY', ba, par))
    q = _math(nt, 'SUBTRACT', b, _math(nt, 'MULTIPLY', ba, par))
    pp = _math(nt, 'POWER', _math(nt, 'DIVIDE', p, 0.34), 2.0)
    qq = _math(nt, 'POWER', _math(nt, 'DIVIDE', q, 0.09), 2.0)
    mask = _math(nt, 'LESS_THAN', _math(nt, 'ADD', pp, qq), 1.0)
    warna = _mix(nt, mask, (0.028, 0.031, 0.036), (0.040, 0.044, 0.050))
    nt.links.new(warna, bsdf.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.2
    bump.inputs['Distance'].default_value = 0.003
    nt.links.new(mask, bump.inputs['Height'])
    nt.links.new(bump.outputs[0], bsdf.inputs['Normal'])
    return m


def _mat_langit():
    m = _mat_baru('JBT_Langit')
    nt = m.node_tree
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    norm = nt.nodes.new('ShaderNodeVectorMath')
    norm.operation = 'NORMALIZE'
    nt.links.new(tc.outputs['Object'], norm.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(norm.outputs[0], sep.inputs[0])
    z = sep.outputs[2]

    def rentang(src, a, b):
        n = nt.nodes.new('ShaderNodeMapRange')
        n.interpolation_type = 'SMOOTHSTEP'
        n.inputs['From Min'].default_value = a
        n.inputs['From Max'].default_value = b
        nt.links.new(src, n.inputs['Value'])
        return n.outputs[0]

    barat = _ramp(nt, z, [(0.0, (0.55, 0.06, 0.012)), (0.07, (0.95, 0.24, 0.035)),
                          (0.15, (0.36, 0.09, 0.065)), (0.30, (0.065, 0.058, 0.08)),
                          (1.0, (0.022, 0.027, 0.042))])
    timur = _ramp(nt, z, [(0.0, (0.085, 0.082, 0.10)), (1.0, (0.022, 0.027, 0.042))])
    arah = rentang(_math(nt, 'MULTIPLY', sep.outputs[1], -1.0), -0.2, 0.95)
    warna = _mix(nt, arah, timur, barat)

    def awan(skala, ambang):
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = skala
        nt.links.new(norm.outputs[0], mp.inputs['Vector'])
        no = nt.nodes.new('ShaderNodeTexNoise')
        no.inputs['Scale'].default_value = 1.0
        no.inputs['Detail'].default_value = 5.0
        no.inputs['Roughness'].default_value = 0.6
        nt.links.new(mp.outputs[0], no.inputs['Vector'])
        return rentang(no.outputs[0], ambang, ambang + 0.14)

    a1 = _math(nt, 'MULTIPLY', awan((2.2, 2.2, 9.0), 0.47), rentang(z, 0.06, 0.2))
    warna = _mix(nt, _math(nt, 'MULTIPLY', a1, 0.9), warna, (0.024, 0.025, 0.037))
    a2 = _math(nt, 'MULTIPLY', awan((3.0, 3.0, 24.0), 0.50), rentang(z, 0.02, 0.08))
    a2 = _math(nt, 'MULTIPLY', a2, _math(nt, 'SUBTRACT', 1.0, rentang(z, 0.18, 0.35)))
    warna = _mix(nt, _math(nt, 'MULTIPLY', a2, 0.8), warna, (0.11, 0.035, 0.04))
    nt.links.new(warna, em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _mat_dinding():
    # Jika sudah ada (mis. sudah diganti tekstur dari luar), dipakai apa adanya.
    m = bpy.data.materials.get('JBT_DindingGedung')
    return m or _mat('JBT_DindingGedung', (0.020, 0.015, 0.013), 0.95)


def _mat_garis():
    """Outline inverted-hull: hanya sisi dalam yang menghadap kamera terlihat."""
    m = _mat_baru('JBT_Garis')
    nt = m.node_tree
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.004, 0.003, 0.005, 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(geo.outputs['Backfacing'], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    return m


# ---------------- geometri ----------------
def _daftar(obj):
    _col.objects.link(obj)
    _semua.append(obj)
    return obj


class Jala:
    def __init__(self):
        self.v, self.f = [], []

    def tambah(self, verts, faces):
        n = len(self.v)
        self.v.extend(verts)
        self.f.extend([tuple(i + n for i in f) for f in faces])

    def kotak(self, c, s, balik=False):
        x, y, z = c
        a, b, h = s[0] / 2, s[1] / 2, s[2] / 2
        v = [(x + i * a, y + j * b, z + k * h)
             for k in (-1, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
             (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        if balik:
            f = [t[::-1] for t in f]
        self.tambah(v, f)

    def silinder(self, p0, p1, r, n=8, r1=None):
        p0, p1 = Vector(p0), Vector(p1)
        w = (p1 - p0).normalized()
        u = w.orthogonal().normalized()
        t = w.cross(u)
        r1 = r if r1 is None else r1
        v = []
        for p, rr in ((p0, r), (p1, r1)):
            for i in range(n):
                s = math.tau * i / n
                v.append(tuple(p + (u * math.cos(s) + t * math.sin(s)) * rr))
        f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
        f.append(tuple(range(n - 1, -1, -1)))
        f.append(tuple(range(n, 2 * n)))
        self.tambah(v, f)

    def bola(self, c, r, seg=12, ring=8, setengah=False):
        awal = 0.0 if setengah else -math.pi / 2
        v = []
        for j in range(ring + 1):
            lat = awal + (math.pi / 2 - awal) * j / ring
            cl = max(math.cos(lat), 0.01)
            for i in range(seg):
                lon = math.tau * i / seg
                v.append((c[0] + r[0] * cl * math.cos(lon),
                          c[1] + r[1] * cl * math.sin(lon),
                          c[2] + r[2] * math.sin(lat)))
        f = [(j * seg + i, j * seg + (i + 1) % seg,
              (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
             for j in range(ring) for i in range(seg)]
        self.tambah(v, f)

    def buat(self, nama, mat, uv=False):
        me = bpy.data.meshes.new(nama)
        me.from_pydata(self.v, [], self.f)
        me.update()
        me.materials.append(mat)
        if uv:
            lap = me.uv_layers.new(name='UVMap')
            for p in me.polygons:
                n = p.normal
                for li in p.loop_indices:
                    co = me.vertices[me.loops[li].vertex_index].co
                    if abs(n.x) > 0.5:
                        st = (co.y, co.z)
                    elif abs(n.y) > 0.5:
                        st = (co.x, co.z)
                    else:
                        st = (co.x, co.y)
                    lap.data[li].uv = (st[0] / 3.0, st[1] / 3.0)
        return _daftar(bpy.data.objects.new(nama, me))


def _tanpa_bayangan(obj, hanya_kamera=False):
    obj.visible_shadow = False
    if hanya_kamera:
        obj.visible_diffuse = False
        obj.visible_glossy = False


def _lampu(nama, jenis, pos, energi, warna, rot=None):
    d = bpy.data.lights.new(nama, jenis)
    d.energy = energi
    d.color = warna
    o = bpy.data.objects.new(nama, d)
    o.location = pos
    if rot:
        o.rotation_euler = Vector(rot).to_track_quat('-Z', 'Y').to_euler()
    return _daftar(o)


def _teks(nama, isi, pos, ukuran, mat):
    c = bpy.data.curves.new(nama, 'FONT')
    c.body = isi
    c.size = ukuran
    c.align_x = 'CENTER'
    c.align_y = 'CENTER'
    c.resolution_u = 3
    c.materials.append(mat)
    o = bpy.data.objects.new(nama, c)
    o.location = pos
    o.rotation_euler = (math.radians(90), 0, math.radians(90))
    return _daftar(o)


# ---------------- bagian adegan ----------------
def _jembatan(M):
    dek = Jala()
    dek.kotak((0, 0, DEK_Z - 0.09), (LEBAR, PANJANG, 0.18))
    dek.buat('JBT_Dek', M['lantai'])

    st = Jala()
    for i in range(-5, 6):
        st.kotak((0, i * 2.2, DEK_Z + 0.002), (LEBAR - 0.2, 0.012, 0.004))
    for x in (-1.5, 1.5):
        st.kotak((x, 0, DEK_Z - 0.36), (0.14, PANJANG, 0.36))
    for y in (-9.0, 9.0):
        st.kotak((0, y, DEK_Z - 0.65), (3.4, 0.5, 0.28))
        for x in (-1.2, 1.2):
            st.silinder((x, y, 0.2), (x, y, DEK_Z - 0.7), 0.19, 12)
    st.buat('JBT_Struktur', M['struktur'])

    rl = Jala()
    for x in (-1.55, 1.55):
        for i in range(14):
            y = -13 + i * 2
            rl.silinder((x, y, DEK_Z), (x, y, DEK_Z + 1.17), 0.038)
        for h in (0.4, 0.77, 1.15):
            rl.silinder((x, -13, DEK_Z + h), (x, 13, DEK_Z + h), 0.03)
    rl.buat('JBT_Railing', M['pipa'])

    # railing kanan (menghadap barat) berada di -X
    daftar = [(5.0, 'KONTRAKAN\n3 PETAK'), (1.4, 'LES PRIVAT'), (-3.2, 'KONTRAKAN\n3 PETAK')]
    for i, (y, isi) in enumerate(daftar):
        z = DEK_Z + 0.74 + (0.03 if i % 2 else 0)
        k, g = Jala(), Jala()
        k.kotak((-1.50, y, z), (0.008, 0.52, 0.66))
        g.kotak((-1.50, y, z), (0.03, 0.55, 0.69), balik=True)
        k.buat(f'JBT_Poster_{i}', M['kertas'])
        _tanpa_bayangan(g.buat(f'JBT_PosterGaris_{i}', M['garis']), True)
        _teks(f'JBT_PosterTeks_{i}', isi, (-1.493, y, z + 0.1), 0.07, M['tinta'])
        baris = Jala()
        for j, lbr in enumerate((0.36, 0.30, 0.22)):
            baris.kotak((-1.494, y, z - 0.1 - j * 0.06), (0.002, lbr, 0.012))
        baris.buat(f'JBT_PosterBaris_{i}', M['tinta'])


def _jalan(M):
    for nama, c, s, mat in (
            ('JBT_Tanah', (0, 0, -0.15), (300, 300, 0.2), M['tanah']),
            ('JBT_Aspal', (0, 0, -0.025), (100, 16, 0.05), M['aspal']),
            ('JBT_Trotoar_B', (0, -11, 0.1), (100, 6, 0.2), M['trotoar']),
            ('JBT_Trotoar_T', (0, 11, 0.1), (100, 6, 0.2), M['trotoar'])):
        j = Jala()
        j.kotak(c, s)
        j.buat(nama, mat)
    mk = Jala()
    for y in (-7.6, -0.12, 0.12, 7.6):
        mk.kotak((0, y, 0.004), (100, 0.1, 0.006))
    for y in (-4.0, 4.0):
        for i in range(-16, 17):
            mk.kotak((i * 3.0, y, 0.004), (1.5, 0.1, 0.006))
    mk.buat('JBT_Marka', M['marka'])


def _mobil(M, i, x, y, cat):
    d = 1 if y > 0 else -1          # lalu lintas kiri
    badan, garis = Jala(), Jala()
    badan.kotak((x, y, 0.64), (3.9, 1.7, 0.58))
    garis.kotak((x, y, 0.64), (3.96, 1.76, 0.64), balik=True)

    def kabin(jala, lb, lt, w, z0, z1):
        cx = x - d * 0.25
        v = [(cx + i_ * l / 2, y + j * w / 2, z)
             for l, z in ((lb, z0), (lt, z1))
             for i_, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        jala.tambah(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4),
                        (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    kaca, atap = Jala(), Jala()
    kabin(kaca, 2.3, 1.5, 1.6, 0.93, 1.45)
    kabin(atap, 1.56, 1.46, 1.64, 1.44, 1.52)
    badan.buat(f'JBT_Mobil_{i}_Badan', cat)
    atap.buat(f'JBT_Mobil_{i}_Atap', cat)
    kaca.buat(f'JBT_Mobil_{i}_Kaca', M['kaca'])
    _tanpa_bayangan(garis.buat(f'JBT_Mobil_{i}_Garis', M['garis']), True)

    roda, velg, depan, belakang = Jala(), Jala(), Jala(), Jala()
    for dx in (-1.25, 1.25):
        for s in (-1, 1):
            yy = y + s * 0.80
            roda.silinder((x + dx, yy - 0.12, 0.32), (x + dx, yy + 0.12, 0.32), 0.32, 16)
            velg.silinder((x + dx, yy + s * 0.11, 0.32), (x + dx, yy + s * 0.13, 0.32), 0.17, 12)
    for s in (-0.55, 0.55):
        depan.kotak((x + d * 1.96, y + s, 0.70), (0.03, 0.3, 0.13))
        belakang.kotak((x - d * 1.96, y + s, 0.72), (0.03, 0.3, 0.11))
    roda.buat(f'JBT_Mobil_{i}_Roda', M['ban'])
    velg.buat(f'JBT_Mobil_{i}_Velg', M['pipa'])
    depan.buat(f'JBT_Mobil_{i}_LampuDepan', M['lampu_depan'])
    belakang.buat(f'JBT_Mobil_{i}_LampuBelakang', M['lampu_rem'])


def _gedung(M, rng):
    dinding, garis, nyala, gelap, atap = Jala(), Jala(), Jala(), Jala(), Jala()
    # (y muka, arah muka, kedalaman, lantai min, lantai maks, tebal garis)
    baris = [(-16.0, 1, 5.0, 2, 3, 0.035),
             (-34.0, 1, 6.0, 3, 8, 0.06),
             (16.0, -1, 6.0, 2, 6, 0.04)]
    for muka, arah, dalam, lo, hi, t in baris:
        x = -42.0
        while x < 42.0:
            w = rng.uniform(3.4, 6.2)
            cx = x + w / 2
            x += w + 0.15
            if muka == -34.0 and -17 < cx < -5:   # celah untuk masjid
                continue
            n = min(rng.randint(lo, hi), rng.randint(lo, hi))
            h = n * 2.8 + 0.3
            cy = muka - arah * dalam / 2
            dinding.kotak((cx, cy, h / 2), (w, dalam, h))
            garis.kotak((cx, cy, h / 2), (w + 2 * t, dalam + 2 * t, h + 2 * t), balik=True)
            atap.kotak((cx, muka - arah * 0.1, h + 0.15), (w, 0.25, 0.3))
            if rng.random() < 0.4:
                atap.silinder((cx + w * 0.2, cy, h), (cx + w * 0.2, cy, h + 1.3), 0.55, 10)
            kolom = max(2, int(w / 1.3))
            gelap.kotak((cx, muka + arah * 0.02, 1.15), (w - 0.7, 0.03, 2.1))
            atap.kotak((cx, muka + arah * 0.35, 2.5), (w - 0.2, 0.7, 0.1))
            for lt in range(1, n):
                for k in range(kolom):
                    wx = cx - w / 2 + (k + 0.5) * w / kolom
                    sasaran = nyala if rng.random() < 0.24 else gelap
                    sasaran.kotak((wx, muka + arah * 0.02, lt * 2.8 + 1.5), (0.7, 0.03, 1.05))
    for jala, nama, mat, uv in (
            (dinding, 'JBT_Gedung_Dinding', M['dinding'], True),
            (atap, 'JBT_Gedung_Detail', M['siluet'], False),
            (nyala, 'JBT_Gedung_JendelaNyala', M['jendela'], False),
            (gelap, 'JBT_Gedung_JendelaGelap', M['kaca'], False)):
        _tanpa_bayangan(jala.buat(nama, mat, uv))
    _tanpa_bayangan(garis.buat('JBT_Gedung_Garis', M['garis']), True)


def _masjid(M):
    j, g = Jala(), Jala()
    x, y = -11.0, -46.0
    j.kotak((x, y, 4.0), (8, 6, 8))
    g.kotak((x, y, 4.0), (8.14, 6.14, 8.14), balik=True)
    j.bola((x, y, 8.0), (2.8, 2.8, 3.2), 16, 8, setengah=True)
    j.silinder((x, y, 11.1), (x, y, 12.4), 0.09, 6)
    mx = x + 5.2
    j.silinder((mx, y, 0), (mx, y, 18), 0.6, 10)
    j.silinder((mx, y, 15.2), (mx, y, 15.7), 1.05, 12)
    j.bola((mx, y, 18.0), (0.85, 0.85, 1.2), 12, 6, setengah=True)
    j.silinder((mx, y, 19.0), (mx, y, 20.6), 0.08, 6, r1=0.01)
    _tanpa_bayangan(j.buat('JBT_Masjid', M['siluet']))
    _tanpa_bayangan(g.buat('JBT_Masjid_Garis', M['garis']), True)


def _billboard(M):
    cx, y, cz = 7.6, -14.6, 8.4
    rangka, garis = Jala(), Jala()
    rangka.kotak((cx, y - 0.1, cz), (6.3, 0.16, 3.3))
    garis.kotak((cx, y - 0.1, cz), (6.38, 0.24, 3.38), balik=True)
    for dx in (-2.2, 2.2):
        rangka.silinder((cx + dx, y - 0.15, 0.2), (cx + dx, y - 0.15, cz - 1.6), 0.12, 8)
    rangka.buat('JBT_Billboard_Rangka', M['struktur'])
    _tanpa_bayangan(garis.buat('JBT_Billboard_Garis', M['garis']), True)

    def bidang(nama, titik, mat, lapis):
        j = Jala()
        yy = y + 0.004 * lapis
        v = [(cx + px, yy, cz + pz) for px, pz in titik]
        # urutan dibalik bila perlu agar normal menghadap +Y
        luas = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(titik, titik[1:] + titik[:1]))
        idx = list(range(len(v)))
        if luas > 0:
            idx.reverse()
        j.tambah(v, [tuple(idx)])
        j.buat(nama, mat)

    persegi = lambda z0, z1: [(-3, z0), (3, z0), (3, z1), (-3, z1)]
    bidang('JBT_Billboard_LangitAtas', persegi(0.3, 1.5), M['bb_atas'], 1)
    bidang('JBT_Billboard_LangitBawah', persegi(-1.5, 0.3), M['bb_bawah'], 1)
    matahari = [(0.85 * math.cos(math.pi * i / 16), -0.55 + 0.85 * math.sin(math.pi * i / 16))
                for i in range(17)]
    bidang('JBT_Billboard_Matahari', matahari, M['bb_surya'], 2)
    bukit = [(-3, -1.5), (3, -1.5), (3, -0.6), (1.6, -0.25), (0.2, -0.75),
             (-1.4, -0.35), (-3, -0.8)]
    bidang('JBT_Billboard_Bukit', bukit, M['bb_bukit'], 3)


def _jalanan(M, rng):
    pohon_batang, daun = Jala(), Jala()
    for x in (-33, -24, -14, -9, 12, 18, 25, 34):
        for y in (-10.0, 10.0):
            px = x + rng.uniform(-0.8, 0.8)
            pohon_batang.silinder((px, y, 0.2), (px, y, 2.4), 0.16, 8)
            for dx, dz, r in ((0, 3.2, 1.25), (-0.75, 2.75, 0.85), (0.8, 2.85, 0.9)):
                daun.bola((px + dx, y, dz), (r, r, r * 0.85), 12, 8)
    pohon_batang.buat('JBT_Pohon_Batang', M['siluet'])
    daun.buat('JBT_Pohon_Daun', M['daun'])

    tiang, kepala = Jala(), Jala()
    n = 0
    for x in (-28, -17, -6, 6, 17, 28):
        sisi = 1 if n % 2 else -1
        y = sisi * 8.6
        ujung = sisi * 7.2
        tiang.silinder((x, y, 0.2), (x, y, 6.4), 0.09, 8)
        tiang.silinder((x, y, 6.35), (x, ujung, 6.55), 0.06, 6)
        kepala.kotak((x, ujung, 6.48), (0.28, 0.5, 0.14))
        _lampu(f'JBT_LampuJalan_{n}', 'POINT', (x, ujung, 6.25), 130, (1.0, 0.48, 0.13))
        n += 1
    tiang.buat('JBT_Tiang_Lampu', M['struktur'])
    kepala.buat('JBT_Kepala_Lampu', M['lampu_jalan'])


def _langit_dan_cahaya(M):
    j = Jala()
    j.bola((0, 0, 0), (160, 160, 160), 48, 24)
    j.f = [f[::-1] for f in j.f]
    _tanpa_bayangan(j.buat('JBT_Langit', M['langit']), True)

    sc = bpy.context.scene
    w = bpy.data.worlds.get('JBT_Dunia') or bpy.data.worlds.new('JBT_Dunia')
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.075, 0.095, 0.14, 1)
    bg.inputs['Strength'].default_value = 0.9
    sc.world = w
    sc.view_settings.view_transform = 'Standard'

    s = _lampu('JBT_Matahari', 'SUN', (0, -30, 10), 2.0, (1.0, 0.40, 0.14),
               rot=(0.2, 1.0, -0.17))
    s.data.angle = math.radians(3)
    f = _lampu('JBT_Isi', 'SUN', (0, 10, 20), 0.35, (0.45, 0.55, 0.80),
               rot=(-0.3, -0.6, -0.75))
    f.data.use_shadow = False


# ---------------- API ----------------
def buat_jembatan_barat():
    global _col
    rng = random.Random(540)
    _semua.clear()

    _col = bpy.data.collections.get('JEMBATAN')
    if _col is None:
        _col = bpy.data.collections.new('JEMBATAN')
    if _col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(_col)
    for o in list(_col.objects):
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if data is not None and data.users == 0:
            bpy.data.batch_remove([data])

    M = {
        'lantai': _mat_diamond(),
        'langit': _mat_langit(),
        'dinding': _mat_dinding(),
        'garis': _mat_garis(),
        'struktur': _mat('JBT_Struktur', (0.018, 0.022, 0.028), 0.7, 0.3),
        'pipa': _mat('JBT_Pipa', (0.06, 0.07, 0.085), 0.45, 0.6),
        'kertas': _mat('JBT_Kertas', (0.55, 0.52, 0.46), 0.9),
        'tinta': _mat('JBT_Tinta', (0.012, 0.012, 0.015), 0.9),
        'tanah': _mat('JBT_Tanah', (0.012, 0.010, 0.010), 1.0),
        'aspal': _mat('JBT_Aspal', (0.005, 0.005, 0.006), 0.8),
        'trotoar': _mat('JBT_Trotoar', (0.065, 0.055, 0.050), 0.95),
        'marka': _mat('JBT_Marka', (0.30, 0.28, 0.22), 0.8),
        'siluet': _mat('JBT_Siluet', (0.016, 0.012, 0.012), 1.0),
        'jendela': _mat('JBT_JendelaNyala', (0.05, 0.025, 0.008), 0.8,
                        emisi=(1.0, 0.56, 0.11), kuat=1.3),
        'kaca': _mat('JBT_Kaca', (0.008, 0.012, 0.019), 0.35),
        'ban': _mat('JBT_Ban', (0.006, 0.006, 0.006), 0.95),
        'daun': _mat('JBT_Daun', (0.008, 0.018, 0.012), 1.0),
        'lampu_jalan': _mat('JBT_LampuOranye', (0.1, 0.04, 0.01), 0.5,
                            emisi=(1.0, 0.42, 0.07), kuat=5.0),
        'lampu_depan': _mat('JBT_LampuDepan', (0.3, 0.27, 0.2), 0.4,
                            emisi=(1.0, 0.85, 0.55), kuat=1.6),
        'lampu_rem': _mat('JBT_LampuRem', (0.08, 0.005, 0.005), 0.4,
                          emisi=(1.0, 0.03, 0.01), kuat=1.2),
        # billboard pudar, warna senada fajar
        'bb_atas': _mat('JBT_BB_Atas', (0.040, 0.034, 0.048), 1.0,
                        emisi=(0.040, 0.034, 0.048), kuat=0.35),
        'bb_bawah': _mat('JBT_BB_Bawah', (0.11, 0.055, 0.048), 1.0,
                         emisi=(0.11, 0.055, 0.048), kuat=0.35),
        'bb_surya': _mat('JBT_BB_Surya', (0.26, 0.11, 0.045), 1.0,
                         emisi=(0.26, 0.11, 0.045), kuat=0.35),
        'bb_bukit': _mat('JBT_BB_Bukit', (0.030, 0.022, 0.026), 1.0),
    }
    cat = [_mat(f'JBT_Cat_{i}', c, 0.45, 0.2) for i, c in enumerate(
        [(0.10, 0.018, 0.014), (0.014, 0.035, 0.085), (0.19, 0.19, 0.20),
         (0.028, 0.030, 0.033)])]

    _langit_dan_cahaya(M)
    _jembatan(M)
    _jalan(M)
    posisi = [(-11, 2), (7.5, 2), (-3, 6), (18, 6), (12, -2), (-17, -2), (4, -6)]
    for i, (x, y) in enumerate(posisi):
        _mobil(M, i, x, y, cat[i % len(cat)])
    _gedung(M, rng)
    _masjid(M)
    _billboard(M)
    _jalanan(M, rng)

    return {'dek_z': DEK_Z, 'semua': list(_semua)}


if __name__ == "__main__":
    buat_jembatan_barat()
