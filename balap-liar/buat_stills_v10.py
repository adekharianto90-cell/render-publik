# buat_stills_v10.py — RODA PERSIS GLB ASLI + VELOZ + SEMUA PATEN
# (basis v9) — GAYA DUNIA FACEBOOK PERUMAHAN + RODA DUA
# (basis v8) PERBAIKAN POSISI RODA (perintah pengguna
# 1 Jan 22:15 'perhatikan posisi roda nya', roda dua terlihat jelas)
# Temuan terukur dari .blend paten (vertex asli, bukan bound_box):
# Di scene, pivot roda memusatkan ban di as: zmin ban terukur
# root_z-0,229 (depan) dan root_z-0,230 (belakang), diameter 54 cm.
# Jadi root z=0,23 -> kedua ban menapak aspal z=0. v7 root
# 0,12-0,198 -> ban tenggelam 3-11 cm di aspal, roda tak terbaca.
# Standar tengah sebenarnya Mesh_0075 (terverifikasi highlight
# merah); v7 malah menyembunyikan fork Mesh_0081, shock Mesh_0088,
# cakram Mesh_0104 -> dikembalikan. Reset rotasi v7 menghilangkan
# yaw-90 -> motor menghadap kamera; dikembalikan yaw-90.
# Kamera adegan motor lebih menyamping agar roda depan+belakang
# terbaca terpisah. Karakter Tokoh 3D asli + dunia sci-fi tetap.
# (basis v7) — Balap Liar: karakter LANGSUNG dari Tokoh 3D asli
# Mesh diekspor dari buildCharacter() di ts-spaces/rakit-tokoh-3d
# (ekspor_tokoh3d.js -> tokoh3d-asli/tokoh.json), BUKAN karakter_v2 dan
# BUKAN tiruan proporsi. Dunia sci-fi Opuscar + semua paten dari v6.
# Tambahan perintah: roda motor terlihat jelas, standar tengah dihilangkan.
import bpy, math, os, json
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
src6 = open(os.path.join(BASE, 'buat_stills_v6.py')).read()
src6 = src6.split("# ===== 01 START")[0]
src6 = src6.replace("OUT3 = os.path.join(BASE, 'stills-v6')",
                    "OUT3 = os.path.join(BASE, 'stills-v10')")
exec(compile(src6, 'buat_stills_v6', 'exec'), globals())
OUT3 = os.path.join(BASE, 'stills-v10'); os.makedirs(OUT3, exist_ok=True)

# ===== V9: GAYA DUNIA REFERENSI FACEBOOK (Aldo Tarigan reel
# 1536756991672169, dianalisa dari frame video): perumahan Indonesia
# hangat senja pastel -- rumah krem/peach/pink, atap genteng coklat,
# pagar/balkon mint-putih, jalan beton abu terang, langit biru-pink
# senja, lampu jendela hangat, outline toon tipis, grading hangat.
# Neon/holo sci-fi v6-v8 DISEMBUNYIKAN. Proporsi dunia tidak berubah,
# karakter Tokoh 3D asli + roda dua v8 + semua paten tetap.
for _o in bpy.data.objects:
    if _o.name.startswith(('neon_', 'holo_', 'ring_holo', 'neon_cahaya')):
        _o.hide_render = True; _o.hide_viewport = True

def _cat_ulang(mat, rgb, kasar=None, emisi=None):
    if not mat or not mat.use_nodes: return
    _w = linear(rgb)
    for _n in mat.node_tree.nodes:
        if _n.type == 'BSDF_PRINCIPLED':
            _n.inputs['Base Color'].default_value = _w
            if kasar is not None: _n.inputs['Roughness'].default_value = kasar
            if emisi is not None:
                _k = 'Emission Color' if 'Emission Color' in _n.inputs else 'Emission'
                _n.inputs[_k].default_value = _w
                _n.inputs['Emission Strength'].default_value = emisi
        if _n.type == 'VALTORGB' and len(_n.color_ramp.elements) >= 2:
            _e = _n.color_ramp.elements
            if _e[0].color[0] != _e[0].color[1]:  # ramp warna, bukan roughness
                _e[0].color = tuple(min(1.0, v * 0.72) for v in _w[:3]) + (1.0,)
                _e[1].color = tuple(min(1.0, v * 1.15 + 0.03) for v in _w[:3]) + (1.0,)

_cat_ulang(aspal,    (0.36, 0.37, 0.40), 0.92)   # jalan beton abu terang
_cat_ulang(paving,   (0.72, 0.68, 0.60), 0.90)   # trotoar krem
_cat_ulang(beton,    (0.90, 0.84, 0.74), 0.85)   # beton krem
_cat_ulang(beton2,   (0.42, 0.30, 0.24), 0.88)   # atap genteng coklat
_cat_ulang(dinding,  (0.95, 0.86, 0.70), 0.90)   # dinding krem peach
_cat_ulang(dinding2, (0.55, 0.78, 0.72), 0.85)   # pagar mint toska
_cat_ulang(lantai_m, (0.72, 0.58, 0.42), 0.85)   # lantai kayu hangat
_cat_ulang(lampu_m,  (1.00, 0.82, 0.52), 0.40, emisi=2.6)
_cat_ulang(jendela_m,(1.00, 0.80, 0.48), 0.40, emisi=1.3)
_cat_ulang(spanduk_m,(0.88, 0.30, 0.20), 0.80)   # spanduk merah oranye
_cat_ulang(teks_m,   (1.00, 1.00, 1.00), 0.60, emisi=0.35)
# fasad ruko -> rumah perumahan pastel (krem/peach/pink/kuning/mint/biru muda)
_pastel = [(0.94,0.82,0.62),(0.92,0.70,0.58),(0.90,0.74,0.72),
           (0.95,0.85,0.58),(0.72,0.85,0.76),(0.74,0.82,0.90)]
_mat_pastel = [bahan(c, 0.88, 5, 0.22) for c in _pastel]
_i = 0
for _o in bpy.data.objects:
    if _o.name.startswith('ruko') and '_atap' not in _o.name and _o.type == 'MESH':
        _o.data.materials.clear(); _o.data.materials.append(_mat_pastel[_i % 6]); _i += 1
    if _o.name.startswith('ruko_atap') and _o.type == 'MESH':
        _o.data.materials.clear(); _o.data.materials.append(beton2)
# balkon railing putih ala referensi di fasad lantai 2
for _cx in (0, 90, 120):
    for _sisi in (-1, 1):
        for _dx in (-9, -3, 3, 9):
            kotak(f'balkon_putih{_cx}_{_sisi}_{_dx}', (_cx + _dx, _sisi * 5.70, 3.62),
                  (5.2, 0.06, 0.07), putih)
            for _j in range(9):
                kotak(f'jeruji_balkon{_cx}_{_sisi}_{_dx}_{_j}',
                      (_cx + _dx - 2.4 + _j * 0.6, _sisi * 5.70, 3.30),
                      (0.045, 0.045, 0.62), putih)
# langit senja biru-pink pastel untuk semua adegan luar; interior hangat
shots = [(n, o, c, d, k, ((0.58, 0.70, 0.90), 0.70), s) for n, o, c, d, k, _bg, s in shots]
# grading hangat (bukan teal-magenta sci-fi): netralkan color balance
try:
    for _n in sc.node_tree.nodes:
        if _n.type == 'HUE_SAT':
            _n.inputs['Saturation'].default_value = 1.06
        if _n.type == 'COLOR_BALANCE':
            _n.inputs[6].default_value = (1.02, 0.99, 0.96, 1.0)
            _n.inputs[7].default_value = (1.03, 1.00, 0.97, 1.0)
            _n.inputs[8].default_value = (1.04, 1.00, 0.95, 1.0)
except Exception as _e:
    print('GRADING_HANGAT_GAGAL', _e, flush=True)
# ban abu gelap kontras jalan agar kedua roda terbaca (bukan hitam menyatu)
_ban = bahan((0.17, 0.17, 0.19), 0.92, 30, 0.25)
for _o in bpy.data.objects:
    if _o.type == 'MESH' and _o.name.startswith('Mesh_0016'):
        _o.data = _o.data.copy(); _o.data.materials.clear(); _o.data.materials.append(_ban)
print('GAYA_FACEBOOK_PERUMAHAN_SELESAI', flush=True)

# ---------- sembunyikan SEMUA karakter lama (karakter_v2) ----------
LAMA = []
for _nama, _objs, _chars, _d, _k, _bg, _s in shots:
    for _rootname in _chars:
        _r = bpy.data.objects.get(_rootname)
        if _r:
            LAMA.append(_r)
            for _o in [_r] + list(_r.children_recursive):
                _o.hide_render = True; _o.hide_viewport = True
print('KARAKTER_LAMA_DISEMBUNYIKAN', len(LAMA), flush=True)
# hapus sungguhan agar RAM bebas untuk mesh Tokoh asli
_hapus=[o for _r in LAMA for o in [_r]+list(_r.children_recursive)]
for _o in _hapus:
    try: bpy.data.objects.remove(_o, do_unlink=True)
    except Exception: pass
LAMA=[]
import gc; gc.collect()

# ---------- standar tengah motor dihilangkan ----------
# Cari part di bawah motor (nama standar/stand/kaki tengah) + laporkan
# semua nama part motor agar terverifikasi, bukan asal hapus.
_nama_motor = sorted({o.name for m in (m1, m2, m4, m5)
                      for o in m.children_recursive if o.type == 'MESH'})
print('PART_MOTOR', len(_nama_motor), flush=True)
for _n in _nama_motor: print('  PART', _n, flush=True)
_standar = [o for m in (m1, m2, m4, m5) for o in m.children_recursive
            if any(k in o.name.lower() for k in
                   ('standar', 'stand', 'tengah', 'centerstand', 'mainstand'))]
for _o in _standar:
    _o.hide_render = True; _o.hide_viewport = True
print('STANDAR_TENGAH_DIHILANGKAN', [o.name for o in _standar], flush=True)
if os.environ.get('DUMP_PART'):
    bpy.context.view_layer.update()
    for o in m1.children_recursive:
        if o.type != 'MESH': continue
        ws = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [min(w[i] for w in ws) for i in range(3)]
        mx = [max(w[i] for w in ws) for i in range(3)]
        if mn[2] < 0.35:
            print(f'PART_RENDAH {o.name} x{mn[0]:.2f}..{mx[0]:.2f} '
                  f'y{mn[1]:.2f}..{mx[1]:.2f} z{mn[2]:.2f}..{mx[2]:.2f}', flush=True)

# POSISI RODA v9 (terukur DUMP_RODA): kedua pivot roda di loc 0,0,0
# -> ban depan+belakang menumpuk di tengah motor (itu sebabnya roda
# terlihat cuma 1). Pisahkan: depan +70, belakang -75 satuan lokal
# (cm x skala root 0,0085 = +0,60 m / -0,64 m dari root, wheelbase
# 1,24 m di dalam bodi x -0,96..+0,81 relatif root).
# V10: pivot roda PERSIS posisi as GLB asli yang dikirim pengguna
# (terukur: as depan Y+79,44 Z27,75; as belakang Y-71,50 Z31,41;
# jarak as 150,94 satuan). v9 memakai y=70/-75 z=0 -> roda depan
# 9,4 cm terlalu ke belakang, belakang 3,5 cm, dan bodi terangkat
# 23 cm dari tanah. Sekarang pivot di as aslinya.
for _m in (m1, m2, m4, m5):
    for _o in _m.children_recursive:
        if 'RodaDepan_Pivot' in _o.name: _o.location = (0, 79.44, 27.75)
        if 'RodaBelakang_Pivot' in _o.name: _o.location = (0, -71.50, 31.41)
print('RODA_PERSIS_GLB_ASLI', flush=True)
from mathutils import Matrix as _Matrix
for _m in (m1, m2, m4, m5):
    for _o in _m.children_recursive:
        _axle = {'Mesh_0081': (0, 79.44, 27.75),
                 'Mesh_0088': (0, -71.50, 31.41)}.get(_o.name.split('.')[0])
        if _axle:
            # mpi lama = suspensi_inv @ world_asli; world asli =
            # T(as) @ mpi lama. Pasang itu di bawah root motor.
            _o.matrix_parent_inverse = (_Matrix.Translation(_axle)
                                        @ _o.matrix_parent_inverse)
print('FORK_SHOCK_PERSIS_GLB_ASLI', flush=True)
# POSISI RODA v8: terukur di scene (CEK_RODA) ban depan zmin =
# root_z-0,229, ban belakang root_z-0,230 (pivot memusatkan ban
# di as, diameter sama 54 cm). Root z=0,23 -> KEDUA ban menapak
# permukaan aspal z=0 (sisa 0-6 mm, tidak tenggelam/melayang).
for _m in (m1, m2, m4, m5):
    _m.location.z = -0.023  # as GLB asli + pitch: kedua ban menapak z=0
# standar tengah SEBENARNYA Mesh_0075 (highlight merah terverifikasi:
# kaki standar di bawah mesin). Fork/shock/cakram TIDAK disembunyikan.
_standar += [o for m in (m1, m2, m4, m5) for o in m.children_recursive
             if o.name.split('.')[0] == 'Mesh_0075']
for _o in _standar:
    _o.hide_render = True; _o.hide_viewport = True
print('STANDAR_TENGAH_FINAL', [o.name for o in _standar], flush=True)


def putar_motor(m, roll, yaw):
    """roll = miring mengelilingi sumbu depan motor, yaw = arah jalan.
    Pitch tetap -1,38 deg (hidung naik): as belakang GLB asli 3,66 cm
    lebih tinggi dari as depan (standar tengah turun di model asli);
    pitch ini membuat kedua ban menapak jalan saat motor berjalan,
    posisi as relatif bodi tetap persis GLB asli."""
    from mathutils import Quaternion
    qz = Quaternion((0, 0, 1), rad(yaw - 90))
    sumbu_depan = qz @ Vector((0, 1, 0))
    sumbu_samping = qz @ Vector((1, 0, 0))
    qr = Quaternion(sumbu_depan, rad(roll))
    qp = Quaternion(sumbu_samping, rad(1.38))
    m.rotation_mode = 'QUATERNION'
    m.rotation_quaternion = qr @ qp @ qz

# terapkan pitch GLB ke semua motor sejak awal (adegan 01/05 tidak
# memanggil putar_motor sebelum render)
putar_motor(m1, 0, 4); putar_motor(m2, 0, -3)
putar_motor(m4, 0, 0); putar_motor(m5, 0, 0)


def tiang_depan(idx, cx):
    """Nama tiang+lengan+bola lampu foreground (y<0, x=cx) yang
    menutupi motor dari kamera menyamping; disembunyikan per adegan."""
    nama = set()
    for o in shots[idx][1]:
        try: _nm = o.name
        except ReferenceError: continue
        if _nm.startswith(('tiang_lampu', 'lengan_lampu', 'bola_lampu')) \
                and o.location.y < 0 and abs(o.location.x - cx) < 0.1:
            nama.add(_nm)
    return nama

def cek_roda(motor, label):
    bpy.context.view_layer.update()
    for _o in motor.children_recursive:
        if _o.type == 'MESH' and _o.name.startswith('Mesh_0016'):
            _zmin = min((_o.matrix_world @ v.co).z for v in _o.data.vertices)
            _sisi = 'belakang' if 'Belakang' in _o.parent.name else 'depan'
            print(f'CEK_RODA {label} {_sisi} zmin={_zmin:.3f}', flush=True)
# elips bayang kontak terbaca seperti papan: sembunyikan, contact
# shadow asli dari AO + matahari tetap ada
_standar += [o for m in (m1, m2, m4, m5) for o in m.children_recursive
             if 'bayang_kontak' in o.name]
for _o in _standar:
    _o.hide_render = True; _o.hide_viewport = True


# ===== V10: MOBIL VELOZ (perintah pengguna) + SEMUA PATEN =====
# Mobil kotak generik lama disembunyikan; diganti Veloz MPV Claude
# paten yang sudah ada (mobil_mpv_chibi, sama seperti Kursi Plastik):
# Subdivision/Panel Gaps/Clear Coat/Refraction kaca/Cabin Detail/
# Wheel Detail/Emissive Lights/Contact Shadow di modelnya;
# Suspension Travel + Motion Blur paten render di bawah.
_mobil_lama = bpy.data.objects.get('mobil_root')
_buang = set()
if _mobil_lama:
    _buang |= {_mobil_lama} | set(_mobil_lama.children_recursive)
_buang |= {o for o in bpy.data.objects if o.name.startswith('sorot_mobil')}
for _o in _buang:
    _o.hide_render = True; _o.hide_viewport = True
shots[4] = (shots[4][0], [o for o in shots[4][1] if o not in _buang],
            shots[4][2], shots[4][3], shots[4][4], shots[4][5], shots[4][6])
_mg = {'__name__': 'mpv_claude'}
exec(compile(open(os.path.expanduser(
    '~/workspace/contoh-3d-chibi/dunia/claude/mobil_mpv_chibi.py')).read(),
    'mobil_mpv_chibi', 'exec'), _mg)
veloz_root, _roda_veloz, _kemudi_veloz = _mg['buat_mobil'](True)  # lampu hidup
veloz_root.name = 'VelozClaude'; _mg['set_warna']('merah')  # 1 mobil 1 warna
veloz_root.location = (121.70, 1.90, 0.0)
veloz_root.rotation_euler = (0, 0, rad(180))  # lawan arah -X
bola('veloz_bayang_kontak', (1.45, 0.72, 0.012),
     bahan((0.04, 0.04, 0.04), 1.0, 20, 0.0, ao=False), veloz_root, (0, 0, 0.012))
for _o in [veloz_root] + list(veloz_root.children_recursive):
    if _o not in shots[4][1]: shots[4][1].append(_o)
print('VELOZ_TERPASANG', len([o for o in veloz_root.children_recursive
      if o.type == 'MESH']), 'mesh', flush=True)
# SEMUA PATEN yang sudah ada: Motion Blur shutter 0,5 (paten kesan
# ngebut + kendaraan), outline toon, palette Standard tetap.
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
print('SEMUA_PATEN_TERPAKAI', flush=True)

# ---------- muat Tokoh 3D asli ----------
def muat_tokoh(kunci):
    return json.load(open(os.path.join(BASE, 'tokoh3d-asli',
                                       kunci.replace('|', '_') + '.json')))
SKALA = 0.42  # tinggi tokoh ~3,69 unit -> ~1,55 m
_mat_cache = {}
def mat_tokoh(hexc, rough, basic, alpha):
    key = (hexc, round(rough, 2), basic, round(alpha, 2))
    if key in _mat_cache: return _mat_cache[key]
    rgb = tuple(int(hexc[i:i+2], 16) / 255 for i in (1, 3, 5))
    if basic:  # outline Tokoh 3D: HANYA sisi belakang (inverted hull)
        m = bpy.data.materials.new('tokoh_outline'); m.use_nodes = True
        nt = m.node_tree
        bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value = (0.02, 0.012, 0.008, 1)
        bs.inputs['Roughness'].default_value = 0.9
        keluar = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        transp = nt.nodes.new('ShaderNodeBsdfTransparent')
        campur = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(geo.outputs['Backfacing'], campur.inputs['Fac'])
        nt.links.new(transp.outputs[0], campur.inputs[1])
        nt.links.new(bs.outputs[0], campur.inputs[2])
        for l in list(nt.links):
            if l.to_node == keluar: nt.links.remove(l)
        nt.links.new(campur.outputs[0], keluar.inputs['Surface'])
    else:
        m = bahan(rgb, max(0.25, rough), 60, 0.03)  # PBR paten, mulus
        if alpha < 1:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    n.inputs['Alpha'].default_value = alpha
            try: m.blend_method = 'BLEND'
            except Exception: pass
    _mat_cache[key] = m; return m

_mesh_cache = {}
def tokoh(kunci, loc, yaw=0, roll=0, pitch=0, skala=SKALA):
    """Pasang satu tokoh asli; depan tokoh = -Y Blender, yaw 0 hadap kamera."""
    root = sendi('tokoh_' + kunci.replace('|', '_'), None, loc)
    root.rotation_euler = (rad(pitch), rad(roll), rad(yaw))
    root.scale = (skala,) * 3
    if kunci not in _mesh_cache:
        objs = []
        for j, mm in enumerate(muat_tokoh(kunci)):
            if mm.get('basic'):  # outline Tokoh: mesh induk, skala 1,045
                ob = objs[mm['ref']].copy()
                ob.data = objs[mm['ref']].data.copy()
                ob.data.materials.clear()
                ob.data.materials.append(mat_tokoh(mm['c'], mm['rough'], True, 1))
                ob.scale = (1.045, 1.045, 1.03)
                _vs = [v.co for v in ob.data.vertices]
                _c = [sum(v[i] for v in _vs) / len(_vs) for i in range(3)]
                ob.location = (_c[0] * -0.045, _c[1] * -0.045, _c[2] * -0.03)
                bpy.context.scene.collection.objects.link(ob)
                ob.visible_shadow = False
                ob.visible_diffuse = False
                ob.visible_glossy = False
                ob.visible_transmission = False
                objs.append(ob); continue
            p, idx = mm['p'], mm['i']
            vs = [(p[i], -p[i+2], p[i+1]) for i in range(0, len(p), 3)]
            fs = [(idx[i], idx[i+1], idx[i+2]) for i in range(0, len(idx), 3)]
            me = bpy.data.meshes.new(f'tokohmesh_{j}')
            me.from_pydata(vs, [], fs); me.update()
            for pol in me.polygons: pol.use_smooth = True
            me.materials.append(mat_tokoh(mm['c'], mm['rough'], mm['basic'], mm['alpha']))
            ob = bpy.data.objects.new(f'tokohmesh_{j}', me)
            bpy.context.scene.collection.objects.link(ob)
            if mm['side'] == 1:  # BackSide outline: balik normal via material
                pass
            objs.append(ob)
        _mesh_cache[kunci] = objs
        for ob in objs: ob.parent = root
        root['objs'] = [o.name for o in objs]
        return root, objs
    objs = []
    for ob in _mesh_cache[kunci]:
        c = ob.copy()  # mesh linked, tidak duplikat data
        bpy.context.scene.collection.objects.link(c)
        c.parent = root; objs.append(c)
    return root, objs

# tokoh per adegan: (kunci, loc, yaw, roll, pitch)
ADEGAN = {
 '01': [('dimas|serius|naik_motor', (-0.56, -1.05, 0.28), 94, 0, 0),
        ('lawan|serius|naik_motor', (-1.31, 1.15, 0.28), 87, 0, 0),
        ('starter|serius|angkat2', (-3.6, 2.15, 0), 0, 0, 0),
        ('penonton1|tertawa|angkat2', (-7.2, 2.95, 0), 0, 0, 0),
        ('penonton2|kaget|kepala', (-4.3, 2.95, 0), 0, 0, 0),
        ('penonton3|gembira|angkat2', (-1.4, 2.95, 0), 0, 0, 0),
        ('penonton1|kaget|angkat2', (1.5, 2.95, 0), 0, 0, 0),
        ('penonton2|tertawa|angkat2', (4.4, 2.95, 0), 0, 0, 0),
        ('penonton3|cemas|kepala', (7.3, 2.95, 0), 0, 0, 0)],
 '02': [('dimas|kaget|naik_motor', (0.69, -1.25, 0.28), 97, -13, 0),
        ('lawan|serius|naik_motor', (-1.61, 1.25, 0.28), 84, 11, 0),
        ('starter|kaget|angkat2', (-3.6, 2.15, 0), 0, 0, 0),
        ('penonton1|kaget|angkat2', (-7.2, 2.95, 0), 0, 0, 0),
        ('penonton2|tertawa|angkat2', (-4.3, 2.95, 0), 0, 0, 0),
        ('penonton3|cemas|kepala', (-1.4, 2.95, 0), 0, 0, 0),
        ('penonton1|tertawa|angkat2', (1.5, 2.95, 0), 0, 0, 0),
        ('penonton2|kaget|kepala', (4.4, 2.95, 0), 0, 0, 0),
        ('penonton3|gembira|angkat2', (7.3, 2.95, 0), 0, 0, 0)],
 '03': [('dimas|serius|tunjuk', (31.30, -0.55, 0), 330, 0, 0),
        ('ibu|sedih|kepala', (28.98, -0.25, 0), 30, 0, 0),
        ('ayah|serius|tunjuk', (29.95, 0.55, 0), 0, 0, 0)],
 '04': [('dimas|cemas|kerja', (56.80, 0.95, 0), 330, 0, 0),
        ('ibu|sedih|kepala', (58.75, 0.35, 0), 20, 0, 0),
        ('ayah|cemas|ulur', (57.95, 1.95, 0), 340, 0, 0)],
 '05': [('dimas|kaget|naik_motor', (89.54, -0.70, 0.28), 90, 0, 0),
        ('teman|tertawa|ulur', (91.40, 0.30, 0), 322, 0, 0),
        ('teman2|tertawa|angkat2', (88.25, 1.85, 0), 30, 0, 0)],
 '06': [('dimas|kaget|naik_motor', (119.09, -0.85, 0.28), 104, -24, 0),
        ('teman2|tertawa|angkat2', (117.3, 2.35, 0), 35, 0, 0),
        ('penonton3|cemas|kepala', (118.65, 2.65, 0), 325, 0, 0)],
 '07': [('dimas|kaget|terlempar', (121.35, 0.15, 0.55), 28, 0, -38),
        ('teman|cemas|ulur', (117.05, 1.55, 0), 305, 0, 0),
        ('teman|kaget|kepala', (120.45, 2.45, 0), 330, 0, 0)],
 '08': [('dimas|sedih|terbaring', (121.65, -0.05, 0.18), 118, 0, -82),
        ('teman|cemas|ulur', (119.05, 1.65, 0), 318, 0, 0),
        ('teman2|sedih|kepala', (121.35, 2.45, 0), 335, 0, 0)],
 '09': [('dimas|sedih|duduk_bed', (149.60, 1.55, 0.42), 0, 0, 0),
        ('ibu|cemas|ulur', (150.92, 1.05, 0), 298, 0, 0),
        ('ayah|sedih|ulur', (148.05, 1.55, 0), 62, 0, 0)],
 '10': [('dimas|sedih|ulur', (179.60, 1.55, 0.42), 35, 0, 0),
        ('ayah|senyum|tidur', (182.60, 2.02, 0.18), 300, 0, -14)],
 '11': [('dimas|senyum|kerja', (211.58, 0.55, 0.11), 318, 0, 0),
        ('ibu|senyum|ulur', (208.95, 0.02, 0.11), 338, 0, 0),
        ('pembeli|gembira|ulur', (208.12, -1.02, 0.11), 42, 0, 0)],
 '12': [('dimas|gembira|ulur', (239.52, 0.30, 0), 35, 0, 0),
        ('ayah|gembira|ulur', (240.48, 0.30, 0), 325, 0, 0),
        ('ibu|gembira|ulur', (241.32, -0.48, 0), 320, 0, 0)],
}
TOKOH_ADEGAN = {}
_ONLY = os.environ.get('ONLY', '')
for _kode, _daftar in ADEGAN.items():
    if _ONLY and _kode not in _ONLY.split(','):
        TOKOH_ADEGAN[_kode] = []; continue
    TOKOH_ADEGAN[_kode] = [tokoh(k, loc, yaw, roll, pitch)
                           for k, loc, yaw, roll, pitch in _daftar]

def tampilkan(idx, sembunyi_prefix=(), sembunyi_nama=()):
    objs = shots[idx][1]; sembunyi = shots[idx][6]
    for _, o2, _, _, _, _, _ in shots:
        for o in o2:
            try: _ = o.name
            except ReferenceError: continue
            o.hide_render = (o not in objs) or (o in sembunyi) or \
                any(o.name.startswith(p) for p in sembunyi_prefix) or o.name in sembunyi_nama
            o.hide_viewport = o.hide_render
    latar(*shots[idx][5])

def render7(nama, kode, idx, pos, tgt, lens, sembunyi_prefix=(), sembunyi_nama=()):
    tampilkan(idx, sembunyi_prefix, sembunyi_nama)
    for _r in LAMA:
        for _o in [_r] + list(_r.children_recursive):
            _o.hide_render = True; _o.hide_viewport = True
    for _o in _standar:
        _o.hide_render = True; _o.hide_viewport = True
    for _kode2, _daftar in TOKOH_ADEGAN.items():
        for _root, _objs in _daftar:
            for _o in _objs:
                _o.hide_render = _o.hide_viewport = (_kode2 != kode)
    kamera(pos, tgt, lens)
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = (Vector(tgt) - Vector(pos)).length
    cam_data.dof.aperture_fstop = 4.0
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT3, nama + '.png')
    bpy.ops.render.render(write_still=True)
    print('DONE', nama, flush=True)

if os.environ.get('DUMP_RODA'):
    bpy.context.view_layer.update()
    for _m in (m1,):
        print('MOTOR', _m.name, tuple(round(v,3) for v in _m.location), tuple(round(v,4) for v in _m.scale), flush=True)
        for _o in _m.children_recursive:
            if _o.type=='MESH' and _o.name.startswith('Mesh_0016'):
                _ws=[_o.matrix_world @ v.co for v in _o.data.vertices]
                _c=[(min(w[i] for w in _ws)+max(w[i] for w in _ws))/2 for i in range(3)]
                _d=[max(w[i] for w in _ws)-min(w[i] for w in _ws) for i in range(3)]
                print('RODA', _o.name, 'parent', _o.parent.name if _o.parent else None,
                      'pusat', [round(v,3) for v in _c], 'ukuran', [round(v,3) for v in _d], flush=True)
        _ws=[_o.matrix_world @ v.co for _o in _m.children_recursive if _o.type=='MESH' for v in list(_o.data.vertices)[::50]]
        for _o in _m.children_recursive:
            if 'Pivot' in _o.name or 'Roda' in _o.name:
                print('PIVOT', _o.name, 'parent', _o.parent.name if _o.parent else None,
                      'loc', [round(v,2) for v in _o.location], 'world', [round(v,3) for v in _o.matrix_world.translation], flush=True)
        print('BODI x', round(min(w.x for w in _ws),3), round(max(w.x for w in _ws),3),
              'z', round(min(w.z for w in _ws),3), round(max(w.z for w in _ws),3), flush=True)
ONLY = os.environ.get('ONLY', '')
def mau(n): return (not ONLY) or any(t in n for t in ONLY.split(','))

# kamera motor: lebih rendah + mundur agar KEDUA RODA terlihat utuh
if mau('01'):
    cek_roda(m1, '01-dimas'); cek_roda(m2, '01-lawan')
    m2.location.x = -1.15
    render7('01-start-balapan', '01', 0, (-0.40, -5.40, 2.00), (-0.40, -0.10, 0.55), 44,
            sembunyi_nama=tiang_depan(0, 0))
if mau('02'):
    m1.location = (0.85, -1.25, -0.028); putar_motor(m1, -13, 7)
    m2.location = (-1.45, 1.25, -0.028); putar_motor(m2, 11, -6)
    cek_roda(m1, '02-dimas'); cek_roda(m2, '02-lawan')
    render7('02-salip-miring', '02', 0, (-0.20, -5.60, 2.00), (-0.20, 0.00, 0.55), 44,
            sembunyi_nama=tiang_depan(0, 0))
    m1.location = (-0.4, -1.05, -0.023); putar_motor(m1, 0, 4)
    m2.location = (-0.55, 1.15, -0.023); putar_motor(m2, 0, -3)
if mau('03'): render7('03-melawan-orang-tua', '03', 1, (30.15, -5.60, 1.90), (30.15, 0.00, 1.05), 48, sembunyi_prefix=('kursi_',))
if mau('04'):
    for i in range(3):
        o = bpy.data.objects[f'uang_curi{i}']
        o.location = (57.02, 0.42, 0.94 + i * 0.025); o.scale = (1.55, 1.55, 1)
        o.rotation_euler = (rad(78), 0, rad(14 + i * 16))
    render7('04-ambil-uang-laci', '04', 2, (57.90, -4.80, 1.80), (57.55, 0.70, 1.00), 50, sembunyi_prefix=('kursi_',))
if mau('05'):
    for i in range(4):
        o = bpy.data.objects[f'uang_taruhan{i}']
        o.location = (90.92, -0.28, 1.00 + i * 0.025); o.scale = (1.45, 1.45, 1)
        o.rotation_euler = (rad(78), 0, rad(30 + i * 12))
    cek_roda(m4, '05-dimas')
    render7('05-tantangan-taruhan', '05', 3, (90.00, -5.40, 2.00), (90.00, -0.10, 0.55), 44,
            sembunyi_nama=tiang_depan(3, 90))
if mau('06'):
    m5.location = (119.25, -0.85, -0.003); putar_motor(m5, -24, 14)
    veloz_root.location = (121.70, 1.90, 0.0)
    cek_roda(m5, '06-dimas')
    render7('06-ngebut-tikungan', '06', 4, (119.25, -5.40, 2.00), (119.25, -0.30, 0.55), 44,
            sembunyi_nama={o.name for o in percikan + debu} | tiang_depan(4, 120))
if mau('07'):
    m5.location = (120.00, -0.90, 0.107); putar_motor(m5, -68, 18)
    bpy.data.objects['helm_lepas'].location = (122.05, 0.25, 0.62)
    bpy.data.objects['kaca_helm'].location = (122.05, -0.03, 0.65)
    render7('07-saat-tabrakan', '07', 4, (120.20, -5.60, 1.25), (120.30, -0.10, 0.50), 46,
            sembunyi_nama=tiang_depan(4, 120))
if mau('08'):
    m5.location = (119.80, -0.95, 0.087); putar_motor(m5, -82, 8)
    bpy.data.objects['helm_lepas'].location = (121.95, -0.35, 0.27)
    bpy.data.objects['kaca_helm'].location = (121.95, -0.63, 0.30)
    render7('08-sesudah-tabrakan', '08', 4, (120.30, -5.60, 1.25), (120.40, -0.10, 0.50), 46,
            sembunyi_nama={o.name for o in percikan} | tiang_depan(4, 120))
if mau('09'): render7('09-rumah-sakit', '09', 5, (150.50, -5.20, 1.95), (150.10, 1.20, 1.05), 48)
if mau('10'): render7('10-ayah-tertidur', '10', 6, (181.00, -4.80, 1.80), (180.85, 1.60, 1.00), 48)
if mau('11'): render7('11-bantu-gorengan', '11', 7, (209.45, -6.40, 2.10), (209.55, 0.55, 1.20), 48)
if mau('12'): render7('12-peluk-ayah', '12', 8, (240.00, -5.30, 1.90), (240.15, 0.30, 1.05), 50, sembunyi_prefix=('pagar',))
print('STILLS_V10_SELESAI')
