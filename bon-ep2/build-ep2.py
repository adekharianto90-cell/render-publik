# Episode 2 "Motor Mogok di Hari Kondangan" — Warung Bon Terakhir
# Adaptasi build-ep1.py: karakter Claude skala 0,5 (Raka kemeja batik,
# Sinta kebaya magenta + sanggul + amplop kondangan putih di tangan kiri,
# Bu Haji kerudung+celemek), interior warteg/kontrakan paten Claude,
# gang pagi/malam + jalan raya hitam + Avanza Claude parkir ujung gang,
# Motor Beat realistis disepakati (buat_motor_realistis2.py, skala 0,68
# sebanding karakter chibi, roda pivot poros Y sudut=jarak/(0,28*0,68),
# ban menapak paving), HP chat + amplop BON uang 100.000 masuk laci meja.
# 30 baris dialog, mix 106,13 dtk @24fps = 2548 frame.
# Shot: 1-9 gang pagi motor mogok, 10-14 warteg katering Bu Haji,
# 15-18 gang malam bongkar motor kunci inggris + nyamuk,
# 19-27 gang pagi motor hidup (27 Sinta tertawa), 28-29 boncengan
# motor jalan, 30 amplop BON 100rb masuk laci kontrakan.
# Mode: stills | anim START END OUTDIR [SAMPLES] | save
# Env: EP2_OUT, EP2_SAMPLES (stills, bawaan 6), EP2_ENGINE (EEVEE|CYCLES),
#      EP2_ONLY (daftar shot still, mis. "1,15,28")
import bpy, math, os, sys, json, time, random
from mathutils import Vector, Matrix
random.seed(25)
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.path.expanduser('~')
def cari(nama, *dirs):
    for d in dirs:
        p = os.path.join(d, nama)
        if os.path.exists(p): return p
    raise FileNotFoundError(nama)
DUNIA_CLAUDE = os.path.join(HERE, '..', 'dunia', 'claude')
CHAR_SRC = cari('chibi_dialog.py', HERE, os.path.join(HERE, '..', 'gabung'))
INT_SRC = cari('set_interior_chibi.py', HERE, DUNIA_CLAUDE)
HP_SRC = cari('hp_dan_uang_chibi.py', HERE, DUNIA_CLAUDE)
MPV_SRC = cari('mobil_mpv_chibi.py', HERE, DUNIA_CLAUDE)
MOTOR_SRC = cari('motor_beat_realistis.py', HERE,
                 os.path.expanduser('~/workspace/motor-beat-3d'))
TL = json.load(open(cari('timeline.json', HERE, os.path.expanduser('~'))))
FPS = 24; TOTAL = TL['total']; FRAMES = math.ceil(TOTAL * FPS)  # 2548
OUT = os.environ.get('EP2_OUT') or os.path.expanduser('~/ep2-out')
os.makedirs(OUT + '/stills', exist_ok=True); os.makedirs(OUT + '/qa-seq', exist_ok=True)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stills']
MODE = ARGS[0] if ARGS else 'stills'

def all_fcurves(action):
    """Blender 4.5 legacy + 5.x slotted action fcurves (fix Blender 5.3)."""
    if action is None: return []
    if hasattr(action, "fcurves"): return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []) or []:
                out.extend(list(bag.fcurves))
    return out

# ---------- karakter Claude terpatch gabungan (sama Ep1) ----------
code = open(CHAR_SRC).read()
code = code.replace('shirt = shirt_material(name + "_kaos", (34, 132, 82), skin, stripe=(240, 242, 232))',
                    'shirt = shirt_material(name + "_kaos", (34, 132, 82), skin)')
code = code.replace('for z in (0.70, 0.82, 0.94, 1.06):', 'for z in ():')
code = code.replace("""    def drape(u, v, s):
        az = math.radians(78 + 204 * u)
        flare = 1.02 + 0.10 * math.sin(math.pi * v * 0.8)
        thick = s * (1 - 0.05 * v ** 3)
        wave = 1 + 0.012 * math.sin(u * 60)
        return HEAD_C + Vector((RX * flare * thick * wave * math.sin(az),
                                -RY * flare * thick * wave * math.cos(az),
                                0.08 - 0.72 * v - 0.05 * math.sin(math.pi * u) * v))""",
"""    def drape(u, v, s):
        az = math.radians(78 + 204 * u)
        flare = 1.02 + 0.10 * math.sin(math.pi * v * 0.8) + 0.045 * math.sin(u * 44 + v * 5) * v
        thick = s * (1 - 0.05 * v ** 3) * (1 - 0.35 * smooth(0.75, 1.0, v))
        wave = 1 + 0.03 * math.sin(u * 60 + v * 9)
        ujung = 0.10 * math.sin(u * 37) + 0.06 * math.sin(u * 13 + 2)
        return HEAD_C + Vector((RX * flare * thick * wave * math.sin(az),
                                -RY * flare * thick * wave * math.cos(az),
                                0.08 - (0.72 + ujung) * v - 0.05 * math.sin(math.pi * u) * v))""")
code = code.split("\ndef main():")[0]
g = {"__name__": "claude_char"}; exec(compile(code, CHAR_SRC, "exec"), g)
make_character, arms, talk = g["make_character"], g["arms"], g["talk"]
key_bone, key_shape, pose_arm, mx, attach = g["key_bone"], g["key_shape"], g["pose_arm"], g["mx"], g["attach"]
ellipsoid, cmaterial = g["ellipsoid"], g["material"]

# ---------- interior paten Claude ----------
ig = {"__name__": "claude_interior"}; exec(compile(open(INT_SRC).read(), INT_SRC, "exec"), ig)
build_set = ig["build_set"]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
WX, GX = 14.0, -14.0  # warteg x+14, gang x-14, kontrakan origin
kcoll, kcams = build_set("kontrakan", clear=True, dummy=False, prefix="K_")
wcoll, wcams = build_set("warteg", clear=False, dummy=False, prefix="W_")
for o in wcoll.objects:
    if o.parent is None: o.location.x += WX
    if o.type == 'FONT' and 'BAHARI' in o.data.body: o.data.body = o.data.body.replace('WARTEG BAHARI', 'WARTEG BU HAJI')
world = bpy.data.worlds.new("W_ep2"); world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.35, 0.55, 0.85, 1); bg.inputs["Strength"].default_value = 0.9
sc.world = world

# ---------- helper set sendiri ----------
M = {}
def mat(name, rgb, rough=0.8, emit=0.0):
    if name not in M: M[name] = cmaterial(name, tuple(int(c * 255) for c in rgb), rough, emit)
    return M[name]
def box(name, loc, scale, m, rot=(0, 0, 0), bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.rotation_euler = rot
    o.data.materials.append(m)
    if bevel > 0:
        mod = o.modifiers.new('bev', 'BEVEL'); mod.width = bevel; mod.segments = 2
    return o
def cyl(name, loc, r, d, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d, location=loc)
    o = bpy.context.object; o.name = name; o.rotation_euler = rot
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def sphere(name, loc, scale, m, seg=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(10, seg // 2), location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(m)
    bpy.ops.object.shade_smooth(); return o
def light(name, typ, loc, energy, color, size=1.0, target=(0, 0, 0.8)):
    d = bpy.data.lights.new(name, typ); d.energy = energy; d.color = color
    if typ == 'AREA': d.size = size
    o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def text_obj(name, body, loc, size, m, rot=(math.radians(90), 0, 0)):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.002
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; o.data.materials.append(m)
    return o

WOOD = mat('kayu', (0.48, 0.28, 0.14), 0.75); WOODL = mat('kayu_muda', (0.72, 0.46, 0.24), 0.75)
WHITE = mat('putih', (0.98, 0.97, 0.94), 0.4); TEAL = mat('teal', (0.06, 0.42, 0.42), 0.8)
DARK = mat('gelap', (0.05, 0.04, 0.04), 0.5); RED = mat('merah', (0.72, 0.16, 0.12), 0.6)
STEEL = mat('baja', (0.62, 0.65, 0.68), 0.35)

# meja kecil kontrakan (permukaan z=0,45) + laci terbuka untuk amplop BON
box('meja_ep2_top', (0, -0.88, 0.43), (0.62, 0.30, 0.02), WOODL)
for sx in (-0.55, 0.55):
    for sy in (-1.10, -0.66): cyl('meja_ep2_kaki', (sx, sy, 0.21), 0.025, 0.42, WOOD)
laci = box('laci_meja', (0.18, -1.06, 0.33), (0.30, 0.20, 0.07), WOOD)       # laci ditarik keluar
box('laci_dalam', (0.18, -1.06, 0.395), (0.26, 0.16, 0.012), mat('laci_gelap', (0.30, 0.18, 0.09), 0.9), bevel=0)
cyl('pegangan_laci', (0.18, -1.27, 0.33), 0.018, 0.16, STEEL, rot=(0, math.radians(90), 0))

# ---------- gang + jalan raya hitam ujung gang (pagi/malam) ----------
_before_gang = set(bpy.data.objects)
PAVE = mat('paving_gang', (0.46, 0.45, 0.44), 0.95); ASPH = mat('aspal_hitam', (0.045, 0.045, 0.05), 0.95)
box('gang_paving', (GX, 0.1, -0.02), (4.6, 1.95, 0.02), PAVE, bevel=0)
box('jalan_raya_hitam', (GX, -2.55, -0.015), (7.5, 0.62, 0.015), ASPH, bevel=0)  # hukum 6
for i in range(-5, 6): box('marka_jalan', (GX + i * 1.35, -2.55, 0.004), (0.42, 0.045, 0.004), WHITE, bevel=0)
box('trotoar_gang', (GX, -1.82, 0.03), (4.6, 0.10, 0.03), mat('beton', (0.55, 0.54, 0.52), 0.9), bevel=0)
WALLC = [(0.92, 0.82, 0.66), (0.84, 0.90, 0.82), (0.94, 0.78, 0.68), (0.80, 0.86, 0.94)]
jendela_malam, jendela_pagi = [], []
for i, hx in enumerate((GX - 3.3, GX - 1.1, GX + 1.1, GX + 3.3)):
    wm = mat(f'dinding_gang{i}', WALLC[i], 0.9)
    box('rumah_gang', (hx, 2.35, 1.05), (1.05, 0.55, 1.05), wm, bevel=0)
    box('atap_gang', (hx, 2.35, 2.28), (1.18, 0.68, 0.16), mat('atap_terakota', (0.66, 0.28, 0.15), 0.85), rot=(0.18, 0, 0))
    box('pintu_gang', (hx - 0.45, 1.78, 0.62), (0.26, 0.03, 0.62), WOOD)  # hukum 7 pintu
    jendela_malam.append(box('jendela_gang_malam', (hx + 0.42, 1.78, 1.25), (0.34, 0.03, 0.40),
                             mat('jendela_malam', (0.95, 0.75, 0.42), 0.3, emit=0.9)))
    jendela_pagi.append(box('jendela_gang_pagi', (hx + 0.42, 1.78, 1.25), (0.34, 0.03, 0.40),
                            mat('jendela_pagi', (0.45, 0.65, 0.85), 0.2)))
    box('jendela_bingkai', (hx + 0.42, 1.76, 1.25), (0.37, 0.015, 0.04), WOOD, bevel=0)
cyl('tiang_jemuran', (GX - 3.9, 1.15, 0.85), 0.03, 1.7, WOOD)
cyl('tiang_jemuran', (GX - 2.5, 1.15, 0.85), 0.03, 1.7, WOOD)
for i, c in enumerate([RED, WHITE, TEAL]):
    box('jemuran_baju', (GX - 3.65 + i * 0.48, 1.15, 1.30), (0.19, 0.015, 0.26), c)
for i in range(4):
    px = GX - 3.4 + i * 2.2
    cyl('pot_gang', (px, 1.55, 0.16), 0.17, 0.32, RED)
    sphere('tanaman_gang', (px, 1.55, 0.52), (0.26, 0.26, 0.24), mat('daun', (0.14, 0.48, 0.20), 0.9), seg=14)
cyl('tiang_lampu_gang', (GX + 2.9, -1.55, 1.55), 0.045, 3.1, DARK)
sphere('bola_lampu_gang', (GX + 2.9, -1.55, 3.18), (0.13, 0.13, 0.13),
       mat('bola_lampu', (1, 0.85, 0.55), 0.3, emit=2.5), seg=16)
lamp_gang = light('lampu_gang_pt', 'POINT', (GX + 2.9, -1.55, 3.05), 0, (1, 0.80, 0.45))
sun_gang = light('matahari_pagi', 'AREA', (GX - 3.0, -5.0, 6.0), 500, (1, 0.92, 0.78), 4.0, target=(GX, 0.3, 0.6))
moon_gang = light('bulan_gang', 'AREA', (GX - 2.5, -4.5, 4.5), 0, (0.70, 0.80, 1.0), 3.0, target=(GX, 0, 0.8))

# ---------- Avanza Claude parkir di jalan ujung gang (latar) ----------
mg = {"__name__": "mpv_claude"}; exec(compile(open(MPV_SRC).read(), MPV_SRC, "exec"), mg)
avanza, roda_av, _kemudi = mg["buat_mobil"](False)  # pagi: lampu mati
avanza.name = "AvanzaClaude_silver"
cat = bpy.data.materials.new("MPV_Cat_silver_ep2"); cat.use_nodes = True
_b = cat.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = mg["lin"](mg["WARNA"]["silver"])
_b.inputs["Roughness"].default_value = .30; _b.inputs["Metallic"].default_value = .75
for o in avanza.children_recursive:
    if o.type == "MESH":
        for i, slot in enumerate(o.material_slots):
            if slot.material and slot.material.name.startswith("MPV_Cat"):
                o.material_slots[i].material = cat
avanza.location = (GX + 4.35, -2.55, 0); avanza.rotation_euler.z = 0  # depan +X searah jalan

# ---------- Motor Beat realistis disepakati (skala 0,68) ----------
MS = 0.68
MOTOR_X0, MOTOR_Y = GX + 0.10, 0.55
mcode = open(MOTOR_SRC).read()
mcode = mcode.replace('bpy.ops.wm.read_factory_settings(use_empty=True)', '')
mcode = '\n'.join(l for l in mcode.splitlines()
                  if not l.startswith(('A=sys.argv', 'SAMPLES=int', 'OUT=A')))
mcode = mcode.split('# ---------- studio ----------')[0]
_before_motor = set(bpy.data.objects)
mog = {"__name__": "motor_beat"}; exec(compile(mcode, MOTOR_SRC, "exec"), mog)
motor_objs = [o for o in bpy.data.objects if o not in _before_motor]
motor = bpy.data.objects.new("MotorBeat_Root", None); sc.collection.objects.link(motor)
motor.empty_display_type = 'ARROWS'; motor.scale = (MS, MS, MS)
motor.location = (MOTOR_X0, MOTOR_Y, 0)
pivots = {}
for nama, x in (("RodaDepan_Pivot", 0.63), ("RodaBelakang_Pivot", -0.63)):
    p = bpy.data.objects.new(nama, None); sc.collection.objects.link(p)
    p.parent = motor; p.location = (x, 0.0, 0.28); pivots[nama] = p
WHEEL = ("Ban", "VelgRing", "Hub", "Palang", "AlurBan", "Cakram", "LubangCakram")
bpy.context.view_layer.update()
for o in motor_objs:
    base = o.name.split('.')[0]
    basis = o.matrix_basis.copy()
    if base in WHEEL:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        cx = sum(p.x for p in pts) / 8
        piv = pivots["RodaDepan_Pivot" if cx > 0 else "RodaBelakang_Pivot"]
        o.parent = piv; o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_basis = Matrix.Translation(piv.location).inverted() @ basis
    else:
        o.parent = motor; o.matrix_parent_inverse = Matrix.Identity(4)
        o.matrix_basis = basis
# lampu depan motor menyorot ke depan saat malam bongkar (hukum Beat malam)
spot_d = bpy.data.lights.new("LampuMotor_Spot", 'SPOT')
spot_d.energy = 0; spot_d.spot_size = math.radians(55); spot_d.spot_blend = 0.5
spot_d.color = (1, 0.92, 0.75)
spot_motor = bpy.data.objects.new("LampuMotor_Spot", spot_d); sc.collection.objects.link(spot_motor)
spot_motor.parent = motor; spot_motor.location = (0.72, 0, 0.72)
spot_motor.rotation_euler = (Vector((3.2, 0, 0.05)) - Vector((0.72, 0, 0.72))).to_track_quat('-Z', 'Y').to_euler()
# asap knalpot saat motor hidup (bola abu membesar-memudar, siklus)
asap = []
for k in range(5):
    s = sphere(f'asap_knalpot{k}', (MOTOR_X0 - 0.62, MOTOR_Y - 0.12, 0.30),
               (0.05, 0.05, 0.05), mat('asap', (0.62, 0.64, 0.66), 1.0), seg=12)
    asap.append(s)
gang_objs = [o for o in bpy.data.objects if o not in _before_gang]

# ---------- katering warteg: tumpukan kotak nasi + tas ----------
katering = []
for i in range(6):
    kx = WX - 1.28 + (i % 2) * 0.35; kz = 0.07 + (i // 2) * 0.135
    katering.append(box('kotak_katering', (kx, -0.95, kz), (0.16, 0.16, 0.06),
                        mat('kotak_nasi', (0.94, 0.88, 0.78), 0.85)))
    katering.append(box('kotak_katering_tutup', (kx, -0.95, kz + 0.062), (0.165, 0.165, 0.012), RED, bevel=0.004))
katering.append(box('tas_katering', (WX - 1.78, -0.95, 0.30), (0.30, 0.22, 0.30), TEAL))
katering.append(box('kotak_katering_tas', (WX - 1.78, -0.95, 0.66), (0.16, 0.16, 0.06),
                    mat('kotak_nasi', (0.94, 0.88, 0.78), 0.85)))

# ---------- HP chat di meja + amplop BON uang 100.000 ----------
hg = {"__name__": "hp_uang_claude"}; exec(compile(open(HP_SRC).read(), HP_SRC, "exec"), hg)
hp = hg["buat_hp"]("HP_Root", "chat", (240, 185, 50), lokasi=(0.42, -0.80, 0.56), akhiran="_EP2")
hp.rotation_euler = (math.radians(72), 0, math.radians(-14))
amplop = hg["buat_amplop"]((-0.22, -0.88, 0.45), nominal=(100000,))
amplop.scale = (1.7, 1.7, 1.7); amplop.rotation_euler.z = math.radians(-8)
f30 = int(TL['lines'][29]['start'] * FPS)
for o in amplop.children_recursive:
    if o.animation_data and o.animation_data.action:
        for fc in all_fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.co.x = f30 + kp.co.x * 0.55; kp.handle_left.x = f30 + kp.handle_left.x * 0.55; kp.handle_right.x = f30 + kp.handle_right.x * 0.55
        o.animation_data.action.update_tag()
# amplop di laci (belum tampil) -> di meja baris 30 -> masuk laci di akhir
f30e = int(TL['lines'][29]['end'] * FPS)
for _f, _loc in ((1, (-0.22, -0.88, -0.60)), (f30 - 1, (-0.22, -0.88, -0.60)),
                 (f30, (-0.22, -0.88, 0.45)), (f30 + 62, (-0.22, -0.88, 0.45)),
                 (f30 + 80, (0.18, -1.02, 0.42)), (FRAMES, (0.18, -1.02, 0.42))):
    amplop.location = _loc; amplop.keyframe_insert('location', frame=_f)
for fc in all_fcurves(amplop.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT' if kp.co.x <= f30 else 'BEZIER'

# ---------- karakter ----------
raka = make_character("raka", female=False)
sinta = make_character("sinta", female=True)
buhaji = make_character("buhaji", female=True)
def recolor(mname, rgb):
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'RGB': n.outputs[0].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
            if n.type == 'BSDF_PRINCIPLED': n.inputs["Base Color"].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
            if n.type == 'MIX' and len(n.inputs) > 6: n.inputs[6].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
# Raka kemeja batik cokelat + celana hitam (dandan kondangan)
recolor("raka_kaos", (0.42, 0.24, 0.12)); recolor("raka_celana", (0.10, 0.10, 0.12))
# Sinta kebaya magenta (dandan kondangan) + sanggul
recolor("sinta_blus", (0.72, 0.16, 0.42))
sanggul = ellipsoid("sanggul_sinta", Vector((0, 0.42, 2.28)), (0.30, 0.28, 0.26),
                    bpy.data.materials.get("sinta_rambut"), seg=20)
attach(sanggul, sinta["rig"], "head")
# Bu Haji: blus ungu, kerudung teal + drape + celemek + kacamata (sama Ep1)
recolor("buhaji_blus", (0.45, 0.22, 0.55)); recolor("buhaji_celana", (0.42, 0.28, 0.16))
recolor("buhaji_rambut", (0.06, 0.42, 0.42)); recolor("buhaji_jepit", (0.06, 0.42, 0.42))
drape = ellipsoid("kerudung_drape", Vector((0, 0.42, 1.42)), (0.58, 0.30, 0.62), TEAL, seg=24)
attach(drape, buhaji["rig"], "head")
celemek = ellipsoid("celemek", Vector((0, -0.25, 0.78)), (0.16, 0.04, 0.22), WHITE, seg=20)
attach(celemek, buhaji["rig"], "chest")
for s in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.018,
                                     location=(s * 0.20, -0.52, 1.86), rotation=(math.radians(90), 0, 0))
    gl = bpy.context.object; gl.name = 'kacamata_buhaji'; gl.data.materials.append(DARK)
    attach(gl, buhaji["rig"], "head")

def bake_attach(o, rig, bone):
    """Bake transform ke geometri ruang karakter lalu skin ke tulang."""
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)
    for md in list(o.modifiers):
        if md.type == 'BEVEL': o.modifiers.remove(md)
    attach(o, rig, bone)
    return o
# amplop kondangan putih di tangan kiri Sinta (ruang karakter, x2 skala)
amp_k = box('amplop_kondangan', (0.66, -0.10, 0.62), (0.17, 0.014, 0.115), WHITE,
            rot=(0.25, 0, 0.15), bevel=0)
bake_attach(amp_k, sinta["rig"], "hand.L")
amp_flap = box('amplop_kondangan_flap', (0.66, -0.125, 0.70), (0.17, 0.006, 0.045), RED,
               rot=(0.25, 0, 0.15), bevel=0)
bake_attach(amp_flap, sinta["rig"], "hand.L")
# kunci inggris di tangan kanan Raka (gagang + rahang torus + ulir)
kunci = []
kunci.append(bake_attach(box('kunci_inggris_gagang', (-0.62, -0.18, 0.64), (0.045, 0.22, 0.065),
                             STEEL, rot=(0.5, 0, -0.2), bevel=0), raka["rig"], "hand.R"))
bpy.ops.mesh.primitive_torus_add(major_radius=0.10, minor_radius=0.042,
                                 location=(-0.64, -0.38, 0.56), rotation=(0, math.radians(90), 0))
jaw = bpy.context.object; jaw.name = 'kunci_inggris_rahang'; jaw.data.materials.append(STEEL)
kunci.append(bake_attach(jaw, raka["rig"], "hand.R"))
kunci.append(bake_attach(cyl('kunci_inggris_ulir', (-0.63, -0.24, 0.63), 0.045, 0.05,
                             DARK, rot=(math.radians(90), 0, 0)), raka["rig"], "hand.R"))
# busi baru + lap di paving dekat motor (malam)
busi = cyl('busi_baru', (GX + 0.42, 0.02, 0.035), 0.018, 0.07, WHITE)
cyl('busi_baru_ulir', (GX + 0.42, 0.02, 0.012), 0.012, 0.025, STEEL)
lap = box('lap_bengkel', (GX - 0.28, 0.05, 0.012), (0.16, 0.13, 0.012), mat('lap', (0.55, 0.60, 0.68), 0.95), bevel=0)
# nyamuk sekampung: titik gelap mengorbit kepala Raka malam
nyamuk = [sphere(f'nyamuk{k}', (GX, 0, 1.0), (0.024, 0.024, 0.024), mat('nyamuk', (0.25, 0.20, 0.16), 0.9), seg=8) for k in range(7)]

CHARS = {'raka': raka, 'sinta': sinta, 'buhaji': buhaji}
for ch in CHARS.values(): ch["rig"].scale = (0.5, 0.5, 0.5)

POS = {
 'gang_pagi': {'sinta': (GX - 0.80, -0.38), 'raka': (GX + 0.48, -0.18), 'buhaji': (WX - 1.05, 0.85)},
 'warteg': {'buhaji': (WX - 1.05, 0.85), 'raka': (WX - 0.28, -0.18), 'sinta': (WX + 0.58, -0.18)},
 'gang_malam': {'sinta': (GX - 0.95, -0.40), 'raka': (GX + 0.05, -0.20), 'buhaji': (WX - 1.05, 0.85)},
 'gang_pagi2': {'buhaji': (GX - 1.45, -0.38), 'sinta': (GX - 0.62, -0.38), 'raka': (GX + 0.48, -0.18)},
 'motor': {'buhaji': (GX - 1.45, -0.38), 'raka': (MOTOR_X0 + 0.02, MOTOR_Y), 'sinta': (MOTOR_X0 - 0.36, MOTOR_Y)},
 'amplop': {'raka': (-0.58, -0.30), 'sinta': (0.34, -0.30), 'buhaji': (WX - 1.05, 0.85)},
}
def loc_of(i):
    return ('gang_pagi' if i <= 9 else 'warteg' if i <= 14 else 'gang_malam' if i <= 18
            else 'gang_pagi2' if i <= 27 else 'motor' if i <= 29 else 'amplop')
def yaw_to(a, b): return math.atan2(b[0] - a[0], -(b[1] - a[1]))
def key_obj(o, f, loc=None, rotz=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rotz is not None: o.rotation_euler = (0, 0, rotz); o.keyframe_insert('rotation_euler', frame=f)

face_light = light('lampu_wajah', 'AREA', (GX, -2.6, 1.9), 26, (1, 0.86, 0.70), 1.6)
LAUGH_I = 27

# ---------- animasi per baris ----------
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    a = max(1, int(L['start'] * FPS)); b = int(L['end'] * FPS)
    speaker = 'raka' if sp == 'raka_narasi' else sp
    for name, ch in CHARS.items():
        p = POS[loc][name]
        if loc == 'motor' and name in ('raka', 'sinta'): continue  # duduk, di bawah
        if loc == 'gang_malam' and name == 'raka': continue        # jongkok, di bawah
        target_name = speaker if name != speaker else ('sinta' if speaker == 'raka' else 'raka')
        if loc in ('warteg', 'gang_pagi2') and speaker != 'buhaji' and name == speaker and i in (11, 25):
            target_name = 'buhaji'
        tp = POS[loc][target_name]
        yaw = max(-0.85, min(0.85, 0.45 * yaw_to(p, tp)))
        if loc == 'amplop': yaw = max(-0.7, min(0.7, 0.62 * yaw_to(p, (-0.05, -0.88))))
        key_obj(ch["rig"], a, loc=(p[0], p[1], 0), rotz=yaw)
        if a > 1: key_obj(ch["rig"], a - 1, loc=ch["rig"].location.copy(), rotz=ch["rig"].rotation_euler.z)
        head_yaw = 18 if tp[0] > p[0] else -18
        if loc == 'amplop': head_yaw = 10 if name == 'raka' else -10
        key_bone(ch["rig"], "head", a, yaw=head_yaw)
        key_bone(ch["rig"], "head", b, yaw=head_yaw + (6 if i % 2 else -6))
        key_bone(ch["rig"], "chest", a); key_bone(ch["rig"], "chest", b)
        for bone in ("thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R", "hips"):
            key_bone(ch["rig"], bone, a)
    # mulut: pembicara bergerak, pendengar RAPAT 0, narasi batin tertutup
    for name, ch in CHARS.items():
        key_shape(ch["mouth"], "MulutBuka", a, 0.0)
        if name == speaker and sp != 'raka_narasi' and i != LAUGH_I:
            talk(ch, a + 2, b - 2)
        key_shape(ch["mouth"], "MulutBuka", min(b + 2, FRAMES), 0.0)
    # lengan: pembicara gestur, pendengar diam (kecuali pose khusus)
    for name, ch in CHARS.items():
        if i == LAUGH_I and name == 'sinta': continue
        if loc == 'gang_malam' and name == 'raka': continue
        if loc == 'motor' and name in ('raka', 'sinta'): continue
        if i in (1, 6) and name == 'raka': continue  # tangan di stang starter
        if name == speaker and sp != 'raka_narasi':
            arms(ch, a + 4, "bicara"); arms(ch, max(a + 5, b - 6), "bicara"); arms(ch, min(b + 4, FRAMES), "diam")
        else:
            arms(ch, a + 4, "diam")
    if i in (1, 6):  # Raka tangan kanan menekan starter di stang, kiri diam
        for f in (a + 4, b - 4):
            pose_arm(raka["rig"], -1, Vector((-0.30, -0.48, 0.92)), Vector((-0.2, -0.8, -0.3)), f)
            pose_arm(raka["rig"], 1, mx(Vector((0.50, -0.10, 0.70)), 1), mx(Vector((0.35, -0.2, -1)), 1), f)
    if i == 6:  # narasi cetek-cetek: kaki kanan engkol starter berulang
        for k, f in enumerate(range(a + 6, b - 4, 12)):
            key_bone(raka["rig"], "thigh.R", f, pitch=-38 if k % 2 == 0 else -6)
            key_bone(raka["rig"], "shin.R", f, pitch=30 if k % 2 == 0 else 4)
        key_bone(raka["rig"], "thigh.R", b + 4); key_bone(raka["rig"], "shin.R", b + 4)
    if i == LAUGH_I:  # Sinta tertawa: dua tangan ke atas, mulut lebar, goyang
        for f in range(a + 4, b, 10):
            for s in (-1, 1):
                pose_arm(sinta["rig"], s, mx(Vector((0.85, -1.55, 2.35)), s),
                         mx(Vector((0.35, -0.25, 1.0)), s), f)
        for k, f in enumerate(range(a + 2, b, 4)):
            key_shape(sinta["mouth"], "MulutBuka", f, 1.0 if k % 2 == 0 else 0.7)
            key_bone(sinta["rig"], "chest", f, pitch=-4 if k % 2 == 0 else 2)
            key_bone(sinta["rig"], "head", f, yaw=-10 + (8 if k % 2 == 0 else -8),
                     pitch=-6 if k % 2 == 0 else 3)
        arms(sinta, min(b + 6, FRAMES), "diam")
    # lampu wajah + world + matahari/lampu gang per lokasi
    cx = {'gang_pagi': GX - 0.1, 'warteg': WX - 0.2, 'gang_malam': GX - 0.4,
          'gang_pagi2': GX - 0.4, 'motor': GX + 0.1, 'amplop': -0.1}[loc]
    face_light.location = (cx, -2.7, 1.9)
    face_light.rotation_euler = (Vector((cx, -0.15, 0.85)) - face_light.location).to_track_quat('-Z', 'Y').to_euler()
    face_light.keyframe_insert('location', frame=a); face_light.keyframe_insert('rotation_euler', frame=a)
    face_light.data.energy = 34 if loc == 'warteg' else 30 if loc.startswith('gang') or loc == 'motor' else 22
    face_light.data.keyframe_insert('energy', frame=a)
    pagi = loc in ('gang_pagi', 'gang_pagi2', 'motor')
    malam = loc == 'gang_malam'
    bg.inputs["Color"].default_value = ((0.35, 0.55, 0.85, 1) if pagi else
                                        (0.04, 0.06, 0.14, 1) if malam else (0.30, 0.24, 0.16, 1))
    bg.inputs["Color"].keyframe_insert('default_value', frame=a)
    bg.inputs["Strength"].default_value = 0.9 if pagi else 0.55 if malam else 0.7
    bg.inputs["Strength"].keyframe_insert('default_value', frame=a)
    for lt, en in ((sun_gang, 500 if pagi else 0), (moon_gang, 150 if malam else 0),
                   (lamp_gang, 48 if malam else 0)):
        lt.data.energy = en; lt.data.keyframe_insert('energy', frame=a)
    spot_d.energy = 14 if malam else 0; spot_d.keyframe_insert('energy', frame=a)
    for o in jendela_malam:
        o.hide_render = not malam; o.keyframe_insert('hide_render', frame=a)
    for o in jendela_pagi:
        o.hide_render = malam; o.keyframe_insert('hide_render', frame=a)
# teleport antar-set = CONSTANT (kecuali boncengan baris 29)
f29a = int(TL['lines'][28]['start'] * FPS); f29e = int(TL['lines'][28]['end'] * FPS)
for _nm, ch in CHARS.items():
    if ch["rig"].animation_data and ch["rig"].animation_data.action:
        for fc in all_fcurves(ch["rig"].animation_data.action):
            for kp in fc.keyframe_points:
                if fc.data_path in ('location', 'rotation_euler'):
                    kp.interpolation = 'LINEAR' if (_nm in ('raka', 'sinta') and f29a - 2 <= kp.co.x <= f29e + 2) else 'CONSTANT'
                else:
                    kp.interpolation = 'LINEAR'
for fc in all_fcurves(face_light.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# Raka jongkok bongkar motor malam (baris 15-18): kunci inggris ke mesin
f15 = int(TL['lines'][14]['start'] * FPS); f18e = int(TL['lines'][17]['end'] * FPS)
key_obj(raka["rig"], f15 - 1, loc=(GX + 0.05, -0.20, -0.07), rotz=math.pi - 0.95)
key_obj(raka["rig"], f18e, loc=(GX + 0.05, -0.20, -0.07), rotz=math.pi - 0.95)
for f in range(f15, f18e + 1, 8):
    wob = math.sin(f * 0.55) * 7
    key_bone(raka["rig"], "thigh.L", f, pitch=-98); key_bone(raka["rig"], "thigh.R", f, pitch=-88)
    key_bone(raka["rig"], "shin.L", f, pitch=112); key_bone(raka["rig"], "shin.R", f, pitch=104)
    key_bone(raka["rig"], "chest", f, pitch=20 + wob * 0.4)
    key_bone(raka["rig"], "head", f, yaw=-24, pitch=14)  # menoleh ke Sinta + lihat mesin
    pose_arm(raka["rig"], -1, Vector((-0.34, -0.62, 0.52 + 0.05 * math.sin(f * 0.55))),
             Vector((-0.2, -0.9, -0.4)), f)   # tangan kanan kunci inggris memutar
    pose_arm(raka["rig"], 1, Vector((0.36, -0.55, 0.48)), Vector((0.2, -0.9, -0.4)), f)
for bone in ("thigh.L", "thigh.R", "shin.L", "shin.R", "chest"):
    key_bone(raka["rig"], bone, f15 - 3); key_bone(raka["rig"], bone, f18e + 5)
# nyamuk mengorbit kepala Raka selama malam
for k, ny in enumerate(nyamuk):
    for f in range(f15, f18e + 1, 6):
        t = f * 0.22 + k * 0.9
        ny.location = (GX + 0.05 + 0.34 * math.cos(t), -0.20 + 0.30 * math.sin(t),
                       0.78 + 0.14 * math.sin(t * 2.3 + k))
        ny.keyframe_insert('location', frame=f)
    key_obj(ny, 1, loc=(GX, 3.5, -0.5)); key_obj(ny, f15 - 1, loc=(GX, 3.5, -0.5))
    key_obj(ny, f18e + 2, loc=(GX, 3.5, -0.5))

# Motor hidup baris 19+: getaran halus + asap knalpot siklus
f19 = int(TL['lines'][18]['start'] * FPS) - 24  # SFX motor hidup di jeda
f28a = int(TL['lines'][27]['start'] * FPS)
def motor_dx(f):
    if f <= f29a: return 0.0
    if f >= f29e: return 2.3
    return 2.3 * (f - f29a) / max(1, f29e - f29a)
for f in range(1, FRAMES + 1, 12):
    hidup = f19 <= f <= f29e + 24
    motor.location = (MOTOR_X0 + motor_dx(f), MOTOR_Y, 0.004 * math.sin(f * 2.4) if hidup else 0)
    motor.keyframe_insert('location', frame=f)
for k, s in enumerate(asap):
    for f in range(f19, f29e + 25, 6):
        ph = ((f - f19) / 36.0 + k / 5.0) % 1.0
        mx_ = MOTOR_X0 + (2.3 if f >= f29a else 0)  # asap ikut posisi akhir kasar
        s.location = (MOTOR_X0 - 0.75 - 0.55 * ph + (2.3 * min(1, max(0, (f - f29a) / max(1, f29e - f29a))) if f >= f29a else 0),
                      MOTOR_Y - 0.12 - 0.10 * ph, 0.22 + 0.26 * ph)
        sc_ = 0.020 + 0.050 * ph; s.scale = (sc_, sc_, sc_)
        s.keyframe_insert('location', frame=f); s.keyframe_insert('scale', frame=f)
    key_obj(s, 1, loc=(GX, 3.5, -0.5)); key_obj(s, f19 - 1, loc=(GX, 3.5, -0.5))
    s.scale = (0.001, 0.001, 0.001); s.keyframe_insert('scale', frame=1)
    s.keyframe_insert('scale', frame=f19 - 1)

# Boncengan baris 28-29: duduk di jok, tangan stang/pinggang, motor jalan
# baris 29 sejauh 2,3 m ke timur; roda berputar pada poros Y sudut=jarak/(0,28*MS)
JARAK = 2.3
for f, dx in ((1, 0), (f28a - 1, 0), (f29a, 0), (f29e, JARAK), (FRAMES, JARAK)):
    motor.location = (MOTOR_X0 + dx, MOTOR_Y, motor.location.z)
    motor.keyframe_insert('location', frame=f)
    for piv in pivots.values():
        piv.rotation_euler = (0, -dx / (0.28 * MS), 0)
        piv.keyframe_insert('rotation_euler', frame=f)
for fc in all_fcurves(motor.animation_data.action):
    for kp in fc.keyframe_points:
        if fc.data_path == 'location' and f29a - 2 <= kp.co.x <= f29e + 2:
            kp.interpolation = 'LINEAR'
def pose_duduk(ch, f):
    for s, n in ((1, ".L"), (-1, ".R")):
        key_bone(ch["rig"], "thigh" + n, f, pitch=-78, roll=s * 10)
        key_bone(ch["rig"], "shin" + n, f, pitch=66)
        key_bone(ch["rig"], "foot" + n, f, pitch=-18)
for f, dx in ((f28a, 0), (f29a, 0), (f29e, JARAK)):
    key_obj(raka["rig"], f, loc=(MOTOR_X0 + dx + 0.02, MOTOR_Y, 0.27), rotz=math.pi / 2)
    key_obj(sinta["rig"], f, loc=(MOTOR_X0 + dx - 0.52, MOTOR_Y + 0.10, 0.30), rotz=math.pi / 2)
    pose_duduk(raka, f); pose_duduk(sinta, f)
    key_bone(raka["rig"], "head", f, yaw=26 if f == f28a else 8, pitch=4)   # menoleh Sinta lalu jalan
    key_bone(sinta["rig"], "head", f, yaw=-14, pitch=2)
    key_bone(raka["rig"], "chest", f, pitch=8); key_bone(sinta["rig"], "chest", f, pitch=6)
    for s in (-1, 1):  # Raka pegang grip stang; Sinta pegang pinggang Raka
        pose_arm(raka["rig"], s, mx(Vector((0.34, -0.42, 0.83)), s), mx(Vector((0.3, -0.6, -0.5)), s), f)
        pose_arm(sinta["rig"], s, mx(Vector((0.30, -0.40, 0.82)), s), mx(Vector((0.2, -0.8, -0.3)), s), f)
key_obj(raka["rig"], f28a - 1, loc=raka["rig"].location.copy(), rotz=raka["rig"].rotation_euler.z)
key_obj(sinta["rig"], f28a - 1, loc=sinta["rig"].location.copy(), rotz=sinta["rig"].rotation_euler.z)
for bone in ("thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R"):
    key_bone(raka["rig"], bone, f28a - 3); key_bone(sinta["rig"], bone, f28a - 3)
for _f, _dx in ((f29a, 0), (f29e, JARAK)):  # lampu wajah mengikuti boncengan
    face_light.location = (GX + 0.1 + _dx, -2.7, 1.9)
    face_light.rotation_euler = (Vector((GX + 0.1 + _dx, -0.15, 0.85)) - face_light.location).to_track_quat('-Z', 'Y').to_euler()
    face_light.keyframe_insert('location', frame=_f); face_light.keyframe_insert('rotation_euler', frame=_f)
for fc in all_fcurves(face_light.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR' if int(kp.co.x) == f29a else 'CONSTANT'
for _ch in (raka, sinta):
    for fc in all_fcurves(_ch["rig"].animation_data.action):
        if fc.data_path in ('location', 'rotation_euler'):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR' if int(kp.co.x) == f29a else 'CONSTANT'
# kedip berkala
for ci, ch in enumerate(CHARS.values()):
    for f in range(60 + ci * 41, FRAMES, 173):
        for df, v in ((-3, 0), (0, 1), (1, 1), (4, 0)):
            if 1 <= f + df <= FRAMES: key_shape(ch["eyes"], "Kedip", f + df, v)

# ---------- kamera hard cut per baris ----------
cam_data = bpy.data.cameras.new('cam_ep2'); cam_data.lens = 45
cam_data.sensor_fit = "VERTICAL"; cam_data.sensor_height = 32; cam_data.clip_end = 200
cam = bpy.data.objects.new('cam_ep2', cam_data); sc.collection.objects.link(cam); sc.camera = cam
def set_cam(loc, tgt, lens=45):
    cam.location = loc; cam_data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
SHOTCAM = {}
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    speaker = 'raka' if sp == 'raka_narasi' else sp
    p = POS[loc][speaker]
    if i == 1: cam_spec = ((GX - 0.15, -4.9, 1.50), (GX - 0.10, 0.0, 0.78), 38)      # gang wide pagi + motor
    elif i == 6: cam_spec = ((GX + 0.60, -3.5, 1.30), (GX + 0.28, 0.15, 0.62), 46)  # close motor engkol
    elif i == 15: cam_spec = ((GX - 0.55, -4.7, 1.65), (GX - 0.30, 0.05, 0.72), 38)     # gang malam wide
    elif i in (16, 17): cam_spec = ((GX - 1.05, -3.2, 1.30), (GX - 0.42, 0.0, 0.62), 44)  # kunci inggris
    elif i == 19: cam_spec = ((GX - 0.55, -5.1, 1.60), (GX - 0.50, 0.0, 0.78), 38)   # reveal motor hidup
    elif i == LAUGH_I: cam_spec = ((GX - 0.35, -3.6, 1.45), (GX - 0.45, -0.25, 0.85), 44)
    elif i == 28: cam_spec = ((GX + 0.15, -4.3, 1.5), (GX - 0.05, 0.45, 0.80), 42)   # siap boncengan
    elif i == 29: cam_spec = ((GX + 2.05, -4.3, 1.5), (GX + 1.85, 0.45, 0.80), 42)  # mengikuti jalan
    elif i == 30: cam_spec = ((-0.05, -3.45, 1.45), (-0.10, -0.85, 0.52), 46)          # amplop BON + laci close
    elif loc == 'warteg' and i % 2 == 0: cam_spec = ((WX - 0.2, -4.45, 1.45), (WX - 0.2, -0.15, 0.82), 42)
    elif loc.startswith('gang'):
        cam_spec = ((p[0] + (0.55 if speaker == 'sinta' else -0.55), -3.3, 1.35),
                    (p[0], -0.20, 0.85), 46)
    else: cam_spec = ((p[0] + (0.55 if speaker == 'sinta' else -0.55), -3.15, 1.30),
                      (p[0], p[1] if speaker == 'buhaji' else -0.15, 0.88), 48)
    SHOTCAM[i] = cam_spec
    a = max(1, int(L['start'] * FPS) - 6) if i != 30 else int(L['start'] * FPS)
    if i == 29:  # kamera mengikuti boncengan: key awal = posisi shot28
        set_cam(*SHOTCAM[28])
        cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
        cam_data.keyframe_insert('lens', frame=a)
        set_cam(*cam_spec)
        b29 = int(L['end'] * FPS)
        cam.keyframe_insert('location', frame=b29); cam.keyframe_insert('rotation_euler', frame=b29)
        cam_data.keyframe_insert('lens', frame=b29)
        continue
    set_cam(*cam_spec)
    cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
    cam_data.keyframe_insert('lens', frame=a)
set_cam(*SHOTCAM[30]); cam.keyframe_insert('location', frame=FRAMES); cam.keyframe_insert('rotation_euler', frame=FRAMES)
_a29 = int(TL['lines'][28]['start'] * FPS) - 6
for fc in all_fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR' if int(kp.co.x) == _a29 else 'CONSTANT'

# ---------- render setup ----------
ENGINE = os.environ.get('EP2_ENGINE', 'EEVEE').upper()
if ENGINE == 'CYCLES':
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
else:
    try: sc.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError: sc.render.engine = "BLENDER_EEVEE"
    if hasattr(sc.eevee, "use_raytracing"): sc.eevee.use_raytracing = False
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.resolution_percentage = 100; sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
sc.view_settings.view_transform = "Standard"
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == "BEVEL": m.show_render = False
print(f'EP2 frames={FRAMES} total={TOTAL}s mode={MODE} engine={ENGINE} objek={len(bpy.data.objects)}', flush=True)

def set_visibility(loc, i=0):
    gang = loc.startswith('gang') or loc == 'motor'
    for o in kcoll.objects: o.hide_render = loc != 'amplop'
    for o in wcoll.objects: o.hide_render = loc != 'warteg'
    for o in gang_objs: o.hide_render = not gang
    for o in katering: o.hide_render = loc != 'warteg'
    buhaji_tampil = loc in ('warteg', 'gang_pagi2') or i == 28
    for o in [buhaji["rig"]] + list(buhaji["rig"].children_recursive):
        o.hide_render = not buhaji_tampil
    for o in kunci: o.hide_render = loc != 'gang_malam'
    busi.hide_render = lap.hide_render = loc != 'gang_malam'
    amp_k.hide_render = amp_flap.hide_render = loc in ('gang_malam', 'amplop')
def render_still(path, frame):
    sc.frame_set(frame); sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = path; t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0; print(f'RENDERED {os.path.basename(path)} f{frame} {dt:.1f}s', flush=True)
    return dt

if MODE == 'stills':
    samples = int(os.environ.get('EP2_SAMPLES', '6'))
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    times = []
    _only = [int(x) for x in os.environ.get('EP2_ONLY', '').split(',') if x]
    for L in TL['lines']:
        if _only and L['i'] not in _only: continue
        f = int((L['start'] + min(0.9, L['dur'] * 0.4)) * FPS)
        sc.frame_set(f)
        probe = {nm: round(ch["mouth"][0].data.shape_keys.key_blocks["MulutBuka"].value, 2)
                  for nm, ch in CHARS.items()}
        print(f"PROBE shot{L['i']:02d} {loc_of(L['i'])} sp={L['sp']} mulut={probe}", flush=True)
        set_visibility(loc_of(L['i']), L['i'])
        times.append(render_still(f"{OUT}/stills/shot-{L['i']:02d}.png", f))
    seq = [('seq-engkol-a', int(TL['lines'][5]['start'] * FPS) + 12),
           ('seq-engkol-b', int(TL['lines'][5]['start'] * FPS) + 24),
           ('seq-kunci-a', f15 + 30), ('seq-kunci-b', f15 + 46),
           ('seq-tawa-a', int(TL['lines'][26]['start'] * FPS) + 14),
           ('seq-tawa-b', int(TL['lines'][26]['start'] * FPS) + 24),
           ('seq-bonceng-a', f29a + 18), ('seq-bonceng-b', f29a + 42),
           ('seq-bonceng-c', f29e - 12),
           ('seq-amplop-a', f30 + 34), ('seq-amplop-b', f30 + 72)]
    seq_loc = {'engkol': 'gang_pagi', 'kunci': 'gang_malam', 'tawa': 'gang_pagi2',
               'bonceng': 'motor', 'amplop': 'amplop'}
    for nm, f in ([] if (_only and not os.environ.get('EP2_SEQ')) else seq):
        set_visibility(seq_loc[nm.split('-')[1]], 28 if 'bonceng' in nm else 0)
        render_still(f"{OUT}/qa-seq/{nm}.png", min(f, FRAMES))
    print(f"EP2 STILLS DONE rata2={sum(times)/len(times):.1f}s/frame min={min(times):.1f} max={max(times):.1f}", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep2.blend")
elif MODE == 'anim':
    s, e, outdir = int(ARGS[1]), int(ARGS[2]), ARGS[3]
    samples = int(ARGS[4]) if len(ARGS) > 4 else 8
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    os.makedirs(outdir, exist_ok=True)
    _locs = {(loc_of(L['i']), L['i']) for L in TL['lines']
             if int(L['end'] * FPS) >= s and int(L['start'] * FPS) <= e}
    if len({l for l, _ in _locs}) == 1:
        _l, _i = next(iter(_locs)); set_visibility(_l, _i if len(_locs) == 1 else 0)
    print('EP2 chunk lokasi', _locs, flush=True)
    sc.render.image_settings.file_format = 'PNG'
    for f in range(s, e + 1):
        # visibilitas per frame mengikuti baris aktif (chunk lintas lokasi)
        _act = [L for L in TL['lines'] if int(L['start'] * FPS) - 6 <= f <= int(L['end'] * FPS) + 6]
        if _act: set_visibility(loc_of(_act[-1]['i']), _act[-1]['i'])
        render_still(os.path.join(outdir, f"f{f:05d}.png"), f)
    print(f'EP2 ANIM DONE {s}-{e}', flush=True)
elif MODE == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep2.blend"); print('EP2 SAVED', flush=True)
