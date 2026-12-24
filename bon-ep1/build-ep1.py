# Episode 1 "Token Bunyi Jam 12 Malam" — Warung Bon Terakhir (UPGRADE 24 Des 2026)
# Karakter gabungan Claude (mulut berlubang, pendengar rapat, dialog
# berhadapan hukum 10, tertawa dua tangan ke atas) skala 0,5 di interior
# paten Claude (kontrakan malam + warteg), gang malam + Avanza Claude
# melintas di jalan raya hitam ujung gang (roda poros Y, sudut=jarak/0,27),
# HP layar token + amplop BON berisi uang Claude, Bu Haji kerudung+celemek.
# 30 baris dialog, mix 111,361 dtk @24fps = 2673 frame.
# Mode: stills | anim START END OUTDIR [SAMPLES] | save
# Env: EP1_OUT, EP1_SAMPLES (stills, bawaan 6), EP1_ENGINE (EEVEE|CYCLES)
import bpy, math, os, sys, json, time, random
from mathutils import Vector
random.seed(24)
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
TL = json.load(open(cari('timeline.json', HERE, os.path.expanduser('~'))))
FPS = 24; TOTAL = TL['total']; FRAMES = math.ceil(TOTAL * FPS)  # 2673
OUT = os.environ.get('EP1_OUT') or os.path.expanduser('~/ep1-out')
os.makedirs(OUT + '/stills', exist_ok=True); os.makedirs(OUT + '/qa-seq', exist_ok=True)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stills']
MODE = ARGS[0] if ARGS else 'stills'

def all_fcurves(action):
    """Blender 4.5 legacy + 5.x slotted action fcurves."""
    if action is None: return []
    if hasattr(action, "fcurves"): return list(action.fcurves)
    out=[]
    for layer in getattr(action, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []) or []:
                out.extend(list(bag.fcurves))
    return out

# ---------- karakter Claude terpatch gabungan (kaos hijau polos, tanpa
# kancing, rambut Sinta bergelombang meruncing) ----------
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
# dunia malam netral; terang/gelap diatur lampu per set + keyframe world
world = bpy.data.worlds.new("W_ep1"); world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.06, 0.14, 1); bg.inputs["Strength"].default_value = 0.55
sc.world = world

# ---------- helper set sendiri (gang, meja, galon, lilin) ----------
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

WOOD = mat('kayu', (0.48, 0.28, 0.14), 0.75); WOODL = mat('kayu_muda', (0.72, 0.46, 0.24), 0.75)
WHITE = mat('putih', (0.98, 0.97, 0.94), 0.4); TEAL = mat('teal', (0.06, 0.42, 0.42), 0.8)
DARK = mat('gelap', (0.05, 0.04, 0.04), 0.5); RED = mat('merah', (0.72, 0.16, 0.12), 0.6)

# meja kecil kontrakan (permukaan z=0,45) untuk HP token + amplop BON
box('meja_ep1_top', (0, -0.88, 0.43), (0.62, 0.30, 0.02), WOODL)
for sx in (-0.55, 0.55):
    for sy in (-1.10, -0.66): cyl('meja_ep1_kaki', (sx, sy, 0.21), 0.025, 0.42, WOOD)
# lilin menyala di meja (token mati) + cahaya berkedip
cyl('lilin', (-0.48, -0.80, 0.52), 0.030, 0.14, WHITE)
flame = sphere('api_lilin', (-0.48, -0.80, 0.625), (0.018, 0.018, 0.038),
               mat('api', (1, 0.65, 0.2), 0.3, emit=4.0), seg=12)
candle_pt = light('cahaya_lilin', 'POINT', (-0.48, -0.80, 0.75), 2.2, (1, 0.72, 0.38))

# ---------- gang malam + jalan raya hitam ujung gang ----------
_before_gang = set(bpy.data.objects)
PAVE = mat('paving_gang', (0.40, 0.39, 0.38), 0.95); ASPH = mat('aspal_hitam', (0.045, 0.045, 0.05), 0.95)
box('gang_paving', (GX, 0.1, -0.02), (4.6, 1.95, 0.02), PAVE, bevel=0)
box('jalan_raya_hitam', (GX, -2.55, -0.015), (7.5, 0.62, 0.015), ASPH, bevel=0)  # hukum 6
for i in range(-5, 6): box('marka_jalan', (GX + i * 1.35, -2.55, 0.004), (0.42, 0.045, 0.004), WHITE, bevel=0)
box('trotoar_gang', (GX, -1.82, 0.03), (4.6, 0.10, 0.03), mat('beton', (0.55, 0.54, 0.52), 0.9), bevel=0)
WALLC = [(0.92, 0.82, 0.66), (0.84, 0.90, 0.82), (0.94, 0.78, 0.68), (0.80, 0.86, 0.94)]
for i, hx in enumerate((GX - 3.3, GX - 1.1, GX + 1.1, GX + 3.3)):
    wm = mat(f'dinding_gang{i}', WALLC[i], 0.9)
    box('rumah_gang', (hx, 2.35, 1.05), (1.05, 0.55, 1.05), wm, bevel=0)
    box('atap_gang', (hx, 2.35, 2.28), (1.18, 0.68, 0.16), mat('atap_terakota', (0.66, 0.28, 0.15), 0.85), rot=(0.18, 0, 0))
    box('pintu_gang', (hx - 0.45, 1.78, 0.62), (0.26, 0.03, 0.62), WOOD)  # hukum 7 pintu
    box('jendela_gang', (hx + 0.42, 1.78, 1.25), (0.34, 0.03, 0.40),
        mat('jendela_malam', (0.95, 0.75, 0.42), 0.3, emit=0.9))  # interior menyala
    box('jendela_bingkai', (hx + 0.42, 1.76, 1.25), (0.37, 0.015, 0.04), WOOD, bevel=0)
# jemuran + pot + lampu gang di tepi (bukan tengah jalan)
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
light('lampu_gang_pt', 'POINT', (GX + 2.9, -1.55, 3.05), 48, (1, 0.80, 0.45))
light('bulan_gang', 'AREA', (GX - 2.5, -4.5, 4.5), 150, (0.70, 0.80, 1.0), 3.0, target=(GX, 0, 0.8))
# galon yang diantar Raka
galon = cyl('galon_raka', (GX - 1.2, -0.42, 0.34), 0.13, 0.44, mat('galon_biru', (0.35, 0.65, 0.95), 0.35))
galon_leher = cyl('galon_raka_leher', (GX - 1.2, -0.42, 0.60), 0.05, 0.09, mat('galon_biru', (0.35, 0.65, 0.95), 0.35))
galon_leher.parent = galon; galon_leher.location = (0, 0, 0.26)

# ---------- Avanza Claude melintas jalan ujung gang ----------
mg = {"__name__": "mpv_claude"}; exec(compile(open(MPV_SRC).read(), MPV_SRC, "exec"), mg)
avanza, roda, _kemudi = mg["buat_mobil"](True)  # malam: lampu depan hidup
avanza.name = "AvanzaClaude_silver"
cat = bpy.data.materials.new("MPV_Cat_silver_ep1"); cat.use_nodes = True
_b = cat.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = mg["lin"](mg["WARNA"]["silver"])
_b.inputs["Roughness"].default_value = .30; _b.inputs["Metallic"].default_value = .75
for o in avanza.children_recursive:
    if o.type == "MESH":
        for i, slot in enumerate(o.material_slots):
            if slot.material and slot.material.name.startswith("MPV_Cat"):
                o.material_slots[i].material = cat
avanza.location = (GX - 6.5, -2.55, 0)
gang_objs = [o for o in bpy.data.objects if o not in _before_gang]; avanza.rotation_euler.z = 0  # depan +X, searah jalan

# ---------- HP token + amplop BON Claude ----------
hg = {"__name__": "hp_uang_claude"}; exec(compile(open(HP_SRC).read(), HP_SRC, "exec"), hg)
hp = hg["buat_hp"]("HP_Root", "token", (240, 185, 50), lokasi=(0.30, -0.88, 0.56), akhiran="_EP1")
hp.rotation_euler = (math.radians(72), 0, math.radians(-14))
amplop = hg["buat_amplop"]((-0.05, -0.88, 0.45), nominal=(50000,))
amplop.scale = (1.7, 1.7, 1.7); amplop.rotation_euler.z = math.radians(-8)
# geser animasi uang-masuk-amplop ke baris 30 (bawaan frame 1-120)
f30 = int(TL['lines'][29]['start'] * FPS)
for o in amplop.children_recursive:
    if o.animation_data and o.animation_data.action:
        for fc in all_fcurves(o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.co.x = f30 + kp.co.x * 0.55; kp.handle_left.x = f30 + kp.handle_left.x * 0.55; kp.handle_right.x = f30 + kp.handle_right.x * 0.55
        o.animation_data.action.update_tag()
for _f, _z in ((1, -0.60), (f30 - 1, -0.60), (f30, 0.45)):  # di laci, belum tampil
    amplop.location = (-0.05, -0.88, _z); amplop.keyframe_insert('location', frame=_f)
for fc in all_fcurves(amplop.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------- karakter ----------
raka = make_character("raka", female=False)
sinta = make_character("sinta", female=True)
buhaji = make_character("buhaji", female=True)
# Bu Haji: blus ungu, rok/celana cokelat, rambut->kerudung teal + drape + celemek + kacamata
for mname, rgb in (("buhaji_blus", (0.45, 0.22, 0.55)), ("buhaji_celana", (0.42, 0.28, 0.16)),
                   ("buhaji_rambut", (0.06, 0.42, 0.42)), ("buhaji_jepit", (0.06, 0.42, 0.42))):
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'RGB': n.outputs[0].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
            if n.type == 'BSDF_PRINCIPLED': n.inputs["Base Color"].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
            if n.type == 'MIX' and len(n.inputs) > 6: n.inputs[6].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
drape = ellipsoid("kerudung_drape", Vector((0, 0.42, 1.42)), (0.58, 0.30, 0.62), TEAL, seg=24)
attach(drape, buhaji["rig"], "head")
celemek = ellipsoid("celemek", Vector((0, -0.25, 0.78)), (0.16, 0.04, 0.22), WHITE, seg=20)
attach(celemek, buhaji["rig"], "chest")
for s in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.018,
                                     location=(s * 0.20, -0.52, 1.86), rotation=(math.radians(90), 0, 0))
    gl = bpy.context.object; gl.name = 'kacamata_buhaji'; gl.data.materials.append(DARK)
    attach(gl, buhaji["rig"], "head")
CHARS = {'raka': raka, 'sinta': sinta, 'buhaji': buhaji}
for ch in CHARS.values(): ch["rig"].scale = (0.5, 0.5, 0.5)

# posisi per lokasi (x, y); raka gang berjalan (diatur terpisah)
POS = {
 'kontrakan': {'raka': (-0.62, -0.15), 'sinta': (0.22, -0.15), 'buhaji': (WX - 1.05, 0.85)},
 'warteg': {'buhaji': (WX - 1.05, 0.85), 'raka': (WX - 0.28, -0.18), 'sinta': (WX + 0.58, -0.18)},
 'gang': {'sinta': (GX + 0.62, -0.15), 'raka': (GX - 0.55, -0.15), 'buhaji': (WX - 1.05, 0.85)},
 'amplop': {'raka': (-0.58, -0.30), 'sinta': (0.34, -0.30), 'buhaji': (WX - 1.05, 0.85)},
}
def loc_of(i): return 'kontrakan' if i <= 10 else 'warteg' if i <= 17 else 'gang' if i <= 20 else 'warteg' if i <= 29 else 'amplop'
def yaw_to(a, b): return math.atan2(b[0] - a[0], -(b[1] - a[1]))
def key_obj(o, f, loc=None, rotz=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rotz is not None: o.rotation_euler = (0, 0, rotz); o.keyframe_insert('rotation_euler', frame=f)

face_light = light('lampu_wajah', 'AREA', (0, -2.6, 1.9), 26, (1, 0.86, 0.70), 1.6)

# ---------- animasi per baris ----------
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    a = max(1, int(L['start'] * FPS)); b = int(L['end'] * FPS)
    speaker = 'raka' if sp == 'raka_narasi' else sp
    others = [n for n in ('raka', 'sinta', 'buhaji') if n != speaker and loc != 'kontrakan' or n in ('raka', 'sinta')]
    # posisi + hadap lawan bicara (hukum 10): pembicara & pendengar saling menuju
    for name, ch in CHARS.items():
        p = POS[loc][name]
        if name == 'raka' and loc == 'gang': continue  # jalan, di bawah
        target_name = speaker if name != speaker else ('sinta' if speaker == 'raka' else 'raka')
        if loc == 'warteg' and speaker != 'buhaji' and name == speaker: target_name = 'buhaji' if i in (15, 25) else ('sinta' if speaker == 'raka' else 'raka')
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
    # mulut: pembicara bergerak, pendengar RAPAT 0, narasi batin tertutup
    for name, ch in CHARS.items():
        key_shape(ch["mouth"], "MulutBuka", a, 0.0)
        if name == speaker and sp != 'raka_narasi' and i != 29:
            talk(ch, a + 2, b - 2)
        key_shape(ch["mouth"], "MulutBuka", min(b + 2, FRAMES), 0.0)
    # lengan: pembicara gestur, pendengar diam
    for name, ch in CHARS.items():
        if name == speaker and sp != 'raka_narasi' and i != 29 and not (name == 'raka' and loc == 'gang'):
            arms(ch, a + 4, "bicara"); arms(ch, max(a + 5, b - 6), "bicara"); arms(ch, min(b + 4, FRAMES), "diam")
        elif not (name == 'raka' and loc == 'gang') and i != 29:
            arms(ch, a + 4, "diam")
    if i == 29:  # Sinta tertawa: dua tangan ke atas, mulut lebar, badan goyang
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
    # lampu wajah mengikuti set + world terang warteg / gelap malam
    cx = {'kontrakan': -0.2, 'warteg': WX - 0.2, 'gang': GX, 'amplop': -0.1}[loc]
    face_light.location = (cx, -2.7, 1.9)
    face_light.rotation_euler = (Vector((cx, -0.15, 0.85)) - face_light.location).to_track_quat('-Z', 'Y').to_euler()
    face_light.keyframe_insert('location', frame=a); face_light.keyframe_insert('rotation_euler', frame=a)
    face_light.data.energy = 34 if loc == 'warteg' else 30 if loc == 'gang' else 20
    face_light.data.keyframe_insert('energy', frame=a)
    bg.inputs["Color"].default_value = (0.30, 0.24, 0.16, 1) if loc == 'warteg' else (0.04, 0.06, 0.14, 1)
    bg.inputs["Color"].keyframe_insert('default_value', frame=a)
    bg.inputs["Strength"].default_value = 0.7 if loc == 'warteg' else 0.55
    bg.inputs["Strength"].keyframe_insert('default_value', frame=a)
# teleport antar-set = CONSTANT (tidak meluncur)
_f18 = int(TL['lines'][17]['start'] * FPS); _f20e = int(TL['lines'][19]['end'] * FPS)
for _nm, ch in CHARS.items():
    if ch["rig"].animation_data and ch["rig"].animation_data.action:
        for fc in all_fcurves(ch["rig"].animation_data.action):
            for kp in fc.keyframe_points:
                if fc.data_path in ('location', 'rotation_euler'):
                    kp.interpolation = 'LINEAR' if (_nm == 'raka' and _f18 <= kp.co.x <= _f20e) else 'CONSTANT'
                else:
                    kp.interpolation = 'LINEAR'
for fc in all_fcurves(face_light.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# Raka jalan bawa galon di gang (baris 18-20): langkah ~1/dtk, kaki bergantian
f18 = int(TL['lines'][17]['start'] * FPS); f20e = int(TL['lines'][19]['end'] * FPS)
x0, x1 = GX - 1.55, GX - 0.55
key_obj(raka["rig"], f18 - 1, loc=(x0, -0.15, 0), rotz=1.15)
for f in range(f18, f20e + 1, 6):
    t = (f - f18) / max(1, (f20e - f18)); x = x0 + (x1 - x0) * t
    bob = abs(math.sin(t * math.pi * 12)) * 0.022
    key_obj(raka["rig"], f, loc=(x, -0.15, bob), rotz=1.15 - 0.45 * t)
    swing = math.sin(t * math.pi * 12) * 20
    key_bone(raka["rig"], "thigh.L", f, pitch=swing); key_bone(raka["rig"], "thigh.R", f, pitch=-swing)
    key_bone(raka["rig"], "shin.L", f, pitch=max(0, -swing) * 0.7); key_bone(raka["rig"], "shin.R", f, pitch=max(0, swing) * 0.7)
    galon.location = (x + 0.34, -0.42, 0.34 + bob); galon.keyframe_insert('location', frame=f)
for f in (f18 + 4, (f18 + f20e) // 2, f20e - 4):  # dua tangan memegang galon di depan
    for s in (-1, 1):
        pose_arm(raka["rig"], s, mx(Vector((0.30, -0.62, 0.78)), s), mx(Vector((0.2, -0.6, -0.6)), s), f)
for bone in ("thigh.L", "thigh.R", "shin.L", "shin.R"):
    key_bone(raka["rig"], bone, f18 - 2); key_bone(raka["rig"], bone, f20e + 4)
key_obj(galon, 1, loc=(GX - 1.51, -0.42, 0.34)); key_obj(galon, f18 - 1, loc=(GX - 1.51, -0.42, 0.34))
f21 = int(TL['lines'][20]['start'] * FPS)
key_obj(galon, f21, loc=(WX - 1.75, 0.55, 0.34))  # galon sampai di warteg
if galon.animation_data and galon.animation_data.action:
    for fc in all_fcurves(galon.animation_data.action):
        for kp in fc.keyframe_points:
            if kp.co.x in (f18 - 1, f21): kp.interpolation = 'CONSTANT'

# Avanza melintas selama baris 18-19, roda berputar pada poros Y (hukum 9)
f19e = int(TL['lines'][18]['end'] * FPS)
f18e = int(TL['lines'][17]['end'] * FPS)
for f, x in ((1, GX - 6.5), (f18, GX - 3.4), (f18e, GX + 4.9), (FRAMES, GX + 5.6)):
    avanza.location = (x, -2.55, 0); avanza.keyframe_insert('location', frame=f)
    for r in roda:
        r.rotation_euler = (0, -(x - (GX - 6.5)) / mg["R_BAN"], 0)
        r.keyframe_insert('rotation_euler', frame=f)
# api lilin berkedip sepanjang episode
for f in range(1, FRAMES, 6):
    s = 1 + 0.18 * math.sin(f * 0.9)
    flame.scale = (0.018 * s, 0.018 * s, 0.038 * (2 - s)); flame.keyframe_insert('scale', frame=f)
    candle_pt.data.energy = 2.0 + 0.7 * math.sin(f * 0.9); candle_pt.data.keyframe_insert('energy', frame=f)
# kedip berkala
for ci, ch in enumerate(CHARS.values()):
    for f in range(60 + ci * 41, FRAMES, 173):
        for df, v in ((-3, 0), (0, 1), (1, 1), (4, 0)):
            if 1 <= f + df <= FRAMES: key_shape(ch["eyes"], "Kedip", f + df, v)

# ---------- kamera hard cut per baris ----------
cam_data = bpy.data.cameras.new('cam_ep1'); cam_data.lens = 45
cam_data.sensor_fit = "VERTICAL"; cam_data.sensor_height = 32; cam_data.clip_end = 200
cam = bpy.data.objects.new('cam_ep1', cam_data); sc.collection.objects.link(cam); sc.camera = cam
def set_cam(loc, tgt, lens=45):
    cam.location = loc; cam_data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
SHOTCAM = {}
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    speaker = 'raka' if sp == 'raka_narasi' else sp
    p = POS[loc][speaker]
    if i == 18: cam_spec = ((GX - 0.2, -7.3, 2.45), (GX - 0.35, -0.35, 0.72), 38)       # gang wide + Avanza
    elif i == 29: cam_spec = ((WX + 0.05, -4.35, 1.50), (WX + 0.10, -0.15, 0.85), 42)  # tertawa medium
    elif i == 30: cam_spec = ((0.15, -3.05, 1.40), (-0.05, -0.80, 0.55), 48)          # amplop BON close
    elif loc == 'gang': cam_spec = ((p[0] + 0.55, -3.6, 1.35), (p[0] - 0.15, -0.15, 0.85), 45)
    elif i % 3 == 1: cam_spec = ((p[0] * 0.35 + (WX if loc == 'warteg' else 0) * 0.65, -4.45, 1.45),
                                 ((WX - 0.2 if loc == 'warteg' else -0.2), -0.15, 0.82), 42)  # medium semua
    else: cam_spec = ((p[0] + (0.55 if speaker == 'sinta' else -0.55), -3.15, 1.30),
                      (p[0], p[1] if speaker == 'buhaji' else -0.15, 0.88), 48)                                          # close pembicara, pendengar di tepi
    SHOTCAM[i] = cam_spec
    a = max(1, int(L['start'] * FPS) - 6)
    set_cam(*cam_spec)
    cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
    cam_data.keyframe_insert('lens', frame=a)
set_cam(*SHOTCAM[30]); cam.keyframe_insert('location', frame=FRAMES); cam.keyframe_insert('rotation_euler', frame=FRAMES)
for fc in all_fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------- render setup ----------
ENGINE = os.environ.get('EP1_ENGINE', 'EEVEE').upper()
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
print(f'EP1 frames={FRAMES} total={TOTAL}s mode={MODE} engine={ENGINE} objek={len(bpy.data.objects)}', flush=True)

def set_visibility(loc):
    for o in kcoll.objects: o.hide_render = loc not in ('kontrakan', 'amplop')
    for o in wcoll.objects: o.hide_render = loc != 'warteg'
    for o in gang_objs: o.hide_render = loc != 'gang'
    for o in [buhaji["rig"]] + list(buhaji["rig"].children_recursive): o.hide_render = loc != 'warteg'
    galon.hide_render = galon_leher.hide_render = loc not in ('gang', 'warteg')
def render_still(path, frame):
    sc.frame_set(frame); sc.render.image_settings.file_format = 'PNG'
    sc.render.filepath = path; t0 = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t0; print(f'RENDERED {os.path.basename(path)} f{frame} {dt:.1f}s', flush=True)
    return dt

if MODE == 'stills':
    samples = int(os.environ.get('EP1_SAMPLES', '6'))
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    times = []
    _only = [int(x) for x in os.environ.get('EP1_ONLY', '').split(',') if x]
    for L in TL['lines']:
        if _only and L['i'] not in _only: continue
        f = int((L['start'] + min(0.9, L['dur'] * 0.4)) * FPS)
        sc.frame_set(f)
        probe = {nm: round(ch["mouth"][0].data.shape_keys.key_blocks["MulutBuka"].value, 2)
                  for nm, ch in CHARS.items()}
        print(f"PROBE shot{L['i']:02d} {loc_of(L['i'])} sp={L['sp']} mulut={probe}", flush=True)
        set_visibility(loc_of(L['i']))
        times.append(render_still(f"{OUT}/stills/shot-{L['i']:02d}.png", f))
    # frame berurutan QA: jalan+galon+Avanza, tertawa, mulut buka/rapat
    seq = [('seq-jalan-a', f18 + 30), ('seq-jalan-b', f18 + 42), ('seq-jalan-c', f18 + 54),
           ('seq-tawa-a', int(TL['lines'][28]['start'] * FPS) + 14),
           ('seq-tawa-b', int(TL['lines'][28]['start'] * FPS) + 22),
           ('seq-tawa-c', int(TL['lines'][28]['start'] * FPS) + 30),
           ('seq-amplop-a', f30 + 30), ('seq-amplop-b', f30 + 70)]
    for nm, f in ([] if _only else seq):
        set_visibility('gang' if 'jalan' in nm else 'warteg' if 'tawa' in nm else 'amplop')
        render_still(f"{OUT}/qa-seq/{nm}.png", min(f, FRAMES))
    print(f"EP1 STILLS DONE rata2={sum(times)/len(times):.1f}s/frame min={min(times):.1f} max={max(times):.1f}", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep1.blend")
elif MODE == 'anim':
    s, e, outdir = int(ARGS[1]), int(ARGS[2]), ARGS[3]
    samples = int(ARGS[4]) if len(ARGS) > 4 else 8
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    os.makedirs(outdir, exist_ok=True)
    _locs = {loc_of(L['i']) for L in TL['lines'] if int(L['end'] * FPS) >= s and int(L['start'] * FPS) <= e}
    if len(_locs) == 1: set_visibility(next(iter(_locs)))
    print('EP1 chunk lokasi', _locs, flush=True)
    sc.render.image_settings.file_format = 'PNG'
    for f in range(s, e + 1):
        t0 = time.time(); render_still(os.path.join(outdir, f"f{f:05d}.png"), f)
    print(f'EP1 ANIM DONE {s}-{e}', flush=True)
elif MODE == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep1.blend"); print('EP1 SAVED', flush=True)
