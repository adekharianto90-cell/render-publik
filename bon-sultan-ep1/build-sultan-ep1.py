# Sultan Menyamar Ep1 "Sopir Avanza Memanggil Suamiku Bos" (45 shot, 188,35 dtk)
# Adaptasi pola episode5/build-ep5.py. Qennan kaos hijau teks putih Qennan
# menyatu kain (cetak_teks_kain kode kain Claude), Sinta kuning, Bu Haji
# kerudung teal + celemek kain, sopir, petugas, 3 figuran ibu.
# Lokasi PATEN Claude saja (dunia/claude/): pasar_tradisional_chibi (1-17,18),
# mobil_mpv_chibi Avanza + jalan hitamnya (19 eksterior, 20-24 interior),
# terminal_angkot (25-33), set_interior_chibi warteg (34-41),
# gang_kontrakan + rumah petak (42-45). Karung beras + HP panggilan +
# amplop BON paten hp_dan_uang. TIDAK ada objek baru buatan sendiri;
# helper hanya lampu/kamera.
# Catatan jujur: MPV paten tidak punya pintu yang bisa dibuka -> sopir
# membungkuk di samping mobil. Kepala chibi skala normal terlalu besar
# untuk kabin -> shot 20-24 eksterior tracking Avanza utuh, karakter
# diskala 0,25 duduk di kursi paten terlihat lewat kaca, mobil+karakter
# +kamera bergerak linear bersama, roda berputar pada poros.
# Mode: stills | anim START END OUTDIR [SAMPLES] | save
# Env: EP1_OUT, EP1_SAMPLES, EP1_ENGINE, EP1_ONLY
import bpy, math, os, sys, json, time, random
from mathutils import Vector, Matrix
random.seed(26)
HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.path.expanduser('~')
def cari(nama, *dirs):
    for d in dirs:
        p = os.path.join(d, nama)
        if os.path.exists(p): return p
    raise FileNotFoundError(nama)
# struktur repo: episode1 di seri-sultan-menyamar/, paten di ../../dunia/claude
# staging datar (InstaBox/GitHub): semua file sejajar di HERE
DUNIA_CLAUDE = os.path.join(HERE, '..', '..', 'dunia', 'claude')
CHAR_SRC = cari('chibi_dialog.py', HERE, os.path.join(HERE, '..', '..', 'gabung'))
PASAR_SRC = cari('pasar_tradisional_chibi.py', HERE, DUNIA_CLAUDE)
TERM_SRC = cari('terminal_angkot.py', HERE, DUNIA_CLAUDE)
MPV_SRC = cari('mobil_mpv_chibi.py', HERE, DUNIA_CLAUDE)
INT_SRC = cari('set_interior_chibi.py', HERE, DUNIA_CLAUDE)
GANG_SRC = cari('gang_kontrakan.py', HERE, DUNIA_CLAUDE)
HP_SRC = cari('hp_dan_uang_chibi.py', HERE, DUNIA_CLAUDE)
KAIN_SRC = cari('warung_bon_semua_kain.py', HERE, DUNIA_CLAUDE)
KARUNG_SRC = cari('karung_beras_tepung_warteg_chibi.py', HERE, DUNIA_CLAUDE)
TL = json.load(open(cari('timeline.json', HERE, os.path.expanduser('~'))))
FPS = 24; TOTAL = TL['total']; FRAMES = math.ceil(TOTAL * FPS)
OUT = os.environ.get('EP1_OUT') or os.path.expanduser('~/ep1-sultan-out')
os.makedirs(OUT + '/stills', exist_ok=True)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stills']
MODE = ARGS[0] if ARGS else 'stills'
MX, TX, WX, GX = 40.0, 90.0, 140.0, 190.0  # offset mobil/terminal/warteg/gang
DASHCAM = True  # framing dasbor disetujui pengguna 26 Des, permanen render penuh
LOCS = set(os.environ.get('EP1_LOCS', 'pasar,jalan,mobil,terminal,angkot,warteg,gang').split(','))
_T0 = time.time()
def tahap(nm): print(f"TAHAP {nm} {time.time()-_T0:.1f}s", flush=True)

def all_fcurves(action):
    if action is None: return []
    out = []
    # action ber-slot (Blender 4.4+): tiap slot (objek, data kamera,
    # shape key) punya channelbag sendiri; kumpulkan SEMUA bag agar
    # fcurve lensa kamera ikut terpasang interpolasinya (kalau hanya
    # bag pertama, lensa tetap BEZIER dan zoom merambat antar-shot:
    # shot19 menyusut, shot24 membesar walau skala rig sudah tetap)
    for layer in getattr(action, "layers", []) or []:
        for strip in getattr(layer, "strips", []) or []:
            for bag in getattr(strip, "channelbags", []) or []:
                out.extend(list(bag.fcurves))
    if not out and hasattr(action, "fcurves"):
        out = list(action.fcurves)
    return out

# ---------- karakter Claude terpatch gabungan (sama Ep5) ----------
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
world = bpy.data.worlds.new("W_ep1sultan"); world.use_nodes = True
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
face_light = light('lampu_wajah', 'AREA', (0, -13, 2.2), 40, (1, 0.88, 0.72), 2.0, target=(0, -9.5, 0.8))

def geser(objs, dx):
    for o in objs:
        if o.parent is None: o.location.x += dx
    return objs
def objek_baru(sebelum):
    return [o for o in bpy.data.objects if o not in sebelum]

# ---------- PASAR paten Claude (origin; dialog di trotoar depan gapura) ----------
pcode = open(PASAR_SRC).read()
pcode = pcode.replace("bpy.ops.wm.read_factory_settings(use_empty=True)", "")
_i0 = pcode.index("argv = sys.argv"); _i1 = pcode.index("random.seed(12)")
pcode = pcode[:_i0] + ("class _A: mode='pagi'; kamera='CAM_DIALOG'; render=None; "
                       "animasi=None; blend=None; cek=False; dummy=False; sample=6\nARG=_A()\n") + pcode[_i1:]
pcode = pcode.split("# ================================================================ MAIN")[0]
_sebelum = set(bpy.data.objects)
pg = {"__name__": "claude_pasar"}; exec(compile(pcode, PASAR_SRC, "exec"), pg)
pg["bangun"]() if "pasar" in LOCS else None
tahap("pasar")
pasar_objs = objek_baru(_sebelum)
# rumah/pohon latar jauh dibuang demi kecepatan still (bukan objek baru)
for o in list(pasar_objs):
    if (o.name.startswith(("rumah_", "pohon_")) and not o.name.startswith("pohon_dekat")
            and (abs(o.location.x) > 13 or o.location.y > 15)):
        bpy.data.objects.remove(o, do_unlink=True); pasar_objs.remove(o)
print(f"PASAR objek={len(pasar_objs)}", flush=True)

# ---------- Avanza paten: 1 di jalan depan pasar, 1 di set jalan ----------
mg = {"__name__": "mpv_claude"}; exec(compile(open(MPV_SRC).read(), MPV_SRC, "exec"), mg)
avanza_pasar, roda_pasar, _k1 = mg["buat_mobil"](False) if "pasar" in LOCS else (None, [], None)
if avanza_pasar:
    avanza_pasar.name = "AvanzaPasar"
    avanza_pasar.location = (2.90, -11.70, 0)  # parkir tepi jalan hitam, hadap +X
_sebelum = set(bpy.data.objects)
mg["buat_jalan"]() if LOCS & {"jalan", "mobil"} else None  # jalan aspal hitam paten MPV
jalan_objs = geser(objek_baru(_sebelum), MX)
avanza_jalan, roda_jalan, kemudi_jalan = mg["buat_mobil"](False) if LOCS & {"jalan", "mobil"} else (None, [], [])
if avanza_jalan:
    avanza_jalan.name = "AvanzaJalan"
    avanza_jalan.location = (MX, 1.0, 0)  # lajur kiri paten (LAJUR_Y=1.0), hadap +X
interior_objs = [o for o in (avanza_jalan.children_recursive if avanza_jalan else [])
                 if any(k in o.name for k in ("Kursi", "Dashboard", "Setir"))]
bodi_jalan = [o for o in ([avanza_jalan] + list(avanza_jalan.children_recursive) if avanza_jalan else [])
              if o not in interior_objs]
if DASHCAM:
    # kaca paten dibuat tembus pandang di framing dasbor (alpha bawaan
    # 0,55 terlalu gelap): karakter terbaca lewat kaca depan, dunia
    # luar (langit, jalan hitam, trotoar paten) terlihat lewat kaca
    # samping/belakang. Hanya material kaca paten yang dijernihkan,
    # bentuk kabin/plafon/pilar tidak diubah.
    _kaca = bpy.data.materials.get("MPV_Kaca")
    if _kaca and _kaca.use_nodes:
        _bsdf = _kaca.node_tree.nodes.get("Principled BSDF")
        if _bsdf:
            _bsdf.inputs["Alpha"].default_value = 0.04
            _bsdf.inputs["Base Color"].default_value = (0.65, 0.80, 0.90, 1)
            _bsdf.inputs["Roughness"].default_value = 1.0
            if "Specular IOR Level" in _bsdf.inputs:
                _bsdf.inputs["Specular IOR Level"].default_value = 0.0
        _kaca.diffuse_color = (0.65, 0.80, 0.90, 0.04)
    # plafon/pilar kabin paten digelapkan di framing dasbor agar
    # terbaca sebagai bingkai atas kabin, bukan pita melayang
    _cat = bpy.data.materials.get("MPV_Cat")
    if _cat and _cat.use_nodes:
        _b = _cat.node_tree.nodes.get("Principled BSDF")
        if _b: _b.inputs["Base Color"].default_value = (0.16, 0.18, 0.22, 1)
    # kaca depan + header atap depan TIDAK dihapus: atap/plafon dan
    # kaca tembus pandang tetap tampil utuh sebagai bingkai kabin di
    # atas kepala karakter, dunia luar terlihat lewat kaca.

# ---------- TERMINAL paten Claude (offset TX) ----------
tg = {"__name__": "claude_terminal"}; exec(compile(open(TERM_SRC).read(), TERM_SRC, "exec"), tg)
_sebelum = set(bpy.data.objects)
tg["siapkan_lampu_material"](False)
if LOCS & {"terminal", "angkot"}:
    tg["buat_lahan"]()
    tg["angkot"]("ANGKOT_KUNING", "#F7C21E", "01", "PASAR - STASIUN", (-3.0, 5.0, 0), math.pi)
    tg["angkot"]("ANGKOT_BIRU", "#1D6FD1", "02", "PASAR - KAMPUS", (3.0, 5.0, 0), math.pi)
    hijau, roda_hijau = tg["angkot"]("ANGKOT_HIJAU", "#1F9D55", "05", "TERMINAL - DESA", (-4.6, tg["JALUR_Y"], 0), math.pi)
    tg["chibi"]("SOPIR_HIJAU", (0.74, -0.40, 0.80), math.pi / 2, "#8A6D3B", pose="duduk", topi="#333333", parent=hijau)
    tg["chibi"]("PENUMPANG_HIJAU", (-1.3, -0.52, 0.80), math.pi, "#7B4BB7", pose="duduk", parent=hijau)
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
    for i, x in enumerate((-5.4, -2.7, 0.0, 2.7, 5.4)):
        p = tg["grup"]("POT_TANAMAN_%d" % (i + 1), (x, -12.6, -0.01))
        tg["silinder"]("pot", 0.3, 0.45, (0, 0, 0.225), tg["mat"]("#B5613B"), p, r2=0.4, bevel=0.03)
        tg["bola"]("semak", 0.45, (0, 0, 0.72), tg["mat"]("#3E9B3A", 0.85), p, sub=2)
    tg["chibi"]("SOPIR_KUNING", (-3.9, 3.05, 0), 0.5, "#B23A3A", topi="#222222", lambai=True)
    tg["chibi"]("PENUMPANG_ANTRI", (2.75, 3.15, 0), math.pi, "#3AA6A0", "#5A4636")
    tg["chibi"]("PENUMPANG_ANTRI_2", (3.65, 2.8, 0), math.pi + 0.3, "#E7DFC8", "#2F4858")
terminal_objs = geser(objek_baru(_sebelum), TX)
print(f"TERMINAL objek={len(terminal_objs)}", flush=True); tahap("terminal")

# ---------- WARTEG interior paten Claude (offset WX) ----------
ig = {"__name__": "claude_interior"}; exec(compile(open(INT_SRC).read(), INT_SRC, "exec"), ig)
wcoll, wcams = ig["build_set"]("warteg", clear=False, dummy=False, prefix="W_") if "warteg" in LOCS else (None, {})
warteg_objs = geser(list(wcoll.objects), WX) if wcoll else []
for o in warteg_objs:
    if o.type == 'FONT' and 'BAHARI' in o.data.body:
        o.data.body = o.data.body.replace('WARTEG BAHARI', 'WARTEG BU HAJI')
sc.world = world  # build_set mengganti world; kembalikan langit siang kita
tahap("warteg")

# ---------- GANG + rumah petak paten Claude (offset GX) ----------
gg = {"__name__": "claude_gang"}; exec(compile(open(GANG_SRC).read(), GANG_SRC, "exec"), gg)
_sebelum = set(bpy.data.objects)
if "gang" in LOCS:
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
    gg["motor"](-0.95, 6.3)
    gg["buat_listrik"](); gg["warung"](); gg["latar"]()
gang_objs = geser(objek_baru(_sebelum), GX)
print(f"GANG objek={len(gang_objs)}", flush=True); tahap("gang")

# ---------- karung beras + HP panggilan + amplop BON paten ----------
krg = {"__name__": "claude_karung"}
exec(compile(open(KARUNG_SRC).read(), KARUNG_SRC, "exec"), krg)
def karung_beras(name, loc, skala=1.0, rotasi=0.0):
    induk = krg["buat_karung_beras"](25, "putih", "BERAS", "tegak", loc, rotasi,
                                     skala=skala, warna_label="merah")
    induk.name = name
    return induk, [induk] + list(induk.children_recursive)
karung_tanah, karung_tanah_objs = karung_beras('karung_tanah_pasar', (0.58, -9.85, 0.0), 0.85, 4)
karung_bawa, karung_bawa_objs = karung_beras('karung_bawa', (0.15, -9.95, 0.16), 0.58, 0)
karung_warteg, karung_warteg_objs = karung_beras('karung_warteg', (WX - 1.42, -0.42, 0.0), 0.9, 6)

hg = {"__name__": "hp_uang_claude"}; exec(compile(open(HP_SRC).read(), HP_SRC, "exec"), hg)
hp = hg["buat_hp"]("HP_Root", "panggilan", (30, 150, 140), lokasi=(GX - 0.42, 3.62, 0.72), akhiran="_EP1S")
hp.rotation_euler = (math.radians(78), 0, math.radians(-8)); hp.scale = (1.6, 1.6, 1.6)
hp_objs = [hp] + list(hp.children_recursive)
amplop = hg["buat_amplop"]((GX + 0.42, 3.60, 0.66), nominal=(100000,))
amplop.scale = (1.7, 1.7, 1.7); amplop.rotation_euler = (math.radians(65), 0, math.radians(10))
amplop_objs = [amplop] + list(amplop.children_recursive)
for o in amplop_objs:  # animasi bawaan amplop dimatikan; posisi kita kunci per shot
    if o.animation_data: o.animation_data_clear()

tahap("props")
# ---------- karakter ----------
qennan = make_character("qennan", female=False)
sinta = make_character("sinta", female=True)
buhaji = make_character("buhaji", female=True)
sopir = make_character("sopir", female=False)
petugas = make_character("petugas", female=False)
ibu = [make_character(f"ibu{k+1}", female=True) for k in range(3)]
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
recolor("sopir_kaos", (0.32, 0.52, 0.85)); recolor("sopir_celana", (0.16, 0.16, 0.20))
recolor("petugas_kaos", (0.90, 0.45, 0.10)); recolor("petugas_celana", (0.20, 0.24, 0.30))
IBU_WARNA = [((0.16, 0.55, 0.42), (0.55, 0.20, 0.55)),
             ((0.85, 0.55, 0.12), (0.70, 0.18, 0.30)),
             ((0.25, 0.40, 0.75), (0.90, 0.75, 0.85))]
ibu_extra = []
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
    attach(d, ch["rig"], "head"); ibu_extra.append(d)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.42, radius2=0.24, depth=0.62,
                                    location=(0, 0, 0.55))
    rok = bpy.context.object; rok.name = f'rok_ibu{k+1}'
    rok.data.materials.append(cmaterial(f'rok_ibu{k+1}_m', tuple(int(c * 255) for c in aksen), 0.9))
    bpy.ops.object.shade_smooth()
    ibu_extra.append(bake_attach(rok, ch["rig"], "hips"))

tahap("karakter")
CHARS = {'qennan': qennan, 'sinta': sinta, 'buhaji': buhaji,
         'sopir': sopir, 'petugas': petugas,
         'ibu1': ibu[0], 'ibu2': ibu[1], 'ibu3': ibu[2]}
for ch in CHARS.values(): ch["rig"].scale = (0.5, 0.5, 0.5)

# posisi per lokasi: nama -> (x, y, z, duduk?)
POS = {
 'pasar': {'sinta': (-0.78, -9.55, 0, False), 'qennan': (0.15, -9.55, 0, False),
           'sopir': (1.18, -12.38, 0, False), 'buhaji': (-1.45, -9.25, 0, False),
           'ibu1': (-1.95, -8.30, 0, False)},
 'jalan': {'sinta': (MX - 0.95, 0.05, 0, False), 'qennan': (MX - 0.05, 0.05, 0, False),
           'sopir': (MX + 0.85, 0.12, 0, False)},
 'mobil': {'sopir': (MX + 0.25, 0.73, 0.79, True), 'sinta': (MX - 0.29, 1.32, 0.80, True),
           'qennan': (MX - 0.77, 0.75, 0.81, True)},
 'terminal': {'sinta': (TX - 1.25, -3.35, 0, False), 'qennan': (TX - 0.32, -3.35, 0, False),
              'petugas': (TX + 0.68, -3.15, 0, False), 'sopir': (TX + 1.62, -2.85, 0, False)},
 'angkot': {'sinta': (TX - 4.32, -2.20, 0, False), 'qennan': (TX - 3.42, -2.35, 0, False),
            'petugas': (TX - 2.35, -1.95, 0, False), 'sopir': (TX - 5.55, -2.05, 0, False)},
 'warteg': {'buhaji': (WX - 1.02, 0.82, 0, False), 'qennan': (WX - 0.28, -0.20, 0, False),
            'sinta': (WX + 0.60, -0.20, 0, False), 'ibu2': (WX + 1.42, -0.62, 0, False)},
 'gang': {'qennan': (GX - 0.44, 4.0, 0, False), 'sinta': (GX + 0.44, 4.0, 0, False),
          'ibu3': (GX + 1.12, 8.55, 0, False)},
}
if DASHCAM:
    # susunan kabin untuk kamera dasbor: sopir depan kanan (setir paten),
    # Sinta depan kiri, Qennan tengah belakang terlihat di antara kursi
    # skala kabin 0,15 (kepala chibi muat wajar di bawah plafon
    # z=1,35, ruang kepala lega) duduk DI ATAS jok: pinggul rig di
    # z+0,102; permukaan dudukan depan z=0,907 / baris-2 z=0,924 ->
    # z 0,82-0,83 menaruh paha menempel di atas dudukan, lutut di
    # tepi jok dan betis turun di depan dudukan, tidak menembus
    # jok/dasbor.
    POS['mobil'] = {'sopir': (MX + 0.14, 0.73, 0.80, True),
                    'sinta': (MX + 0.14, 1.27, 0.80, True),
                    'qennan': (MX - 0.32, 1.00, 0.79, True)}
def loc_of(i):
    return ('pasar' if i <= 18 else 'jalan' if i == 19 else 'mobil' if i <= 24
            else 'terminal' if i <= 32 else 'angkot' if i == 33
            else 'warteg' if i <= 41 else 'gang')
def yaw_to(a, b): return math.atan2(b[0] - a[0], -(b[1] - a[1]))
def key_obj(o, f, loc=None, rotz=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rotz is not None: o.rotation_euler = (0, 0, rotz); o.keyframe_insert('rotation_euler', frame=f)
def key_legs(ch, f, duduk):
    for s, n in ((1, ".L"), (-1, ".R")):
        if duduk:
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
BOW = {2, 8, 13, 26}          # sopir membungkuk "Bos"
POINT = {1, 4, 15, 27, 30, 43}  # Sinta menunjuk/menuduh
LAWAN = {  # siapa yang dilihat pembicara (hukum 10)
 'pasar': {'sinta': 'qennan', 'qennan': 'sinta', 'sopir': 'qennan', 'buhaji': 'qennan'},
 'jalan': {'sinta': 'qennan', 'qennan': 'sinta', 'sopir': 'qennan'},
 'mobil': {'sinta': 'qennan', 'qennan': 'sinta', 'sopir': 'sinta'},
 'terminal': {'sinta': 'qennan', 'qennan': 'sinta', 'sopir': 'qennan', 'petugas': 'sinta'},
 'angkot': {'sinta': 'qennan', 'qennan': 'sinta', 'petugas': 'sinta', 'sopir': 'qennan'},
 'warteg': {'sinta': 'qennan', 'qennan': 'sinta', 'buhaji': 'sinta'},
 'gang': {'sinta': 'qennan', 'qennan': 'sinta'},
}

# ---------- animasi per baris ----------
def dx_mobil(f):
    # geseran Avanza+penumpang+kamera selama shot 19-24 (linear)
    _a19 = int(TL['lines'][18]['start'] * FPS)
    _b24 = int(TL['lines'][23]['end'] * FPS)
    return 6.0 * (f - _a19) / max(1, _b24 - _a19)
# FIX SKALA 27 Des: nilai LAMA ditahan di frame a-1, nilai BARU di a.
# Kode lama memasang nilai baru di a-1 + skala LINEAR, sehingga skala
# merambat sepanjang shot sebelum cut (shot19 menyusut 0,5->0,15,
# shot24 membesar 0,15->0,5). _prev_* menyimpan keadaan terakhir tiap
# objek agar key a-1 berisi keadaan sebelum cut, bukan sesudahnya.
_prev_rig = {}     # nama -> (loc, rotz, skala, loc_name)
_prev_karung = None
_prev_lampu = None  # (loc, rot_euler tuple, energy, loc_name)
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    a = max(1, int(L['start'] * FPS)); b = int(L['end'] * FPS)
    speaker = None if sp == 'narator' else sp
    for name, p in POS[loc].items():
        ch = CHARS[name]
        lawan = LAWAN[loc].get(name, 'qennan')
        if speaker and name != speaker: lawan = speaker
        tp = POS[loc][lawan]
        if loc == 'mobil':
            yaw = math.pi / 2  # semua menghadap depan mobil (+X)
            head_yaw = ({'sinta': -18, 'qennan': 0, 'sopir': 18}[name]
                        if DASHCAM else
                        {'sinta': 42, 'qennan': -42, 'sopir': 0}[name])
        else:
            yaw = max(-0.85, min(0.85, 0.34 * yaw_to(p, tp)))
            head_yaw = 24 if tp[0] > p[0] else -24
        _dx = dx_mobil(a) if loc == 'mobil' else 0.0
        _sk = (0.15 if DASHCAM else 0.25) if loc == 'mobil' else 0.5
        _loc_baru = (p[0] + _dx, p[1], p[2])
        if name in _prev_rig and a > 1:
            _ploc, _protz, _psk, _plocname = _prev_rig[name]
            if _plocname == 'mobil' and loc == 'mobil':
                # cut di dalam mobil: keadaan lama di a-1 mengikuti
                # geseran mobil pada frame itu (kontinu, tanpa lompat)
                _ploc = (p[0] + dx_mobil(a - 1), p[1], p[2])
            key_obj(ch["rig"], a - 1, loc=_ploc, rotz=_protz)
            ch["rig"].scale = (_psk, _psk, _psk)
            ch["rig"].keyframe_insert('scale', frame=a - 1)
        key_obj(ch["rig"], a, loc=_loc_baru, rotz=yaw)
        ch["rig"].scale = (_sk, _sk, _sk)
        ch["rig"].keyframe_insert('scale', frame=a)
        _loc_akhir = _loc_baru
        if loc == 'mobil':
            _loc_akhir = (p[0] + dx_mobil(b), p[1], p[2])
            key_obj(ch["rig"], b, loc=_loc_akhir, rotz=yaw)
        _prev_rig[name] = (_loc_akhir, yaw, _sk, loc)
        bow = 26 if (name == 'sopir' and i in BOW) else 0
        key_bone(ch["rig"], "chest", a, pitch=bow)
        key_bone(ch["rig"], "chest", b, pitch=bow)
        key_bone(ch["rig"], "head", a, yaw=head_yaw, pitch=bow * 0.5)
        key_bone(ch["rig"], "head", b, yaw=head_yaw + (6 if i % 2 else -6), pitch=bow * 0.5)
        key_bone(ch["rig"], "hips", a)
        key_legs(ch, a, p[3])
    # mulut: pembicara bergerak, pendengar + narasi RAPAT
    for name, ch in CHARS.items():
        key_shape(ch["mouth"], "MulutBuka", a, 0.0)
        if name == speaker and i != 17:
            talk(ch, a + 2, b - 2)
        key_shape(ch["mouth"], "MulutBuka", min(b + 2, FRAMES), 0.0)
    if i == 17:  # Qennan tertawa kecil
        for k, f in enumerate(range(a + 2, b, 4)):
            key_shape(qennan["mouth"], "MulutBuka", f, 0.9 if k % 2 == 0 else 0.55)
            key_bone(qennan["rig"], "chest", f, pitch=-4 if k % 2 == 0 else 2)
    # lengan
    for name, p in POS[loc].items():
        ch = CHARS[name]
        if loc == 'mobil' and name == 'sopir':      # tangan di setir paten
            for s in (-1, 1):
                for f in (a + 2, b - 2):
                    pose_arm(ch["rig"], s, mx(Vector((0.20, -0.48, 1.02)), s),
                             mx(Vector((0.15, -0.85, 0.35)), s), f)
        elif name == 'qennan' and (i >= 13 and loc in ('pasar', 'jalan', 'mobil')):
            for s in (-1, 1):                        # memegang karung beras
                for f in (a + 2, b - 2):
                    pose_arm(ch["rig"], s, mx(Vector((0.34, -0.50, 0.86)), s),
                             mx(Vector((0.25, -0.55, -0.35)), s), f)
        elif i in POINT and name == 'sinta':         # menunjuk menuduh
            for f in (a + 3, b - 3):
                pose_arm(ch["rig"], 1, Vector((0.55, -0.62, 1.18)), Vector((0.3, -1, 0.1)), f)
                pose_arm(ch["rig"], -1, mx(Vector((0.52, -0.05, 0.82)), -1),
                         mx(Vector((0.4, -0.1, -1)), -1), f)
        elif i in (43, 44, 45) and name == 'qennan':  # memegang HP panggilan
            for f in (a + 2, b - 2):
                pose_arm(ch["rig"], 1, Vector((0.34, -0.52, 1.06)), Vector((0.2, -0.7, 0.5)), f)
                pose_arm(ch["rig"], -1, mx(Vector((0.50, -0.10, 0.70)), -1),
                         mx(Vector((0.35, -0.2, -1)), -1), f)
        elif i == 42 and name == 'sinta':             # amplop BON sekilas di tangan
            for f in (a + 2, b - 2):
                pose_arm(ch["rig"], -1, Vector((-0.34, -0.52, 0.98)), Vector((-0.2, -0.7, 0.4)), f)
                pose_arm(ch["rig"], 1, mx(Vector((0.50, -0.10, 0.70)), 1),
                         mx(Vector((0.35, -0.2, -1)), 1), f)
        elif name == speaker:
            arms(ch, a + 4, "bicara"); arms(ch, max(a + 5, b - 6), "bicara")
            arms(ch, min(b + 4, FRAMES), "diam")
        else:
            arms(ch, a + 4, "diam")
    # figuran improvisasi: melambai / gestur kecil (hukum 8)
    for name in ('ibu1', 'ibu2', 'ibu3'):
        if name in POS[loc]:
            ch = CHARS[name]
            if i % 3 == 0:
                for f in range(a + 4, b, 12):
                    pose_arm(ch["rig"], 1, mx(Vector((0.78, -0.52, 1.95)), 1),
                             mx(Vector((0.4, -0.2, 1.0)), 1), f)
                    pose_arm(ch["rig"], -1, mx(Vector((0.50, -0.10, 0.70)), -1),
                             mx(Vector((0.35, -0.2, -1)), -1), f)
            else:
                arms(ch, a + 4, "bicara" if i % 3 == 1 else "diam")
    # karung bawa mengikuti Qennan
    karung_pos = {
        'pasar': (0.15, -9.90, 0.24, 0), 'jalan': (MX - 0.05, -0.30, 0.24, 0),
        'mobil': ((MX - 0.38, 1.38, 0.92, 180) if DASHCAM
                  else (MX - 0.88, 1.28, 0.92, 180)),
        'terminal': (TX + 0.28, -3.72, 0.0, 0),
        'angkot': (TX - 3.42, -2.78, 0.0, 0), 'warteg': (WX - 1.42, -0.42, 0.0, 6),
        'gang': (GX - 0.44, 3.55, 0.0, 0)}[loc]
    _kdx = dx_mobil(a) if loc == 'mobil' else 0.0
    _kloc_baru = (karung_pos[0] + _kdx, karung_pos[1], karung_pos[2])
    _krot_baru = (0, 0, math.radians(karung_pos[3]))
    if _prev_karung is not None and a > 1:
        _ploc, _prot, _plocname = _prev_karung
        if _plocname == 'mobil' and loc == 'mobil':
            _ploc = (karung_pos[0] + dx_mobil(a - 1), karung_pos[1], karung_pos[2])
        karung_bawa.location = _ploc; karung_bawa.rotation_euler = _prot
        karung_bawa.keyframe_insert('location', frame=a - 1)
        karung_bawa.keyframe_insert('rotation_euler', frame=a - 1)
    karung_bawa.location = _kloc_baru; karung_bawa.rotation_euler = _krot_baru
    karung_bawa.keyframe_insert('location', frame=a)
    karung_bawa.keyframe_insert('rotation_euler', frame=a)
    _kloc_akhir = _kloc_baru
    if loc == 'mobil':
        _kloc_akhir = (karung_pos[0] + dx_mobil(b), karung_pos[1], karung_pos[2])
        karung_bawa.location = _kloc_akhir
        karung_bawa.keyframe_insert('location', frame=b)
    _prev_karung = (_kloc_akhir, _krot_baru, loc)
    # lampu wajah per lokasi. FIX GELAP DASBOR 27 Des: energy mobil
    # 26 -> 40 DAN lampu mengikuti geseran mobil (key a + b, LINEAR)
    # seperti kamera/penumpang; kode lama lampu diam di MX+0,9
    # sehingga tertinggal sampai ~5 m di belakang kabin pada shot24
    # dan wajah nyaris tak terlihat di render Cycles final.
    # Framing dasbor disetujui TIDAK diubah.
    fl = {'pasar': (0, -13.2, 2.4, 0, -9.5), 'jalan': (MX, -3.6, 2.4, MX, 0.2),
          'mobil': (MX + 0.9, 0.6, 1.9, MX - 0.5, 1.0),
          'terminal': (TX, -7.2, 2.6, TX, -3.2), 'angkot': (TX - 4.0, -6.2, 2.4, TX - 4.0, -2.3),
          'warteg': (WX, -3.4, 2.2, WX, -0.1), 'gang': (GX, 0.2, 2.4, GX, 4.0)}[loc]
    _ldx = dx_mobil(a) if loc == 'mobil' else 0.0
    _lloc_baru = (fl[0] + _ldx, fl[1], fl[2])
    _lrot_baru = (Vector((fl[3] + _ldx, fl[4], 0.85)) - Vector(_lloc_baru)).to_track_quat('-Z', 'Y').to_euler()
    _lenergy_baru = (float(os.environ.get('EP1_FACE_MOBIL', '40'))
                     if loc == 'mobil' else 34 if loc == 'warteg' else 44)
    if _prev_lampu is not None and a > 1:
        _ploc, _prot, _penergy, _plocname = _prev_lampu
        if _plocname == 'mobil' and loc == 'mobil':
            _ploc = (fl[0] + dx_mobil(a - 1), fl[1], fl[2])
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
    if loc == 'mobil':
        _lloc_akhir = (fl[0] + dx_mobil(b), fl[1], fl[2])
        face_light.location = _lloc_akhir
        face_light.keyframe_insert('location', frame=b)
    _prev_lampu = (_lloc_akhir, tuple(_lrot_baru), _lenergy_baru, loc)
# teleport antar-lokasi + SKALA = CONSTANT (fix 27 Des: skala LINEAR
# membuat karakter menyusut/membesar sepanjang shot sebelum cut)
for ch in CHARS.values():
    if ch["rig"].animation_data and ch["rig"].animation_data.action:
        for fc in all_fcurves(ch["rig"].animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = 'CONSTANT' if fc.data_path in ('location', 'rotation_euler', 'scale') else 'LINEAR'
for o in (face_light, karung_bawa):
    if o.animation_data and o.animation_data.action:
        for fc in all_fcurves(o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
if face_light.data.animation_data and face_light.data.animation_data.action:
    for fc in all_fcurves(face_light.data.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
# lokasi LINEAR HANYA selama mobil bergerak (shot20 awal-1 s.d. shot24
# akhir): key di b24 harus CONSTANT agar penumpang/karung/lampu tidak
# meluncur ke posisi terminal selama jeda sebelum shot25.
_f20 = int(TL['lines'][19]['start'] * FPS); _f24 = int(TL['lines'][23]['end'] * FPS)
for _o in [c["rig"] for c in CHARS.values()] + [karung_bawa, face_light]:
    if _o.animation_data and _o.animation_data.action:
        for fc in all_fcurves(_o.animation_data.action):
            if fc.data_path == 'location':
                for kp in fc.keyframe_points:
                    if _f20 - 1 <= kp.co.x < _f24: kp.interpolation = 'LINEAR'
# roda Avanza jalan berputar pada poros selama shot jalan+mobil (hukum 9)
f19 = int(TL['lines'][18]['start'] * FPS); f24e = int(TL['lines'][23]['end'] * FPS)
for f, x in (((1, MX), (f19, MX), (f24e, MX + 6.0), (FRAMES, MX + 6.0)) if avanza_jalan else []):
    avanza_jalan.location = (x, 1.0, 0); avanza_jalan.keyframe_insert('location', frame=f)
    for r in roda_jalan:
        r.rotation_euler = (0, (x - MX) / mg["R_BAN"], 0)
        r.keyframe_insert('rotation_euler', frame=f)
for _o in [avanza_jalan] + list(roda_jalan):
    if _o and _o.animation_data and _o.animation_data.action:
        for fc in all_fcurves(_o.animation_data.action):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# kedip berkala
for ci, ch in enumerate(CHARS.values()):
    for f in range(60 + ci * 41, FRAMES, 173):
        for df, v in ((-3, 0), (0, 1), (1, 1), (4, 0)):
            if 1 <= f + df <= FRAMES: key_shape(ch["eyes"], "Kedip", f + df, v)

# ---------- kamera hard cut per baris ----------
cam_data = bpy.data.cameras.new('cam_ep1s'); cam_data.lens = 42
cam_data.sensor_fit = "VERTICAL"; cam_data.sensor_height = 32; cam_data.clip_end = 400
cam = bpy.data.objects.new('cam_ep1s', cam_data); sc.collection.objects.link(cam); sc.camera = cam
def set_cam(loc, tgt, lens=42):
    cam.location = loc; cam_data.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
SHOTCAM = {}
for L in TL['lines']:
    i, sp = L['i'], L['sp']; loc = loc_of(i)
    if loc == 'pasar':
        if i == 1: spec = ((-2.25, -16.8, 2.10), (0.50, -10.8, 0.70), 32)      # hook: trio + Avanza + gapura
        elif i == 5: spec = ((-1.95, -17.0, 2.40), (0.55, -10.6, 0.75), 32)      # narator wide pasar
        elif sp == 'sopir': spec = ((-1.20, -16.0, 1.80), (0.75, -11.4, 0.70), 34)
        elif sp == 'buhaji': spec = ((-0.72, -14.3, 1.50), (-0.72, -9.45, 0.75), 40)
        elif sp == 'sinta': spec = ((-0.50, -13.4, 1.40), (-0.45, -9.5, 0.76), 44)
        else: spec = ((0.30, -13.4, 1.40), (0.02, -9.5, 0.76), 44)
    elif loc == 'jalan':
        spec = ((MX - 0.05, -4.05, 1.45), (MX - 0.05, 0.30, 0.72), 38)          # Avanza + trio di jalan hitam
    elif loc == 'mobil':
        if DASHCAM:
            # kamera di dasbor paten Claude, melihat ke kabin: sopir depan,
            # Sinta + Qennan belakang; dasbor/setir jadi foreground bawah
            # kamera sejajar dasbor + lensa lebih lebar: ruang kepala
            # lega, plafon/pilar/kaca tetap tampil sebagai bingkai di
            # atas kepala (tidak menempel/memotong rambut), karakter
            # tetap duduk di atas jok dan dasbor jadi foreground bawah.
            # Kamera DITURUNKAN ke z 1,08 (di bawah puncak atap 1,365)
            # dan dimundurkan ke MX+1,52: dari z 1,28 permukaan atas
            # atap terlihat sebagai pita putih foreground yang memotong
            # rambut penumpang depan (shot 24); dari bawah, garis
            # header atap naik jauh di atas rambut dan ruang kepala
            # terbaca jelas, kaca depan tembus pandang tetap tampil.
            spec = ((MX + 1.60, 1.00, 0.98), (MX - 0.25, 1.00, 0.96), 26)
        elif sp == 'sopir': spec = ((MX + 0.15, 4.55, 1.68), (MX + 0.05, 1.00, 0.78), 34)
        elif sp == 'sinta': spec = ((MX - 0.30, 4.55, 1.68), (MX - 0.38, 1.00, 0.78), 34)
        else: spec = ((MX - 0.62, 4.55, 1.68), (MX - 0.70, 1.00, 0.78), 34)
    elif loc == 'terminal':
        if i == 25: spec = ((TX - 0.2, -8.6, 2.0), (TX - 0.2, -2.6, 0.85), 36)  # wide terminal + angkot
        elif sp == 'petugas': spec = ((TX + 0.35, -6.6, 1.5), (TX + 0.30, -3.2, 0.80), 44)
        elif sp == 'sopir': spec = ((TX + 1.05, -6.6, 1.5), (TX + 1.05, -3.05, 0.80), 44)
        elif sp == 'sinta': spec = ((TX - 0.85, -6.5, 1.45), (TX - 0.80, -3.3, 0.80), 46)
        else: spec = ((TX + 0.05, -6.5, 1.45), (TX - 0.05, -3.3, 0.80), 46)
    elif loc == 'angkot':
        spec = ((TX - 3.95, -5.7, 1.55), (TX - 3.95, -2.15, 0.80), 42)          # naik angkot hijau
    elif loc == 'warteg':
        if sp == 'buhaji': spec = ((WX - 0.68, -3.75, 1.5), (WX - 0.68, 0.1, 0.82), 42)
        elif sp == 'sinta': spec = ((WX + 0.35, -3.35, 1.42), (WX + 0.28, -0.15, 0.82), 46)
        else: spec = ((WX - 0.05, -3.35, 1.42), (WX - 0.08, -0.15, 0.82), 46)
    else:  # gang
        if i == 42: spec = ((GX, -0.15, 1.80), (GX, 4.0, 0.78), 38)             # wide gang + rumah petak
        elif i == 45: spec = ((GX + 0.05, 0.70, 1.45), (GX - 0.02, 3.95, 0.86), 42)  # tatapan drama Sinta
        elif sp == 'sinta': spec = ((GX + 0.02, 0.80, 1.42), (GX - 0.05, 3.95, 0.85), 42)
        else: spec = ((GX - 0.02, 0.80, 1.42), (GX - 0.05, 3.95, 0.85), 42)
    SHOTCAM[i] = spec
    # FIX CUT 27 Des: key kamera di frame start persis (dulu start-6,
    # sedangkan posisi karakter pindah di a-1 -> set kosong 5 frame
    # di cut lokasi). Sekarang kamera+visibilitas+posisi semua
    # berganti di frame a yang sama.
    a = max(1, int(L['start'] * FPS))
    if loc == 'mobil':
        _ca = dx_mobil(a); _cb = dx_mobil(int(L['end'] * FPS))
        spec = ((spec[0][0] + _ca, spec[0][1], spec[0][2]),
                (spec[1][0] + _ca, spec[1][1], spec[1][2]), spec[2])
        set_cam(*spec)
        cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
        cam_data.keyframe_insert('lens', frame=a)
        set_cam((spec[0][0] + _cb - _ca, spec[0][1], spec[0][2]),
                (spec[1][0] + _cb - _ca, spec[1][1], spec[1][2]), spec[2])
        cam.keyframe_insert('location', frame=int(L['end'] * FPS))
        cam.keyframe_insert('rotation_euler', frame=int(L['end'] * FPS))
    else:
        set_cam(*spec)
        cam.keyframe_insert('location', frame=a); cam.keyframe_insert('rotation_euler', frame=a)
        cam_data.keyframe_insert('lens', frame=a)
set_cam(*SHOTCAM[45]); cam.keyframe_insert('location', frame=FRAMES); cam.keyframe_insert('rotation_euler', frame=FRAMES)
for fc in all_fcurves(cam.animation_data.action):
    for kp in fc.keyframe_points:
        # LINEAR hanya selama mobil bergerak; key b24 CONSTANT agar
        # kamera tidak meluncur ke terminal selama jeda shot24->25
        kp.interpolation = 'LINEAR' if int(TL['lines'][19]['start'] * FPS) <= kp.co.x < int(TL['lines'][23]['end'] * FPS) else 'CONSTANT'
# lensa konstan per shot (Bezier bawaan membuat zoom merambat ke shot
# berikutnya, shot 24 membesar dan header atap turun ke rambut)
if cam_data.animation_data and cam_data.animation_data.action:
    for fc in all_fcurves(cam_data.animation_data.action):
        if fc.data_path == 'lens':
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
            print('LENSA keys=' + ','.join(
                f'{int(kp.co.x)}:{kp.co.y:.0f}/{kp.interpolation}'
                for kp in fc.keyframe_points), flush=True)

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
print(f'EP1SULTAN frames={FRAMES} total={TOTAL}s mode={MODE} engine={ENGINE} objek={len(bpy.data.objects)}', flush=True)

CHAR_LOCS = {'qennan': {'pasar', 'jalan', 'mobil', 'terminal', 'angkot', 'warteg', 'gang'},
             'sinta': {'pasar', 'jalan', 'mobil', 'terminal', 'angkot', 'warteg', 'gang'},
             'sopir': {'pasar', 'jalan', 'mobil', 'terminal', 'angkot'},
             'petugas': {'terminal', 'angkot'}, 'buhaji': {'pasar', 'warteg'},
             'ibu1': {'pasar'}, 'ibu2': {'warteg'}, 'ibu3': {'gang'}}
def set_visibility(loc, i=0):
    for o in pasar_objs: o.hide_render = loc != 'pasar'
    for o in ([avanza_pasar] + list(avanza_pasar.children_recursive) if avanza_pasar else []):
        o.hide_render = loc != 'pasar'
    for o in jalan_objs: o.hide_render = loc not in ('jalan', 'mobil')
    for o in bodi_jalan:
        # kabin paten (plafon/pilar A-B-C/kaca atas) TETAP tampil di
        # framing dasbor: kamera di depan kaca depan melihat kabin
        # lewat kaca paten, atap jadi bingkai atas frame, tidak
        # menutup karakter (kaca alpha 0,55).
        o.hide_render = loc not in ('jalan', 'mobil')
    for o in interior_objs: o.hide_render = loc not in ('jalan', 'mobil')
    for o in terminal_objs: o.hide_render = loc not in ('terminal', 'angkot')
    for o in warteg_objs: o.hide_render = loc != 'warteg'
    for o in gang_objs: o.hide_render = loc != 'gang'
    for o in karung_tanah_objs: o.hide_render = not (loc == 'pasar' and i < 13)
    for o in karung_bawa_objs: o.hide_render = not (i >= 13 and loc not in ('warteg', 'gang'))
    for o in karung_warteg_objs: o.hide_render = loc != 'warteg'
    for o in hp_objs: o.hide_render = not (loc == 'gang' and i >= 43)
    for o in amplop_objs: o.hide_render = not (loc == 'gang' and i == 42)
    for name, ch in CHARS.items():
        tampil = loc in CHAR_LOCS[name] and not (name == 'buhaji' and loc == 'pasar' and i < 14)
        for o in [ch["rig"]] + list(ch["rig"].children_recursive):
            o.hide_render = not tampil
    for o in celemek_buhaji:
        o.hide_render = not (loc == 'warteg' or (loc == 'pasar' and i >= 14))
    for k, o in enumerate(ibu_extra):
        o.hide_render = loc != ('pasar' if k < 2 else 'warteg' if k < 4 else 'gang')
def shot_pada_frame(f):
    # shot aktif = baris terakhir yang start-nya <= f (jeda antar-shot
    # tetap menampilkan set shot sebelumnya sampai frame start shot
    # berikutnya; visibilitas berganti persis di frame start, selaras
    # key kamera + posisi karakter). Aman untuk chunk yang mulai di
    # tengah jeda: visibilitas selalu dipasang, tidak mewarisi default.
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
    samples = int(os.environ.get('EP1_SAMPLES', '6'))
    if ENGINE == 'CYCLES': sc.cycles.samples = samples
    else: sc.eevee.taa_render_samples = samples
    times = []
    _only = [int(x) for x in os.environ.get('EP1_ONLY', '').split(',') if x]
    for L in TL['lines']:
        if _only and L['i'] not in _only: continue
        f = int((L['start'] + min(0.9, L['dur'] * 0.4)) * FPS)
        sc.frame_set(f)
        probe = {nm: round(CHARS[nm]["mouth"][0].data.shape_keys.key_blocks["MulutBuka"].value, 2)
                  for nm in ('qennan', 'sinta', 'sopir', 'buhaji', 'petugas')}
        print(f"PROBE shot{L['i']:02d} {loc_of(L['i'])} sp={L['sp']} mulut={probe}", flush=True)
        set_visibility(loc_of(L['i']), L['i'])
        times.append(render_still(f"{OUT}/stills/shot-{L['i']:02d}.png", f))
    print(f"EP1SULTAN STILLS DONE rata2={sum(times)/len(times):.1f}s/frame min={min(times):.1f} max={max(times):.1f}", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep1-sultan.blend")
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
    print(f'EP1SULTAN ANIM DONE {s}-{e}', flush=True)
elif MODE == 'frames':
    # uji still frame persis: frames f1,f2,... OUTDIR [SAMPLES]
    # visibilitas sama persis jalur anim; probe skala/kamera per frame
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
                  for nm in ('qennan', 'sinta', 'sopir')}
        _pos = {nm: tuple(round(v, 2) for v in CHARS[nm]["rig"].location)
                for nm in ('qennan', 'sinta', 'sopir')}
        print(f"PROBE_FRAME f{f} shot{_L['i']:02d} {loc_of(_L['i'])} skala={_skala} "
              f"lensa={cam_data.lens:.2f} "
              f"pos={_pos} cam={tuple(round(v, 2) for v in cam.location)} "
              f"lampu={tuple(round(v, 2) for v in face_light.location)} "
              f"energy={face_light.data.energy:.0f}", flush=True)
        render_still(os.path.join(outdir, f"f{f:05d}.png"), f)
    print(f'EP1SULTAN FRAMES DONE {_frames}', flush=True)
elif MODE == 'save':
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/ep1-sultan.blend"); print('EP1SULTAN SAVED', flush=True)
