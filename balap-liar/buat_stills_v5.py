# buat_stills_v5.py — Balap Liar still PERBAIKAN (1 Jan 2027)
# PATEN BARU: semua teks papan sesuai ukuran papannya, tidak keluar
# papan (margin terukur); frame fokus ke karakter yang BERBICARA
# (pembicara terbesar/dekat tengah, lawan reaksi tetap terbaca).
# Perintah pengguna: wajah SETIAP karakter punya cerita sendiri, tidak
# serempak/sama; setiap kegiatan DIEKSPOS, adegan TABRAKAN jelas,
# semua paten terbaru: wajah bercerita (mata/alis/mulut per emosi),
# tanpa garis angin/ekor lampu, teks menyatu kain/panel, dialog formasi V
# cheat kamera, anti-tembus audit tiap still, kendaraan terbaru NMAX
# QENNAN 1 motor 1 warna, uap asap konstan, reaction beat, shot variation,
# paten render bahan() + palette Standard + DOF f/4.
import bpy, math, os, random
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(BASE, 'buat_stills.py')).read()
src = src.split('# ---------- VIDEO 1')[0]
src = src.replace("cu.extrude=0.01", "cu.extrude=0.002")  # teks sablon menyatu
# PATEN TEKS PAPAN: ukuran teks dihitung dari lebar font terukur,
# papan selalu lebih lebar+tinggi dari teksnya (margin >=0,15 m).
# TOKO/WARUNG sebelumnya teks melayang di atas jendela tanpa papan.
src = src.replace(
    "teks('teks_toko','TOKO BERKAH',(cx-3,5.72,3.35),0.55,teks_m)",
    "kotak('papan_toko',(cx-3,5.74,3.35),(4.6,0.08,0.72),spanduk_m)\n"
    "    teks('teks_toko','TOKO BERKAH',(cx-3,5.68,3.35),0.48,teks_m)")
src = src.replace(
    "teks('teks_warung','WARUNG MAKAN',(cx+3,-5.72,3.35),0.55,teks_m,rot=(rad(90),0,rad(180)))",
    "kotak('papan_warung',(cx+3,-5.74,3.35),(4.6,0.08,0.72),spanduk_m)\n"
    "    teks('teks_warung','WARUNG MAKAN',(cx+3,-5.68,3.35),0.44,teks_m,rot=(rad(90),0,rad(180)))")
# GORENGAN: teks 2,24 m > papan 1,9 m -> papan 2,2 m, teks 0,19 (1,77 m)
src = src.replace("kotak('spanduk_gorengan',(0,-0.47,2.35),(1.9,0.04,0.42),spanduk_m,parent=root)",
                  "kotak('spanduk_gorengan',(0,-0.47,2.35),(2.2,0.04,0.42),spanduk_m,parent=root)")
src = src.replace("teks('teks_gorengan','GORENGAN BU SARI',(0,-0.50,2.35),0.24,teks_m,parent=root)",
                  "teks('teks_gorengan','GORENGAN BU SARI',(0,-0.50,2.35),0.19,teks_m,parent=root)")
# RS: teks 2,90 m > papan 2,4 m -> papan 3,3 m, teks 0,26 (2,51 m)
src = src.replace("kotak('papan_rs',(cx+1.8,3.02,2.9),(2.4,0.06,0.55),putih)",
                  "kotak('papan_rs',(cx+1.2,3.02,2.9),(3.3,0.06,0.55),putih)")
src = src.replace("teks('teks_rs','RUANG PERAWATAN',(cx+1.8,2.97,2.9),0.30,",
                  "teks('teks_rs','RUANG PERAWATAN',(cx+1.2,2.97,2.9),0.26,")

# simpan penonton agar wajah pendukung juga bisa diberi cerita sendiri
src = src.replace("chars=[d1,l1]", "chars=[d1,l1]\npenonton_karakter=[]")
src = src.replace("    chars.append(k)\n# starter",
                  "    chars.append(k); penonton_karakter.append(k)\n# starter")
exec(compile(src, 'buat_stills', 'exec'), globals())

OUT3 = os.path.join(BASE, 'stills-v5'); os.makedirs(OUT3, exist_ok=True)
# --- verifikasi paten teks papan (terukur, bukan kira-kira) ---
bpy.context.view_layer.update()
for _t,_p in [('teks_toko','papan_toko'),('teks_warung','papan_warung'),
              ('teks_gorengan','spanduk_gorengan'),('teks_rs','papan_rs'),
              ('teks_start','spanduk_start')]:
    _to=[o for o in bpy.data.objects if o.name.startswith(_t)]
    _po=[o for o in bpy.data.objects if o.name.startswith(_p)]
    for _a,_b in zip(_to,_po):
        _td=sorted(_a.dimensions,reverse=True); _pd=sorted(_b.dimensions,reverse=True)
        print(f'PAPAN {_a.name} teks={_td[0]:.2f}x{_td[1]:.2f} papan={_pd[0]:.2f}x{_pd[1]:.2f} '
              f'margin=({(_pd[0]-_td[0])/2:.2f},{(_pd[1]-_td[1])/2:.2f})',flush=True)
        assert _td[0]<_pd[0] and _td[1]<_pd[1], f'TEKS KELUAR PAPAN {_a.name}'

random.seed(3)

# ===== PATEN WAJAH BERCERITA SENDIRI =====
# Bukan satu label ekspresi untuk semua orang. Tiap karakter dicampur dari
# bentuk mulut + alis kiri/kanan tidak simetris + bukaan mata + arah pupil
# + air mata, sesuai perannya pada detik itu. Nilai alis mengikuti konvensi
# karakter_v2: negatif = ujung dalam turun (marah), positif = ujung dalam
# naik (sedih/khawatir).
CERITA_WAJAH = {
    # mulut, alis(-1,+1), naik_alis, mata(x,z), pupil(x,z), air(-1,+1)
    'tegang_fokus':   ({'marah': .68, 'tutup': .32}, (-20, -15), -.010, (1.00, .78), (.018, .010), (0, 0)),
    'sombong_mengejek': ({'senyum': .72, 'marah': .28}, (8, -18), .012, (1.00, .72), (-.030, .006), (0, 0)),
    'serius_starter': ({'buka': .45, 'tutup': .55}, (-12, -8), .006, (1.02, .92), (.010, .018), (0, 0)),
    'sorak_tertawa':  ({'tertawa': .88, 'senyum': .12}, (5, 10), .026, (1.00, .62), (0, .020), (0, 0)),
    'heran':          ({'bulat': .82, 'kaget': .18}, (18, 3), .030, (1.08, 1.12), (-.024, .012), (0, 0)),
    'takut_penonton': ({'kaget': .62, 'menangis': .38}, (22, 16), .024, (1.08, 1.10), (.026, -.010), (0, 0)),
    'senyum_kagum':   ({'senyum': .82, 'buka': .18}, (4, 8), .016, (1.00, .88), (.012, .016), (0, 0)),
    'sorak_buka':     ({'buka': .78, 'senyum': .22}, (7, 12), .028, (1.04, 1.00), (-.014, .018), (0, 0)),
    'kaget_takut':    ({'kaget': .72, 'menangis': .28}, (20, 14), .030, (1.10, 1.16), (.020, .014), (0, 0)),
    'marah_melawan':  ({'marah': .86, 'buka': .14}, (-24, -19), -.012, (1.00, .76), (-.020, .004), (0, 0)),
    'menangis_keras': ({'menangis': 1.0}, (24, 20), .018, (1.00, .72), (0, -.018), (1, 1)),
    'marah_kecewa':   ({'marah': .72, 'menangis': .28}, (-18, -10), .002, (1.00, .80), (.016, -.006), (.45, 0)),
    'takut_ketahuan': ({'kaget': .58, 'menangis': .42}, (24, 17), .028, (1.10, 1.12), (-.034, -.012), (.7, 0)),
    'khawatir':       ({'menangis': .42, 'kaget': .28, 'tutup': .30}, (23, 18), .024, (1.04, 1.02), (.018, -.008), (.55, 0)),
    'tersinggung':    ({'marah': .62, 'senyum': .20, 'tutup': .18}, (-16, -24), -.006, (1.00, .74), (.026, .002), (0, 0)),
    'mengejek':       ({'tertawa': .66, 'senyum': .34}, (10, -14), .018, (1.00, .64), (-.028, .004), (0, 0)),
    'sorak_heran':    ({'buka': .52, 'bulat': .48}, (16, 6), .030, (1.08, 1.10), (.020, .016), (0, 0)),
    'panik_tabrakan': ({'kaget': .82, 'buka': .18}, (25, 19), .034, (1.12, 1.20), (.012, .020), (0, 0)),
    'takut_melihat':  ({'kaget': .48, 'menangis': .52}, (25, 20), .026, (1.08, 1.08), (-.020, -.006), (.65, 0)),
    'kaget_menolong': ({'kaget': .64, 'buka': .36}, (18, 23), .030, (1.10, 1.14), (.024, .010), (0, 0)),
    'kesakitan':      ({'menangis': .78, 'kaget': .22}, (24, 21), .016, (1.00, .66), (0, -.020), (1, .8)),
    'menyesal':       ({'menangis': .72, 'tutup': .28}, (23, 19), .014, (1.00, .70), (-.014, -.022), (.9, .65)),
    'menahan_tangis': ({'menangis': .46, 'tutup': .54}, (20, 15), .010, (1.00, .76), (.010, -.014), (.5, 0)),
    'haru_menyesal':  ({'menangis': .58, 'senyum': .42}, (21, 17), .014, (1.00, .78), (.018, -.010), (.8, .45)),
    'tidur_lelah':    ({'tutup': 1.0}, (3, 6), -.004, (1.00, .10), (0, 0), (0, 0)),
    'serius_kerja':   ({'senyum': .38, 'tutup': .62}, (-5, -2), .002, (1.00, .84), (.008, -.018), (0, 0)),
    'ramah_melayani': ({'senyum': .86, 'buka': .14}, (5, 8), .014, (1.00, .88), (-.016, .004), (0, 0)),
    'antusias_lapar': ({'buka': .52, 'senyum': .48}, (9, 13), .024, (1.06, 1.04), (.014, -.012), (0, 0)),
    'haru_bahagia':   ({'menangis': .44, 'senyum': .56}, (20, 16), .016, (1.00, .80), (-.010, -.006), (.75, .4)),
    'lega_memaafkan': ({'senyum': .76, 'menangis': .24}, (14, 10), .010, (1.00, .82), (.012, -.004), (.35, 0)),
    'ibu_haru':       ({'senyum': .64, 'menangis': .36}, (18, 14), .015, (1.00, .84), (-.014, -.002), (.6, .3)),
}
_dasar_mata = {}
_dasar_air = {}

def wajah(k, cerita, kepala=None):
    mulut, alis, naik, mata, pupil, air = CERITA_WAJAH[cerita]
    atur_mulut(k, mulut)
    k.bobot_mulut = dict(mulut)
    for s, al in k.alis.items():
        al.location = Vector(al["dasar"]) + Vector((0, -naik * .5, naik))
        al.rotation_euler = (0, s * rad(alis[0] if s < 0 else alis[1]), 0)
    for s, m in k.mata.items():
        m.scale = (mata[0], 1.0, mata[1])
        for ob in m.children:
            kunci = id(ob)
            if kunci not in _dasar_mata:
                _dasar_mata[kunci] = ob.location.copy()
            ob.location = _dasar_mata[kunci].copy()
            if 'pupil' in ob.name or 'kilau' in ob.name:
                ob.location.x += pupil[0]
                ob.location.z += pupil[1]
    for s, ob in zip((-1, 1), k.air):
        kunci = id(ob)
        if kunci not in _dasar_air:
            _dasar_air[kunci] = ob.scale.copy()
        v = air[0] if s < 0 else air[1]
        ob.hide_render = ob.hide_viewport = v <= 0
        if v > 0:
            dasar = _dasar_air[kunci]
            ob.scale = (dasar.x * v, dasar.y * v, dasar.z * (0.65 + 0.45 * v))
    if kepala is not None:
        k.kepala.rotation_euler = (rad(kepala[0]), rad(kepala[1]), rad(kepala[2]))
    print('WAJAH', k.cfg['nama'], cerita, flush=True)

def tampilkan(idx, sembunyi_prefix=(), sembunyi_nama=()):
    objs = shots[idx][1]; sembunyi = shots[idx][6]
    for _, o2, _, _, _, _, _ in shots:
        for o in o2:
            o.hide_render = (o not in objs) or (o in sembunyi) or \
                any(o.name.startswith(p) for p in sembunyi_prefix) or o.name in sembunyi_nama
            o.hide_viewport = o.hide_render
    latar(*shots[idx][5])

def render_still(nama, idx, pos, tgt, lens, duduk=None, sembunyi_prefix=(), sembunyi_nama=()):
    tampilkan(idx, sembunyi_prefix, sembunyi_nama)
    kamera(pos, tgt, lens)
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = (Vector(tgt) - Vector(pos)).length
    cam_data.dof.aperture_fstop = 4.0
    bpy.context.view_layer.update()
    if audit and not os.environ.get('NO_AUDIT'):
        temuan = audit.audit_shot(
            karakter=shots[idx][2], kamera=cam,
            duduk=duduk if duduk is not None else shots[idx][3],
            csv_path=os.path.join(OUT3, f'audit-{nama}.csv'), label=nama)
        print(f'AUDIT {nama}: {len(temuan)} temuan', flush=True)
        for t in temuan[:8]: print('  ', t, flush=True)
    sc.render.filepath = os.path.join(OUT3, nama + '.png')
    bpy.ops.render.render(write_still=True)
    print('DONE', nama, flush=True)

# ---------- props tambahan ----------
# percikan + debu tabrakan (shot 5, cx=120)
cx = 120
percik_m = bahan((1.0, 0.62, 0.10), 0.4, 40, 0.0, emisi=2.6, ao=False)
percikan = []
for i in range(26):
    a = random.uniform(-0.4, 1.15); r = random.uniform(0.12, 0.85)
    o = bola(f'percikan{i}', (0.055, 0.012, 0.012), percik_m, None,
             (cx + 0.55 + r * math.cos(a), -1.12 + random.uniform(-0.14, 0.14),
              0.07 + r * math.sin(a) * 0.55),
             (0, -a, random.uniform(-0.3, 0.3)))
    percikan.append(o)
debu_m = bahan((0.72, 0.68, 0.62), 0.95, 30, 0.0, ao=False)
for n in debu_m.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED':
        n.inputs['Alpha'].default_value = 0.12
try: debu_m.blend_method = 'BLEND'
except Exception: pass
debu = []
for i in range(9):
    o = bola(f'debu_tabrak{i}', (0.22, 0.18, 0.13), debu_m, None,
             (cx - 0.5 + i * 0.34, -1.05 + random.uniform(-0.22, 0.22),
              0.22 + random.uniform(0, 0.30)))
    debu.append(o)
shots[4][1].extend(percikan + debu)

# uap wajan asap konstan (shot 8, cx=210; wajan dunia cx+0.15, 1.43)
uap_m = bahan((0.94, 0.96, 1.0), 0.9, 30, 0.0, ao=False)
for n in uap_m.node_tree.nodes:
    if n.type == 'BSDF_PRINCIPLED':
        n.inputs['Alpha'].default_value = 0.26
try: uap_m.blend_method = 'BLEND'
except Exception: pass
uap = []
for i in range(9):
    ph = i / 9
    s = 0.65 + ph * 1.15
    o = bola(f'uap_wajan_v3_{i}', (0.085 * s, 0.085 * s, 0.16 * s), uap_m, None,
             (210.95 + 0.09 * math.sin(ph * 6 + i), 1.05, 1.62 + ph * 0.95))
    uap.append(o)
# uang pembeli + kantong gorengan ibu (shot 8)
uang_beli = [kotak(f'uang_beli{i}', (210 - 1.72, -0.52, 1.02 + i * 0.025),
                   (0.30, 0.15, 0.008), uang_m, rot=(rad(78), 0, rad(16 + i * 14)))
             for i in range(3)]
kantong = kotak('kantong_gorengan', (210 - 1.42, -0.28, 1.02), (0.30, 0.24, 0.38),
                bahan((0.92, 0.90, 0.85), 0.9, 70, 0.15), bevel=0.05)
shots[7][1].extend(uap + uang_beli + [kantong])

# ---------- render settings ----------
sc.render.engine = 'CYCLES'
sc.cycles.samples = int(os.environ.get('SAMPLES', '12'))
sc.cycles.use_denoising = True
sc.cycles.device = 'CPU'
sc.cycles.max_bounces = 4
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.05
sc.render.resolution_x = 720; sc.render.resolution_y = 1280
sc.render.resolution_percentage = int(os.environ.get('RES_PCT', '100'))
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
try: bloom(sc)
except Exception as e: print('BLOOM_GAGAL', e)

ONLY = os.environ.get('ONLY', '')
def mau(nama): return (not ONLY) or any(t in nama for t in ONLY.split(','))

# ===== 01 START balapan: dua motor + wajah tegang diekspos =====
if mau('01'):
    wajah(d1, 'tegang_fokus'); wajah(l1, 'sombong_mengejek')
    wajah(st, 'serius_starter')
    for _k, _c in zip(penonton_karakter, ('sorak_tertawa','heran','senyum_kagum','sorak_buka','takut_penonton','kaget_takut')): wajah(_k, _c)
    render_still('01-start-balapan', 0, (2.50, -3.30, 1.25), (-0.80, -0.30, 1.10), 52)

# ===== 02 SALIP di jalan: motor miring, penonton sorak =====
if mau('02'):
    m1.location = (0.85, -1.25, 0); m1.rotation_euler = (rad(-13), 0, rad(7))
    d1.root.location = (0.83, -1.25, d1.root.location.z)
    d1.root.rotation_euler = (rad(-13), 0, rad(97))
    m2.location = (-1.45, 1.25, 0); m2.rotation_euler = (rad(11), 0, rad(-6))
    l1.root.location = (-1.47, 1.25, l1.root.location.z)
    l1.root.rotation_euler = (rad(11), 0, rad(84))
    wajah(d1, 'kaget_takut'); wajah(l1, 'tegang_fokus')
    wajah(st, 'heran')
    for _k, _c in zip(penonton_karakter, ('kaget_takut','sorak_buka','takut_penonton','sorak_tertawa','heran','senyum_kagum')): wajah(_k, _c)
    render_still('02-salip-miring', 0, (3.30, -3.50, 1.15), (-0.10, -0.35, 1.02), 50)

# ===== 03 MELAWAN orang tua: formasi V, wajah semua terbaca =====
if mau('03'):
    cx = 30
    taruh(d2, cx + 1.30, -0.55, 298); pose_nama(d2, 'tunjuk'); wajah(d2, 'marah_melawan')
    taruh(i2, cx - 1.02, -0.25, 58); pose_nama(i2, 'kepala'); wajah(i2, 'menangis_keras')
    taruh(a2, cx - 0.05, 0.55, 38); pose_nama(a2, 'tunjuk'); wajah(a2, 'marah_kecewa')
    render_still('03-melawan-orang-tua', 1, (cx + 0.15, -4.80, 1.82),
                 (cx + 0.15, 0.00, 1.08), 48, sembunyi_prefix=('kursi_',))

# ===== 04 AMBIL UANG laci: tangan+uang+laci terbuka diekspos =====
if mau('04'):
    cx = 60
    taruh(d3, cx - 3.20, 0.95, 24); pose_nama(d3, 'ulur'); wajah(d3, 'takut_ketahuan')
    for i in range(3):
        o = bpy.data.objects[f'uang_curi{i}']
        o.location = (cx - 2.98, 0.42, 0.94 + i * 0.025); o.scale = (1.55, 1.55, 1)
        o.rotation_euler = (rad(78), 0, rad(14 + i * 16))
    taruh(i3, cx - 1.25, 0.35, 292); pose_nama(i3, 'kepala'); wajah(i3, 'menangis_keras')
    taruh(a3, cx - 2.05, 1.95, 315); pose_nama(a3, 'ulur'); wajah(a3, 'khawatir')
    render_still('04-ambil-uang-laci', 2, (cx - 2.10, -4.10, 1.72),
                 (cx - 2.45, 0.70, 1.05), 50, sembunyi_prefix=('kursi_',))

# ===== 05 TANTANGAN taruhan: uang di tangan teman diekspos =====
if mau('05'):
    cx = 90
    wajah(d4, 'tersinggung')
    taruh(t4, cx + 1.40, 0.30, 322); pose_nama(t4, 'ulur'); wajah(t4, 'mengejek')
    for i in range(4):
        o = bpy.data.objects[f'uang_taruhan{i}']
        o.location = (cx + 0.92, -0.28, 1.00 + i * 0.025); o.scale = (1.45, 1.45, 1)
        o.rotation_euler = (rad(78), 0, rad(30 + i * 12))
    taruh(t4b, cx - 1.75, 1.85, 30); pose_nama(t4b, 'angkat2'); wajah(t4b, 'sorak_heran')
    render_still('05-tantangan-taruhan', 3, (cx + 3.00, -3.20, 1.45),
                 (cx + 0.55, 0.00, 1.02), 52)

# ===== 06 NGEBUT tikungan: motor miring, mobil lawan arah =====
if mau('06'):
    cx = 120
    m5.location = (cx - 0.75, -0.85, 0); m5.rotation_euler = (rad(-24), 0, rad(14))
    naik_motor(d5, (cx - 0.75, -0.85, 0), yaw=14, bungkuk=38)
    d5.root.rotation_euler = (rad(-24), 0, rad(104))
    wajah(d5, 'kaget_takut')
    bpy.data.objects['mobil_root'].location = (cx + 3.05, 1.95, 0)
    taruh(t5, cx - 2.7, 2.35, 35); pose_nama(t5, 'angkat2'); wajah(t5, 'sorak_tertawa')
    taruh(t5b, cx - 1.35, 2.65, 325); pose_nama(t5b, 'angkat2'); wajah(t5b, 'takut_penonton')
    render_still('06-ngebut-tikungan', 4, (cx + 2.90, -3.30, 1.12),
                 (cx - 0.20, -0.30, 1.00), 50, duduk={'dimas5_root'},
                 sembunyi_nama={o.name for o in percikan + debu})

# ===== 07 SAAT TABRAKAN: kontak aspal, percikan, Dimas terlempar =====
if mau('07'):
    cx = 120
    m5.location = (cx + 0.05, -1.05, 0.16); m5.rotation_euler = (rad(58), 0, rad(38))
    d5.root.location = (cx + 0.45, -0.15, 0.55)
    d5.root.rotation_euler = (rad(-38), 0, rad(28))
    p = pose_berdiri(d5)
    for s in (-1, 1):
        S = d5.bahu[s].location; L = d5.a_atas + d5.a_bawah
        d = Vector((s * 0.75, -0.30, 0.75)).normalized()
        p['lengan'][s] = (S + d * L * 0.95, (s, 0.3, -0.5), 'buka')
    p['kaki'] = {1: (38, 55, 0), -1: (-14, 22, 0)}
    p['kepala'] = (-16, 0, -20)
    terapkan_pose(d5, p); wajah(d5, 'panik_tabrakan')
    helm = bpy.data.objects['helm_lepas']; helm.location = (cx + 2.05, 0.25, 0.62)
    kaca = bpy.data.objects['kaca_helm']; kaca.location = (cx + 2.05, -0.03, 0.65)
    taruh(t5, cx - 2.95, 1.55, 305); pose_nama(t5, 'kepala'); wajah(t5, 'takut_melihat')
    taruh(t5b, cx + 0.45, 2.45, 330); pose_nama(t5b, 'ulur'); wajah(t5b, 'kaget_menolong')
    render_still('07-saat-tabrakan', 4, (cx + 3.10, -3.40, 1.30),
                 (cx + 0.35, -0.10, 0.90), 54, duduk={'dimas5_root'})

# ===== 08 SESUDAH tabrakan: terbaring, teman berlari menolong =====
if mau('08'):
    cx = 120
    m5.location = (cx - 0.35, -1.05, 0.30); m5.rotation_euler = (rad(72), 0, rad(30))
    d5.root.location = (cx + 1.20, 0.35, 0.30)
    d5.root.rotation_euler = (rad(-88), 0, rad(118))
    p = pose_berdiri(d5)
    for s in (-1, 1):
        p['lengan'][s] = ((s * 0.62, -0.15, d5.torso_h * 0.85), (s, 0.4, 0), 'buka')
    p['kaki'] = {1: (18, 32, 0), -1: (-8, 14, 0)}
    terapkan_pose(d5, p); wajah(d5, 'kesakitan')
    helm = bpy.data.objects['helm_lepas']; helm.location = (cx + 1.95, -0.35, 0.27)
    kaca = bpy.data.objects['kaca_helm']; kaca.location = (cx + 1.95, -0.63, 0.30)
    taruh(t5, cx - 0.95, 1.65, 318); pose_nama(t5, 'ulur'); wajah(t5, 'khawatir')
    taruh(t5b, cx + 1.35, 2.45, 335); pose_nama(t5b, 'kepala'); wajah(t5b, 'menangis_keras')
    render_still('08-sesudah-tabrakan', 4, (cx + 3.00, -3.20, 1.40),
                 (cx + 0.75, 0.10, 0.65), 52, duduk={'dimas5_root'},
                 sembunyi_nama={o.name for o in percikan})

# ===== 09 RS: gips + ibu pegang tangan, wajah menangis diekspos =====
if mau('09'):
    cx = 150
    wajah(d6, 'menyesal')
    taruh(i6, cx + 0.92, 1.05, 298); pose_nama(i6, 'ulur'); wajah(i6, 'khawatir')
    taruh(a6, cx - 1.95, 1.55, 62); pose_nama(a6, 'ulur'); wajah(a6, 'menahan_tangis')
    render_still('09-rumah-sakit', 5, (cx + 0.50, -4.40, 1.85),
                 (cx + 0.10, 1.20, 1.10), 48)

# ===== 10 AYAH TERTIDUR: Dimas menatap, wajah bercerita =====
if mau('10'):
    cx = 180
    wajah(d7, 'haru_menyesal')
    a7.root.rotation_euler = (0, 0, rad(300))
    wajah(a7, 'tidur_lelah')
    render_still('10-ayah-tertidur', 6, (cx + 1.00, -4.00, 1.72),
                 (cx + 0.85, 1.60, 1.05), 48)

# ===== 11 JUALAN gorengan: Dimas menggoreng, ibu melayani pembeli =====
if mau('11'):
    cx = 210
    taruh(d8, cx + 1.58, 0.55, 318, 0.11); pose_nama(d8, 'kerja'); wajah(d8, 'serius_kerja')
    taruh(i8, cx - 1.05, 0.02, 338, 0.11); pose_nama(i8, 'ulur'); wajah(i8, 'ramah_melayani')
    taruh(p8, cx - 1.88, -1.02, 42, 0.11); pose_nama(p8, 'ulur'); wajah(p8, 'antusias_lapar')
    render_still('11-bantu-gorengan', 7, (cx - 0.55, -5.50, 2.00),
                 (cx - 0.45, 0.55, 1.25), 48)

# ===== 12 PELUK ayah: dekat, ibu haru =====
if mau('12'):
    cx = 240
    taruh(d9, cx - 0.48, 0.30, 35); pose_nama(d9, 'ulur'); wajah(d9, 'haru_bahagia')
    taruh(a9, cx + 0.48, 0.30, 325); pose_nama(a9, 'ulur'); wajah(a9, 'lega_memaafkan')
    taruh(i9, cx + 1.32, -0.48, 320); pose_nama(i9, 'ulur'); wajah(i9, 'ibu_haru')
    render_still('12-peluk-ayah', 8, (cx + 0.00, -4.50, 1.80),
                 (cx + 0.15, 0.30, 1.10), 50,
                 sembunyi_prefix=('pagar',))

print('STILLS_V5_SELESAI')
