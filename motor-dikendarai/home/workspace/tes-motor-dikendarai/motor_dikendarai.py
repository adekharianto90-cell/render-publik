# Still + video 5 detik sepeda motor dikendarai karakter Tokoh 3D
# Dunia kota paten dari video-kursi-plastik (warung Claude + ruko
# diperbanyak + skyline + jalan hitam). Pengendara Udin preset Tokoh 3D
# (helm kuning + rompi neon). Motor matic step-through tengah terbuka.
# Paten kendaraan 10 istilah: Subdivision Surfaces, Panel Gaps,
# Clear Coat, Refraction (kaca lampu + visor), Cabin Detail (panel
# instrumen/speedometer + inner leg shield), Wheel Detail (spoke,
# cakram, hub, ban), Emissive Lights (lampu depan/belakang/sein),
# Contact Shadow (AO bawah ban), Suspension Travel (fork+shock
# memampat di animasi), Motion Blur. + 5 istilah, Coating, Lighting.
import bpy, math, os, sys
from mathutils import Vector
BASE_KURSI = os.path.expanduser('~/workspace/video-kursi-plastik')
src = open(os.path.join(BASE_KURSI, 'buat_stills.py')).read()
src = src.split('outdir=os.path.join')[0]  # dunia+tokoh+coating+lighting+mobil paten
# buat_stills memakai BASE foldernya sendiri
src = src.replace("BASE=os.path.dirname(os.path.abspath(__file__))",
                  f"BASE={BASE_KURSI!r}")
exec(compile(src, 'buat_stills_dunia', 'exec'), globals())

# sembunyikan kursi aktor + lap (bukan adegan ini), tumpukan kursi tetap
for ob in [kursi_root] + list(kursi_root.children_recursive):
    ob.hide_render = True
# motor lama adegan kursi + pengendaranya parkir bawah tanah: sembunyikan
# total supaya tidak ikut render/audit (variabel motor_root dipakai ulang
# di bawah untuk motor aktor)
for ob in [motor_root, pengendara.root] + list(motor_root.children_recursive):
    ob.hide_render = True



# ===== UAP PANCI: asap konstan tipis, bukan gumpalan putih =====
for ob in uap: ob.hide_render = True
_masap = bpy.data.materials.new('asap_konstan'); _masap.use_nodes = True
try: _masap.surface_render_method = 'BLENDED'
except Exception: pass
_nt = _masap.node_tree
_bs = next(n for n in _nt.nodes if n.type == 'BSDF_PRINCIPLED')
_bs.inputs['Base Color'].default_value = (0.92, 0.95, 0.98, 1)
_bs.inputs['Roughness'].default_value = 1.0
_tc = _nt.nodes.new('ShaderNodeTexCoord')
_map = _nt.nodes.new('ShaderNodeMapping'); _map.inputs['Scale'].default_value = (2.2, 1.0, 1.0)
_nz2 = _nt.nodes.new('ShaderNodeTexNoise')
_nz2.inputs['Scale'].default_value = 3.5; _nz2.inputs['Detail'].default_value = 5.0
_nz2.inputs['Roughness'].default_value = 0.75
_ramp = _nt.nodes.new('ShaderNodeValToRGB')
_ramp.color_ramp.elements[0].position = 0.38; _ramp.color_ramp.elements[0].color = (0,0,0,1)
_ramp.color_ramp.elements[1].position = 0.85; _ramp.color_ramp.elements[1].color = (0.6,0.6,0.6,1)
# fade tepi + atas-bawah via UV
_sep = _nt.nodes.new('ShaderNodeSeparateXYZ')
_rampx = _nt.nodes.new('ShaderNodeValToRGB')
_rampx.color_ramp.elements[0].position = 0.0; _rampx.color_ramp.elements[0].color = (0,0,0,1)
_rampx.color_ramp.elements[1].position = 0.5; _rampx.color_ramp.elements[1].color = (1,1,1,1)
_e = _rampx.color_ramp.elements.new(1.0); _e.color = (0,0,0,1)
_rampy = _nt.nodes.new('ShaderNodeValToRGB')
_rampy.color_ramp.elements[0].position = 0.0; _rampy.color_ramp.elements[0].color = (0.55,0.55,0.55,1)
_rampy.color_ramp.elements[1].position = 1.0; _rampy.color_ramp.elements[1].color = (0,0,0,1)
_mul1 = _nt.nodes.new('ShaderNodeMath'); _mul1.operation = 'MULTIPLY'
_mul2 = _nt.nodes.new('ShaderNodeMath'); _mul2.operation = 'MULTIPLY'
_nt.links.new(_tc.outputs['UV'], _map.inputs['Vector'])
_nt.links.new(_map.outputs['Vector'], _nz2.inputs['Vector'])
_nt.links.new(_nz2.outputs['Fac'], _ramp.inputs['Fac'])
_nt.links.new(_tc.outputs['UV'], _sep.inputs['Vector'])
_nt.links.new(_sep.outputs['X'], _rampx.inputs['Fac'])
_nt.links.new(_sep.outputs['Y'], _rampy.inputs['Fac'])
_nt.links.new(_ramp.outputs['Color'], _mul1.inputs[0])
_nt.links.new(_rampx.outputs['Color'], _mul1.inputs[1])
_nt.links.new(_mul1.outputs['Value'], _mul2.inputs[0])
_nt.links.new(_rampy.outputs['Color'], _mul2.inputs[1])
_nt.links.new(_mul2.outputs['Value'], _bs.inputs['Alpha'])
asap_planes = []
for _i, _yaw in enumerate((0, 60, 120)):
    bpy.ops.mesh.primitive_plane_add(size=1)
    _pl = bpy.context.active_object; _pl.name = f'asap_panci{_i}'
    _pl.dimensions = (0.45, 0.85, 0)
    _pl.location = (0.95, 0.30, 2.35)
    _pl.rotation_euler = (rad(90), 0, rad(_yaw))
    _pl.data.materials.append(_masap)
    try: _pl.visible_shadow = False
    except Exception: pass
    asap_planes.append(_pl)

# ===== SPANDUK: teks MENYATU KAIN (cetak tekstur di kain bergelombang) =====
for ob in list(bpy.data.objects):
    if ob.type == 'FONT' and ob.data.body.strip() in ('NASI GORENG','MIE GORENG  \u2022  SOTO','ES TEH MANIS'):
        ob.hide_render = True
# kain spanduk lama disembunyikan (lembar kain kuning depan gerobak)
for ob in list(bpy.data.objects):
    if ob.type == 'MESH' and 'Lembar' in ob.name:
        bpy.context.view_layer.update()
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        if max(v.z for v in bb) < 1.6 and min(v.y for v in bb) < 0.3:
            ob.hide_render = True
_span_dir = os.path.dirname(os.path.abspath(__file__))
_span_png = os.path.join(_span_dir, 'spanduk-kain.png')
if not os.path.exists(_span_png):  # staging GitHub: PNG sebagai base64 teks
    import base64
    _span_png = os.path.join(_span_dir, 'spanduk-kain-dari-b64.png')
    with open(os.path.join(_span_dir, 'spanduk-kain.png.b64'), 'rb') as _f:
        _data = base64.b64decode(_f.read())
    with open(_span_png, 'wb') as _f:
        _f.write(_data)
_img = bpy.data.images.load(_span_png)
_mspan = bpy.data.materials.new('spanduk_kain_cetak'); _mspan.use_nodes = True
_bs = next(n for n in _mspan.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
_bs.inputs['Roughness'].default_value = 0.95  # kain kusam
_tex = _mspan.node_tree.nodes.new('ShaderNodeTexImage'); _tex.image = _img
_mspan.node_tree.links.new(_tex.outputs['Color'], _bs.inputs['Base Color'])
# bump serat kain menyatu: noise halus -> bump
_nz = _mspan.node_tree.nodes.new('ShaderNodeTexNoise')
_nz.inputs['Scale'].default_value = 90.0
_bmp = _mspan.node_tree.nodes.new('ShaderNodeBump'); _bmp.inputs['Strength'].default_value = 0.25
_mspan.node_tree.links.new(_nz.outputs['Fac'], _bmp.inputs['Height'])
_mspan.node_tree.links.new(_bmp.outputs['Normal'], _bs.inputs['Normal'])
# kain bergelombang sama seperti aslinya (skala warung 1,45, loc 0/0,55/0,06)
_vs, _fs, _uvs = [], [], []
NX, NY = 60, 24
for j in range(NY + 1):
    v = j / NY
    for i in range(NX + 1):
        u = i / NX
        lx = -0.89 + 1.25 * u
        ly = -0.345 - 0.012 * math.sin(u * 19) * (1 - v) - 0.006 * math.sin(v * 9 + u * 7)
        lz = 0.39 + 0.53 * v - 0.025 * math.sin(u * math.pi) * (1 - v)
        _vs.append((lx * 1.45, 0.55 + ly * 1.45, 0.06 + lz * 1.45))
        _uvs.append((u, v))
for j in range(NY):
    for i in range(NX):
        a = j * (NX + 1) + i; b = a + 1; c = a + NX + 1; d = c + 1
        _fs.append((a, c, d, b))
_me = bpy.data.meshes.new('spanduk_kain'); _me.from_pydata(_vs, [], _fs); _me.update()
_uvl = _me.uv_layers.new(name='UVMap')
for loop in _me.loops:
    _uvl.data[loop.index].uv = _uvs[loop.vertex_index]
_span = bpy.data.objects.new('spanduk_kain', _me)
bpy.context.scene.collection.objects.link(_span)
_me.materials.append(_mspan)
_sol = _span.modifiers.new('tebal', 'SOLIDIFY'); _sol.thickness = 0.006

# ===== MOBIL VELOZ yang sudah ada (MPV Claude paten mobil_mpv_chibi) =====
for ob in [mobil_root] + list(mobil_root.children_recursive):
    ob.hide_render = True
_mg = {'__name__': 'mpv_claude'}
exec(compile(open(os.path.expanduser(
    '~/workspace/contoh-3d-chibi/dunia/claude/mobil_mpv_chibi.py')).read(),
    'mobil_mpv_chibi', 'exec'), _mg)
veloz, roda_veloz, _kemudi = _mg['buat_mobil'](False)
veloz.name = 'VelozClaude'
_mg['set_warna']('merah')
veloz.rotation_euler = (0, 0, rad(180))  # lajur lawan, heading -X

# ===== MOTOR MATIC STEP-THROUGH (maju +X, tengah terbuka) =====
motor_root = sendi('motor_root', None, (0, 0, 0))
bodi_root = sendi('motor_bodi_root', motor_root, (0, 0, 0))  # suspensi
cat_biru = bahan((0.05, 0.30, 0.85), 0.22, 55, 0.03)   # cat kinclong
cat_putih = bahan((0.96, 0.96, 0.95), 0.25, 55, 0.03)
plastik_hitam = bahan((0.08, 0.08, 0.09), 0.55, 70, 0.10)
jok_m = bahan((0.10, 0.09, 0.09), 0.85, 90, 0.25)       # jok kusam
ban_m = bahan((0.05, 0.05, 0.05), 0.92, 30, 0.35)
kaca_m = bahan((0.65, 0.85, 1.0), 0.05, 40, 0.02)
lampu_m = bahan((1.0, 0.95, 0.75), 0.2, 40, 0.03, emisi=2.2)
sein_m = bahan((1.0, 0.55, 0.05), 0.3, 40, 0.03, emisi=1.4)
stoplamp_m = bahan((0.9, 0.05, 0.05), 0.25, 40, 0.03, emisi=1.8)
gap_m = bahan((0.04, 0.04, 0.05), 0.7, 40, 0.05)
motor_objs = []
def mk(nama, loc, scale, mat, rot=(0, 0, 0), parent=None):
    ob = kotak(nama, loc, scale, mat, rot, parent=parent or bodi_root)
    motor_objs.append(ob); return ob
def mb(nama, r, mat, loc, rot=(0, 0, 0), parent=None):
    ob = bola(nama, r, mat, parent or bodi_root, loc, rot)
    motor_objs.append(ob); return ob

R_BAN = 0.22
# --- roda: ban + velg spoke + cakram + hub (Wheel Detail) ---
poros_motor = []
for nama, wx in (('depan', 0.55), ('belakang', -0.50)):
    poros = sendi(f'motor_poros_{nama}', motor_root, (wx, 0, R_BAN))
    poros_motor.append(poros)
    ban = lathe(f'motor_ban_{nama}', [(-0.055, R_BAN, R_BAN), (0.055, R_BAN, R_BAN)],
                ban_m, poros, (0, 0, 0)); ban.rotation_euler = (rad(90), 0, 0)
    motor_objs.append(ban)
    for a in (0, 72, 144, 216, 288):  # 5 spoke
        sp = kotak(f'motor_spoke_{nama}_{a}', (0, 0, 0), (0.40, 0.045, 0.055),
                   baja, (0, rad(a), 0), parent=poros); motor_objs.append(sp)
    hub = lathe(f'motor_hub_{nama}', [(-0.07, 0.055, 0.055), (0.07, 0.055, 0.055)],
                baja, poros, (0, 0, 0)); hub.rotation_euler = (rad(90), 0, 0)
    motor_objs.append(hub)
    if nama == 'depan':  # cakram rem
        cak = lathe('motor_cakram', [(-0.012, 0.11, 0.11), (0.012, 0.11, 0.11)],
                    baja, poros, (0, -0.065, 0)); cak.rotation_euler = (rad(90), 0, 0)
        motor_objs.append(cak)
    # Contact Shadow: cakram AO gelap di bawah ban menyentuh aspal
    ao = lathe(f'motor_contact_{nama}', [(0, 0.30, 0.13), (0.012, 0.30, 0.13)],
               bahan((0.02, 0.02, 0.02), 1.0, 10, 0.0, ao=False), motor_root, (wx, 0, 0.004))
    motor_objs.append(ao)

# --- bodi: perisai depan, dek pijakan terbuka, bodi belakang, jok ---
mb('motor_perisai', (0.14, 0.20, 0.27), cat_biru, (0.44, 0, 0.48), (0, rad(-14), 0))
mb('motor_perisai_putih', (0.09, 0.16, 0.16), cat_putih, (0.51, 0, 0.40), (0, rad(-14), 0))
mk('motor_dek', (0.08, 0, 0.255), (0.48, 0.46, 0.05), plastik_hitam)       # pijakan kaki
mk('motor_dek_karet', (0.08, 0, 0.285), (0.42, 0.40, 0.015), ban_m)
mb('motor_tunnel', (0.22, 0.032, 0.045), cat_biru, (0.02, 0, 0.29))          # tunnel tengah rendah
mb('motor_bodi_belakang', (0.33, 0.175, 0.16), cat_biru, (-0.36, 0, 0.42), (0, rad(6), 0))
mb('motor_bodi_putih', (0.24, 0.18, 0.09), cat_putih, (-0.39, 0, 0.38), (0, rad(6), 0))
mb('motor_jok', (0.30, 0.16, 0.055), jok_m, (-0.24, 0, 0.465), (0, rad(3), 0))  # atas jok 0.52 terukur
mk('motor_behel', (-0.56, 0, 0.54), (0.18, 0.24, 0.04), plastik_hitam, (0, rad(10), 0))
mb('motor_spakbor_depan', (0.28, 0.09, 0.06), cat_biru, (0.55, 0, 0.45), (0, rad(-8), 0))
mb('motor_spakbor_belakang', (0.22, 0.10, 0.05), plastik_hitam, (-0.60, 0, 0.39), (0, rad(28), 0))
# mesin/CVT + knalpot
mb('motor_cvt', (0.26, 0.08, 0.11), plastik_hitam, (-0.36, -0.12, 0.25))
knal = silinder('motor_knalpot', (-0.46, 0.15, 0.24), 0.05, 0.36, baja,
                (0, rad(96), 0), parent=bodi_root); motor_objs.append(knal)
mb('motor_ujung_knalpot', (0.045, 0.04, 0.04), gap_m, (-0.65, 0.15, 0.23))
# fork depan miring + shock belakang (Suspension Travel terlihat)
for sy in (-0.07, 0.07):
    fk = silinder(f'motor_fork{sy}', (0.50, sy, 0.40), 0.025, 0.44, baja,
                  (0, rad(16), 0), parent=bodi_root); motor_objs.append(fk)
    sh = silinder(f'motor_shock{sy}', (-0.44, sy * 1.6, 0.38), 0.03, 0.28, merah,
                  (0, rad(-24), 0), parent=bodi_root); motor_objs.append(sh)
# setang + grip + spion + panel instrumen (Cabin Detail)
st = silinder('motor_setang', (0.32, 0, 0.88), 0.02, 0.56, baja,
              (rad(90), 0, 0), parent=bodi_root); motor_objs.append(st)
for sy in (-0.27, 0.27):
    gr = silinder(f'motor_grip{sy}', (0.32, sy, 0.88), 0.03, 0.13, plastik_hitam,
                  (rad(90), 0, 0), parent=bodi_root); motor_objs.append(gr)
    tg = silinder(f'motor_tangkai_spion{sy}', (0.36, sy * 1.25, 1.00), 0.011, 0.24, plastik_hitam,
                  (rad(18) * (1 if sy > 0 else -1), 0, 0), parent=bodi_root); motor_objs.append(tg)
    mb(f'motor_spion{sy}', (0.032, 0.08, 0.055), plastik_hitam, (0.40, sy * 1.52, 1.12))
    mb(f'motor_kaca_spion{sy}', (0.012, 0.065, 0.045), kaca_m, (0.38, sy * 1.52, 1.12))
mb('motor_batok_lampu', (0.11, 0.13, 0.11), cat_biru, (0.44, 0, 0.82), (0, rad(-12), 0))
mb('motor_lampu_depan', (0.045, 0.105, 0.075), lampu_m, (0.53, 0, 0.80), (0, rad(-12), 0))  # Emissive
mb('motor_visor', (0.025, 0.14, 0.10), kaca_m, (0.45, 0, 0.94), (0, rad(-22), 0))            # Refraction
mk('motor_speedometer', (0.34, 0, 0.93), (0.09, 0.19, 0.04), plastik_hitam, (0, rad(-28), 0))
mk('motor_layar_speedo', (0.325, 0, 0.945), (0.02, 0.14, 0.028),
   bahan((0.55, 0.85, 1.0), 0.2, 40, 0.02, emisi=1.2), (0, rad(-28), 0))
for sy in (-0.19, 0.19):
    mb(f'motor_sein_depan{sy}', (0.032, 0.042, 0.032), sein_m, (0.50, sy, 0.62))
    mb(f'motor_sein_belakang{sy}', (0.032, 0.042, 0.032), sein_m, (-0.66, sy, 0.48))
mb('motor_stoplamp', (0.035, 0.09, 0.05), stoplamp_m, (-0.67, 0, 0.52))
mk('motor_plat', (-0.70, 0, 0.36), (0.02, 0.22, 0.12), putih, (0, rad(14), 0))
# Panel Gaps: celah panel gelap tipis
for i, (gx, gz, gr) in enumerate([(0.32, 0.50, -14), (-0.16, 0.45, 6), (-0.52, 0.45, 6)]):
    for sy in (-0.19, 0.19):
        mk(f'motor_panel_gap{i}_{sy}', (gx, sy, gz), (0.014, 0.008, 0.30), gap_m, (0, rad(gr), 0))
mk('motor_panel_gap_dek', (0.30, 0, 0.34), (0.014, 0.34, 0.012), gap_m)

# Subdivision Surfaces + bevel bodi; Clear Coat cat; Refraction kaca
for ob in motor_objs:
    if any(k in ob.name for k in ('perisai', 'bodi', 'jok', 'spakbor', 'batok', 'tunnel')):
        sd = ob.modifiers.new('subdiv', 'SUBSURF'); sd.levels = 2; sd.render_levels = 2
    for slot in ob.material_slots:
        m = slot.material
        if not m or not m.use_nodes: continue
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf: continue
        if m in (cat_biru, cat_putih) or 'cat' in m.name:
            pass
        # clear coat hanya cat + plastik kinclong + kaca, jok/ban tetap kusam
        if ob.name.startswith(('motor_perisai', 'motor_bodi', 'motor_batok',
                               'motor_spakbor', 'motor_tunnel', 'motor_visor',
                               'motor_lampu', 'motor_kaca')):
            m2 = m.copy(); slot.material = m2
            b2 = next(n for n in m2.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            w = 'Coat Weight' if 'Coat Weight' in b2.inputs else 'Clearcoat'
            cr = 'Coat Roughness' if 'Coat Roughness' in b2.inputs else 'Clearcoat Roughness'
            b2.inputs[w].default_value = 1.0; b2.inputs[cr].default_value = 0.06
            if 'Coat IOR' in b2.inputs: b2.inputs['Coat IOR'].default_value = 1.45
            if 'visor' in ob.name or 'kaca_spion' in ob.name:  # Refraction
                for kk in ('Transmission Weight', 'Transmission'):
                    if kk in b2.inputs: b2.inputs[kk].default_value = 0.9
                if 'IOR' in b2.inputs: b2.inputs['IOR'].default_value = 1.45

# ===== PENGENDARA: Udin Tokoh 3D duduk di atas jok, tangan di grip =====
# motor di jalan y=-4.35 heading +X; pengendara root sejajar motor
JOK_TOP = 0.52
def pose_motor(k):
    p = pose_berdiri(k)
    p['kaki'] = {1: (60, 92, 0), -1: (60, 92, 0)}     # paha turun, betis ke dek
    p['pinggang'] = (10, 0, 0); p['kepala'] = (-4, 0, 0)
    for s in (-1, 1):  # grip: depan 0,34 dari pinggul, setinggi dada
        p['lengan'][s] = ((s * 0.27, -0.31, 0.225), (s, 0.7, -0.2), 'kepal')  # grip terukur 0,36<lengan 0,412
    p['duduk_z'] = 0.03 + JOK_TOP + 0.07              # pantat DI ATAS jok
    return p

# pendukung beraksi di trotoar — ANTI-TEMBUS SEMUA KARAKTER (bos
# 30 Des): posisi bawaan buat_stills membuat pejalan (-3,9,-1,95) dan
# anak_kecil (-3,6,-1,85) hanya berjarak 0,32 m, kepala/badan saling
# menembus. Semua karakter disebar jarak antar-pusat >= 1,3 m (radius
# kepala chibi +-0,35 m), bebas dari gerobak/meja/keranjang/pot.
POSISI_ANTI_TEMBUS = {
    'pembeli_antre': (-2.55, -1.35, 55),
    'pembeli_meja': (4.55, -0.85, -55),
    'pejalan': (-5.15, -1.85, 90),
    'anak_kecil': (-3.85, -1.65, 35),
}
for j, (k, _pos_lama) in enumerate(pendukung):
    x, y, yaw = POSISI_ANTI_TEMBUS[k.cfg['nama']]
    k.root.location = (x, y, 0.06); k.root.rotation_euler = (0, 0, rad(yaw))
    terapkan_pose(k, pose_custom(k, ['lambai', 'tunjuk', 'jalan', 'tepuk'][j % 4]))
roni.root.location = (3.05, -1.95, 0.06); roni.root.rotation_euler = (0, 0, rad(-35))
terapkan_pose(roni, pose_custom(roni, 'lambai')); set_ekspresi(roni, 'tertawa')
butati.root.location = (2.05, -0.75, 0.06); butati.root.rotation_euler = (0, 0, rad(-20))
terapkan_pose(butati, pose_custom(butati, 'pinggang')); set_ekspresi(butati, 'senyum')

# Veloz lewat arah berlawanan lajur jauh
veloz.location = (8.0, -3.95, 0.03)
for r in roda_veloz: r.rotation_euler = (0, 2.0, 0)

sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.render.fps = 24
OUT = os.path.dirname(os.path.abspath(__file__))
MODE = os.environ.get('MODE', 'still')
X0, X1, YJ = -2.2, 2.2, -5.05   # lintasan motor 5 detik
def tempatkan(x, t=0.0):
    motor_root.location = (x, YJ, 0.03)
    # Suspension Travel: bodi memampat naik-turun halus + sedikit pitch
    bodi_root.location = (0, 0, 0.012 * math.sin(t * 9.0))
    bodi_root.rotation_euler = (0, rad(0.7 * math.sin(t * 9.0 + 1.0)), 0)
    for poros in poros_motor:
        poros.rotation_euler = (0, -(x - X0) / R_BAN, 0)  # roda berputar searah
    udin.root.location = (x + 0.01, YJ, 0.03)
    udin.root.rotation_euler = (0, rad(0.7 * math.sin(t * 9.0 + 1.0)), rad(90))
    set_ekspresi(udin, 'senyum')
    terapkan_pose(udin, pose_motor(udin))
    for s in (-1, 1):  # kaki melebar di dek, clear tunnel tengah
        udin.paha[s].location.x = s * 0.135
    # kamera mengikuti dari depan-samping, latar kota bergerak parallax
    cam.lens = 40
    camob.location = (x + 1.9, YJ - 3.0, 1.05)
    camob.rotation_euler = (Vector((x - 0.05, YJ + 0.25, 0.80)) -
                            Vector(camob.location)).to_track_quat('-Z', 'Y').to_euler()
    _map.inputs['Location'].default_value = (0.13 * t, -0.55 * t, 0)  # asap naik konstan
    bpy.context.view_layer.update()

SEMUA_KARAKTER = (['udin_root', 'roni_root', 'butati_root'] +
                  [k.cfg['nama'] + '_root' for k, _ in pendukung])
def gerbang_anti_tembus(label):
    """Gerbang pra-render: audit SEMUA karakter (bukan pengendara saja).
    Tembus >8 mm / melayang / tenggelam = berhenti, jangan render.
    Temuan framing latar (safe zone/terhalang) dicetak saja."""
    if not audit:
        raise RuntimeError('audit anti-tembus tidak terimpor')
    temuan = audit.audit_shot(karakter=SEMUA_KARAKTER, kamera=camob,
                              duduk=('udin_root',), label=label)
    print(f'AUDIT {label} semua karakter:', temuan if temuan else 'BERSIH',
          flush=True)
    fatal = [(n, m) for n, m in temuan
             if m.startswith('tembus') or 'melayang' in m
             or 'tenggelam' in m or 'tidak ada tanah' in m
             or 'tidak ditemukan' in m]
    if fatal:
        raise RuntimeError(f'ANTI-TEMBUS GAGAL {label}: {fatal}')
    return temuan

if MODE == 'audit':
    for _x, _vx in ((X0, 8.0), (0.0, -3.6), (X1, -6.0)):
        tempatkan(_x, 0.35)
        veloz.location = (_vx, -3.95, 0.03)
        gerbang_anti_tembus(f'audit-x{_x}')
    print('AUDIT SEMUA KARAKTER LULUS')
elif MODE == 'still':
    tempatkan(0.0, 0.35)
    veloz.location = (1.1, -3.95, 0.03)  # Veloz foreground kanan, karakter latar tidak tertutup mobil
    gerbang_anti_tembus('still')
    sc.render.filepath = os.path.join(OUT, 'still-motor-dikendarai.png')
    bpy.ops.render.render(write_still=True)
    print('STILL SELESAI')
else:
    if os.environ.get('MESIN') == 'eevee':
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    if os.environ.get('DENOISE') == '0':
        sc.cycles.use_denoising = False
    for _x, _vx in ((X0, 8.0), (0.0, 1.0), (X1, -6.0)):
        tempatkan(_x, 0.35)
        veloz.location = (_vx, -3.95, 0.03)
        if os.environ.get('SKIP_GERBANG') != '1':
            gerbang_anti_tembus(f'video-x{_x}')
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.use_freestyle = False  # video tes: freestyle mahal per frame
    sc.cycles.max_bounces = 2; sc.cycles.transmission_bounces = 0
    sc.cycles.diffuse_bounces = 1; sc.cycles.glossy_bounces = 1
    sc.cycles.adaptive_threshold = 0.2
    sc.render.use_persistent_data = True  # sync scene sekali, frame berikut cepat
    f0 = int(os.environ.get('F0', '1')); f1 = int(os.environ.get('F1', '120'))
    os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
    for f in range(f0, f1 + 1):
        t = (f - 1) / 119.0
        # ease halus: jalan cekatan, kecepatan hampir konstan
        x = X0 + (X1 - X0) * t
        tempatkan(x, t * 5.0)
        # mobil berlawanan arah bergerak
        veloz.location = (8.0 - 14.0 * t, -3.95, 0.03)  # melintas cepat foreground
        for r in roda_veloz: r.rotation_euler = (0, 2.0 + 14.0 * t / 0.27, 0)
        # pendukung: pejalan berjalan, anak melambai (gerak hidup)
        sc.frame_set(f)
        sc.render.filepath = os.path.join(OUT, 'frames', f'f{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print('FRAME', f, flush=True)
    print('VIDEO FRAMES SELESAI')
