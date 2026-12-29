# Sultan Menyamar Ep2 "Kartu Hitam di Dompet Qennan" (45 shot)
# Adaptasi pola episode1/build-ep1-sultan.py (terbukti, fix skala/cut
# 27 Des dipertahankan: nilai lama di frame a-1, baru di a, CONSTANT).
# Qennan kaos hijau teks putih Qennan menyatu kain (cetak_teks_kain
# kode kain Claude), Sinta kuning, Bu Haji kerudung teal + celemek
# kain, pedagang pasar, kasir ruko, 2 figuran ibu.
# Lokasi/objek PATEN Claude saja (dunia/claude/): gang_kontrakan +
# rumah petak (1-8, 40-45), jalan_raya_ruko (9 Motor Beat di jalan
# hitam lajur kiri ke +Y; 17-26 ruko + rak dagangan paten),
# pasar_tradisional_chibi (10-16), set_interior_chibi warteg
# (27-39). Dompet kulit paten entri 17 (terbuka, kartu hitam di slot
# + uang), kartu hitam member paten entri 16 (reveal 27-36), karung
# paten karung_beras_tepung label CABAI (parameter paten, bukan
# karung baru), HP panggilan paten hp_dan_uang (teks layar dipatch
# "Ibu Kos" -> "Kantor Pusat", sama seperti rename WARTEG BAHARI ->
# WARTEG BU HAJI di Ep1; bentuk tidak diubah), Motor Beat realistis
# disepakati (episode2/motor_beat_realistis.py, skala 0,68, roda
# berputar pada poros). TIDAK ada objek/bentuk baru buatan sendiri;
# helper hanya lampu/kamera. Teh gratis shot 37 tanpa prop (tidak
# ada paten teh; jangan buat sendiri) — Bu Haji gestur bicara.
# Pemetaan: 1-8 gang (Sinta menemukan dompet terbuka+kartu), 9 naik
# Motor Beat boncengan ke pasar, 10-16 pasar (pedagang + karung
# cabai jatuh), 17-26 ruko (kasir + rak), 27-36 warteg reveal kartu
# (narator 27 menutup transisi ruko->warteg), 37-39 warteg Bu Haji
# teh gratis, 40-45 gang (narator 40 menutup transisi, HP Kantor
# Pusat). Dialog saling berhadapan/melihat (hukum 10), mulut
# pembicara bergerak, narator + pendengar mulut rapat.
# Mode: stills | anim START END OUTDIR [SAMPLES] | frames f1,f2 OUT [S] | save
# Env: EP2_OUT, EP2_SAMPLES, EP2_ENGINE, EP2_ONLY, EP2_SCALE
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
PASAR_SRC = cari('pasar_tradisional_chibi.py', HERE, DUNIA_CLAUDE)
JALAN_SRC = cari('jalan_raya_ruko.py', HERE, DUNIA_CLAUDE)
INT_SRC = cari('set_interior_chibi.py', HERE, DUNIA_CLAUDE)
GANG_SRC = cari('gang_kontrakan.py', HERE, DUNIA_CLAUDE)
HP_SRC = cari('hp_dan_uang_chibi.py', HERE, DUNIA_CLAUDE)
KAIN_SRC = cari('warung_bon_semua_kain.py', HERE, DUNIA_CLAUDE)
KARUNG_SRC = cari('karung_beras_tepung_warteg_chibi.py', HERE, DUNIA_CLAUDE)
KARTU_SRC = cari('kartu_hitam_member_warteg_chibi.py', HERE, DUNIA_CLAUDE)
DOMPET_SRC = cari('dompet_kulit_chibi.py', HERE, DUNIA_CLAUDE)
MOTOR_SRC = cari('motor_beat_realistis.py', HERE,
                 os.path.join(HERE, '..', '..', 'episode2'))
# timeline final VO bila ada, fallback estimasi sementara (sebelum VO)
try:
    TL = json.load(open(cari('timeline.json', HERE)))
except FileNotFoundError:
    TL = json.load(open(cari('timeline-sementara.json', HERE)))
    print('TIMELINE sementara (belum VO)', flush=True)
FPS = 24; TOTAL = TL['total']; FRAMES = math.ceil(TOTAL * FPS)
OUT = os.environ.get('EP2_OUT') or os.path.expanduser('~/ep2-sultan-out')
os.makedirs(OUT + '/stills', exist_ok=True)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stills']
MODE = ARGS[0] if ARGS else 'stills'
JX, PX, WX = 60.0, 130.0, 200.0  # offset jalan-ruko/pasar/warteg; gang di origin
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
# ---------- Motor Beat realistis disepakati (skala 0,68) ----------
MS = 0.68
mcode = open(MOTOR_SRC).read()
mcode = mcode.replace('bpy.ops.wm.read_factory_settings(use_empty=True)', '')
mcode = '\n'.join(l for l in mcode.splitlines()
                  if not l.startswith(('A=sys.argv', 'SAMPLES=int', 'OUT=A')))
mcode = mcode.split('# ---------- studio ----------')[0]
_sebelum = set(bpy.data.objects)
mog = {"__name__": "motor_beat"}; exec(compile(mcode, MOTOR_SRC, "exec"), mog)
motor_objs = [o for o in bpy.data.objects if o not in _sebelum]
motor = bpy.data.objects.new("MotorBeat_Root", None); sc.collection.objects.link(motor)
motor.empty_display_type = 'ARROWS'; motor.scale = (MS, MS, MS)
# depan motor +X lokal; putar +90 agar depan +Y searah lajur kiri jalan hitam
motor.rotation_euler = (0, 0, math.pi / 2)
MOTOR_X, MOTOR_Y0, MOTOR_JARAK = JX - 2.0, -7.0, 3.5
motor.location = (MOTOR_X, MOTOR_Y0, 0)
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
motor_all = [motor] + motor_objs + list(pivots.values())
tahap("motor")

# ---------- prop paten: dompet + kartu + karung cabai + HP ----------
dg = {"__name__": "claude_dompet"}; exec(compile(open(DOMPET_SRC).read(), DOMPET_SRC, "exec"), dg)
dompet = dg["buat_dompet_kulit"](lokasi=(0.32, 3.58, 0.66), rotasi=(math.radians(-28), 0, 0),
                                 skala=1.75, buka=1.0)  # fix 28 Des: 2,2 = kotak hitam raksasa
dompet_objs = [dompet] + list(dompet.children_recursive)
if os.environ.get('EP2_ENGINE', 'EEVEE').upper() == 'CYCLES':
    # outline inverted-hull dompet paten dirancang Eevee (backface
    # culling); di Cycles cangkang hitam menutup seluruh dompet
    # (terbukti still Cycles shot01-27 hitam pekat, Eevee cokelat).
    # Khusus Cycles: material outline jadi transparan penuh (outline
    # dompet hilang di still Cycles saja; bentuk/warna kulit utuh,
    # render final Eevee tidak berubah).
    for _m in bpy.data.materials:
        if 'outline_hull' in _m.name and _m.use_nodes:
            _nt = _m.node_tree; _nt.nodes.clear()
            _out = _nt.nodes.new("ShaderNodeOutputMaterial")
            _tr = _nt.nodes.new("ShaderNodeBsdfTransparent")
            _nt.links.new(_tr.outputs[0], _out.inputs["Surface"])
# Blender 5.3: delaunay_2d_cdt mengembalikan asal kosong untuk segitiga
# di luar semua bentuk (di 4.5 tidak) -> lewati segitiga itu; bentuk
# paten tidak berubah, hanya guard kompatibilitas di salinan memori.
_kcode = open(KARTU_SRC).read()
_lama = "        mi = mats.index(bentuk[max(src)][1])"
assert _lama in _kcode
_kcode = _kcode.replace(_lama, "        if not src: continue\n" + _lama)
kag = {"__name__": "claude_kartu"}; exec(compile(_kcode, KARTU_SRC, "exec"), kag)
# muka kartu +Z lokal; rotasi X 82 -> muka menghadap kamera (-Y), tegak
kartu = kag["buat_kartu_hitam_member"](lokasi=(WX + 0.16, -0.40, 0.65),
                                       rotasi=(math.radians(82), 0, 0), skala=3.2)  # fix 28 Des v2: 3,6 menutup mulut; 3,2 di timur kepala (audit kepala x kartu)
kartu_objs = [kartu] + list(kartu.children_recursive)

krg = {"__name__": "claude_karung"}
exec(compile(open(KARUNG_SRC).read(), KARUNG_SRC, "exec"), krg)
karung = krg["buat_karung_beras"](25, "putih", "CABAI", "tegak",
                                  (PX + 0.40, -9.92, 0.0), 4, skala=1.0,
                                  warna_label="merah")
karung.name = 'karung_cabai'
karung_objs = [karung] + list(karung.children_recursive)

hpcode = open(HP_SRC).read().replace('"Ibu Kos"', '"Kantor Pusat"')
hg = {"__name__": "hp_uang_claude"}; exec(compile(hpcode, HP_SRC, "exec"), hg)
hp = hg["buat_hp"]("HP_Root", "panggilan", (30, 150, 140),
                   lokasi=(-0.04, 3.50, 0.74), akhiran="_EP2S")
hp.rotation_euler = (math.radians(78), 0, math.radians(-8)); hp.scale = (2.2, 2.2, 2.2)
hp_objs = [hp] + list(hp.children_recursive)
# fix 28 Des v2: varian layar HP lain (chat/token/foto) disembunyikan
# set_varian('panggilan') di buat_hp; set_visibility TIDAK boleh
# menimpa hide_render awal prop (layar bertumpuk, 'Kantor Pusat'
# tertutup). Simpan base-hide semua prop, gabungkan di set_visibility.
_BASE_HIDE = {id(o): o.hide_render
              for o in dompet_objs + kartu_objs + karung_objs + hp_objs}
tahap("props")

# ---------- karakter ----------
qennan = make_character("qennan", female=False)
sinta = make_character("sinta", female=True)
buhaji = make_character("buhaji", female=True)
pedagang = make_character("pedagang", female=False)
kasir = make_character("kasir", female=True)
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
recolor("buhaji_blus", (0.45, 0.22, 0.55)); recolor("buhaji_celana", (0.42, 0.28, 0.16))
recolor("buhaji_rambut", (0.06, 0.42, 0.42)); recolor("buhaji_jepit", (0.06, 0.42, 0.42))
TEAL = cmaterial('teal_kerudung', (15, 107, 107), 0.85)
drape = ellipsoid("kerudung_drape", Vector((0, 0.42, 1.42)), (0.58, 0.30, 0.62), TEAL, seg=24)
attach(drape, buhaji["rig"], "head")
celemek_buhaji = pasang_celemek_kain(buhaji, "celemek_buhaji", "#F5F0E6", "#E3D7BE")
DARK = cmaterial('gelap_kacamata', (13, 10, 10), 0.5)
for s in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.018,
                                     location=(s * 0.20, -0.52, 1.86), rotation=(math.radians(90), 0, 0))
    gl = bpy.context.object; gl.name = 'kacamata_buhaji'; gl.data.materials.append(DARK)
    attach(gl, buhaji["rig"], "head")
recolor("pedagang_kaos", (0.55, 0.36, 0.16)); recolor("pedagang_celana", (0.25, 0.22, 0.18))
recolor("kasir_blus", (0.92, 0.45, 0.62)); recolor("kasir_celana", (0.20, 0.24, 0.38))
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
    ibu_extra.append((d, {'gang', 'pasar'} if k == 0 else {'warteg'}))
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.42, radius2=0.24, depth=0.62,
                                    location=(0, 0, 0.55))
    rok = bpy.context.object; rok.name = f'rok_ibu{k+1}'
    rok.data.materials.append(cmaterial(f'rok_ibu{k+1}_m', tuple(int(c * 255) for c in aksen), 0.9))
    bpy.ops.object.shade_smooth()
    ibu_extra.append((bake_attach(rok, ch["rig"], "hips"),
                      {'gang', 'pasar'} if k == 0 else {'warteg'}))

tahap("karakter")
CHARS = {'qennan': qennan, 'sinta': sinta, 'buhaji': buhaji,
         'pedagang': pedagang, 'kasir': kasir,
         'ibu1': ibu[0], 'ibu2': ibu[1]}
for ch in CHARS.values(): ch["rig"].scale = (0.5, 0.5, 0.5)

# ---------- PASAR paten Claude (offset PX) ----------
pcode = open(PASAR_SRC).read()
pcode = pcode.replace("bpy.ops.wm.read_factory_settings(use_empty=True)", "")
_i0 = pcode.index("argv = sys.argv"); _i1 = pcode.index("random.seed(12)")
pcode = pcode[:_i0] + ("class _A: mode='pagi'; kamera='CAM_DIALOG'; render=None; "
                       "animasi=None; blend=None; cek=False; dummy=False; sample=6\nARG=_A()\n") + pcode[_i1:]
pcode = pcode.split("# ================================================================ MAIN")[0]
_sebelum = set(bpy.data.objects)
pg = {"__name__": "claude_pasar"}; exec(compile(pcode, PASAR_SRC, "exec"), pg)
pg["bangun"]()
pasar_objs = objek_baru(_sebelum)
for o in list(pasar_objs):
    if (o.name.startswith(("rumah_", "pohon_")) and not o.name.startswith("pohon_dekat")
            and (abs(o.location.x) > 13 or o.location.y > 15)):
        bpy.data.objects.remove(o, do_unlink=True); pasar_objs.remove(o)
pasar_objs = geser(pasar_objs, PX)
for o in pasar_objs:  # trotoar paten = permukaan tanah (atas z=0);
    if o.name == "trotoar": o.name = "trotoar_lantai"  # audit kenal "lantai"
print(f"PASAR objek={len(pasar_objs)}", flush=True); tahap("pasar")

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

# ---------- JALAN RAYA + RUKO paten Claude (offset JX) ----------
# main() jalan menghapus objek scene -> panggil fungsi bangunnya saja
# (jalan/ruko/tiang/lampu/pohon/halte/rak/gerobak paten), tanpa
# kendaraan paten jalan (Beat kita yang jalan) dan tanpa dummy.
jg = {"__name__": "claude_jalan"}
exec(compile(open(JALAN_SRC).read(), JALAN_SRC, "exec"), jg)
_sebelum = set(bpy.data.objects)
jg["jalan"](); jg["ruko"](); jg["tiang_kabel"](); jg["lampu_jalan"]()
jg["pohon"](); jg["halte"](); jg["rak_warung"](); jg["gerobak"]()
jalan_objs = objek_baru(_sebelum)
# ruko/pohon/tiang jauh di luar kawasan shot dibuang demi kecepatan
# still (bukan objek baru; kawasan shot y -10..14 tetap utuh)
for o in list(jalan_objs):
    if o.name.startswith(("Ruko_", "Papan_", "Pohon_", "Tiang_", "Lampu_Jalan_", "Cahaya_")):
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.bound_box else []
        cy = sum(p.y for p in pts) / len(pts) if pts else o.location.y
        if cy < -14 or cy > 18:
            bpy.data.objects.remove(o, do_unlink=True); jalan_objs.remove(o)
jalan_objs = geser(jalan_objs, JX)
for o in jalan_objs:  # trotoar paten = permukaan tanah (atas z=0,14)
    if o.name.startswith("Trotoar_"): o.name += "_lantai"
print(f"JALAN objek={len(jalan_objs)}", flush=True); tahap("jalan")

# ---------- WARTEG interior paten Claude (offset WX) ----------
ig = {"__name__": "claude_interior"}; exec(compile(open(INT_SRC).read(), INT_SRC, "exec"), ig)
wcoll, wcams = ig["build_set"]("warteg", clear=False, dummy=False, prefix="W_")
warteg_objs = geser(list(wcoll.objects), WX)
for o in warteg_objs:
    if o.type == 'FONT' and 'BAHARI' in o.data.body:
        o.data.body = o.data.body.replace('WARTEG BAHARI', 'WARTEG BU HAJI')
sc.world = world  # build_set mengganti world; kembalikan langit siang kita
tahap("warteg")

# posisi per lokasi: nama -> (x, y, z, duduk?)
POS = {
 'gang': {'qennan': (-0.44, 4.0, 0, False), 'sinta': (0.44, 4.0, 0, False),
          'ibu1': (0.0, 7.60, 0, False)},  # v3: tengah gang belakang, badan+wajah utuh (trial gang-ibuF audit 0)
 # motor: qennan jok depan condong ke stang, sinta bonceng tengah
 # jok belakang condong ke belakang (kepala tidak saling tembus;
 # kaki chibi 0,235 m tidak sampai lantai kaki jok 0,525->0,197,
 # jadi kaki mengangkang di atas lantai kaki/sisi bodi, tanpa tembus)
 'motor': {'qennan': (MOTOR_X, MOTOR_Y0 - 0.02, 0.345, True),  # v4: pantat di jok (trial motor-v4g audit bersih <=6mm)
           # v2 trial B persis (z 0,40/x-0,07 dicoba: kaki kanan tembus
           # jok 51mm, ditolak audit; wajah bebas via head yaw -20)
           'sinta': (MOTOR_X, MOTOR_Y0 - 0.48, 0.385, True)},  # v4: duduk jok belakang, paha ke depan
 'pasar': {'sinta': (PX - 0.62, -9.55, 0, False), 'qennan': (PX + 0.10, -9.55, 0, False),
           'pedagang': (PX + 0.78, -9.30, 0, False), 'ibu1': (PX - 0.28, -8.50, 0, False)},  # v3: wajah di celah Sinta-Qennan (trial pasar-ibuH audit 0)
 # ruko: trotoar z=0,14, rak paten x=JX+6,12..6,48 y=8,45..10,15 di
 # belakang kasir; kamera dari jalan (-X) melihat rak+ruko
 'ruko': {'kasir': (JX + 5.35, 8.75, 0.14, False), 'qennan': (JX + 4.60, 8.20, 0.14, False),
          'sinta': (JX + 4.60, 9.35, 0.14, False)},
 # v2: Bu Haji depan-kiri bebas bangku (x WX-1,12..-0,90 y -0,52..0,68)
 # + meja (x WX-1,68..-1,20), tidak lagi tertutup Qennan; ibu2 geser
 # timur agar tidak jadi blob di belakang Sinta
 'warteg': {'buhaji': (WX - 0.70, -0.80, 0, False), 'qennan': (WX - 0.28, -0.20, 0, False),
            'sinta': (WX + 0.60, -0.20, 0, False), 'ibu2': (WX - 0.79, 0.18, 0.05, True)},  # v5: ibu2 duduk tepi timur bangku (trial blend 29 Des audit tembus=0 shot28+37; S3 WX-0,92/z0,14 ternyata masih tembus 22mm di build penuh)
}
BASE_YAW = {'gang': 0.0, 'pasar': 0.0, 'warteg': 0.0,
            'ruko': -math.pi / 2, 'motor': math.pi}  # hadap kamera/jalan arah gerak
def loc_of(i):
    return ('gang' if i <= 8 else 'motor' if i == 9 else 'pasar' if i <= 16
            else 'ruko' if i <= 26 else 'warteg' if i <= 39 else 'gang')
def yaw_to(a, b): return math.atan2(b[0] - a[0], -(b[1] - a[1]))
def wrap(a):
    while a > math.pi: a -= 2 * math.pi
    while a < -math.pi: a += 2 * math.pi
    return a
def key_obj(o, f, loc=None, rotz=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rotz is not None: o.rotation_euler = (0, 0, rotz); o.keyframe_insert('rotation_euler', frame=f)
MOTOR_POSE = {  # chest pitch, head pitch, thigh aim, shin aim, head yaw
 # v2 = trial B probe-audit (audit hanya sentuh tipis <=8mm grip/spion)
 # + paha lebih mendatar agar duduk terbaca (lutut menekuk, bukan berdiri)
 'qennan': (32, -16, (0.45, -1, -0.30), (0.25, 0.35, -1), -10),  # v4: paha mendatar ke depan, betis turun sisi bodi
 'sinta': (-4, 4, (0.50, -1, -0.35), (0.30, 0.55, -1), -20),  # v4: idem bonceng
}
_LEG_CACHE = {}
def key_legs(ch, f, duduk, nama=None, loc=None):
    # pose kaki duduk/berdiri identik tiap shot (pinggul selalu
    # default): aim sekali per karakter+pose, lalu pakai quaternion
    # tersimpan. Aim berulang memaksa update depsgraph atas ribuan
    # objek set dan membuat build lokal belasan menit.
    kunci = (ch["rig"].name, duduk, loc if loc == 'motor' else '')
    if kunci in _LEG_CACHE:
        for bone, q in _LEG_CACHE[kunci]:
            pb = ch["rig"].pose.bones[bone]
            pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = q
            pb.keyframe_insert("rotation_quaternion", frame=f)
        return
    hasil = []
    for s, n in ((1, ".L"), (-1, ".R")):
        if duduk and loc == 'motor':
            _th, _sh = MOTOR_POSE[nama][2], MOTOR_POSE[nama][3]
            aim(ch["rig"], "thigh" + n, Vector((s * _th[0], _th[1], _th[2])))
            aim(ch["rig"], "shin" + n, Vector((s * _sh[0], _sh[1], _sh[2])))
            aim(ch["rig"], "foot" + n, Vector((0, -1, -0.10)))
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
POINT = {2, 4, 14, 16, 25, 29, 41}   # Sinta menunjuk/menuduh
BOW = {'pedagang': {13}, 'kasir': {18}}  # bow 16 di bawah  # membungkuk terima kasih/sapa
LAWAN = {  # siapa yang dilihat pembicara (hukum 10)
 'gang': {'sinta': 'qennan', 'qennan': 'sinta'},
 'motor': {'sinta': 'qennan', 'qennan': 'sinta'},
 'pasar': {'sinta': 'qennan', 'qennan': 'sinta', 'pedagang': 'qennan'},
 'ruko': {'sinta': 'qennan', 'qennan': 'sinta', 'kasir': 'qennan'},
 'warteg': {'sinta': 'qennan', 'qennan': 'sinta', 'buhaji': 'qennan'},
}

# ---------- animasi per baris ----------
_L9 = TL['lines'][8]
A9, B9 = int(_L9['start'] * FPS), int(_L9['end'] * FPS)
def dy_motor(f):
    return MOTOR_JARAK * (f - A9) / max(1, B9 - A9)
# FIX SKALA/CUT Ep1: nilai LAMA ditahan di frame a-1, nilai BARU di a;
# _prev_* menyimpan keadaan terakhir tiap objek.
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
        if loc == 'motor':
            yaw = base  # menghadap arah jalan (+Y), kepala menoleh sedikit
            head_yaw = MOTOR_POSE[name][4]
        elif name == 'buhaji':
            yaw = 0.35  # v2: 3/4 ke kamera, kepala menoleh ke Qennan
            head_yaw = 30
        elif i == 12 and name == 'qennan':
            yaw = 0.0  # v2: badan menghadap kamera mengangkat karung,
            head_yaw = 28  # kepala menoleh ke pedagang yang diajak bicara
        else:
            yaw = base + max(-0.85, min(0.85, 0.45 * rel))
            head_yaw = 24 if rel > 0 else -24
        _dy = dy_motor(a) if loc == 'motor' else 0.0
        _loc_baru = (p[0], p[1] + _dy, p[2])
        if name in _prev_rig and a > 1:
            _ploc, _protz, _psk, _plocname = _prev_rig[name]
            key_obj(ch["rig"], a - 1, loc=_ploc, rotz=_protz)
            ch["rig"].scale = (_psk, _psk, _psk)
            ch["rig"].keyframe_insert('scale', frame=a - 1)
        key_obj(ch["rig"], a, loc=_loc_baru, rotz=yaw)
        ch["rig"].scale = (0.5, 0.5, 0.5)
        ch["rig"].keyframe_insert('scale', frame=a)
        _loc_akhir = _loc_baru
        if loc == 'motor':
            _loc_akhir = (p[0], p[1] + dy_motor(b), p[2])
            key_obj(ch["rig"], b, loc=_loc_akhir, rotz=yaw)
        _prev_rig[name] = (_loc_akhir, yaw, 0.5, loc)
        bow = (MOTOR_POSE[name][0] if loc == 'motor'
               else 16 if i in BOW.get(name, ()) else 0)
        head_pitch = MOTOR_POSE[name][1] if loc == 'motor' else bow * 0.5
        key_bone(ch["rig"], "chest", a, pitch=bow)
        key_bone(ch["rig"], "chest", b, pitch=bow)
        key_bone(ch["rig"], "head", a, yaw=head_yaw, pitch=head_pitch)
        key_bone(ch["rig"], "head", b, yaw=head_yaw + (6 if i % 2 else -6), pitch=head_pitch)
        key_bone(ch["rig"], "hips", a)
        key_legs(ch, a, p[3], name, loc)
    # mulut: pembicara bergerak, pendengar + narasi RAPAT
    for name, ch in CHARS.items():
        key_shape(ch["mouth"], "MulutBuka", a, 0.0)
        if name == speaker:
            talk(ch, a + 2, b - 2)
        key_shape(ch["mouth"], "MulutBuka", min(b + 2, FRAMES), 0.0)
    _BOW_NOW.clear(); _BOW_NOW.update(
        {nm: (MOTOR_POSE[nm][0] if loc == 'motor'
              else 16 if i in BOW.get(nm, ()) else 0) for nm in POS[loc]})
    # lengan
    for name, p in POS[loc].items():
        ch = CHARS[name]
        if loc == 'motor' and name == 'qennan':       # tangan di grip Beat
            for s in (-1, 1):
                for f in (a + 2, b - 2):
                    pose_arm_c(ch, name, s, mx(Vector((0.40, -0.56, 0.75)), s),  # v4: tangan di grip, badan turun duduk
                             mx(Vector((0.25, -0.55, -0.65)), s), f)
        elif loc == 'motor' and name == 'sinta':      # pegang sisi jok
            for s in (-1, 1):
                for f in (a + 2, b - 2):
                    pose_arm_c(ch, name, s, mx(Vector((0.48, 0.25, 0.63)), s),  # v4: pegang sisi jok belakang
                             mx(Vector((0.30, 0.10, -1)), s), f)
        elif loc == 'gang' and i <= 8 and name == 'sinta':
            # memegang dompet terbuka dua tangan; shot tuduh satu menunjuk
            if i in POINT:
                for f in (a + 3, b - 3):
                    pose_arm_c(ch, name, 1, Vector((0.55, -0.62, 1.18)), Vector((0.3, -1, 0.1)), f)
                    pose_arm_c(ch, name, -1, Vector((-0.30, -0.52, 0.98)), Vector((-0.2, -0.7, 0.4)), f)
            else:
                for s in (-1, 1):
                    for f in (a + 2, b - 2):
                        pose_arm_c(ch, name, s, mx(Vector((0.28, -0.50, 0.96)), s),
                                 mx(Vector((0.2, -0.7, 0.4)), s), f)
        elif loc == 'warteg' and 27 <= i <= 36 and name == 'qennan':
            # kartu hitam di tangan kanan terangkat, dompet di kiri
            for f in (a + 2, b - 2):
                pose_arm_c(ch, name, 1, Vector((0.34, -0.52, 1.10)), Vector((0.2, -0.7, 0.5)), f)
                pose_arm_c(ch, name, -1, Vector((-0.34, -0.50, 0.92)), Vector((-0.2, -0.7, 0.4)), f)
        elif i == 12 and name == 'qennan':            # mengangkat karung cabai
            # v2: dua tangan menyentuh sisi karung (x karung +-0,19,
            # tangan di +-0,23), karung rendah di depan, wajah bebas
            for s in (-1, 1):
                for f in (a + 2, b - 2):
                    pose_arm_c(ch, name, s, mx(Vector((0.46, -0.66, 0.90)), s),
                             mx(Vector((0.25, -0.55, -0.35)), s), f)
        elif i == 10 and name == 'pedagang':          # minta tolong, tangan naik
            for s in (-1, 1):
                for f in (a + 3, b - 3):
                    pose_arm_c(ch, name, s, mx(Vector((0.62, -0.45, 1.45)), s),
                             mx(Vector((0.4, -0.3, 1.0)), s), f)
        elif loc == 'gang' and i >= 40 and name == 'qennan':  # memegang HP
            for f in (a + 2, b - 2):
                pose_arm_c(ch, name, 1, Vector((0.34, -0.52, 1.06)), Vector((0.2, -0.7, 0.5)), f)
                pose_arm_c(ch, name, -1, mx(Vector((0.50, -0.10, 0.70)), -1),
                         mx(Vector((0.35, -0.2, -1)), -1), f)
        elif i in POINT and name == 'sinta':          # menunjuk menuduh
            for f in (a + 3, b - 3):
                pose_arm_c(ch, name, 1, Vector((0.55, -0.62, 1.18)), Vector((0.3, -1, 0.1)), f)
                pose_arm_c(ch, name, -1, mx(Vector((0.52, -0.05, 0.82)), -1),
                         mx(Vector((0.4, -0.1, -1)), -1), f)
        elif name == speaker:
            arms_c(ch, name, a + 4, "bicara"); arms_c(ch, name, max(a + 5, b - 6), "bicara")
            arms_c(ch, name, min(b + 4, FRAMES), "diam")
        else:
            arms_c(ch, name, a + 4, "diam")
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
    # prop per shot (posisi kunci, pola lama-di-a-1)
    if loc == 'gang' and i <= 8:
        key_prop('dompet', dompet, a, (0.32, 3.58, 0.66),
                 (math.radians(-28), 0, 0))
    elif loc == 'warteg' and 27 <= i <= 36:
        # v2: dompet tepat di tangan kiri Qennan (wrist lokal
        # (-0,34,-0,50,0,92) -> dunia WX-0,25,-0,50,0,46), bukan
        # melayang di dekat bangku; kartu di tangan kanan setinggi
        # dada di antara Qennan-Sinta, mulut bebas, teks terbaca
        # tangan kiri di tepi atas-belakang dompet (pusat dompet di
        # tangan = tangan tembus 20mm + panel hitam menutup badan)
        key_prop('dompet', dompet, a, (WX - 0.34, -0.62, 0.44),
                 (math.radians(-12), 0, math.radians(6)))
        # 27-29 kartu miring dari dompet, 30 dibalik tegak (ayam terbaca)
        key_prop('kartu', kartu, a, (WX + 0.16, -0.40, 0.65),
                 (math.radians(82), 0, math.radians(-12 if i < 30 else 0)))
    if loc == 'pasar':
        if i <= 11:      # karung cabai jatuh di tanah depan pedagang
            key_prop('karung', karung, a, (PX + 0.40, -9.92, 0.0),
                     (math.radians(18), 0, math.radians(4)))
        elif i == 12:    # diangkat Qennan (v2: rendah/depan, label CABAI
            # terbaca, atas karung 0,63 di bawah dagu, tangan di sisi)
            key_prop('karung', karung, a, (PX + 0.10, -10.02, 0.08),
                     (0, 0, 0))
        else:            # tegak kembali di samping pedagang
            key_prop('karung', karung, a, (PX + 0.48, -9.70, 0.0),
                     (0, 0, math.radians(-4)))
    if loc == 'gang' and i >= 40:
        key_prop('hp', hp, a, (-0.04, 3.50, 0.74),
                 (math.radians(78), 0, math.radians(-8)))
    # lampu wajah per lokasi (mengikuti motor saat shot 9)
    fl = {'gang': (0, -0.6, 2.6, 0, 4.0), 'motor': (MOTOR_X + 2.6, MOTOR_Y0, 2.2, MOTOR_X, MOTOR_Y0),
          'pasar': (PX, -13.2, 2.4, PX, -9.5), 'ruko': (JX + 1.2, 9.3, 2.4, JX + 5.0, 9.3),
          'warteg': (WX, -2.4, 2.2, WX, -0.1)}[loc]  # v2: lampu di dalam ruang, dompet kulit tidak hitam pekat
    _ldy = dy_motor(a) if loc == 'motor' else 0.0
    _lloc_baru = (fl[0], fl[1] + _ldy, fl[2])
    _lrot_baru = (Vector((fl[3], fl[4] + _ldy, 0.85)) - Vector(_lloc_baru)).to_track_quat('-Z', 'Y').to_euler()
    _lenergy_baru = 48 if loc in ('warteg', 'gang') else 44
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
    if loc == 'motor':
        _lloc_akhir = (fl[0], fl[1] + dy_motor(b), fl[2])
        face_light.location = _lloc_akhir
        face_light.keyframe_insert('location', frame=b)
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
# lokasi LINEAR hanya selama motor jalan (shot 9): key di B9 CONSTANT
# agar tidak meluncur ke pasar selama jeda shot 9 -> 10
for _o in [c["rig"] for c in CHARS.values()] + [face_light]:
    if _o.animation_data and _o.animation_data.action:
        for fc in all_fcurves(_o.animation_data.action):
            if fc.data_path == 'location':
                for kp in fc.keyframe_points:
                    if A9 <= kp.co.x < B9: kp.interpolation = 'LINEAR'
# motor jalan shot 9, roda berputar pada poros (hukum 9)
for f, dy in ((1, 0), (A9, 0), (B9, MOTOR_JARAK), (FRAMES, MOTOR_JARAK)):
    motor.location = (MOTOR_X, MOTOR_Y0 + dy, 0)
    motor.keyframe_insert('location', frame=f)
    for piv in pivots.values():
        piv.rotation_euler = (0, -dy / (0.28 * MS), 0)
        piv.keyframe_insert('rotation_euler', frame=f)
for _o in [motor] + list(pivots.values()):
    if _o.animation_data and _o.animation_data.action:
        for fc in all_fcurves(_o.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR' if A9 <= kp.co.x < B9 else 'CONSTANT'
# kedip berkala
for ci, ch in enumerate(CHARS.values()):
    for f in range(60 + ci * 41, FRAMES, 173):
        for df, v in ((-3, 0), (0, 1), (1, 1), (4, 0)):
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
    if loc == 'gang' and i <= 8:
        if i == 1: spec = ((0, -0.45, 1.65), (0, 4.0, 0.75), 34)
        elif i == 2: spec = ((0.10, -0.15, 1.35), (0.08, 3.95, 0.70), 38)
        elif sp == 'sinta': spec = ((0.05, -0.25, 1.45), (0.03, 4.0, 0.72), 36)
        else: spec = ((-0.05, -0.25, 1.45), (-0.03, 4.0, 0.72), 36)
    elif loc == 'motor':
        spec = ((MOTOR_X + 3.4, MOTOR_Y0 + 2.39, 1.15), (MOTOR_X, MOTOR_Y0 + 0.24, 0.62), 32)  # v4: lensa 32, kepala Sinta masuk safe zone
    elif loc == 'pasar':
        if i == 10: spec = ((PX + 0.08, -14.85, 1.35), (PX + 0.08, -9.55, 0.92), 34)
        elif sp == 'pedagang': spec = ((PX + 0.12, -14.85, 1.35), (PX + 0.12, -9.55, 0.92), 34)
        elif sp == 'sinta': spec = ((PX + 0.03, -14.85, 1.35), (PX + 0.03, -9.55, 0.92), 34)
        else: spec = ((PX + 0.08, -14.85, 1.35), (PX + 0.08, -9.55, 0.92), 34)
    elif loc == 'ruko':
        if i == 17: spec = ((JX - 0.15, 8.75, 1.55), (JX + 5.0, 8.75, 1.02), 30)
        elif sp == 'kasir': spec = ((JX + 0.20, 8.75, 1.35), (JX + 4.95, 8.75, 1.02), 30)
        elif sp == 'sinta': spec = ((JX + 0.20, 8.79, 1.35), (JX + 4.95, 8.79, 1.02), 30)
        else: spec = ((JX + 0.20, 8.71, 1.35), (JX + 4.95, 8.71, 1.02), 30)
    elif loc == 'warteg':
        # v3: lensa 26 semua warteg; 37-39 pusat WX-0,08 agar kepala
        # Bu Haji masuk safe zone di semua pembicara (trial warteg38)
        if i >= 37: spec = ((WX - 0.08, -4.35, 1.45), (WX - 0.08, -0.10, 0.78), 26)
        elif sp == 'sinta': spec = ((WX + 0.04, -4.35, 1.45), (WX + 0.04, -0.10, 0.78), 26)
        else: spec = ((WX - 0.02, -4.35, 1.45), (WX - 0.02, -0.10, 0.78), 26)
    else:  # gang 40-45 HP
        if i == 40: spec = ((0.05, -0.25, 1.45), (0.03, 4.0, 0.72), 36)
        elif sp == 'sinta': spec = ((0.05, -0.25, 1.45), (0.03, 4.0, 0.72), 36)
        else: spec = ((-0.05, -0.25, 1.45), (-0.03, 4.0, 0.72), 36)
    SHOTCAM[i] = spec
    a = max(1, int(L['start'] * FPS))
    if loc == 'motor':
        set_cam(*spec)
        cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
        cam_data.keyframe_insert('lens', frame=a)
        _dy = dy_motor(int(L['end'] * FPS))
        set_cam((spec[0][0], spec[0][1] + _dy, spec[0][2]),
                (spec[1][0], spec[1][1] + _dy, spec[1][2]), spec[2])
        cam.keyframe_insert('location', frame=int(L['end'] * FPS))
        cam.keyframe_insert('rotation_euler', frame=int(L['end'] * FPS))
    else:
        set_cam(*spec)
        cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
        cam_data.keyframe_insert('lens', frame=a)
set_cam(*SHOTCAM[45]); cam.keyframe_insert('location', frame=FRAMES); cam.keyframe_insert('rotation_euler', frame=FRAMES)
for fc in all_fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR' if A9 <= kp.co.x < B9 else 'CONSTANT'
if cam_data.animation_data and cam_data.animation_data.action:
    for fc in all_fcurves(cam_data.animation_data.action):
        if fc.data_path == 'lens':
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
            print('LENSA keys=' + ','.join(
                f'{int(kp.co.x)}:{kp.co.y:.0f}/{kp.interpolation}'
                for kp in fc.keyframe_points), flush=True)

# ---------- render setup ----------
ENGINE = os.environ.get('EP2_ENGINE', 'EEVEE').upper()
if ENGINE == 'CYCLES':
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
else:
    try: sc.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError: sc.render.engine = "BLENDER_EEVEE"
    if hasattr(sc.eevee, "use_raytracing"): sc.eevee.use_raytracing = False
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.resolution_percentage = int(os.environ.get('EP2_SCALE', '100'))
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, FRAMES
sc.view_settings.view_transform = "Standard"
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == "BEVEL": m.show_render = False
print(f'EP2SULTAN frames={FRAMES} total={TOTAL}s mode={MODE} engine={ENGINE} objek={len(bpy.data.objects)}', flush=True)

CHAR_LOCS = {'qennan': {'gang', 'motor', 'pasar', 'ruko', 'warteg'},
             'sinta': {'gang', 'motor', 'pasar', 'ruko', 'warteg'},
             'pedagang': {'pasar'}, 'kasir': {'ruko'},
             'buhaji': {'warteg'}, 'ibu1': {'gang', 'pasar'}, 'ibu2': {'warteg'}}
def set_visibility(loc, i=0):
    for o in gang_objs: o.hide_render = loc != 'gang'
    for o in jalan_objs: o.hide_render = loc not in ('motor', 'ruko')
    for o in motor_all: o.hide_render = loc != 'motor'
    for o in pasar_objs: o.hide_render = loc != 'pasar'
    for o in warteg_objs: o.hide_render = loc != 'warteg'
    # v2: hormati base-hide prop (varian layar HP tersembunyi tetap
    # tersembunyi; lihat _BASE_HIDE sesudah prop dibangun)
    for o in dompet_objs:
        o.hide_render = _BASE_HIDE[id(o)] or not ((loc == 'gang' and i <= 8) or (loc == 'warteg' and 27 <= i <= 36))
    for o in kartu_objs: o.hide_render = _BASE_HIDE[id(o)] or not (loc == 'warteg' and 27 <= i <= 36)
    for o in karung_objs: o.hide_render = _BASE_HIDE[id(o)] or loc != 'pasar'
    for o in hp_objs: o.hide_render = _BASE_HIDE[id(o)] or not (loc == 'gang' and i >= 40)
    for name, ch in CHARS.items():
        tampil = loc in CHAR_LOCS[name] and not (name == 'buhaji' and i < 37)
        for o in [ch["rig"]] + list(ch["rig"].children_recursive):
            o.hide_render = not tampil
    for o in celemek_buhaji:
        o.hide_render = not (loc == 'warteg' and i >= 37)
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
    samples = int(os.environ.get('EP2_SAMPLES', '6'))
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    times = []
    _only = [int(x) for x in os.environ.get('EP2_ONLY', '').split(',') if x]
    for L in TL['lines']:
        if _only and L['i'] not in _only: continue
        f = int((L['start'] + min(0.9, L['dur'] * 0.4)) * FPS)
        sc.frame_set(f)
        probe = {nm: round(CHARS[nm]["mouth"][0].data.shape_keys.key_blocks["MulutBuka"].value, 2)
                  for nm in ('qennan', 'sinta', 'pedagang', 'kasir', 'buhaji')}
        print(f"PROBE shot{L['i']:02d} {loc_of(L['i'])} sp={L['sp']} mulut={probe}", flush=True)
        set_visibility(loc_of(L['i']), L['i'])
        if os.environ.get('EP2_AUDIT'):
            if 'AAT' not in globals():
                sys.path.insert(0, HERE)
                sys.path.insert(0, os.path.expanduser('~/workspace/audit-anti-tembus'))
                import audit_anti_tembus as AAT
            _loc = loc_of(L['i'])
            _chars = [nm for nm in POS[_loc] if not (nm == 'buhaji' and L['i'] < 37)]
            AAT.audit_shot(karakter=_chars, kamera=cam,
                           duduk={'qennan', 'sinta'} if _loc == 'motor' else {'ibu2'} if _loc == 'warteg' else (),
                           label=f"shot{L['i']:02d}-{_loc}")
        if os.environ.get('EP2_AUDIT_ONLY'):
            times.append(0.0)
        else:
            times.append(render_still(f"{OUT}/stills/shot-{L['i']:02d}.png", f))
    print(f"EP2SULTAN STILLS DONE rata2={sum(times)/len(times):.1f}s/frame min={min(times):.1f} max={max(times):.1f}", flush=True)
    if not os.environ.get('EP2_NOBLEND'):
        bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep2-sultan.blend")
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
    print(f'EP2SULTAN ANIM DONE {s}-{e}', flush=True)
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
    print(f'EP2SULTAN FRAMES DONE {_frames}', flush=True)
elif MODE == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep2-sultan.blend"); print('EP2SULTAN SAVED', flush=True)
