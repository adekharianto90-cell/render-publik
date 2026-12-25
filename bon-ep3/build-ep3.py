# Episode 3 "Kulkas Kosong di Hari Arisan" — Warung Bon Terakhir
# Adaptasi build-ep2.py: karakter Claude skala 0,5 (Raka kemeja cokelat +
# celemek warteg/malam, Sinta kebaya magenta + sanggul, Bu Haji kerudung
# teal + celemek, 4 figuran ibu-ibu arisan), interior warteg/kontrakan
# paten Claude, gang + jalan raya hitam + Avanza Claude + Motor Beat
# parkir latar, HP chat + amplop BON uang 100.000 masuk laci meja.
# Kulkas paten diganti versi TERBUKA kosong (es batu di freezer + kecap
# sachet di rak pintu/rak dalam) khusus shot 1-9; selain itu kulkas
# paten tertutup tampil. 30 baris dialog (timeline.json episode3).
# Shot: 1-9 kontrakan siang kulkas terbuka kosong, 10-14 warteg kotak
# snack bertumpuk Bu Haji, 15-18 kontrakan malam gulung risoles (meja,
# wajan kompor portabel, risoles cokelat, jam dinding jam 2),
# 19-27 warteg reveal snack lengkap teh+buah (27 Sinta tertawa tangan
# ke atas luar rambut), 28-29 gang bawa kotak snack ibu-ibu datang,
# 30 amplop BON +100rb (total 250rb) masuk laci kontrakan.
# Mode: stills | anim START END OUTDIR [SAMPLES] | save
# Env: EP3_OUT, EP3_SAMPLES (stills, bawaan 6), EP3_ENGINE (EEVEE|CYCLES),
#      EP3_ONLY (daftar shot still, mis. "1,15,28"), EP3_SEQ (paksa qa-seq)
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
                 os.path.join(HERE, '..', 'episode2'),
                 os.path.expanduser('~/workspace/motor-beat-3d'))
TL = json.load(open(cari('timeline.json', HERE, os.path.expanduser('~'))))
FPS = 24; TOTAL = TL['total']; FRAMES = math.ceil(TOTAL * FPS)
OUT = os.environ.get('EP3_OUT') or os.path.expanduser('~/ep3-out')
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

# ---------- karakter Claude terpatch gabungan (sama Ep1/Ep2) ----------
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
world = bpy.data.worlds.new("W_ep3"); world.use_nodes = True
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
def cyl(name, loc, r, d, m, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc)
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
STEEL = mat('baja', (0.62, 0.65, 0.68), 0.35); PINK = mat('pink_snack', (0.92, 0.45, 0.62), 0.7)
CREAM = mat('kotak_snack', (0.96, 0.90, 0.78), 0.85)
RISOLES = mat('risoles_cokelat', (0.72, 0.42, 0.16), 0.65)
RISOLES2 = mat('risoles_panir', (0.85, 0.58, 0.24), 0.8)

def risoles(name, loc, rotz=0.0, m=None):
    """Risoles: silinder rebah ujung membulat (bola pipih di dua ujung)."""
    grp = []
    c = cyl(name, loc, 0.026, 0.125, m or RISOLES, rot=(0, math.radians(90), rotz))
    grp.append(c)
    for s in (-1, 1):
        grp.append(sphere(name + '_ujung', (loc[0] + s * 0.062 * math.cos(rotz),
                                            loc[1] - s * 0.062 * math.sin(rotz), loc[2]),
                          (0.026, 0.026, 0.026), m or RISOLES, seg=12))
    return grp

def kotak_snack(name, loc, lid=PINK, label=False, rotz=0.0):
    grp = [box(name, loc, (0.155, 0.155, 0.055), CREAM, rot=(0, 0, rotz)),
           box(name + '_tutup', (loc[0], loc[1], loc[2] + 0.058), (0.16, 0.16, 0.013), lid,
               rot=(0, 0, rotz), bevel=0.004)]
    if label:
        grp.append(text_obj(name + '_label', 'SNACK',
                            (loc[0] + 0.155 * math.sin(rotz), loc[1] - 0.158 * math.cos(rotz), loc[2]),
                            0.052, RED, rot=(math.radians(90), 0, rotz)))
    return grp

# ---------- kulkas TERBUKA kosong (shot 1-9) di posisi kulkas paten ----------
# paten: badan x -0.72..-0.26, y 1.34..1.76, z 0.03..0.98, pintu depan y~1.33
kulkas_paten = [o for o in kcoll.objects if 'kulkas' in o.name]
kulkas_terbuka = []
FRIDGE_WHITE = mat('kulkas_putih', (0.92, 0.94, 0.96), 0.35)
FRIDGE_IN = mat('kulkas_dalam', (0.86, 0.93, 0.97), 0.5, emit=0.25)
def kbox(name, loc, scale, m=FRIDGE_WHITE, rot=(0, 0, 0)):
    o = box(name, loc, scale, m, rot=rot, bevel=0.006); kulkas_terbuka.append(o); return o
# rangka: sisi kiri/kanan, atas, bawah, belakang, sekat freezer
kbox('kulkas_buka_kiri', (-0.705, 1.55, 0.505), (0.015, 0.21, 0.475))
kbox('kulkas_buka_kanan', (-0.275, 1.55, 0.505), (0.015, 0.21, 0.475))
kbox('kulkas_buka_atas', (-0.49, 1.55, 0.965), (0.23, 0.21, 0.015))
kbox('kulkas_buka_bawah', (-0.49, 1.55, 0.045), (0.23, 0.21, 0.015))
kbox('kulkas_buka_belakang', (-0.49, 1.745, 0.505), (0.23, 0.015, 0.475), FRIDGE_IN)
kbox('kulkas_buka_sekat_freezer', (-0.49, 1.55, 0.70), (0.20, 0.19, 0.012), FRIDGE_IN)
for _z in (0.30, 0.48):  # rak kaca kosong
    kbox('kulkas_rak_kosong', (-0.49, 1.56, _z), (0.20, 0.18, 0.006),
         mat('rak_kaca', (0.75, 0.88, 0.92), 0.2))
kbox('kulkas_laci_sayur_kosong', (-0.49, 1.58, 0.16), (0.19, 0.16, 0.09),
     mat('laci_kulkas', (0.80, 0.90, 0.94), 0.4))
kbox('kulkas_lampu_dalam', (-0.49, 1.40, 0.66), (0.10, 0.012, 0.018),
     mat('lampu_kulkas', (1, 0.98, 0.88), 0.3, emit=3.0))
for _sx in (-0.68, -0.30):  # kaki menapak lantai
    o = cyl('kulkas_buka_kaki', (_sx, 1.42, 0.015), 0.02, 0.03, DARK); kulkas_terbuka.append(o)
# pintu dibuka lebar ~170 derajat ke kiri (di depan dapur, tidak menembus):
# panel freezer atas + panel bawah, rak pintu menghadap kamera
kbox('kulkas_pintu_freezer_buka', (-0.94, 1.27, 0.835), (0.22, 0.018, 0.135))
kbox('kulkas_pintu_bawah_buka', (-0.94, 1.27, 0.37), (0.22, 0.018, 0.32))
for _z in (0.78, 0.30, 0.52):  # rak pintu kosong
    kbox('kulkas_rak_pintu', (-0.94, 1.235, _z), (0.19, 0.018, 0.035), FRIDGE_IN)
o = cyl('kulkas_gagang_buka', (-1.13, 1.235, 0.60), 0.014, 0.22, STEEL); kulkas_terbuka.append(o)
# es batu di freezer: nampan + kubus biru pucat (satu-satunya isi atas)
kbox('nampan_es_batu', (-0.52, 1.46, 0.725), (0.16, 0.12, 0.014),
     mat('nampan_es', (0.55, 0.78, 0.90), 0.4))
ES = mat('es_batu', (0.50, 0.78, 0.98), 0.15, emit=0.65)
for _i in range(8):
    kbox('es_batu_kubus', (-0.625 + (_i % 4) * 0.072, 1.415 + (_i // 4) * 0.09, 0.768),
         (0.032, 0.032, 0.030), ES, rot=(0, 0, 0.2 * (_i % 3 - 1)))
# kecap sachet: di rak dalam (tegak, label terbaca) + satu di rak pintu
def kecap_sachet(loc, rotz=0.0):
    grp = [box('kecap_sachet', loc, (0.066, 0.009, 0.092),
               mat('kecap_cokelat', (0.16, 0.07, 0.04), 0.45), rot=(0, 0, rotz), bevel=0.003),
           box('kecap_sachet_label', (loc[0], loc[1] - 0.010, loc[2] + 0.012),
               (0.058, 0.003, 0.038), RED, rot=(0, 0, rotz), bevel=0)]
    grp.append(text_obj('kecap_sachet_teks', 'KECAP', (loc[0], loc[1] - 0.015, loc[2] + 0.012),
                        0.038, WHITE, rot=(math.radians(90), 0, rotz)))
    kulkas_terbuka.extend(grp); return grp
kecap_sachet((-0.40, 1.43, 0.578), rotz=-0.12)          # rak tengah, sendiri
kecap_sachet((-0.86, 1.225, 0.395), rotz=0.10)          # rak pintu
# catatan arisan di dinding samping kulkas
note = box('catatan_arisan', (0.58, 1.785, 1.62), (0.14, 0.006, 0.17), WHITE, bevel=0)
kulkas_terbuka.append(note)
kulkas_terbuka.append(text_obj('catatan_arisan_teks', 'ARISAN\n16.00', (0.58, 1.775, 1.62),
                               0.062, RED))
lampu_kulkas = light('lampu_kulkas_pt', 'POINT', (-0.49, 1.15, 0.62), 2.2, (0.85, 0.93, 1.0))
# langit siang di jendela kontrakan (paten malam: langit gelap + bulan)
langit_siang = box('langit_siang_jendela', (0.15, 2.48, 1.30), (0.75, 0.02, 1.10),
                   mat('langit_siang', (0.45, 0.68, 0.95), 0.9, emit=0.7), bevel=0)
bulan_paten = [o for o in kcoll.objects if 'luar_bulan' in o.name]

# ---------- meja kecil kontrakan (z=0,45) + laci terbuka amplop BON ----------
meja_amplop = []
meja_amplop.append(box('meja_ep3_top', (0, -0.88, 0.43), (0.62, 0.30, 0.02), WOODL))
for sx in (-0.55, 0.55):
    for sy in (-1.10, -0.66):
        meja_amplop.append(cyl('meja_ep3_kaki', (sx, sy, 0.21), 0.025, 0.42, WOOD))
meja_amplop.append(box('laci_meja_ep3', (0.18, -1.06, 0.33), (0.30, 0.20, 0.07), WOOD))
meja_amplop.append(box('laci_dalam_ep3', (0.18, -1.06, 0.395), (0.26, 0.16, 0.012),
                       mat('laci_gelap', (0.30, 0.18, 0.09), 0.9), bevel=0))
meja_amplop.append(cyl('pegangan_laci_ep3', (0.18, -1.27, 0.33), 0.018, 0.16, STEEL,
                       rot=(0, math.radians(90), 0)))
# kertas total bon di meja
meja_amplop.append(box('kertas_total_bon', (-0.42, -0.78, 0.452), (0.13, 0.09, 0.004),
                       WHITE, rot=(0, 0, 0.15), bevel=0))
meja_amplop.append(text_obj('kertas_total_teks', 'TOTAL\n250rb', (-0.42, -0.78, 0.460),
                            0.045, RED, rot=(0, 0, 0.15)))

# ---------- gang + jalan raya hitam ujung gang (sama Ep2) ----------
_before_gang = set(bpy.data.objects)
PAVE = mat('paving_gang', (0.46, 0.45, 0.44), 0.95); ASPH = mat('aspal_hitam', (0.045, 0.045, 0.05), 0.95)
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
    box('jendela_gang_siang', (hx + 0.42, 1.78, 1.25), (0.34, 0.03, 0.40),
        mat('jendela_pagi', (0.45, 0.65, 0.85), 0.2))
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
       mat('bola_lampu', (1, 0.85, 0.55), 0.3, emit=0.4), seg=16)
sun_gang = light('matahari_siang', 'AREA', (GX - 3.0, -5.0, 6.0), 500, (1, 0.92, 0.78), 4.0, target=(GX, 0.3, 0.6))

# ---------- Avanza Claude parkir di jalan ujung gang (latar) ----------
mg = {"__name__": "mpv_claude"}; exec(compile(open(MPV_SRC).read(), MPV_SRC, "exec"), mg)
avanza, roda_av, _kemudi = mg["buat_mobil"](False)
avanza.name = "AvanzaClaude_silver"
cat = bpy.data.materials.new("MPV_Cat_silver_ep3"); cat.use_nodes = True
_b = cat.node_tree.nodes["Principled BSDF"]
_b.inputs["Base Color"].default_value = mg["lin"](mg["WARNA"]["silver"])
_b.inputs["Roughness"].default_value = .30; _b.inputs["Metallic"].default_value = .75
for o in avanza.children_recursive:
    if o.type == "MESH":
        for i, slot in enumerate(o.material_slots):
            if slot.material and slot.material.name.startswith("MPV_Cat"):
                o.material_slots[i].material = cat
avanza.location = (GX + 4.35, -2.55, 0); avanza.rotation_euler.z = 0

# ---------- Motor Beat realistis parkir latar gang (skala 0,68) ----------
MS = 0.68
MOTOR_X0, MOTOR_Y = GX + 2.65, 0.82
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
bpy.context.view_layer.update()
for o in motor_objs:
    basis = o.matrix_basis.copy()
    o.parent = motor; o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_basis = basis
gang_objs = [o for o in bpy.data.objects if o not in _before_gang]

# ---------- warteg: tumpukan kotak snack (10-14) ----------
snack_stacks = []
for sx, n, lid in ((-1.12, 4, PINK), (-0.76, 3, TEAL), (1.12, 3, PINK)):
    for k in range(n):
        snack_stacks += kotak_snack('kotak_snack_tumpuk', (WX + sx, -0.95, 0.055 + k * 0.125),
                                    lid=lid, label=(k == 1 and sx < 0))
snack_stacks.append(box('tas_snack', (WX - 1.48, -0.95, 0.28), (0.24, 0.20, 0.28), TEAL))
snack_stacks += kotak_snack('kotak_snack_tas', (WX - 1.48, -0.95, 0.62), lid=PINK)

# ---------- warteg reveal: meja snack lengkap teh + buah (19-27) ----------
reveal_meja = []
reveal_meja.append(box('meja_arisan_top', (WX - 0.05, -0.92, 0.44), (0.95, 0.34, 0.025), WOODL))
for sx in (-0.88, 0.78):
    for sy in (-1.18, -0.66):
        reveal_meja.append(cyl('meja_arisan_kaki', (WX + sx, sy, 0.21), 0.028, 0.42, WOOD))
reveal_meja.append(box('taplak_arisan', (WX - 0.05, -0.92, 0.472), (0.97, 0.36, 0.008),
                       mat('taplak', (0.95, 0.55, 0.60), 0.9), bevel=0))
# kotak snack terbuka berisi risoles + kue
reveal_meja.append(box('kotak_snack_terbuka', (WX - 0.62, -0.92, 0.51), (0.20, 0.20, 0.035), CREAM))
reveal_meja.append(box('kotak_snack_terbuka_tutup', (WX - 0.62, -0.68, 0.55), (0.20, 0.012, 0.10),
                       PINK, rot=(0.5, 0, 0), bevel=0.004))
for k in range(4):
    reveal_meja += risoles('risoles_kotak', (WX - 0.70 + (k % 2) * 0.16, -0.98 + (k // 2) * 0.13, 0.555),
                           rotz=0.15 * (k - 1.5))
reveal_meja += kotak_snack('kotak_snack_reveal', (WX - 0.05, -1.02, 0.53), lid=PINK, label=True)
reveal_meja += kotak_snack('kotak_snack_reveal2', (WX - 0.05, -1.02, 0.655), lid=TEAL)
# gelas teh manis (amber) berderet
TEH = mat('teh_manis', (0.62, 0.30, 0.06), 0.25)
for k in range(4):
    gx_ = WX + 0.38 + (k % 2) * 0.20; gy_ = -1.04 + (k // 2) * 0.24
    reveal_meja.append(cyl('gelas_teh', (gx_, gy_, 0.53), 0.045, 0.11,
                           mat('gelas_bening', (0.85, 0.92, 0.95), 0.15)))
    reveal_meja.append(cyl('isi_teh', (gx_, gy_, 0.545), 0.040, 0.085, TEH))
# piring buah: jeruk + apel + pisang
reveal_meja.append(cyl('piring_buah', (WX + 0.78, -0.82, 0.49), 0.19, 0.025, WHITE))
for k, (dx, dy, c) in enumerate(((-0.08, -0.04, (0.95, 0.50, 0.08)), (0.02, -0.09, (0.80, 0.12, 0.10)),
                                 (0.09, 0.03, (0.95, 0.50, 0.08)), (-0.03, 0.07, (0.80, 0.12, 0.10)),
                                 (0.03, 0.0, (0.95, 0.62, 0.10)))):
    reveal_meja.append(sphere('buah_arisan', (WX + 0.78 + dx, -0.82 + dy, 0.55 + (0.05 if k == 4 else 0)),
                              (0.052, 0.052, 0.052), mat(f'buah{k}', c, 0.45), seg=16))
for k in range(5):  # pisang melengkung dari bola-bola kuning
    a = -0.9 + k * 0.45
    reveal_meja.append(sphere('pisang_arisan', (WX + 0.52 + 0.11 * math.sin(a), -0.70,
                                                0.52 + 0.045 * math.cos(a)),
                              (0.030, 0.030, 0.030), mat('pisang', (0.96, 0.80, 0.20), 0.55), seg=12))

# ---------- kontrakan malam: meja gulung risoles + jam dinding (15-18) ----------
malam_objs = []
malam_objs.append(box('meja_gulung_top', (0.05, 0.18, 0.46), (0.62, 0.30, 0.025), WOODL))
for sx in (-0.50, 0.60):
    for sy in (-0.04, 0.40):
        malam_objs.append(cyl('meja_gulung_kaki', (sx, sy, 0.22), 0.028, 0.44, WOOD))
# nampan risoles cokelat jadi (kiri) + kulit lumpia mentah (tengah) + panir
malam_objs.append(box('nampan_risoles', (-0.34, 0.18, 0.495), (0.20, 0.16, 0.012), STEEL, bevel=0.004))
for k in range(6):
    malam_objs += risoles('risoles_jadi', (-0.42 + (k % 3) * 0.085, 0.11 + (k // 3) * 0.14, 0.525),
                          rotz=math.radians(90) + 0.1 * (k % 2), m=RISOLES if k % 2 else RISOLES2)
for k in range(3):  # tumpukan kulit risoles pucat
    malam_objs.append(cyl('kulit_risoles', (0.05, 0.24, 0.492 + k * 0.008), 0.085, 0.006,
                          mat('kulit_lumpia', (0.96, 0.90, 0.74), 0.9)))
malam_objs += risoles('risoles_digulung', (0.05, 0.02, 0.505), rotz=0.2, m=RISOLES2)
malam_objs.append(cyl('mangkuk_panir', (0.24, 0.34, 0.52), 0.075, 0.07, TEAL))
malam_objs.append(cyl('isi_panir', (0.24, 0.34, 0.552), 0.066, 0.012, RISOLES2))
# kompor portabel + wajan berisi risoles digoreng (kanan meja)
malam_objs.append(box('kompor_portabel', (0.50, 0.18, 0.515), (0.14, 0.14, 0.035), STEEL))
malam_objs.append(cyl('tungku_portabel', (0.50, 0.18, 0.538), 0.075, 0.012, DARK))
malam_objs.append(sphere('api_kompor', (0.50, 0.18, 0.552), (0.055, 0.055, 0.018),
                         mat('api_biru', (0.25, 0.55, 1.0), 0.4, emit=2.5), seg=14))
malam_objs.append(cyl('wajan_risoles', (0.50, 0.18, 0.585), 0.125, 0.045,
                      mat('wajan_hitam', (0.10, 0.10, 0.11), 0.4)))
malam_objs.append(cyl('minyak_wajan', (0.50, 0.18, 0.606), 0.112, 0.008,
                      mat('minyak_goreng', (0.85, 0.62, 0.15), 0.2)))
malam_objs.append(box('gagang_wajan', (0.50, -0.02, 0.60), (0.018, 0.09, 0.012), DARK, bevel=0.004))
for k in range(3):
    malam_objs += risoles('risoles_digoreng', (0.45 + k * 0.055, 0.15 + (k % 2) * 0.07, 0.622),
                          rotz=0.4 * k - 0.4)
# jam dinding jam 2 malam (dinding belakang, di atas jendela kanan)
malam_objs.append(cyl('jam_dinding_bingkai', (0.62, 1.775, 2.02), 0.17, 0.035, DARK,
                      rot=(math.radians(90), 0, 0)))
malam_objs.append(cyl('jam_dinding_muka', (0.62, 1.755, 2.02), 0.15, 0.012, WHITE,
                      rot=(math.radians(90), 0, 0)))
for k in range(12):
    a = math.pi * k / 6
    malam_objs.append(sphere('jam_titik', (0.62 + 0.125 * math.sin(a), 1.745, 2.02 + 0.125 * math.cos(a)),
                             (0.008, 0.005, 0.008), DARK, seg=8))
malam_objs.append(box('jarum_jam_pendek', (0.665, 1.742, 2.055), (0.010, 0.004, 0.055), DARK,
                      rot=(0, math.radians(-60), 0), bevel=0))   # menunjuk jam 2
malam_objs.append(box('jarum_jam_panjang', (0.62, 1.740, 2.085), (0.007, 0.004, 0.065), DARK, bevel=0))
lampu_malam = light('lampu_malam_pt', 'POINT', (0.05, -0.95, 1.75), 0, (1, 0.78, 0.50))

# ---------- HP chat di meja + amplop BON uang 100.000 ----------
hg = {"__name__": "hp_uang_claude"}; exec(compile(open(HP_SRC).read(), HP_SRC, "exec"), hg)
hp = hg["buat_hp"]("HP_Root", "chat", (240, 185, 50), lokasi=(0.42, -0.80, 0.56), akhiran="_EP3")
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
f30e = int(TL['lines'][29]['end'] * FPS)
for _f, _loc in ((1, (-0.22, -0.88, -0.60)), (f30 - 1, (-0.22, -0.88, -0.60)),
                 (f30, (-0.22, -0.88, 0.45)), (f30 + 62, (-0.22, -0.88, 0.45)),
                 (f30 + 80, (0.18, -1.02, 0.42)), (FRAMES, (0.18, -1.02, 0.42))):
    amplop.location = _loc; amplop.keyframe_insert('location', frame=_f)
for fc in all_fcurves(amplop.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'CONSTANT' if kp.co.x <= f30 else 'BEZIER'
hp_objs = [hp] + list(hp.children_recursive)

# ---------- karakter ----------
raka = make_character("raka", female=False)
sinta = make_character("sinta", female=True)
buhaji = make_character("buhaji", female=True)
IBU_WARNA = [((0.16, 0.55, 0.42), (0.55, 0.20, 0.55)),   # blus, kerudung/rok
             ((0.85, 0.55, 0.12), (0.70, 0.18, 0.30)),
             ((0.25, 0.40, 0.75), (0.90, 0.75, 0.85)),
             ((0.65, 0.25, 0.55), (0.15, 0.45, 0.60))]
ibu = [make_character(f"ibu{k+1}", female=True) for k in range(4)]
def recolor(mname, rgb):
    m = bpy.data.materials.get(mname)
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            if n.type == 'RGB': n.outputs[0].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
            if n.type == 'BSDF_PRINCIPLED': n.inputs["Base Color"].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
            if n.type == 'MIX' and len(n.inputs) > 6: n.inputs[6].default_value = g["lin"](tuple(int(c * 255) for c in rgb))
recolor("raka_kaos", (0.42, 0.24, 0.12)); recolor("raka_celana", (0.10, 0.10, 0.12))
recolor("sinta_blus", (0.72, 0.16, 0.42))  # kebaya magenta arisan
sanggul = ellipsoid("sanggul_sinta", Vector((0, 0.42, 2.28)), (0.30, 0.28, 0.26),
                    bpy.data.materials.get("sinta_rambut"), seg=20)
attach(sanggul, sinta["rig"], "head")
recolor("buhaji_blus", (0.45, 0.22, 0.55)); recolor("buhaji_celana", (0.42, 0.28, 0.16))
recolor("buhaji_rambut", (0.06, 0.42, 0.42)); recolor("buhaji_jepit", (0.06, 0.42, 0.42))
drape = ellipsoid("kerudung_drape", Vector((0, 0.42, 1.42)), (0.58, 0.30, 0.62), TEAL, seg=24)
attach(drape, buhaji["rig"], "head")
celemek = ellipsoid("celemek_buhaji", Vector((0, -0.25, 0.78)), (0.16, 0.04, 0.22), WHITE, seg=20)
attach(celemek, buhaji["rig"], "chest")
for s in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.018,
                                     location=(s * 0.20, -0.52, 1.86), rotation=(math.radians(90), 0, 0))
    gl = bpy.context.object; gl.name = 'kacamata_buhaji'; gl.data.materials.append(DARK)
    attach(gl, buhaji["rig"], "head")

def bake_attach(o, rig, bone):
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    o.select_set(False)
    for md in list(o.modifiers):
        if md.type == 'BEVEL': o.modifiers.remove(md)
    attach(o, rig, bone)
    return o
# celemek Raka (warteg + malam risoles; dialog apron bau bawang)
_apron = ellipsoid('celemek_raka', Vector((0, -0.27, 0.74)), (0.30, 0.055, 0.40),
                   mat('celemek_raka_m', (0.25, 0.45, 0.65), 0.85), seg=20)
attach(_apron, raka["rig"], "chest")
apron_raka = [_apron]
# kotak snack dibawa Raka + Sinta di gang (28-29), menempel dada, tangan memegang
kotak_bawa = []
for ch, lid in ((raka, PINK), (sinta, TEAL)):
    kotak_bawa.append(bake_attach(box('kotak_snack_bawa', (0, -0.52, 0.78), (0.30, 0.30, 0.11),
                                      CREAM, bevel=0), ch["rig"], "chest"))
    kotak_bawa.append(bake_attach(box('kotak_snack_bawa_tutup', (0, -0.52, 0.905), (0.31, 0.31, 0.025),
                                      lid, bevel=0), ch["rig"], "chest"))
    kotak_bawa.append(bake_attach(box('kotak_snack_bawa2', (0, -0.52, 1.02), (0.28, 0.28, 0.10),
                                      CREAM, bevel=0), ch["rig"], "chest"))
# figuran ibu-ibu: blus warna-warni, rok kerucut, kerudung/sanggul, tas
ibu_extra = []
for k, ch in enumerate(ibu):
    blus, aksen = IBU_WARNA[k]
    recolor(f"ibu{k+1}_blus", blus); recolor(f"ibu{k+1}_celana", aksen)
    if k % 2 == 0:  # kerudung
        recolor(f"ibu{k+1}_rambut", aksen); recolor(f"ibu{k+1}_jepit", aksen)
        d = ellipsoid(f"kerudung_ibu{k+1}", Vector((0, 0.42, 1.42)), (0.58, 0.30, 0.62),
                      mat(f'kerudung_ibu{k+1}_m', aksen, 0.85), seg=24)
        attach(d, ch["rig"], "head"); ibu_extra.append(d)
    else:           # sanggul
        sg = ellipsoid(f"sanggul_ibu{k+1}", Vector((0, 0.42, 2.28)), (0.30, 0.28, 0.26),
                       bpy.data.materials.get(f"ibu{k+1}_rambut"), seg=20)
        attach(sg, ch["rig"], "head"); ibu_extra.append(sg)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.42, radius2=0.24, depth=0.62,
                                    location=(0, 0, 0.55))
    rok = bpy.context.object; rok.name = f'rok_ibu{k+1}'
    rok.data.materials.append(mat(f'rok_ibu{k+1}_m', aksen, 0.9))
    bpy.ops.object.shade_smooth()
    ibu_extra.append(bake_attach(rok, ch["rig"], "hips"))
    if k in (0, 3):  # tas arisan di tangan
        ibu_extra.append(bake_attach(box(f'tas_ibu{k+1}', (0.62, -0.08, 0.55), (0.16, 0.07, 0.20),
                                         mat(f'tas_ibu{k+1}_m', (0.35, 0.18, 0.10), 0.7), bevel=0),
                                     ch["rig"], "hand.L"))

CHARS = {'raka': raka, 'sinta': sinta, 'buhaji': buhaji}
for ch in list(CHARS.values()) + ibu: ch["rig"].scale = (0.5, 0.5, 0.5)

POS = {
 'kulkas': {'sinta': (-0.10, -0.30), 'raka': (0.58, -0.30), 'buhaji': (WX - 1.05, 0.85)},
 'warteg': {'buhaji': (WX - 1.05, 0.85), 'raka': (WX - 0.28, -0.18), 'sinta': (WX + 0.58, -0.18)},
 'malam': {'raka': (0.05, 0.72), 'sinta': (-0.68, -0.55), 'buhaji': (WX - 1.05, 0.85)},
 'reveal': {'buhaji': (WX - 1.05, 0.85), 'raka': (WX - 0.28, -0.18), 'sinta': (WX + 0.58, -0.18)},
 'gang': {'raka': (GX - 0.55, -0.35), 'sinta': (GX + 0.35, -0.35), 'buhaji': (WX - 1.05, 0.85)},
 'amplop': {'raka': (-0.58, -0.30), 'sinta': (0.34, -0.30), 'buhaji': (WX - 1.05, 0.85)},
}
def loc_of(i):
    return ('kulkas' if i <= 9 else 'warteg' if i <= 14 else 'malam' if i <= 18
            else 'reveal' if i <= 27 else 'gang' if i <= 29 else 'amplop')
def yaw_to(a, b): return math.atan2(b[0] - a[0], -(b[1] - a[1]))
def key_obj(o, f, loc=None, rotz=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rotz is not None: o.rotation_euler = (0, 0, rotz); o.keyframe_insert('rotation_euler', frame=f)

face_light = light('lampu_wajah', 'AREA', (0, -2.6, 1.9), 26, (1, 0.86, 0.70), 1.6)
sun_kontrakan = light('matahari_kontrakan', 'AREA', (-1.2, -3.2, 3.2), 0, (1, 0.94, 0.82), 2.5,
                      target=(-0.2, 0.4, 0.6))
LAUGH_I = 27

# ---------- animasi per baris ----------
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    a = max(1, int(L['start'] * FPS)); b = int(L['end'] * FPS)
    speaker = 'raka' if sp == 'raka_narasi' else sp
    for name, ch in CHARS.items():
        p = POS[loc][name]
        target_name = speaker if name != speaker else ('sinta' if speaker == 'raka' else 'raka')
        if loc in ('warteg', 'reveal') and speaker != 'buhaji' and name == speaker and i in (11, 20, 25):
            target_name = 'buhaji'
        tp = POS[loc][target_name]
        yaw = max(-0.85, min(0.85, 0.45 * yaw_to(p, tp)))
        if loc == 'amplop': yaw = max(-0.7, min(0.7, 0.62 * yaw_to(p, (-0.05, -0.88))))
        if loc == 'malam' and name == 'raka': yaw = -0.28  # di belakang meja, menoleh Sinta
        key_obj(ch["rig"], a, loc=(p[0], p[1], 0), rotz=yaw)
        if a > 1: key_obj(ch["rig"], a - 1, loc=ch["rig"].location.copy(), rotz=ch["rig"].rotation_euler.z)
        head_yaw = 18 if tp[0] > p[0] else -18
        if loc == 'amplop': head_yaw = 10 if name == 'raka' else -10
        if loc == 'malam' and name == 'raka': head_yaw = -16
        key_bone(ch["rig"], "head", a, yaw=head_yaw,
                 pitch=10 if (loc == 'malam' and name == 'raka') else 0)
        key_bone(ch["rig"], "head", b, yaw=head_yaw + (6 if i % 2 else -6),
                 pitch=10 if (loc == 'malam' and name == 'raka') else 0)
        key_bone(ch["rig"], "chest", a, pitch=12 if (loc == 'malam' and name == 'raka') else 0)
        key_bone(ch["rig"], "chest", b, pitch=12 if (loc == 'malam' and name == 'raka') else 0)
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
        if loc == 'malam' and name == 'raka': continue        # gulung risoles
        if loc == 'gang' and name in ('raka', 'sinta'): continue  # bawa kotak
        if i in (1, 3, 5) and name == 'sinta': continue       # menunjuk kulkas
        if name == speaker and sp != 'raka_narasi':
            arms(ch, a + 4, "bicara"); arms(ch, max(a + 5, b - 6), "bicara"); arms(ch, min(b + 4, FRAMES), "diam")
        else:
            arms(ch, a + 4, "diam")
    if i in (1, 3, 5):  # Sinta menunjuk kulkas kosong, tangan lain di pinggang
        for f in (a + 4, b - 4):
            pose_arm(sinta["rig"], -1, Vector((-0.88, -0.28, 1.48)), Vector((-1, -0.15, 0.35)), f)
            pose_arm(sinta["rig"], 1, mx(Vector((0.52, -0.05, 0.82)), 1), mx(Vector((0.4, -0.1, -1)), 1), f)
    if loc == 'malam':  # Raka gulung risoles: dua tangan maju-mundur di meja
        for k, f in enumerate(range(a + 2, b - 2, 8)):
            dy = -0.62 if k % 2 == 0 else -0.44
            for s in (-1, 1):
                pose_arm(raka["rig"], s, mx(Vector((0.26, dy, 0.98)), s),
                         mx(Vector((0.15, -0.85, -0.45)), s), f)
    if loc == 'gang':  # bawa kotak snack: dua tangan memegang kotak di dada
        for name in ('raka', 'sinta'):
            for s in (-1, 1):
                for f in (a + 2, b - 2):
                    pose_arm(CHARS[name]["rig"], s, mx(Vector((0.34, -0.52, 0.92)), s),
                             mx(Vector((0.25, -0.55, -0.35)), s), f)
    if i == LAUGH_I:  # Sinta tertawa: dua tangan ke atas LUAR rambut, mulut lebar
        for f in range(a + 4, b, 10):
            for s in (-1, 1):
                pose_arm(sinta["rig"], s, mx(Vector((0.72, -0.48, 1.85)), s),
                         mx(Vector((0.35, -0.25, 1.0)), s), f)
        for k, f in enumerate(range(a + 2, b, 4)):
            key_shape(sinta["mouth"], "MulutBuka", f, 1.0 if k % 2 == 0 else 0.7)
            key_bone(sinta["rig"], "chest", f, pitch=-4 if k % 2 == 0 else 2)
            key_bone(sinta["rig"], "head", f, yaw=-10 + (8 if k % 2 == 0 else -8),
                     pitch=-6 if k % 2 == 0 else 3)
        arms(sinta, min(b + 6, FRAMES), "diam")
    # lampu wajah + world + matahari per lokasi
    cx = {'kulkas': 0.15, 'warteg': WX - 0.2, 'malam': -0.25,
          'reveal': WX - 0.2, 'gang': GX - 0.1, 'amplop': -0.1}[loc]
    face_light.location = (cx, -2.7, 1.9)
    face_light.rotation_euler = (Vector((cx, -0.15, 0.85)) - face_light.location).to_track_quat('-Z', 'Y').to_euler()
    face_light.keyframe_insert('location', frame=a); face_light.keyframe_insert('rotation_euler', frame=a)
    face_light.data.energy = 34 if loc in ('warteg', 'reveal') else 36 if loc == 'malam' else 30 if loc == 'gang' else 24
    face_light.data.keyframe_insert('energy', frame=a)
    siang = loc in ('kulkas', 'gang')
    bg.inputs["Color"].default_value = ((0.35, 0.55, 0.85, 1) if siang else
                                        (0.04, 0.06, 0.14, 1) if loc == 'malam' else (0.30, 0.24, 0.16, 1))
    bg.inputs["Color"].keyframe_insert('default_value', frame=a)
    bg.inputs["Strength"].default_value = 0.9 if siang else 0.5 if loc == 'malam' else 0.7
    bg.inputs["Strength"].keyframe_insert('default_value', frame=a)
    for lt, en in ((sun_gang, 500 if loc == 'gang' else 0),
                   (sun_kontrakan, 260 if loc == 'kulkas' else 0),
                   (lampu_malam, 32 if loc == 'malam' else 0),
                   (lampu_kulkas, 2.2 if loc == 'kulkas' else 0)):
        lt.data.energy = en; lt.data.keyframe_insert('energy', frame=a)
# teleport antar-set = CONSTANT (kecuali jalan gang baris 29)
f28a = int(TL['lines'][27]['start'] * FPS)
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
# baris 29: pasangan melangkah 0,35 m ke timur membawa kotak, ibu mendekat
for _nm in ('raka', 'sinta'):
    p = POS['gang'][_nm]
    key_obj(CHARS[_nm]["rig"], f29e, loc=(p[0] + 0.35, p[1], 0),
            rotz=CHARS[_nm]["rig"].rotation_euler.z)
# figuran ibu-ibu datang (28-29): berhadapan pasangan, tidak saling menembus
IBU_POS = [(GX - 1.22, -0.28), (GX + 1.18, -0.28), (GX - 1.58, 0.58), (GX + 1.56, 0.58)]
for k, ch in enumerate(ibu):
    p = IBU_POS[k]
    yaw = max(-0.9, min(0.9, 0.55 * yaw_to(p, (GX - 0.1, -0.35))))
    key_obj(ch["rig"], 1, loc=(p[0], p[1], 0), rotz=yaw)
    key_obj(ch["rig"], f28a, loc=(p[0], p[1], 0), rotz=yaw)
    dekat = (p[0] + (0.30 if p[0] < GX else -0.30), p[1] - 0.08)
    key_obj(ch["rig"], f29e, loc=(dekat[0], dekat[1], 0), rotz=yaw)
    key_obj(ch["rig"], FRAMES, loc=(dekat[0], dekat[1], 0), rotz=yaw)
    key_bone(ch["rig"], "head", f28a, yaw=14 if p[0] < GX else -14)
    arms(ch, f28a + 2, "diam")
    if k == 1:  # ibu2 melambai menyambut
        for f in range(f28a + 4, f29e, 12):
            pose_arm(ch["rig"], 1, mx(Vector((0.80, -0.55, 2.05)), 1),
                     mx(Vector((0.4, -0.2, 1.0)), 1), f)
            pose_arm(ch["rig"], -1, mx(Vector((0.50, -0.10, 0.70)), -1),
                     mx(Vector((0.35, -0.2, -1)), -1), f)
    for fc in all_fcurves(ch["rig"].animation_data.action):
        if fc.data_path in ('location', 'rotation_euler'):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR' if int(kp.co.x) == f29a or f28a <= kp.co.x < f29e else 'CONSTANT'
# kedip berkala
for ci, ch in enumerate(list(CHARS.values()) + ibu):
    for f in range(60 + ci * 41, FRAMES, 173):
        for df, v in ((-3, 0), (0, 1), (1, 1), (4, 0)):
            if 1 <= f + df <= FRAMES: key_shape(ch["eyes"], "Kedip", f + df, v)

# ---------- kamera hard cut per baris ----------
cam_data = bpy.data.cameras.new('cam_ep3'); cam_data.lens = 45
cam_data.sensor_fit = "VERTICAL"; cam_data.sensor_height = 32; cam_data.clip_end = 200
cam = bpy.data.objects.new('cam_ep3', cam_data); sc.collection.objects.link(cam); sc.camera = cam
def set_cam(loc, tgt, lens=45):
    cam.location = loc; cam_data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
SHOTCAM = {}
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    speaker = 'raka' if sp == 'raka_narasi' else sp
    p = POS[loc][speaker]
    if i == 1: cam_spec = ((-0.12, -4.05, 1.55), (-0.12, 0.20, 0.68), 40)       # kontrakan wide + kulkas terbuka
    elif i == 3: cam_spec = ((-0.74, -2.25, 1.12), (-0.66, 1.00, 0.56), 48)     # close kulkas es batu + kecap
    elif i == 5: cam_spec = ((-0.12, -3.1, 1.42), (-0.25, 0.30, 0.68), 42)      # Sinta + kulkas kosong
    elif i == 6: cam_spec = ((0.35, -3.6, 1.45), (0.05, 0.30, 0.66), 42)        # narasi arisan air putih
    elif loc == 'kulkas': cam_spec = ((p[0] + (0.55 if speaker == 'sinta' else -0.55), -3.05, 1.32),
                                      (p[0] - 0.18, 0.05, 0.80), 46)
    elif i == 10: cam_spec = ((WX - 0.25, -5.05, 1.55), (WX - 0.25, -0.20, 0.78), 40)  # warteg + tumpukan snack
    elif loc == 'warteg' and i % 2 == 0: cam_spec = ((WX - 0.2, -4.45, 1.45), (WX - 0.2, -0.15, 0.82), 42)
    elif i == 15: cam_spec = ((-0.18, -3.65, 1.52), (-0.12, 0.28, 0.70), 42)    # malam wide meja risoles + jam
    elif loc == 'malam': cam_spec = ((-0.48, -3.05, 1.40), (-0.18, 0.28, 0.72), 44)
    elif i == 19: cam_spec = ((WX - 0.15, -4.80, 1.55), (WX - 0.15, -0.20, 0.78), 40)  # reveal meja snack lengkap
    elif i == LAUGH_I: cam_spec = ((WX + 0.35, -3.55, 1.45), (WX + 0.42, -0.25, 0.85), 44)
    elif i == 28: cam_spec = ((GX - 0.10, -5.65, 1.70), (GX - 0.10, 0.0, 0.76), 34)    # gang ibu-ibu datang
    elif i == 29: cam_spec = ((GX + 0.10, -5.25, 1.62), (GX + 0.02, -0.05, 0.78), 36)  # bawa kotak mendekat
    elif i == 30: cam_spec = ((-0.05, -3.45, 1.45), (-0.10, -0.85, 0.52), 46)          # amplop BON + laci close
    else: cam_spec = ((p[0] + (0.55 if speaker == 'sinta' else -0.55), -3.15, 1.30),
                      (p[0], p[1] if speaker == 'buhaji' else -0.15, 0.88), 48)
    SHOTCAM[i] = cam_spec
    a = max(1, int(L['start'] * FPS) - 6) if i != 30 else int(L['start'] * FPS)
    set_cam(*cam_spec)
    cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
    cam_data.keyframe_insert('lens', frame=a)
set_cam(*SHOTCAM[30]); cam.keyframe_insert('location', frame=FRAMES); cam.keyframe_insert('rotation_euler', frame=FRAMES)
for fc in all_fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ---------- render setup ----------
ENGINE = os.environ.get('EP3_ENGINE', 'EEVEE').upper()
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
print(f'EP3 frames={FRAMES} total={TOTAL}s mode={MODE} engine={ENGINE} objek={len(bpy.data.objects)}', flush=True)

def set_visibility(loc, i=0):
    kontrakan = loc in ('kulkas', 'malam', 'amplop')
    for o in kcoll.objects: o.hide_render = not kontrakan
    for o in wcoll.objects: o.hide_render = loc not in ('warteg', 'reveal')
    for o in gang_objs: o.hide_render = loc != 'gang'
    for o in kulkas_terbuka: o.hide_render = loc != 'kulkas'
    for o in kulkas_paten: o.hide_render = (not kontrakan) or loc == 'kulkas'
    langit_siang.hide_render = loc != 'kulkas'
    for o in bulan_paten: o.hide_render = loc == 'kulkas' or not kontrakan
    for o in meja_amplop + hp_objs: o.hide_render = loc != 'amplop'
    for o in snack_stacks: o.hide_render = loc != 'warteg'
    for o in reveal_meja: o.hide_render = loc != 'reveal'
    for o in malam_objs: o.hide_render = loc != 'malam'
    for o in apron_raka: o.hide_render = loc not in ('warteg', 'malam')
    for o in kotak_bawa: o.hide_render = loc != 'gang'
    buhaji_tampil = loc in ('warteg', 'reveal')
    for o in [buhaji["rig"]] + list(buhaji["rig"].children_recursive):
        o.hide_render = not buhaji_tampil
    for ch in ibu:
        for o in [ch["rig"]] + list(ch["rig"].children_recursive):
            o.hide_render = loc != 'gang'
    for o in ibu_extra: o.hide_render = loc != 'gang'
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
        probe = {nm: round(ch["mouth"][0].data.shape_keys.key_blocks["MulutBuka"].value, 2)
                  for nm, ch in CHARS.items()}
        print(f"PROBE shot{L['i']:02d} {loc_of(L['i'])} sp={L['sp']} mulut={probe}", flush=True)
        set_visibility(loc_of(L['i']), L['i'])
        times.append(render_still(f"{OUT}/stills/shot-{L['i']:02d}.png", f))
    f15 = int(TL['lines'][14]['start'] * FPS)
    seq = [('seq-kulkas-a', int(TL['lines'][2]['start'] * FPS) + 14, 'kulkas'),
           ('seq-kulkas-b', int(TL['lines'][4]['start'] * FPS) + 14, 'kulkas'),
           ('seq-risoles-a', f15 + 30, 'malam'), ('seq-risoles-b', f15 + 46, 'malam'),
           ('seq-tawa-a', int(TL['lines'][26]['start'] * FPS) + 14, 'reveal'),
           ('seq-tawa-b', int(TL['lines'][26]['start'] * FPS) + 24, 'reveal'),
           ('seq-ibu-a', f28a + 24, 'gang'), ('seq-ibu-b', f29a + 36, 'gang'),
           ('seq-amplop-a', f30 + 34, 'amplop'), ('seq-amplop-b', f30 + 72, 'amplop')]
    for nm, f, _loc in ([] if (_only and not os.environ.get('EP3_SEQ')) else seq):
        set_visibility(_loc, 28 if 'ibu' in nm else 0)
        render_still(f"{OUT}/qa-seq/{nm}.png", min(f, FRAMES))
    print(f"EP3 STILLS DONE rata2={sum(times)/len(times):.1f}s/frame min={min(times):.1f} max={max(times):.1f}", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep3.blend")
elif MODE == 'anim':
    s, e, outdir = int(ARGS[1]), int(ARGS[2]), ARGS[3]
    samples = int(ARGS[4]) if len(ARGS) > 4 else 8
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    os.makedirs(outdir, exist_ok=True)
    _locs = {(loc_of(L['i']), L['i']) for L in TL['lines']
             if int(L['end'] * FPS) >= s and int(L['start'] * FPS) <= e}
    print('EP3 chunk lokasi', _locs, flush=True)
    sc.render.image_settings.file_format = 'PNG'
    for f in range(s, e + 1):
        _act = [L for L in TL['lines'] if int(L['start'] * FPS) - 6 <= f <= int(L['end'] * FPS) + 6]
        if _act: set_visibility(loc_of(_act[-1]['i']), _act[-1]['i'])
        render_still(os.path.join(outdir, f"f{f:05d}.png"), f)
    print(f'EP3 ANIM DONE {s}-{e}', flush=True)
elif MODE == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep3.blend"); print('EP3 SAVED', flush=True)
