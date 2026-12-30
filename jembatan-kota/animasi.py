# animasi.py — animasi render penuh JEMBATAN SET KOTA (16 shot, 24 fps, 1793 frame)
#
# Basis: buat_stills.py (dunia + SHOTS + pose_custom, TIDAK diubah; di-exec
# sampai sebelum loop render still) + karakter_v2.py (terapkan_pose /
# set_ekspresi mendukung keyframe frame=). Semua gerak di-keyframe sekali
# untuk seluruh timeline, lalu frame mana pun bisa dirender per chunk.
#
# Pakai (Blender headless):
#   blender -b --python animasi.py -- anim START END OUTDIR SAMPLES
#       render frame START..END (inklusif, nomor frame global) ke
#       OUTDIR/f%05d.png, 720x1280 Cycles, SAMPLES sampel.
#   blender -b --python animasi.py -- audit
#       audit anti-tembus pada keyframe tiap shot (tanpa render).
#   blender -b --python animasi.py -- info
#       cetak tabel timeline/shot (tanpa render). Tanpa argumen = info.
#
# Timeline: timeline.json di folder ini (dibuat agen VO). Format yang
# diterima (fleksibel): list 16 baris, atau dict {shots|lines|baris|
# timeline: [...]}; tiap baris dict dengan start/mulai/t0 dan/atau
# end/selesai/t1 dan/atau durasi/duration/dur (detik), speaker/pembicara
# opsional (dimas/bimo/wiryo/semua). List angka = durasi per baris.
# Bila timeline.json belum ada / tidak valid: dummy 4 dtk/baris (tes saja);
# render final WAJIB memakai timeline asli.
#
# Gerak: tiap shot = 1 baris dialog, hard cut antar shot. Pose-to-pose:
# anticipation (f awal) -> overshoot (~0,28 dtk) -> settle pose shot
# (0,45 dtk) -> tahan sampai akhir shot. Mulut pembicara berganti bentuk
# tiap 3 frame + anggukan kepala kecil; pendengar diam (pose tahan,
# mulut tetap). Pendukung pose berganti tiap shot (siklus sama seperti
# still). Mobil lewat jalan depan +X terus-menerus (loop), roda berputar
# sudut=jarak/r. Riak+kilau sungai bergerak -Y (searah arus, tegak lurus
# jembatan) dengan loop. Truk jalan +X di dek pada shot rata (8-12),
# roda berputar + spoke. Shot 13: Dimas+Bimo berlari translasi +X, fase
# lari/lari2 bertukar 3 langkah/dtk (tiap 8 frame, pose tengah + bob di
# antaranya). Dialog saling berhadapan: kepala+pupil menatap lawan
# bicara (tatap() dari buat_stills), kedip sesekali tidak serempak
# (offset+periode beda per karakter). Lari badan tegak langkah besar
# sesuai kecepatan (3,2 m/1,74 dtk, tukar fase tiap 6 frame).
# Shot 14: Dimas mundur, punggung/tumit MENYENTUH cone, kaget, jatuh
# FULL TERBARING; cone terguling ke samping kaki lalu diam.
import bpy, json, math, os, sys, time
from mathutils import Vector, Matrix

FPS = 24
BASE_ANIM = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()

# ---------- argumen ----------
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = argv[0] if argv else 'info'

# ---------- bangun dunia dari buat_stills.py (tanpa loop render still) ----------
_src = open(os.path.join(BASE_ANIM, 'buat_stills.py')).read()
_marker = "outdir=os.path.join(BASE,'stills')"
assert _marker in _src, 'penanda loop still tidak ditemukan di buat_stills.py'
exec(compile(_src.split(_marker)[0], 'buat_stills(dunia)', 'exec'), globals())
# kini tersedia: chars, pendukung, SHOTS, pose_custom, mobil_root, roda_mobil,
# truk, cones, jembatan_lengkung/rata, label_camber, insert_kabel, cam, camob,
# sc, DEK_Y, TZ, audit (modul audit_anti_tembus atau None), dll.

sc.render.fps = FPS
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'

# ---------- timeline ----------
PEMBICARA_BAKU = ['dimas', 'dimas', 'bimo', 'wiryo', 'wiryo', 'bimo',
                  'dimas', 'wiryo', 'dimas', 'wiryo', 'bimo', 'semua',
                  None, None, 'wiryo', 'wiryo']  # sesuai NASKAH.md; 13/14 insert aksi

def _norm_pembicara(v):
    if not v:
        return None
    s = str(v).strip().lower()
    if 'semua' in s or s in ('all', 'bertiga'):
        return 'semua'
    for nm in ('dimas', 'bimo', 'wiryo'):
        if nm in s:
            return nm
    return None

def _ambil(d, kunci):
    for k in kunci:
        if isinstance(d, dict) and d.get(k) is not None:
            return d[k]
    return None

def baca_timeline():
    """Return (segs, sumber). segs: list dict start/end (dtk)/speaker, 16 baris."""
    path = os.path.join(BASE_ANIM, 'timeline.json')
    if not os.path.exists(path):
        return None, 'timeline.json belum ada'
    try:
        data = json.load(open(path))
    except Exception as e:
        return None, f'timeline.json tidak terbaca: {e}'
    baris = None
    if isinstance(data, list):
        baris = data
    elif isinstance(data, dict):
        for k in ('shots', 'lines', 'baris', 'timeline', 'segmen', 'segments'):
            if isinstance(data.get(k), list):
                baris = data[k]
                break
    if not baris:
        return None, 'timeline.json: daftar baris tidak ditemukan'
    # urutkan menurut nomor shot bila ada
    def nomor(b):
        n = _ambil(b, ('shot', 'index', 'no', 'nomor', 'id', 'i'))
        return int(n) if isinstance(n, (int, float)) else 999
    if all(nomor(b) != 999 for b in baris):
        baris = sorted(baris, key=nomor)
    segs, t = [], 0.0
    for b in baris:
        if isinstance(b, (int, float)):
            dur = float(b); start, end, spk = t, t + dur, None
        elif isinstance(b, dict):
            start = _ambil(b, ('start', 'mulai', 't0', 'awal', 'start_time'))
            end = _ambil(b, ('end', 'selesai', 't1', 'akhir', 'end_time'))
            dur = _ambil(b, ('durasi', 'duration', 'dur', 'lama', 'length'))
            spk = _norm_pembicara(_ambil(b, ('speaker', 'pembicara', 'nama', 'karakter', 'voice', 'sp')))
            start = float(start) if start is not None else t
            if end is not None:
                end = float(end)
            elif dur is not None:
                end = start + float(dur)
            else:
                return None, f'baris timeline tanpa end/durasi: {b}'
        else:
            return None, f'baris timeline tidak dikenal: {b!r}'
        if end <= start:
            return None, f'baris timeline end<=start: {b}'
        segs.append(dict(start=start, end=end, speaker=spk))
        t = end
    if len(segs) < 16:
        return None, f'timeline hanya {len(segs)} baris (<16)'
    if len(segs) > 16:
        print(f'PERINGATAN timeline {len(segs)} baris, dipakai 16 pertama')
        segs = segs[:16]
    # rapatkan: mulai dari 0, tanpa celah (akhir shot = awal shot berikut)
    geser = segs[0]['start']
    for s in segs:
        s['vo_end'] = s['end'] - geser
    for i, s in enumerate(segs):
        s['start'] -= geser
        s['end'] -= geser
        if i + 1 < len(segs):
            s['end'] = segs[i + 1]['start'] - geser
    return segs, 'timeline.json'

SEGS, SUMBER_TL = baca_timeline()
if SEGS is None:
    print(f'TIMELINE DUMMY 4 dtk/baris ({SUMBER_TL}) — final wajib timeline asli')
    SEGS = [dict(start=4.0 * i, end=4.0 * (i + 1), speaker=None) for i in range(16)]
else:
    print(f'TIMELINE ASLI dari {SUMBER_TL}')
for i, s in enumerate(SEGS):
    if s['speaker'] is None:
        s['speaker'] = PEMBICARA_BAKU[i]
    s['f0'] = int(round(s['start'] * FPS)) + 1          # frame pertama shot
    s['f1'] = int(round(s['end'] * FPS))                # frame terakhir shot
    s['f_vo_end'] = int(round(s.get('vo_end', s['end']) * FPS))  # VO selesai (sebelum celah)
    if s['f1'] < s['f0']:
        s['f1'] = s['f0']
TOTAL_FRAME = SEGS[-1]['f1']
sc.frame_start, sc.frame_end = 1, TOTAL_FRAME
print(f'TOTAL {TOTAL_FRAME} frame = {TOTAL_FRAME / FPS:.2f} dtk @ {FPS} fps')
for i, s in enumerate(SEGS, 1):
    print(f"  shot{i:02d} frame {s['f0']:4d}-{s['f1']:4d} "
          f"({(s['f1'] - s['f0'] + 1) / FPS:.2f} dtk) pembicara={s['speaker']} "
          f"[{SHOTS[i - 1]['framing']}]")

# ---------- helper pose ----------
def _tup(v):
    return tuple(float(x) for x in v)

def norm_pose(p):
    return dict(pinggang=_tup(p['pinggang']), kepala=_tup(p['kepala']),
                lengan={s: (_tup(t), _tup(a), g) for s, (t, a, g) in p['lengan'].items()},
                kaki={s: _tup(v) for s, v in p['kaki'].items()})

def campur_pose(pa, pb, t):
    pa, pb = norm_pose(pa), norm_pose(pb)
    L = lambda a, b: tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))
    return dict(pinggang=L(pa['pinggang'], pb['pinggang']),
                kepala=L(pa['kepala'], pb['kepala']),
                lengan={s: (L(pa['lengan'][s][0], pb['lengan'][s][0]),
                            L(pa['lengan'][s][1], pb['lengan'][s][1]),
                            pb['lengan'][s][2]) for s in (-1, 1)},
                kaki={s: L(pa['kaki'][s], pb['kaki'][s]) for s in (-1, 1)})

def pose_antisipasi(k, target):
    p = campur_pose(pose_berdiri(k), target, 0.30)
    pg, kp = p['pinggang'], p['kepala']
    p['pinggang'] = (pg[0] - 7, pg[1], pg[2] * 0.5)   # ancang-ancang ke belakang
    p['kepala'] = (kp[0] - 4, kp[1], kp[2])
    return p

def pose_overshoot(k, target):
    p = campur_pose(pose_berdiri(k), target, 1.16)
    pg = p['pinggang']
    p['pinggang'] = (pg[0] + 4, pg[1], pg[2])
    return p

def kunci_pose(k, p, frame, bob=0.0, angguk=0.0):
    terapkan_pose(k, p, frame)
    if bob:
        k.pinggul.location.z += bob
        k.pinggul.keyframe_insert('location', frame=frame)
    if angguk:
        k.kepala.rotation_euler.x += rad(angguk)
        k.kepala.keyframe_insert('rotation_euler', frame=frame)

def kunci_root(k, loc, yaw_deg, frame):
    k.root.location = loc
    k.root.rotation_euler = (0, 0, rad(yaw_deg))
    k.root.keyframe_insert('location', frame=frame)
    k.root.keyframe_insert('rotation_euler', frame=frame)

POLA_MULUT = {
    'tertawa': ['tertawa', 'buka', 'tertawa', 'senyum'],
    'kaget':   ['kaget', 'buka', 'bulat', 'buka'],
    'senyum':  ['buka', 'bulat', 'senyum', 'buka', 'tutup', 'buka'],
}

def animasi_mulut(k, basis, f0, f1, fase=0):
    pola = POLA_MULUT.get(basis, POLA_MULUT['senyum'])
    frames = list(range(f0 + 3, f1, 3)) + [f1]
    sebelum = basis
    for n, f in enumerate(frames):
        bentuk = pola[(fase + n) % len(pola)]
        k.bobot_mulut = {bentuk: 1.0}
        atur_mulut(k, k.bobot_mulut)             # pasang nilai, key manual di bawah
        for nm in {sebelum, bentuk}:
            if nm in k.kunci:
                k.kunci[nm].keyframe_insert('value', frame=f)
        k.lidah.keyframe_insert('location', frame=f)
        k.lidah.keyframe_insert('scale', frame=f)
        k.frame_mulut = f
        sebelum = bentuk

def kunci_pose_ulang(k, frame):
    """Key ulang pose yang sedang terpasang (tahan), tanpa tapak ulang."""
    k.pinggul.keyframe_insert('location', frame=frame)
    putar = [k.pinggang, k.kepala]
    for s in (-1, 1):
        putar += [k.bahu[s], k.siku[s], k.paha[s], k.lutut[s], k.ankle[s]] + k.jari[s]
    for ob in putar:
        ob.keyframe_insert('rotation_euler', frame=frame)

def transisi_pose(k, target, f0, f1, bicara=False, overshoot=True):
    """Anticipation -> overshoot -> settle 0,45 dtk -> tahan (angguk bila bicara)."""
    trans = min(11, max(4, round((f1 - f0 + 1) * 0.28)))   # 11 frame = 0,46 dtk
    f_settle = f0 + trans
    kunci_pose(k, pose_antisipasi(k, target), f0)
    if overshoot:
        kunci_pose(k, pose_overshoot(k, target), f0 + round(trans * 0.62))
    kunci_pose(k, target, f_settle)
    kunci_pose_ulang(k, f1)                      # tahan pose sampai akhir shot
    if bicara:                                   # angguk kecil: key kepala saja
        dasar = k.kepala.rotation_euler.copy()
        f = f_settle + 6
        while f <= f1:
            k.kepala.rotation_euler = dasar
            k.kepala.rotation_euler.x += rad(3.0 * math.sin(2 * math.pi * (f - f0) / 10))
            k.kepala.keyframe_insert('rotation_euler', frame=f)
            f += 6
        k.kepala.rotation_euler = dasar
    return f_settle

# ---------- persiapan truk (root + spoke roda) & cone (band ikut cone) ----------
truk_root = sendi('truk_root', None, (0, 0, 0))
roda_truk = []
for ob in list(truk):
    ob.parent = truk_root
    ob.matrix_parent_inverse = Matrix.Identity(4)
    if ob.name.startswith('trukroda'):
        roda_truk.append(ob)
for roda in roda_truk:
    roda.rotation_mode = 'YXZ'          # putar poros Y dunia sesudah rotasi X 90
    for a in (0, 90):                   # spoke di bidang cakram lokal (XY), poros Z lokal
        sp = kotak(f'spoke_{roda.name}_{a}', (0, 0, 0), (0.56, 0.09, 0.24),
                   baja, (0, 0, rad(a)), parent=roda)
        truk.append(sp)

cone1, cone2 = cones[1]
bpy.context.view_layer.update()
cone2.parent = cone1
cone2.matrix_parent_inverse = cone1.matrix_world.inverted()

riak_objs = [o for o in bpy.data.objects if o.name.startswith(('riak_sungai', 'kilau_sungai'))]
drain_objs = [o for o in bpy.data.objects if o.name.startswith('riak_drain')]
print(f'riak sungai bergerak: {len(riak_objs)}, riak drainase: {len(drain_objs)} objek')

# ---------- bangun keyframe seluruh timeline ----------
AUDIT_FRAME = []   # (frame, label, duduk)
STATE_GRUP = {}    # state hide_render grup per shot sebelumnya
SIKLUS_PENDUKUNG = ['lambai', 'tunjuk', 'jalan', 'tepuk', 'mikir', 'pinggang', 'angkat2', 'silang']

for idx, (sh, seg) in enumerate(zip(SHOTS, SEGS), 1):
    f0, f1 = seg['f0'], seg['f1']
    pembicara = seg['speaker']
    # --- tokoh utama: root + ekspresi awal ---
    for nm, k in chars.items():
        x, y, yaw = sh['pos'][nm]
        if idx == 13 and nm in ('dimas', 'bimo'):
            # travel 2,7 m dlm 1,74 dtk = 1,55 m/dtk; langkah tukar
            # tiap 6 frame (4 langkah/dtk) -> panjang langkah 0,39 m,
            # sesuai langkah besar pose lari (kaki 0,32 m), anti skating
            kunci_root(k, (x - 1.35, y, 0.04), yaw, f0)
            kunci_root(k, (x + 1.35, y, 0.04), yaw, f1)
        elif idx == 14 and nm == 'dimas':
            kunci_root(k, (0.85, -1.75, 0.04), 68, f0)  # berhadapan Bimo, mulai mundur
        else:
            kunci_root(k, (x, y, 0.04), yaw, f0)
            kunci_root(k, (x, y, 0.04), yaw, f1)
        set_ekspresi(k, sh['eks'][nm], f0)
    # --- pose tokoh utama ---
    f_settle = f0 + 11
    for nm, k in chars.items():
        target = pose_custom(k, sh['pose'][nm])
        bicara = (pembicara == nm or pembicara == 'semua')
        if idx == 13 and nm in ('dimas', 'bimo'):
            # berlari badan tegak: fase tukar tiap 6 frame (4 langkah/dtk),
            # pose tengah airborne + bob tiap 3 frame; root linear
            fase_awal = 'lari' if nm == 'dimas' else 'lari2'
            fase_lawan = 'lari2' if nm == 'dimas' else 'lari'
            p_a, p_b = pose_custom(k, fase_awal), pose_custom(k, fase_lawan)
            f, langkah = f0, 0
            while f < f1:
                kunci_pose(k, p_a if langkah % 2 == 0 else p_b, f)
                if f + 3 < f1:
                    kunci_pose(k, campur_pose(p_a, p_b, 0.5), f + 3, bob=0.06)
                langkah += 1; f += 6
            kunci_pose(k, p_a if langkah % 2 == 0 else p_b, f1)
            f_settle = f0 + 6
        elif idx == 14 and nm == 'dimas':
            dur = f1 - f0 + 1
            f_tabrak = f0 + round(dur * 0.38)
            seg['f_tabrak'] = f_tabrak
            # mundur berlangkah (fase jalan dibalik) menuju cone
            f, langkah = f0, 0
            while f <= f_tabrak - 4:
                kunci_pose(k, pose_jalan(k, 0.9 + langkah * math.pi), f)
                langkah += 1; f += 6
            # KONTAK NYATA: root (-0,30,-1,62) yaw68, punggung/tumit di
            # (-0,69,-1,46) menyentuh cone tegak (-0,72,-1,48) r=0,22
            kunci_root(k, (-0.30, -1.62, 0.04), 68, f_tabrak)
            kunci_pose(k, pose_custom(k, 'angkat2'), f_tabrak)          # kaget tertabrak
            kunci_root(k, (-0.55, -1.55, 0.04), 62, min(f_tabrak + 6, f1))
            kunci_root(k, (-0.55, -1.55, 0.04), 62, f1)
            jatuh = pose_custom(k, 'jatuh')
            lewat = norm_pose(jatuh)
            lewat['pinggang'] = (lewat['pinggang'][0] - 6, lewat['pinggang'][1], lewat['pinggang'][2])
            kunci_pose(k, lewat, min(f_tabrak + 7, f1))                 # overshoot rebah
            kunci_pose(k, jatuh, min(f_tabrak + 12, f1))                # FULL TERBARING
            kunci_pose(k, jatuh, f1)                                    # tahan
            f_settle = min(f_tabrak + 12, f1)
        else:
            f_settle = transisi_pose(k, target, f0, f1, bicara=False)
        if bicara:
            f_mulut0 = seg.get('f_tabrak', f0) if idx == 14 else f0
            f_mulut1 = max(f_mulut0 + 3, min(seg['f_vo_end'], f1))
            animasi_mulut(k, sh['eks'][nm], f_mulut0, f_mulut1,
                          fase={'dimas': 0, 'bimo': 2, 'wiryo': 1}[nm])
            if f_mulut1 < f1:
                set_ekspresi(k, sh['eks'][nm], f1)
    # --- TATAP LAWAN BICARA: kepala+pupil ke lawan/benda disebut ---
    for nm, k in chars.items():
        x, y, yaw = sh['pos'][nm]
        t = sh['tatap'][nm]
        target = (sh['pos'][t][0], sh['pos'][t][1], 1.32) if isinstance(t, str) else t
        miring = pose_custom(k, sh['pose'][nm])['kepala'][1]
        if idx == 14 and nm == 'dimas':
            # mundur menatap Bimo, sesudah jatuh menatap Bimo dari terbaring
            for f, loc, yw in ((f0, (0.85, -1.75, 0.04), 68),
                               (seg['f_tabrak'], (-0.30, -1.62, 0.04), 68),
                               (min(seg['f_tabrak'] + 12, f1), (-0.55, -1.55, 0.04), 62),
                               (f1, (-0.55, -1.55, 0.04), 62)):
                k.root.location = loc
                tatap(k, (sh['pos']['bimo'][0], sh['pos']['bimo'][1], 1.32), yw,
                      miring=miring, frame=f)
            continue
        frames_tatap = sorted({f0, min(f0 + 7, f1), min(f_settle, f1), f1})
        for f in frames_tatap:
            if idx == 13 and nm in ('dimas', 'bimo'):
                xx = x - 1.35 + 2.7 * (f - f0) / max(1, f1 - f0)
                k.root.location = (xx, y, 0.04)
                tatap(k, (xx + 5, y, 1.3), yaw, miring=miring, frame=f)
            else:
                k.root.location = (x, y, 0.04)
                tatap(k, target, yaw, miring=miring, frame=f)
        if pembicara == nm or pembicara == 'semua':  # angguk bicara, mata tetap ke lawan
            f = min(f_settle, f1) + 6
            while f < f1:
                k.root.location = (x, y, 0.04)
                tz = target[2] + 0.09 * math.sin(2 * math.pi * (f - f0) / 12)
                tatap(k, (target[0], target[1], tz), yaw, miring=miring, frame=f)
                f += 6
    # --- pendukung: pose berganti tiap shot, lalu tahan ---
    for j, (k, (x, y, yaw), z_lantai, titik) in enumerate(pendukung):
        kunci_root(k, (x, y, z_lantai), yaw, f0)
        kunci_root(k, (x, y, z_lantai), yaw, f1)
        if idx == 1:
            set_ekspresi(k, k.cfg['ekspresi'], f0)
        nama_pose = ('aduk' if k.cfg['nama'].startswith('pekerja') and (idx + j) % 2 == 0
                     else SIKLUS_PENDUKUNG[(idx + j * 2) % len(SIKLUS_PENDUKUNG)])
        transisi_pose(k, pose_custom(k, nama_pose), f0, f1, overshoot=False)
        k.root.location = (x, y, z_lantai)
        for f in (f0, f1):
            tatap(k, titik, yaw, miring=pose_custom(k, nama_pose)['kepala'][1], frame=f)
    # --- kamera (statis per shot, hard cut) ---
    cam.lens = sh['lens']
    camob.location = sh['cam']
    camob.rotation_euler = (Vector(sh['tgt']) - Vector(sh['cam'])).to_track_quat('-Z', 'Y').to_euler()
    for f in (f0, f1):
        camob.keyframe_insert('location', frame=f)
        camob.keyframe_insert('rotation_euler', frame=f)
        cam.keyframe_insert('lens', frame=f)
    # --- tampil/sembunyi per shot ---
    grup = [('lengkung', jembatan_lengkung, sh['g'] == 'lengkung'),
            ('rata', jembatan_rata, sh['g'] == 'rata'),
            ('truk', truk, bool(sh['truk'])),
            ('label_camber', label_camber, bool(sh.get('label_camber'))),
            ('insert', insert_kabel + label_kabel, bool(sh.get('insert_kabel')))]
    for nama_grup, objs, tampil_grup in grup:   # jangan 'tampil': menimpa fungsi karakter_v2
        if STATE_GRUP.get(nama_grup) is tampil_grup:
            continue                            # hide stepped: key hanya saat berubah
        STATE_GRUP[nama_grup] = tampil_grup
        for ob in objs:
            ob.hide_render = not tampil_grup
            ob.keyframe_insert('hide_render', frame=f0)
    # --- truk jalan di dek shot rata (+X, roda berputar sudut=jarak/r) ---
    x_truk = (-3.1, 3.1) if sh['truk'] else (-3.1, -3.1)
    for f, xo in ((f0, x_truk[0]), (f1, x_truk[1])):
        truk_root.location = (xo, 0, 0)
        truk_root.keyframe_insert('location', frame=f)
        for roda in roda_truk:
            roda.rotation_euler = (math.pi / 2, -xo / 0.30, 0)
            roda.keyframe_insert('rotation_euler', frame=f)
    # --- cone: diam di tempat asal; shot 14 terguling sesudah ditabrak ---
    if sh.get('cone_jatuh'):
        ft = seg.get('f_tabrak', f0 + round((f1 - f0 + 1) * 0.38))
        kunci_cone = [(f0, (-0.72, -1.48, 0.04), (0, 0, 0)),
                      (ft, (-0.72, -1.48, 0.04), (0, 0, 0)),  # disentuh punggung/tumit
                      (min(ft + 5, f1), (-0.55, -1.80, 0.20), (rad(70), 0, rad(25))),
                      (min(ft + 11, f1), (-0.35, -2.05, 0.20), (rad(88), 0, rad(35))),
                      (min(ft + 18, f1), (-0.12, -2.02, 0.20), (rad(88), 0, rad(35))),
                      (f1, (-0.12, -2.02, 0.20), (rad(88), 0, rad(35)))]
    else:
        kunci_cone = [(f0, (-2.0, -3.05, 0.12), (0, 0, 0)),
                      (f1, (-2.0, -3.05, 0.12), (0, 0, 0))]
    for f, loc, rot in kunci_cone:
        cone1.location, cone1.rotation_euler = loc, rot
        cone1.keyframe_insert('location', frame=f)
        cone1.keyframe_insert('rotation_euler', frame=f)
    # --- frame audit keyframe shot ini ---
    if idx == 13:
        AUDIT_FRAME += [(f0 + 8, 'shot13 lari', ()), ((f0 + f1) // 2, 'shot13 tengah', ()),
                        (max(f0, f1 - 4), 'shot13 akhir', ())]
    elif idx == 14:
        ft = seg.get('f_tabrak', f0)
        AUDIT_FRAME += [(ft, 'shot14 tabrak cone', ()),
                        (min(ft + 12, f1), 'shot14 terbaring', ('dimas_root',)),
                        (f1, 'shot14 akhir', ('dimas_root',))]
    else:
        AUDIT_FRAME += [(min(f_settle, f1), f'shot{idx:02d} settle', ()),
                        (f1, f'shot{idx:02d} akhir', ())]

# --- mobil lewat +X terus-menerus (loop di luar frame), roda berputar ---
MOBIL_V, MOBIL_RENTANG, MOBIL_OFFSET = 3.6, 19.0, 6.0   # m/dtk, x -9,5..9,5
def mobil_x(t):
    return -MOBIL_RENTANG / 2 + ((t * MOBIL_V + MOBIL_OFFSET) % MOBIL_RENTANG)
frame_mobil = set()
for seg in SEGS:
    frame_mobil.update((seg['f0'], seg['f1']))
n = 1
while True:   # frame tepat sebelum/sesudah wrap loop
    t_wrap = (MOBIL_RENTANG * n - MOBIL_OFFSET) / MOBIL_V
    f_wrap = int(math.ceil(t_wrap * FPS)) + 1
    if f_wrap > TOTAL_FRAME:
        break
    frame_mobil.update((f_wrap - 1, f_wrap))
    n += 1
for f in sorted(x for x in frame_mobil if 1 <= x <= TOTAL_FRAME):
    mx = mobil_x((f - 1) / FPS)
    mobil_root.location = (mx, -4.55, 0.03)
    mobil_root.keyframe_insert('location', frame=f)
    for poros in roda_mobil:
        poros.rotation_euler = (0, -mx / 0.34, 0)
        poros.keyframe_insert('rotation_euler', frame=f)

# --- riak + kilau sungai bergerak -Y (arus), loop y -0,6..12,6 ---
# Dikelompokkan per fase y (bin 1 m) ke 13 empty: satu key per grup,
# riak melompat loop di dekat tepi sungai seperti loop per objek.
RIAK_V, RIAK_LO, RIAK_L = 1.8, -0.6, 13.2  # arus deras: riak gerak cepat -Y
grup_riak = {}
for ob in riak_objs:
    bin_y = int(ob.location.y // 1.0)
    if bin_y not in grup_riak:
        grup_riak[bin_y] = sendi(f'grup_riak_{bin_y}', None, (0, 0, 0))
    ob.parent = grup_riak[bin_y]
    ob.matrix_parent_inverse = Matrix.Identity(4)
for bin_y, grup in sorted(grup_riak.items()):
    pusat = bin_y + 0.5
    frames = set()
    for seg in SEGS:
        frames.update((seg['f0'], seg['f1']))
    n = 0
    while True:
        t_wrap = (pusat - RIAK_LO - RIAK_L * n) / RIAK_V
        if t_wrap > TOTAL_FRAME / FPS:
            break
        if t_wrap > 0:
            f_wrap = int(math.ceil(t_wrap * FPS)) + 1
            frames.update((f_wrap - 1, f_wrap))
        n -= 1
    for f in sorted(x for x in frames if 1 <= x <= TOTAL_FRAME):
        y_grup = (RIAK_LO - pusat) + ((pusat - RIAK_LO - RIAK_V * (f - 1) / FPS) % RIAK_L)
        grup.location = (0, y_grup, 0)
        grup.keyframe_insert('location', frame=f)

# --- riak drainase bergerak +X (arus saluran ke sungai), loop x -7,5..7,5 ---
grup_drain = {}
for ob in drain_objs:
    bin_x = int(ob.location.x // 1.0)
    if bin_x not in grup_drain:
        grup_drain[bin_x] = sendi(f'grup_drain_{bin_x}', None, (0, 0, 0))
    ob.parent = grup_drain[bin_x]
    ob.matrix_parent_inverse = Matrix.Identity(4)
for bin_x, grup in sorted(grup_drain.items()):
    pusat = bin_x + 0.5
    frames = set()
    for seg in SEGS:
        frames.update((seg['f0'], seg['f1']))
    n = 1
    while True:
        t_wrap = (7.5 - pusat + 15.0 * (n - 1)) / 1.1
        if t_wrap > TOTAL_FRAME / FPS:
            break
        if t_wrap > 0:
            f_wrap = int(math.ceil(t_wrap * FPS)) + 1
            frames.update((f_wrap - 1, f_wrap))
        n += 1
    for f in sorted(x for x in frames if 1 <= x <= TOTAL_FRAME):
        x_grup = -7.5 - pusat + ((pusat + 7.5 + 1.1 * (f - 1) / FPS) % 15.0)
        grup.location = (x_grup, 0, 0)
        grup.keyframe_insert('location', frame=f)

# --- drum molen berputar terus (pekerja mengaduk) ---
for seg in SEGS:
    for f in (seg['f0'], seg['f1']):
        molen_poros.rotation_euler = (0, 0, 1.15 * (f - 1) / FPS)
        molen_poros.keyframe_insert('rotation_euler', frame=f)

# --- KEDIP SESEKALI, TIDAK SEREMPAK: offset+periode beda tiap karakter ---
# (nama, frame kedip pertama, periode frame) ~ tiap 3,5-4,7 dtk, durasi 5 frame
JADWAL_KEDIP = [('dimas', 37, 83), ('bimo', 61, 97), ('wiryo', 13, 89),
                ('ibu_warung', 53, 101), ('pekerja_molen', 29, 91),
                ('pekerja_gerobak', 71, 103), ('anak_jalan', 43, 79),
                ('ibu_sapu', 67, 107), ('bapak_mancing', 23, 113)]
_semua_karakter = dict(chars)
for _k, *_ in pendukung:
    _semua_karakter[_k.cfg['nama']] = _k
for nama, f_awal, periode in JADWAL_KEDIP:
    k = _semua_karakter[nama]
    buka_mata(k, frame=1)
    daftar = []
    f = f_awal
    while f + 4 <= TOTAL_FRAME:
        buka_mata(k, frame=f - 2)
        kedip(k, frame=f)
        kedip(k, frame=f + 2)
        buka_mata(k, frame=f + 4)
        daftar.append(f)
        f += periode
    buka_mata(k, frame=TOTAL_FRAME)
    print(f'KEDIP {nama}: {len(daftar)}x, frame {daftar[:6]}... periode {periode}')

# ---------- interpolasi linear untuk gerak berkecepatan tetap ----------
def set_linear(ob, paths):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    act = ad.action
    fcurves = []
    if hasattr(act, 'fcurves'):                      # Blender <= 4.4 legacy
        fcurves = list(act.fcurves)
    else:                                            # Blender 5.x layered
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    fcurves += list(cb.fcurves)
    for fc in fcurves:
        if fc.data_path in paths:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'

set_linear(mobil_root, {'location'})
for poros in roda_mobil:
    set_linear(poros, {'rotation_euler'})
set_linear(truk_root, {'location'})
for roda in roda_truk:
    set_linear(roda, {'rotation_euler'})
for grup in list(grup_riak.values()) + list(grup_drain.values()):
    set_linear(grup, {'location'})
set_linear(molen_poros, {'rotation_euler'})
for nm in ('dimas', 'bimo'):   # translasi lari kecepatan tetap; potongan antar shot 1 frame
    set_linear(chars[nm].root, {'location'})

bpy.context.view_layer.update()
print('KEYFRAME SELESAI', flush=True)

# ---------- mode ----------
if MODE == 'info':
    print('MODE info: tidak merender. Pakai: anim START END OUTDIR SAMPLES | audit')
elif MODE == 'audit':
    if audit is None:
        print('AUDIT TIDAK TERSEDIA (modul gagal diimpor)')
        sys.exit(1)
    # cek numerik gerak khusus (posisi terevaluasi sesudah frame_set)
    def cek(f, label, fn):
        sc.frame_set(f); print(f'CEK f{f} {label}:', fn())
    cek(SEGS[0]['f0'], 'mobil x awal', lambda: round(mobil_root.location.x, 2))
    cek(SEGS[0]['f1'], 'mobil x akhir shot1 (naik = +X)', lambda: round(mobil_root.location.x, 2))
    cek(SEGS[7]['f0'], 'truk x awal shot8', lambda: round(truk_root.location.x, 2))
    cek(SEGS[7]['f1'], 'truk x akhir shot8 (naik = jalan +X di dek)', lambda: round(truk_root.location.x, 2))
    cek(SEGS[12]['f0'], 'dimas x awal lari', lambda: round(chars['dimas'].root.location.x, 2))
    cek(SEGS[12]['f1'], 'dimas x akhir lari (naik = translasi +X)', lambda: round(chars['dimas'].root.location.x, 2))
    cek(SEGS[13]['f1'], 'cone akhir shot14 loc/rotXdeg',
        lambda: (tuple(round(v, 2) for v in cone1.location), round(math.degrees(cone1.rotation_euler.x))))
    cek(SEGS[0]['f0'], 'grup riak y awal', lambda: round(list(grup_riak.values())[0].location.y, 2))
    cek(SEGS[0]['f1'], 'grup riak y akhir shot1 (turun = arus -Y)',
        lambda: round(list(grup_riak.values())[0].location.y, 2))
    total_temuan = 0
    for f, label, duduk in AUDIT_FRAME:
        sc.frame_set(f)
        try:
            temuan = audit.audit_shot(karakter=['dimas_root', 'bimo_root', 'wiryo_root'],
                                      kamera=camob, duduk=duduk, label=label)
        except Exception as e:
            temuan = [('AUDIT GAGAL', str(e))]
        total_temuan += len(temuan)
        print(f'AUDIT f{f} [{label}]:', temuan if temuan else 'BERSIH')
    print(f'AUDIT SELESAI: {len(AUDIT_FRAME)} keyframe, total temuan {total_temuan}')
elif MODE == 'anim':
    if len(argv) < 5:
        print('Pakai: anim START END OUTDIR SAMPLES')
        sys.exit(2)
    start, end = int(argv[1]), int(argv[2])
    outdir, samples = argv[3], int(argv[4])
    os.makedirs(outdir, exist_ok=True)
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    print(f'RENDER frame {start}-{end} -> {outdir}/f%05d.png samples={samples} '
          f'720x1280 Cycles {FPS}fps')
    for f in range(start, end + 1):
        t0 = time.time()
        sc.frame_set(f)
        sc.render.filepath = os.path.join(outdir, f'f{f:05d}.png')
        bpy.ops.render.render(write_still=True)
        print(f'FRAME {f}/{end} selesai {time.time() - t0:.1f} dtk', flush=True)
    print('RENDER CHUNK SELESAI')
else:
    print(f'Mode tidak dikenal: {MODE} (anim|audit|info)')
    sys.exit(2)
