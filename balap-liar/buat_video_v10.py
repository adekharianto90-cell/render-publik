# buat_video_v10.py — Balap Liar render PENUH dari still v10 disetujui
# (2 Jan 2027, perintah 'gas render dengan semua paten').
# 12 adegan persis still v10: karakter LANGSUNG Tokoh 3D asli, dunia
# perumahan hangat gaya Facebook, roda persis as GLB asli, Veloz,
# standar tengah hilang, SEMUA paten (kendaraan/render/PBR/grading/
# wajah bercerita/teks papan/frame fokus pembicara/kegiatan diekspos
# termasuk tabrakan/tanpa garis angin-ekor lampu/1 motor 1 warna/
# knalpot kanan/radiator stainless/motion blur 0,5/DOF f4/Standard).
# Animasi: capture snapshot tiap render7 v10, keyframe hide_render +
# objek berubah + motor launch/salip/ngebut, Veloz lawan arah,
# tabrakan kontinu, kamera push-in/drift/shake/reaction, karakter
# bob/improvisasi beda fase, uap konstan naik, percikan flicker.
# Chunk: FRAME_START/FRAME_END/OUTDIR/SAMPLES/RES_PCT dari env.
import bpy, math, os
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault('NO_AUDIT', '1')
# jalur aset bisa dialihkan untuk GitHub (staging balap-liar/)
ASET = os.environ.get('BALAP_ASET', '')

CAPTURE = []
def capture(nama, kode, pos, tgt, lens):
    snap = {}
    for o in bpy.data.objects:
        snap[o.name] = (tuple(o.location), tuple(o.rotation_euler),
                        tuple(o.scale), bool(o.hide_render))
    CAPTURE.append(dict(nama=nama, kode=kode, pos=tuple(pos),
                        tgt=tuple(tgt), lens=lens, snap=snap))
    print('CAPTURE', nama, len(snap), flush=True)

src = open(os.path.join(BASE, 'buat_stills_v10.py')).read()
assert 'bpy.ops.render.render(write_still=True)' in src
src = src.replace('bpy.ops.render.render(write_still=True)',
                  'capture(nama, kode, pos, tgt, lens)')
if ASET:
    _lama_mobil = ("os.path.expanduser(\n"
                   "    '~/workspace/contoh-3d-chibi/dunia/claude/mobil_mpv_chibi.py')")
    assert _lama_mobil in src, 'patch mobil Veloz tidak cocok'
    src = src.replace(_lama_mobil,
                      "os.path.join(os.environ['BALAP_ASET'], 'mobil_mpv_chibi.py')")
    # v6 di-exec dari BASE; patch jalur NMAX paten + karakter_v2 di rantai
    # PERBAIKAN 2 Jan: pola lama tidak cocok dgn teks v6 (jalur di v6 ada
    # di dalam string replace dgn \n literal), patch gagal diam-diam dan
    # runner GH memuat blend dari ~/workspace yg tidak ada -> semua chunk
    # gagal. Pola di bawah persis teks file v6 + assert anti-gagal-diam.
    v6 = open(os.path.join(BASE, 'buat_stills_v6.py')).read()
    _lama_glb = ('"NMAX_GLB = os.path.expanduser('
                 "'~/workspace/model-motor-upload/claude-nmax/'\\n\"\n"
                 '    "    \'nmax-qennan-paten-kendaraan.glb\')")')
    _lama_blend = ('"NMAX_BLEND=os.path.expanduser('
                   "'~/workspace/model-motor-upload/claude-nmax/'\\n\"\n"
                   '    "    \'nmax-qennan-paten-kendaraan.blend\')")')
    assert _lama_glb in v6, 'patch NMAX_GLB tidak cocok'
    assert _lama_blend in v6, 'patch NMAX_BLEND tidak cocok'
    v6 = v6.replace(_lama_glb,
                    '"NMAX_GLB = os.environ[\'BALAP_ASET\']'
                    ' + \'/nmax-paten.glb\'")')
    v6 = v6.replace(_lama_blend,
                    '"NMAX_BLEND=os.environ[\'BALAP_ASET\']'
                    ' + \'/nmax-paten.blend\'")')
    assert 'model-motor-upload' not in v6, 'jalur NMAX lokal masih tersisa'
    open(os.path.join(BASE, '_v6_gh.py'), 'w').write(v6)
    src = src.replace("'buat_stills_v6.py'", "'_v6_gh.py'")
    b = open(os.path.join(BASE, 'buat_stills.py')).read()
    assert "KP = os.path.expanduser('~/workspace/video-kursi-plastik')" in b, \
        'patch KP karakter_v2 tidak cocok'
    b = b.replace("KP = os.path.expanduser('~/workspace/video-kursi-plastik')",
                  "KP = os.environ['BALAP_ASET']")
    open(os.path.join(BASE, '_stills_gh.py'), 'w').write(b)
    v6b = open(os.path.join(BASE, '_v6_gh.py')).read().replace(
        "'buat_stills.py'", "'_stills_gh.py'")
    open(os.path.join(BASE, '_v6_gh.py'), 'w').write(v6b)
exec(compile(src, 'buat_stills_v10', 'exec'), globals())
assert len(CAPTURE) == 12, len(CAPTURE)

FPS = 24
SEG = [96, 96, 204, 240, 204, 72, 60, 72, 216, 240, 180, 204]
TOTAL = sum(SEG)
MULAI = [1]
for _s in SEG[:-1]:
    MULAI.append(MULAI[-1] + _s)
FS = int(os.environ.get('FRAME_START', '1'))
FE = int(os.environ.get('FRAME_END', str(TOTAL)))
ACTIVE = {si for si in range(12)
          if MULAI[si] <= FE and MULAI[si] + SEG[si] - 1 >= FS}
print('TOTAL', TOTAL, 'ACTIVE', sorted(ACTIVE), flush=True)

def ease(t): return t * t * (3 - 2 * t)
def clamp01(x): return max(0.0, min(1.0, x))

# objek yang transformnya berubah antar-adegan -> wajib di-key tiap adegan
BERUBAH = set()
for name in CAPTURE[0]['snap']:
    vals = {c['snap'][name][:3] for c in CAPTURE if name in c['snap']}
    if len(vals) > 1:
        BERUBAH.add(name)
print('BERUBAH', len(BERUBAH), flush=True)

MOTOR_ADEGAN = {'01': ['m1', 'm2'], '02': ['m1', 'm2'], '05': ['m4'],
                '06': ['m5'], '07': ['m5'], '08': ['m5']}
# nama variabel motor di v10 -> objek root-nya
MOTOR_OBJ = {}
for _vn in ('m1', 'm2', 'm4', 'm5'):
    _o = globals().get(_vn)
    if _o is not None:
        MOTOR_OBJ[_vn] = _o.name
print('MOTOR_OBJ', MOTOR_OBJ, 'veloz', veloz_root.name, flush=True)
RODA = {}
for _vn, _rn in MOTOR_OBJ.items():
    _root = bpy.data.objects[_rn]
    RODA[_vn] = [c.name for c in _root.children_recursive
                 if 'Roda' in c.name and 'Pivot' in c.name]
print('RODA_PIVOT', RODA, flush=True)

def key(o, f):
    o.keyframe_insert('location', frame=f)
    o.keyframe_insert('rotation_euler', frame=f)
    o.keyframe_insert('scale', frame=f)

for si, cap in enumerate(CAPTURE):
    if si not in ACTIVE:
        continue
    kode = cap['kode']; f0 = MULAI[si]; seg = SEG[si]
    snap = cap['snap']
    # pulihkan snapshot adegan ini
    for name, (loc, rot, scl, hide) in snap.items():
        o = bpy.data.objects.get(name)
        if o is None:
            continue
        o.location = loc; o.rotation_euler = rot; o.scale = scl
        o.hide_render = hide; o.hide_viewport = hide
    # hide_render key di awal+akhir adegan untuk semua objek
    for name in snap:
        o = bpy.data.objects.get(name)
        if o is None:
            continue
        o.keyframe_insert('hide_render', frame=f0)
        o.keyframe_insert('hide_render', frame=f0 + seg - 1)
    # objek berubah: key snapshot awal+akhir (offset animasi ditambah di bawah)
    for name in BERUBAH:
        if name in snap:
            o = bpy.data.objects.get(name)
            if o is not None:
                key(o, f0); key(o, f0 + seg - 1)
    tokoh_roots = [r for r, _ in TOKOH_ADEGAN.get(kode, [])]
    langkah = 2 if kode in ('06', '07') else 3
    for lf in list(range(0, seg, langkah)) + [seg - 1]:
        f = f0 + lf; t = lf / max(1, seg - 1); e = ease(t)
        # --- gerak motor / Veloz per adegan (dx sepanjang jalan +X) ---
        dx_motor = 0.0; dx_veloz = 0.0; shake = 0.0
        if kode == '01':
            dx_motor = (-0.07*math.sin(clamp01(t/0.08)*math.pi) if t<0.08 else 2.4*((t-0.08)/0.92)**1.6); shake = 0.006  # anticipation lalu launch ease-in
        elif kode == '02':
            dx_motor = 3.2 * t; shake = 0.008
        elif kode == '05':
            dx_motor = 0.0; shake = 0.004
        elif kode == '06':
            dx_motor = 2.6 * (t ** 1.3); dx_veloz = -2.2 * t; shake = 0.01
        elif kode == '07':
            dx_motor = 0.62*ease(clamp01(t*2.2)) - 0.07*ease(clamp01((t-0.45)/0.55))  # overshoot lalu settle
            dx_veloz = -0.45 * ease(clamp01(t * 2.2)); shake = 0.02 * (1 - t)
        elif kode == '08':
            dx_motor = 0.08 * e; shake = 0.0
        for vn in MOTOR_ADEGAN.get(kode, []):
            rn = MOTOR_OBJ.get(vn)
            if not rn or rn not in snap:
                continue
            o = bpy.data.objects[rn]
            loc, rot, scl, _h = snap[rn]
            arah = 1.0
            if kode == '02' and vn == 'm2':
                arah = 0.82
            o.location = (loc[0] + dx_motor * arah, loc[1],
                          loc[2] + shake * math.sin(lf * 2.1))
            o.rotation_euler = rot; o.scale = scl
            key(o, f)
            # roda berputar sesuai jarak (pivot as GLB asli, sumbu lokal X)
            for pn in RODA.get(vn, []):
                if pn not in snap:
                    continue
                p = bpy.data.objects[pn]
                pl, pr, ps, _ph = snap[pn]
                p.location = pl; p.scale = ps
                p.rotation_euler = (pr[0] - dx_motor * arah / 0.27, pr[1], pr[2])
                key(p, f)
        if kode in ('06', '07', '08') and veloz_root.name in snap:
            loc, rot, scl, _h = snap[veloz_root.name]
            veloz_root.location = (loc[0] + dx_veloz, loc[1], loc[2])
            veloz_root.rotation_euler = rot; veloz_root.scale = scl
            key(veloz_root, f)
        # --- karakter: bob/improvisasi beda fase, pengendara ikut motor ---
        for ci, root in enumerate(tokoh_roots):
            if root.name not in snap:
                continue
            loc, rot, scl, _h = snap[root.name]
            fase = ci * 1.7 + si
            naik_motor = kode in ('01', '02', '05', '06', '07') and ci == 0
            if kode in ('01', '02') and ci == 1:
                naik_motor = True  # lawan ikut motornya
            lompat = 0.05 if kode in ('01', '02', '05') and not naik_motor else 0.012
            bob = abs(math.sin(lf * 0.42 + fase)) * lompat
            if kode in ('09', '10'):
                bob *= 0.35
            dx = dx_motor * (0.82 if kode == '02' and ci == 1 else 1.0) \
                if naik_motor else 0.0
            root.location = (loc[0] + dx, loc[1], loc[2] + bob)
            root.rotation_euler = (rot[0], rot[1],
                                   rot[2] + 0.02 * math.sin(lf * 0.3 + fase))
            root.scale = scl
            key(root, f)
        # --- uap wajan konstan naik (adegan 11) ---
        if kode == '11':
            for i in range(9):
                nm = f'uap_wajan_v3_{i}'
                if nm not in snap:
                    continue
                o = bpy.data.objects[nm]
                loc, rot, scl, _h = snap[nm]
                ph = ((lf / 36.0) + i / 9.0) % 1.0
                o.location = (loc[0] + 0.05 * math.sin(ph * 6 + i),
                              loc[1], 1.62 + ph * 0.95)
                s = 0.65 + ph * 1.15
                o.scale = (s, s, s); o.rotation_euler = rot
                key(o, f)
        # --- percikan flicker tabrakan ---
        if kode == '07':
            for i, o in enumerate(percikan):
                if o.name not in snap:
                    continue
                loc, rot, scl, _h = snap[o.name]
                k = (0.4 + 0.6 * abs(math.sin(lf * 1.3 + i))) * (1 - t * 0.7)
                o.location = (loc[0] + dx_motor, loc[1], loc[2])
                o.scale = (scl[0] * k, scl[1] * k, scl[2] * k)
                o.rotation_euler = rot
                key(o, f)
        # --- kamera: push-in fokus pembicara + drift + shake/reaction ---
        pos0, tgt0, lens0 = cap['pos'], cap['tgt'], cap['lens']
        push = 0.06 * e
        drift = (0.22 if si % 2 == 0 else -0.22) * e
        cam_dx = dx_motor * (0.92 if kode in ('01', '02', '06') else 0.0)
        guncang = shake * 1.6
        pos = (pos0[0] + drift + cam_dx,
               pos0[1] + (tgt0[1] - pos0[1]) * push,
               pos0[2] + (tgt0[2] - pos0[2]) * push +
               guncang * math.sin(lf * 2.7))
        tgt = (tgt0[0] + drift * 0.6 + cam_dx, tgt0[1], tgt0[2])
        kamera(pos, tgt, lens0)
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        cam_data.lens = lens0
        cam_data.keyframe_insert('lens', frame=f)
    print('ANIMASI', kode, cap['nama'], flush=True)

# interpolasi linear untuk hide_render (hard cut), bezier lain tetap
for o in bpy.data.objects:
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves if hasattr(
                o.animation_data.action, 'fcurves') else []:
            if fc.data_path == 'hide_render':
                for kp in fc.keyframe_points:
                    kp.interpolation = 'CONSTANT'

sc.frame_start = FS; sc.frame_end = FE
sc.render.fps = FPS
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
sc.cycles.samples = int(os.environ.get('SAMPLES', '3'))
sc.render.resolution_percentage = int(os.environ.get('RES_PCT', '40'))
outdir = os.environ.get('OUTDIR', os.path.join(BASE, 'frames-v10'))
os.makedirs(outdir, exist_ok=True)
sc.render.filepath = os.path.join(outdir, 'frame-')
sc.render.image_settings.file_format = 'PNG'
print('RENDER_RANGE', FS, FE, outdir, flush=True)
if not os.environ.get('NO_RENDER'):
    bpy.ops.render.render(animation=True)
print('VIDEO_V10_SELESAI', FS, FE, flush=True)
