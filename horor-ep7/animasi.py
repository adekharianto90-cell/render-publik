#!/usr/bin/env python3
"""Episode 7 FINAL Misteri Jam 12 Desa Sei Rotan: Kentongan Ketujuh.
44 shot timeline.json @24fps 720x1280 (upscale 1440x2560 assemble).
Setup/kamera/pose dari still_episode7.py yang diaudit bersih anti-tembus
(papan sumur TIDAK ada). Dialog Bima/Mbah Karso saling berhadapan lip-sync
envelope VO asli tertanam; narasi mulut tertutup; tertawa tangan atas
perut goyang mulut berlubang lidah tanpa gigi/blush; jalan melangkah
nyata kontinu; siku polos; hijab Claude v2; hukum dunia 10 poin.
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
import aset_episode7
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
AKTOR = {"AM_mbah_karso", "AM_anak_bima", "AM_wiryo", "AM_sari",
         "AM_anak_sinta", "AM_darto", "AM_pak_joyo"}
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
            ("AM_", "HANTU_", "HE7_", "tanah", "jalan", "aspal", "marka",
             "garis", "pohon", "semak", "setapak", "air_saluran",
             "dasar_saluran", "pematang", "beringin", "air_sawah", "los_")):
        q = o.matrix_world.translation
        if not (-22.5 <= q.x <= 5.5 and -34.5 <= q.y <= 3.5):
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

aset = aset_episode7.build()
print("ASET_HE7", sorted(aset.keys()), flush=True)
for _o in list(bpy.data.objects):
    if _o.parent is None and _o.name.startswith(
            ("HE_", "HE2_", "HE3_", "HE4_", "HE5_", "HE7_", "DS_", "WL_",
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
    if o.type == 'MESH' and not o.name.startswith(("AM_", "HE7_", "HANTU_")):
        p = o.matrix_world.translation
        if (p.x + 6) ** 2 + (p.y + 16) ** 2 > 48 ** 2:
            o.hide_render = True

def cahaya(nama, loc, energi, warna=(1.0, 0.72, 0.42)):
    ld = bpy.data.lights.new(nama, 'POINT')
    ld.energy = energi; ld.color = warna; ld.shadow_soft_size = 0.3
    o = bpy.data.objects.new(nama, ld); o.location = loc
    scene.collection.objects.link(o); return o
lampu_adegan = cahaya("HE7_lampu_adegan", (-3, -21, 3), 45)
lampu_pos = cahaya("HE7_lampu_pos_nyata", (-3.85, -16.5, 2.25), 30)
lampu_jalan = cahaya("HE7_lampu_jalan_nyata", (-2.7, -20.0, 3.15), 26)
lampu_pintu = cahaya("HE7_lampu_pintu_air", (-7.6, -24.0, 2.6), 0, (1.0, 0.80, 0.52))
lampu_senter = cahaya("HE7_lampu_senter_nyata", (-7.8, -21.0, 1.2), 0, (1.0, 0.90, 0.62))
lampu_kentongan = cahaya("HE7_lampu_kentongan", (-3.55, -15.15, 2.05), 0, (1.0, 0.72, 0.40))
lampu_hantu = cahaya("HE7_lampu_hantu", (-8.6, -21.6, 1.7), 0, (0.62, 0.78, 1.0))
for _l in (lampu_adegan, lampu_pos, lampu_jalan, lampu_pintu, lampu_senter,
           lampu_kentongan, lampu_hantu):
    _l.data.use_shadow = False
_kent = bpy.data.objects.get("RM_kentongan")
_kroot = None
if _kent:
    _kent.scale = (0.145, 0.145, 0.66)
    _kent.data.materials.clear()
    _kent.data.materials.append(aset_episode7.KAYU_MUDA)
    _kroot = G.empty("HE7_kentongan_detail", None, (-3.9, -15.65, 0))
    for _kz in (1.28, 1.55, 1.82):
        G.cyl("HE7_kentongan_pita", _kroot, (0, 0, _kz), 0.152, 0.045,
              aset_episode7.KAYU_GELAP)
    aset_episode7.tube("HE7_kentongan_tali", _kroot, (0, 0, 1.88),
                       (0, 0, 2.32), 0.018, aset_episode7.BAMBU)
    aset_episode7.tube("HE7_pemukul_kentongan", _kroot, (0.20, 0.10, 1.95),
                       (0.34, 0.16, 1.42), 0.026, aset_episode7.KAYU_MUDA)
    G.sphere("HE7_pemukul_kepala", _kroot, (0.20, 0.10, 1.98),
             (0.055, 0.055, 0.055), aset_episode7.KAYU, 12)
KENT_AWAL = tuple(_kent.location) if _kent else None
_bulan_mat = aset_episode7.M("HE7_Bulan", (0.96, 0.97, 0.92), 0.6, emit=1.6)
bulan = G.sphere("HE7_bulan", None, (-34, -6, 21), (1.5, 1.5, 1.5), _bulan_mat, 24)
_bintang_mat = aset_episode7.M("HE7_Bintang", (1, 1, 1), 0.5, emit=2.2)
bintang = G.empty("HE7_bintang", None, (0, 0, 0))
for _i in range(70):
    _a = -2.6 + (_i * 0.618) % 2.2
    _z = 10 + (_i * 37 % 17)
    G.sphere("HE7_bintang_titik", bintang,
             (42 * math.sin(_a), -19.6 + 42 * math.cos(_a) * 0.55, _z),
             (0.09, 0.09, 0.09), _bintang_mat, 6)

def malam(flicker=0.0):
    dunia_gradasi((0.004, 0.010, 0.055), (0.045, 0.065, 0.19), 1.10)
    if matahari:
        matahari.data.energy = 1.25; matahari.data.color = (0.55, 0.68, 1.0)
        matahari.rotation_euler = Vector((0.6, -0.3, -0.7)).normalized().to_track_quat("-Z", "Y").to_euler()
    lampu_pos.data.energy = 30 * (1 + flicker); lampu_jalan.data.energy = 26
    bulan.hide_render = bintang.hide_render = False
    lampu_kentongan.data.energy = 18; lampu_pintu.data.energy = 14
    lampu_hantu.data.energy = 0
def magrib():
    dunia_gradasi((0.10, 0.18, 0.52), (0.99, 0.42, 0.16), 1.15)
    if matahari:
        matahari.data.energy = 2.0; matahari.data.color = (1.0, 0.58, 0.30)
        matahari.rotation_euler = Vector((-0.9, -0.25, -0.28)).normalized().to_track_quat("-Z", "Y").to_euler()
    lampu_pos.data.energy = 18; lampu_jalan.data.energy = 14
    bulan.hide_render = bintang.hide_render = True
    lampu_kentongan.data.energy = 10; lampu_pintu.data.energy = 10
    lampu_hantu.data.energy = 0
def pagi():
    dunia_gradasi((0.22, 0.52, 1.0), (0.92, 0.78, 0.52), 0.9)
    if matahari:
        matahari.data.energy = 2.9; matahari.data.color = (1.0, 0.88, 0.66)
        matahari.rotation_euler = Vector((-0.55, 0.3, -0.8)).normalized().to_track_quat("-Z", "Y").to_euler()
    lampu_pos.data.energy = 0; lampu_jalan.data.energy = 0
    bulan.hide_render = bintang.hide_render = True
    lampu_kentongan.data.energy = 0; lampu_pintu.data.energy = 6
    lampu_hantu.data.energy = 0

def ambil(nama):
    o = bpy.data.objects.get("AM_" + nama); assert o, nama; return o
karso = ambil("mbah_karso"); bima = ambil("anak_bima"); wiryo = ambil("wiryo")
sari = ambil("sari"); sinta = ambil("anak_sinta"); darto = ambil("darto")
joyo = ambil("pak_joyo")
SEMUA_AM = [o for o in bpy.data.objects if o.name.startswith("AM_") and o.parent is None]
pocong = bpy.data.objects.get("HANTU_pocong")
kunti = bpy.data.objects.get("HANTU_kuntilanak")
AKTOR_MAP = {"mbah_karso": karso, "anak_bima": bima, "wiryo": wiryo,
             "sari": sari, "anak_sinta": sinta, "darto": darto, "pak_joyo": joyo}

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
def aset_tampil(aliran=False, saluran_naik=False, jejak=False,
                mukena=True, kopi=False, senter_di=None, tongkat_di=None,
                petak7_hijau=False, air_petak_n=0, daun_z=0.0,
                pocong_on=False, kunti_on=False):
    tampil_root(aset["aliran"], aliran)
    tampil_root(aset["saluran_naik"], saluran_naik)
    tampil_root(aset["jejak_basah"], jejak)
    tampil_root(aset["mukena"], mukena)
    tampil_root(aset["kopi"], kopi)
    aset["kopi"].location = (-2.90, -18.95, 0)
    tampil_root(aset["senter"], senter_di is not None)
    if senter_di: aset["senter"].location = senter_di
    tampil_root(aset["tongkat"], tongkat_di is not None)
    if tongkat_di: aset["tongkat"].location = tongkat_di
    tampil_root(aset["petak7_hijau"], petak7_hijau)
    tampil_root(aset["petak7_kering"], not petak7_hijau)
    for i, masuk in enumerate(aset["air_petak"]):
        tampil_root(masuk, i < air_petak_n)
    aset["daun_pintu"].location = (0, 0, daun_z)
    aset["ulir"].location = (0, 0, 2.05 + daun_z * 0.5)
    tampil_root(pocong, pocong_on); tampil_root(kunti, kunti_on)
    if not pocong_on and pocong: pocong.location = (-40, -70, 0)
    if not kunti_on and kunti: kunti.location = (-36, -70, 0)
    if _kent and KENT_AWAL: _kent.location = KENT_AWAL
    if _kroot: _kroot.location = (-3.9, -15.65, 0)
    lampu_kentongan.location = (-3.55, -15.15, 2.05)
    lampu_senter.data.energy = 20 if senter_di else 0
    if senter_di: lampu_senter.location = (senter_di[0], senter_di[1] - 0.4, 1.25)

def tertawa_tangan_atas(root, t):
    G.gerak_tertawa(root, t)
    d = G._parts(root)
    g = math.sin(t * 2 * math.pi * 2.6)
    d["lengan_kiri"].rotation_euler = (math.radians(-168 + 6 * g), 0, math.radians(16))
    d["lengan_kanan"].rotation_euler = (math.radians(-168 - 6 * g), 0, math.radians(-16))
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
_ENVELOPE_TERTANAM = {'anak_bima': [[387, '5500000011334033233234211312243310'], [872, '7288992763000000886565735076856688420'], [1268, '37512333456400000000000000027465378467899746546442641145100']], 'mbah_karso': [[1333, '3332276433322332000000000322265013334321310012100012423235412221222100000133223520033312012101221022442122234331'], [1451, '002741534433024544432100343233311343422463123531324100'], [1597, '0136131343204532000000012445143210000000000000164745443103332100235425123221455055320000'], [1826, '26310000004650565455213200000001223330334243333312444323420'], [2201, '0123532232110032325410226145531124423445212223334454210']]}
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
_ALIR_AWAL = [(c, tuple(c.location)) for c in aset["aliran"].children_recursive
              if c.type == 'MESH']
def aset_anim(t, kentongan_ayun=0.0):
    for i, (c, loc) in enumerate(_ALIR_AWAL):
        c.location = (loc[0] + 0.03 * math.sin(t * 3.1 + i * 1.7),
                      loc[1] + 0.05 * math.sin(t * 2.3 + i),
                      loc[2] + 0.012 * math.sin(t * 4.0 + i * 2.1))
    if _kent and kentongan_ayun:
        _kent.rotation_euler = (0.22 * math.sin(t * 2 * math.pi * 1.75) * kentongan_ayun, 0, 0)
    elif _kent:
        _kent.rotation_euler = (0.03 * math.sin(t * 1.3), 0, 0)

def _pocong_sekilas(t, x=-6.90, y=-17.60, tx=-0.4, ty=-25.2):
    taruh(pocong, x, y, hadap_deg(x, y, tx, ty), 0.02)
    pocong.scale = (1.22, 1.22, 1.22); G.gerak_pocong(pocong, t)
    pocong.location.z = 0.02 + 0.10 * abs(math.sin(t * math.pi * 1.4))
    lampu_hantu.location = (x + 0.7, y + 0.6, 1.9); lampu_hantu.data.energy = 26

def adegan01(sid, t, u):
    malam(flicker=0.12 * math.sin(t * 17) if sid.startswith(("01b", "01c", "01f")) else 0)
    tampil([bima, wiryo, sari])
    aset_tampil(pocong_on=True, jejak=True)
    _pocong_sekilas(t)
    lampu_kentongan.data.energy = 32
    taruh(bima, -2.55, -20.85, hadap_deg(-2.55, -20.85, 0.2, -24.5))
    taruh(wiryo, -3.85, -19.55, hadap_deg(-3.85, -19.55, 0.2, -24.5))
    taruh(sari, -4.90, -20.90, hadap_deg(-4.90, -20.90, -0.4, -25.2))
    if sid.startswith("01f"):  # kentongan ditunggu warga senyum
        G.gerak_menunjuk(bima, t, "senyum"); G.gerak_diam_hidup(wiryo, t, "senyum")
        G.gerak_menunjuk(sari, t, "senyum")
    else:
        G.gerak_menunjuk(bima, t, "kaget"); G.gerak_kaget(wiryo, t); G.gerak_kaget(sari, t)
    if sid.startswith(("01b", "01e")):  # close-up kentongan berayun
        bidik((-1.55, -19.35, 1.85), (-3.95, -15.75, 1.45), 38, 58, u)
    elif sid.startswith("01d"):
        bidik((-0.6, -22.8, 2.2), (-4.6, -16.9, 1.2), 34, 56, u)
    elif sid.startswith("01c"):
        bidik((0.6, -23.6, 2.3), (-4.9, -17.2, 1.1), 33, 56, u)
    else:
        bidik((-0.40, -25.20, 2.00), (-5.00, -17.80, 1.10), 30, 56, u)
    return 1.0

def adegan02(sid, t, u, frame):
    malam(); tampil([bima, wiryo]); aset_tampil(jejak=True)
    if sid.startswith("02c"):  # dialog Bima -> Wiryo berhadapan
        taruh(bima, -4.60, -20.30, hadap_deg(-4.60, -20.30, -3.70, -19.40))
        taruh(wiryo, -3.70, -19.40, hadap_deg(-3.70, -19.40, -4.60, -20.30))
        G.gerak_bicara(bima, t, amp=amp("anak_bima", frame))
        G.gerak_kaget(wiryo, t)
        bidik((-1.70, -22.90, 1.90), (-4.90, -19.55, 1.0), 36, 56, u)
        return
    taruh(bima, -4.60, -20.30, hadap_deg(-4.60, -20.30, -1.9, -23.4))
    G.gerak_menunjuk(bima, t, "kaget")
    taruh(wiryo, -4.10, -19.70, hadap_deg(-4.10, -19.70, -1.9, -23.4))
    G.gerak_kaget(wiryo, t)
    if sid.startswith("02b"):
        bidik((-2.4, -23.9, 2.3), (-6.8, -19.3, 0.55), 34, 56, u)
    else:
        bidik((-1.90, -23.40, 1.90), (-5.70, -18.60, 1.00), 33, 56, u)

def adegan03(sid, t, u):
    malam(); tampil([bima, wiryo])
    aset_tampil(saluran_naik=True, jejak=True, kunti_on=True,
                aliran=sid.startswith("03b"), daun_z=0.55 if sid.startswith("03b") else 0.0)
    taruh(kunti, -12.60, -22.80, hadap_deg(-11.60, -27.60, -2.6, -29.6),
          0.45 + 0.08 * math.sin(t * 1.8))
    kunti.scale = (1.10, 1.10, 1.10); G.gerak_kuntilanak(kunti, t)
    lampu_hantu.location = (-10.9, -28.1, 1.9); lampu_hantu.data.energy = 24
    lampu_pintu.data.energy = 32
    taruh(bima, -5.85, -26.15, hadap_deg(-5.85, -26.15, -3.2, -28.5))
    G.gerak_menunjuk(bima, t, "kaget")
    taruh(wiryo, -6.95, -25.15, hadap_deg(-6.95, -25.15, -3.2, -28.5))
    G.gerak_kaget(wiryo, t)
    if sid.startswith("03b"):
        bidik((-4.4, -29.2, 2.6), (-9.8, -23.9, 0.9), 34, 58, u)
    else:
        bidik((-2.60, -29.60, 2.30), (-8.90, -23.90, 0.95), 32, 58, u)

def adegan04(sid, t, u):
    malam(flicker=0.35 * math.sin(t * 19) if sid.startswith("04e") else 0)
    tampil([wiryo, sari, bima, joyo] + ([karso] if sid.startswith("04f") else []))
    aset_tampil(kopi=True, senter_di=(-2.95, -18.15, 0.09))
    if sid.startswith("04e"):
        lampu_pos.data.energy = 14 + 10 * abs(math.sin(t * 9.5))
    taruh(wiryo, -3.40, -18.90, hadap_deg(-3.55, -18.65, -0.6, -21.5))
    taruh(sari, -4.70, -18.40, hadap_deg(-4.95, -18.15, -0.6, -21.5))
    taruh(bima, -2.20, -19.90, hadap_deg(-2.75, -19.55, -0.6, -21.5))
    taruh(joyo, -6.30, -20.60, hadap_deg(-5.75, -19.35, -0.6, -21.5))
    if sid.startswith("04f"):  # Karso ikut ronda tertawa
        taruh(karso, -4.35, -19.85, hadap_deg(-4.35, -19.85, -0.6, -21.5))
        tertawa_tangan_atas(karso, t); tertawa_tangan_atas(bima, t + 0.35)
        tertawa_tangan_atas(wiryo, t + 0.2); G.gerak_menunjuk(sari, t, "senyum")
        tertawa_tangan_atas(joyo, t + 0.5)
    elif sid.startswith(("04a", "04b")):
        G.gerak_diam_hidup(wiryo, t, "kaget"); G.gerak_menunjuk(sari, t, "kaget")
        G.gerak_kaget(bima, t); G.gerak_diam_hidup(joyo, t, "kaget")
    else:
        G.gerak_menunjuk(wiryo, t, "kaget"); G.gerak_kaget(sari, t)
        G.gerak_menunjuk(bima, t, "kaget"); G.gerak_kaget(joyo, t)
    if sid.startswith("04c"):
        bidik((-1.15, -20.9, 1.75), (-4.15, -17.75, 0.95), 37, 56, u)
    elif sid.startswith("04e"):
        bidik((-0.9, -21.9, 2.15), (-4.5, -16.7, 1.25), 34, 54, u)
    else:
        bidik((-0.20, -22.60, 2.00), (-4.40, -16.90, 1.05), 31, 54, u)

def adegan05(sid, t, u, frame):
    malam(); tampil([karso, bima, wiryo])
    # jalur jalan kontinu Karso jalan belakang 05a->05b->05d
    jalur = {"05a": ((-6.55, -19.9), (-7.45, -21.2)),
             "05b": ((-7.45, -21.2), (-7.95, -22.55)),
             "05d": ((-7.95, -22.55), (-8.15, -23.15)),
             "05e": ((-7.45, -21.2), (-8.0, -22.7))}
    key = sid[:3]
    (x1, y1), (x2, y2) = jalur.get(key, jalur["05a"])
    x, y = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
    aset_tampil(jejak=True, tongkat_di=(x + 0.42, y - 0.28, 0),
                senter_di=(x - 0.38, y - 0.30, 0.95))
    taruh(karso, x, y, hadap_deg(x, y, x2 + (x2 - x1), y2 + (y2 - y1)))
    karso.rotation_euler.z += math.radians(24)  # 3/4 kamera, arah jalan terbaca
    G.gerak_jalan(karso, t, langkah_per_detik=1.0, expr="senyum")
    if sid.startswith("05c"):  # dialog Bima menunjuk ke Wiryo
        taruh(bima, -4.90, -23.30, hadap_deg(-4.90, -23.30, -4.00, -22.20))
        taruh(wiryo, -4.00, -22.20, hadap_deg(-4.00, -22.20, -4.90, -23.30))
        G.gerak_bicara(bima, t, amp=amp("anak_bima", frame))
        G.gerak_kaget(wiryo, t)
        bidik((-2.75, -24.6, 1.9), (-5.6, -21.9, 1.0), 36, 56, u)
        return
    taruh(bima, -5.60, -24.40, hadap_deg(-5.60, -24.40, -1.6, -28.2))
    G.gerak_menunjuk(bima, t, "kaget")
    taruh(wiryo, -4.40, -23.40, hadap_deg(-4.40, -23.40, -1.6, -28.2))
    G.gerak_kaget(wiryo, t)
    lampu_pintu.data.energy = 26
    if sid.startswith("05e"):
        bidik((-4.1, -26.2, 2.15), (-7.9, -22.2, 1.0), 34, 56, u)
    elif sid.startswith("05d"):
        bidik((-4.3, -26.4, 2.1), (-8.4, -23.2, 1.05), 34, 56, u)
    else:
        bidik((-1.60, -28.20, 2.20), (-7.40, -21.90, 1.00), 31, 56, u)

def adegan06(sid, t, u):
    malam(); tampil([karso, bima] + ([wiryo, sari] if sid.startswith("06e") else []))
    putar = sid.startswith(("06a", "06b", "06e"))
    daun_z = 0.55 * min(1.0, u * 1.4) if sid.startswith("06b") else 0.55
    aset_tampil(aliran=True, saluran_naik=True, jejak=True, daun_z=daun_z,
                air_petak_n=3, tongkat_di=(-7.00, -24.60, 0))
    aset["roda_putar"].rotation_euler = (0, 0, t * 2.4 if putar else 0.66)
    lampu_pintu.data.energy = 44
    taruh(karso, -7.40, -25.20, hadap_deg(-8.05, -22.85, -10.0, -24.0))
    karso.rotation_euler.z += math.radians(115)  # wajah profil ke kamera tenggara
    G.gerak_menunjuk(karso, t, "senyum")  # tangan memutar roda berdenyut
    taruh(bima, -6.60, -26.60, hadap_deg(-6.45, -26.15, -3.9, -29.6))
    G.gerak_kaget(bima, t)
    if sid.startswith("06e"):
        taruh(wiryo, -7.15, -21.75, hadap_deg(-7.15, -21.75, -4.8, -28.8))
        G.gerak_diam_hidup(wiryo, t, "senyum")
        taruh(sari, -6.15, -23.35, hadap_deg(-6.15, -23.35, -4.8, -28.8))
        G.gerak_menunjuk(sari, t, "senyum")
        G.gerak_diam_hidup(bima, t, "senyum")
    if sid.startswith("06a"):
        bidik((-5.3, -28.2, 2.7), (-9.9, -24.1, 1.55), 36, 60, u)
    elif sid.startswith("06c"):
        bidik((-5.9, -29.3, 1.9), (-10.1, -24.6, 0.65), 37, 60, u)
    elif sid.startswith("06d"):
        bidik((-4.9, -28.9, 2.5), (-9.7, -24.2, 1.0), 34, 58, u)
    else:
        bidik((-3.90, -29.60, 2.50), (-9.40, -24.00, 1.15), 32, 60, u)

def adegan07(sid, t, u, frame):
    magrib(); tampil([karso, bima])
    aset_tampil(aliran=True, daun_z=0.55, air_petak_n=4,
                tongkat_di=(-6.85, -22.20, 0))
    lampu_pintu.data.energy = 36
    taruh(karso, -7.25, -23.30, hadap_deg(-7.25, -23.30, -7.25, -24.60))
    taruh(bima, -7.25, -24.60, hadap_deg(-7.25, -24.60, -7.25, -23.30))
    if sid.startswith("07a"):  # Bima dialog, Karso dengar
        G.gerak_bicara(bima, t, amp=amp("anak_bima", frame))
        G.gerak_diam_hidup(karso, t, "senyum")
    else:  # Karso dialog, Bima dengar
        G.gerak_bicara(karso, t, amp=amp("mbah_karso", frame))
        G.gerak_diam_hidup(bima, t, "senyum")
    kk = G._parts(karso)["kepala"]
    kk.rotation_euler = (kk.rotation_euler.x, 0, math.radians(24))
    kb = G._parts(bima)["kepala"]
    kb.rotation_euler = (kb.rotation_euler.x, 0, math.radians(-24))
    if sid.startswith(("07c", "07d")):
        bidik((-4.15, -23.85, 2.05), (-8.8, -23.85, 1.05), 36, 58, u)
    else:
        bidik((-2.20, -23.95, 2.05), (-8.20, -23.95, 1.05), 30, 58, u)

def adegan08(sid, t, u):
    pagi(); tampil([karso, bima, wiryo])
    n = 7 if sid.startswith(("08c", "08d")) else 3 + int(u * 4)
    aset_tampil(aliran=True, daun_z=0.55, air_petak_n=n,
                petak7_hijau=sid.startswith("08c"))
    taruh(karso, -11.70, -32.30, hadap_deg(-11.70, -32.30, -8.8, -36.5))
    G.gerak_menunjuk(karso, t, "senyum")
    taruh(bima, -10.60, -33.10, hadap_deg(-10.60, -33.10, -8.8, -36.5))
    G.gerak_menunjuk(bima, t, "kaget" if sid.startswith("08a") else "senyum")
    taruh(wiryo, -12.80, -33.20, hadap_deg(-12.80, -33.20, -8.8, -36.5))
    G.gerak_diam_hidup(wiryo, t, "senyum")
    if sid.startswith("08b"):
        bidik((-7.9, -33.0, 6.4), (-13.8, -25.2, 0.1), 31, 52, u)
    elif sid.startswith("08d"):
        bidik((-8.2, -33.6, 5.6), (-13.6, -26.4, 0.1), 32, 52, u)
    else:
        bidik((-7.60, -38.50, 10.50), (-14.20, -25.60, 0.10), 28, 52, u)

def adegan09(sid, t, u):
    pagi(); tampil([karso, bima, wiryo, sari])
    aset_tampil(aliran=True, daun_z=0.55, air_petak_n=7, petak7_hijau=True,
                tongkat_di=(-11.45, -29.85, 0))
    taruh(karso, -12.60, -30.40, hadap_deg(-11.85, -30.15, -7.5, -33.8))
    taruh(bima, -10.55, -31.30, hadap_deg(-10.85, -31.05, -7.5, -33.8))
    taruh(wiryo, -13.55, -31.55, hadap_deg(-12.85, -31.15, -7.5, -33.8))
    taruh(sari, -11.55, -32.35, hadap_deg(-11.65, -32.05, -7.5, -33.8))
    if sid.startswith("09c"):
        G.gerak_menunjuk(karso, t, "senyum"); G.gerak_menunjuk(bima, t, "senyum")
        G.gerak_diam_hidup(wiryo, t, "senyum"); G.gerak_menunjuk(sari, t, "senyum")
        bidik((-6.9, -35.2, 3.6), (-13.6, -29.4, 0.6), 33, 54, u)
    else:
        tertawa_tangan_atas(karso, t); tertawa_tangan_atas(bima, t + 0.35)
        tertawa_tangan_atas(wiryo, t + 0.2); G.gerak_tertawa(sari, t + 0.45)
        if sid.startswith("09b"):
            bidik((-7.6, -35.1, 2.5), (-12.3, -30.5, 0.85), 34, 54, u)
        else:
            bidik((-7.20, -35.40, 2.60), (-12.40, -30.60, 0.80), 32, 54, u)

def adegan10(sid, t, u):
    malam(flicker=0.10 * math.sin(t * 15) if sid.startswith("10a") else 0)
    if sid.startswith("10a"):  # pos gelap kentongan bunyi sendiri
        tampil([]); aset_tampil(mukena=False, kopi=True)
        lampu_pos.data.energy = 8 + 6 * abs(math.sin(t * 8.0))
        lampu_kentongan.data.energy = 36
        bidik((-0.9, -21.8, 2.05), (-4.35, -16.35, 1.30), 35, 50, u)
        return 1.0
    tampil([]); aset_tampil(pocong_on=True, kunti_on=True, mukena=False)
    taruh(pocong, -4.90, -4.90, hadap_deg(-4.90, -4.90, 0.2, -11.6), 0.02)
    pocong.scale = (1.28, 1.28, 1.28); G.gerak_pocong(pocong, t * 0.35)
    pocong.location.z = 0.02 + 0.03 * abs(math.sin(t * math.pi * 0.5))
    taruh(kunti, -2.35, -5.05, hadap_deg(-2.70, -4.60, 0.2, -11.6),
          0.38 + 0.05 * math.sin(t * 1.4))
    kunti.scale = (1.16, 1.16, 1.16); G.gerak_kuntilanak(kunti, t)
    lampu_hantu.location = (-4.0, -6.2, 2.0); lampu_hantu.data.energy = 34
    lampu_pos.data.energy = 0; lampu_jalan.data.energy = 18
    if sid.startswith("10c"):  # makin gelap penutup musim 2
        lampu_hantu.data.energy = 34 * (1 - 0.75 * u)
        bidik((0.35, -10.1, 1.9), (-4.2, -2.9, 1.4), 36, 34, u)
    else:
        bidik((0.20, -11.60, 2.10), (-4.30, -2.80, 1.40), 32, 42, u)
    return 0.0

def siapkan(frame):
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
    if kind == "01": ayun = adegan01(sid, t, u) or 0.0
    elif kind == "02": adegan02(sid, t, u, f0)
    elif kind == "03": adegan03(sid, t, u)
    elif kind == "04": adegan04(sid, t, u)
    elif kind == "05": adegan05(sid, t, u, f0)
    elif kind == "06": adegan06(sid, t, u)
    elif kind == "07": adegan07(sid, t, u, f0)
    elif kind == "08": adegan08(sid, t, u)
    elif kind == "09": adegan09(sid, t, u)
    elif kind == "10": ayun = adegan10(sid, t, u) or 0.0
    aset_anim(t, kentongan_ayun=ayun)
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
        at = AT.AntiTembus(abaikan=("HE7_", "HE6_", "HE_", "HE2_", "HE3_",
                                    "HE4_", "HE5_", "KJ3_"))
        for root, rad in ((karso, 0.40), (wiryo, 0.40), (sari, 0.40),
                          (darto, 0.40), (joyo, 0.40), (bima, 0.29),
                          (sinta, 0.28)):
            at.daftar(root, radius=rad, tinggi=1.65, nama=root.name)
        if pocong: at.daftar(pocong, radius=0.36, tinggi=1.7, nama="HANTU_pocong")
        if kunti: at.daftar(kunti, radius=0.36, tinggi=1.7, nama="HANTU_kuntilanak")
    diam = 0; prev = None; siku_maks = 0.0
    lip = {"anak_bima": 0, "mbah_karso": 0}; lip_narasi = 0
    for f in range(1, TOTAL + 1):
        shot = siapkan(f)
        for nama in lip:
            if amp(nama, f - 1) > 0: lip[nama] += 1
        if not shot.get("dialog") and (amp("anak_bima", f - 1) or amp("mbah_karso", f - 1)):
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
          f"gigi_tampil={len(gigi)} hook={HOOK_TERSISA} "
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
