#!/usr/bin/env python3
"""Episode 6 Misteri Jam 12 Desa Sei Rotan: Sumur Tua yang Berbisik.
41 shot timeline.json @24fps 720x1280 (upscale 1440x2560 assemble).
Setup/kamera/pose dari still_episode6.py yang diaudit bersih anti-tembus
(papan sumur TIDAK ada). Dialog Bima/Pak Joyo saling berhadapan lip-sync
envelope VO asli tertanam; narasi mulut tertutup; tertawa tangan atas
perut goyang mulut berlubang lidah tanpa gigi/blush; jalan melangkah
nyata kontinu; siku polos; hijab bentuk pertama; hukum dunia 10 poin.
Mode: render S E OUT [samples] [lebar] | qa OUT SAMPLES LEBAR FRAME...
      audit | total
"""
import json, math, os, sys
import bpy
from mathutils import Vector
BASE = os.path.dirname(os.path.abspath(__file__))
for _p in (BASE, os.path.dirname(BASE),
           os.path.expanduser("~/workspace/desa-tetap/horor-sei-rotan"),
           os.path.expanduser("~/workspace/desa-tetap")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import gaya_asalmula as G
import aset_episode6
try:
    import anti_tembus as AT
except Exception:
    AT = None

FPS = 24
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.render.use_persistent_data = False
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.05
scene.cycles.use_light_tree = False
scene.cycles.max_bounces = 3
scene.cycles.transparent_max_bounces = 6
scene.cycles.use_denoising = True
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

# --- migrasi stick polos + hijab bangun ulang (warisan Ep5) ---
def _migrasi_stick_polos():
    diganti = 0
    for root in [o for o in bpy.data.objects
                 if o.name.startswith("AM_") and o.parent is None]:
        nama = [c.name.split('.')[0] for c in root.children_recursive]
        berjilbab = any('jilbab' in n for n in nama)
        for side, sx in (("kiri", -1), ("kanan", 1)):
            for jenis, pangkal_n, pivot_n in (
                    ("lengan", "lengan_" + side, "siku_" + side),
                    ("kaki", "kaki_" + side, "lutut_" + side)):
                pangkal = pivot = None
                for c in root.children_recursive:
                    base = c.name.split('.')[0]
                    if base == pangkal_n: pangkal = c
                    elif base == pivot_n: pivot = c
                if not pangkal or not pivot: continue
                lama = [c for c in pangkal.children
                        if c.name.split('.')[0] == jenis + "_stick"]
                if not lama: continue
                for o in lama: bpy.data.objects.remove(o, do_unlink=True)
                if jenis == "lengan":
                    G.stick_sendi("lengan_stick", pangkal, pivot,
                                  -0.14 if berjilbab else 0.03, -0.56,
                                  0.027, 0.024, x_atas=0.0, x_bawah=0.02 * sx)
                else:
                    G.stick_sendi("kaki_stick", pangkal, pivot,
                                  0.02, -0.545, 0.028, 0.025)
                diganti += 1
    for o in [x for x in bpy.data.objects if 'stick' in x.name
              and any(m.type == 'HOOK' for m in x.modifiers)]:
        pangkal = o.parent
        pivot = [m.object for m in o.modifiers
                 if m.type == 'HOOK' and m.object][0]
        jenis = 'lengan' if 'lengan' in o.name else 'kaki'
        sx = -1 if 'kiri' in pivot.name else 1
        bpy.data.objects.remove(o, do_unlink=True)
        if pangkal and pivot:
            if jenis == 'lengan':
                G.stick_sendi('lengan_stick', pangkal, pivot, 0.03,
                              -0.56, 0.027, 0.024, x_bawah=0.02 * sx)
            else:
                G.stick_sendi('kaki_stick', pangkal, pivot, 0.02,
                              -0.545, 0.028, 0.025)
            diganti += 1
    sisa = sum(1 for o in bpy.data.objects if 'stick' in o.name
               and any(m.type == 'HOOK' for m in o.modifiers))
    print(f"MIGRASI_STICK_POLOS diganti={diganti} hook_tersisa={sisa}", flush=True)
    return sisa
HOOK_TERSISA = _migrasi_stick_polos()

def _bangun_ulang_hijab():
    n = 0
    for root in [o for o in bpy.data.objects
                 if o.parent is None and o.name.startswith("AM_")]:
        lama = [c for c in root.children_recursive
                if c.name.split('.')[0] in ("jilbab", "jilbab_dada")]
        if not lama: continue
        mat = None
        for c in lama:
            if c.type == 'MESH' and c.data.materials:
                mat = c.data.materials[0]; break
        for c in lama: bpy.data.objects.remove(c, do_unlink=True)
        d = G._parts(root)
        G.buat_jilbab(d["kepala"], d["badan"], root.name, mat)
        G.pasang_driver_jilbab(root); n += 1
    print(f"HIJAB_DIBANGUN_ULANG pemakai={n}", flush=True)
    return n
HIJAB_N = _bangun_ulang_hijab()

# --- rampingkan seperti still_episode6 ---
AKTOR = {"AM_pak_joyo", "AM_anak_bima", "AM_wiryo", "AM_sari",
         "AM_anak_sinta", "AM_darto", "AM_lastri"}
_lindung = set()
for _o in bpy.data.objects:
    if _o.parent is None and (_o.name in AKTOR or _o.name.startswith("HANTU_")):
        _lindung.add(_o.name)
        _lindung.update(c.name for c in _o.children_recursive)
_hapus = []
for o in list(bpy.data.objects):
    if o.parent is None and o.name.startswith("AM_") and o.name not in AKTOR:
        _hapus += [o] + list(o.children_recursive)
    elif o.type == 'MESH' and o.name not in _lindung and not o.name.startswith(
            ("AM_", "HANTU_", "tanah", "jalan", "aspal", "marka",
             "garis", "pohon", "semak", "setapak", "air_saluran",
             "dasar_saluran", "pematang_saluran", "los_")):
        q = o.matrix_world.translation
        if not (-14.5 <= q.x <= 4.5 and -28.5 <= q.y <= -10.5):
            _hapus.append(o)
for x in _hapus:
    try: bpy.data.objects.remove(x, do_unlink=True)
    except ReferenceError: pass
print("DIRAMPINGKAN", len(_hapus), flush=True)

for _m in bpy.data.materials:
    if not _m.use_nodes: continue
    _bs = [n for n in _m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
    if not _bs: continue
    for _n in list(_m.node_tree.nodes):
        if _n.type == 'TEX_IMAGE' and _n.image and not _n.image.packed_file:
            if not os.path.exists(bpy.path.abspath(_n.image.filepath)):
                for _l in list(_m.node_tree.links):
                    if _l.from_node == _n:
                        _m.node_tree.links.remove(_l)
                _bs[0].inputs["Base Color"].default_value = (*G.C((0.46, 0.32, 0.20)), 1)

aset = aset_episode6.build()
PAPAN = [o.name for o in bpy.data.objects if "papan" in o.name.lower()
         and o.name.startswith("HE6_")]
print("PAPAN_SUMUR_HE6", PAPAN, flush=True)
for _o in list(bpy.data.objects):
    if _o.parent is None and _o.name.startswith(
            ("HE_", "HE2_", "HE3_", "HE4_", "HE5_", "DS_", "WL_",
             "BL_", "BL2_", "KJ3_", "MB", "RM_")) \
            and _o.name not in ("RM_pos_ronda", "RM_kentongan"):
        for x in [_o] + list(_o.children_recursive):
            x.hide_render = True
for _o in bpy.data.objects:
    if _o.name.startswith(("RM_lampu_jalan", "RM_bohlam_jalan",
                           "RM_kap_lampu", "RM_lengan_lampu",
                           "palang_tiang_listrik", "penyangga_palang_listrik",
                           "klem_tiang_listrik", "papan_nomor_tiang_listrik",
                           "batang_tiang_listrik", "kabel", "isolator",
                           "meter_listrik", "trafo")):
        _o.hide_render = True
    if _o.type == 'ARMATURE': _o.hide_render = True
    if _o.name.split('.')[0].startswith('celana_jahitan'): _o.hide_render = True
    if _o.name.split('.')[0] == "gigi" or "blush" in _o.name.lower():
        _o.hide_render = True
_tanah = bpy.data.objects.get("tanah_desa")
if _tanah and _tanah.data.materials:
    _tanah.data.materials[0] = G.mat_grass()

w = scene.world or bpy.data.worlds.new("World")
scene.world = w; w.use_nodes = True
def dunia_gradasi(atas, bawah, kuat):
    w.node_tree.nodes.clear()
    tc = w.node_tree.nodes.new('ShaderNodeTexCoord')
    sep = w.node_tree.nodes.new('ShaderNodeSeparateXYZ')
    ramp = w.node_tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = -0.02
    ramp.color_ramp.elements[0].color = (*bawah, 1)
    ramp.color_ramp.elements[1].position = 0.38
    ramp.color_ramp.elements[1].color = (*atas, 1)
    bg = w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs[1].default_value = kuat
    out = w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(tc.outputs["Normal"], sep.inputs[0])
    w.node_tree.links.new(sep.outputs["Z"], ramp.inputs[0])
    w.node_tree.links.new(ramp.outputs[0], bg.inputs[0])
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])

matahari = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN': matahari = o
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.name.startswith(("AM_", "HE6_", "HANTU_")):
        p = o.matrix_world.translation
        if (p.x + 5) ** 2 + (p.y + 19) ** 2 > 42 ** 2:
            o.hide_render = True

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
lampu_adegan = cahaya("HE6_lampu_adegan", (-3, -21, 3), 45)
lampu_pos = cahaya("HE6_lampu_pos_nyata", (-3.85, -16.5, 2.25), 30)
lampu_jalan = cahaya("HE6_lampu_jalan_nyata", (-2.7, -20.0, 3.15), 26)
lampu_tungku = cahaya("HE6_lampu_tungku", (-3.02, -17.85, 1.05), 0, (1.0, 0.5, 0.2))
lampu_sumur = cahaya("HE6_lampu_mulut_sumur", (-6.35, -19.15, 1.85), 0, (1.0, 0.80, 0.52))
lampu_kentongan = cahaya("HE6_lampu_kentongan", (-3.55, -15.15, 2.05), 0, (1.0, 0.72, 0.40))
lampu_hantu = cahaya("HE6_lampu_hantu", (-8.6, -21.6, 1.7), 0, (0.62, 0.78, 1.0))
for _l in (lampu_adegan, lampu_pos, lampu_jalan, lampu_sumur,
           lampu_kentongan, lampu_hantu):
    _l.data.use_shadow = False
_kent = bpy.data.objects.get("RM_kentongan")
_kroot = None
if _kent:
    _kent.scale = (0.145, 0.145, 0.66)
    _kent.data.materials.clear()
    _kent.data.materials.append(aset_episode6.KAYU_MUDA)
    _kroot = G.empty("HE6_kentongan_detail", None, (-3.9, -15.65, 0))
    for _kz in (1.28, 1.55, 1.82):
        G.cyl("HE6_kentongan_pita", _kroot, (0, 0, _kz), 0.152, 0.045,
              aset_episode6.KAYU_GELAP)
    aset_episode6.tube("HE6_kentongan_tali", _kroot, (0, 0, 1.88),
                       (0, 0, 2.32), 0.018, aset_episode6.TALI)
    aset_episode6.tube("HE6_pemukul_kentongan", _kroot, (0.20, 0.10, 1.95),
                       (0.34, 0.16, 1.42), 0.026, aset_episode6.KAYU_MUDA)
    G.sphere("HE6_pemukul_kepala", _kroot, (0.20, 0.10, 1.98),
             (0.055, 0.055, 0.055), aset_episode6.KAYU, 12)
KENT_AWAL = tuple(_kent.location) if _kent else None
_bulan_mat = aset_episode6.M("HE6_Bulan", (0.96, 0.97, 0.92), 0.6, emit=1.6)
bulan = G.sphere("HE6_bulan", None, (-34, -6, 21), (1.5, 1.5, 1.5), _bulan_mat, 24)
_bintang_mat = aset_episode6.M("HE6_Bintang", (1, 1, 1), 0.5, emit=2.2)
bintang = G.empty("HE6_bintang", None, (0, 0, 0))
for _i in range(70):
    _a = -2.6 + (_i * 0.618) % 2.2
    _z = 10 + (_i * 37 % 17)
    G.sphere("HE6_bintang_titik", bintang,
             (42 * math.sin(_a), -19.6 + 42 * math.cos(_a) * 0.55, _z),
             (0.09, 0.09, 0.09), _bintang_mat, 6)

def malam(flicker=0.0):
    dunia_gradasi((0.004, 0.010, 0.055), (0.045, 0.065, 0.19), 1.10)
    if matahari:
        matahari.data.energy = 1.25; matahari.data.color = (0.55, 0.68, 1.0)
        matahari.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized().to_track_quat("-Z", "Y").to_euler()
    lampu_pos.data.energy = 30 * (1 + flicker); lampu_jalan.data.energy = 26
    bulan.hide_render = bintang.hide_render = False
    lampu_kentongan.data.energy = 16; lampu_sumur.data.energy = 10
    lampu_hantu.data.energy = 0
def magrib():
    dunia_gradasi((0.10, 0.18, 0.52), (0.99, 0.42, 0.16), 1.15)
    if matahari:
        matahari.data.energy = 2.0; matahari.data.color = (1.0, 0.58, 0.30)
        matahari.rotation_euler = Vector((-0.9, -0.25, -0.28)).normalized().to_track_quat("-Z", "Y").to_euler()
    lampu_pos.data.energy = 18; lampu_jalan.data.energy = 14
    bulan.hide_render = bintang.hide_render = True
    lampu_kentongan.data.energy = 10; lampu_sumur.data.energy = 8
    lampu_hantu.data.energy = 0
def pagi():
    dunia_gradasi((0.22, 0.52, 1.0), (0.92, 0.78, 0.52), 0.9)
    if matahari:
        matahari.data.energy = 2.9; matahari.data.color = (1.0, 0.88, 0.66)
        matahari.rotation_euler = Vector((-0.55, 0.3, -0.8)).normalized().to_track_quat("-Z", "Y").to_euler()
    lampu_pos.data.energy = 0; lampu_jalan.data.energy = 0
    bulan.hide_render = bintang.hide_render = True
    lampu_kentongan.data.energy = 0; lampu_sumur.data.energy = 6
    lampu_hantu.data.energy = 0

def ambil(nama):
    o = bpy.data.objects.get("AM_" + nama); assert o, nama; return o
joyo = ambil("pak_joyo"); bima = ambil("anak_bima"); wiryo = ambil("wiryo")
sari = ambil("sari"); sinta = ambil("anak_sinta"); darto = ambil("darto")
lastri = ambil("lastri")
SEMUA_AM = [o for o in bpy.data.objects if o.name.startswith("AM_") and o.parent is None]
pocong = bpy.data.objects.get("HANTU_pocong")
kunti = bpy.data.objects.get("HANTU_kuntilanak")
AKTOR_MAP = {"pak_joyo": joyo, "anak_bima": bima, "wiryo": wiryo,
             "sari": sari, "anak_sinta": sinta, "darto": darto, "lastri": lastri}

def tampil_root(root, on):
    if root is None: return
    for x in [root] + list(root.children_recursive):
        if x.name.startswith("wajah_"): continue
        x.hide_render = not on
def tampil(daftar):
    for i, o in enumerate(SEMUA_AM):
        tampil_root(o, o in daftar)
        if o not in daftar: o.location = (-30 + i * 3.0, -70, 0)
def taruh(root, x, y, rotdeg, z=0.02):
    root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(rotdeg))
def hadap_deg(x, y, tx, ty):
    return math.degrees(math.atan2(tx - x, -(ty - y)))
def atur_timba(tz=None, tanah_di=None):
    timba, tali = aset["timba"], aset["tali_timba"]
    if tanah_di is not None:
        timba.location = tanah_di; ujung = 1.28
    else:
        timba.location = (0, 0, tz); ujung = tz + 0.42
    panjang = 2.02 - ujung
    tali.location = (0, 0, ujung + panjang / 2)
    tali.scale = (0.016, 0.016, panjang)
def aset_tampil(gelembung=False, pakan=False, air_naik=False, saluran_naik=False,
                jejak=False, masak=False, alat=False, lele=True,
                pocong_on=False, kunti_on=False, keranjang_di=None,
                panen_di=None, timba_z=1.06, timba_tanah=None):
    tampil_root(aset["gelembung"], gelembung)
    tampil_root(aset["pakan"], pakan)
    tampil_root(aset["air_naik"], air_naik)
    tampil_root(aset["air_normal"], not air_naik)
    tampil_root(aset["saluran_naik"], saluran_naik)
    tampil_root(aset["jejak_basah"], jejak)
    tampil_root(aset["masak"], masak)
    tampil_root(aset["alat_bersih"], alat)
    tampil_root(aset["lele_sumur"], lele)
    aset["lele_sumur"].location = (aset_episode6.SX, aset_episode6.SY,
        (aset_episode6.AIR_NAIK_Z - aset_episode6.AIR_Z) if air_naik else 0)
    tampil_root(pocong, pocong_on); tampil_root(kunti, kunti_on)
    if not pocong_on and pocong: pocong.location = (-40, -70, 0)
    if not kunti_on and kunti: kunti.location = (-36, -70, 0)
    tampil_root(aset["keranjang"], keranjang_di is not None)
    if keranjang_di:
        aset["keranjang"].location = keranjang_di
        aset["keranjang"].scale = (0.82, 0.82, 0.82)
    tampil_root(aset["ember_panen"], panen_di is not None)
    if panen_di: aset["ember_panen"].location = panen_di
    atur_timba(timba_z, timba_tanah)
    lampu_tungku.data.energy = 9 if masak else 0
    # kentongan kembali ke posisi still kecuali scene 10 menggesernya
    if _kent and KENT_AWAL:
        _kent.location = KENT_AWAL
    if _kroot: _kroot.location = (-3.9, -15.65, 0)
    lampu_kentongan.location = (-3.55, -15.15, 2.05)

def tertawa_tangan_atas(root, t):
    G.gerak_tertawa(root, t)
    d = G._parts(root)
    g = math.sin(t * 2 * math.pi * 2.6)
    d["lengan_kiri"].rotation_euler = (math.radians(-32 + 6 * g), math.radians(160), 0)
    d["lengan_kanan"].rotation_euler = (math.radians(-32 - 6 * g), math.radians(-160), 0)
    d["badan"].scale = (1.14 + 0.03 * g, 1.14 + 0.03 * g, 0.92 - 0.03 * g)
    d["kepala"].rotation_euler = (math.radians(-16 + 5 * g), 0, math.radians(6))

cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam
def bidik(pos, target, lens=42, energi=45, u=0.0):
    # dolly-in halus 7% berhenti di 75% shot (hard cut antar shot)
    k = min(u / 0.75, 1.0); k = k * k * k * (k * (k * 6 - 15) + 10)
    p = tuple(pos[i] + (target[i] - pos[i]) * 0.07 * k for i in range(3))
    cam.location = p; cam.data.lens = lens
    cam.rotation_euler = (Vector(target) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    lampu_adegan.location = (p[0] * 0.55 + target[0] * 0.45,
                             p[1] * 0.55 + target[1] * 0.45,
                             max(p[2], target[2]) + 1.5)
    lampu_adegan.data.energy = energi

# ---------- timeline + envelope ----------
def _timeline():
    for cand in (os.path.join(BASE, "timeline.json"),):
        if os.path.exists(cand):
            return json.load(open(cand))
    raise RuntimeError("timeline.json tidak ada")
TL = _timeline(); SHOTS_TL = TL["shots"]; TOTAL = TL["total_frame"]
_ENVELOPE_TERTANAM = {'anak_bima': [[416, '54300000000000345344365643624434335565540'], [1709, '14555445999997867851']], 'pak_joyo': [[1513, '002566626655201466211265572674234348346520000000000017535637511225874334224348743320000000188537757644442023421000'], [1824, '352000000000000040956741823443476720']]}
def _envelope():
    for cand in (os.path.join(BASE, "qa", "envelope_lipsync.json"),
                 os.path.join(BASE, "envelope_lipsync.json")):
        if os.path.exists(cand):
            return json.load(open(cand)), cand
    return _ENVELOPE_TERTANAM, "tertanam"
ENV, ENV_SRC = _envelope()
def amp(nama, frame):
    for mulai, digit in ENV.get(nama, ()):
        if mulai <= frame < mulai + len(digit):
            return int(digit[frame - mulai]) / 9.0
    return 0.0

# ---------- animasi aset hidup ----------
_GELEM_AWAL = [(c, tuple(c.location), tuple(c.scale)) for c in aset["gelembung"].children_recursive
               if c.type == 'MESH']
_LELE_AWAL = [(c, tuple(c.location), tuple(c.rotation_euler))
              for c in aset["lele_sumur"].children if c.name.startswith("HE6_lele")]
_PAKAN_AWAL = [(c, tuple(c.location)) for c in aset["pakan"].children_recursive
               if c.type == 'MESH'] if "pakan" in aset else []
def aset_anim(t, kentongan_ayun=0.0):
    for i, (c, loc, sk0) in enumerate(_GELEM_AWAL):
        ph = (t * 0.55 + i * 0.23) % 1.0
        c.location = (loc[0] + 0.02 * math.sin(t * 3 + i), loc[1],
                      loc[2] - 0.16 + 0.30 * ph)
        s = 0.75 + 0.45 * ph
        c.scale = (sk0[0] * s, sk0[1] * s, sk0[2] * s)
    for i, (c, loc, rot) in enumerate(_LELE_AWAL):
        c.location = (loc[0] + 0.05 * math.sin(t * 1.7 + i * 1.9),
                      loc[1] + 0.04 * math.cos(t * 1.4 + i),
                      loc[2] + 0.035 * math.sin(t * 2.6 + i * 2.2))
        c.rotation_euler = (rot[0], rot[1], rot[2] + 0.16 * math.sin(t * 2.1 + i))
    for i, (c, loc) in enumerate(_PAKAN_AWAL):
        ph = (t * 0.8 + i * 0.31) % 1.0
        c.location = (loc[0], loc[1], loc[2] - 0.55 * ph)
    if _kent and kentongan_ayun:
        _kent.rotation_euler = (0.22 * math.sin(t * 2 * math.pi * 1.75) * kentongan_ayun, 0, 0)
    elif _kent:
        _kent.rotation_euler = (0.03 * math.sin(t * 1.3), 0, 0)
    if lampu_tungku.data.energy:
        lampu_tungku.data.energy = 9 + 2.5 * math.sin(t * 11) + 1.5 * math.sin(t * 23)

# ---------- adegan (dari still, t=detik global, u=0..1 shot) ----------
def adegan01(sid, t, u):
    malam(flicker=0.10 * math.sin(t * 17) if sid.startswith("01b") else 0)
    tampil([bima, wiryo]); aset_tampil(pocong_on=True, lele=False,
                                       gelembung=sid.startswith("01b"))
    taruh(pocong, -8.35, -19.75, hadap_deg(-8.35, -19.75, -0.5, -24.9), 0.02)
    pocong.scale = (1.22, 1.22, 1.22); G.gerak_pocong(pocong, t)
    pocong.location.z = 0.02 + 0.10 * abs(math.sin(t * math.pi * 1.4))
    lampu_hantu.location = (-7.65, -19.15, 1.9); lampu_hantu.data.energy = 28
    if sid.startswith("01c"):
        taruh(bima, -2.35, -22.85, hadap_deg(-2.35, -22.85, -6.9, -19.6))
        G.gerak_kaget(bima, t); taruh(wiryo, -3.60, -21.65, hadap_deg(-3.6, -21.65, -6.9, -19.6))
        G.gerak_menunjuk(wiryo, t, "kaget")
        bidik((-0.6, -26.2, 2.6), (-5.9, -19.9, 0.9), 30, 50, u)
    elif sid.startswith("01b"):
        taruh(bima, -2.35, -22.85, hadap_deg(-2.35, -22.85, -0.1, -25.4))
        G.gerak_menunjuk(bima, t, "kaget")
        taruh(wiryo, -3.60, -21.65, hadap_deg(-3.6, -21.65, -0.6, -25.0))
        G.gerak_kaget(wiryo, t)
        bidik((-0.1, -25.6, 2.3), (-5.2, -19.4, 1.05), 32, 54, u)
    else:
        taruh(bima, -2.35, -22.85, hadap_deg(-2.35, -22.85, -0.1, -25.4))
        G.gerak_menunjuk(bima, t, "kaget")
        taruh(wiryo, -3.60, -21.65, hadap_deg(-3.6, -21.65, -0.6, -25.0))
        G.gerak_kaget(wiryo, t)
        bidik((-0.30, -25.35, 1.80), (-5.70, -20.45, 1.10), 33, 54, u)

def adegan02(sid, t, u):
    malam(); tampil([bima])
    banyak = sid.startswith(("02d", "02e"))
    aset_tampil(gelembung=True, lele=False, timba_z=0.70 + 0.12 * math.sin(t * 1.2))
    lampu_sumur.data.energy = 30 if banyak else 26
    mundur = 0.35 * u if sid.startswith("02c") else 0.0
    bx, by = -5.05 + mundur * 0.7, -21.45 - mundur
    taruh(bima, bx, by, hadap_deg(bx, by, -3.2, -24.2))
    if sid.startswith("02c"):
        G.gerak_jalan(bima, t, langkah_per_detik=0.8, expr="kaget")
    else:
        G.gerak_kaget(bima, t)
    if sid.startswith(("02a", "02d")):
        bidik((-3.55, -23.85, 2.40), (-6.75, -19.85, 0.62), 37, 58, u)
    elif sid.startswith("02e"):
        bidik((-3.3, -23.9, 3.1), (-6.8, -19.75, 0.62), 36, 60, u)
    else:
        bidik((-3.55, -23.85, 2.40), (-6.75, -19.85, 0.62), 36, 58, u)

def adegan03(sid, t, u, frame):
    malam(); tampil([wiryo, sari, bima])
    aset_tampil(kunti_on=not sid.startswith("03d"), pocong_on=sid.startswith("03d"),
                lele=False, gelembung=True)
    taruh(kunti, -8.55, -17.85, hadap_deg(-8.55, -17.85, -1.4, -24.2),
          0.45 + 0.08 * math.sin(t * 1.8))
    kunti.scale = (1.10, 1.10, 1.10); G.gerak_kuntilanak(kunti, t)
    if pocong:
        taruh(pocong, -8.35, -19.75, hadap_deg(-8.35, -19.75, -0.5, -24.9), 0.02)
        pocong.scale = (1.22, 1.22, 1.22); G.gerak_pocong(pocong, t)
    lampu_hantu.location = (-7.9, -18.6, 1.9); lampu_hantu.data.energy = 18
    taruh(wiryo, -4.15, -20.95, hadap_deg(-4.15, -20.95, -1.2, -24.6))
    taruh(sari, -5.25, -21.60, hadap_deg(-5.25, -21.60, -2.2, -24.8))
    if sid.startswith("03c"):
        # dialog Bima -> Wiryo saling berhadapan
        taruh(bima, -3.25, -21.85, hadap_deg(-3.25, -21.85, -4.15, -20.95))
        taruh(wiryo, -4.15, -20.95, hadap_deg(-4.15, -20.95, -3.25, -21.85))
        G.gerak_bicara(bima, t, amp=amp("anak_bima", frame))
        G.gerak_kaget(wiryo, t); G.gerak_kaget(sari, t)
        bidik((-0.7, -22.7, 1.9), (-4.4, -20.95, 1.0), 36, 56, u)
        return
    if sid.startswith("03b"):
        bx = -3.6 + 0.45 * u; by = -20.9 - 0.75 * u
        taruh(bima, bx, by, hadap_deg(bx, by, -6.9, -19.6))
        G.gerak_jalan(bima, t, langkah_per_detik=1.0, expr="kaget")
    else:
        taruh(bima, -3.25, -21.85, hadap_deg(-3.25, -21.85, -0.6, -25.0))
        G.gerak_kaget(bima, t)
    G.gerak_menunjuk(wiryo, t, "kaget"); G.gerak_kaget(sari, t)
    bidik((-1.05, -24.45, 1.90), (-5.75, -19.95, 1.00), 34, 52, u)

def adegan04(sid, t, u):
    magrib(); tampil([joyo])
    # jalur jalan kontinu 04b->04c->04d
    jalur = {"04b": ((-3.4, -22.9), (-4.2, -21.9)),
             "04c": ((-4.2, -21.9), (-4.7, -21.2)),
             "04d": ((-4.7, -21.2), (-5.05, -20.95))}
    key = sid[:3]
    if key in jalur:
        (x1, y1), (x2, y2) = jalur[key]
        x, y = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
        taruh(joyo, x, y, hadap_deg(x, y, x2 + (x2 - x1), y2 + (y2 - y1)))
        # hadap 3/4 kamera sambil arah jalan terbaca
        joyo.rotation_euler.z += math.radians(28)
        G.gerak_jalan(joyo, t, langkah_per_detik=1.0, expr="senyum")
        aset_tampil(lele=False, keranjang_di=(x + 0.55, y - 0.35, 0.25 + 0.04 * math.sin(t * math.pi * 2)))
    else:
        taruh(joyo, -4.85, -21.05, hadap_deg(-4.85, -21.05, -3.1, -24.4))
        G.gerak_diam_hidup(joyo, t, "senyum")
        aset_tampil(lele=False, keranjang_di=(-5.55, -21.35, 0.0))
    if sid.startswith("04c"):
        bidik((-1.9, -24.6, 1.7), (-4.9, -21.2, 0.85), 38, 54, u)
    elif sid.startswith("04d"):
        bidik((-2.5, -24.3, 2.0), (-5.9, -20.2, 0.9), 36, 52, u)
    elif sid.startswith("04b"):
        bidik((-2.75, -24.05, 1.80), (-5.85, -20.05, 0.98), 36, 50, u)
    else:
        bidik((-2.75, -24.05, 1.80), (-5.85, -20.05, 0.98), 36, 50, u)

def adegan05(sid, t, u):
    magrib(); tampil([joyo, bima])
    aset_tampil(pakan=True, gelembung=True,
                keranjang_di=(-4.95, -21.05, 0.0), timba_z=1.62)
    lampu_sumur.data.energy = 42
    taruh(joyo, -5.35, -20.35, hadap_deg(-5.35, -20.35, -3.4, -23.4))
    G.gerak_menunjuk(joyo, t, "senyum")  # tangan tabur pakan berdenyut
    taruh(bima, -5.15, -21.60, hadap_deg(-5.15, -21.60, -3.5, -24.4))
    G.gerak_menunjuk(bima, t, "kaget")
    if sid.startswith("05c"):
        bidik((-3.7, -23.4, 3.0), (-6.75, -19.8, 0.62), 40, 62, u)
    elif sid.startswith("05b"):
        bidik((-2.9, -24.4, 2.6), (-6.3, -19.9, 0.8), 35, 58, u)
    else:
        bidik((-3.35, -24.15, 2.90), (-6.70, -19.75, 0.65), 37, 60, u)

def adegan06(sid, t, u, frame):
    pagi(); tampil([joyo, bima])
    aset_tampil(gelembung=True, pakan=sid.startswith("06c"), timba_z=1.62)
    lampu_sumur.data.energy = 34
    taruh(joyo, -5.70, -18.55, hadap_deg(-5.70, -18.55, -5.70, -20.85))
    taruh(bima, -5.70, -20.85, hadap_deg(-5.70, -20.85, -5.70, -18.55))
    if sid.startswith("06a"):
        G.gerak_menunjuk(joyo, t, "senyum"); G.gerak_kaget(bima, t)
        bidik((-2.2, -22.6, 3.0), (-6.5, -19.7, 0.7), 38, 58, u)
    else:
        G.gerak_bicara(joyo, t, amp=amp("pak_joyo", frame))
        kj = G._parts(joyo)["kepala"]
        kj.rotation_euler = (kj.rotation_euler.x, 0, math.radians(24))
        G.gerak_diam_hidup(bima, t, "senyum")
        kb = G._parts(bima)["kepala"]
        kb.rotation_euler = (kb.rotation_euler.x, 0, math.radians(-24))
        bidik((-0.55, -19.70, 2.75), (-6.20, -19.68, 0.85), 33, 58, u)

def adegan07(sid, t, u, frame):
    pagi(); tampil([bima, joyo]); aset_tampil(gelembung=True)
    lampu_sumur.data.energy = 20
    taruh(bima, -5.40, -20.95, hadap_deg(-5.40, -20.95, -3.3, -23.8))
    taruh(joyo, -5.90, -18.85, hadap_deg(-5.90, -18.85, -4.8, -21.6))
    if sid.startswith("07a"):
        G.gerak_menunjuk(bima, t, "kaget"); G.gerak_diam_hidup(joyo, t, "senyum")
        bidik((-3.0, -23.9, 2.4), (-6.4, -19.8, 0.8), 37, 54, u)
    elif sid.startswith("07b"):
        bx = -4.7 - 0.6 * u; by = -21.6 + 0.55 * u
        taruh(bima, bx, by, hadap_deg(bx, by, -6.9, -19.6))
        G.gerak_jalan(bima, t, langkah_per_detik=0.9, expr="senyum")
        G.gerak_diam_hidup(joyo, t, "senyum")
        bidik((-2.8, -23.65, 1.90), (-6.15, -19.85, 0.98), 35, 54, u)
    elif sid.startswith("07c"):
        G.gerak_bicara(bima, t, amp=amp("anak_bima", frame) or 0.7)
        G.gerak_diam_hidup(joyo, t, "senyum")
        bidik((-3.4, -23.6, 2.1), (-6.2, -20.0, 0.95), 38, 56, u)
    elif sid.startswith("07d"):
        G.gerak_kaget(bima, t); G.gerak_diam_hidup(joyo, t, "senyum")
        bidik((-3.2, -23.8, 2.6), (-6.6, -19.85, 0.75), 37, 54, u)
    else:  # 07e dialog Joyo -> Bima lalu tertawa
        taruh(joyo, -5.90, -18.85, hadap_deg(-5.90, -18.85, -5.40, -20.95))
        taruh(bima, -5.40, -20.95, hadap_deg(-5.40, -20.95, -5.90, -18.85))
        if u < 0.55:
            G.gerak_bicara(joyo, t, amp=amp("pak_joyo", frame))
            G.gerak_diam_hidup(bima, t, "senyum")
        else:
            tertawa_tangan_atas(joyo, t); tertawa_tangan_atas(bima, t + 0.3)
        bidik((-2.8, -23.65, 1.90), (-6.15, -19.85, 0.98), 35, 54, u)

def adegan08(sid, t, u):
    magrib(); tampil([joyo, wiryo, sari, bima])
    aset_tampil(masak=True, panen_di=(-4.60, -18.35, 0.0), lele=False)
    lampu_kentongan.data.energy = 30
    taruh(joyo, -4.25, -18.85, hadap_deg(-4.25, -18.85, -2.0, -21.0))
    taruh(wiryo, -1.70, -19.75, hadap_deg(-1.70, -19.75, -0.7, -22.6))
    taruh(sari, -1.90, -17.65, hadap_deg(-1.90, -17.65, -1.0, -20.8))
    taruh(bima, -3.15, -20.35, hadap_deg(-3.15, -20.35, -1.9, -23.2))
    if sid.startswith("08b"):
        G.gerak_menunjuk(joyo, t, "senyum")
        tertawa_tangan_atas(wiryo, t); G.gerak_menunjuk(sari, t, "senyum")
        tertawa_tangan_atas(bima, t + 0.4)
        bidik((-0.8, -18.2, 1.6), (-3.2, -18.0, 0.75), 38, 58, u)
    elif sid.startswith("08c"):
        tertawa_tangan_atas(joyo, t); tertawa_tangan_atas(wiryo, t + 0.2)
        tertawa_tangan_atas(sari, t + 0.5); tertawa_tangan_atas(bima, t + 0.35)
        bidik((-0.45, -22.95, 2.00), (-3.85, -17.45, 1.02), 33, 56, u)
    else:
        G.gerak_diam_hidup(joyo, t, "senyum")
        tertawa_tangan_atas(wiryo, t); G.gerak_menunjuk(sari, t, "senyum")
        tertawa_tangan_atas(bima, t + 0.4)
        bidik((-0.45, -22.95, 2.00), (-3.85, -17.45, 1.02), 33, 56, u)

def adegan09(sid, t, u):
    pagi(); tampil([wiryo, sari, darto, bima, sinta])
    menimba = sid.startswith(("09d", "09e"))
    tz = 1.06 + 0.45 * math.sin(t * math.pi * 0.9) if menimba else None
    aset_tampil(alat=True, lele=False, gelembung=menimba,
                timba_z=tz if menimba else 1.06,
                timba_tanah=None if menimba else (1.35, -0.85, 0.18))
    aset["alat_bersih"].location = (-7.85, -21.55, 0)
    aset["alat_bersih"].rotation_euler = (0, 0, math.radians(24))
    taruh(wiryo, -5.55, -19.25, hadap_deg(-5.55, -19.25, -3.6, -22.2))
    taruh(sari, -8.15, -20.55, hadap_deg(-8.15, -20.55, -4.8, -23.4))
    taruh(darto, -7.55, -18.30, hadap_deg(-7.55, -18.30, -4.4, -22.2))
    taruh(bima, -4.75, -21.25, hadap_deg(-4.75, -21.25, -2.9, -23.9))
    taruh(sinta, -4.00, -21.35, hadap_deg(-4.00, -21.35, -2.4, -23.9))
    if sid.startswith(("09a", "09b")):
        G.gerak_membungkuk(wiryo, t, dalam=0.85, expr="senyum")
        G.gerak_membungkuk(sari, t + 0.4, dalam=0.7, expr="senyum")
        G.gerak_menunjuk(darto, t, "senyum")
        G.gerak_diam_hidup(bima, t, "senyum"); G.gerak_diam_hidup(sinta, t, "senyum")
    elif sid.startswith("09c"):
        G.gerak_diam_hidup(wiryo, t, "senyum"); G.gerak_diam_hidup(sari, t, "senyum")
        G.gerak_menunjuk(darto, t, "senyum")
        bx = -4.3 - 0.4 * u; taruh(bima, bx, -21.5 + 0.2 * u, hadap_deg(bx, -21.3, -6.9, -19.6))
        G.gerak_jalan(bima, t, langkah_per_detik=0.9, expr="senyum")
        G.gerak_diam_hidup(sinta, t, "senyum")
    else:
        G.gerak_membungkuk(wiryo, t, dalam=0.6, expr="senyum")
        G.gerak_diam_hidup(sari, t, "senyum"); G.gerak_menunjuk(darto, t, "senyum")
        tertawa_tangan_atas(bima, t); tertawa_tangan_atas(sinta, t + 0.45)
    if sid.startswith("09b"):
        bidik((-1.8, -24.9, 2.2), (-6.5, -19.9, 0.85), 33, 54, u)
    else:
        bidik((-2.05, -24.85, 2.10), (-6.45, -19.85, 0.92), 33, 52, u)

def adegan10(sid, t, u):
    malam(flicker=0.08 * math.sin(t * 15)); tampil([joyo, bima])
    aset_tampil(air_naik=True, saluran_naik=True, jejak=True,
                gelembung=True, timba_z=1.35)
    lampu_kentongan.data.energy = 34; lampu_sumur.data.energy = 24
    if _kent:
        _kent.location = (-0.85, -1.05, 1.55)
    if _kroot: _kroot.location = (-3.55, -17.35, 0)
    lampu_kentongan.location = (-3.15, -16.75, 2.05)
    taruh(joyo, -4.85, -21.20, hadap_deg(-4.85, -21.20, -1.9, -24.8))
    taruh(bima, -3.80, -22.05, hadap_deg(-3.80, -22.05, -1.2, -25.0))
    G.gerak_menunjuk(joyo, t, "kaget"); G.gerak_kaget(bima, t)
    if sid.startswith("10c"):
        bidik((-2.2, -25.6, 2.4), (-8.6, -20.4, 0.5), 32, 56, u)
    elif sid.startswith("10d"):
        bidik((-0.4, -24.2, 2.1), (-3.9, -16.8, 1.25), 34, 58, u)
    elif sid.startswith("10a"):
        bidik((-2.6, -24.6, 2.7), (-6.8, -19.8, 0.7), 36, 58, u)
    else:
        bidik((-0.25, -25.35, 1.95), (-4.55, -19.60, 1.05), 31, 58, u)
    return 1.0 if sid.startswith(("10d", "10e")) else 0.35

def siapkan(frame):
    """frame 1-based. Mengembalikan shot dict."""
    f0 = frame - 1
    shot = None
    for s in SHOTS_TL:
        if s["start_frame"] <= f0 < s["end_frame"]:
            shot = s; break
    if shot is None: shot = SHOTS_TL[-1]
    t = f0 / FPS
    u = (f0 - shot["start_frame"]) / max(1, shot["frame_count"] - 1)
    sid = shot["id"]; kind = sid[:2]
    ayun = 0.0
    if kind == "01": adegan01(sid, t, u)
    elif kind == "02": adegan02(sid, t, u)
    elif kind == "03": adegan03(sid, t, u, f0)
    elif kind == "04": adegan04(sid, t, u)
    elif kind == "05": adegan05(sid, t, u)
    elif kind == "06": adegan06(sid, t, u, f0)
    elif kind == "07": adegan07(sid, t, u, f0)
    elif kind == "08": adegan08(sid, t, u)
    elif kind == "09": adegan09(sid, t, u)
    elif kind == "10": ayun = adegan10(sid, t, u) or 0.0
    aset_anim(t, kentongan_ayun=ayun)
    # narasi mulut tertutup: paksa lipsync 0 di luar dialog aktor
    if not shot.get("dialog"):
        for r in SEMUA_AM:
            try: G.set_lipsync(r, 0.0)
            except Exception: pass
    bpy.context.view_layer.update()
    return shot

def render_range(f0, f1, outdir, samples=16, lebar=720):
    os.makedirs(outdir, exist_ok=True)
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    scene.render.image_settings.file_format = 'PNG'
    for f in range(f0, f1 + 1):
        shot = siapkan(f)
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, shot["id"], "LIPSYNC", ENV_SRC, flush=True)

def audit():
    masalah_total = []
    at = None
    if AT:
        at = AT.AntiTembus(abaikan=("HE6_", "HE_", "HE2_", "HE3_", "HE4_",
                                    "HE5_", "KJ3_"))
        for root, rad in ((joyo, 0.40), (wiryo, 0.40), (sari, 0.40),
                          (darto, 0.40), (lastri, 0.40), (bima, 0.29),
                          (sinta, 0.28)):
            at.daftar(root, radius=rad, tinggi=1.65, nama=root.name)
        if pocong: at.daftar(pocong, radius=0.36, tinggi=1.7, nama="HANTU_pocong")
        if kunti: at.daftar(kunti, radius=0.36, tinggi=1.7, nama="HANTU_kuntilanak")
    diam = 0; prev = None; siku_maks = 0.0
    lip = {"anak_bima": 0, "pak_joyo": 0}; lip_narasi = 0
    for f in range(1, TOTAL + 1):
        shot = siapkan(f)
        for nama in lip:
            if amp(nama, f - 1) > 0: lip[nama] += 1
        if not shot.get("dialog") and (amp("anak_bima", f - 1) or amp("pak_joyo", f - 1)):
            lip_narasi += 1
        for r in SEMUA_AM:
            if r.hide_render: continue
            d = G._parts(r)
            for k in ("siku_kiri", "siku_kanan"):
                if k in d:
                    siku_maks = max(siku_maks, abs(math.degrees(d[k].rotation_euler.x)))
        kunci = tuple((r.name, tuple(round(v, 3) for v in r.location),
                       tuple(round(v, 3) for v in G._parts(r)["badan"].rotation_euler))
                      for r in SEMUA_AM if not r.hide_render)
        if kunci == prev: diam += 1
        prev = kunci
        if at and f % 12 == 1:
            m = at.audit()
            if m: masalah_total.append((f, shot["id"], m[:3]))
    gigi = [o.name for o in bpy.data.objects if o.name.split('.')[0] == "gigi"
            and not o.hide_render]
    print(f"AUDIT total={TOTAL} shot={len(SHOTS_TL)} diam={diam} "
          f"siku_maks={siku_maks:.1f} lip={lip} lip_narasi={lip_narasi} "
          f"gigi_tampil={len(gigi)} papan_he6={PAPAN} hook={HOOK_TERSISA} "
          f"hijab={HIJAB_N} envelope={ENV_SRC}", flush=True)
    print("AUDIT_ANTI_TEMBUS_SAMPEL", masalah_total[:10], flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "render":
    render_range(int(args[1]), int(args[2]), args[3],
                 int(args[4]) if len(args) > 4 else 16,
                 int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "qa":
    out, samples, lebar = args[1], int(args[2]), int(args[3])
    os.makedirs(out, exist_ok=True)
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    for a in args[4:]:
        f = int(a); shot = siapkan(f)
        scene.render.filepath = os.path.join(out, f"qa{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("QA", f, shot["id"], flush=True)
elif args and args[0] == "audit":
    audit()
elif args and args[0] == "total":
    print("TOTAL", TOTAL, "SHOT", len(SHOTS_TL), "ENVELOPE", ENV_SRC)
else:
    print("TOTAL", TOTAL, "SHOT", len(SHOTS_TL))
