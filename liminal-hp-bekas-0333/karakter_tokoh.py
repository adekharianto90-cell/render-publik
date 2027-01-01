import bpy, bmesh, math, os
from mathutils import Vector, Matrix

# ================= PENGATURAN =================
PAKAI_CYCLES = False      # True bila EEVEE gagal (mis. render tanpa GPU)
ANIMASI = False           # True = buat demo animasi 120 frame
OUTPUT = os.path.join(os.path.expanduser("~"), "karakter_chibi.png")
rad = math.radians

# ================= MATERIAL ===================
_cache = {}

def linear(c):
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)

def bahan(rgb, kasar=0.65, skala=45.0, bump=0.08, emisi=0.0, ao=True):
    key = (tuple(rgb), kasar, skala, bump, emisi, ao)
    if key in _cache:
        return _cache[key]
    m = bpy.data.materials.new("mat_%03d" % len(_cache))
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    warna = linear(rgb)
    bsdf.inputs['Base Color'].default_value = warna
    bsdf.inputs['Roughness'].default_value = kasar
    # ===== 5 ISTILAH PATEN (nyata terlihat, bukan cuma nama) =====
    # 1) Procedural Noise: noise mengubah WARNA dasar (bercak gelap-terang
    #    terbaca di batu/lantai/tembok/aspal/beton), bukan cuma bump halus.
    # 2) Bump Mapping: noise yang sama jadi tinggi permukaan (ukiran beton/
    #    batu, serat kain pada skala halus) dengan distance besar.
    # 3) Roughness Map: noise -> ramp -> Roughness, jadi kilap tidak rata:
    #    logam (kasar rendah) kinclong berbercak, kain (kasar tinggi) kusam.
    # 4) Ambient Occlusion: node AO jarak lebar, celah + bawah kaki gelap.
    # 5) Directional Shadow: matahari sudut kecil di scene (buat_stills).
    tc = nt.nodes.new('ShaderNodeTexCoord')
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = skala
    noise.inputs['Detail'].default_value = 6.0
    noise.inputs['Roughness'].default_value = 0.75
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    if bump > 0:
        # warna berbercak: campur warna gelap (x0.62) dan terang (x1.18)
        ramp_w = nt.nodes.new('ShaderNodeValToRGB')
        gelap = tuple(min(1.0, v * 0.58) for v in warna[:3]) + (1.0,)
        terang = tuple(min(1.0, v * 1.22 + 0.03) for v in warna[:3]) + (1.0,)
        ramp_w.color_ramp.elements[0].position = 0.25
        ramp_w.color_ramp.elements[0].color = gelap
        ramp_w.color_ramp.elements[1].position = 0.75
        ramp_w.color_ramp.elements[1].color = terang
        nt.links.new(noise.outputs['Fac'], ramp_w.inputs['Fac'])
        sumber_warna = ramp_w.outputs['Color']
        # Roughness Map dari noise yang sama
        ramp_r = nt.nodes.new('ShaderNodeValToRGB')
        lo = max(0.03, kasar - 0.28); hi = min(1.0, kasar + 0.18)
        ramp_r.color_ramp.elements[0].color = (lo, lo, lo, 1.0)
        ramp_r.color_ramp.elements[1].color = (hi, hi, hi, 1.0)
        nt.links.new(noise.outputs['Fac'], ramp_r.inputs['Fac'])
        nt.links.new(ramp_r.outputs['Color'], bsdf.inputs['Roughness'])
        # Bump Mapping kuat
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = min(1.0, bump * 2.2)
        bp.inputs['Distance'].default_value = 0.06
        nt.links.new(noise.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    else:
        sumber_warna = None
    if ao:  # Ambient Occlusion: gelap di celah + bawah kaki/pangkal
        n_ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
        n_ao.inputs['Distance'].default_value = 0.45
        if sumber_warna is not None:
            nt.links.new(sumber_warna, n_ao.inputs['Color'])
        else:
            n_ao.inputs['Color'].default_value = warna
        nt.links.new(n_ao.outputs['Color'], bsdf.inputs['Base Color'])
    elif sumber_warna is not None:
        nt.links.new(sumber_warna, bsdf.inputs['Base Color'])
    if emisi > 0:
        nama = 'Emission Color' if 'Emission Color' in bsdf.inputs else 'Emission'
        bsdf.inputs[nama].default_value = warna
        bsdf.inputs['Emission Strength'].default_value = emisi
    _cache[key] = m
    return m


# ================= PEMBUAT BENTUK =============
def pasang(ob, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = parent
    ob.location = loc
    ob.rotation_euler = rot
    return ob

def sendi(nama, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(nama, None)
    e.empty_display_size = 0.05
    return pasang(e, parent, loc)

def jadi_objek(nama, me, mat, parent, loc, rot):
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return pasang(bpy.data.objects.new(nama, me), parent, loc, rot)

def bola(nama, r, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0),
         saring=None, ubah=None, tebal=0.0, seg=40):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    if saring:  # buang titik yang tidak lolos (rambut, helm)
        buang = [v for v in bm.verts if not saring(v.co)]
        bmesh.ops.delete(bm, geom=buang, context='VERTS')
    for v in bm.verts:
        if ubah:
            ubah(v.co)
        v.co.x *= r[0]; v.co.y *= r[1]; v.co.z *= r[2]
    me = bpy.data.meshes.new(nama)
    bm.to_mesh(me); bm.free()
    ob = jadi_objek(nama, me, mat, parent, loc, rot)
    if tebal:
        s = ob.modifiers.new("tebal", 'SOLIDIFY')
        s.thickness = tebal
        s.offset = 1.0
    return ob

def lathe(nama, profil, mat, parent=None, loc=(0, 0, 0), sudut=(0, 360),
          tutup=True, tebal=0.0, n=48):
    """profil = [(z, rx, ry)] dari bawah ke atas. Depan karakter = 270 derajat."""
    penuh = sudut[1] - sudut[0] >= 360
    kol = n if penuh else n + 1
    vs, fs = [], []
    for z, rx, ry in profil:
        for i in range(kol):
            a = rad(sudut[0] + (sudut[1] - sudut[0]) * i / n)
            vs.append((rx * math.cos(a), ry * math.sin(a), z))
    for j in range(len(profil) - 1):
        for i in range(n):
            a, b = j * kol + i, j * kol + (i + 1) % kol
            fs.append((a, b, b + kol, a + kol))
    if tutup and penuh:
        fs.append(tuple(reversed(range(kol))))
        fs.append(tuple(range((len(profil) - 1) * kol, len(profil) * kol)))
    me = bpy.data.meshes.new(nama)
    me.from_pydata(vs, [], fs); me.update()
    ob = jadi_objek(nama, me, mat, parent, loc, (0, 0, 0))
    if tebal:
        s = ob.modifiers.new("tebal", 'SOLIDIFY')
        s.thickness = tebal
        s.offset = 1.0
    return ob


def kapsul(nama, r1, r2, panjang, mat, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Batang membulat dari titik sendi ke arah -Z. Ujungnya = bola di pivot."""
    profil, k = [], 8
    for i in range(k + 1):
        t = -math.pi / 2 + (math.pi / 2) * i / k
        rr = max(r2 * math.cos(t), 0.0005)
        profil.append((-panjang + r2 * math.sin(t), rr, rr))
    for i in range(k + 1):
        t = (math.pi / 2) * i / k
        rr = max(r1 * math.cos(t), 0.0005)
        profil.append((r1 * math.sin(t), rr, rr))
    ob = lathe(nama, profil, mat, parent, loc, n=24)
    ob.rotation_euler = rot
    return ob


def garis(nama, titik, tebal, mat, parent=None, loc=(0, 0, 0)):
    cu = bpy.data.curves.new(nama, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = tebal
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(titik) - 1)
    for p, t in zip(sp.points, titik):
        p.co = (t[0], t[1], t[2], 1.0)
    cu.materials.append(mat)
    return pasang(bpy.data.objects.new(nama, cu), parent, loc)

# ================= MULUT (RONGGA) =============
# Ukuran relatif terhadap radius kepala R:
# w = setengah lebar, atas/bawah = tinggi bukaan, lengkung (+ = sudut naik),
# dalam = kedalaman rongga, gelombang = getaran bibir
BENTUK_MULUT = {
    'tutup':     dict(w=0.18, atas=0.012, bawah=0.022, lengkung=0.02,  dalam=0.14, gelombang=0.0),
    'senyum':    dict(w=0.25, atas=0.030, bawah=0.070, lengkung=0.11,  dalam=0.18, gelombang=0.0),
    'kaget':     dict(w=0.13, atas=0.120, bawah=0.140, lengkung=0.0,   dalam=0.30, gelombang=0.0),
    'marah':     dict(w=0.23, atas=0.040, bawah=0.040, lengkung=-0.12, dalam=0.18, gelombang=0.0),
    'menangis':  dict(w=0.23, atas=0.075, bawah=0.100, lengkung=-0.11, dalam=0.24, gelombang=0.022),
    'menangis2': dict(w=0.21, atas=0.060, bawah=0.120, lengkung=-0.10, dalam=0.24, gelombang=-0.022),
    'tertawa':   dict(w=0.33, atas=0.045, bawah=0.280, lengkung=0.0,   dalam=0.30, gelombang=0.0),
    'buka':      dict(w=0.19, atas=0.085, bawah=0.140, lengkung=0.02,  dalam=0.26, gelombang=0.0),
    'bulat':     dict(w=0.11, atas=0.075, bawah=0.100, lengkung=0.0,   dalam=0.26, gelombang=0.0),
}
MULUT_Z = -0.46     # tinggi pusat mulut (x R)

def tengah_mulut(b, u):
    return MULUT_Z + b['lengkung'] * (u * u - 0.5) + b['gelombang'] * math.sin(3 * math.pi * u)

def titik_rongga(k, b, n=24, m=32):
    """Tabung tertutup yang mengikuti lengkung permukaan wajah."""
    R, vs = k.R, []
    for i in range(n + 1):
        u = -math.cos(math.pi * i / n)
        lancip = math.sqrt(1 - 0.97 * u * u)
        x, zc = u * b['w'] * R, tengah_mulut(b, u) * R
        luar, dalam = 0.12 * R, b['dalam'] * R
        for j in range(m):
            a = 2 * math.pi * j / m
            sa, ca = math.sin(a), math.cos(a)
            tinggi = (b['atas'] if sa >= 0 else b['bawah']) * R
            z = zc + math.copysign(abs(sa) ** 0.7, sa) * tinggi * lancip
            y = k.muka(x, z).y + (dalam - luar) / 2 + (dalam + luar) / 2 * ca
            vs.append(Vector((x, y, k.pusat + z)))
    return vs

def data_lidah(k, b):
    """Posisi dan ukuran lidah: menempel di dasar rongga."""
    R = k.R
    lantai = tengah_mulut(b, 0) - b['bawah']
    rz = 0.45 * b['bawah'] + 0.006
    z = lantai + 0.45 * rz
    pos = k.muka(0, z * R) + Vector((0, 0.12 * R, 0))
    ukuran = Vector((0.58 * b['w'], 0.07, rz)) * R
    return pos, ukuran

def buat_mulut(k, nm):
    gelap = bahan((0.20, 0.025, 0.045), 1.0, bump=0, ao=False)
    lidah = bahan((0.96, 0.36, 0.43), 0.45, 70, 0.1, emisi=0.12, ao=False)

    n, m = 24, 32
    dasar = titik_rongga(k, BENTUK_MULUT['tutup'], n, m)
    faces = []
    for i in range(n):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            faces.append((a, b, b + m, a + m))
    faces.append(tuple(range(m)))
    faces.append(tuple(range(n * m, (n + 1) * m)))
    me = bpy.data.meshes.new(nm + "_rongga")
    me.from_pydata(dasar, [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])   # normal wajib keluar
    bm.to_mesh(me); bm.free()
    cutter = jadi_objek(nm + "_rongga", me, gelap, k.kepala, (0, 0, 0), (0, 0, 0))

    cutter.shape_key_add(name="tutup", from_mix=False)
    k.kunci = {}
    for nama, b in BENTUK_MULUT.items():
        if nama == 'tutup':
            continue
        kb = cutter.shape_key_add(name=nama, from_mix=False)
        for i, co in enumerate(titik_rongga(k, b, n, m)):
            kb.data[i].co = co
        k.kunci[nama] = kb

    # disembunyikan dari render, tetapi tetap dihitung untuk boolean
    cutter.hide_render = True
    cutter.display_type = 'WIRE'
    cutter.hide_set(True)

    bl = k.mesh_kepala.modifiers.new("mulut", 'BOOLEAN')
    bl.operation = 'DIFFERENCE'
    bl.solver = 'EXACT'
    bl.object = cutter
    try:
        bl.material_mode = 'TRANSFER'     # dinding rongga memakai warna gelap
    except (AttributeError, TypeError):
        k.mesh_kepala.data.materials.append(gelap)
    es = k.mesh_kepala.modifiers.new("tepi_tajam", 'EDGE_SPLIT')
    es.split_angle = rad(50)

    k.lidah = bola(nm + "_lidah", (1, 1, 1), lidah, k.kepala)
    k.data_lidah = {nama: data_lidah(k, b) for nama, b in BENTUK_MULUT.items()}

def atur_mulut(k, bobot, frame=None):
    """bobot = {nama_bentuk: 0..1}; sisanya adalah bentuk 'tutup'."""
    for nama, kb in k.kunci.items():
        kb.value = bobot.get(nama, 0.0)
        if frame is not None:
            kb.keyframe_insert('value', frame=frame)
    pos0, uk0 = k.data_lidah['tutup']
    pos, uk = pos0.copy(), uk0.copy()
    for nama, v in bobot.items():
        p, s = k.data_lidah[nama]
        pos += (p - pos0) * v
        uk += (s - uk0) * v
    k.lidah.location, k.lidah.scale = pos, uk
    if frame is not None:
        k.lidah.keyframe_insert('location', frame=frame)
        k.lidah.keyframe_insert('scale', frame=frame)

def batas_mulut(x_rel):
    """Tepi atas & bawah gabungan SEMUA bentuk mulut pada posisi x (x R)."""
    atas, bawah = [], []
    for b in BENTUK_MULUT.values():
        if abs(x_rel) <= b['w']:
            u = x_rel / b['w']
            lancip = math.sqrt(1 - 0.97 * u * u)
            atas.append(tengah_mulut(b, u) + b['atas'] * lancip)
            bawah.append(tengah_mulut(b, u) - b['bawah'] * lancip)
    return (max(atas), min(bawah)) if atas else (None, None)

# ================= KARAKTER ===================
DEFAULT = dict(
    nama="chibi", kulit=(0.96, 0.74, 0.56),
    rambut="pendek", warna_rambut=(0.10, 0.07, 0.05),   # pendek/belah/jabrik/botak
    penutup=None,            # helm_kuning / helm_putih / topi_gelap / None
    kumis=False, jenggot=False, warna_kumis=(0.9, 0.9, 0.88),
    ekspresi="senyum",       # senyum/kaget/marah/tertawa/menangis
    pakaian="kaos",          # rompi_neon/rompi_oranye/kemeja_hijau/kaos
    warna_kaos=(0.20, 0.35, 0.65),
    celana=(0.16, 0.19, 0.28), sepatu=(0.20, 0.11, 0.06),
    skala_kepala=1.0, tinggi=1.0, gemuk=1.0,
)

class Karakter:
    def __init__(self, cfg):
        self.cfg = cfg
        self.bahu, self.siku, self.tangan, self.jari = {}, {}, {}, {}
        self.paha, self.lutut, self.ankle, self.sepatu = {}, {}, {}, {}
        self.bobot_mulut = {}
        self.frame_mulut = None
        self.mata = {}

    # titik pada permukaan depan kepala (ruang sendi kepala)
    def muka(self, x, z, keluar=0.0):
        rx, ry, rz = self.radii
        q = max(0.02, 1 - (x / rx) ** 2 - (z / rz) ** 2)
        return Vector((x, -ry * math.sqrt(q) - keluar, self.pusat + z))

    def normal(self, p):
        rx, ry, rz = self.radii
        return Vector((p.x / rx**2, p.y / ry**2, (p.z - self.pusat) / rz**2)).normalized()

    def arah(self, p):
        return Vector((0, -1, 0)).rotation_difference(self.normal(p)).to_euler()

def buat_karakter(cfg):
    c = dict(DEFAULT); c.update(cfg)
    k = Karakter(c)
    g, t, nm = c['gemuk'], c['tinggi'], c['nama']
    R = 0.52 * c['skala_kepala']
    k.R = R
    k.L1 = k.L2 = 0.16 * t
    k.ankle_h = 0.09
    k.hip_z = k.ankle_h + k.L1 + k.L2
    k.torso_h = 0.42 * t
    k.a_atas, k.a_bawah = 0.22 * t, 0.20 * t
    w = k.w = 0.24 * g

    kulit = bahan(c['kulit'], 0.55, 60, 0.04)
    celana = bahan(c['celana'], 0.85, 90, 0.18)
    sepatu = bahan(c['sepatu'], 0.4, 30, 0.08)
    sol = bahan((0.08, 0.07, 0.07), 0.8)
    baju_rgb = (0.16, 0.50, 0.24) if c['pakaian'] == 'kemeja_hijau' else c['warna_kaos']
    baju = bahan(baju_rgb, 0.85, 80, 0.15)

    k.root = sendi(nm + "_root")
    k.pinggul = sendi(nm + "_pinggul", k.root, (0, 0, k.hip_z))
    k.pinggang = sendi(nm + "_pinggang", k.pinggul, (0, 0, 0.04))

    # ---- badan ----
    H = k.torso_h
    prof = [(-0.03, w * 0.92, w * 0.74), (H * 0.22, w * 1.08, w * 0.90),
            (H * 0.50, w * 1.00, w * 0.82), (H * 0.78, w * 0.90, w * 0.70),
            (H * 0.95, w * 0.62, w * 0.50), (H * 1.02, w * 0.25, w * 0.22)]
    lathe(nm + "_badan", prof, baju, k.pinggang)
    bola(nm + "_pantat", (w * 0.93, w * 0.75, 0.10), celana, k.pinggul, (0, 0, 0.01))
    lathe(nm + "_sabuk", [(-0.005, w * 0.97, w * 0.79), (0.04, w * 0.99, w * 0.81)],
          sol, k.pinggang, tutup=False, tebal=0.008)

    if c['pakaian'].startswith('rompi'):
        neon = c['pakaian'] == 'rompi_neon'
        rgb = (0.66, 1.0, 0.08) if neon else (1.0, 0.45, 0.04)
        rompi = bahan(rgb, 0.7, 120, 0.2, 0.12)
        pantul = bahan((0.90, 0.94, 0.95), 0.25, 200, 0.05, 1.6, ao=False)
        buka = (288, 612)
        lathe(nm + "_rompi", [(z, x + 0.014, y + 0.014) for z, x, y in prof[1:5]],
              rompi, k.pinggang, sudut=buka, tebal=0.012)
        for z0, i in ((H * 0.30, 1), (H * 0.62, 2)):
            _, x, y = prof[i]
            lathe(nm + "_pantul", [(z0, x + 0.031, y + 0.031), (z0 + 0.035, x + 0.029, y + 0.029)],
                  pantul, k.pinggang, sudut=buka, tebal=0.006)
    elif c['pakaian'] == 'kemeja_hijau':
        kancing = bahan((0.93, 0.93, 0.86), 0.3)
        for s in (-1, 1):
            bola(nm + "_kerah", (0.075, 0.018, 0.035), baju, k.pinggang,
                 (s * 0.065, -w * 0.62, H * 0.90), (rad(-30), s * rad(28), 0))
        for z, y in ((H * 0.22, 0.90), (H * 0.50, 0.82), (H * 0.74, 0.73)):
            bola(nm + "_kancing", (0.016, 0.012, 0.016), kancing, k.pinggang, (0, -w * y - 0.004, z))

    # ---- kaki ----
    r_kaki = 0.083 * math.sqrt(g)
    for s in (-1, 1):
        hx = s * max(0.115 * g, r_kaki + 0.02)
        k.paha[s] = sendi(nm + "_paha", k.pinggul, (hx, 0, 0))
        kapsul(nm + "_paha_m", r_kaki, r_kaki * 0.92, k.L1, celana, k.paha[s])
        k.lutut[s] = sendi(nm + "_lutut", k.paha[s], (0, 0, -k.L1))
        kapsul(nm + "_betis_m", r_kaki * 0.92, r_kaki * 0.82, k.L2, celana, k.lutut[s])
        k.ankle[s] = sendi(nm + "_ankle", k.lutut[s], (0, 0, -k.L2))

        def ratakan(v):
            v.z = max(v.z, -0.45)
        rz = 0.085
        k.sepatu[s] = bola(nm + "_sepatu", (0.092, 0.14, rz), sepatu, k.ankle[s],
                           (0, -0.04, -k.ankle_h + 0.45 * rz), ubah=ratakan)

    # ---- lengan dan jari ----
    r_l = 0.055 * math.sqrt(g)
    for s in (-1, 1):
        k.bahu[s] = sendi(nm + "_bahu", k.pinggang, (s * (w * 0.90 + r_l * 0.6), 0, H - 0.09))
        kapsul(nm + "_lengan_atas", r_l * 1.12, r_l, k.a_atas, baju, k.bahu[s])
        k.siku[s] = sendi(nm + "_siku", k.bahu[s], (0, 0, -k.a_atas))
        kapsul(nm + "_lengan_bawah", r_l, r_l * 0.78, k.a_bawah, kulit, k.siku[s])
        h = k.tangan[s] = sendi(nm + "_pergelangan", k.siku[s], (0, 0, -k.a_bawah))
        bola(nm + "_telapak", (0.036, 0.064, 0.060), kulit, h, (0, 0, -0.045))
        k.jari[s] = []
        for i, y in enumerate((-0.040, 0.0, 0.040)):      # 0 = telunjuk
            j = sendi(nm + "_jari%d" % i, h, (0, y, -0.085))
            kapsul(nm + "_jari_m", 0.021, 0.019, 0.055, kulit, j)
            k.jari[s].append(j)
        jempol = sendi(nm + "_jempol", h, (-s * 0.008, -0.052, -0.035))
        kapsul(nm + "_jempol_m", 0.025, 0.021, 0.048, kulit, jempol, rot=(rad(-48), 0, 0))

    # ---- kepala ----
    leher = sendi(nm + "_leher", k.pinggang, (0, 0, H))
    kapsul(nm + "_leher_m", 0.075 * g, 0.075 * g, 0.07, kulit, leher, (0, 0, 0.03))
    k.kepala = sendi(nm + "_kepala", leher)
    k.radii = Vector((R * 1.06, R * 0.97, R))
    k.pusat = R * 0.95
    P = (0, 0, k.pusat)
    k.mesh_kepala = bola(nm + "_kepala_m", tuple(k.radii), kulit, k.kepala, P, seg=96)
    for s in (-1, 1):
        bola(nm + "_telinga", (R * 0.10, R * 0.13, R * 0.19), kulit, k.kepala,
             (s * R * 1.05, 0, k.pusat - R * 0.05))

    # mata besar
    putih = bahan((0.98, 0.98, 0.97), 0.25, bump=0, emisi=0.08)
    hitam = bahan((0.02, 0.02, 0.025), 0.15, bump=0, ao=False)
    kilau = bahan((1, 1, 1), 0.1, bump=0, emisi=1.3, ao=False)
    for s in (-1, 1):
        p = k.muka(s * R * 0.34, R * 0.04, -R * 0.015)
        m = sendi(nm + "_mata", k.kepala, p)
        m.rotation_euler = k.arah(p)
        k.mata[s] = m
        a, d, b = R * 0.24, R * 0.09, R * 0.27
        bola(nm + "_putih", (a, d, b), putih, m)
        bola(nm + "_pupil", (a * 0.45, d * 0.40, b * 0.48), hitam, m, (-s * a * 0.06, -d * 0.85, 0))
        bola(nm + "_kilau", (a * 0.13, d * 0.12, b * 0.13), kilau, m, (a * 0.08, -d * 1.25, b * 0.17))

    bola(nm + "_hidung", (R * 0.07, R * 0.07, R * 0.055), kulit, k.kepala, k.muka(0, -R * 0.17, R * 0.01))

    # alis (pivot di tengah supaya bisa miring)
    warna_alis = bahan(c['warna_kumis'] if c['kumis'] else c['warna_rambut'], 0.8)
    k.alis = {}
    for s in (-1, 1):
        pusat_alis = k.muka(s * R * 0.34, R * 0.35, R * 0.035)
        titik = []
        for i in range(7):
            u = -1 + i / 3
            q = k.muka(s * R * 0.34 + u * R * 0.15, R * (0.35 + 0.025 * (1 - u * u)), R * 0.035)
            titik.append(q - pusat_alis)
        k.alis[s] = garis(nm + "_alis", titik, R * 0.028, warna_alis, k.kepala, pusat_alis)
        k.alis[s]["dasar"] = list(pusat_alis)

    # ---- mulut: rongga sungguhan + lidah ----
    buat_mulut(k, nm)

    # air mata
    air = bahan((0.45, 0.78, 1.0), 0.05, bump=0, emisi=0.6, ao=False)
    k.air = []
    for s in (-1, 1):
        p = k.muka(s * R * 0.39, -R * 0.29, R * 0.03)
        ob = bola(nm + "_airmata", (R * 0.05, R * 0.04, R * 0.085), air, k.kepala, p, k.arah(p))
        k.air.append(ob)

    # ---- kumis dan jenggot: posisinya dihitung di LUAR semua bentuk mulut ----
    bulu = bahan(c['warna_kumis'], 0.9, 55, 0.5)
    if c['kumis']:
        tebal = 0.036
        for s in (-1, 1):
            pts, z = [], None
            for u in (0.01, 0.05, 0.09, 0.13, 0.17, 0.21, 0.25, 0.29, 0.33, 0.37):
                atas, _ = batas_mulut(u)
                z = atas + tebal + 0.018 if atas is not None else z - 0.03
                pts.append(k.muka(s * R * u, R * z, R * 0.035))
            garis(nm + "_kumis", pts, R * tebal, bulu, k.kepala)
    if c['jenggot']:
        r_j = 0.082
        for i in range(15):
            x = -0.56 + 1.12 * i / 14
            z = -0.80 + 0.90 * x * x
            for dx in (-r_j, -r_j / 2, 0, r_j / 2, r_j):   # periksa seluruh lebar bulatan
                _, bawah = batas_mulut(x + dx)
                if bawah is not None:
                    z = min(z, bawah - r_j - 0.025)
            z = max(z, -0.90)
            bola(nm + "_jenggot", (R * r_j, R * 0.07, R * r_j), bulu, k.kepala, k.muka(R * x, R * z))

    # ---- rambut ----
    rambut = bahan(c['warna_rambut'], 0.8, 35, 0.45)
    if c['rambut'] != 'botak':
        def batas(v):
            turun = max(0.0, min(1.0, (0.5 - v.y) / 1.2))
            return v.z > -0.25 + 0.83 * turun
        bola(nm + "_rambut", tuple(k.radii * 1.015), rambut, k.kepala, P,
             saring=batas, tebal=R * 0.025, seg=64)
        if not c['penutup']:
            if c['rambut'] == 'jabrik':
                for x in (-0.45, -0.22, 0, 0.22, 0.45):
                    bola(nm + "_jambul", (R * 0.11, R * 0.11, R * 0.27), rambut, k.kepala,
                         (R * x, -R * 0.25, k.pusat + R * (0.99 - 0.3 * x * x)), (rad(20), x, 0))
            elif c['rambut'] == 'belah':
                for s in (-1, 1):
                    bola(nm + "_poni", (R * 0.45, R * 0.28, R * 0.18), rambut, k.kepala,
                         (s * R * 0.30, -R * 0.55, k.pusat + R * 0.76), (0, s * rad(24), 0))

    # ---- penutup kepala ----
    tutup = c['penutup']
    if tutup:
        rgb = {'helm_kuning': (1.0, 0.80, 0.05), 'helm_putih': (0.95, 0.95, 0.93),
               'topi_gelap': (0.10, 0.13, 0.17)}[tutup]
        helm = tutup.startswith('helm')
        mat = bahan(rgb, 0.25 if helm else 0.9, 90, 0.02 if helm else 0.25)
        s_h, potong = 1.085, 0.40 if helm else 0.45
        bola(nm + "_kubah", tuple(k.radii * s_h), mat, k.kepala, P,
             saring=lambda v: v.z > potong / s_h, tebal=R * 0.035, seg=72)
        z = k.pusat + R * (potong + 0.02)
        e = math.sqrt(1 - (potong / s_h) ** 2) * s_h
        if helm:
            lathe(nm + "_bibir_helm",
                  [(z - R * 0.025, R * 1.06 * (e + 0.11), R * 0.97 * (e + 0.11)),
                   (z + R * 0.025, R * 1.06 * (e + 0.08), R * 0.97 * (e + 0.08)),
                   (z + R * 0.035, R * 1.06 * (e - 0.02), R * 0.97 * (e - 0.02))],
                  mat, k.kepala, tutup=False, tebal=R * 0.02)
            pts = []
            for i in range(21):
                a = rad(35 + 110 * i / 20)
                pts.append((0, R * 0.97 * 1.12 * math.cos(a), k.pusat + R * 1.12 * math.sin(a)))
            garis(nm + "_punggung_helm", pts, R * 0.055, mat, k.kepala)
        else:
            bola(nm + "_lidah_topi", (R * 0.55, R * 0.38, R * 0.045), mat, k.kepala,
                 (0, -R * 0.97 * e - R * 0.15, z + R * 0.02), (rad(-6), 0, 0))

    set_ekspresi(k, c['ekspresi'])
    terapkan_pose(k, pose_berdiri(k))
    return k

# ================= EKSPRESI ===================
def tampil(ob, ya, frame=None):
    ob.hide_render = ob.hide_viewport = not ya
    if frame is not None:
        ob.keyframe_insert('hide_render', frame=frame)
        ob.keyframe_insert('hide_viewport', frame=frame)

def set_ekspresi(k, nama, frame=None):
    # tahan ekspresi lama sampai 3 frame sebelum berganti
    if frame is not None and k.frame_mulut is not None and frame - 3 > k.frame_mulut:
        atur_mulut(k, k.bobot_mulut, frame - 3)
        for al in k.alis.values():
            al.keyframe_insert('location', frame=frame - 3)
            al.keyframe_insert('rotation_euler', frame=frame - 3)
    k.bobot_mulut = {nama: 1.0}
    atur_mulut(k, k.bobot_mulut, frame)
    if frame is not None:
        k.frame_mulut = frame
    for ob in k.air:
        tampil(ob, nama == 'menangis', frame)
    miring = {'marah': -22, 'menangis': 20, 'kaget': 4}.get(nama, 0)
    naik = k.R * 0.035 if nama in ('kaget', 'tertawa') else 0
    for s, al in k.alis.items():
        al.location = Vector(al["dasar"]) + Vector((0, -naik * 0.5, naik))
        al.rotation_euler = (0, s * rad(miring), 0)   # marah: ujung dalam turun
        if frame is not None:
            al.keyframe_insert('location', frame=frame)
            al.keyframe_insert('rotation_euler', frame=frame)

# ================= RIG: IK LENGAN =============
def ik_lengan(k, s, target, arah_siku):
    """Siku = engsel satu arah (sudut selalu >= 0), tidak mungkin terbalik."""
    S = k.bahu[s].location.copy()
    a, b = k.a_atas, k.a_bawah
    d = Vector(target) - S
    jarak = max(abs(a - b) + 0.01, min(d.length, (a + b) * 0.9995))
    u = d.normalized()
    p = Vector(arah_siku)
    p = p - u * p.dot(u)
    if p.length < 1e-4:
        p = u.orthogonal()
    p.normalize()
    cos_a = max(-1, min(1, (a * a + jarak * jarak - b * b) / (2 * a * jarak)))
    E = S + (u * cos_a + p * math.sqrt(1 - cos_a * cos_a)) * a
    e1 = (E - S).normalized()
    e2 = (S + u * jarak - E).normalized()
    f = e2 - e1 * e2.dot(e1)
    if f.length < 1e-4:
        f = -p - e1 * (-p).dot(e1)
    f.normalize()
    Y, Z = -f, -e1
    X = Y.cross(Z)
    M = Matrix((X, Y, Z)).transposed()
    ob = k.bahu[s]
    ob.rotation_euler = M.to_euler('XYZ', ob.rotation_euler)
    k.siku[s].rotation_euler = (-e1.angle(e2), 0, 0)

def jari(k, s, gaya):
    tekuk = {'buka': (8, 10, 12), 'kepal': (85, 90, 90), 'tunjuk': (0, 90, 95)}[gaya]
    for j, a in zip(k.jari[s], tekuk):
        j.rotation_euler = (0, s * rad(a), 0)

# ================= POSE =======================
def lengan_santai(k, s):
    S = k.bahu[s].location
    L = (k.a_atas + k.a_bawah) * 0.97
    x = s * (k.w * 1.08 + 0.11)
    dx = min(abs(x - S.x), L * 0.8)
    return ((x, -0.02, S.z - math.sqrt(L * L - dx * dx)), (s * 0.6, 0.8, 0), 'buka')

def pose_berdiri(k):
    return dict(pinggang=(0, 0, 0), kepala=(0, 0, 0),
                lengan={s: lengan_santai(k, s) for s in (-1, 1)},
                kaki={s: (0, 0, 0) for s in (-1, 1)})

def pose_menunjuk(k, s=-1, samping=0.25):
    p = pose_berdiri(k)
    d = Vector((s * samping, -1, 0.08)).normalized()
    p['lengan'][s] = (k.bahu[s].location + d * (k.a_atas + k.a_bawah), (s, 0, -1), 'tunjuk')
    p['pinggang'] = (6, 0, 0)
    return p

def pose_tangan_ke_kepala(k):
    p = pose_berdiri(k)
    leher = Vector((0, 0, k.torso_h))
    for s in (-1, 1):
        n = Vector((s * 0.82, -0.30, -0.48)).normalized()
        permukaan = Vector((n.x * k.radii.x, n.y * k.radii.y, k.pusat + n.z * k.radii.z))
        p['lengan'][s] = (leher + permukaan + n * 0.09, (s, 0.2, -0.6), 'buka')
    p['kepala'] = (-6, 0, 0)
    return p

def pose_tertawa(k, bungkuk=28):
    p = pose_berdiri(k)
    for s in (-1, 1):
        p['lengan'][s] = ((s * 0.10, -k.w * 0.90 - 0.09, k.torso_h * 0.30), (s, 0.2, 0), 'buka')
    p['pinggang'] = (bungkuk, 0, 0)
    p['kepala'] = (-bungkuk * 0.45, 7, 0)
    p['kaki'] = {s: (bungkuk * 0.4, bungkuk * 0.8, 0) for s in (-1, 1)}
    return p

def pose_jalan(k, fase, ayun=32):
    p = pose_berdiri(k)
    for s in (-1, 1):
        f = fase + (0 if s == 1 else math.pi)
        angkat = max(0.0, math.cos(f))           # fase mengayun ke depan
        p['kaki'][s] = (ayun * math.sin(f), 6 + 70 * angkat, -12 * angkat)
        sudut = rad(-35 * math.sin(f))           # lengan berlawanan dengan kaki
        S = k.bahu[s].location
        L = (k.a_atas + k.a_bawah) * 0.93
        x = s * (k.w * 1.08 + 0.12)
        p['lengan'][s] = ((x, -L * math.sin(sudut), S.z - L * math.cos(sudut)), (s * 0.3, 1, 0), 'buka')
    p['pinggang'] = (7, 0, 4 * math.sin(fase))
    p['kepala'] = (-3, 3 * math.sin(fase), -4 * math.sin(fase))
    return p

def jepit(v, lo, hi):
    return max(lo, min(hi, v))

def tapak(k):
    """Geser pinggul agar sol terendah tepat menyentuh z=0."""
    bpy.context.view_layer.update()
    bawah = min((sp.matrix_world @ v.co).z for sp in k.sepatu.values() for v in sp.data.vertices)
    k.pinggul.location.z -= bawah - k.root.location.z
    bpy.context.view_layer.update()

def terapkan_pose(k, p, frame=None):
    k.pinggang.rotation_euler = tuple(rad(v) for v in p['pinggang'])
    ax, ay, az = p['kepala']   # angguk, miring, toleh (dibatasi agar tak menembus)
    k.kepala.rotation_euler = (rad(jepit(ax, -18, 22)), rad(jepit(ay, -15, 15)), rad(jepit(az, -60, 60)))
    for s in (-1, 1):
        target, arah_siku, gaya = p['lengan'][s]
        ik_lengan(k, s, target, arah_siku)
        jari(k, s, gaya)
        maju, tekuk, ujung = p['kaki'][s]
        tekuk = jepit(tekuk, 0, 130)
        k.paha[s].rotation_euler = (rad(-maju), 0, 0)
        k.lutut[s].rotation_euler = (rad(tekuk), 0, 0)
        k.ankle[s].rotation_euler = (rad(maju - tekuk + ujung), 0, 0)
    tapak(k)
    if p.get('duduk_z') is not None:
        # ANTI-TEMBUS DUDUK: pinggul dikunci di atas permukaan dudukan
        # (seat raycast), BUKAN tapak tanah — pantat di ATAS kursi,
        # bukan di dalamnya. duduk_z = z dunia sendi pinggul.
        k.pinggul.location.z = p['duduk_z'] - k.root.location.z
        bpy.context.view_layer.update()
    if frame is None:
        return
    k.pinggul.keyframe_insert('location', frame=frame)
    putar = [k.pinggang, k.kepala]
    for s in (-1, 1):
        putar += [k.bahu[s], k.siku[s], k.paha[s], k.lutut[s], k.ankle[s]] + k.jari[s]
    for ob in putar:
        ob.keyframe_insert('rotation_euler', frame=frame)

# ================= ANIMASI ====================
def hadapkan(k, titik):
    """Putar karakter agar wajahnya menghadap titik (x, y)."""
    dx, dy = titik[0] - k.root.location.x, titik[1] - k.root.location.y
    k.root.rotation_euler.z = math.atan2(dx, -dy)

def anim_menunjuk(k, f0, s=-1):
    awal = pose_berdiri(k)
    ancang = pose_berdiri(k)     # anticipation: tarik ke belakang
    S = k.bahu[s].location
    ancang['lengan'][s] = ((S.x + s * 0.16, 0.18, S.z - 0.12), (s, 1, 0), 'kepal')
    ancang['pinggang'] = (-9, 0, s * 8)
    lewat = pose_menunjuk(k, s)  # overshoot
    lewat['pinggang'] = (15, 0, -s * 6)
    lewat['kepala'] = (10, 0, 0)
    for f, p in ((0, awal), (7, ancang), (13, lewat), (19, pose_menunjuk(k, s)),
                 (38, pose_menunjuk(k, s)), (48, awal)):
        terapkan_pose(k, p, f0 + f)

def anim_tangan_kepala(k, f0):
    jongkok = pose_berdiri(k)
    jongkok['kepala'] = (14, 0, 0)
    jongkok['kaki'] = {s: (16, 32, 0) for s in (-1, 1)}
    kaget = pose_tangan_ke_kepala(k)
    kaget['pinggang'] = (-12, 0, 0)
    set_ekspresi(k, 'senyum', f0)
    set_ekspresi(k, 'kaget', f0 + 8)
    for f, p in ((0, pose_berdiri(k)), (6, jongkok), (13, kaget),
                 (19, pose_tangan_ke_kepala(k)), (40, pose_tangan_ke_kepala(k))):
        terapkan_pose(k, p, f0 + f)

def anim_tertawa(k, f0, ulang=4):
    terapkan_pose(k, pose_berdiri(k), f0)
    set_ekspresi(k, 'senyum', f0)
    ancang = pose_berdiri(k)
    ancang['pinggang'] = (-12, 0, 0)
    ancang['kepala'] = (-15, 0, 0)
    terapkan_pose(k, ancang, f0 + 7)
    set_ekspresi(k, 'tertawa', f0 + 10)
    terapkan_pose(k, pose_tertawa(k, 40), f0 + 15)
    for i in range(ulang):
        terapkan_pose(k, pose_tertawa(k, 22), f0 + 20 + i * 8)
        atur_mulut(k, {'tertawa': 0.7}, f0 + 20 + i * 8)    # "ha-ha"
        terapkan_pose(k, pose_tertawa(k, 34), f0 + 24 + i * 8)
        atur_mulut(k, {'tertawa': 1.0}, f0 + 24 + i * 8)
    k.frame_mulut = f0 + 24 + (ulang - 1) * 8

def anim_menangis(k, f0, durasi=48):
    """Lubang mulut bergetar, kepala menunduk."""
    set_ekspresi(k, 'menangis', f0)
    for i in range(0, durasi + 1, 3):
        nama = 'menangis' if (i // 3) % 2 == 0 else 'menangis2'
        k.bobot_mulut = {nama: 1.0}
        atur_mulut(k, k.bobot_mulut, f0 + i)
        k.frame_mulut = f0 + i
    p = pose_berdiri(k)
    p['kepala'] = (16, 0, 0)
    p['pinggang'] = (10, 0, 0)
    terapkan_pose(k, pose_berdiri(k), f0)
    terapkan_pose(k, p, f0 + 10)
    terapkan_pose(k, p, f0 + durasi)

def anim_jalan(k, f0, durasi=48, periode=20, ayun=32):
    """Berjalan lurus ke arah hadapnya, kaki terangkat jelas."""
    th = k.root.rotation_euler.z
    maju = Vector((math.sin(th), -math.cos(th), 0))
    langkah = 4 * (k.L1 + k.L2) * math.sin(rad(ayun)) / periode
    asal = k.root.location.copy()
    ancang = pose_berdiri(k)
    ancang['pinggang'] = (-9, 0, 0)
    terapkan_pose(k, ancang, f0 - 5)
    for i in range(durasi + 1):
        k.root.location = asal + maju * langkah * i
        k.root.keyframe_insert('location', frame=f0 + i)
        terapkan_pose(k, pose_jalan(k, 2 * math.pi * i / periode, ayun), f0 + i)
    rem = pose_berdiri(k)
    rem['pinggang'] = (14, 0, 0)
    terapkan_pose(k, rem, f0 + durasi + 5)
    terapkan_pose(k, pose_berdiri(k), f0 + durasi + 11)

def anim_bicara(k, f0, durasi=40, akhir='senyum'):
    """Rongga membuka-menutup; lidah mengikuti."""
    set_ekspresi(k, 'tutup', f0)
    pola = ({'buka': 1.0}, {'buka': 0.3}, {'bulat': 1.0}, {'buka': 0.7}, {'buka': 0.1}, {})
    for n, i in enumerate(range(3, durasi, 3)):
        k.bobot_mulut = pola[n % len(pola)]
        atur_mulut(k, k.bobot_mulut, f0 + i)
        k.frame_mulut = f0 + i
    set_ekspresi(k, akhir, f0 + durasi)

# ================= DUNIA ======================
def bersihkan():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for kumpulan in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
        for data in list(kumpulan):
            if data.users == 0:
                kumpulan.remove(data)
    _cache.clear()

def bloom(scene):
    try:
        if hasattr(scene, "compositing_node_group"):      # Blender 5.x
            nt = bpy.data.node_groups.new("komposit", 'CompositorNodeTree')
            nt.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
            scene.compositing_node_group = nt
            keluar = nt.nodes.new('NodeGroupOutput')
        else:
            scene.use_nodes = True
            nt = scene.node_tree
            nt.nodes.clear()
            keluar = nt.nodes.new('CompositorNodeComposite')
        rl = nt.nodes.new('CompositorNodeRLayers')
        gl = nt.nodes.new('CompositorNodeGlare')
        if 'Type' in gl.inputs:
            gl.inputs['Type'].default_value = 'Bloom'
        else:
            try:
                gl.glare_type = 'BLOOM'
            except TypeError:
                gl.glare_type = 'FOG_GLOW'
        if 'Threshold' in gl.inputs:
            gl.inputs['Threshold'].default_value = 1.1
        else:
            gl.threshold = 1.1
        if 'Strength' in gl.inputs:
            gl.inputs['Strength'].default_value = 0.35
        else:
            gl.mix = -0.6
        nt.links.new(rl.outputs['Image'], gl.inputs['Image'])
        nt.links.new(gl.outputs['Image'], keluar.inputs['Image'])
    except Exception as err:
        print("Bloom dilewati:", err)
        if hasattr(scene, "compositing_node_group"):
            scene.compositing_node_group = None
        else:
            scene.use_nodes = False

def siapkan_dunia():
    sc = bpy.context.scene
    lathe("tanah", [(-0.2, 14, 14), (0.0, 14, 14)], bahan((0.62, 0.52, 0.38), 0.95, 9, 0.5))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co.x *= 30; v.co.y *= 0.2; v.co.z *= 14
    me = bpy.data.meshes.new("langit")
    bm.to_mesh(me); bm.free()
    me.materials.append(bahan((0.62, 0.82, 0.93), 1.0, bump=0))
    pasang(bpy.data.objects.new("langit", me), loc=(0, 5.5, 7))

    matahari = bpy.data.lights.new("matahari", 'SUN')
    matahari.energy = 2.8
    matahari.color = (1.0, 0.94, 0.84)
    matahari.angle = rad(0.8)          # kecil = bayangan tegas
    pasang(bpy.data.objects.new("matahari", matahari), rot=(rad(42), rad(-32), 0))

    dunia = sc.world or bpy.data.worlds.new("dunia")
    sc.world = dunia
    dunia.use_nodes = True
    bg = next(n for n in dunia.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs['Color'].default_value = (0.55, 0.66, 0.85, 1)
    bg.inputs['Strength'].default_value = 0.6

    cam = bpy.data.cameras.new("kamera")
    cam.lens = 70
    cam.sensor_fit = 'HORIZONTAL'
    posisi, sasaran = Vector((0, -8.6, 2.2)), Vector((0, 0, 1.15))
    ob = pasang(bpy.data.objects.new("kamera", cam), loc=posisi)
    ob.rotation_euler = (sasaran - posisi).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = ob

    pilihan = ['CYCLES'] if PAKAI_CYCLES else ['BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE']
    for mesin in pilihan:
        try:
            sc.render.engine = mesin
            break
        except TypeError:
            continue
    if PAKAI_CYCLES:
        sc.cycles.samples = 64
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = OUTPUT
    sc.render.fps = 24
    sc.view_settings.view_transform = 'Standard'   # bukan AgX/Filmic/ACES
    bloom(sc)

# ================= CONTOH =====================
def main():
    bersihkan()
    siapkan_dunia()
    pekerja = buat_karakter(dict(
        nama="pekerja", penutup="helm_kuning", pakaian="rompi_neon",
        warna_kaos=(0.22, 0.30, 0.45), ekspresi="tertawa", gemuk=1.1))
    senior = buat_karakter(dict(
        nama="senior", kulit=(0.86, 0.62, 0.45), penutup="helm_putih", pakaian="rompi_oranye",
        warna_kaos=(0.75, 0.76, 0.78), kumis=True, jenggot=False,
        warna_rambut=(0.82, 0.82, 0.80), ekspresi="senyum", tinggi=1.08))
    penanya = buat_karakter(dict(
        nama="penanya", kulit=(0.92, 0.68, 0.50), rambut="belah", penutup="topi_gelap",
        pakaian="kemeja_hijau", celana=(0.22, 0.18, 0.14), ekspresi="kaget",
        tinggi=0.95, gemuk=0.92))

    for k, x, yaw in ((pekerja, -1.35, 14), (senior, 0.0, 0), (penanya, 1.35, -18)):
        k.root.location = (x, 0, 0)
        k.root.rotation_euler.z = rad(yaw)

    terapkan_pose(pekerja, pose_tertawa(pekerja))
    terapkan_pose(senior, pose_menunjuk(senior, s=1, samping=0.45))
    terapkan_pose(penanya, pose_tangan_ke_kepala(penanya))

    sc = bpy.context.scene
    if ANIMASI:
        sc.frame_start, sc.frame_end = 1, 120
        penanya.root.location = (1.35, 1.6, 0)
        penanya.root.rotation_euler.z = 0
        anim_jalan(penanya, 6, durasi=40)
        hadapkan(penanya, (0.0, 0.0))        # dialog: saling berhadapan
        senior.root.rotation_euler.z = 0
        hadapkan(senior, (penanya.root.location.x, penanya.root.location.y))
        set_ekspresi(penanya, 'kaget', 1)
        anim_bicara(penanya, 62, 24, akhir='kaget')
        anim_menunjuk(senior, 68)
        set_ekspresi(senior, 'senyum', 1)
        set_ekspresi(senior, 'marah', 66)
        anim_bicara(senior, 86, 28, akhir='senyum')
        anim_tertawa(pekerja, 50)
        sc.frame_set(1)
        print("Animasi siap. Tekan spasi, atau Render > Render Animation.")
    else:
        bpy.ops.render.render(write_still=True)
        print("Gambar tersimpan di:", OUTPUT)

if __name__ == '__main__':
    main()

# ================= HIJAB KHIMAR + ROK (tambahan Rukmini, 31 Des) =====
# Preset Tokoh 3D kita untuk wanita desa: hijab khimar menutup
# leher/pundak/kerah/dada, tepi di atas alis (mata di bawah poni/
# tepi hijab), rok panjang bermotif menutup kaki sampai mata kaki.
# Dipakai sesudah buat_karakter(cfg rambut="botak").
def _kotak(nama, ukuran, mat, parent, loc, rot=(0, 0, 0)):
    sx, sy, sz = (u / 2 for u in ukuran)
    vs = [(x, y, z) for z in (-sz, sz) for y in (-sy, sy)
          for x in (-sx, sx)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
          (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(nama)
    me.from_pydata(vs, [], fs); me.update()
    return jadi_objek(nama, me, mat, parent, loc, rot)

def pakai_hijab_rok(k, hijab_rgb, rok_rgb, motif_rgb,
                    celemek_rgb=None):
    nm, R, w, H = k.cfg['nama'], k.R, k.w, k.torso_h
    hijab = bahan(hijab_rgb, 0.88, 70, 0.20)   # kain kusam, tanpa coating
    rok = bahan(rok_rgb, 0.88, 26, 0.22)
    motif = bahan(motif_rgb, 0.85, 40, 0.18)
    # tudung kepala: muka terbuka, tepi depan di atas alis
    def batas_hijab(v):
        depan = max(0.0, min(1.0, (-v.y - 0.05) / 0.85))
        return v.z > -0.62 + 1.06 * depan ** 1.6
    bola(nm + "_hijab_kepala", tuple(k.radii * 1.055), hijab,
         k.kepala, (0, R * 0.03, k.pusat), saring=batas_hijab,
         tebal=R * 0.030, seg=72)
    # drape khimar: leher -> pundak -> dada (parent pinggang)
    lathe(nm + "_hijab_khimar",
          [(H * 0.26, w * 1.42, w * 1.24), (H * 0.52, w * 1.34, w * 1.16),
           (H * 0.80, w * 1.18, w * 1.02), (H + 0.10, w * 0.96, w * 0.86),
           (H + 0.20, w * 0.78, w * 0.70)],
          hijab, k.pinggang, tutup=False, tebal=0.012)
    # rok panjang + garis motif
    lathe(nm + "_rok",
          [(-0.305, 0.345, 0.305), (-0.20, 0.315, 0.278),
           (-0.08, 0.285, 0.252), (0.02, w * 1.06, w * 0.92),
           (0.09, w * 1.00, w * 0.87)],
          rok, k.pinggul, tutup=False, tebal=0.010)
    for i, (z, rx, ry) in enumerate(((-0.285, 0.350, 0.310),
                                     (-0.175, 0.322, 0.285),
                                     (-0.065, 0.292, 0.259))):
        lathe(nm + f"_rok_motif{i}",
              [(z, rx, ry), (z + 0.035, rx - 0.008, ry - 0.007)],
              motif, k.pinggul, tutup=False, tebal=0.004)
    if celemek_rgb:  # celemek persegi warung (bukan oval)
        cel = bahan(celemek_rgb, 0.85, 80, 0.18)
        _kotak(nm + "_celemek", (0.34, 0.035, 0.42), cel, k.pinggang,
               (0, -w * 1.30, H * 0.34), (rad(4), 0, 0))
        _kotak(nm + "_celemek_tali", (0.36, 0.04, 0.05), cel,
               k.pinggang, (0, -w * 1.22, H * 0.58))
    return k
