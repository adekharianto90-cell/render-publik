# buat_video_penuh.py — Balap Liar render PENUH (1 Jan 2027)
# 12 adegan sesuai still v5 yang disetujui, 78,5 dtk, 24 fps, 1884 frame.
# Semua paten terbaru: wajah SETIAP karakter cerita sendiri tidak serempak,
# teks papan sesuai ukuran tidak keluar papan + menyatu permukaan,
# frame fokus karakter berbicara/utama, setiap kegiatan diekspos,
# adegan TABRAKAN kontinu (ngebut -> saat tabrakan -> sesudah),
# tanpa garis angin/ekor lampu, dialog formasi V cheat kamera,
# anti-tembus audit keyframe, NMAX QENNAN 1 motor 1 warna + roda
# berputar sesuai jarak, uap asap konstan, reaction beat, camera shake,
# shot variation hard-cut, gerak fleksibel bob/overlap beda fase,
# penonton berimprovisasi tidak serempak, kedip tidak serempak,
# paten render bahan() + palette Standard + DOF f/4 + motion blur.
# VO/SFX: audio-v2 (hook 8 dtk) + audio-lanjutan (70,5 dtk), digabung lokal.
import bpy, math, os, random
from mathutils import Vector, Euler
BASE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('NO_AUDIT', '1')  # audit dijalankan di bawah, sekali

CAPTURE = []
def capture(nama, idx, pos, tgt, lens, duduk=None,
            sembunyi_prefix=(), sembunyi_nama=()):
    snap = {}
    for o in bpy.data.objects:
        snap[o.name] = (tuple(o.location), tuple(o.rotation_euler),
                        tuple(o.scale), bool(o.hide_render))
    kunci = {}
    for o in bpy.data.objects:
        if o.data and hasattr(o.data, 'shape_keys') and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks:
                kunci[(o.name, kb.name)] = kb.value
    CAPTURE.append(dict(nama=nama, idx=idx, pos=tuple(pos), tgt=tuple(tgt),
                        lens=lens, duduk=set(duduk or ()),
                        sembunyi_prefix=tuple(sembunyi_prefix),
                        sembunyi_nama=set(sembunyi_nama),
                        snap=snap, kunci=kunci))
    print('CAPTURE', nama, 'objek', len(snap), flush=True)

src = open(os.path.join(BASE, 'buat_stills_v5.py')).read()
assert 'bpy.ops.render.render(write_still=True)' in src
src = src.replace(
    'bpy.ops.render.render(write_still=True)',
    'capture(nama, idx, pos, tgt, lens, duduk, sembunyi_prefix, sembunyi_nama)')
exec(compile(src, 'buat_stills_v5', 'exec'), globals())
assert len(CAPTURE) == 12, len(CAPTURE)

FPS = 24
SEG = [int(x) for x in os.environ.get(
    'SEG_LIST', '96,96,204,240,204,72,60,72,216,240,180,204').split(',')]
assert len(SEG) == 12
TOTAL = sum(SEG)
MULAI = [1]
for _s in SEG[:-1]:
    MULAI.append(MULAI[-1] + _s)
random.seed(11)
# Hanya adegan yang overlap rentang render chunk yang dianimasikan/
# di-keyframe (build per chunk jauh lebih ringan). TEST_FRAMES: adegan
# dari frame uji. Tanpa rentang: semua adegan.
if os.environ.get('TEST_FRAMES'):
    _tf=[int(x) for x in os.environ['TEST_FRAMES'].split(',')]
    ACTIVE={si for si in range(12)
            if any(MULAI[si] <= f < MULAI[si]+SEG[si] for f in _tf)}
elif os.environ.get('FRAME_START'):
    _fs=int(os.environ['FRAME_START']); _fe=int(os.environ.get('FRAME_END',TOTAL))
    ACTIVE={si for si in range(12)
            if MULAI[si] <= _fe and MULAI[si]+SEG[si]-1 >= _fs}
else:
    ACTIVE=set(range(12))
print('ACTIVE_SCENES',sorted(ACTIVE),flush=True)

def ease(t): return t * t * (3 - 2 * t)
def clamp01(x): return max(0.0, min(1.0, x))

# objek bergerak khusus per adegan (root motor + prop)
MOTOR = {0: ['nmax_dimas_root', 'nmax_lawan_root'],
         1: ['nmax_dimas_root', 'nmax_lawan_root'],
         4: ['nmax_dimas4_root'],
         5: ['nmax_jatuh_root'], 6: ['nmax_jatuh_root'], 7: ['nmax_jatuh_root']}
PENUMPANG = {'nmax_dimas_root': 'dimas1_root', 'nmax_lawan_root': 'lawan1_root',
             'nmax_dimas4_root': 'dimas4_root', 'nmax_jatuh_root': 'dimas5_root'}
PROP_IKUT = {3: (['uang_curi0', 'uang_curi1', 'uang_curi2'], 'dimas3_root'),
             4: (['uang_taruhan0', 'uang_taruhan1', 'uang_taruhan2',
                  'uang_taruhan3'], 'teman4_root')}

def roda_dari(root_name):
    o = bpy.data.objects.get(root_name)
    if not o: return []
    return [c for c in o.children_recursive
            if c.name.startswith(('Roda_Depan', 'Roda_Belakang'))]

def set_snap(cap, name):
    o = bpy.data.objects[name]
    loc, rot, scl, _h = cap['snap'][name]
    o.location = loc; o.rotation_euler = rot; o.scale = scl
    return o

def key(o, f, loc=True, rot=True, scl=False):
    if loc: o.keyframe_insert('location', frame=f)
    if rot: o.keyframe_insert('rotation_euler', frame=f)
    if scl: o.keyframe_insert('scale', frame=f)

def lerp3(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

# keturunan Dimas5 untuk interpolasi pose tabrakan (adegan 6->7->8)
MATA_PER_KARAKTER = {}
for _o in bpy.data.objects:
    if '_mata' in _o.name:
        MATA_PER_KARAKTER.setdefault(_o.name.split('_mata')[0], []).append(_o)
d5_root = bpy.data.objects['dimas5_root']
D5_TURUNAN = [o.name for o in d5_root.children_recursive]

for si, cap in enumerate(CAPTURE):
    if si not in ACTIVE: continue
    idx = cap['idx']; f0 = MULAI[si]; seg = SEG[si]
    chars = shots[idx][2]; duduk = cap['duduk']
    pos0, tgt0, lens0 = cap['pos'], cap['tgt'], cap['lens']
    drift = 0.0 if si == 11 else (0.25 if si % 2 == 0 else -0.25)
    for lf in list(range(0, seg, 2 if si in (6,7) else 3)) + [seg - 1]:
        f = f0 + lf; t = lf / max(1, seg - 1); e = ease(t)
        delta = {}
        # --- karakter: bob/step/improvisasi beda fase ---
        for cname in chars:
            if si in (6, 7) and cname == 'dimas5_root':
                continue  # diinterpolasi khusus di bawah
            o = set_snap(cap, cname)
            fase = (abs(hash(cname)) % 628) / 100.0
            dx = dy = dz = 0.0; roll = pitch = yaw = 0.0
            penonton = cname.startswith('penonton')
            if penonton:  # melompat sorak tidak serempak
                dz = 0.075 * abs(math.sin(f * 0.42 + fase))
                roll = 0.05 * math.sin(f * 0.35 + fase)
            elif cname == 'starter_root':
                dz = 0.05 * abs(math.sin(f * 0.5 + fase))
                yaw = 0.10 * math.sin(f * 0.22)
            elif si == 2 and cname == 'dimas2_root':  # melangkah melawan
                s = math.sin(t * math.pi * 2)
                dx, dy = -0.30 * s, 0.16 * s
                dz = 0.035 * abs(math.sin(t * math.pi * 8))
                yaw = 0.06 * math.sin(t * math.pi * 2)
            elif si == 3 and cname == 'dimas3_root':  # melangkah pergi bawa uang
                dx, dy = -0.55 * e, -0.42 * e
                dz = 0.04 * abs(math.sin(t * math.pi * 10)) * (1 - t * 0.4)
            elif si == 4 and cname == 'teman4_root':  # mendekat menyodorkan uang
                dx, dy = -0.34 * e, -0.18 * e
                dz = 0.03 * abs(math.sin(t * math.pi * 8))
            elif si == 4 and cname == 'teman4b_root':
                dz = 0.06 * abs(math.sin(f * 0.45 + fase))
            elif si == 5 and cname in ('teman5_root', 'teman5b_root'):
                dz = 0.07 * abs(math.sin(f * 0.46 + fase))
            elif si in (6, 7) and cname in ('teman5_root', 'teman5b_root'):
                # berlari mendekat menolong: interpolasi snapshot antar-adegan
                prev = CAPTURE[si - 1]['snap'][cname]
                cur = cap['snap'][cname]
                tt = ease(clamp01(t * 1.5)) if si == 7 else ease(t)
                o.location = lerp3(prev[0], cur[0], tt)
                o.location.z += 0.05 * abs(math.sin(f * 0.55 + fase)) * (1 - tt)
                o.rotation_euler = lerp3(prev[1], cur[1], tt)
                delta[cname] = (0.0, 0.0, 0.0); key(o, f); continue
            elif si == 10 and cname == 'pembeli8_root':  # melangkah ke gerobak
                dy = 0.42 * e; dx = 0.18 * e
                dz = 0.035 * abs(math.sin(t * math.pi * 9)) * (1 - t * 0.5)
            elif si == 10 and cname in ('dimas8_root', 'ibu8_root'):
                dz = 0.022 * abs(math.sin(f * 0.55 + fase))  # kerja
                pitch = 0.03 * math.sin(f * 0.55 + fase)
            elif si == 11 and cname == 'dimas9_root':  # mendekat memeluk
                dx = 0.08 * e; dz = 0.02 * abs(math.sin(t * math.pi * 5))
            elif si == 11 and cname == 'ayah9_root':
                dx = -0.07 * e; dz = 0.015 * abs(math.sin(t * math.pi * 5 + 1))
            elif cname in duduk:  # duduk/terbaring/naik motor: napas + getar
                dz = 0.008 * math.sin(f * 0.18 + fase)
                if si in (0, 1, 5):
                    dz += 0.006 * math.sin(f * 2.4 + fase)  # micro-vibration
            else:  # berdiri: sway improvisasi
                dz = 0.02 * abs(math.sin(f * 0.42 + fase))
                dx = 0.03 * math.sin(f * 0.11 + fase)
                roll = 0.02 * math.sin(f * 0.3 + fase)
            o.location = (o.location.x + dx, o.location.y + dy, o.location.z + dz)
            r = o.rotation_euler
            o.rotation_euler = (r.x + roll, r.y + pitch, r.z + yaw)
            delta[cname] = (dx, dy, dz); key(o, f)
            # kedip tidak serempak: mata karakter ini
            nm = cname[:-5] if cname.endswith('_root') else cname
            kedip = 1.0
            ph = (f + int(fase * 37)) % 97
            if ph < 5:
                kedip = 0.12 + 0.88 * abs(ph - 2) / 2.5
            for mo in MATA_PER_KARAKTER.get(nm, []):
                if mo.name in cap['snap']:
                    set_snap(cap, mo.name)
                    mo.scale.z *= kedip
                    mo.keyframe_insert('scale', frame=f)
        # --- motor + penumpang + roda ---
        motor_dx = 0.0
        for mname in MOTOR.get(si, []):
            if mname not in bpy.data.objects: continue
            o = set_snap(cap, mname)
            if si == 0:  # start: rev lalu meluncur ease-in
                motor_dx = 2.3 * ease(clamp01((t - 0.35) / 0.65)) ** 1.4
                dz = 0.005 * math.sin(f * 2.6)
            elif si == 1:  # salip miring terus melaju
                motor_dx = 1.7 * e; dz = 0.005 * math.sin(f * 2.6)
                o.location.y += (0.22 if 'lawan' in mname else -0.18) * e
            elif si == 4:  # idle saja, sesuai cerita tantangan
                motor_dx = 0.0; dz = 0.004 * math.sin(f * 2.6)
            elif si == 5:  # ngebut tikungan mendekati titik tabrakan
                motor_dx = 0.55 * e; dz = 0.005 * math.sin(f * 2.8)
                r = o.rotation_euler
                o.rotation_euler = (r.x - 0.10 * e, r.y, r.z + 0.08 * e)
            elif si in (6, 7):  # roboh: interpolasi snapshot
                prev = CAPTURE[si - 1]['snap'][mname]; cur = cap['snap'][mname]
                tt = ease(clamp01(t * 1.6)) if si == 7 else ease(clamp01(t * 1.25))
                o.location = lerp3(prev[0], cur[0], tt)
                if si == 6:
                    o.location.x += 0.55 * (1 - tt)  # sambungan dari ngebut
                o.rotation_euler = lerp3(prev[1], cur[1], tt)
                key(o, f); continue
            else:
                dz = 0.0
            o.location = (o.location.x + motor_dx, o.location.y, o.location.z + dz)
            key(o, f)
            penumpang = PENUMPANG.get(mname)
            if penumpang in delta and si in (0, 1, 5):
                po = bpy.data.objects[penumpang]
                po.location.x += motor_dx
                if si == 1:
                    po.location.y += (0.22 if 'lawan' in mname else -0.18) * e
                key(po, f)
            for roda in roda_dari(mname):  # roda sesuai jarak/radius
                if roda.name not in cap['snap']: continue
                set_snap(cap, roda.name)
                roda.rotation_euler.y -= motor_dx / 0.27
                roda.keyframe_insert('rotation_euler', frame=f)
        # --- Dimas5 interpolasi pose tabrakan kontinu ---
        if si in (6, 7):
            prev = CAPTURE[si - 1]; cur = cap
            tt = ease(clamp01(t * 1.25)) if si == 6 else ease(clamp01(t * 1.6))
            for name in ['dimas5_root'] + D5_TURUNAN:
                if name not in prev['snap'] or name not in cur['snap']: continue
                o = bpy.data.objects[name]
                o.location = lerp3(prev['snap'][name][0], cur['snap'][name][0], tt)
                o.rotation_euler = lerp3(prev['snap'][name][1],
                                          cur['snap'][name][1], tt)
                o.scale = lerp3(prev['snap'][name][2], cur['snap'][name][2], tt)
                if si == 6 and name == 'dimas5_root':
                    o.location.x += 0.55 * (1 - tt)
                if si == 7 and name == 'dimas5_root':
                    o.location.z += 0.008 * math.sin(f * 0.18) * tt  # napas
                key(o, f, scl=True)
            for (oname, kbname), vcur in cur['kunci'].items():
                if not oname.startswith('dimas5'): continue
                vprev = prev['kunci'].get((oname, kbname), vcur)
                kb = bpy.data.objects[oname].data.shape_keys.key_blocks[kbname]
                kb.value = vprev + (vcur - vprev) * tt
                kb.keyframe_insert('value', frame=f)
            for name in ('helm_lepas', 'kaca_helm'):
                if name in prev['snap'] and name in cur['snap']:
                    o = bpy.data.objects[name]
                    o.location = lerp3(prev['snap'][name][0], cur['snap'][name][0], tt)
                    o.rotation_euler = (0, -2.2 * tt, 0)  # menggelinding
                    key(o, f)
        # --- prop ikut pemilik (uang tidak bergeser sendiri) ---
        if si in PROP_IKUT:
            props, pemilik = PROP_IKUT[si]
            dx, dy, dz = delta.get(pemilik, (0, 0, 0))
            for pname in props:
                if pname not in cap['snap']: continue
                o = set_snap(cap, pname)
                o.location = (o.location.x + dx, o.location.y + dy,
                              o.location.z + dz)
                key(o, f)
        if si == 0 and 'bendera_start' in cap['snap']:
            o = set_snap(cap, 'bendera_start')
            o.rotation_euler.z += 0.35 * math.sin(f * 0.35) * (1 - t)
            key(o, f)
        # --- percikan + debu tabrakan ---
        if si in (6, 7):
            for o in percikan:
                if o.name not in cap['snap']: continue
                set_snap(cap, o.name)
                s = (0.4 + 1.3 * ease(clamp01(t * 2))) if si == 6 else max(0.01, 1 - t * 2)
                o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
            for o in debu:
                if o.name not in cap['snap']: continue
                set_snap(cap, o.name)
                o.location.x += 0.5 * t; o.location.z += 0.25 * t
                key(o, f)
        # --- uap wajan asap konstan naik loop ---
        if si == 10:
            for i, o in enumerate(uap):
                if o.name not in cap['snap']: continue
                set_snap(cap, o.name)
                ph = (t * 2.2 + i / len(uap)) % 1.0
                o.location.z = 1.62 + ph * 0.95
                o.location.x += 0.06 * math.sin(ph * 6 + i)
                s = 0.7 + ph * 0.9; o.scale = (s, s, s)
                key(o, f, scl=True)
        # --- kamera: fokus pembicara, push-in, drift, shake, reaction beat ---
        zoom = 1 - 0.10 * e
        beat = 0.05 * math.exp(-((t - 0.62) ** 2) / 0.004)
        amp = 0.020 if si in (0, 1, 5, 6) else 0.011
        sx = amp * math.sin(f * 1.7); sy = amp * math.sin(f * 2.3 + 1.3)
        sz = amp * 0.6 * math.sin(f * 2.9 + 0.5)
        tgt = list(tgt0)
        if si in (0, 1, 5):
            tgt[0] += motor_dx * 0.65  # kamera mengikuti Dimas
        if si == 6:
            tgt[0] -= 0.45 * (1 - t)  # Dimas terlempar tetap dalam frame
        pos = (tgt[0] + (pos0[0] - tgt0[0]) * zoom + drift * e + sx,
               tgt[1] + (pos0[1] - tgt0[1]) * zoom + sy,
               tgt[2] + (pos0[2] - tgt0[2]) * zoom + 0.15 * e + sz)
        kamera(pos, tuple(tgt), lens0 * (1 + beat))
        cam_data.dof.use_dof = True
        cam_data.dof.focus_distance = (Vector(tgt) - Vector(pos)).length
        cam_data.dof.aperture_fstop = 4.0
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        cam_data.keyframe_insert('lens', frame=f)
        cam_data.dof.keyframe_insert('focus_distance', frame=f)

# visibilitas + latar per adegan (hard cut)
semua = []
for _n, objs, _c, _d, _k, _bg, _s in shots:
    semua += objs
semua += percikan + debu + uap + uang_beli + [kantong]
for si, cap in enumerate(CAPTURE):
    if si not in ACTIVE: continue
    idx = cap['idx']; f0 = MULAI[si]
    objs = shots[idx][1]; sembunyi = shots[idx][6]
    for o in semua:
        o.hide_render = (o not in objs and o not in percikan + debu + uap
                         + uang_beli + [kantong]) or (o in sembunyi) or \
            any(o.name.startswith(p) for p in cap['sembunyi_prefix']) or \
            o.name in cap['sembunyi_nama']
        if o in percikan:
            o.hide_render = si != 6
        elif o in debu:
            o.hide_render = si not in (6, 7)
        elif o in uap or o in uang_beli or o is kantong:
            o.hide_render = si != 10
        o.hide_viewport = o.hide_render
        o.keyframe_insert('hide_render', frame=f0)
    if si > 0:
        latar(*shots[CAPTURE[si - 1]['idx']][5])
        _bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
        _bg.inputs['Color'].keyframe_insert('default_value', frame=f0 - 1)
        _bg.inputs['Strength'].keyframe_insert('default_value', frame=f0 - 1)
    latar(*shots[idx][5])
    _bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
    _bg.inputs['Color'].keyframe_insert('default_value', frame=f0)
    _bg.inputs['Strength'].keyframe_insert('default_value', frame=f0)

# wajah tiap adegan dikunci constant di awal adegan (tidak morph antar-cut,
# kecuali Dimas5 yang sudah diinterpolasi tabrakan)
for si, cap in enumerate(CAPTURE):
    if si not in ACTIVE: continue
    for (oname, kbname), v in cap['kunci'].items():
        if si in (6, 7) and oname.startswith('dimas5'):
            continue
        kb = bpy.data.objects[oname].data.shape_keys.key_blocks[kbname]
        kb.value = v
        kb.keyframe_insert('value', frame=MULAI[si])

sc.render.engine = 'CYCLES'
sc.cycles.samples = int(os.environ.get('SAMPLES', '3'))
sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 4
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
sc.render.resolution_x = 720; sc.render.resolution_y = 1280
sc.render.resolution_percentage = int(os.environ.get('RES_PCT', '40'))
sc.render.image_settings.file_format = 'PNG'
sc.render.fps = FPS
sc.view_settings.view_transform = 'Standard'
try: bloom(sc)
except Exception as ex: print('BLOOM_GAGAL', ex)

if audit and os.environ.get('AUDIT_PENUH'):
    for si, cap in enumerate(CAPTURE):
        if si not in ACTIVE: continue
        idx = cap['idx']
        sc.frame_set(MULAI[si] + SEG[si] // 2)
        bpy.context.view_layer.update()
        for _o in semua:
            _o.hide_viewport = _o.hide_render
        temuan = audit.audit_shot(
            karakter=shots[idx][2], kamera=cam, duduk=cap['duduk'],
            csv_path=os.path.join(BASE, f'audit-penuh-{cap["nama"]}.csv'),
            label=cap['nama'])
        print(f'AUDIT {cap["nama"]}: {len(temuan)} temuan', flush=True)
        for t_ in temuan[:5]: print('  ', t_, flush=True)

outdir = os.environ.get('OUTDIR', os.path.join(BASE, 'frames-penuh'))
os.makedirs(outdir, exist_ok=True)
sc.frame_start = int(os.environ.get('FRAME_START', '1'))
sc.frame_end = int(os.environ.get('FRAME_END', str(TOTAL)))
sc.render.filepath = os.path.join(outdir, 'frame-')
print(f'PENUH_TOTAL {TOTAL} SEG {SEG} render {sc.frame_start}-{sc.frame_end}',
      flush=True)
if os.environ.get('TEST_FRAMES'):
    for _f in [int(x) for x in os.environ['TEST_FRAMES'].split(',')]:
        sc.frame_set(_f)
        for _o in semua:
            _o.hide_viewport = _o.hide_render
        sc.render.filepath = os.path.join(outdir, f'test-{_f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print('TEST_FRAME', _f, flush=True)
elif not os.environ.get('NO_RENDER'):
    bpy.ops.render.render(animation=True)
print('PENUH_SELESAI')
