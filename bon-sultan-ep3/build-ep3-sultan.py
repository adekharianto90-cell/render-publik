# Sultan Menyamar Ep3 "Naik Angkot, Semua Penumpang Berdiri" (45 shot)
# Adaptasi build Ep2. Lokasi PATEN Claude saja: terminal_angkot
# (7-41), gang_kontrakan (1-6,42-45) dialog GPT final, HP paten hp_dan_uang
# teks layar "Kantor Pusat". TIDAK ada objek baru.
# GERAK BARU (pengguna 29 Des): ringan cekatan pose-to-pose,
# antisipasi+overshoot, sway dada/kepala/pinggul tiap ~12 frame
# offset beda per karakter, gestur pembicara berganti.
# MATA BARU: iris/pupil/kilau bergeser menatap lawan bicara dan
# berpindah saat pembicara berganti; kedip alami tidak serempak.
# Mode: stills | anim START END OUTDIR [SAMPLES] | frames f1,f2 OUT [S] | save
# Env: EP3_OUT, EP3_SAMPLES, EP3_ENGINE, EP3_ONLY, EP3_SCALE, EP3_AUDIT
import bpy, math, os, sys, json, time, random
from mathutils import Vector, Matrix
random.seed(28)
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.path.expanduser('~')
def cari(nama, *dirs):
    for d in dirs:
        p = os.path.join(d, nama)
        if os.path.exists(p): return p
    raise FileNotFoundError(nama)
# struktur repo: episode2 di seri-sultan-menyamar/, paten di ../../dunia/claude
# staging datar (InstaBox/GitHub): semua file sejajar di HERE
DUNIA_CLAUDE = os.path.join(HERE, '..', '..', 'dunia', 'claude')
CHAR_SRC = cari('chibi_dialog.py', HERE, os.path.join(HERE, '..', '..', 'gabung'))
TERM_SRC = cari('terminal_angkot.py', HERE, DUNIA_CLAUDE)
GANG_SRC = cari('gang_kontrakan.py', HERE, DUNIA_CLAUDE)
HP_SRC = cari('hp_dan_uang_chibi.py', HERE, DUNIA_CLAUDE)
KAIN_SRC = cari('warung_bon_semua_kain.py', HERE, DUNIA_CLAUDE)
# timeline final VO bila ada, fallback estimasi sementara (sebelum VO)
try:
    TL = json.load(open(cari('timeline.json', HERE)))
except FileNotFoundError:
    TL = json.load(open(cari('timeline-sementara.json', HERE)))
    print('TIMELINE sementara (belum VO)', flush=True)
FPS = 24; TOTAL = TL['total']; FRAMES = math.ceil(TOTAL * FPS)
OUT = os.environ.get('EP3_OUT') or os.path.expanduser('~/ep3-sultan-out')
os.makedirs(OUT + '/stills', exist_ok=True)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stills']
MODE = ARGS[0] if ARGS else 'stills'
TX = 90.0  # offset terminal; gang di origin
_T0 = time.time()
def tahap(nm): print(f"TAHAP {nm} {time.time()-_T0:.1f}s", flush=True)

def all_fcurves(action):
    if action is None: return []
    out = []
    # action ber-slot (Blender 4.4+): kumpulkan SEMUA channelbag agar
    # fcurve lensa kamera ikut CONSTANT (pelajaran Ep1)
    for layer in getattr(action, "layers", []) or []:
        for strip in getattr(layer, "strips", []) or []:
            for bag in getattr(strip, "channelbags", []) or []:
                out.extend(list(bag.fcurves))
    if not out and hasattr(action, "fcurves"):
        out = list(action.fcurves)
    return out

# ---------- karakter Claude terpatch gabungan (sama Ep1/Ep5) ----------
code = open(CHAR_SRC).read()
code = code.replace('shirt = shirt_material(name + "_kaos", (34, 132, 82), skin, stripe=(240, 242, 232))',
                    'shirt = shirt_material(name + "_kaos", (34, 132, 82), skin)')
code = code.replace('for z in (0.70, 0.82, 0.94, 1.06):', 'for z in ():')
code = code.split("\ndef main():")[0]
g = {"__name__": "claude_char"}; exec(compile(code, CHAR_SRC, "exec"), g)
make_character, arms, talk, aim = g["make_character"], g["arms"], g["talk"], g["aim"]
key_bone, key_shape, pose_arm, mx, attach = g["key_bone"], g["key_shape"], g["pose_arm"], g["mx"], g["attach"]
ellipsoid, cmaterial = g["ellipsoid"], g["material"]

# ---------- kain Claude terpaten (celemek Bu Haji + sablon Qennan) ----------
kg = {"__name__": "claude_kain"}
exec(compile(open(KAIN_SRC).read(), KAIN_SRC, "exec"), kg)
_PROF_BADAN = [(0.56, 0.285), (0.66, 0.295), (0.80, 0.265), (0.94, 0.245),
               (1.04, 0.200), (1.12, 0.130), (1.18, 0.060)]
def _selubung_badan(z_natif):
    Z = 2.0 * z_natif
    if Z <= _PROF_BADAN[0][0]: rx = 0.24
    elif Z >= _PROF_BADAN[-1][0]: rx = _PROF_BADAN[-1][1]
    else:
        rx = next(r0 + (r1 - r0) * (Z - z0) / (z1 - z0)
                  for (z0, r0), (z1, r1) in zip(_PROF_BADAN, _PROF_BADAN[1:])
                  if z0 <= Z <= z1)
    return rx / 2 - 0.016, rx * 0.82 / 2 + 0.004
def pasang_celemek_kain(ch, nama, warna, warna_saku):
    kg["KAIN"]["celemek"].update(warna=warna, pola="polos")
    kg["KAIN"]["saku"].update(warna=warna_saku, pola="polos")
    dummy = kg["buat_armature"](nama + "_dummy")
    bagian = kg["buat_celemek"](nama, dummy, None, selubung=_selubung_badan)
    bpy.data.objects.remove(dummy, do_unlink=True)
    rig = ch["rig"]
    for ob in bagian:
        for md in list(ob.modifiers):
            if md.type == 'ARMATURE': ob.modifiers.remove(md)
        ob.vertex_groups.clear()
        for v in ob.data.vertices: v.co = (v.co.x * 2, v.co.y * 2, v.co.z * 2)
        if ob.data.shape_keys:
            for kb in ob.data.shape_keys.key_blocks:
                for p in kb.data: p.co = (p.co.x * 2, p.co.y * 2, p.co.z * 2)
            ad = ob.data.shape_keys.animation_data
            if ad and ad.action:
                for fc in all_fcurves(ad.action):
                    if not any(m.type == 'CYCLES' for m in fc.modifiers):
                        fc.modifiers.new('CYCLES')
        for slot in ob.material_slots:
            if slot.material and slot.material.name in ("WB_Kain_celemek", "WB_Kain_saku"):
                slot.material.name = slot.material.name + "_" + nama
        kg["pasang_ke_karakter"](ob, rig, peta_tulang={"pinggang": "hips", "dada": "chest"},
                                 tulang=["pinggang", "dada"])
        ob.parent = rig
    return bagian

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
world = bpy.data.worlds.new("W_ep2sultan"); world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.42, 0.66, 0.95, 1); bg.inputs["Strength"].default_value = 0.85
sc.world = world

def light(name, typ, loc, energy, color, size=1.0, target=(0, 0, 0.8)):
    d = bpy.data.lights.new(name, typ); d.energy = energy; d.color = color
    if typ == 'AREA': d.size = size
    if typ == 'SUN': d.angle = math.radians(6)
    o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
sun = light('matahari', 'SUN', (0, -6, 12), 3.0, (1, 0.93, 0.8), target=(0, 0, 0))
face_light = light('lampu_wajah', 'AREA', (0, -3, 2.2), 40, (1, 0.88, 0.72), 2.0, target=(0, 4, 0.8))

def geser(objs, dx):
    for o in objs:
        if o.parent is None: o.location.x += dx
    return objs
def objek_baru(sebelum):
    return [o for o in bpy.data.objects if o not in sebelum]

# URUTAN BUILD: motor/prop/karakter memakai bpy.ops yang memaksa
# update depsgraph atas SEMUA objek scene; dibangun sebelum set paten
# (ribuan objek) agar build tidak belasan menit. Set menyusul:
# pasar, gang, jalan, warteg. Posisi/visibilitas tidak terpengaruh.
# ---------- prop paten: HP panggilan ----------
hpcode = open(HP_SRC).read().replace('"Ibu Kos"', '"Kantor Pusat"')
hg = {"__name__": "hp_uang_claude"}; exec(compile(hpcode, HP_SRC, "exec"), hg)
hp = hg["buat_hp"]("HP_Root", "panggilan", (30, 150, 140),
                   lokasi=(-0.04, 3.50, 0.74), akhiran="_EP3S")
hp.rotation_euler = (math.radians(78), 0, math.radians(-8)); hp.scale = (2.2, 2.2, 2.2)
hp_objs = [hp] + list(hp.children_recursive)
_BASE_HIDE = {id(o): o.hide_render for o in hp_objs}
tahap("props")

# ---------- karakter ----------
qennan = make_character("qennan", female=False)
sinta = make_character("sinta", female=True)
sopir = make_character("sopir", female=False)
petugas = make_character("petugas", female=True)
ibu = [make_character(f"ibu{k+1}", female=True) for k in range(2)]
def recolor(mname, rgb):
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'RGB': n.outputs[0].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
            if n.type == 'BSDF_PRINCIPLED': n.inputs["Base Color"].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
            if n.type == 'MIX' and len(n.inputs) > 6: n.inputs[6].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
recolor("qennan_celana", (0.10, 0.10, 0.12))
_badan_qennan = next(o for o in qennan["rig"].children_recursive
                     if o.type == "MESH" and any(s.material and s.material.name == "qennan_kaos"
                                                 for s in o.material_slots))
kg["cetak_teks_kain"](bpy.data.materials["qennan_kaos"], _badan_qennan,
                      teks="Qennan", warna="#FFFFFF")  # sablon menyatu kain, bukan tempelan
recolor("sinta_blus", (0.95, 0.72, 0.12))  # kuning seri
recolor("sopir_kaos", (0.55, 0.36, 0.16)); recolor("sopir_celana", (0.25, 0.22, 0.18))
recolor("petugas_blus", (0.92, 0.45, 0.62)); recolor("petugas_celana", (0.20, 0.24, 0.38))
IBU_WARNA = [((0.16, 0.55, 0.42), (0.55, 0.20, 0.55)),
             ((0.85, 0.55, 0.12), (0.70, 0.18, 0.30))]
ibu_extra = []  # (objek, lokasi tampil)
def bake_attach(o, rig, bone):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)
    for md in list(o.modifiers):
        if md.type == 'BEVEL': o.modifiers.remove(md)
    attach(o, rig, bone)
    return o
for k, ch in enumerate(ibu):
    blus, aksen = IBU_WARNA[k]
    recolor(f"ibu{k+1}_blus", blus); recolor(f"ibu{k+1}_celana", aksen)
    recolor(f"ibu{k+1}_rambut", aksen); recolor(f"ibu{k+1}_jepit", aksen)
    d = ellipsoid(f"kerudung_ibu{k+1}", Vector((0, 0.42, 1.42)), (0.58, 0.30, 0.62),
                  cmaterial(f'kerudung_ibu{k+1}_m', tuple(int(c * 255) for c in aksen), 0.85), seg=24)
    attach(d, ch["rig"], "head")
    ibu_extra.append((d, {'gang','terminal'}))
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.42, radius2=0.24, depth=0.62,
                                    location=(0, 0, 0.55))
    rok = bpy.context.object; rok.name = f'rok_ibu{k+1}'
    rok.data.materials.append(cmaterial(f'rok_ibu{k+1}_m', tuple(int(c * 255) for c in aksen), 0.9))
    bpy.ops.object.shade_smooth()
    ibu_extra.append((bake_attach(rok, ch["rig"], "hips"),
                      {'gang','terminal'}))

tahap("karakter")
CHARS = {'qennan': qennan, 'sinta': sinta, 'sopir': sopir, 'petugas': petugas,
         'ibu1': ibu[0], 'ibu2': ibu[1]}
for ch in CHARS.values(): ch["rig"].scale = (0.5, 0.5, 0.5)

# ---------- GANG + rumah petak paten Claude (origin) ----------
gg = {"__name__": "claude_gang"}; exec(compile(open(GANG_SRC).read(), GANG_SRC, "exec"), gg)
_sebelum = set(bpy.data.objects)
gg["buat_jalan"]()
for s in (-1, 1):
    for i in range(gg["JML_UNIT"]):
        gg["unit_rumah"](s, i, buka=(s == 1 and i == 1))
    gg["atap"](s)
gg["jemuran"]("Jemuran_Kiri", -1, gg["Y_AWAL"] + 1.5 * gg["LEBAR_UNIT"],
              [("kaos", "d83a3a"), ("celana", "2f5fb3"), ("handuk", "f3f3ee"), ("kaos", "f2b233")])
gg["jemuran"]("Jemuran_Kanan", 1, gg["Y_AWAL"] + 2.5 * gg["LEBAR_UNIT"],
              [("handuk", "2f9a8f"), ("kaos", "8d5bc1"), ("celana", "444a5c"), ("kaos", "ef7f9f")])
for s in (-1, 1):
    for i in range(gg["JML_UNIT"]):
        y0 = gg["Y_AWAL"] + i * gg["LEBAR_UNIT"]
        tag = f"{'Ki' if s < 0 else 'Ka'}{i + 1}"
        gg["pot"](tag + "a", s * 1.91, y0 + 1.38, 1.0)
        if i % 2 == 0: gg["pot"](tag + "b", s * 1.93, y0 + 1.8, 0.75)
gg["kucing"](-1.55, gg["Y_AWAL"] + 1.55)
gg["buat_listrik"](); gg["warung"](); gg["latar"]()
gang_objs = objek_baru(_sebelum)
for o in gang_objs:  # paving paten = permukaan tanah (atas z=0)
    if o.name.startswith(("Paving_", "Alas_Gang")): o.name += "_lantai"
print(f"GANG objek={len(gang_objs)}", flush=True); tahap("gang")

# ---------- TERMINAL paten Claude (offset TX) ----------
tg = {"__name__": "claude_terminal"}; exec(compile(open(TERM_SRC).read(), TERM_SRC, "exec"), tg)
_sebelum = set(bpy.data.objects)
tg["siapkan_lampu_material"](False)
tg["buat_lahan"]()
tg["angkot"]("ANGKOT_KUNING", "#F7C21E", "01", "PASAR - STASIUN", (-3.0, 5.0, 0), math.pi)
tg["angkot"]("ANGKOT_BIRU", "#1D6FD1", "02", "PASAR - KAMPUS", (3.0, 5.0, 0), math.pi)
hijau, roda_hijau = tg["angkot"]("ANGKOT_HIJAU", "#1F9D55", "05", "TERMINAL - DESA", (-4.6, tg["JALUR_Y"], 0), math.pi)
tg["buat_loket"](); tg["buat_tunggu"](); tg["buat_warung"](); tg["buat_gerobak"]()
tg["papan"]("PAPAN_NAMA_TERMINAL", (0, 9.3, 0), 7.4, 1.25, 3.25,
            [("TERMINAL ANGKOT", 0.55, 0.24), ("SUKAMAJU", 0.46, -0.32)], "#14563C", "#FFF4D0")
tg["papan"]("PAPAN_JURUSAN_1", (-3.0, 7.5, 0), 2.6, 0.55, 2.15, [("01 PASAR - STASIUN", 0.24, 0)], "#F7C21E", "#14181C")
tg["papan"]("PAPAN_JURUSAN_2", (3.0, 7.5, 0), 2.6, 0.55, 2.15, [("02 PASAR - KAMPUS", 0.24, 0)], "#1D6FD1", "#FFFFFF")
for i, (x, y) in enumerate(((-7.6, 1.45), (7.6, 1.45), (-7.6, -9.2), (7.6, -9.2), (-5.6, 9.4), (5.6, 9.4))):
    tg["tiang_lampu"]("TIANG_LAMPU_%d" % (i + 1), x, y)
for i, (x, y) in enumerate(((-8.6, 9.2), (8.6, 9.2), (-8.6, 3.8), (8.6, 3.8), (-8.6, -5.2), (8.6, -5.2))):
    tg["pohon"]("POHON_%d" % (i + 1), x, y)
tg["buat_ruko"]()
terminal_objs = geser(objek_baru(_sebelum), TX)
print(f"TERMINAL objek={len(terminal_objs)}", flush=True); tahap("terminal")

POS = {
 'gang': {'qennan': (-0.44, 4.0, 0, False), 'sinta': (0.44, 4.0, 0, False),
          'ibu1': (0.0, 7.60, 0, False)},
 # semua BERDIRI di depan angkot hijau paten (bangku cat basah)
 'terminal': {'sopir': (TX - 5.85, -2.05, 0, False), 'ibu1': (TX - 4.95, -2.35, 0, False),
              'sinta': (TX - 4.15, -2.20, 0, False), 'qennan': (TX - 3.45, -2.35, 0, False),
              'ibu2': (TX - 2.65, -2.20, 0, False), 'petugas': (TX - 1.75, -2.35, 0, False)},
}
BASE_YAW = {'gang': 0.0, 'terminal': 0.0}
def loc_of(i):
    return 'gang' if i <= 6 or i >= 42 else 'terminal'
def yaw_to(a, b): return math.atan2(b[0] - a[0], -(b[1] - a[1]))
def wrap(a):
    while a > math.pi: a -= 2 * math.pi
    while a < -math.pi: a += 2 * math.pi
    return a
def key_obj(o, f, loc=None, rotz=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rotz is not None: o.rotation_euler = (0, 0, rotz); o.keyframe_insert('rotation_euler', frame=f)
_LEG_CACHE = {}
def key_legs(ch, f, duduk, nama=None, loc=None):
    # pose kaki duduk/berdiri identik tiap shot (pinggul selalu
    # default): aim sekali per karakter+pose, lalu pakai quaternion
    # tersimpan. Aim berulang memaksa update depsgraph atas ribuan
    # objek set dan membuat build lokal belasan menit.
    kunci = (ch["rig"].name, duduk, '')
    if kunci in _LEG_CACHE:
        for bone, q in _LEG_CACHE[kunci]:
            pb = ch["rig"].pose.bones[bone]
            pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
        return
    hasil = []
    for s, n in ((1, ".L"), (-1, ".R")):
        if False:
            pass
        elif duduk:
            aim(ch["rig"], "thigh" + n, Vector((s * 0.05, -1, -0.10)))
            aim(ch["rig"], "shin" + n, Vector((s * 0.02, 0.10, -1)))
            aim(ch["rig"], "foot" + n, Vector((0, -1, -0.30)))
        else:
            aim(ch["rig"], "thigh" + n, Vector((s * 0.04, 0, -1)))
            aim(ch["rig"], "shin" + n, Vector((s * 0.02, 0, -1)))
            aim(ch["rig"], "foot" + n, Vector((0, -1, -0.30)))
        for b in ("thigh", "shin", "foot"):
            pb = ch["rig"].pose.bones[b + n]
            pb.rotation_mode = "QUATERNION"
            pb.keyframe_insert("rotation_quaternion", frame=f)
            hasil.append((b + n, tuple(pb.rotation_quaternion)))
    _LEG_CACHE[kunci] = hasil
_ARM_CACHE = {}
_BOW_NOW = {}
def pose_arm_c(ch, nama, side, wrist, hand_dir, f, bow=None):
    if bow is None: bow = _BOW_NOW.get(nama, 0)
    # sama seperti kaki: pose lengan berulang (diam/bicara/pegang)
    # di-aim sekali per karakter+sisi+target+bungkuk dada
    kunci = (nama, side, tuple(wrist), tuple(hand_dir), bow)
    n = ".L" if side > 0 else ".R"
    if kunci in _ARM_CACHE:
        for bone, q in _ARM_CACHE[kunci]:
            pb = ch["rig"].pose.bones[bone]
            pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
        return
    pose_arm(ch["rig"], side, wrist, hand_dir, f)
    _ARM_CACHE[kunci] = [(b + n, tuple(ch["rig"].pose.bones[b + n].rotation_quaternion))
                         for b in ("upper_arm", "forearm", "hand")]
def arms_c(ch, nama, frame, mode):
    # replika arms() chibi_dialog (diam/bicara) lewat cache pose
    for s in (-1, 1):
        if mode == "diam":
            w, h = mx(Vector((0.50, -0.10, 0.70)), s), mx(Vector((0.35, -0.2, -1)), s)
        elif s > 0:
            w, h = Vector((0.45, -0.42, 0.96)), Vector((0.3, -0.8, 0.4))
        else:
            w, h = Vector((-0.50, -0.10, 0.70)), Vector((-0.35, -0.2, -1))
        pose_arm_c(ch, nama, s, w, h, frame)
POINT = {2, 4, 17, 21, 24, 28, 36, 40, 43, 45}   # Sinta menunjuk/menuduh
BOW = {'sopir': {13, 23}, 'ibu1': {14, 18}, 'ibu2': {15, 19}}
LAWAN = {
 'gang': {'sinta': 'qennan', 'qennan': 'sinta', 'ibu1': 'qennan'},
 'terminal': {'sinta': 'qennan', 'qennan': 'sinta', 'sopir': 'qennan',
              'petugas': 'sinta', 'ibu1': 'qennan', 'ibu2': 'qennan'},
}
# mata hidup: objek iris/pupil/kilau tiap karakter
PUPIL = {nm: [o for o in ch["eyes"] if o.name.split('.')[0] in ('iris','pupil','kilau','kilau2')]
         for nm, ch in CHARS.items()}
print('PUPIL', {k: len(v) for k, v in PUPIL.items()}, flush=True)

# ---------- animasi per baris ----------
_prev_rig = {}     # nama -> (loc, rotz, skala, loc_name)
_prev_prop = {}    # nama -> (obj, loc, rot_euler tuple)
_prev_lampu = None  # (loc, rot_euler tuple, energy, loc_name)
def key_prop(nama, obj, a, loc, rot):
    if nama in _prev_prop and a > 1:
        _o, _ploc, _prot = _prev_prop[nama]
        obj.location = _ploc; obj.rotation_euler = _prot
        obj.keyframe_insert('location', frame=a - 1)
        obj.keyframe_insert('rotation_euler', frame=a - 1)
    obj.location = loc; obj.rotation_euler = rot
    obj.keyframe_insert('location', frame=a)
    obj.keyframe_insert('rotation_euler', frame=a)
    _prev_prop[nama] = (obj, loc, rot)
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    a = max(1, int(L['start'] * FPS)); b = int(L['end'] * FPS)
    speaker = None if sp == 'narator' else sp
    for name, p in POS[loc].items():
        ch = CHARS[name]
        lawan = LAWAN[loc].get(name, 'qennan')
        if speaker and name != speaker and speaker in POS[loc]: lawan = speaker
        tp = POS[loc][lawan]
        base = BASE_YAW[loc]
        rel = wrap(yaw_to(p, tp) - base)
        if True:
            yaw = base + max(-0.85, min(0.85, 0.45 * rel))
            head_yaw = 24 if rel > 0 else -24
        _loc_baru = (p[0], p[1], p[2])
        if name in _prev_rig and a > 1:
            _ploc, _protz, _psk, _plocname = _prev_rig[name]
            key_obj(ch["rig"], a - 1, loc=_ploc, rotz=_protz)
            ch["rig"].scale = (_psk, _psk, _psk)
            ch["rig"].keyframe_insert('scale', frame=a - 1)
        key_obj(ch["rig"], a, loc=_loc_baru, rotz=yaw)
        ch["rig"].scale = (0.5, 0.5, 0.5)
        ch["rig"].keyframe_insert('scale', frame=a)
        _loc_akhir = _loc_baru
        _prev_rig[name] = (_loc_akhir, yaw, 0.5, loc)
        bow = 16 if i in BOW.get(name, ()) else 0
        head_pitch = bow * 0.5
        key_bone(ch["rig"], "chest", a, pitch=bow)
        key_bone(ch["rig"], "chest", b, pitch=bow)
        key_bone(ch["rig"], "head", a, yaw=head_yaw, pitch=head_pitch)
        key_bone(ch["rig"], "head", b, yaw=head_yaw + (6 if i % 2 else -6), pitch=head_pitch)
        key_bone(ch["rig"], "hips", a)
        key_legs(ch, a, p[3], name, loc)
        # GERAK CEKATAN: sway ringan dada/kepala/pinggul, offset per
        # karakter agar tidak serempak; antisipasi di awal shot
        _ci = list(CHARS).index(name)
        _ph = _ci * 5
        for _k, _f in enumerate(range(a + 6 + _ph % 6, b - 2, 12)):
            _sgn = 1 if (_k + _ci) % 2 == 0 else -1
            key_bone(ch["rig"], "chest", _f, pitch=bow + _sgn * 4, roll=_sgn * 3)
            key_bone(ch["rig"], "head", _f, yaw=head_yaw + _sgn * 9,
                     pitch=head_pitch + (3 if _sgn > 0 else -2))
            key_bone(ch["rig"], "hips", _f, roll=_sgn * 2)
        key_bone(ch["rig"], "chest", b, pitch=bow)
        # MATA MENATAP LAWAN: pupil bergeser ke arah lawan bicara,
        # berpindah halus di tengah shot mengikuti pembicara
        _gx = max(-0.038, min(0.038, (tp[0] - p[0]) * 0.045))
        _gz = -0.012 if tp[1] < p[1] else 0.008
        for _o in PUPIL[name]:
            _o.location = (_gx, 0, _gz); _o.keyframe_insert('location', frame=a)
            _o.location = (_gx * 0.4, 0, _gz + 0.014)
            _o.keyframe_insert('location', frame=(a + b) // 2)
            _o.location = (_gx, 0, _gz); _o.keyframe_insert('location', frame=b)
    # mulut: pembicara bergerak, pendengar + narasi RAPAT
    for name, ch in CHARS.items():
        key_shape(ch["mouth"], "MulutBuka", a, 0.0)
        if name == speaker:
            talk(ch, a + 2, b - 2)
        key_shape(ch["mouth"], "MulutBuka", min(b + 2, FRAMES), 0.0)
    _BOW_NOW.clear(); _BOW_NOW.update(
        {nm: (16 if i in BOW.get(nm, ()) else 0) for nm in POS[loc]})
    # lengan: gestur cekatan berganti tiap ~14 frame untuk pembicara
    for name, p in POS[loc].items():
        ch = CHARS[name]
        if loc == 'gang' and i >= 42 and name == 'qennan':
            for f in (a + 2, b - 2):
                pose_arm_c(ch, name, 1, Vector((0.34, -0.52, 1.06)), Vector((0.2, -0.7, 0.5)), f)
                pose_arm_c(ch, name, -1, mx(Vector((0.50, -0.10, 0.70)), -1),
                         mx(Vector((0.35, -0.2, -1)), -1), f)
        elif i in POINT and name == 'sinta':
            for f in (a + 3, (a + b) // 2, b - 3):
                _up = 1.18 if f != (a + b) // 2 else 1.30
                pose_arm_c(ch, name, 1, Vector((0.55, -0.62, _up)), Vector((0.3, -1, 0.1)), f)
                pose_arm_c(ch, name, -1, mx(Vector((0.52, -0.05, 0.82)), -1),
                         mx(Vector((0.4, -0.1, -1)), -1), f)
        elif name == speaker:
            _ci = list(CHARS).index(name)
            for _k, f in enumerate(range(a + 3, b - 3, 14)):
                if (_k + _ci) % 2 == 0:
                    arms_c(ch, name, f, "bicara")
                else:  # gestur tangan kiri bergantian
                    pose_arm_c(ch, name, -1, Vector((-0.45, -0.42, 1.02)), Vector((-0.3, -0.8, 0.4)), f)
                    pose_arm_c(ch, name, 1, mx(Vector((0.50, -0.10, 0.70)), 1),
                             mx(Vector((0.35, -0.2, -1)), 1), f)
            arms_c(ch, name, min(b + 4, FRAMES), "diam")
        else:
            arms_c(ch, name, a + 4, "diam")
            arms_c(ch, name, (a + b) // 2, "bicara" if i % 2 else "diam")
    # figuran improvisasi: melambai / gestur kecil (hukum 8)
    for name in ('ibu1', 'ibu2'):
        if name in POS[loc]:
            ch = CHARS[name]
            if i % 3 == 0:
                for f in range(a + 4, b, 12):
                    pose_arm_c(ch, name, 1, mx(Vector((0.78, -0.52, 1.95)), 1),
                             mx(Vector((0.4, -0.2, 1.0)), 1), f)
                    pose_arm_c(ch, name, -1, mx(Vector((0.50, -0.10, 0.70)), -1),
                             mx(Vector((0.35, -0.2, -1)), -1), f)
            else:
                arms_c(ch, name, a + 4, "bicara" if i % 3 == 1 else "diam")
    if loc == 'gang' and i >= 42:
        key_prop('hp', hp, a, (-0.04, 3.50, 0.74),
                 (math.radians(78), 0, math.radians(-8)))
    # lampu wajah per lokasi (mengikuti motor saat shot 9)
    fl = {'gang': (0, -0.6, 2.6, 0, 4.0), 'terminal': (TX - 3.8, -4.8, 2.6, TX - 3.8, -2.3)}[loc]
    _lloc_baru = (fl[0], fl[1], fl[2])
    _lrot_baru = (Vector((fl[3], fl[4], 0.85)) - Vector(_lloc_baru)).to_track_quat('-Z', 'Y').to_euler()
    _lenergy_baru = 48
    if _prev_lampu is not None and a > 1:
        _ploc, _prot, _penergy, _plocname = _prev_lampu
        face_light.location = _ploc; face_light.rotation_euler = _prot
        face_light.data.energy = _penergy
        face_light.keyframe_insert('location', frame=a - 1)
        face_light.keyframe_insert('rotation_euler', frame=a - 1)
        face_light.data.keyframe_insert('energy', frame=a - 1)
    face_light.location = _lloc_baru; face_light.rotation_euler = _lrot_baru
    face_light.data.energy = _lenergy_baru
    face_light.keyframe_insert('location', frame=a)
    face_light.keyframe_insert('rotation_euler', frame=a)
    face_light.data.keyframe_insert('energy', frame=a)
    _lloc_akhir = _lloc_baru
    _prev_lampu = (_lloc_akhir, tuple(_lrot_baru), _lenergy_baru, loc)
# teleport antar-lokasi + SKALA = CONSTANT (fix Ep1)
for ch in CHARS.values():
    if ch["rig"].animation_data and ch["rig"].animation_data.action:
        for fc in all_fcurves(ch["rig"].animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT' if fc.data_path in ('location', 'rotation_euler', 'scale') else 'LINEAR'
for _nama, (_o, _l, _r) in _prev_prop.items():
    if _o.animation_data and _o.animation_data.action:
        for fc in all_fcurves(_o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
if face_light.animation_data and face_light.animation_data.action:
    for fc in all_fcurves(face_light.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
if face_light.data.animation_data and face_light.data.animation_data.action:
    for fc in all_fcurves(face_light.data.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# kedip berkala
for ci, ch in enumerate(CHARS.values()):
    for f in range(37 + ci * 29, FRAMES, 91 + ci * 23):
        for df, v in ((-2, 0), (0, 1), (1, 1), (3, 0)):
            if 1 <= f + df <= FRAMES: key_shape(ch["eyes"], "Kedip", f + df, v)

# ---------- kamera hard cut per baris ----------
# fix 28 Des: jarak/lensa konsisten per lokasi (kepala semua subjek
# dalam safe zone audit, tidak ada lompat skala antar-shot), geser
# kecil saja mengikuti pembicara; karakter tetap di posisi terakhir.
cam_data = bpy.data.cameras.new('cam_ep2s'); cam_data.lens = 42
cam_data.sensor_fit = "VERTICAL"; cam_data.sensor_height = 32; cam_data.clip_end = 400
cam = bpy.data.objects.new('cam_ep2s', cam_data); sc.collection.objects.link(cam); sc.camera = cam
def set_cam(loc, tgt, lens=42):
    cam.location = loc; cam_data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
SHOTCAM = {}
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    if loc == 'gang':
        spec = ((0.05, -0.25, 1.45), (0.03, 4.0, 0.72), 30)
    else:
        if i == 1 or i == 12:
            spec = ((TX - 3.8, -4.7, 2.3), (TX - 3.8, -2.3, 0.65), 22)
        elif sp == 'sopir':
            spec = ((TX - 5.4, -4.55, 1.6), (TX - 5.4, -2.3, 0.80), 30)
        elif sp == 'ibu1':
            spec = ((TX - 4.6, -4.55, 1.6), (TX - 4.6, -2.3, 0.80), 30)
        elif sp == 'petugas':
            spec = ((TX - 2.2, -4.55, 1.6), (TX - 2.2, -2.3, 0.80), 30)
        elif sp == 'ibu2':
            spec = ((TX - 3.0, -4.55, 1.6), (TX - 3.0, -2.3, 0.80), 30)
        else:
            spec = ((TX - 3.8, -4.55, 1.6), (TX - 3.8, -2.3, 0.80), 30)
    SHOTCAM[i] = spec
    a = max(1, int(L['start'] * FPS))
    set_cam(*spec)
    cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
    cam_data.keyframe_insert('lens', frame=a)
set_cam(*SHOTCAM[45]); cam.keyframe_insert('location', frame=FRAMES); cam.keyframe_insert('rotation_euler', frame=FRAMES)
for fc in all_fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT'
if cam_data.animation_data and cam_data.animation_data.action:
    for fc in all_fcurves(cam_data.animation_data.action):
        if fc.data_path == 'lens':
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
            print('LENSA keys=' + ','.join(
                f'{int(kp.co.x)}:{kp.co.y:.0f}/{kp.interpolation}'
                for kp in fc.keyframe_points), flush=True)

# ---------- render setup ----------
ENGINE = os.environ.get('EP3_ENGINE', 'EEVEE').upper()
if ENGINE == 'CYCLES':
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
else:
    try: sc.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError: sc.render.engine = "BLENDER_EEVEE"
    if hasattr(sc.eevee, "use_raytracing"): sc.eevee.use_raytracing = False
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.resolution_percentage = int(os.environ.get('EP3_SCALE', '100'))
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
sc.view_settings.view_transform = "Standard"
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == "BEVEL": m.show_render = False
print(f'EP3SULTAN frames={FRAMES} total={TOTAL}s mode={MODE} engine={ENGINE} objek={len(bpy.data.objects)}', flush=True)

CHAR_LOCS = {'qennan': {'gang', 'terminal'}, 'sinta': {'gang', 'terminal'},
             'sopir': {'terminal'}, 'petugas': {'terminal'},
             'ibu1': {'gang', 'terminal'}, 'ibu2': {'terminal'}}
def set_visibility(loc, i=0):
    for o in gang_objs: o.hide_render = loc != 'gang'
    for o in terminal_objs: o.hide_render = loc != 'terminal'
    for o in hp_objs: o.hide_render = _BASE_HIDE[id(o)] or not (loc == 'gang' and i >= 42)
    for name, ch in CHARS.items():
        tampil = loc in CHAR_LOCS[name]
        for o in [ch["rig"]] + list(ch["rig"].children_recursive):
            o.hide_render = not tampil
    for o, locs in ibu_extra:
        o.hide_render = loc not in locs
def shot_pada_frame(f):
    aktif = TL['lines'][0]
    for L in TL['lines']:
        if int(L['start'] * FPS) <= f: aktif = L
        else: break
    return aktif
def render_still(path, frame):
    sc.frame_set(frame); sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = path; t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0; print(f'RENDERED {os.path.basename(path)} f{frame} {dt:.1f}s', flush=True)
    return dt

if MODE == 'stills':
    samples = int(os.environ.get('EP3_SAMPLES', '6'))
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    times = []
    _only = [int(x) for x in os.environ.get('EP3_ONLY', '').split(',') if x]
    for L in TL['lines']:
        if _only and L['i'] not in _only: continue
        f = int((L['start'] + min(0.9, L['dur'] * 0.4)) * FPS)
        sc.frame_set(f)
        probe = {nm: round(CHARS[nm]["mouth"][0].data.shape_keys.key_blocks["MulutBuka"].value, 2)
                  for nm in ('qennan', 'sinta', 'sopir', 'petugas')}
        print(f"PROBE shot{L['i']:02d} {loc_of(L['i'])} sp={L['sp']} mulut={probe}", flush=True)
        set_visibility(loc_of(L['i']), L['i'])
        if os.environ.get('EP3_AUDIT'):
            if 'AAT' not in globals():
                sys.path.insert(0, HERE)
                sys.path.insert(0, os.path.expanduser('~/workspace/audit-anti-tembus'))
                import audit_anti_tembus as AAT
            _loc = loc_of(L['i'])
            _chars = list(POS[_loc])
            AAT.audit_shot(karakter=_chars, kamera=cam,
                           duduk=(),
                           label=f"shot{L['i']:02d}-{_loc}")
        if os.environ.get('EP3_AUDIT_ONLY'):
            times.append(0.0)
        else:
            times.append(render_still(f"{OUT}/stills/shot-{L['i']:02d}.png", f))
    print(f"EP3SULTAN STILLS DONE rata2={sum(times)/len(times):.1f}s/frame min={min(times):.1f} max={max(times):.1f}", flush=True)
    if not os.environ.get('EP3_NOBLEND'):
        bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep3-sultan.blend")
elif MODE == 'anim':
    s, e, outdir = int(ARGS[1]), int(ARGS[2]), ARGS[3]
    samples = int(ARGS[4]) if len(ARGS) > 4 else 8
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    os.makedirs(outdir, exist_ok=True)
    sc.render.image_settings.file_format = 'PNG'
    for f in range(s, e + 1):
        _L = shot_pada_frame(f)
        set_visibility(loc_of(_L['i']), _L['i'])
        render_still(os.path.join(outdir, f"f{f:05d}.png"), f)
    print(f'EP3SULTAN ANIM DONE {s}-{e}', flush=True)
elif MODE == 'frames':
    _frames = [int(x) for x in ARGS[1].split(',') if x]
    outdir = ARGS[2]
    samples = int(ARGS[3]) if len(ARGS) > 3 else 6
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    os.makedirs(outdir, exist_ok=True)
    for f in _frames:
        _L = shot_pada_frame(f)
        set_visibility(loc_of(_L['i']), _L['i'])
        sc.frame_set(f)
        _skala = {nm: round(CHARS[nm]["rig"].scale.x, 4)
                  for nm in ('qennan', 'sinta')}
        _pos = {nm: tuple(round(v, 2) for v in CHARS[nm]["rig"].location)
                for nm in ('qennan', 'sinta')}
        print(f"PROBE_FRAME f{f} shot{_L['i']:02d} {loc_of(_L['i'])} skala={_skala} "
              f"lensa={cam_data.lens:.2f} pos={_pos} "
              f"cam={tuple(round(v, 2) for v in cam.location)}", flush=True)
        render_still(os.path.join(outdir, f"f{f:05d}.png"), f)
    print(f'EP3SULTAN FRAMES DONE {_frames}', flush=True)
elif MODE == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep3-sultan.blend"); print('EP3SULTAN SAVED', flush=True)
