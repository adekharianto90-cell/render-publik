#!/usr/bin/env python3
"""Kenapa Pak Darman Menanam Botol Terbalik di Kebun Cabai?
Animasi Desa Sei Rotan kebun cabai (12,2) + warung (6,-6),
slot rencana 31 Des 11:30 WIB @qennanmusic: 17 baris naskah
ChatGPT / 52 shot vertikal 9:16 @24fps, framing dari 19 still
terbukti (still_darman.py), cast warga Claude v3
(AM_pak_bambang=Pak Darman, AM_bu_ani=Bu Ramlah, AM_bu_mira,
AM_darto, AM_rina, AM_budi), aset kode Claude dibangun runtime
(kode-claude/: botol_irigasi + X-ray, kebun_cabai, gembor).
Pola adaptasi template Bu Wati (wati-kulit-telur/animasi.py):
shot hard-cut 2-3 per baris, pose-to-pose smootherstep 0,45
dtk, timeline.json bobot_detik/mulai_beat + lipsync.json
envelope, audit + contoh10 InstaBox. Rig v3 BEDA dari template
(sendi bahu/siku/kepala + shape key muka senyum/tawa/kaget/
buka), jadi pose ditulis ulang untuk rig ini; tanda rotasi
terverifikasi probe: wajah -Y, bahu x- = lengan ke depan,
siku x- = tekuk ke depan (tidak pernah terbalik), kepala x+ =
menunduk, pinggang x+ = membungkuk ke depan. Still lama
memakai tanda kepala/pinggang terbalik + IK genggam gagal
0,52-0,67 m + kaki z=0,18 melayang: ketiganya diperbaiki di
sini (kaki z=0 di tanah_desa, jongkok+bungkuk supaya tangan
mencapai botol/gembor, IK diaudit).
Standar wajib:
- dialog berhadapan (heading ke lawan, offset kamera) mulut
  bergerak envelope lipsync.json (Ramlah baris 3,6,10,13;
  Darman 4,7,11,14), narasi mulut tertutup; tertawa tangan ke
  atas mulut tawa berlidah tanpa gigi (v3 tidak punya gigi);
- tetes air jatuh berulang close-up (keyframe botol Claude,
  periode 18 frame), X-ray kamera TURUN MASUK tanah (clip_start
  memotong tanah latar depan, tanah tetap di tempatnya) jalur
  air biru mengalir ke akar, strip krem bawah frame ditutup
  dinding tanah coklat di belakang potongan;
- gembor hijau jelas (material Shader-to-RGB gembor hitam di
  Cycles diganti Principled hijau terang), genggam botol/
  gembor benar (IK / prop mengikuti tangan, jarak diaudit);
- pohon/padi/rumput/cabai goyang angin sepoi, pendukung ramai
  improvisasi (heran/kagum/tepuk/lambai), posisi kontinu
  antar-shot dalam satu lokasi, hard cut antar-shot;
- audit anti-tembus Claude frame kunci tiap shot + siku semua
  frame, log qa/audit-animasi.log.
Mode:
  blender -b <blend> --python animasi.py -- render START END OUTDIR [samples] [lebar]
  blender -b <blend> --python animasi.py -- qa OUTDIR SAMPLES LEBAR FRAME...
  blender -b <blend> --python animasi.py -- audit
  blender -b <blend> --python animasi.py -- total
timeline.json + lipsync.json dibaca dari folder script ini,
atau voice/timeline.json + voice/lipsync.json format worker VO
(chunks start_frame/envelope) bila ada. VO final 29 Des:
112,56 dtk = 2701 frame @24fps, dialog baris 3,4,6,7,10,11,
13,14. Bobot shot diskala slot chunk nyata (chunk 12 payoff
11,6 dtk dipecah 5 shot, chunk 16 8,1 dtk 3 shot). Contoh gerak 10 dtk HANYA InstaBox bold-brook-7336
akun utama. Render penuh GitHub / upload / jadwal BUKAN di
script ini.
"""
import json, math, os, random, sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, "kode-claude"))
for _p in ("~/workspace/audit-anti-tembus", "/data/home/audit-anti-tembus",
           "~/workspace/desa-tetap", "/data/home/desa-tetap"):
    sys.path.insert(0, os.path.expanduser(_p))
import botol_irigasi as BI
import kebun_cabai as KC
import gembor as GB
try:
    import audit_anti_tembus as AAT
except Exception as _e:
    AAT = None
    print("AUDIT_MODUL_GAGAL", _e, flush=True)

FPS = 24
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.04
scene.cycles.max_bounces = 3
scene.cycles.use_denoising = True
scene.cycles.use_light_tree = False
scene.render.use_persistent_data = True
scene.render.use_compositing = False
scene.view_settings.view_transform = 'Standard'
scene.render.fps = FPS

def _ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def _halus5(x):
    x = max(0.0, min(1.0, x)); return x * x * x * (x * (x * 6 - 15) + 10)
def _lerp(a, b, k): return a + (b - a) * k
def _lerp3(a, b, k): return tuple(_lerp(a[i], b[i], k) for i in range(3))
def _fase(nama):
    return (sum(ord(c) * (i + 3) for i, c in enumerate(nama)) % 97) / 97.0

# ---------- langit siang bergradasi (still Darman) ----------
w = bpy.data.worlds.new("DarmanSiang"); scene.world = w; w.use_nodes = True
nt = w.node_tree; nt.nodes.clear()
geo = nt.nodes.new('ShaderNodeNewGeometry')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(geo.outputs['Incoming'], sep.inputs[0])
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position = 0.44
ramp.color_ramp.elements[0].color = (0.99, 0.80, 0.55, 1)
ramp.color_ramp.elements[1].position = 0.74
ramp.color_ramp.elements[1].color = (0.20, 0.47, 0.96, 1)
mid = ramp.color_ramp.elements.new(0.57); mid.color = (0.55, 0.75, 1.0, 1)
mz = nt.nodes.new('ShaderNodeMath'); mz.operation = 'MULTIPLY_ADD'
mz.inputs[1].default_value = -0.5; mz.inputs[2].default_value = 0.5
nt.links.new(sep.outputs['Z'], mz.inputs[0])
nt.links.new(mz.outputs[0], ramp.inputs[0])
bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs[1].default_value = 1.10
nt.links.new(ramp.outputs[0], bg.inputs[0])
out = nt.nodes.new('ShaderNodeOutputWorld')
nt.links.new(bg.outputs[0], out.inputs[0])
SUN = None
for o in bpy.data.objects:
    if o.type == 'LIGHT' and o.data.type == 'SUN':
        SUN = o
if SUN:
    SUN.hide_render = False
    SUN.data.energy = 5.2; SUN.data.color = (1.0, 0.84, 0.60)
    SUN.data.angle = math.radians(4)
    SUN.rotation_euler = Vector((-0.55, 0.42, -0.72)).normalized(
        ).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.get("Kamera_AM") or bpy.data.objects.new(
    "Kamera_AM", bpy.data.cameras.new("Kamera_AM"))
if cam.name not in scene.collection.objects:
    scene.collection.objects.link(cam)
scene.camera = cam; cam.data.clip_end = 400; cam.data.clip_start = 0.02

def mat_simple(nama, warna, rough=0.6, emit=0.0, alpha=None):
    m = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    m.use_nodes = True
    bs = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    bs.inputs["Base Color"].default_value = (*warna, 1)
    bs.inputs["Roughness"].default_value = rough
    if alpha is not None:
        bs.inputs["Alpha"].default_value = alpha
        m.surface_render_method = 'DITHERED'
    if emit:
        bs.inputs["Emission Color"].default_value = (*warna, 1)
        bs.inputs["Emission Strength"].default_value = emit
    return m

# ---------- aset Claude (persis still_darman.py) ----------
for n in [o.name for o in bpy.data.objects
          if o.name.startswith(("BTL_", "Darman", "GemborDarman"))]:
    o = bpy.data.objects.get(n)
    if o:
        bpy.data.objects.remove(o, do_unlink=True)
for c in [c for c in bpy.data.collections
          if c.name.startswith(("Darman", "GemborDarman", "BTL_"))]:
    bpy.data.collections.remove(c)

KEBUN = (12.0, 2.0)
kebun_subur = KC.buat_kebun_cabai("DarmanKebunSubur",
    (KEBUN[0], KEBUN[1], 0), baris=3, kolom=6, varian="subur",
    angin=1.0, seed=7)
kebun_muda = KC.buat_kebun_cabai("DarmanKebunMuda",
    (KEBUN[0], KEBUN[1], 0), baris=3, kolom=6, varian="muda",
    angin=1.0, seed=11)
botol = []
warna = [("merah", "ceria"), ("biru", "segar"), ("kuning", "senja"),
         ("hijau", "laut"), ("ungu", "ceria"), ("merah", "segar")]
for r, yy in enumerate((0.9, 2.0, 3.1)):
    for k in range(6):
        x = KEBUN[0] + (k - 2.5) * 0.58 + 0.24
        wt, wl = warna[(r * 6 + k) % len(warna)]
        b = BI.buat_botol_irigasi(f"DarmanBotol{r}_{k}",
            (x, yy - 0.28, 0.16), 1.5, warna_tutup=wt,
            warna_label=wl, ukuran_tetes=2.2)
        botol.append(b)
# X-ray terbenam sejajar bedengan (koreksi pengguna 29 Des:
# kamera yang masuk ke tanah, bukan tanahnya yang keluar)
xray = BI.buat_xray_bedengan("DarmanXray", (10.95, 0.62, 0.20), 2.4,
                             ukuran_tetes=2.6)
gembor = GB.buat_gembor("GemborDarman", (9.90, 0.45, 0), 1.35)
# material gembor Claude memakai Shader-to-RGB (EEVEE): di
# Cycles hasilnya hitam/gelap (still 08 gembor hitam kecil).
# Ganti hijau/tua/air jadi Principled terang + noise bump
# (checklist paten: Procedural Noise+Bump tetap ada).
def _ganti_mat_gembor(nama, warna_rgb, rough=0.45):
    # semua varian .001 dst (material lama di slim blend)
    for m in [x for x in bpy.data.materials
              if x.name == nama or x.name.startswith(nama + ".")]:
        _ganti_satu_mat(m, warna_rgb, rough)
def _ganti_satu_mat(m, warna_rgb, rough=0.45):
    m.use_nodes = True
    nds = m.node_tree.nodes; lks = m.node_tree.links
    nds.clear()
    out = nds.new('ShaderNodeOutputMaterial')
    bs = nds.new('ShaderNodeBsdfPrincipled')
    bs.inputs["Base Color"].default_value = (*warna_rgb, 1)
    bs.inputs["Roughness"].default_value = rough
    co = nds.new('ShaderNodeTexCoord')
    nz = nds.new('ShaderNodeTexNoise')
    nz.inputs["Scale"].default_value = 28.0
    nz.inputs["Detail"].default_value = 3.0
    lks.new(co.outputs["Object"], nz.inputs["Vector"])
    bump = nds.new('ShaderNodeBump')
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.008
    lks.new(nz.outputs["Fac"], bump.inputs["Height"])
    lks.new(bump.outputs["Normal"], bs.inputs["Normal"])
    lks.new(bs.outputs[0], out.inputs["Surface"])
_ganti_mat_gembor("GMB_hijau", (0.04, 0.72, 0.14))
_ganti_mat_gembor("GMB_hijau_tua", (0.02, 0.48, 0.09))
_ganti_mat_gembor("GMB_air", (0.05, 0.45, 0.90), rough=0.15)
for _mg in [x for x in bpy.data.materials
            if x.name == "GMB_garis" or x.name.startswith("GMB_garis.")]:
    _mg.use_nodes = True
    _nds = _mg.node_tree.nodes; _lks = _mg.node_tree.links
    _nds.clear()
    _out = _nds.new('ShaderNodeOutputMaterial')
    _geo = _nds.new('ShaderNodeNewGeometry')
    _mix = _nds.new('ShaderNodeMixShader')
    _tr = _nds.new('ShaderNodeBsdfTransparent')
    _bs = _nds.new('ShaderNodeBsdfPrincipled')
    _bs.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
    _bs.inputs["Roughness"].default_value = 0.8
    _lks.new(_geo.outputs["Backfacing"], _mix.inputs["Fac"])
    _lks.new(_tr.outputs[0], _mix.inputs[1])
    _lks.new(_bs.outputs[0], _mix.inputs[2])
    _lks.new(_mix.outputs[0], _out.inputs["Surface"])
# kulit outline solidify gembor menutupi badan di Cycles
# (hitam penuh): lepas modifier solidify gembor, hijau jelas
for _o in gembor.children_recursive:
    for _m in list(_o.modifiers):
        if _m.type == 'SOLIDIFY':
            _o.modifiers.remove(_m)
botol_warung = []
for i in range(7):
    b = BI.buat_botol_irigasi(f"DarmanBotolWarung{i}",
        (5.75 + (i % 4) * 0.36, -6.75 + (i // 4) * 0.40, 0.40), 1.4,
        warna_tutup=warna[i % 6][0], warna_label=warna[i % 6][1],
        pakai_tanah=False, animasi=False)
    b.rotation_euler = (math.pi, 0, i * 0.7)
    botol_warung.append(b)
botol_tangan = BI.buat_botol_irigasi("DarmanBotolTangan", (0, 0, 0),
    1.5, pakai_tanah=False, animasi=False, ukuran_tetes=2.0)

# dinding tanah penutup strip krem X-ray: di belakang potongan,
# permukaan atas rata puncak bedengan 0,19, turun ke -1,6
# supaya bawah frame X-ray tanah coklat, bukan horizon krem.
_m_tanah_penutup = mat_simple("DarmanTanahPenutup", (0.30, 0.16, 0.08), 0.95)
bpy.ops.mesh.primitive_cube_add(location=(11.0, 1.20, -0.70))
tanah_penutup = bpy.context.object
tanah_penutup.name = "DarmanTanahPenutupXray"
tanah_penutup.scale = (2.6, 0.45, 0.90)
bpy.ops.object.transform_apply(scale=True)
tanah_penutup.data.materials.append(_m_tanah_penutup)

col = bpy.data.collections.get("Aset_Darman_BotolCabai") or \
    bpy.data.collections.new("Aset_Darman_BotolCabai")
if col.name not in [c.name for c in scene.collection.children]:
    scene.collection.children.link(col)
for root in [kebun_subur, kebun_muda, xray, gembor, botol_tangan,
             tanah_penutup] + botol + botol_warung:
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)

for _root in botol_warung + [botol_tangan]:
    for _o in _root.children_recursive:
        if "tetes" in _o.name or "riak" in _o.name:
            _o.hide_render = True
            _o["sembunyi_permanen"] = True
def aset(root, on):
    for x in [root] + list(root.children_recursive):
        if x.get("sembunyi_permanen"):
            x.hide_render = True
            continue
        x.hide_render = not on

# sembunyikan jauh + aset cerita lain + kunang/semak (still)
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.name.startswith(
            ("AM_", "BTL_", "Darman", "GemborDarman")):
        p = o.matrix_world.translation
        if min((p.x - 12) ** 2 + (p.y - 2) ** 2,
               (p.x - 6) ** 2 + (p.y + 5) ** 2) > 22 ** 2:
            o.hide_render = True
    if "kunang" in o.name.lower() and not o.name.startswith(
            ("BTL_", "Darman")):
        o.hide_render = True
    if o.name.startswith(("RM_semak", "semak_nyata", "semak_halaman",
                          "semak_jalan")):
        o.hide_render = True
    if o.name.split('.')[0] == "gigi":
        o.hide_render = True
for c in bpy.data.collections:
    if c.name.startswith("Aset_") and c.name not in (
            "Aset_Darman_BotolCabai", "Aset_Listrik_Desa",
            "Aset_Ramai_Desa"):
        for o in c.objects:
            o.hide_render = True

# awan + burung jauh elemen hidup (pola Bu Wati, koordinat utara)
rng = random.Random(41)
AWAN = []
_m_awan = mat_simple("DarmanAwan", (1.0, 0.99, 0.97), 1.0,
                     emit=0.70, alpha=0.98)
for i, _apos in enumerate(((14, 46, 15.5), (30, 38, 16.5),
                           (4, 56, 17.5), (38, 48, 15.0))):
    r = bpy.data.objects.new(f"darman_awan_{i}", None)
    scene.collection.objects.link(r); r.location = _apos
    for j in range(8):
        bpy.ops.mesh.primitive_uv_sphere_add(
            location=(j * 2.6 - 9.1, rng.uniform(-1.2, 1.2),
                      rng.uniform(-0.4, 2.4)))
        o = bpy.context.object
        o.name = f"darman_awan_gumpal_{i}_{j}"
        o.scale = (4.6, 2.6, 2.3); o.parent = r
        o.data.materials.append(_m_awan); o.visible_shadow = False
    AWAN.append((r, _apos[0]))
BURUNG = []
_m_burung = mat_simple("DarmanBurung", (0.12, 0.12, 0.16), 0.9)
for i in range(3):
    r = bpy.data.objects.new(f"darman_burung_{i}", None)
    scene.collection.objects.link(r)
    bpy.ops.mesh.primitive_uv_sphere_add(location=(0, 0, 0))
    o = bpy.context.object; o.name = f"darman_burung_badan_{i}"
    o.scale = (0.09, 0.20, 0.07); o.parent = r
    o.data.materials.append(_m_burung)
    sayap = []
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(location=(0.30 * sx, 0, 0.02))
        s = bpy.context.object; s.name = f"darman_burung_sayap_{i}_{sx}"
        s.scale = (0.55, 0.16, 0.015); s.parent = r
        s.data.materials.append(_m_burung); sayap.append(s)
    BURUNG.append((r, sayap, i * 2.1))

# ---------- cast warga Claude v3 ----------
CAST = {"darman": "AM_pak_bambang", "ramlah": "AM_bu_ani",
        "mira": "AM_bu_mira", "darto": "AM_darto",
        "rina": "AM_rina", "budi": "AM_budi"}
AM = {}
for _k, _n in CAST.items():
    _o = bpy.data.objects.get(_n)
    if _o is None:
        raise RuntimeError(f"cast hilang: {_n}")
    AM[_k] = _o
# audit anti-tembus mencari part "kepala": mesh wajah v3 bernama
# __muka (pria tanpa hijab_kepala -> audit fallback seluruh badan
# = safe-zone palsu x -4, still lama). Samakan nama runtime.
for _o in AM.values():
    _muka = bpy.data.objects.get(_o.name + "__muka")
    if _muka:
        _muka.name = _o.name + "__muka_kepala"
SEMUA_AM = [o for o in bpy.data.objects
            if o.name.startswith("AM_") and o.parent is None]
AM_BASE = {k: (tuple(o.location), tuple(o.rotation_euler),
               tuple(o.scale)) for k, o in AM.items()}
SENDI = {}
for _k, _o in AM.items():
    SENDI[_k] = {}
    for _j in ("pinggul", "pinggang", "dada", "leher", "kepala",
               "pusatkepala", "bahu_L", "siku_L", "tangan_L",
               "bahu_R", "siku_R", "tangan_R", "paha_L", "lutut_L",
               "ankle_L", "paha_R", "lutut_R", "ankle_R",
               "muka_kepala", "lidah"):
        _c = bpy.data.objects.get(_o.name + "__" + _j)
        if _c:
            SENDI[_k][_j] = _c
    SENDI[_k]["_pinggul_z"] = SENDI[_k]["pinggul"].location.z
print("CAST", {k: v.name for k, v in AM.items()}, flush=True)

def _sembunyi(o, val):
    if o.hide_render != val:
        o.hide_render = val
_cast_terakhir = [None]
def hanya(cast):
    kunci = frozenset(cast)
    if kunci == _cast_terakhir[0]:
        return
    _cast_terakhir[0] = kunci
    for o in SEMUA_AM:
        on = o in [AM[k] for k in cast]
        for x in [o] + list(o.children_recursive):
            _sembunyi(x, not on)
    for k, o in AM.items():
        if k not in cast:
            o.location = (60.0, 60.0, -5.0)
    for k in cast:
        for x in AM[k].children_recursive:
            if "__aliran" in x.name or "__tetes" in x.name:
                _sembunyi(x, True)

# ---------- pose cekatan rig v3 ----------
# _P(expr, lengan_kiri(x,out), lengan_kanan(x,out), siku(L,R),
#    kepala_pitch(+menunduk), condong(+bungkuk), jongkok,
#    paha(L,R x- ke depan), lutut(L,R x+ tekuk))
def _P(expr, lk, rk, siku=(-14, -14), kepala=0, condong=2,
       jongkok=0.0, paha=(0, 0), lutut=(0, 0)):
    return {"expr": expr, "lk": lk, "rk": rk, "siku": siku,
            "kepala": kepala, "condong": condong, "jongkok": jongkok,
            "paha": paha, "lutut": lutut}
P_DIAM = _P("senyum", (-8, 10), (-8, 10), (-12, -12), 2, 2)
P_TENANG = _P("senyum", (-18, 16), (-26, 14), (-20, -24), 4, 3)
P_HERAN = _P("kaget", (-42, 34), (-42, 34), (-26, -26), 6, 5)
P_HERAN2 = _P("kaget", (-30, 44), (-58, 26), (-18, -30), 2, 4)
P_KAGET = _P("kaget", (-24, 62), (-24, 62), (-20, -20), -6, 0)
P_BICARA = _P("senyum", (-34, 22), (-58, 18), (-28, -34), 0, 5)
P_BICARA2 = _P("senyum", (-58, 18), (-34, 22), (-34, -28), 3, 5)
P_BICARA_HERAN = _P("kaget", (-48, 30), (-66, 22), (-30, -36), 4, 7)
P_DENGAR = _P("senyum", (-22, 18), (-22, 18), (-34, -34), 8, 6)
P_TERTAWA = _P("tawa", (-16, 152), (-16, 152), (-22, -22), -12, -4)
P_TERTAWA2 = _P("tawa", (-30, 138), (-30, 138), (-30, -30), -7, -2)
P_TUNJUK_BAWAH = _P("senyum", (-20, 16), (-72, 12), (-16, -10), 16, 10)
P_TUNJUK_BOTOL = _P("senyum", (-24, 20), (-84, 16), (-20, -8), 10, 8)
P_TUNJUK_LANGIT = _P("senyum", (-24, 18), (-152, 20), (-18, -10), -18, -2)
P_TANCAP = _P("senyum", (-38, 26), (-62, 14), (-24, -18), 22, 48,
              jongkok=0.145, paha=(-52, -46), lutut=(72, 64))
P_TANCAP2 = _P("senyum", (-44, 30), (-54, 18), (-30, -26), 26, 52,
               jongkok=0.155, paha=(-54, -48), lutut=(74, 66))
P_PASANG = _P("senyum", (-40, 24), (-60, 14), (-26, -20), 20, 44,
              jongkok=0.13, paha=(-48, -42), lutut=(68, 60))
P_LUBANGI = _P("senyum", (-64, 20), (-58, 16), (-42, -38), 24, 14)
P_LUBANGI2 = _P("senyum", (-58, 16), (-66, 20), (-38, -44), 28, 16)
P_PEGANG_GEMBOR = _P("kaget", (-30, 26), (-56, 20), (-24, -30), 8, 10,
                     jongkok=0.02, paha=(-16, -12), lutut=(22, 18))
P_KAGUM = _P("kaget", (-36, 58), (-36, 58), (-24, -24), -4, 2)
P_SEMANGAT = _P("senyum", (-20, 132), (-20, 132), (-20, -20), -8, 0)
P_TEPUK = _P("senyum", (-62, 14), (-62, 14), (-30, -30), 2, 5)
P_TEPUK2 = _P("senyum", (-54, 22), (-54, 22), (-24, -24), 5, 5)
P_LAMBAI = _P("senyum", (-16, 14), (-24, 128), (-16, -18), -2, 1)
P_LAMBAI2 = _P("senyum", (-16, 14), (-40, 112), (-16, -26), 1, 1)
P_AMBIL = _P("senyum", (-36, 24), (-66, 14), (-22, -16), 24, 54,
             jongkok=0.145, paha=(-52, -46), lutut=(72, 64))
P_JELAS = _P("senyum", (-52, 34), (-52, 34), (-26, -26), 2, 6)
P_JELAS2 = _P("senyum", (-66, 24), (-40, 30), (-20, -32), 0, 6)
SEQ = {
    "diam": [(0.95, P_DIAM), (0.9, P_TENANG)],
    "tenang": [(0.95, P_TENANG), (0.9, P_DIAM)],
    "heran": [(0.7, P_HERAN), (0.65, P_HERAN2)],
    "kaget": [(0.35, P_DIAM), (1.0, P_KAGET), (0.85, P_HERAN)],
    "bicara": [(0.8, P_BICARA), (0.75, P_BICARA2)],
    "bicara_heran": [(0.75, P_BICARA_HERAN), (0.7, P_HERAN)],
    "dengar": [(0.9, P_DENGAR), (0.85, P_TENANG)],
    "tertawa": [(0.8, P_TERTAWA), (0.65, P_TERTAWA2)],
    "tunjuk_bawah": [(0.85, P_TUNJUK_BAWAH), (0.8, P_TUNJUK_BOTOL)],
    "tunjuk_botol": [(0.85, P_TUNJUK_BOTOL), (0.8, P_BICARA)],
    "tunjuk_langit": [(1.1, P_TUNJUK_LANGIT), (0.8, P_BICARA)],
    "tancap": [(0.65, P_TANCAP), (0.6, P_TANCAP2)],
    "pasang": [(0.65, P_PASANG), (0.6, P_TANCAP)],
    "lubangi": [(0.55, P_LUBANGI), (0.5, P_LUBANGI2)],
    "pegang_gembor": [(0.85, P_PEGANG_GEMBOR), (0.8, P_BICARA_HERAN)],
    "kagum": [(0.75, P_KAGUM), (0.7, P_HERAN)],
    "semangat": [(0.75, P_SEMANGAT), (0.7, P_KAGUM)],
    "tepuk": [(0.55, P_TEPUK), (0.5, P_TEPUK2)],
    "lambai": [(0.75, P_LAMBAI), (0.6, P_LAMBAI2)],
    "ambil": [(0.7, P_AMBIL), (0.65, P_TANCAP)],
    "jelas": [(0.8, P_JELAS), (0.75, P_JELAS2)],
}
BOB_SEQ = {"tertawa": 1.0, "semangat": 0.5}

def _pose_campur(seq_nama, t):
    """Pose-to-pose smootherstep 0,45 dtk (paten cekatan):
    tahan pose, lalu campur ke pose berikut di 0,45 dtk akhir
    tiap segmen; ekspresi berganti di tengah campuran."""
    seq = SEQ[seq_nama]
    total = sum(d for d, _ in seq)
    tt = t % total
    acc = 0.0
    for i, (d, pose) in enumerate(seq):
        if tt < acc + d or i == len(seq) - 1:
            sisa = acc + d - tt
            berikut = seq[(i + 1) % len(seq)][1]
            if sisa < 0.45:
                k = _halus5(1.0 - sisa / 0.45)
                hasil = {}
                for kunci in pose:
                    a, b = pose[kunci], berikut[kunci]
                    if isinstance(a, tuple):
                        hasil[kunci] = tuple(_lerp(a[j], b[j], k)
                                             for j in range(len(a)))
                    elif isinstance(a, (int, float)):
                        hasil[kunci] = _lerp(a, b, k)
                    else:
                        hasil[kunci] = b if k > 0.5 else a
                return hasil
            return dict(pose)
        acc += d
    return dict(seq[0][1])

def terapkan_pose(nama, seq_nama, t, tg):
    r = AM[nama]; d = SENDI[nama]
    p = _pose_campur(seq_nama, t)
    for j in ("pinggul", "pinggang", "dada", "leher", "kepala",
              "bahu_L", "siku_L", "tangan_L", "bahu_R", "siku_R",
              "tangan_R", "paha_L", "lutut_L", "ankle_L",
              "paha_R", "lutut_R", "ankle_R"):
        if j in d:
            d[j].rotation_euler = (0, 0, 0)
    napas = math.sin(tg * 2 * math.pi * 0.28 + _fase(nama) * 6.28)
    bob = BOB_SEQ.get(seq_nama, 0.0)
    g = math.sin(tg * 2 * math.pi * 2.6 + _fase(nama) * 6.28) if bob else 0.0
    d["pinggul"].location.z = d["_pinggul_z"] - p["jongkok"] \
        + 0.006 * napas + (abs(g) * 0.010 * bob)
    condong = p["condong"] + (3.0 * g * bob)
    d["pinggang"].rotation_euler = (math.radians(condong), 0, 0)
    # lead-follow: dada menyusul kepala dengan jeda fase
    _follow = 1.6 * math.sin(tg * 0.9 + _fase(nama) * 6.28 - 0.65)
    d["dada"].rotation_euler = (math.radians(condong * 0.35),
                                0, math.radians(_follow))
    _lead = 2.2 * math.sin(tg * 0.9 + _fase(nama) * 6.28)
    kepala = p["kepala"] - condong * 0.45 + (6.0 * g * bob) \
        + 1.3 * math.sin(tg * 1.15 + 1.0)
    d["kepala"].rotation_euler = (math.radians(kepala), 0,
        math.radians(_lead + 1.6 * math.sin(tg * 0.8)))
    for sisi, lk, sk in (("L", p["lk"], p["siku"][0]),
                         ("R", p["rk"], p["siku"][1])):
        x, keluar = lk
        keluar += 1.4 * napas
        tanda = -1 if sisi == "L" else 1
        d["bahu_" + sisi].rotation_euler = (
            math.radians(x), math.radians(tanda * keluar), 0)
        # siku HANYA tekuk ke depan -70..-6, tidak pernah terbalik
        d["siku_" + sisi].rotation_euler = (
            math.radians(max(-70.0, min(-6.0, sk))), 0, 0)
    for i, sisi in enumerate(("L", "R")):
        paha, lutut = p["paha"][i], p["lutut"][i]
        d["paha_" + sisi].rotation_euler = (math.radians(paha), 0, 0)
        d["lutut_" + sisi].rotation_euler = (math.radians(lutut), 0, 0)
        d["ankle_" + sisi].rotation_euler = (
            math.radians(max(-30.0, min(30.0, -(paha + lutut)))), 0, 0)
    return p

def _jalan_pose(nama, s, tg):
    """Jalan cekatan: siklus langkah 0,50 m (~2 langkah/dtk pada
    1 m/dtk), paha bergantian, lutut menekuk saat mengayun,
    lengan berlawanan, badan memantul."""
    d = SENDI[nama]
    ph = math.pi * s / 0.50
    fase, kos = math.sin(ph), math.cos(ph)
    for j in ("pinggang", "dada", "leher", "kepala"):
        d[j].rotation_euler = (0, 0, 0)
    d["pinggul"].location.z = d["_pinggul_z"] + 0.018 * abs(kos) - 0.008
    d["pinggang"].rotation_euler = (math.radians(7), 0,
                                    math.radians(3.5 * fase))
    d["kepala"].rotation_euler = (
        math.radians(-4 + 3 * math.sin(ph - 0.7)), 0,
        math.radians(-4.5 * fase))
    d["paha_L"].rotation_euler = (math.radians(-34 * fase), 0, 0)
    d["paha_R"].rotation_euler = (math.radians(34 * fase), 0, 0)
    d["lutut_L"].rotation_euler = (
        math.radians(38 * max(0.0, math.cos(ph))), 0, 0)
    d["lutut_R"].rotation_euler = (
        math.radians(38 * max(0.0, math.cos(ph + math.pi))), 0, 0)
    for sisi in ("L", "R"):
        paha = math.degrees(d["paha_" + sisi].rotation_euler.x)
        lutut = math.degrees(d["lutut_" + sisi].rotation_euler.x)
        d["ankle_" + sisi].rotation_euler = (
            math.radians(max(-30.0, min(30.0, -(paha + lutut)))), 0, 0)
    d["bahu_L"].rotation_euler = (math.radians(28 * fase),
                                  math.radians(-12), 0)
    d["bahu_R"].rotation_euler = (math.radians(-28 * fase),
                                  math.radians(12), 0)
    d["siku_L"].rotation_euler = (math.radians(-14 - 4 * fase), 0, 0)
    d["siku_R"].rotation_euler = (math.radians(-14 + 4 * fase), 0, 0)
    return {"expr": "senyum"}

# IK tangan ke target genggam (grid-search di-cache, pola still
# tapi target kini terjangkau berkat jongkok+bungkuk)
_IK_CACHE = {}
_IK_LAST = {}
def _tangan_ke_cache(nama, side, target):
    r = AM[nama]; d = SENDI[nama]
    kunci = (nama, side, tuple(round(v, 2) for v in target),
             tuple(round(v, 2) for v in r.location),
             round(r.rotation_euler.z, 2),
             round(d["pinggul"].location.z * 25) / 25,
             round(d["pinggang"].rotation_euler.x * 25) / 25)
    if kunci in _IK_CACHE:
        return _IK_CACHE[kunci]
    arm = d["bahu_" + side]; elb = d["siku_" + side]
    hand = d["tangan_" + side]
    elb.rotation_euler = (math.radians(-16), 0, 0)
    tgt = Vector(target); best = None
    last = _IK_LAST.get((nama, side, tuple(round(v, 2) for v in target)))
    if last:
        bx, by, bs = last
        arm.rotation_euler = (math.radians(bx), math.radians(by), 0)
        elb.rotation_euler = (math.radians(bs), 0, 0)
        bpy.context.view_layer.update()
        best = ((hand.matrix_world.translation - tgt).length, bx, by, bs)
        for step in (6.0, 2.0, 0.5, 0.1):
            improved = True
            while improved:
                improved = False
                for dx, dy, ds in ((step,0,0),(-step,0,0),(0,step,0),
                                   (0,-step,0),(0,0,step),(0,0,-step)):
                    ns = max(-65.0, min(-8.0, bs + ds))
                    arm.rotation_euler = (math.radians(bx + dx),
                                          math.radians(by + dy), 0)
                    elb.rotation_euler = (math.radians(ns), 0, 0)
                    bpy.context.view_layer.update()
                    dist = (hand.matrix_world.translation - tgt).length
                    if dist < best[0] - 1e-6:
                        best = (dist, bx + dx, by + dy, ns)
                        bx, by, bs = bx + dx, by + dy, ns; improved = True
        _IK_CACHE[kunci] = (bx, by, bs, best[0])
        _IK_LAST[(nama, side, tuple(round(v, 2) for v in target))] = (bx, by, bs)
        return _IK_CACHE[kunci]
    for x in range(-170, 31, 16):
        for y in range(-160, 161, 16):
            arm.rotation_euler = (math.radians(x), math.radians(y), 0)
            bpy.context.view_layer.update()
            dist = (hand.matrix_world.translation - tgt).length
            if best is None or dist < best[0]:
                best = (dist, x, y)
    _, bx, by = best; bs = -16.0
    best = (best[0], bx, by, bs)
    for step in (4.0, 2.0, 0.5, 0.1):
        improved = True
        while improved:
            improved = False
            for dx, dy, ds in ((step,0,0),(-step,0,0),(0,step,0),
                               (0,-step,0),(0,0,step),(0,0,-step)):
                ns = max(-65.0, min(-8.0, bs + ds))
                arm.rotation_euler = (math.radians(bx + dx),
                                      math.radians(by + dy), 0)
                elb.rotation_euler = (math.radians(ns), 0, 0)
                bpy.context.view_layer.update()
                dist = (hand.matrix_world.translation - tgt).length
                if dist < best[0] - 1e-6:
                    best = (dist, bx + dx, by + dy, ns)
                    bx, by, bs = bx + dx, by + dy, ns; improved = True
    _IK_CACHE[kunci] = (bx, by, bs, best[0])
    _IK_LAST[(nama, side, tuple(round(v, 2) for v in target))] = (bx, by, bs)
    print("IK_TANGAN", nama, side, "jarak", round(best[0], 4), flush=True)
    return _IK_CACHE[kunci]

# ---------- shot list 17 baris / 46 shot ----------
# shot(nama, chunk, cast, kamera, target, lensa, gerak
#      (dpos, dtgt, dlensa), bobot placeholder dtk, fase cahaya
#      (p0,p1) 0 pagi 0,25 siang 0,55 sore, utama, mode)
# mode: kebun muda/subur/None, xray, gembor tanah/tangan/None,
# warung_botol, botol_tangan, clip (clip_start awal,akhir)
SHOTS = []
def shot(nama, chunk, cast, loc, target, lens, gerak, bobot,
         fase, utama, mode=None):
    SHOTS.append((nama, chunk, set(cast), loc, target, lens,
                  gerak, bobot, fase, utama, mode or {}))
def M(kebun="muda", xray=False, gembor=None, warung_botol=False,
      botol_tangan=False, clip=(0.02, 0.02)):
    return {"kebun": kebun, "xray": xray, "gembor": gembor,
            "warung_botol": warung_botol,
            "botol_tangan": botol_tangan, "clip": clip}
PAGI = (0.02, 0.05); SIANG = (0.22, 0.25); SORE = (0.52, 0.58)
DORONG = ((0.22, 0.30, 0.03), (0.04, 0.06, 0.01), 3)
DORONG_CU = ((0.10, 0.16, 0.02), (0, 0.03, 0), 4)
# 1 narator hook: tancap botol terbalik, tetangga bingung
shot("01a_hook_botol_tetes_cu", 1, {"darman"},
     (11.95, -0.62, 0.66), (11.08, 0.62, 0.42), 52,
     DORONG_CU, 2.1, PAGI, "botol", M())
shot("01b_hook_wide_tancap", 1, {"darman", "ramlah", "mira"},
     (12.6, -7.3, 2.4), (11.9, 1.2, 0.7), 31,
     DORONG, 2.9, PAGI, "darman", M())
shot("01c_reaksi_tetangga_heran", 1, {"ramlah", "mira"},
     (11.75, -5.9, 1.9), (11.75, 0.0, 0.95), 30,
     DORONG_CU, 1.6, PAGI, "ramlah", M())
# 2 narator sawah hijau + kumpul botol bekas warung
shot("02a_kebun_sawah_hijau_wide", 2, {"darman"},
     (8.6, -7.6, 3.1), (12.4, 2.6, 0.5), 32,
     ((0.5, 0.6, 0.1), (0.1, 0.1, 0), 2), 2.2, PAGI, "kebun", M())
shot("02b_warung_kumpul_botol", 2, {"darman", "budi", "rina"},
     (10.2, -9.2, 2.0), (6.1, -5.6, 0.8), 36,
     DORONG, 2.6, PAGI, "darman", M(warung_botol=True))
shot("02c_botol_bekas_warung_cu", 2, {"darman"},
     (7.7, -8.6, 1.45), (6.15, -6.3, 0.55), 42,
     DORONG_CU, 1.7, PAGI, "botol_warung", M(warung_botol=True))
# 3 Ramlah dialog heran
shot("03a_dialog_heran", 3, {"ramlah", "darman"},
     (10.95, -4.3, 1.65), (10.95, 0.15, 0.95), 40,
     DORONG, 2.4, SIANG, "ramlah", M())
shot("03b_ramlah_bicara_cu", 3, {"ramlah"},
     (9.55, -2.15, 1.45), (10.35, 0.15, 1.25), 46,
     DORONG_CU, 1.7, SIANG, "ramlah", M())
shot("03c_darman_senyum_reaksi", 3, {"darman"},
     (12.35, -2.4, 1.5), (11.45, 0.2, 1.05), 44,
     DORONG_CU, 1.5, SIANG, "darman", M())
# 4 Darman tertawa menjawab
shot("04a_darman_tertawa", 4, {"darman", "ramlah"},
     (10.95, -4.3, 1.7), (10.95, 0.2, 0.95), 40,
     DORONG, 2.2, SIANG, "darman", M())
shot("04b_darman_tertawa_cu", 4, {"darman"},
     (12.35, -2.15, 1.45), (11.55, 0.15, 1.25), 46,
     DORONG_CU, 1.5, SIANG, "darman", M())
shot("04c_ramlah_heran_reaksi", 4, {"ramlah"},
     (9.55, -2.15, 1.45), (10.35, 0.15, 1.25), 46,
     DORONG_CU, 1.4, SIANG, "ramlah", M())
# 5 narator lubangi tutup, isi air, pasang terbalik dekat akar
shot("05a_lubangi_tutup_cu", 5, {"darman"},
     (10.9, -2.9, 1.4), (11.0, 0.05, 0.92), 44,
     DORONG_CU, 2.4, SIANG, "botol_tangan", M(botol_tangan=True))
shot("05b_pasang_terbalik_akar", 5, {"darman", "ramlah"},
     (11.2, -4.2, 1.8), (11.5, 1.4, 0.7), 35,
     DORONG, 2.6, SIANG, "darman", M())
shot("05c_botol_terpasang_tetes_cu", 5, set(),
     (11.55, -0.75, 0.55), (12.05, 0.72, 0.38), 52,
     DORONG_CU, 1.8, SIANG, "botol", M())
# 6 Ramlah: kenapa tidak gembor saja
shot("06a_gembor_vs_botol_dialog", 6, {"ramlah", "darman"},
     (11.0, -4.1, 1.7), (11.0, 0.3, 0.85), 38,
     DORONG, 2.5, SIANG, "ramlah", M(gembor="tangan"))
shot("06b_gembor_hijau_cu", 6, {"ramlah"},
     (9.55, -2.4, 1.35), (10.5, 0.25, 0.92), 42,
     DORONG_CU, 1.7, SIANG, "gembor", M(gembor="tangan"))
shot("06c_darman_dengar_reaksi", 6, {"darman"},
     (12.35, -2.15, 1.45), (11.55, 0.15, 1.25), 46,
     DORONG_CU, 1.4, SIANG, "darman", M(gembor="tanah"))
# 7 Darman: disiram biasa cepat menguap, siang panas
shot("07a_tunjuk_langit_panas", 7, {"darman", "ramlah"},
     (11.0, -4.1, 1.45), (11.0, 0.5, 1.05), 38,
     DORONG, 2.5, SIANG, "darman", M(gembor="tanah"))
shot("07b_darman_bicara_cu", 7, {"darman"},
     (12.35, -2.15, 1.45), (11.55, 0.15, 1.25), 46,
     DORONG_CU, 1.7, SIANG, "darman", M(gembor="tanah"))
shot("07c_tetes_tanah_cu", 7, set(),
     (10.82, -0.28, 0.55), (11.08, 0.62, 0.40), 58,
     DORONG_CU, 1.5, SIANG, "botol", M(gembor="tanah"))
# 8 narator X-ray: kamera masuk tanah, air ke akar
shot("08a_xray_kamera_masuk_tanah", 8, set(),
     (11.08, -2.6, 1.15), (11.10, 0.62, 0.10), 50,
     ((0, 1.75, -1.25), (0, 0, -0.06), 12), 2.6, SIANG, "xray",
     M(kebun=None, xray=True, clip=(0.02, 1.41)))
shot("08b_xray_jalur_air_akar", 8, set(),
     (11.08, -0.85, -0.10), (11.10, 0.62, 0.04), 62,
     ((0.06, 0.10, 0.02), (0.02, 0, 0), 3), 2.4, SIANG, "xray",
     M(kebun=None, xray=True, clip=(1.41, 1.41)))
shot("08c_xray_tetes_ke_akar_cu", 8, set(),
     (10.80, -0.38, 0.06), (11.02, 0.62, 0.08), 54,
     ((0.08, 0.10, 0.01), (0.03, 0, -0.02), 4), 2.0, SIANG, "xray",
     M(kebun=None, xray=True, clip=(0.94, 0.94)))
# 9 narator tetes, tanah lembap, daun subur
shot("09a_tanah_lembap_cu", 9, set(),
     (11.55, -0.75, 0.55), (12.05, 0.72, 0.38), 52,
     DORONG_CU, 1.9, SIANG, "botol", M(gembor="tanah"))
shot("09b_daun_muda_goyang_cu", 9, set(),
     (11.35, -0.35, 0.72), (12.15, 0.85, 0.50), 54,
     DORONG_CU, 1.7, SIANG, "cabai", M(gembor="tanah"))
shot("09c_kebun_muda_deret_wide", 9, {"darman", "ramlah"},
     (12.2, -6.2, 2.2), (11.9, 1.3, 0.7), 34,
     DORONG, 1.8, SIANG, "kebun", M(gembor="tanah"))
# 10 Ramlah: penyiram otomatis?
shot("10a_pov_ramlah_deret", 10, {"ramlah"},
     (8.85, -3.7, 1.6), (11.6, 1.2, 0.6), 38,
     DORONG, 2.0, SIANG, "ramlah", M(gembor="tanah"))
shot("10b_ramlah_kagum_cu", 10, {"ramlah"},
     (9.55, -2.15, 1.45), (10.35, 0.15, 1.25), 46,
     DORONG_CU, 1.5, SIANG, "ramlah", M(gembor="tanah"))
shot("10c_botol_deret_tetes_cu", 10, set(),
     (10.55, -0.55, 0.62), (11.35, 0.75, 0.42), 50,
     ((0.35, 0.12, 0.02), (0.30, 0.05, 0), 3), 1.6, SIANG, "botol",
     M(gembor="tanah"))
# 11 Darman: betul, tanpa listrik/pompa, isi ulang
shot("11a_dialog_otomatis", 11, {"darman", "ramlah"},
     (11.0, -4.1, 1.7), (11.0, 0.3, 0.9), 38,
     DORONG, 2.6, SIANG, "darman", M(gembor="tanah"))
shot("11b_darman_jelas_cu", 11, {"darman"},
     (12.35, -2.15, 1.45), (11.55, 0.15, 1.25), 46,
     DORONG_CU, 1.8, SIANG, "darman", M(gembor="tanah"))
shot("11c_isi_ulang_botol", 11, {"darman", "ramlah"},
     (11.2, -4.2, 1.8), (11.5, 1.4, 0.7), 35,
     DORONG, 2.0, SIANG, "darman", M(gembor="tanah",
     botol_tangan=True))
# 12 narator sebulan kemudian subur, hemat Rp150.000
shot("12a_atas_pola_bedengan", 12, {"darman", "ramlah"},
     (12.0, -3.4, 7.6), (12.0, 2.1, 0.2), 36,
     ((0, 0.4, 0.5), (0, 0.1, 0), 2), 2.2, SIANG, "kebun",
     M(kebun="subur", gembor="tanah"))
shot("12b_sebulan_subur_ramai", 12, {"darman", "ramlah", "mira", "darto"},
     (12.2, -7.7, 2.4), (11.9, 1.4, 0.7), 32,
     DORONG, 2.8, SIANG, "darman", M(kebun="subur", gembor="tanah"))
shot("12c_cabai_merah_botol_cu", 12, set(),
     (11.35, -0.35, 0.72), (12.15, 0.85, 0.50), 54,
     DORONG_CU, 1.9, SIANG, "cabai", M(kebun="subur", gembor="tanah"))
shot("12d_darman_tunjuk_subur_cu", 12, {"darman"},
     (11.35, -2.15, 1.45), (10.65, 0.15, 1.25), 46,
     DORONG_CU, 1.9, SIANG, "darman", M(kebun="subur", gembor="tanah"))
shot("12e_ramlah_kagum_subur", 12, {"ramlah"},
     (10.8, -2.7, 1.45), (11.6, -0.5, 1.2), 44,
     DORONG_CU, 1.6, SIANG, "ramlah", M(kebun="subur", gembor="tanah"))
# 13 Ramlah ikut bikin
shot("13a_ramlah_ikut_bikin", 13, {"ramlah", "darman"},
     (11.0, -4.1, 1.7), (11.0, 0.3, 0.9), 38,
     DORONG, 2.2, SIANG, "ramlah", M(kebun="subur", gembor="tanah"))
shot("13b_ramlah_semangat_cu", 13, {"ramlah"},
     (9.55, -2.15, 1.45), (10.35, 0.15, 1.25), 46,
     DORONG_CU, 1.5, SIANG, "ramlah", M(kebun="subur", gembor="tanah"))
shot("13c_warga_ikut_semangat", 13, {"mira", "darto", "ramlah"},
     (12.2, -7.7, 2.3), (11.9, 1.0, 0.8), 31,
     DORONG, 1.7, SIANG, "mira", M(kebun="subur", gembor="tanah"))
# 14 Darman: ambil saja, bermanfaat
shot("14a_dialog_ambil_saja", 14, {"darman", "ramlah"},
     (11.0, -4.1, 1.7), (11.0, 0.3, 0.9), 38,
     DORONG, 2.4, SORE, "darman", M(kebun="subur", gembor="tanah"))
shot("14b_darman_senyum_cu", 14, {"darman"},
     (12.35, -2.15, 1.45), (11.55, 0.15, 1.25), 46,
     DORONG_CU, 1.6, SORE, "darman", M(kebun="subur", gembor="tanah"))
# 15 narator sore warung kumpul botol bersama
shot("15a_sore_warung_bersama", 15,
     {"ramlah", "darman", "mira", "rina", "budi"},
     (10.9, -10.9, 2.1), (6.3, -5.9, 0.85), 31,
     DORONG, 2.6, SORE, "ramlah", M(kebun="subur", warung_botol=True))
shot("15b_ramlah_ambil_botol", 15, {"ramlah", "darman"},
     (9.1, -9.2, 1.8), (6.1, -6.0, 0.85), 36,
     DORONG, 2.2, SORE, "ramlah", M(kebun="subur", warung_botol=True))
shot("15c_botol_terkumpul_cu", 15, {"ramlah"},
     (7.7, -8.7, 1.5), (5.9, -6.3, 0.6), 40,
     DORONG_CU, 1.8, SORE, "botol_warung",
     M(kebun="subur", warung_botol=True))
# 16 narator sampah jadi berharga, berpikir kreatif
shot("16a_grup_warung_tertawa", 16,
     {"ramlah", "darman", "mira", "rina", "budi"},
     (10.9, -10.9, 2.1), (6.3, -5.9, 0.85), 31,
     DORONG, 2.5, SORE, "darman", M(kebun="subur", warung_botol=True))
shot("16b_botol_di_tangan_cu", 16, {"ramlah"},
     (7.6, -8.2, 1.5), (5.7, -6.1, 0.95), 44,
     DORONG_CU, 2.0, SORE, "botol_tangan_warung",
     M(kebun="subur", warung_botol=True, botol_tangan=True))
shot("16c_grup_tepuk_warung", 16,
     {"ramlah", "darman", "mira", "rina", "budi"},
     (10.2, -10.5, 1.9), (6.3, -5.9, 0.85), 32,
     DORONG, 2.2, SORE, "ramlah", M(kebun="subur", warung_botol=True))
# 17 narator CTA komentar
shot("17a_penutup_grup_lambai", 17, {"darman", "ramlah", "mira"},
     (11.9, -5.4, 1.8), (12.0, 0.9, 0.85), 36,
     DORONG, 2.4, SORE, "darman", M(kebun="subur", gembor="tanah"))
shot("17b_darman_ramlah_senyum_cu", 17, {"darman", "ramlah"},
     (11.75, -3.2, 1.55), (11.75, 0.0, 1.05), 42,
     DORONG_CU, 1.8, SORE, "darman", M(kebun="subur", gembor="tanah"))
shot("17c_zoom_out_kebun_subur", 17, {"darman", "ramlah", "mira"},
     (11.9, -5.4, 1.8), (12.0, 0.9, 0.85), 36,
     ((-0.4, -2.4, 1.5), (0.1, 0.4, 0), -4), 2.2, SORE, "kebun",
     M(kebun="subur", gembor="tanah"))
N_CHUNK = 17

# staging: S(x, y, heading, seq, move) heading derajat, wajah
# -Y lokal: 0 menghadap selatan/kamera, 90 timur, -90 barat.
# Dialog E-W berhadapan offset 18 dtk ke kamera supaya wajah
# terbaca profil 3/4. Posisi sama antar-shot satu lokasi =
# kontinu; pindah lokasi hanya ganti baris narator.
def S(x, y, heading, seq, move=None):
    return (x, y, 0.0, heading, seq, move)
D_TANCAP = S(10.88, 0.22, 135, "tancap")
R_LIHAT = S(10.45, -0.55, 55, "heran")
M_LIHAT = S(12.95, -0.70, -55, "heran")
R_DIALOG = S(10.30, 0.10, 72, "bicara_heran")
D_DIALOG = S(11.60, 0.10, -72, "dengar")
R_DENGAR = S(10.30, 0.10, 72, "dengar")
D_BICARA = S(11.60, 0.10, -72, "bicara")
STAGE = {
 "01a_hook_botol_tetes_cu": {"darman": D_TANCAP},
 "01b_hook_wide_tancap": {"darman": D_TANCAP, "ramlah": R_LIHAT,
                          "mira": M_LIHAT},
 "01c_reaksi_tetangga_heran": {"ramlah": R_LIHAT, "mira": M_LIHAT},
 "02a_kebun_sawah_hijau_wide": {"darman": S(10.60, 0.10, 25, "tunjuk_botol")},
 "02b_warung_kumpul_botol": {
    "darman": S(6.30, -6.08, -38, "ambil"),
    "budi": S(7.70, -6.10, 20, "tenang"),
    "rina": S(4.90, -6.60, -25, "heran")},
 "02c_botol_bekas_warung_cu": {"darman": S(6.30, -6.08, -38, "ambil")},
 "03a_dialog_heran": {"ramlah": R_DIALOG, "darman": D_DIALOG},
 "03b_ramlah_bicara_cu": {"ramlah": R_DIALOG},
 "03c_darman_senyum_reaksi": {"darman": D_DIALOG, "ramlah": R_DIALOG},
 "04a_darman_tertawa": {
    "darman": S(11.60, 0.10, -55, "tertawa"), "ramlah": R_DENGAR},
 "04b_darman_tertawa_cu": {"darman": S(11.60, 0.10, -55, "tertawa")},
 "04c_ramlah_heran_reaksi": {"ramlah": S(10.30, 0.10, 72, "heran")},
 "05a_lubangi_tutup_cu": {"darman": S(10.75, -0.35, 20, "lubangi")},
 "05b_pasang_terbalik_akar": {
    "darman": S(11.82, 1.26, 160, "pasang"),
    "ramlah": S(10.55, 0.75, 60, "heran")},
 "05c_botol_terpasang_tetes_cu": {},
 "06a_gembor_vs_botol_dialog": {
    "ramlah": S(10.30, 0.10, 72, "pegang_gembor"),
    "darman": D_DIALOG},
 "06b_gembor_hijau_cu": {"ramlah": S(10.30, 0.10, 72, "pegang_gembor")},
 "06c_darman_dengar_reaksi": {"darman": D_DIALOG},
 "07a_tunjuk_langit_panas": {
    "darman": S(11.60, 0.10, -60, "tunjuk_langit"),
    "ramlah": S(10.30, 0.10, 60, "kaget")},
 "07b_darman_bicara_cu": {"darman": D_BICARA},
 "07c_tetes_tanah_cu": {},
 "08a_xray_kamera_masuk_tanah": {},
 "08b_xray_jalur_air_akar": {},
 "08c_xray_tetes_ke_akar_cu": {},
 "09a_tanah_lembap_cu": {},
 "09b_daun_muda_goyang_cu": {},
 "09c_kebun_muda_deret_wide": {
    "darman": S(10.60, 0.10, 25, "tunjuk_botol"),
    "ramlah": S(11.55, -0.55, -20, "kagum")},
 "10a_pov_ramlah_deret": {"ramlah": S(9.95, -0.85, 105, "bicara_heran")},
 "10b_ramlah_kagum_cu": {"ramlah": S(10.30, 0.10, 72, "kagum")},
 "10c_botol_deret_tetes_cu": {},
 "11a_dialog_otomatis": {"darman": D_BICARA, "ramlah": R_DENGAR},
 "11b_darman_jelas_cu": {"darman": S(11.60, 0.10, -72, "jelas")},
 "11c_isi_ulang_botol": {
    "darman": S(11.70, 1.55, 60, "lubangi"),
    "ramlah": S(10.55, 0.75, 60, "kagum")},
 "12a_atas_pola_bedengan": {
    "darman": S(10.60, 0.10, 30, "tunjuk_botol"),
    "ramlah": S(13.20, 0.15, -30, "kagum")},
 "12b_sebulan_subur_ramai": {
    "darman": S(10.60, 0.10, 25, "jelas"),
    "ramlah": S(11.55, -0.55, -20, "kagum"),
    "mira": S(13.30, -0.50, 25, "tepuk"),
    "darto": S(9.95, 1.15, -25, "tenang")},
 "12c_cabai_merah_botol_cu": {},
 "12d_darman_tunjuk_subur_cu": {"darman": S(10.60, 0.10, 25, "jelas")},
 "12e_ramlah_kagum_subur": {"ramlah": S(11.55, -0.55, -20, "kagum")},
 "13a_ramlah_ikut_bikin": {
    "ramlah": S(10.30, 0.10, 72, "semangat"), "darman": D_DIALOG},
 "13b_ramlah_semangat_cu": {"ramlah": S(10.30, 0.10, 72, "semangat")},
 "13c_warga_ikut_semangat": {
    "mira": S(13.30, -0.50, 25, "semangat"),
    "darto": S(9.95, 1.15, -25, "tepuk"),
    "ramlah": S(11.55, -0.55, -20, "semangat")},
 "14a_dialog_ambil_saja": {
    "darman": S(11.60, 0.10, -72, "tunjuk_botol"),
    "ramlah": R_DENGAR},
 "14b_darman_senyum_cu": {"darman": D_BICARA},
 "15a_sore_warung_bersama": {
    "ramlah": S(5.38, -6.06, 55, "ambil"),
    "darman": S(6.85, -5.95, 20, "tertawa"),
    "mira": S(7.75, -6.90, 25, "tenang"),
    "rina": S(4.95, -7.10, -20, "tenang"),
    "budi": S(7.95, -5.90, 25, "tunjuk_botol")},
 "15b_ramlah_ambil_botol": {
    "ramlah": S(5.38, -6.06, 55, "ambil"),
    "darman": S(6.85, -5.95, 20, "tenang")},
 "15c_botol_terkumpul_cu": {
    "ramlah": S(5.38, -6.06, 55, "ambil"),
    "rina": S(4.95, -7.10, -20, "heran")},
 "16a_grup_warung_tertawa": {
    "ramlah": S(5.38, -6.06, -15, "tertawa"),
    "darman": S(6.85, -5.95, 20, "tertawa"),
    "mira": S(7.75, -6.90, 25, "tepuk"),
    "rina": S(4.95, -7.10, -20, "tepuk"),
    "budi": S(7.95, -5.90, 25, "lambai")},
 "16b_botol_di_tangan_cu": {"ramlah": S(5.40, -6.20, 15, "semangat")},
 "16c_grup_tepuk_warung": {
    "ramlah": S(5.38, -6.06, -15, "tepuk"),
    "darman": S(6.85, -5.95, 20, "lambai"),
    "mira": S(7.75, -6.90, 25, "tepuk"),
    "rina": S(4.95, -7.10, -20, "lambai"),
    "budi": S(7.95, -5.90, 25, "tepuk")},
 "17a_penutup_grup_lambai": {
    "darman": S(11.15, -0.15, 8, "lambai"),
    "ramlah": S(12.35, -0.25, -8, "lambai"),
    "mira": S(13.45, 0.35, 12, "lambai")},
 "17b_darman_ramlah_senyum_cu": {
    "darman": S(11.15, -0.15, 8, "bicara"),
    "ramlah": S(12.35, -0.25, -8, "tenang")},
 "17c_zoom_out_kebun_subur": {
    "darman": S(11.15, -0.15, 8, "lambai"),
    "ramlah": S(12.35, -0.25, -8, "lambai"),
    "mira": S(13.45, 0.35, 12, "lambai")},
}
# genggam IK ke target tetap: tangan kanan ke badan botol
# terbalik (bukan tutup di tanah: terjangkau + terlihat grip)
GRIP = {
 "01a_hook_botol_tetes_cu": {"darman": ("R", (11.08, 0.62, 0.52))},
 "01b_hook_wide_tancap": {"darman": ("R", (11.08, 0.62, 0.52))},
 "02b_warung_kumpul_botol": {"darman": ("R", (6.11, -6.35, 0.38))},
 "02c_botol_bekas_warung_cu": {"darman": ("R", (6.11, -6.35, 0.38))},
 "05b_pasang_terbalik_akar": {"darman": ("R", (12.08, 1.72, 0.52))},
 "15a_sore_warung_bersama": {"ramlah": ("R", (5.75, -6.35, 0.38))},
 "15b_ramlah_ambil_botol": {"ramlah": ("R", (5.75, -6.35, 0.38))},
 "15c_botol_terkumpul_cu": {"ramlah": ("R", (5.75, -6.35, 0.38))},
}

# ---------- timeline.json / lipsync.json ----------
def _timeline_json():
    for tj in (os.path.join(BASE, "voice", "timeline.json"),
               os.path.join(BASE, "timeline.json")):
        if os.path.exists(tj):
            break
    if not os.path.exists(tj):
        return {}
    try:
        return json.load(open(tj))
    except Exception as e:
        print("TIMELINE_JSON_GAGAL", e, flush=True)
        return {}
TJ = _timeline_json()
def _bobot_final():
    if TJ.get("chunks"):
        return {}  # slot chunk nyata yang berlaku, bukan bobot lama
    bobot = TJ.get("bobot_detik", {}) if isinstance(TJ, dict) else {}
    if not bobot and isinstance(TJ, dict):
        for s in TJ.get("shots", []) or []:
            if isinstance(s, dict) and "nama" in s:
                bobot[s["nama"]] = s.get("bobot_detik",
                                         s.get("durasi", 0))
    cocok = sum(1 for x in SHOTS if x[0] in bobot)
    return bobot if cocok >= len(SHOTS) // 2 else {}
def _slot_chunk():
    if not isinstance(TJ, dict):
        return None
    if TJ.get("chunks"):
        # format worker VO: slot = start_frame chunk s.d.
        # start_frame chunk berikut -1 (chunk1 mulai frame 1,
        # jeda awal 0,15 dtk visual hook), terakhir total_frames
        ch = sorted(TJ["chunks"], key=lambda c: c["line"])
        total = int(TJ.get("total_frames") or TJ.get("total_frame") or 0)
        if len(ch) < N_CHUNK or not total:
            return None
        batas = [1] + [int(c["start_frame"]) for c in ch[1:N_CHUNK]] \
            + [total + 1]
        return {i + 1: (batas[i], batas[i + 1] - 1)
                for i in range(N_CHUNK)}
    mulai = TJ.get("mulai_beat") or []
    total = TJ.get("total_frame") or 0
    if len(mulai) < N_CHUNK or not total:
        return None
    batas = [1] + [max(2, int(round(float(m) * FPS)))
                   for m in mulai[1:N_CHUNK]] + [int(total) + 1]
    return {i + 1: (batas[i], batas[i + 1] - 1)
            for i in range(N_CHUNK)}
REAKSI = {x[0] for x in SHOTS if "reaksi" in x[0] or x[0].endswith("_cu")}
def timeline():
    bobot = _bobot_final()
    slot = _slot_chunk()
    hasil = []
    if bobot:
        f = 1
        for x in SHOTS:
            n = max(12, int(round(float(bobot.get(x[0], x[7])) * FPS)))
            hasil.append(x[:7] + (f, f + n - 1) + x[8:])
            f += n
        return hasil
    if slot:
        for chunk in range(1, N_CHUNK + 1):
            grup = [x for x in SHOTS if x[1] == chunk]
            s0, s1 = slot[chunk]
            total_f = s1 - s0 + 1
            dur = {x[0]: x[7] for x in grup}
            skala = (total_f / FPS) / sum(dur.values())
            dur = {k: v * skala for k, v in dur.items()}
            f = s0
            for i, x in enumerate(grup):
                n = s1 - f + 1 if i == len(grup) - 1 else \
                    max(24, int(round(dur[x[0]] * FPS)))
                hasil.append(x[:7] + (f, f + n - 1) + x[8:])
                f += n
        return hasil
    f = 1
    for x in SHOTS:
        n = max(24, int(round(x[7] * FPS)))
        hasil.append(x[:7] + (f, f + n - 1) + x[8:])
        f += n
    return hasil
TL = {x[0]: (x[7], x[8]) for x in timeline()}
TOTAL_FRAME = timeline()[-1][8]
TOTAL_DETIK = TOTAL_FRAME / FPS
def T(nama, frac=0.0):
    s0, s1 = TL[nama]
    return (s0 + frac * (s1 - s0 + 1)) / FPS

# dialog: Ramlah 3,6,10,13; Darman 4,7,11,14; narasi tertutup
DIALOG = {"ramlah": [3, 6, 10, 13], "darman": [4, 7, 11, 14]}
CHUNK_AKTOR = {3: "ramlah", 4: "darman", 6: "ramlah", 7: "darman",
               10: "ramlah", 11: "darman", 13: "ramlah", 14: "darman"}
LIPSYNC_KEY = {"bu_ramlah": "ramlah", "ramlah": "ramlah",
               "pak_darman": "darman", "darman": "darman"}
LIPSYNC = {}
LIPSYNC_MODE = "placeholder-pulsa-dialog"
def _muat_lipsync():
    global LIPSYNC, LIPSYNC_MODE
    lj = os.path.join(BASE, "voice", "lipsync.json")
    if not os.path.exists(lj):
        lj = os.path.join(BASE, "lipsync.json")
    if os.path.exists(lj):
        try:
            data = json.load(open(lj))
            hasil = {}
            if isinstance(data, dict) and data.get("chunks"):
                for c in data["chunks"]:
                    aktor = {"Bu Ramlah": "ramlah",
                             "Pak Darman": "darman"}.get(c.get("speaker"))
                    if aktor:
                        digit = "".join(str(min(9, int(round(
                            float(v) * 9)))) for v in c["envelope"])
                        hasil.setdefault(aktor, []).append(
                            (float(c["start_s"]), digit))
                if hasil:
                    LIPSYNC = hasil
                    LIPSYNC_MODE = "voice/lipsync.json-envelope"
                    return
            for k, v in data.items():
                aktor = LIPSYNC_KEY.get(k, k)
                if aktor in AM:
                    hasil.setdefault(aktor, []).extend(
                        (float(a), str(b)) for a, b in v)
            if hasil:
                LIPSYNC = hasil
                LIPSYNC_MODE = "lipsync.json" + (
                    "-placeholder" if TJ.get("placeholder") else "")
                return
        except Exception as e:
            print("LIPSYNC_JSON_GAGAL", e, flush=True)
_muat_lipsync()
print("LIPSYNC_MODE", LIPSYNC_MODE,
      "TIMELINE_PLACEHOLDER", bool(TJ.get("placeholder")), flush=True)
def amp_lipsync(nama, tg):
    for mulai, digit in LIPSYNC.get(nama, ()):
        i = int((tg - mulai) * FPS)
        if 0 <= i < len(digit):
            return int(digit[i]) / 9.0
    if LIPSYNC:
        return 0.0
    for nama_shot, chunk, cast, *_ in SHOTS:
        if CHUNK_AKTOR.get(chunk) == nama and nama in cast:
            a, b = T(nama_shot), T(nama_shot, 1)
            if a <= tg < b:
                fasa = _fase(nama + nama_shot) * 6.28
                kata = 0.5 + 0.5 * math.sin(tg * 2 * math.pi * 0.9 + fasa)
                if kata < 0.22:
                    return 0.0
                suku = abs(math.sin(tg * 2 * math.pi * 3.6 + fasa)) ** 1.4
                return min(1.0, 0.18 + 0.82 * suku) * _ss((kata - 0.22) / 0.3)
    return 0.0
def set_mulut(nama, expr, amp):
    """Shape key muka v3: ekspresi dasar + buka envelope.
    Tertawa: tawa penuh + lidah, tanpa gigi. Bicara: buka
    mengikuti envelope, dasar meredup. Narasi: amp 0 tertutup."""
    d = SENDI[nama]
    muka = d.get("muka_kepala")
    if muka and muka.data.shape_keys:
        ks = muka.data.shape_keys.key_blocks
        for kb in ks[1:]:
            kb.value = 0.0
        dasar = {"senyum": "senyum", "tawa": "tawa",
                 "kaget": "kaget", "sedih": "sedih"}.get(expr, "senyum")
        if dasar in ks:
            ks[dasar].value = 1.0 if dasar == "tawa" else \
                max(0.25, 1.0 - 0.55 * amp)
        if "buka" in ks and dasar != "tawa":
            ks["buka"].value = max(0.0, min(1.0, amp))
    lidah = d.get("lidah")
    if lidah:
        _sembunyi(lidah, not (expr == "tawa" or amp > 0.35))

# ---------- manusia + grip per frame ----------
HAND_POS = {}
def manusia_update(nama_shot, cast, u, t, tg):
    stage = STAGE.get(nama_shot, {})
    pos_aktor = {}
    for n in cast:
        if n not in AM:
            continue
        r = AM[n]
        if n in stage:
            x, y, z, heading, seq, move = stage[n]
        else:
            (x, y, z), rot0, _sk = AM_BASE[n]
            heading = math.degrees(rot0[2]); seq, move = "diam", None
        ue = 0.12 * u + 0.88 * _halus5(u)
        r.scale = AM_BASE[n][2]
        if move:
            x += move[0] * ue; y += move[1] * ue
            if seq.startswith("jalan"):
                heading = math.degrees(math.atan2(move[0], -move[1]))
        r.location = (x, y, z)
        r.rotation_euler = (0, 0, math.radians(heading))
        pos_aktor[n] = ((x, y, z), heading)
        t_aktor = t + _fase(n) * 0.73
        if seq.startswith("jalan"):
            dist = math.hypot(move[0], move[1]) if move else 0
            p = _jalan_pose(n, dist * ue, tg)
        else:
            p = terapkan_pose(n, seq, t_aktor, tg)
        # grip IK target tetap sesudah pose (osilasi kecil hidup)
        grip = GRIP.get(nama_shot, {}).get(n)
        if grip:
            side, target = grip
            bx, by, bs, _dist = _tangan_ke_cache(n, side, target)
            d = SENDI[n]
            d["bahu_" + side].rotation_euler = (
                math.radians(bx + 0.8 * math.sin(tg * 2.4)),
                math.radians(by + 0.6 * math.cos(tg * 2.4)), 0)
            d["siku_" + side].rotation_euler = (
                math.radians(bs - 1.5 * math.sin(tg * 2.4)), 0, 0)
        bpy.context.view_layer.update()
        HAND_POS[n] = {}
        for side in ("L", "R"):
            HAND_POS[n][side] = tuple(
                SENDI[n]["tangan_" + side].matrix_world.translation)
        amp = amp_lipsync(n, tg) if n in DIALOG else 0.0
        set_mulut(n, p.get("expr", "senyum"), amp)
    return pos_aktor

# ---------- props per shot ----------
GEMBOR_TANAH = (9.90, 0.45, 0.0)
def props_update(nama_shot, chunk, mode, u, tg):
    aset(kebun_subur, mode.get("kebun") == "subur")
    aset(kebun_muda, mode.get("kebun") == "muda")
    for b in botol:
        aset(b, True)
    aset(xray, bool(mode.get("xray")))
    aset(tanah_penutup, bool(mode.get("xray")))
    for b in botol_warung:
        aset(b, bool(mode.get("warung_botol")))
    aset(botol_tangan, bool(mode.get("botol_tangan")))
    # botol tangan mengikuti tangan kanan pemegangnya
    if mode.get("botol_tangan"):
        pemegang = "ramlah" if nama_shot == "16b_botol_di_tangan_cu" \
            else "darman"
        if pemegang in HAND_POS:
            hx, hy, hz = HAND_POS[pemegang]["R"]
            botol_tangan.location = (hx, hy - 0.04, hz - 0.30)
            botol_tangan.rotation_euler = (
                math.radians(24 + 5 * math.sin(tg * 2.2)), 0,
                math.radians(-30 + 6 * math.sin(tg * 1.7)))
    # gembor: di tangan Ramlah (grip mengikuti tangan) / tanah
    gmode = mode.get("gembor")
    aset(gembor, gmode is not None)
    if gmode == "tangan" and "ramlah" in HAND_POS:
        hx, hy, hz = HAND_POS["ramlah"]["R"]
        gembor.rotation_euler = (0, math.radians(-14),
                                 math.radians(35))
        bpy.context.view_layer.update()
        pegang = bpy.data.objects.get("GemborDarman_pegang_atas")
        if pegang:
            off = pegang.matrix_world.translation - gembor.location
            gembor.location = Vector((hx, hy, hz)) - off
        else:
            gembor.location = (hx, hy, hz - 0.45)
    elif gmode == "tanah":
        gembor.location = GEMBOR_TANAH
        gembor.rotation_euler = (0, 0, math.radians(-35))

# ---------- cahaya pagi -> siang -> sore ----------
_CAHAYA = [
    (0.0, (-0.55, 0.42, -0.72), 5.2, (1.0, 0.84, 0.60),
     (0.99, 0.80, 0.55), (0.55, 0.75, 1.0), (0.20, 0.47, 0.96), 1.10),
    (0.25, (-0.35, 0.30, -0.89), 5.6, (1.0, 0.90, 0.72),
     (0.99, 0.85, 0.62), (0.58, 0.78, 1.0), (0.18, 0.45, 0.97), 1.12),
    (0.55, (0.82, 0.30, -0.30), 4.4, (1.0, 0.62, 0.34),
     (0.98, 0.58, 0.30), (0.62, 0.58, 0.92), (0.24, 0.36, 0.82), 0.95),
]
def cahaya_update(p):
    p = max(0.0, min(0.55, p))
    a, b = (_CAHAYA[0], _CAHAYA[1]) if p <= 0.25 else (_CAHAYA[1], _CAHAYA[2])
    k = _ss((p - a[0]) / (b[0] - a[0]))
    if SUN:
        arah = Vector(_lerp3(a[1], b[1], k)).normalized()
        SUN.rotation_euler = arah.to_track_quat("-Z", "Y").to_euler()
        SUN.data.energy = _lerp(a[2], b[2], k)
        SUN.data.color = _lerp3(a[3], b[3], k)
    ramp.color_ramp.elements[0].color = (*_lerp3(a[4], b[4], k), 1)
    mid.color = (*_lerp3(a[5], b[5], k), 1)
    ramp.color_ramp.elements[1].color = (*_lerp3(a[6], b[6], k), 1)
    bg.inputs[1].default_value = _lerp(a[7], b[7], k)
    return p

# elemen hidup: pohon/padi/rumput dekat koridor goyang sepoi.
# Hanya objek kecil berorigin dekat (mesh pulau besar dilewati:
# memutar origin jauh = ayunan raksasa).
GOYANG = []
for o in bpy.data.objects:
    if o.type != 'MESH' or o.hide_render:
        continue
    nm = o.name.lower()
    if not any(k in nm for k in ("pohon", "kelapa", "padi", "rumpun",
                                 "grass", "flower", "semak")):
        continue
    if o.name.startswith(("AM_", "BTL_", "Darman", "GemborDarman")):
        continue
    p0 = o.matrix_world.translation
    if min((p0.x - 12) ** 2 + (p0.y - 2) ** 2,
           (p0.x - 6) ** 2 + (p0.y + 5) ** 2) > 18 ** 2:
        continue
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    ukuran = max(max(q[i] for q in pts) - min(q[i] for q in pts)
                 for i in range(3))
    if ukuran > 7.0:
        continue
    GOYANG.append((o, tuple(o.rotation_euler),
                   0.010 if ukuran > 2.5 else 0.018))
GOYANG = GOYANG[:220]
print("GOYANG pohon/padi/rumput", len(GOYANG), flush=True)
def hidup(tg):
    for idx, (o, base, amp) in enumerate(GOYANG):
        fase = idx * 2.39996
        hembus = 0.65 + 0.35 * math.sin(tg * 0.45 + fase * 0.13)
        g = (math.sin(tg * 1.35 + fase) * amp
             + math.sin(tg * 2.6 + fase * 1.7) * amp * 0.4) * hembus
        o.rotation_euler = (base[0] + g, base[1] + g * 0.7,
                            base[2] + g * 0.35)
    for r, x0 in AWAN:
        r.location.x = -40 + ((x0 + 40 + tg * 0.35) % 95)
    for r, sayap, fasa in BURUNG:
        ang = tg * 0.055 + fasa
        r.location = (10 + 15 * math.cos(ang), 30 + 9 * math.sin(ang),
                      15.5 + 1.6 * math.sin(tg * 0.4 + fasa))
        r.rotation_euler = (0, 0, -ang)
        kepak = math.sin(tg * 7.0 + fasa * 3)
        for j, s_ in enumerate(sayap):
            s_.rotation_euler = (0, math.radians(
                (28 * kepak) * (1 if j else -1)), 0)

def kamera_anim(gerak, u, loc, target, lens):
    e = 0.15 * u + 0.85 * _halus5(u)
    dpos, dtgt, dlens = gerak
    pos = Vector(loc) + Vector(dpos) * e
    tgt = Vector(target) + Vector(dtgt) * e
    cam.location = pos
    cam.data.lens = lens + dlens * e
    cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
    return pos, tgt

def siapkan(f, tl, aktif=[None], frame_set=True, ringan=False):
    nama, chunk, cast, loc, target, lens, gerak, s0, s1, fase, \
        utama, mode = next(x for x in tl if x[7] <= f <= x[8])
    if frame_set:
        scene.frame_set(f)
    if nama != aktif[0]:
        aktif[0] = nama
        print("SHOT", nama, s0, s1, flush=True)
    u = (f - s0) / max(1, (s1 - s0)); t = (f - s0) / FPS
    tg = f / FPS
    hanya(cast)
    p_cahaya = cahaya_update(_lerp(fase[0], fase[1], _halus5(u)))
    manusia_update(nama, cast, u, t, tg)
    if not ringan:
        props_update(nama, chunk, mode, u, tg)
        hidup(tg)
    pos, tgt = kamera_anim(gerak, u, loc, target, lens)
    clip0, clip1 = mode.get("clip", (0.02, 0.02))
    cam.data.clip_start = _lerp(clip0, clip1, _halus5(u))
    # rumput tepat di depan lensa / di kaki aktor menutup frame
    if ringan:
        return nama, chunk, cast, pos, tgt, utama, p_cahaya, u
    kaki = [Vector((STAGE[nama][n][0], STAGE[nama][n][1], 0))
            for n in cast if n in STAGE.get(nama, {})]
    for o, _base, _amp in GOYANG:
        if o.name.startswith(("grass", "flower")):
            p = o.matrix_world.translation
            dekat = (p.x - pos.x) ** 2 + (p.y - pos.y) ** 2 < 1.44 or \
                any((p.x - k.x) ** 2 + (p.y - k.y) ** 2 < 0.16
                    for k in kaki)
            _sembunyi(o, dekat)
    return nama, chunk, cast, pos, tgt, utama, p_cahaya, u

def render(f0, f1, outdir, samples=16, lebar=720):
    scene.cycles.samples = samples
    scene.render.resolution_x = lebar
    scene.render.resolution_y = int(lebar * 16 / 9)
    os.makedirs(outdir, exist_ok=True)
    tl = timeline(); total = tl[-1][8]
    print("TOTAL_FRAME", total, "TIMELINE",
          "placeholder" if TJ.get("placeholder") else "final",
          "LIPSYNC_MODE", LIPSYNC_MODE, flush=True)
    aktif = [None]
    for f in range(f0, min(f1, total) + 1):
        nama = siapkan(f, tl, aktif)[0]
        scene.render.filepath = os.path.join(outdir, f"f{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", f, nama, flush=True)

# ---------- audit ----------
UTAMA_OBJEK = {
    "botol": (Vector((11.08, 0.62, 0.16)), 0.45, 0.22),
    "botol_warung": (Vector((6.05, -6.35, 0.0)), 0.42, 0.30),
    "botol_tangan": (Vector((11.0, 0.0, 0.55)), 0.45, 0.22),
    "botol_tangan_warung": (Vector((5.7, -6.1, 0.7)), 0.45, 0.22),
    "gembor": (Vector((10.55, 0.25, 0.35)), 0.50, 0.35),
    "kebun": (Vector((12.0, 2.0, 0.0)), 0.80, 1.70),
    "cabai": (Vector((12.15, 0.85, 0.20)), 0.60, 0.40),
    "xray": (Vector((11.05, 0.62, -0.30)), 0.75, 0.45),
}
_LOG = []
def _log(*a):
    s = " ".join(str(x) for x in a)
    _LOG.append(s); print(s, flush=True)

def audit():
    import statistics
    tl = timeline(); aktif = [None]
    dur = {x[0]: (x[8] - x[7] + 1) / FPS for x in tl}
    vals = sorted(dur.values())
    _log(f"RITME shot={len(vals)} median={statistics.median(vals):.2f} "
         f"min={vals[0]:.2f} maks={vals[-1]:.2f} total={TOTAL_DETIK:.2f}s "
         f"frame={TOTAL_FRAME}")
    _log("DURASI_SHOT", {k: round(v, 2) for k, v in dur.items()})
    # anti-tembus Claude frame kunci (tengah) tiap shot + framing
    temuan_total = []
    margin_min, margin_terburuk = 9.9, None
    for x in tl:
        nama, cast, utama = x[0], x[2], x[10]
        f = (x[7] + x[8]) // 2
        siapkan(f, tl, aktif)
        bpy.context.view_layer.update()
        if AAT is not None and cast:
            try:
                t_ = AAT.audit_shot(
                    karakter=[AM[n].name for n in sorted(cast)],
                    kamera=cam, jarak_maks=1.8, label=nama)
            except Exception as e:
                t_ = [("audit-error", str(e))]
            temuan_total += [(nama, a, b) for a, b in t_]
            _log("AUDIT_TEMBUS", nama, len(t_), t_[:6])
        # margin NDC utama (kepala aktor / proksi objek)
        if utama in UTAMA_OBJEK:
            pusat, tinggi, lebar = UTAMA_OBJEK[utama]
            pusat = pusat.copy()
        elif utama in AM:
            pusat = AM[utama].matrix_world.translation.copy()
            tinggi, lebar = 1.72, 0.30
        else:
            pusat = None
        if pusat is not None:
            arah = cam.location - pusat; arah.z = 0
            if arah.length:
                arah.normalize()
            sisi = Vector((-arah.y, arah.x, 0))
            margin = 9.9
            for tp in (pusat + Vector((0, 0, 0.02)),
                       pusat + Vector((0, 0, tinggi)),
                       pusat + sisi * lebar + Vector((0, 0, tinggi * 0.55)),
                       pusat - sisi * lebar + Vector((0, 0, tinggi * 0.55))):
                ndc = world_to_camera_view(scene, cam, tp)
                margin = min(margin, ndc.x, 1 - ndc.x, ndc.y, 1 - ndc.y)
                if ndc.z < 0:
                    margin = -1.0
            if margin < margin_min:
                margin_min, margin_terburuk = margin, nama
            _log(f"FRAMING {nama} utama={utama} margin_ndc={margin:.3f}")
    _log("AUDIT_TEMBUS_TOTAL", len(temuan_total))
    for t_ in temuan_total:
        _log("  TEMUAN", t_)
    _log(f"MARGIN_NDC_MIN {margin_min:.3f} {margin_terburuk}")
    # dialog berhadapan: dot arah hadap ke lawan
    for nama, a, b in (("03a_dialog_heran", "ramlah", "darman"),
                       ("06a_gembor_vs_botol_dialog", "ramlah", "darman"),
                       ("11a_dialog_otomatis", "darman", "ramlah"),
                       ("14a_dialog_ambil_saja", "darman", "ramlah")):
        s0, s1 = TL[nama]; siapkan((s0 + s1) // 2, tl, aktif)
        pa = AM[a].location; pb = AM[b].location
        ha = AM[a].rotation_euler.z
        hadap = Vector((math.sin(ha), -math.cos(ha)))
        ke = Vector((pb.x - pa.x, pb.y - pa.y)).normalized()
        _log(f"DIALOG_HADAP {nama} {a}->{b} dot={hadap.dot(ke):.2f}")
    # grip IK jarak tangan ke target sepanjang shot grip
    for nama, grips in GRIP.items():
        s0, s1 = TL[nama]
        for aktor, (side, target) in grips.items():
            dmin, dmaks = 9.9, 0.0
            for fr in range(s0, s1 + 1, 4):
                siapkan(fr, tl, aktif)
                hp = HAND_POS.get(aktor, {}).get(side)
                if hp:
                    dd = (Vector(hp) - Vector(target)).length
                    dmin, dmaks = min(dmin, dd), max(dmaks, dd)
            _log(f"GRIP {nama} {aktor} tangan{side} "
                 f"jarak_min={dmin:.3f}m maks={dmaks:.3f}m")
    # gembor di tangan: jarak pegang_atas ke tangan Ramlah
    for nama in ("06a_gembor_vs_botol_dialog", "06b_gembor_hijau_cu"):
        s0, s1 = TL[nama]; dmaks = 0.0
        for fr in range(s0, s1 + 1, 4):
            siapkan(fr, tl, aktif); bpy.context.view_layer.update()
            pegang = bpy.data.objects.get("GemborDarman_pegang_atas")
            hp = HAND_POS.get("ramlah", {}).get("R")
            if pegang and hp:
                dmaks = max(dmaks, (pegang.matrix_world.translation
                                    - Vector(hp)).length)
        _log(f"GRIP_GEMBOR {nama} jarak_pegang_tangan_maks={dmaks:.3f}m")
    # tetes jatuh berulang di CU botol + butir X-ray mengalir
    def _rentang_z(nama_obj, shot_nama):
        s0, s1 = TL[shot_nama]; zs = []
        for fr in range(s0, s1 + 1, 2):
            siapkan(fr, tl, aktif); bpy.context.view_layer.update()
            o = bpy.data.objects.get(nama_obj)
            if o:
                zs.append(o.matrix_world.translation.z)
        return (round(min(zs), 3), round(max(zs), 3)) if zs else None
    _log("TETES_CU rentang_z", _rentang_z(
        "BTL_DarmanBotol0_1_tetes0", "01a_hook_botol_tetes_cu"))
    _log("XRAY_BUTIR rentang_z", _rentang_z(
        "BTL_DarmanXray_butir_a10", "08b_xray_jalur_air_akar"))
    # X-ray: penutup tanah tampil + clip kamera masuk tanah
    for nama in ("08a_xray_kamera_masuk_tanah", "08b_xray_jalur_air_akar",
                 "08c_xray_tetes_ke_akar_cu"):
        s0, s1 = TL[nama]
        siapkan(s0, tl, aktif); clip_awal = cam.data.clip_start
        camz_awal = cam.location.z
        siapkan(s1, tl, aktif)
        _log(f"XRAY {nama} clip {clip_awal:.2f}->{cam.data.clip_start:.2f} "
             f"cam_z {camz_awal:.2f}->{cam.location.z:.2f} "
             f"penutup_tampil={not tanah_penutup.hide_render}")
    # posisi lompat antar-shot berurutan
    lompat = []
    for a, b in zip(tl, tl[1:]):
        for n in a[2] & b[2]:
            pa = STAGE.get(a[0], {}).get(n)
            pb = STAGE.get(b[0], {}).get(n)
            if pa and pb:
                dd = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
                if dd > 1.2:
                    lompat.append((a[0], b[0], n, round(dd, 2)))
    _log("AUDIT_POSISI_LOMPAT_GT1.2M", len(lompat), lompat[:12])
    # siku + frame diam semua frame
    siku = {"maks": 0.0, "terbalik": 0, "n": 0, "terburuk": None}
    hashes = []
    for f in range(1, TOTAL_FRAME + 1):
        nama, chunk, cast, pos, tgt, utama, p_c, u = siapkan(
            f, tl, aktif, frame_set=False, ringan=True)
        bagian = [tuple(round(v, 4) for v in cam.location),
                  tuple(round(v, 4) for v in cam.rotation_euler),
                  round(cam.data.lens, 3), round(cam.data.clip_start, 3)]
        for n in sorted(cast):
            r = AM[n]; d = SENDI[n]
            bagian.append(tuple(round(v, 4) for v in r.location))
            for j in ("pinggang", "kepala", "bahu_L", "bahu_R",
                      "paha_L", "paha_R"):
                bagian.append(tuple(round(v, 4)
                                    for v in d[j].rotation_euler))
            for side in ("L", "R"):
                rx = math.degrees(d["siku_" + side].rotation_euler.x)
                siku["n"] += 1
                if rx > 0.5:
                    siku["terbalik"] += 1
                if abs(rx) > siku["maks"]:
                    siku["maks"] = abs(rx)
                    siku["terburuk"] = (f, nama, n, side, round(rx, 1))
        hashes.append(hash(tuple(bagian)))
    _log(f"AUDIT_SIKU_SEMUA_FRAME n={siku['n']} "
         f"tekuk_maks_deg={siku['maks']:.1f} "
         f"terbalik={siku['terbalik']} terburuk={siku['terburuk']}")
    diam = sum(1 for a, b in zip(hashes, hashes[1:]) if a == b)
    _log(f"FRAME_DIAM {diam}/{len(hashes)-1} = "
         f"{diam/max(1,len(hashes)-1)*100:.2f}%")
    _log("LIPSYNC_MODE", LIPSYNC_MODE)
    for n, chunks in DIALOG.items():
        aktif_frame = sum(1 for f in range(1, TOTAL_FRAME + 1)
                          if amp_lipsync(n, f / FPS) > 0.07)
        _log(f"LIPSYNC {n} chunk={chunks} frame_aktif={aktif_frame}")
    _log(f"AUDIT_TOTAL_FRAME {TOTAL_FRAME} SHOT {len(tl)} "
         f"DETIK {TOTAL_DETIK:.2f} TIMELINE "
         f"{'placeholder' if TJ.get('placeholder') else 'final'}")
    qa_dir = os.path.join(BASE, "qa")
    os.makedirs(qa_dir, exist_ok=True)
    with open(os.path.join(qa_dir, "audit-animasi.log"), "w") as fh:
        fh.write("\n".join(_LOG) + "\n")
    print("AUDIT_LOG", os.path.join(qa_dir, "audit-animasi.log"),
          flush=True)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if args and args[0] == "render":
    render(int(args[1]), int(args[2]), args[3],
           int(args[4]) if len(args) > 4 else 16,
           int(args[5]) if len(args) > 5 else 720)
elif args and args[0] == "qa":
    for fr in [int(x) for x in args[4:]]:
        render(fr, fr, args[1], int(args[2]), int(args[3]))
elif args and args[0] == "audit":
    audit()
elif args and args[0] == "total":
    tl = timeline()
    print("TOTAL_FRAME", tl[-1][8], "SHOT", len(tl), "DETIK",
          round(TOTAL_DETIK, 2), "TIMELINE",
          "placeholder" if TJ.get("placeholder") else "final",
          "LIPSYNC_MODE", LIPSYNC_MODE)
    for x in tl:
        print("SHOTRANGE", x[0], x[7], x[8], x[1])
print("ANIMASI_SELESAI")
