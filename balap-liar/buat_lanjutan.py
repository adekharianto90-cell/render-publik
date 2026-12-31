# Video 02 lanjutan balap liar — adegan 02-09, paten terbaru 31 Des 2026.
# Tanpa garis angin/ekor lampu. Teks panel/spanduk menyatu (extrude tipis
# di buat_stills diperbaiki di sini via patch), karakter melangkah/bergerak
# cekatan, anti-tembus audit tiap adegan, uap wajan asap konstan transparan,
# kendaraan sesuai cerita (motor idle di tantangan, mobil berhenti di crash),
# camera shake + shot variation (push-in/drift tiap adegan, hard cut),
# reaction beat, gerak fleksibel (bob/overlap beda fase), pendukung impro-
# visasi, pohon bergoyang, palette Standard, paten render dari bahan().
import bpy, math, os, random, sys
BASE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(BASE, 'buat_stills.py')).read()
src = src.split('# ---------- VIDEO 1')[0]
# teks menyatu kain/panel: cetakan sablon tipis
src = src.replace("cu.extrude=0.01", "cu.extrude=0.002")
exec(compile(src, 'buat_stills', 'exec'), globals())

FPS = 24
# durasi adegan ikut timeline VO (audio-lanjutan/timeline.json), 70,5 dtk
SEG_LIST = [int(x) for x in os.environ.get(
    'SEG_LIST', '204,240,204,204,216,240,180,204').split(',')]
SHOT_IDX = list(range(1, 9))                     # shots[1..8] = 02..09
TOTAL = sum(SEG_LIST)
MULAI = [1]
for _s in SEG_LIST[:-1]:
    MULAI.append(MULAI[-1] + _s)

# uap wajan asap konstan (adegan 08, cx=210, wajan lokal gerobak
# (-0.4+0.55, 1.15+0.28) -> dunia (210.15, 1.43, 1.62))
uap_m = bahan((0.92, 0.95, 1.0), 0.9, 30, 0.0, ao=False)
for n in uap_m.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED':
        n.inputs['Alpha'].default_value = 0.16
uap_m.blend_method = 'BLEND' if hasattr(uap_m, 'blend_method') else uap_m.blend_method
helai_uap = []
for i in range(9):
    o = bola(f'uap_wajan{i}', (0.09, 0.09, 0.16), uap_m, None,
             (210.15, 1.43, 1.7))
    helai_uap.append(o)

random.seed(31)
def shake(f, amp=0.012):
    return (amp * math.sin(f * 1.7), amp * math.sin(f * 2.3 + 1.3),
            amp * 0.6 * math.sin(f * 2.9 + 0.5))


# cheat-to-camera paten dialog: wajah terbaca, tidak punggung ke kamera
for _nm, _yaw in (('dimas2_root',297),('ayah2_root',328),('ibu3_root',305),
                  ('ibu6_root',315),('ibu9_root',315)):
    if _nm in bpy.data.objects:
        bpy.data.objects[_nm].rotation_euler.z = math.radians(_yaw)
if 'pembeli8_root' in bpy.data.objects:  # jangan menutupi ibu8
    bpy.data.objects['pembeli8_root'].location.x -= 0.75
if 'ibu9_root' in bpy.data.objects:      # masuk safe zone
    bpy.data.objects['ibu9_root'].location.x -= 0.35

# simpan transform awal semua karakter + benda bergerak khusus
awal = {}
for nama, objs, chars, duduk, kam, bg, sembunyi in shots:
    for cname in chars:
        o = bpy.data.objects[cname]
        awal[cname] = (o.location.copy(), tuple(o.rotation_euler))
benda = {}
for nm in ('uang_curi0', 'uang_curi1', 'uang_curi2',
           'uang_taruhan0', 'uang_taruhan1', 'uang_taruhan2', 'uang_taruhan3',
           'nmax_dimas4_root', 'helm_lepas'):
    if nm in bpy.data.objects:
        o = bpy.data.objects[nm]
        benda[nm] = (o.location.copy(), tuple(o.rotation_euler))

def gerak_karakter(cname, f, t, duduk):
    """f frame global, t 0..1 dalam adegan. Bob cekatan + sway overlap."""
    o = bpy.data.objects[cname]
    loc0, rot0 = awal[cname]
    fase = (hash(cname) % 628) / 100.0
    dx = dy = dz = 0.0
    if cname == 'dimas2':      # melangkah maju-mundur melawan orang tua
        s = math.sin(t * math.pi * 2)
        dx, dy = 0.28 * s, -0.18 * s
        dz = 0.035 * abs(math.sin(t * math.pi * 8))
    elif cname == 'dimas3':    # melangkah menjauh bawa uang
        dx = -0.85 * t; dy = -0.55 * t
        dz = 0.04 * abs(math.sin(t * math.pi * 10))
    elif cname in ('teman5', 'teman5b'):  # berlari mendekat panik
        arah = 1 if cname == 'teman5' else -0.4
        dx = arah * 0.9 * min(1, t * 1.6)
        dz = 0.05 * abs(math.sin(t * math.pi * 12)) * (1 - t * 0.6)
    elif cname == 'pembeli8':  # melangkah mendekat gerobak
        dy = 0.55 * min(1, t * 1.4)
        dz = 0.035 * abs(math.sin(t * math.pi * 9)) * (1 - t * 0.5)
    elif cname in ('dimas8', 'ibu8'):  # kerja: bob sinkron tangan
        dz = 0.022 * abs(math.sin(f * 0.55 + fase))
    elif cname in duduk:       # duduk/terbaring: napas saja
        dz = 0.008 * math.sin(f * 0.18 + fase)
    else:                      # berdiri: improvise sway + bob ringan
        dz = 0.02 * abs(math.sin(f * 0.42 + fase))
        dx = 0.03 * math.sin(f * 0.11 + fase)
    o.location = (loc0.x + dx, loc0.y + dy, loc0.z + dz)
    o.rotation_euler = (rot0[0] + 0.02 * math.sin(f * 0.3 + fase),
                        rot0[1] + 0.015 * math.sin(f * 0.23 + fase),
                        rot0[2] + 0.05 * math.sin(f * 0.14 + fase))
    o.keyframe_insert('location', frame=f)
    o.keyframe_insert('rotation_euler', frame=f)
    return dx, dy, dz

for si, idx in enumerate(SHOT_IDX):
    nama, objs, chars, duduk, kam, bg, sembunyi = shots[idx]
    SEG = SEG_LIST[si]
    f0 = MULAI[si]
    pos0, tgt, lens0 = kam()
    # arah push-in + drift samping beda tiap adegan (shot variation)
    drift = (0.55 if si % 2 == 0 else -0.55)
    for lf in list(range(0, SEG, 2)) + [SEG-1]:
        f = f0 + lf
        t = lf / max(1, SEG - 1)
        ease = t * t * (3 - 2 * t)
        delta = {}
        for cname in chars:
            delta[cname] = gerak_karakter(cname, f, t, duduk)
        # benda ikut pemiliknya, tidak bergeser sendiri
        for nm, pemilik in (('uang_curi', 'dimas3'), ('uang_taruhan', 'teman4')):
            if pemilik in delta:
                dx, dy, dz = delta[pemilik]
                for bn, (bloc, brot) in benda.items():
                    if bn.startswith(nm):
                        o = bpy.data.objects[bn]
                        o.location = (bloc.x + dx, bloc.y + dy, bloc.z + dz)
                        o.keyframe_insert('location', frame=f)
        if 'nmax_dimas4_root' in benda:  # motor idle bergetar halus
            bloc, brot = benda['nmax_dimas4_root']
            o = bpy.data.objects['nmax_dimas4_root']
            o.location = (bloc.x, bloc.y, bloc.z + 0.004 * math.sin(f * 2.6))
            o.rotation_euler = (brot[0] + 0.004 * math.sin(f * 2.2), brot[1], brot[2])
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
        if 'helm_lepas' in benda:  # helm menggelinding pelan lalu berhenti
            bloc, brot = benda['helm_lepas']
            o = bpy.data.objects['helm_lepas']
            geser = 0.5 * (1 - math.exp(-t * 4))
            o.location = (bloc.x + geser, bloc.y - 0.2 * geser, bloc.z)
            o.rotation_euler = (brot[0], brot[1] - geser / 0.27, brot[2])
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('rotation_euler', frame=f)
        for i, o in enumerate(helai_uap):  # uap naik konstan, loop halus
            ph = (t * 2.2 + i / len(helai_uap)) % 1.0
            o.location = (210.15 + 0.10 * math.sin(ph * 6 + i),
                          1.43 + 0.05 * math.cos(ph * 5 + i),
                          1.66 + ph * 0.85)
            s = 0.7 + ph * 1.1
            o.scale = (s, s, s)
            o.keyframe_insert('location', frame=f)
            o.keyframe_insert('scale', frame=f)
        # kamera: push-in 14% + drift + shake; reaction beat di t~0.62
        zoom = 1 - 0.14 * ease
        beat = 0.05 * math.exp(-((t - 0.62) ** 2) / 0.004)
        sx, sy, sz = shake(f)
        pos = (tgt[0] + (pos0[0] - tgt[0]) * zoom + drift * ease + sx,
               tgt[1] + (pos0[1] - tgt[1]) * zoom + sy,
               tgt[2] + (pos0[2] - tgt[2]) * zoom + 0.18 * ease + sz)
        kamera(pos, tgt, lens0 * (1 + beat))
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        cam_data.keyframe_insert('lens', frame=f)

# visibilitas per adegan via keyframe hide_render
semua = []
for idx in SHOT_IDX:
    semua += shots[idx][1]
for si, idx in enumerate(SHOT_IDX):
    nama, objs, chars, duduk, kam, bg, sembunyi = shots[idx]
    f0 = MULAI[si]
    for o in semua:
        o.hide_render = (o not in objs) or (o in sembunyi)
        o.hide_viewport = o.hide_render
        o.keyframe_insert('hide_render', frame=f0)
    for o in helai_uap:
        o.hide_render = (idx != 7)
        o.keyframe_insert('hide_render', frame=f0)
    if si > 0:
        latar(*shots[SHOT_IDX[si-1]][5])
        _bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
        _bg.inputs['Color'].keyframe_insert('default_value', frame=f0-1)
        _bg.inputs['Strength'].keyframe_insert('default_value', frame=f0-1)
    latar(*bg)
    w = sc.world
    bgnode = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bgnode.inputs['Color'].keyframe_insert('default_value', frame=f0)
    bgnode.inputs['Strength'].keyframe_insert('default_value', frame=f0)

sc.render.engine = os.environ.get('ENGINE', 'CYCLES')
if sc.render.engine != 'CYCLES':
    try:
        sc.eevee.taa_render_samples = int(os.environ.get('SAMPLES', '16'))
        sc.eevee.use_shadow = True
        sc.eevee.use_bloom = True
    except Exception as e:
        print('EEVEE_SET_GAGAL', e)
sc.cycles.samples = int(os.environ.get('SAMPLES', '3'))
sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 4
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.render.use_persistent_data = True
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.35
sc.render.resolution_x = 720; sc.render.resolution_y = 1280
sc.render.resolution_percentage = int(os.environ.get('RES_PCT', '40'))
sc.render.image_settings.file_format = 'PNG'
sc.render.fps = FPS
sc.view_settings.view_transform = 'Standard'
try:
    bloom(sc)
except Exception as e:
    print('BLOOM_GAGAL', e)

# audit anti-tembus keyframe tiap adegan
if audit and not os.environ.get('NO_AUDIT'):
    for si, idx in enumerate(SHOT_IDX):
        nama, objs, chars, duduk, kam, bg, sembunyi = shots[idx]
        sc.frame_set(MULAI[si] + SEG_LIST[si] // 2)
        bpy.context.view_layer.update()
        temuan = audit.audit_shot(
            karakter=chars, kamera=cam, duduk=duduk,
            csv_path=os.path.join(BASE, f'audit-lanjutan-{nama}.csv'),
            label=nama)
        print(f'AUDIT {nama}: {len(temuan)} temuan', flush=True)

outdir = os.environ.get('OUTDIR', os.path.join(BASE, 'frames-lanjutan'))
os.makedirs(outdir, exist_ok=True)
sc.frame_start = int(os.environ.get('FRAME_START', '1'))
sc.frame_end = int(os.environ.get('FRAME_END', str(TOTAL)))
sc.render.filepath = os.path.join(outdir, 'frame-')
print(f'LANJUTAN_TOTAL {TOTAL} SEG {SEG_LIST} render {sc.frame_start}-{sc.frame_end}',
      flush=True)
if not os.environ.get('NO_RENDER'):
    bpy.ops.render.render(animation=True)
print('LANJUTAN_SELESAI')
